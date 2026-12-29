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
CASES = (
    "sample", "single", "values", "rename", "nested", "three", "changed",
    "meta-only", "plain",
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

    if case == "sample":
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
