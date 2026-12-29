"""Measure one scheduler workload in the independent, explicitly prepared AV host."""
from scheduler import ROOT, program, sources
from probe import START, require, send
from bodies import CAPS
from methods import project_hash
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter


# Keep functional validation and work counters inside the measured Auto program.
# The independent expectations use closed forms, not a model of the swap code.
def workload(n, mode, width, frames=1):
    require(frames in (1, 2, 4) and (mode != 'fill' or frames == 1), 'invalid frame count')
    require(8 <= n <= 10000 and n % 8 == 0, "choose a multiple of 8 in 8..10000")
    require(1 <= width <= 65536, "batch width outside 1..65536")
    half = n // 2
    retired = reused = 0
    pulse = alarm = half
    selection = 3
    commands = ""
    calls = 9 + 2 * n   # empty and its two lookups, two spawn/registered/create triples, add + hook
    if mode == "sparse":
        commands = "    w.retireEvery(2)\n" * 3
        retired = 7 * n // 8
        # The order after swaps need not preserve the original type distribution.
        pulse = alarm = None
        calls += 6 + 2 * retired + 1  # three retire/commit pairs, remove + hook, tick's recycling
    elif mode == "refill":
        commands = f"""    w.retireEvery(2)
    w.updatePooling()
    w.spawn(19, {half})
"""
        retired = reused = half
        pulse, alarm = n // 4, 3 * n // 4
        calls += 6 + 4 * half  # retire/commit, recycle, spawn/registered/create, remove and add pairs
    elif mode == "filter":
        selection = 1
    live = n - retired + reused
    visits = half if selection == 1 else live
    if mode == "fill":
        visits = 0
    else:
        if frames == 1:
            commands += f"    w.tick({selection}, {width})\n"
        else:
            # Keep initialization, pool retirement and the final audit identical
            # across two and four ticks. Only the loop count and oracle change.
            commands += f"""    var turn = 0
    while turn < {frames} {{
        w.tick({selection}, {width})
        turn = turn + 1
    }}
"""
        calls += frames * (3 + 2 * visits)  # tick/begin/advance, update + hook
    ticks = 0 if mode == "fill" else frames
    pulse_value = {0: 0, 1: 1, 2: 23, 4: 155}[ticks]
    alarm_level = 2 if mode in ("filter", "fill") else 2 + 5 * frames
    tick_sum = "item.data_pulse.ticks" if frames == 1 else "item.data_pulse.ticks / " + str(frames)
    if pulse is not None:
        commands += f"""    if w.pulses.len() != {pulse} {{ return 0 - 1 }}
    if w.alarms.len() != {alarm} {{ return 0 - 2 }}
"""
    # For live groups with unknown split, compute the closed-form batch count
    # on actual lengths and report the observed count in the return channel.
    commands += f"""    var expected = 0
    if {visits} > 0 {{
        expected = (w.pulses.len() + {width - 1}) / {width}
        if {selection} == 3 {{
            expected = expected + (w.alarms.len() + {width - 1}) / {width}
        }}
    }}
    if w.frame.batches != expected {{ return 0 - 3 }}
    if w.frame.largest > {width} {{ return 0 - 4 }}
    if w.frame.visits != {visits} {{ return 0 - 5 }}
    if w.removed != {retired} {{ return 0 - 6 }}
    if w.reused != {reused} {{ return 0 - 7 }}
    if w.free.len() != {retired - reused} {{ return 0 - 8 }}
    if w.waiting.len() != 0 {{ return 0 - 9 }}
    if w.slots.len() != {n} {{ return 0 - 10 }}
    if w.live.len() != {live} {{ return 0 - 11 }}
    if w.pulses.len() + w.alarms.len() != {live} {{ return 0 - 12 }}

    let rows = w.slots
    let members = w.live
    let back = w.in_live
    let local = w.in_group
    let pulses = w.pulses
    let alarms = w.alarms
    var i = 0
    var updated = 0
    while i < members.len() {{
        let pos = members[i]
        if back[pos] != i {{ return 0 - 13 }}
        let item = rows[pos]
        if item.active == false {{ return 0 - 14 }}
        if item.kind == 4 {{
            if pulses[local[pos]] != pos {{ return 0 - 15 }}
            if item.data_pulse.starts != 1 {{ return 0 - 16 }}
            if item.data_pulse.ticks != {ticks} {{ return 0 - 17 }}
            if item.data_pulse.value != {pulse_value} {{ return 0 - 18 }}
            updated = updated + {tick_sum}
        }} else {{
            if item.kind != 19 {{ return 0 - 19 }}
            if alarms[local[pos]] != pos {{ return 0 - 20 }}
            if item.data_pulse.starts != 0 {{ return 0 - 21 }}
            if item.data_alarm.level != {alarm_level} {{ return 0 - 22 }}
            if item.data_alarm.level == {2 + 5 * frames} {{ updated = updated + 1 }}
        }}
        i = i + 1
    }}
    return updated * 100000 + w.frame.batches"""
    source = program(f"""    var w = World.empty({n})
    w.spawn(4, {half})
    w.spawn(19, {half})
{commands}""")
    return source, dict(capacity=n, live=live, removed=retired, reused=reused,
                        visits=visits, calls=calls, mode=mode, width=width, frames=frames)


def measure(host, root, source, files):
    project = root / "project"
    project.mkdir()
    for name, body in {**files, "main.at": source}.items():
        (project / name).write_bytes(body.encode("utf8"))
    ready = perf_counter()
    result = subprocess.run([host, project, root / "store"], capture_output=True,
                            timeout=8.8, cwd=root)
    require(result.returncode == 0, (result.stdout, result.stderr))
    row = json.loads(result.stdout)
    limits = row["limits"]
    require(limits == dict(max_steps=30000000, max_slot_bytes=67108864, wall_ms=6000), row)
    require(0 < row["steps"] <= limits["max_steps"], row)
    require(0 < row["peak_slot_bytes"] <= limits["max_slot_bytes"], row)
    require(0 < row["execute_ms"] <= limits["wall_ms"], row)
    return ready, row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", required=True, type=Path)
    parser.add_argument("--size", required=True, type=int)
    parser.add_argument("--mode", required=True, choices=("fill", "dense", "sparse", "filter", "refill"))
    parser.add_argument("--width", type=int, default=64)
    parser.add_argument("--frames", type=int, choices=(1, 2, 4), default=1)
    parser.add_argument("--compare-worker", type=Path, help="verify same small input in standard AV")
    args = parser.parse_args()
    host = args.host.resolve(strict=True)
    files = sources()
    source, expected = workload(args.size, args.mode, args.width, args.frames)
    with tempfile.TemporaryDirectory(prefix="autustry-scale-") as folder:
        root = Path(folder)
        ready, row = measure(host, root, source, files)
        require(row["source_hash"] == project_hash(source, files), row)
        require(row["runtime_calls"] == expected["calls"], (row, expected))
        require(type(row["value"]) is int and row["value"] >= 0, row)
        visits, batches = divmod(row["value"], 100000)
        require(visits == expected["visits"] and batches <= visits, (row, expected))
        require(batches * args.width >= visits, row)
        if args.compare_worker:
            other = send(args.compare_worker.resolve(strict=True), root / "standard", source,
                         CAPS, files=files)
            require(other["outcome"] == "success" and other["source_hash"] == row["source_hash"]
                    and other["value"] == row["value"]
                    and other["counters"]["runtime_calls"] == row["runtime_calls"], other)
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(**expected, **row, batches=batches, prep=ready-START,
                          checks=checked-ready, cleanup=end-checked, total=end-START)))
    require(end - START <= 10, "case over 10 seconds")


if __name__ == "__main__":
    main()
