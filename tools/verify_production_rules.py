"""PLAN-005 V01. Exercise the production authority in the AGE fixed_v1 VM."""
from time import perf_counter_ns

START = perf_counter_ns()

import argparse
from pathlib import Path
import sys

from prepare_production import create, place
from prepare_world import FILES
from verify_fixed import (Verifier, advance, command, compare, finish, read_json,
                          sha256, timed, write_json)
from verify_world import cell


def expect(state, **fields):
    compare(fields, {k: state[k] for k in fields}, "fields")


def balance(state, where):
    """Recount actual cargo and verify the two construction budgets at every tick."""
    active = {int(k[5:]): v for k, v in state.items() if k.startswith("kind/") and v}
    sites = [state[f"site/{i}"] for i in range(state["count"])]
    compare(sorted(active), sorted(sites), where + ".sites")
    cargo = {int(k[6:]): v for k, v in state.items() if k.startswith("cargo/") and v}
    kinds = list(active.values())
    for anchor, units in cargo.items():
        limit = 16 if active[anchor] == 3 else 1
        compare(True, 0 < units <= limit, f"{where}.cargo/{anchor}")
    stored = sum(v for a, v in cargo.items() if active[a] == 3)
    total = sum(cargo.values())
    compare(total + state["shipped"] + state["recovered"], state["mined"], where + ".mined")
    expect(state, transit=total - stored, stored=stored, capacity=16 * kinds.count(3),
           funds=100 + state["shipped"] - sum((0, 5, 2, 12)[k] for k in kinds),
           alloy=24 - sum((0, 2, 0, 4)[k] for k in kinds))
    compare([], [k for k, v in state.items() if k.startswith("offer/") and v], where + ".offers")


def play(run, project, name, ticks, events=()):
    sim = read_json(project / "project.json")["simulation"]
    compare({"cargo_rect": [512, 0, 32, 32]}, sim["world_input"]["builder"]["production"],
            name + ".production")
    initial = sim["initial"]
    inputs = []
    for seq, (target, action, arg) in enumerate(events, 1):
        entry = command(seq, target, action)
        if arg is not None:
            entry["arg"] = arg
        inputs.append(entry)
    fixed = run.run(name, [*inputs, advance(ticks)], project=project)
    compare(None, fixed["error"], name + ".error")
    compare(ticks, fixed["tick"], name + ".tick")
    compare(ticks, len(fixed["trace"]), name + ".length")
    compare(initial, fixed["recording"]["initial"], name + ".initial")
    compare([dict(at=0, **c) for c in inputs], fixed["recording"]["events"], name + ".events")
    states = [initial]
    balance(initial, name + ".initial")
    for tick, frame in enumerate(fixed["trace"], 1):
        where = f"{name}[{tick}]"
        state = frame["state"]
        compare(tick, frame["tick"], where + ".tick")
        pulses, phase = divmod(initial["phase"] + tick, 12)
        expect(state, phase=phase, cycle=(initial["cycle"] + pulses) % 3)
        if not frame["commands"] and phase:
            compare(dict(states[-1], phase=phase), state, where + ".stationary")
        balance(state, where)
        states.append(state)
    compare(states[-1], fixed["state"], name + ".final")
    return states


def check_default(run, project):
    baseline = run.folder / "baseline"
    create(baseline)
    for name in sorted(FILES):
        compare(sha256(baseline / name), sha256(project / name), name)
    drill, depot = cell(1, 3), cell(10, 3)
    path = [drill] + [cell(x, 4) for x in range(3, 10)]
    # Remove a loaded drill, two loaded belts and a loaded warehouse, including
    # non-anchor clicks. Only the original build costs may return to the budget.
    order = [drill + 257, *path[1:], depot + 1]
    states = play(run, project, "line", 129, [(121+i, "remove", p) for i, p in enumerate(order)])
    expect(states[0], direction=0, phase=0, cycle=0, count=9, funds=69, alloy=18, version=0)
    for tick, state in enumerate(states[:121]):
        ages = [(tick - birth) // 12 for birth in range(12, tick + 1, 36)]
        expect(state, mined=len(ages), recovered=0, shipped=0, stored=sum(n >= 8 for n in ages))
        compare([int(i in ages) for i in range(8)], [state[f"cargo/{p}"] for p in path],
                f"path[{tick}]")
        compare(state["stored"], state[f"cargo/{depot}"], f"depot[{tick}]")
    expect(states[121], recovered=1)
    expect(states[128], recovered=3)
    expect(states[129], recovered=4, mined=4, count=0, funds=100, alloy=24, capacity=0, version=9)


def check_build(run):
    empty = run.folder / "empty"
    create(empty, empty=True)
    # Only the southeast cell of this footprint is a vein.
    drill = cell(0, 2)
    states = play(run, empty, "build", 61, [
        (1, "drill", cell(5, 3)), (2, "drill", cell(17, 1)), (3, "drill", cell(2, -1)),
        (4, "drill", drill), (5, "belt", drill + 257),
        (49, "belt", cell(2, 3)), (61, "remove", cell(2, 3))])
    for tick, reason in enumerate([9, 2, 4], 1):
        compare(dict(states[0], phase=tick, result=reason), states[tick], f"refusal[{tick}]")
    expect(states[4], count=1, funds=95, alloy=22, result=0)
    compare(dict(states[4], phase=5, result=5), states[5], "occupied")
    expect(states[48], mined=1, transit=1, **{f"blocked/{drill}": 1})
    expect(states[60], **{f"blocked/{drill}": 0, f"cargo/{cell(2, 3)}": 1})
    expect(states[61], recovered=1, transit=0, funds=95, alloy=22)


def check_merge(run):
    empty = run.folder / "merge-source"
    create(empty, empty=True)
    left, right, belt = cell(0, 3), cell(3, 4), cell(2, 4)
    turn = (1, "turn", None)
    # Place the right drill first. After the first tie, withhold the outlet
    # until both drills have refilled, forcing a second tie with a new winner.
    s = play(run, empty, "merge", 108, [
        turn, turn, (1, "drill", right), turn, turn, (1, "drill", left),
        turn, (1, "belt", belt), (60, "depot", cell(1, 5))])
    expect(s[1], direction=1, count=3,
           **{f"dir/{left}": 0, f"dir/{right}": 2, f"dir/{belt}": 1})
    for tick, winner, loser, entry in [(24, left, right, 0), (72, right, left, 2),
                                      (96, left, right, 0)]:
        expect(s[tick], **{f"cargo/{winner}": 0, f"cargo/{loser}": 1,
                           f"cargo/{belt}": 1, f"entry/{belt}": entry,
                           f"blocked/{loser}": 2, f"rotor/{belt}": winner + 1})
    expect(s[48], mined=3, transit=3, **{f"blocked/{belt}": 1})
    expect(s[60], stored=1, transit=2, **{f"cargo/{belt}": 0})
    expect(s[108], stored=3, transit=1)


def seeded(run, name, sites, **values):
    # Seed specific physical inventories to reach exceptional snapshots
    # without editing the script, pulse interval or capacity.
    project = run.folder / (name + "-source")
    create(project, empty=True)
    file = project / "project.json"
    data = read_json(file)
    initial = data["simulation"]["initial"]
    for kind, x, y, direction, cargo in sites:
        place(initial, kind, x, y)
        initial[f"dir/{cell(x, y)}"] = direction
        initial[f"cargo/{cell(x, y)}"] = cargo
    initial.update(values)
    write_json(file, data)
    return project


def check_capacity(run):
    project = seeded(run, "capacity", [
        (1, 1, 3, 0, 1), (2, 3, 4, 0, 1), (3, 4, 3, 0, 15), (3, 6, 3, 0, 16)],
        phase=11, mined=33, stored=31, transit=2)
    drill, belt = cell(1, 3), cell(3, 4)
    s = play(run, project, "capacity", 109, [(74, "ship", None), (75, "ship", None)])
    expect(s[1], stored=32, transit=1, **{f"blocked/{drill}": 2, f"cargo/{belt}": 0})
    expect(s[25], stored=32, **{f"blocked/{belt}": 3})
    for tick in (49, 61, 73):
        expect(s[tick], stored=32, transit=2, mined=34,
               **{f"blocked/{drill}": 2, f"blocked/{belt}": 3})
    for tick in (74, 75):
        expect(s[tick], stored=0, shipped=32, transit=2, funds=101)
    expect(s[85], stored=1, transit=1, **{f"cargo/{drill}": 1, f"cargo/{belt}": 0})
    expect(s[109], stored=2, transit=1, mined=35, shipped=32)


def check_loop(run):
    ring = [(6, 4), (7, 4), (7, 5), (6, 5)]
    project = seeded(run, "loop", [(2, x, y, i, 1) for i, (x, y) in enumerate(ring)],
                     transit=4, mined=4)
    turn = (1, "turn", None)
    north, south = cell(2, 2), cell(9, 13)
    s = play(run, project, "loop", 60, [
        turn, (1, "drill", cell(9, 11)), (1, "belt", south), (1, "depot", cell(9, 14)),
        turn, turn, (1, "drill", cell(1, 3)), (1, "belt", north), (1, "depot", cell(1, 0)),
        (37, "remove", cell(6, 4)), (49, "turn", None), (49, "belt", cell(6, 4))])
    for tick in (12, 24, 36):
        for xy in ring:
            p = cell(*xy)
            expect(s[tick], **{f"cargo/{p}": 1, f"blocked/{p}": 2, f"rotor/{p}": 0})
    expect(s[24], **{f"entry/{north}": 3, f"entry/{south}": 1})
    expect(s[36], stored=2)
    expect(s[48], recovered=1, **{f"blocked/{cell(6, 5)}": 1})
    expect(s[60], recovered=1, **{f"cargo/{cell(6, 5)}": 0, f"cargo/{cell(6, 4)}": 1})


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("player", "project", "out"):
        cli.add_argument("--" + name, required=True, type=Path)
    args = cli.parse_args()
    project = args.project.resolve(strict=True)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    run = Verifier(args.player.resolve(strict=True), out)
    times = {}
    success = False
    try:
        write_json(out / "inputs.json", dict(argv=sys.argv, player=sha256(run.player),
                   project={f: sha256(project / f) for f in sorted(FILES)}))
        timed(times, "V01.default", check_default, run, project)
        for check in (check_build, check_merge, check_capacity, check_loop):
            timed(times, "V01." + check.__name__.removeprefix("check_"), check, run)
        success = True
    finally:
        ok = finish(times, "verify_production_rules.py", START, "PASS" if success else "FAIL")
        write_json(out / "timings.json", times)
    if not ok:
        raise SystemExit("verify_production_rules.py exceeded 10.000 seconds")


if __name__ == "__main__":
    main()
