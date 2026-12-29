"""Check compiler-generated records with one independent prebuilt-worker case."""

from probe import ALL, AV, META, SCALAR, ROOT, START, change, require, send
import argparse
import json
from pathlib import Path
import tempfile
from time import perf_counter

RULE = '#[ct_fields("{type}Row", "r_{field}")]'
PLAIN = "type Test { code int }\nfn main() int { return 1 }\n"
MINIMAL = RULE + "\n" + PLAIN
READONLY = RULE + """
type Test {
    #[readonly]
    code int
}
fn main() int {
    var item = TestRow { r_code: 2 }
    item.r_code = 3
    return item.r_code
}
"""
THREE = """
#[ct_fields("{type}Row", "k{index}_{field}", "Wire{type}", "{type}_{field}", "{type}Data", "v_{field}")]
type Flag { ready bool }
#[ct_fields("New{type}", "x_{field}")]
type Weight { grams int }
fn main() int {
    let first = FlagRow { k0_ready: true }
    let second = WireFlagRow { FlagRow_k0_ready: first.k0_ready }
    let third = WireFlagRowData { v_FlagRow_k0_ready: second.FlagRow_k0_ready }
    let n = NewWeight { x_grams: 29 }
    if third.v_FlagRow_k0_ready { return n.x_grams }
    return 0
}
"""
NESTED = """
type Payload { x int }
type Code = int
#[ct_fields("{type}Row", "r_{field}", "Wire{type}", "w_{field}")]
type Envelope {
    token Code
    payload Payload
}
fn width<T>(row T) int {
    return #{ ct_field_count(T) }
}
fn main() int {
    let x = WireEnvelopeRow { w_r_token: 11, w_r_payload: Payload { x: 7 } }
    return width<WireEnvelopeRow>(x) * 100 + x.w_r_token + x.w_r_payload.x
}
"""
# Only the input record changes. Keep the same query and rule throughout.
SHAPE = """
#[ct_fields("{type}View", "c{index}_{field}", "Packed{type}", "p_{field}")]
type Reading {
    value int
    valid bool
}
fn signature(n int, found bool) int {
    if found { return n * 10 + 1 }
    return n * 10
}
fn main() int {
    return #{ signature(ct_field_count(PackedReadingView), ct_has_field(PackedReadingView, "p_c1_valid")) }
}
"""
ROUND = '"{type}X", "{field}"'
ERRORS = {
    "position": (RULE + "\nfn main() int { return 1 }", "attribute-position"),
    "duplicate-rule": (RULE + "\n" + MINIMAL, "attribute-duplicate"),
    "generic": (change(MINIMAL, "Test { code int", "Test<T> { code T"), "cte.record"),
    "generic-shadow": (RULE + "\ntype Test<T> { code T }\n" + PLAIN, "cte.record"),
    "alias": ("type TestRow = int\n" + MINIMAL, "cte.duplicate"),
    "type-clash": (change(MINIMAL, "{type}Row", "Test"), "cte.duplicate"),
    "late-clash": ("type WireFlagRowData { ok bool }\n" + THREE, "cte.duplicate"),
    "field-clash": (change(change(SHAPE, "c{index}_{field}", "fixed"), "valid bool", "label int"),
                    "cte.duplicate"),
    "odd": (change(MINIMAL, ', "r_{field}"', ""), "attribute-argument"),
    "named": (change(MINIMAL, '"r_{field}"', 'key="v"'), "attribute-argument"),
    "non-string": (change(MINIMAL, '"r_{field}"', "7"), "attribute-argument"),
    "empty": (change(MINIMAL, "r_{field}", ""), "cte.name"),
    "empty-record": (change(change(MINIMAL, "code int", ""), "r_{field}", "{other}"), "cte.name"),
    "bad-tag": (change(MINIMAL, "{type}Row", "{field}Row"), "cte.name"),
    "keyword": (change(MINIMAL, "{type}Row", "pub"), "cte.name"),
    "invalid": (change(MINIMAL, "r_{field}", "{index}_{field}"), "cte.name"),
    "long": (change(MINIMAL, "r_{field}", "a" * 129), "cte.budget"),
    "too-many": (change(MINIMAL, RULE, "#[ct_fields(" + ", ".join([ROUND] * 9) + ")]"),
                 "cte.budget"),
}
CASES = (
    "sample", "three", "order", "rename", "add", "remove", "changed", "new-names",
    "no-meta", "revoked", "no-scalar", "recovery", "wrong-type", "unknown", "readonly",
    "eight", "plain", "nested", "empty-input", *ERRORS,
)


def exercise(case, worker, root):
    def run(source, value=None, *, ct=0, hits=0, caps=ALL, calls=0, error=None, token="ct_fields"):
        row = send(worker, root / "store", source, caps)
        counts = row["counters"]
        require((counts["ct_execute"], counts["ct_hits"], counts["runtime_calls"])
                == (ct, hits, calls), row)
        if not error:
            require(row["outcome"] == "success" and row["channel"] == "value"
                    and row["diag"] is None and type(row["value"]) is int
                    and row["value"] == value, row)
            return
        require(row["outcome"] == "diag" and row["value"] is None, row)
        d = row["diag"]
        require((d["stage"], d["code"], d["path"]) == ("bind", "source." + error, "main.at"), d)
        a, b = d["span"]["start"], d["span"]["end"]
        data = source.encode()
        require(0 <= a < b <= len(data) and token.encode() in data[a:b], d)

    sample = (ROOT / "records.at").read_text(encoding="utf-8")
    variants = {
        "order": (change(SHAPE, "value int\n    valid bool", "valid bool\n    value int"), 20),
        "rename": (change(SHAPE, "valid bool", "ok bool"), 20),
        "add": (change(SHAPE, "valid bool", "valid bool\n    spare int"), 31),
        "remove": (change(SHAPE, "valid bool", ""), 10),
    }
    if case in ERRORS:
        source, code = ERRORS[case]
        run(source, error=code)
    elif case in variants:
        run(*variants[case], ct=1)
    elif case == "sample":
        run(sample, 217, ct=1)
    elif case == "three":
        run(THREE, 29, caps=(AV, META))
    elif case == "changed":
        run(SHAPE, 21, ct=1)
        for key in ("order", "add", "remove"):
            run(*variants[key], ct=1)
    elif case == "new-names":
        run(sample.replace("Reading", "Sensor").replace("valid", "enabled"), 217, ct=1)
    elif case == "no-meta":
        run(MINIMAL, caps=(AV,), error="cte.meta-capability")
    elif case == "no-scalar":
        run(sample, caps=(AV, META), error="cte.capability", token="#{")
    elif case == "revoked":
        run(sample, 217, ct=1)
        run(sample, caps=(AV, SCALAR), error="cte.meta-capability")
        run(sample, 217, hits=1)
    elif case == "recovery":
        run(change(sample, "Packed{type}", "ReadingView"), error="cte.duplicate")
        run(sample, 217, ct=1)
    elif case == "wrong-type":
        run(change(sample, "view_row.c0_value,", "true,"), ct=1,
            error="type-mismatch", token="true")
    elif case == "unknown":
        run(change(sample, "packed_row.p_c0_value", "packed_row.missing"), ct=1,
            error="undefined", token="missing")
    elif case == "readonly":
        run(READONLY, error="immutable-field", token="r_code")
    elif case == "eight":
        rule = "#[ct_fields(" + ", ".join([ROUND] * 8) + ")]"
        run(change(change(MINIMAL, RULE, rule), "return 1",
                   "let end = TestXXXXXXXX { code: 13 }\n    return end.code"), 13)
    elif case == "nested":
        run(NESTED, 218, calls=1)
    elif case == "empty-input":
        source = change(MINIMAL, "code int", "")
        run(change(source, "return 1", "return #{ ct_field_count(TestRow) }"), 0)
    elif case == "plain":
        run(PLAIN, 1, caps=(AV,))
    else:
        raise AssertionError(case)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", type=Path, required=True)
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    binary = args.worker.resolve(strict=True)
    require(binary.is_file(), "provide a prebuilt worker")
    with tempfile.TemporaryDirectory(prefix="autustry-fields-") as folder:
        ready = perf_counter()
        exercise(args.case, binary, Path(folder))
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case=args.case, prep=ready-START, checks=checked-ready,
                          cleanup=end-checked, total=end-START)))
    require(end - START <= 10, "case over 10 seconds")
