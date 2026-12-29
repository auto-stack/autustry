"""Exercise one real Auto scheduler scenario in a prebuilt dev AV process."""
from probe import ROOT, START, change, require, send
from bodies import CAPS
from methods import project_hash
import argparse
import json
from pathlib import Path
import tempfile
from time import perf_counter


def sources():
    # Keep a single source of truth for the previous plan's generated types.
    return {name: (ROOT / "registry" / name).read_text(encoding="utf8")
            for name in ("a_registry.at", "y_types.at", "z_parts.at")} | {
        "world.at": (ROOT / "scheduler/world.at").read_text(encoding="utf8")}


def program(body):
    return "use world.World\nuse a_registry.Slot\nfn main() int {\n" + body + "\n}\n"


# Inspect both directions, including non-live positions and duplicate entries.
# This audit runs only in small functional scenarios, never in a timed hot loop.
AUDIT = """
    let rows = w.slots
    let live = w.live
    let pulses = w.pulses
    let alarms = w.alarms
    let back = w.in_live
    let local = w.in_group
    let tickets = w.tickets
    let waiting = w.waiting
    let free = w.free
    if w.frame.phase != 0 { return 0 - 100 }
    if w.requests.len() != 0 { return 0 - 101 }
    if rows.len() > w.capacity { return 0 - 102 }
    if live.len() + waiting.len() + free.len() + w.exhausted != rows.len() { return 0 - 103 }
    if live.len() != pulses.len() + alarms.len() { return 0 - 104 }
    var seen List<int> = []
    var i = 0
    while i < rows.len() {
        seen.push(0)
        if w.queued[i] != 0 { return 0 - 105 }
        if (tickets[i] - 1) % w.capacity != i { return 0 - 106 }
        i = i + 1
    }
    i = 0
    while i < live.len() {
        let pos = live[i]
        if seen[pos] != 0 { return 0 - 107 }
        seen[pos] = 1
        if back[pos] != i { return 0 - 108 }
        if rows[pos].active == false { return 0 - 109 }
        if rows[pos].kind == 4 {
            if pulses[local[pos]] != pos { return 0 - 110 }
        } else {
            if rows[pos].kind != 19 { return 0 - 111 }
            if alarms[local[pos]] != pos { return 0 - 112 }
        }
        i = i + 1
    }
    i = 0
    while i < waiting.len() {
        let pos = waiting[i]
        if seen[pos] != 0 { return 0 - 113 }
        seen[pos] = 2
        i = i + 1
    }
    i = 0
    while i < free.len() {
        let pos = free[i]
        if seen[pos] != 0 { return 0 - 114 }
        seen[pos] = 3
        i = i + 1
    }
    i = 0
    while i < rows.len() {
        if seen[i] != 1 {
            if rows[i].active { return 0 - 115 }
            if back[i] != 0 - 1 { return 0 - 116 }
            if local[i] != 0 - 1 { return 0 - 117 }
            if seen[i] == 0 {
                if tickets[i] <= 2147483647 - w.capacity { return 0 - 118 }
            }
        }
        i = i + 1
    }
"""

# capacity, commands/guards, final expression, independent result
CHECKS = {
    "zero": (0, """
    w.spawn(4, 2)
    w.despawn(1)
    w.tick(3, 1)
    if w.alive(1) { return 0 }""", "w.frame.order + w.live.len()", 70),
    "disabled": (65537, "    w.spawn(19, 1)", "w.last + w.capacity + 1", 1),
    "rejected": (4, """
    w.spawn(7, 1)
    w.spawn(256, 1)
    w.spawn(0 - 1, 1)
    w.spawn(4, 0)
    w.despawn(0)
    w.despawn(3)
    w.despawn(0 - 1)""", "w.live.len() + w.last + 1", 1),
    "full": (3, """
    w.spawn(4, 100)
    if w.last != 3 { return 0 }
    w.spawn(19, 1)
    if w.last != 0 { return 0 }
    if w.alive(4) { return 0 }""", "w.slots.len() * 10 + w.pulses.len()", 33),
    "separate-tails": (6, """
    w.spawn(4, 3)
    w.spawn(19, 3)
    w.despawn(1)
    if w.in_live[5] != 0 { return 0 }
    if w.in_group[2] != 0 { return 0 }
    w.despawn(3)
    w.despawn(6)
    w.despawn(6)
    w.tick(3, 1)""", "w.frame.visits * 10 + w.free.len()", 33),
    "middle": (5, """
    w.spawn(19, 5)
    w.despawn(3)
    if w.alarms[2] != 4 { return 0 }
    w.despawn(5)
    w.despawn(4)""", "w.live.len() * 10 + w.slots[2].data_alarm.level", 30),
    "deferred": (2, """
    w.spawn(4, 2)
    w.despawn(2)
    w.despawn(2)
    if w.alive(2) { return 0 }
    w.spawn(19, 1)
    if w.last != 0 { return 0 }
    if w.waiting.len() != 1 { return 0 }
    if w.slots[1].data_pulse.stops != 1 { return 0 }
    w.begin(2, 1)
    if w.free.len() != 1 { return 0 }
    w.advance(1)
    w.spawn(19, 1)
    w.despawn(2)
    if w.slots[1].data_pulse.starts != 0 { return 0 }
    if w.alive(4) == false { return 0 }""", "w.last * 10 + w.slots[1].data_alarm.level", 42),
    "exhausted": (1, """
    w.spawn(4, 1)
    w.tickets[0] = 2147483646
    w.despawn(2147483646)
    w.updatePooling()
    w.spawn(19, 1)
    if w.last != 2147483647 { return 0 }
    w.despawn(2147483647)
    w.updatePooling()
    w.spawn(4, 1)
    if w.alive(1) { return 0 }""", "w.exhausted + w.last", 1),
    "clear": (5, """
    w.spawn(4, 2)
    w.spawn(19, 3)
    w.clear()
    w.clear()
    if w.removed != 5 { return 0 }
    if w.slots[4].data_alarm.level != 10 { return 0 }
    w.updatePooling()
    w.updatePooling()
    w.spawn(4, 5)
    w.despawn(3)
    w.tick(3, 2)""", "w.reused * 10 + w.frame.visits", 55),
    "filter": (7, """
    w.spawn(4, 3)
    w.spawn(19, 4)
    w.tick(1, 2)
    if w.frame.order != 710 { return 0 }
    if w.frame.batches != 2 { return 0 }
    if w.slots[3].data_alarm.level != 2 { return 0 }
    w.tick(2, 3)
    if w.frame.order != 720 { return 0 }
    if w.frame.visits != 4 { return 0 }
    if w.slots[2].data_pulse.ticks != 1 { return 0 }""",
               "w.frame.largest * 100 + w.frame.batches * 10 + w.slots[6].data_alarm.level", 327),
    "resume": (7, """
    w.spawn(4, 5)
    w.spawn(19, 2)
    w.begin(3, 2)
    w.advance(0)
    if w.frame.visits != 0 { return 0 }
    w.advance(1)
    if w.frame.cursor != 2 { return 0 }
    w.begin(2, 1)
    w.tick(2, 1)
    w.advance(2)
    if w.frame.phase != 2 { return 0 }
    if w.frame.cursor != 0 { return 0 }
    if w.frame.visits != 5 { return 0 }
    w.advance(1)
    w.advance(2)
    if w.frame.largest != 2 { return 0 }
    if w.frame.batches != 4 { return 0 }""", "w.frame.order + w.frame.visits", 7127),
    "mutation": (6, """
    w.spawn(4, 4)
    w.spawn(19, 2)
    w.begin(3, 2)
    w.advance(1)
    w.despawn(1)
    w.despawn(1)
    w.despawn(2)
    w.despawn(4)
    w.despawn(5)
    w.updatePooling()
    w.clear()
    w.commit()
    w.spawn(4, 1)
    if w.last != 0 { return 0 }
    if w.live.len() != 6 { return 0 }
    if w.requests.len() != 4 { return 0 }
    w.advance(1)
    if w.slots[3].data_pulse.ticks != 1 { return 0 }
    if w.alive(1) == false { return 0 }
    w.advance(1)
    if w.alive(5) { return 0 }
    if w.waiting.len() != 4 { return 0 }
    if w.slots[4].data_alarm.level != 15 { return 0 }
    if w.slots[2].data_pulse.ticks != 1 { return 0 }
    if w.slots[0].data_pulse.stops != 1 { return 0 }""",
                 "w.frame.visits * 100 + w.removed * 10 + w.live.len()", 642),
    "invalid-frame": (4, """
    w.spawn(4, 3)
    w.despawn(2)
    w.tick(0, 1)
    w.tick(4, 1)
    w.tick(3, 0)
    w.tick(3, 65537)
    w.advance(1)
    if w.frame.visits != 0 { return 0 }""", "w.waiting.len() + w.frame.order", 1),
    "churn": (8, """
    w.spawn(4, 4)
    w.spawn(19, 4)
    w.retireEvery(0)
    w.retireEvery(2)
    w.updatePooling()
    w.spawn(19, 4)
    w.tick(3, 3)
    w.retireEvery(3)
    w.updatePooling()
    w.spawn(4, 3)
    w.despawn(1)
    w.despawn(7)
    if w.slots.len() != 8 { return 0 }""", "w.reused * 10 + w.live.len()", 78),
    "stale": (1, """
    w.spawn(4, 1)
    var round = 0
    while round < 12 {
        let old = w.last
        w.despawn(old)
        w.updatePooling()
        w.spawn(4, 1)
        w.despawn(old)
        w.despawn(1)
        if w.alive(old) { return 0 }
        round = round + 1
    }
    w.tick(1, 1)""", "w.last * 10 + w.slots[0].data_pulse.starts", 131),
}

# Counts include the World calls, generated Slot wrappers and only the hooks
# actually invoked. In particular a duplicate despawn never reruns a hook.
CALLS = {
    "zero": 12, "disabled": 6, "rejected": 16, "full": 16, "separate-tails": 48,
    "middle": 31, "deferred": 32, "exhausted": 29, "clear": 65, "filter": 43,
    "resume": 45, "mutation": 63, "invalid-frame": 30, "churn": 89, "stale": 205,
}
CASES = ("sample", "replay", "upstream", "bad-registry", *CHECKS)


def exercise(name, worker, root):
    files = sources()
    main = (ROOT / "scheduler/main.at").read_text(encoding="utf8")
    goal = 52122
    if name in CHECKS:
        size, body, expression, goal = CHECKS[name]
        main = program(f"    var w = World.empty({size})\n{body}\n{AUDIT}    return {expression}")
    elif name == "upstream":
        files["z_parts.at"] = change(files["z_parts.at"], "self.level + 5", "self.level + 6")
        goal = 52142
    elif name == "bad-registry":
        files["a_registry.at"] = change(files["a_registry.at"], "alarm siren", "alarm old")

    for _ in range(2 if name == "replay" else 1):
        row = send(worker, root / "store", main, CAPS, files=files)
        require(row["source_hash"] == project_hash(main, files), row)
        calls = row["counters"]["runtime_calls"]
        if name == "bad-registry":
            d = row["diag"]
            require(row["outcome"] == "diag" and row["value"] is None and calls == 0, row)
            require((d["stage"], d["path"], d["code"]) ==
                    ("bind", "a_registry.at", "source.cte.duplicate"), d)
        else:
            require(row["outcome"] == "success" and type(row["value"]) is int
                    and row["value"] == goal and row["diag"] is None, row)
            require(calls == (CALLS[name] if name in CHECKS else 60), row)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", type=Path, required=True)
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    binary = args.worker.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="autustry-scheduler-") as folder:
        ready = perf_counter()
        exercise(args.case, binary, Path(folder))
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case=args.case, prep=ready-START, checks=checked-ready,
                          cleanup=end-checked, total=end-START)))
    require(end - START <= 10, "case over 10 seconds")
