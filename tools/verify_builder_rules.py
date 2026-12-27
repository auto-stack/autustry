"""Check Breakwater construction, rejection, refunds and reset in the AGE VM."""
from time import perf_counter_ns

START = perf_counter_ns()

import argparse
from pathlib import Path
import sys

from prepare_builder import create
from prepare_world import FILES
from verify_fixed import (Verifier, advance, command, compare, finish, read_json,
                          sha256, timed, write_json)
from verify_world import cell, footprint, scenario


def check_project(project, out):
    # V01 uses only the command interface. Pointer routing is exercised in V02.
    baseline = out / "baseline"
    create(baseline)
    for name in sorted(FILES - {"project.json"}):
        compare(sha256(baseline / name), sha256(project / name), name)
    simulation = read_json(project / "project.json")["simulation"]
    compare(["drill", "belt", "depot", "remove"], simulation["commands"], "commands")
    compare({"key_r": "reset_session"}, simulation["keys"], "keys")
    initial = simulation["initial"]
    compare(read_json(baseline / "project.json")["simulation"]["initial"], initial, "initial")
    compare({
        "schema": 1, "left": -2, "top": -2, "right": 18, "bottom": 18,
        "funds": 100, "alloy": 24, "count": 0, "version": 0, "result": 0,
        "size/1": 2, "cost/1": 5, "alloy_cost/1": 2,
        "size/2": 1, "cost/2": 2, "alloy_cost/2": 0,
        "size/3": 2, "cost/3": 12, "alloy_cost/3": 4,
    }, {k: v for k, v in initial.items() if not k.startswith("tile/")}, "rules")
    return initial


def building(anchor, kind, *, removed=False):
    # Independent footprint expectations. Removing leaves explicit zero keys.
    offsets = (0,) if kind == 2 else (0, 1, 256, 257)
    owners = footprint([anchor + i for i in offsets], 0 if removed else anchor + 1)
    return {**owners, f"kind/{anchor}": 0 if removed else kind}


def check_rejections(run, project, initial):
    # Every rejected tick must preserve the full state except for result.
    steps = [([("drill", arg)], 1, {}) for arg in (None, -1, 65536, -2147483648, 2147483647)]
    steps.extend([
        ([("belt", cell(-3, 4))], 2, {}),
        ([("remove", cell(4, -3))], 2, {}),
        ([("drill", cell(17, 1))], 2, {}),
        ([("depot", cell(5, 17))], 2, {}),
        ([("drill", cell(16, -2))], 3, {}),  # Fourth cell is water.
        ([("depot", cell(2, -1))], 4, {}),   # Fourth cell is rock.
        ([("belt", cell(-2, -2))], 3, {}),
        ([("belt", cell(3, 0))], 4, {}),
        ([("remove", cell(6, 6))], 7, {}),
    ])
    scenario(run, project, "rejections", steps, initial)


def check_build(run, project, initial):
    drill, belt, depot = cell(1, 3), cell(-2, 4), cell(5, 3)
    scenario(run, project, "build", [
        ([("drill", drill)], 0,
         dict(funds=95, alloy=22, count=1, version=1, **building(drill, 1))),
        ([("depot", cell(0, 2))], 5, {}),  # Only the fourth cell overlaps.
        ([("belt", drill + 257)], 5, {}),
        ([("belt", belt), ("belt", belt)], 5,
         dict(funds=93, count=2, version=2, **building(belt, 2))),
        ([("depot", depot)], 0,
         dict(funds=81, alloy=18, count=3, version=3, **building(depot, 3))),
        ([("remove", depot + 257), ("remove", depot)], 7,
         dict(funds=93, alloy=22, count=2, version=4, **building(depot, 3, removed=True))),
        ([("remove", depot + 1)], 7, {}),
        ([("remove", drill + 256)], 0,
         dict(funds=98, alloy=24, count=1, version=5, **building(drill, 1, removed=True))),
        ([("remove", drill + 1)], 7, {}),
        ([("remove", belt)], 0,
         dict(funds=100, count=0, version=6, **building(belt, 2, removed=True))),
        ([("remove", belt)], 7, {}),
        ([("drill", depot), ("belt", depot), ("remove", depot + 1), ("belt", depot)], 0,
         dict(funds=98, count=1, version=9, **building(depot, 2))),
    ], initial)


def check_alloy(run, project, initial):
    depots = [cell(x, 8) for x in range(0, 12, 2)]
    built = {k: v for anchor in depots for k, v in building(anchor, 3).items()}
    free, other = cell(12, 8), cell(14, 8)
    scenario(run, project, "alloy", [
        ([("depot", a) for a in depots], 0,
         dict(funds=28, alloy=0, count=6, version=6, **built)),
        ([("drill", free)], 8, {}),
        ([("belt", free)], 0, dict(funds=26, count=7, version=7, **building(free, 2))),
        ([("remove", free)], 0,
         dict(funds=28, count=6, version=8, **building(free, 2, removed=True))),
        ([("remove", depots[0] + 1), ("drill", free)], 0,
         dict(funds=35, alloy=2, version=10,
              **building(depots[0], 3, removed=True), **building(free, 1))),
        ([("depot", other)], 8, {}),
        ([("drill", other)], 0,
         dict(funds=30, alloy=0, count=7, version=11, **building(other, 1))),
    ], initial)


def check_funds(run, project, initial):
    belts = [cell(x, y) for y in (8, 9) for x in range(16)]
    belts.extend(cell(x, 14) for x in range(1, 18))
    belts.append(cell(-2, 4))
    built = {k: v for anchor in belts for k, v in building(anchor, 2).items()}
    scenario(run, project, "funds", [
        ([("belt", a) for a in belts], 0, dict(funds=0, count=50, version=50, **built)),
        ([("belt", cell(4, 4))], 6, {}),
        ([("remove", belts[0])], 0,
         dict(funds=2, count=49, version=51, **building(belts[0], 2, removed=True))),
        ([("drill", cell(4, 4))], 6, {}),
    ], initial)


def check_reset(run, project, initial):
    a = cell(5, 3)
    build = dict(command(1, 1, "depot"), arg=a)
    pending = dict(command(2, 2, "remove"), arg=a)
    fixed = run.run("reset", [build, pending, advance(1), dict(op="reset_session"), advance(2)],
                    project=project)
    compare(None, fixed["error"], "error")
    compare(2, fixed["session"], "session")
    compare(2, fixed["tick"], "tick")
    built = dict(initial, funds=88, alloy=20, count=1, version=1, **building(a, 3))
    compare([
        dict(session=1, tick=1, commands=[{k: v for k, v in build.items() if k != "op"}],
             state=built, command_calls=1, tick_calls=1),
        dict(session=2, tick=1, commands=[], state=initial, command_calls=0, tick_calls=1),
        dict(session=2, tick=2, commands=[], state=initial, command_calls=0, tick_calls=1),
    ], fixed["trace"], "trace")
    compare(initial, fixed["state"], "state")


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
        initial = timed(times, "V01.project", check_project, project, out)
        for check in (check_rejections, check_build, check_alloy, check_funds, check_reset):
            timed(times, "V01." + check.__name__.removeprefix("check_"), check, run, project, initial)
        success = True
    finally:
        ok = finish(times, "verify_builder_rules.py", START, "PASS" if success else "FAIL")
        write_json(out / "timings.json", times)
    if not ok:
        raise SystemExit("verify_builder_rules.py exceeded 10.000 seconds")


if __name__ == "__main__":
    main()
