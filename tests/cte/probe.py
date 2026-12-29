"""Run one Auto compiler case using a separately built AV worker."""
from time import perf_counter

START = perf_counter()

import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import secrets
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2] / "examples" / "cte"
AV = "ac.source.language.av/v1"
SCALAR = "ac.source.cte.scalar/v1"
META = "cte.meta.fields/v1"
ALL = (AV, SCALAR, META)
RECIPE = "ac-av/language-source-run-v1"
CASES = (
    "reading", "alternate", "rename", "add-field", "unselected", "runtime",
    "warm", "changed", "generic", "generic-warm", "generic-rename",
    "functions", "missing", "duplicate", "no-meta", "no-scalar",
    "unknown-type", "bad-result", "recovery", "revoked", "local-query",
)


def require(ok, detail):
    if not ok:
        raise AssertionError(detail)


def change(source, old, new):
    require(source.count(old) == 1, f"ambiguous or absent fixture token {old}")
    return source.replace(old, new)


def send(worker, store, source, caps, *, files=None):
    data = source.encode("utf-8")
    request = dict(recipe=RECIPE, nonce=secrets.token_hex(32), source_path="main.at",
                   source_b64=base64.b64encode(data).decode("ascii"), entry="d_main",
                   steps=[{"op": "run"}], caps=caps, store_root=str(store))
    if files is not None:
        request["project"] = dict(entry_path="main.at", files=[
            dict(path=path, source_b64=base64.b64encode(text.encode("utf-8")).decode("ascii"))
            for path, text in files.items()
        ])
    request["request_hash"] = sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
    started = perf_counter()
    remaining = 8.8 - (started - START)
    require(remaining > 0, "no time left for worker")
    result = subprocess.run([worker, "case-serve"], cwd=store.parent, capture_output=True,
                            input=json.dumps(request).encode(), timeout=remaining)
    finished = perf_counter()
    require(result.returncode == 0, (result.returncode, result.stderr[-600:]))
    reply = json.loads(result.stdout)
    require(reply["schema"] == "avworker/1" and reply["nonce"] == request["nonce"]
            and reply["request_hash"] == request["request_hash"], "worker response identity mismatch")
    body = reply["ok"]
    require(body["recipe"] == RECIPE and len(body["steps"]) == 1, body)
    row = body["steps"][0]
    require(row["op"] == "run" and row["trap"] is None, row)
    print(json.dumps(dict(source=sha256(data).hexdigest(), caps=caps, row=row,
                          start=started-START, process=finished-started)), flush=True)
    require(finished - START <= 8.8, "worker exceeded the cumulative budget")
    return row


def exercise(case, worker, root):
    def read(name):
        return (ROOT / (name + ".at")).read_text(encoding="utf-8")

    def run(source, value, *, ct=1, hits=0, calls=2, caps=ALL, diag=None, stage="bind", token=None):
        row = send(worker, root / "store", source, caps)
        counters = row["counters"]
        require((counters["ct_execute"], counters["ct_hits"]) == (ct, hits), row)
        if diag:
            require(row["outcome"] == "diag" and row["value"] is None, row)
            require(counters["runtime_calls"] == 0, counters)
            d = row["diag"]
            require((d["stage"], d["code"], d["path"]) == (stage, diag, "main.at"), d)
            a, b = d["span"]["start"], d["span"]["end"]
            data = source.encode()
            require(0 <= a < b <= len(data) and token.encode() in data[a:b], d)
        else:
            require(row["outcome"] == "success" and row["channel"] == "value"
                    and row["diag"] is None and type(row["value"]) is int and row["value"] == value, row)
            require(counters["runtime_calls"] == calls, counters)

    if case in ("functions", "missing", "duplicate"):
        source = read("functions")
        if case == "functions":
            run(source, 37, ct=0, calls=3, caps=(AV,))
        else:
            end, code = {"missing": ("1", "source.undefined"), "duplicate": ("3", "source.duplicate")}[case]
            run(change(source, "0..2", "0.." + end), None, ct=0, caps=(AV,), diag=code, token="right")
        return
    if case.startswith("generic"):
        source = read("generic")
        if case == "generic-rename":
            renamed = change(change(source, "unit int", "label int"), "unit: 2", "label: 2")
            run(renamed, 1020, ct=2, calls=2)
        else:
            run(source, 1021, ct=2, calls=2)
            if case == "generic-warm":
                run(source, 1021, ct=0, hits=2, calls=2)
        return

    source = read("reading")
    renamed = change(source, "unit int", "label int")
    expanded = change(source, "unit int", "unit int\n        label int")
    if case == "reading":
        run(source, 121)
    elif case == "alternate":
        run(change(source, "#if true", "#if false"), 210)
    elif case == "rename":
        run(renamed, 120)
    elif case == "add-field":
        run(expanded, 131)
    elif case == "unselected":
        run(change(source, "return 200", "return does_not_exist()"), 121)
    elif case in ("runtime", "local-query"):
        expr = '#{ signature(ct_field_count(Reading), ct_has_field(Reading, "unit")) }'
        if case == "runtime":
            run(change(source, expr, "signature(2, true)"), 121, ct=0, calls=3, caps=(AV,))
        else:
            run(change(source, expr, "#{ ct_field_count(Reading) }"), 102, ct=0)
    elif case == "warm":
        run(source, 121)
        run(source, 121, ct=0, hits=1)
    elif case == "changed":
        run(source, 121)
        run(renamed, 120)
        run(expanded, 131)
    elif case == "no-scalar":
        run(source, None, ct=0, caps=(AV, META), diag="source.cte.capability", token="#{")
    elif case in ("revoked", "no-meta"):
        if case == "revoked":
            run(source, 121)
        run(source, None, ct=0, caps=(AV, SCALAR), diag="source.cte.meta-capability",
            token="ct_field_count")
        if case == "revoked":
            run(source, 121, ct=0, hits=1)
    elif case == "unknown-type":
        run(change(source, "ct_field_count(Reading)", "ct_field_count(Absent)"),
            None, ct=0, diag="cte.meta/unknown-type", token="Absent")
    elif case in ("bad-result", "recovery"):
        run(change(source, "return offset() + code()", "return false"),
            None, diag="source.type-mismatch", stage="verify", token="false")
        if case == "recovery":
            run(source, 121)
    else:
        raise AssertionError(case)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", type=Path, required=True)
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    worker = args.worker.resolve(strict=True)
    require(worker.is_file(), "provide a prebuilt worker")
    with tempfile.TemporaryDirectory(prefix="autustry-cte-") as folder:
        ready = perf_counter()
        exercise(args.case, worker, Path(folder))
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case=args.case, prep=ready-START, checks=checked-ready,
                          cleanup=end-checked, total=end-START)))
    require(end - START <= 10, "case over 10 seconds")
