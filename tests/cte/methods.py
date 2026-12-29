"""Run one getter or cross-module expansion probe with a prebuilt AV worker."""

from probe import ALL, AV, META, ROOT, START, change, require, send
import argparse
from hashlib import sha256
import json
from pathlib import Path
import tempfile
from time import perf_counter

SINGLE = """
#[ct_fields("{type}Row", "{field}")]
#[ct_getters("get_{type}_{index}_{field}")]
type Pair {
    left int
    right int
}

fn main() int {
    let a = PairRow { left: 1, right: 8 }
    let b = PairRow { left: 4, right: 2 }
    let lhs = a.get_PairRow_0_left() * 10 + b.get_PairRow_0_left()
    let rhs = a.get_PairRow_1_right() * 10 + b.get_PairRow_1_right()
    return lhs * 100 + rhs
}
"""

NESTED_SOURCE = """
pub type Payload { grams int }

#[ct_fields("{type}Row", "r_{field}")]
#[ct_getters("get_{field}")]
pub type Envelope { data Payload }
"""
NESTED_WIRE = """
use z_measure.EnvelopeRow as Input

pub type Payload { active bool }

#[ct_from("Input", "{type}Wire", "w_{field}")]
#[ct_getters("read_{field}")]
pub type WireRule {}
"""
NESTED_MAIN = """
use z_measure.EnvelopeRow
use z_measure.Payload as Weight
use a_wire.Payload as Flag
use a_wire.InputWire as Packet

fn main() int {
    let flag = Flag { active: true }
    let row = EnvelopeRow { r_data: Weight { grams: 43 } }
    let packet = Packet { w_r_data: row.get_r_data() }
    let data = packet.read_w_r_data()
    if flag.active { return data.grams }
    return 0
}
"""

THIRD_RULE = """
use a_wire.InputWire as Packet

#[ct_from("Packet", "{type}Log", "log_{field}")]
#[ct_getters("peek_{field}")]
pub type LogRule {}
"""
THIRD_MAIN = """
use z_measure.ReadingRow
use a_wire.InputWire as Packet
use archive.PacketLog as Log

fn main() int {
    let row = ReadingRow { c0_low: 2, c1_high: 7 }
    let packet = Packet { w_c0_low: row.get_c0_low(), w_c1_high: row.get_c1_high() }
    let item = Log {
        log_w_c0_low: packet.read_w_c0_low(),
        log_w_c1_high: packet.read_w_c1_high()
    }
    let width = #{ ct_field_count(Log) }
    return width * 100 + item.peek_log_w_c1_high() * 10 + item.peek_log_w_c0_low()
}
"""
WIDTH = """use a_wire.InputWire as Packet
fn main() int { return #{ ct_field_count(Packet) } }
"""
PLAIN = """use lib.Point
fn main() int {
    let p = Point { x: 31 }
    return p.x
}
"""
CYCLE = {
    "a_rule.at": """use b_rule.BRow as Input
#[ct_from("Input", "ARow", "a_{field}")]
pub type Rule {}
""",
    "b_rule.at": """use a_rule.ARow as Input
#[ct_from("Input", "BRow", "b_{field}")]
pub type Rule {}
""",
}
CYCLE_MAIN = "use a_rule.ARow\nfn main() int { return 1 }"
PAIR = '"{type}R", "{field}"'
EIGHT = '#[ct_fields(' + ', '.join([PAIR] * 8) + ')]\npub type Level { n int }\n'
READONLY = """use a_wire.InputWire as Packet
fn main() int {
    var p = Packet { w_c0_low: 2, w_c1_high: 5 }
    p.w_c0_low = 9
    return p.w_c0_low
}
"""
# A mutation, the diagnostic code suffix, and its precise attribute or import.
WIRE_ERRORS = {
    "missing": ("ReadingRow", "Gone", "module-symbol", "Gone"),
    "nonempty": ("Rule {}", "Rule { key int }", "cte.record", "ct_from"),
    "duplicate": ("Rule {}", "Rule {}\npub type InputWire { key int }", "cte.duplicate", "ct_from"),
    "same-method": ("read_{field}", "one", "cte.duplicate", "ct_getters"),
    "field-method": ("read_{field}", "{field}", "cte.duplicate", "ct_getters"),
    "keyword": ("read_{field}", "i64", "cte.name", "ct_getters"),
    "bad-field": ("w_{field}", "{unknown}", "cte.name", "ct_from"),
    "rule-type": ('"w_{field}"', "5", "attribute-argument", "ct_from"),
    "getter-arity": ('"read_{field}"', '"ok", "bad"', "attribute-argument", "ct_getters"),
    "two-rules": ("#[ct_from", '#[ct_fields("Alt","x_{field}")]\n#[ct_from',
                  "cte.duplicate", "ct_from"),
}
CASES = (
    "sample", "single", "values", "rename", "nested", "three", "changed",
    "meta-only", "plain", "alias", "private", "private-output", "revoked",
    "no-meta", "cycle", "ninth", "readonly", "unknown", "wrong-type", "orphan",
    "standalone", "no-getters", "recovery", *WIRE_ERRORS,
)


def project_hash(source, files):
    """Match the worker's canonical path + content identity, including main.at."""
    identity = sha256()
    for path, text in sorted({"main.at": source, **files}.items()):
        identity.update(path.encode("utf-8") + b"\0")
        identity.update(sha256(text.encode("utf-8")).hexdigest().encode("ascii") + b"\0")
    return identity.hexdigest()


def exercise(case, worker, root):
    def read(name):
        return (ROOT / "modules" / name).read_text(encoding="utf-8")

    source = read("main.at")
    measure = read("z_measure.at")
    wire = read("a_wire.at")
    # Supply the dependent module before its producer.
    modules = {"a_wire.at": wire, "z_measure.at": measure}

    def run(main, files, value, *, calls, caps=ALL):
        row = send(worker, root / "store", main, caps, files=files)
        require(row["outcome"] == "success" and row["channel"] == "value"
                and row["diag"] is None and type(row["value"]) is int
                and row["value"] == value, row)
        # The field count is a direct metadata query. No scalar function runs.
        counts = row["counters"]
        require((counts["ct_execute"], counts["ct_hits"], counts["runtime_calls"])
                == (0, 0, calls), row)
        if files is not None:
            require(row["source_hash"] == project_hash(main, files), row)
        return row["source_hash"]

    def reject(main, files, code, token, *, path="main.at", caps=ALL):
        row = send(worker, root / "store", main, caps, files=files)
        require(row["outcome"] == "diag" and row["value"] is None, row)
        counts = row["counters"]
        require(all(counts[k] == 0 for k in ("ct_execute", "ct_hits", "runtime_calls")), row)
        d = row["diag"]
        require((d["stage"], d["code"], d["path"]) == ("bind", "source." + code, path), d)
        data = (main if path == "main.at" else files[path]).encode()
        a, b = d["span"]["start"], d["span"]["end"]
        require(0 <= a < b <= len(data) and token.encode() in data[a:b], d)

    def with_wire(text):
        return {**modules, "a_wire.at": text}

    def with_source(text):
        return {**modules, "z_measure.at": text}

    if case in WIRE_ERRORS:
        old, new, code, token = WIRE_ERRORS[case]
        reject(source, with_wire(change(wire, old, new)), code, token, path="a_wire.at")
    elif case == "alias":
        run(change(source, "InputWire", "IterWire"), with_wire(wire.replace("Input", "Iter")),
            227, calls=4)
    elif case == "private":
        reject(source, with_source(change(measure, "pub type", "type")),
               "module-private", "ReadingRow", path="a_wire.at")
    elif case == "private-output":
        reject(source, with_wire(change(wire, "pub type", "type")), "module-private", "InputWire")
    elif case == "revoked":
        run(source, modules, 227, calls=4)
        reject(source, modules, "cte.meta-capability", "ct_from", path="a_wire.at", caps=ALL[:2])
        run(source, modules, 227, calls=4)
    elif case == "no-meta":
        reject(SINGLE, None, "cte.meta-capability", "ct_fields", caps=(AV,))
    elif case == "cycle":
        reject(CYCLE_MAIN, CYCLE, "cte.cycle", "ct_from", path="a_rule.at")
    elif case == "ninth":
        last = change(wire, "ReadingRow", "LevelRRRRRRRR")
        reject(WIDTH, {"z_measure.at": EIGHT, "a_wire.at": last},
               "cte.budget", "ct_from", path="a_wire.at")
    elif case == "readonly":
        using = change(measure, "    low int", "    #[readonly]\n    low int")
        reject(READONLY, with_source(using), "immutable-field", "w_c0_low")
    elif case == "unknown":
        reject(change(source, "read_w_c0_low", "read_x"), modules, "undefined", "read_x")
    elif case == "wrong-type":
        reject(change(source, "w_c0_low: row.get_c0_low()", "w_c0_low: true"),
               modules, "type-mismatch", "true")
    elif case == "orphan":
        reject(change(SINGLE, '#[ct_fields("{type}Row", "{field}")]', ""), None,
               "cte.record", "ct_getters")
    elif case == "standalone":
        reject(change(SINGLE, 'ct_fields("{type}Row",', 'ct_from("Pair", "{type}Row",'),
               None, "attribute-position", "ct_from")
    elif case == "no-getters":
        body = change(measure, '#[ct_getters("get_{field}")]', "")
        reject(source, with_source(body), "undefined", "get_c0_low")
    elif case == "recovery":
        bad = change(wire, '"Input",', '"Other",')
        reject("fn main() int { return 0 }", with_wire(bad), "cte.record", "ct_from",
               path="a_wire.at")
        run(source, modules, 227, calls=4)
    elif case == "sample":
        run(source, modules, 227, calls=4)
    elif case == "single":
        run(SINGLE, None, 1482, calls=4, caps=(AV, META))
    elif case == "values":
        changed = change(change(source, "c0_low: 2", "c0_low: 9"), "c1_high: 7", "c1_high: 1")
        run(changed, modules, 291, calls=4)
    elif case == "rename":
        renamed = change(measure, "high int", "peak int")
        run(source.replace("c1_high", "c1_peak"), {**modules, "z_measure.at": renamed},
            227, calls=4)
    elif case == "nested":
        run(NESTED_MAIN, {"a_wire.at": NESTED_WIRE, "z_measure.at": NESTED_SOURCE},
            43, calls=2)
    elif case == "three":
        run(THIRD_MAIN, {"archive.at": THIRD_RULE, **modules}, 272, calls=6)
    elif case == "changed":
        # Keep the entry, intermediate rule, and cache directory unchanged.
        # Only the producer's third field should change the last record's width.
        initial = run(WIDTH, modules, 2, calls=0)
        repeat = run(WIDTH, dict(reversed(modules.items())), 2, calls=0)
        extended = change(measure, "high int", "high int\n    spare int")
        updated = run(WIDTH, {**modules, "z_measure.at": extended}, 3, calls=0)
        restored = run(WIDTH, modules, 2, calls=0)
        require(initial == repeat == restored and updated != initial,
                (initial, repeat, updated, restored))
    elif case == "meta-only":
        direct = change(source, "let width = #{ ct_field_count(Packet) }", "let width = 2")
        run(direct, modules, 227, calls=4, caps=(AV, META))
    elif case == "plain":
        run(PLAIN, {"lib.at": "pub type Point { x int }\n"}, 31, calls=0, caps=(AV,))
    else:
        raise AssertionError(case)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", type=Path, required=True)
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    binary = args.worker.resolve(strict=True)
    require(binary.is_file(), "provide a prebuilt worker")
    with tempfile.TemporaryDirectory(prefix="autustry-methods-") as folder:
        ready = perf_counter()
        exercise(args.case, binary, Path(folder))
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case=args.case, prep=ready-START, checks=checked-ready,
                          cleanup=end-checked, total=end-START)))
    require(end - START <= 10, "case over 10 seconds")
