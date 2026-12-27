"""PLAN-004 V02. Run frames (Pillow), input, or replay (Studio) in a fresh folder."""
from time import perf_counter_ns

START = perf_counter_ns()

import argparse
from pathlib import Path
import shutil
import sys

from prepare_builder import create
from prepare_world import FILES
from verify_builder_rules import building
from verify_camera import capture, pointer
from verify_fixed import (Verifier, advance, command, compare, finish, invoke, read_json,
                          sha256, timed, write_json)
from verify_world import cell, replay

DOWN, UP = pointer("left_down"), pointer("left_up")
CANCEL = [pointer("cancel"), UP]
CARDS = [
    dict(label="Drill", rect=[416, 0, 32, 32], size=2, funds=5, alloy=2),
    dict(label="Belt", rect=[288, 0, 32, 32], size=1, funds=2, alloy=0),
    dict(label="Depot", rect=[448, 0, 32, 32], size=2, funds=12, alloy=4),
]


def move(x, y):
    return pointer("move", position=[x, y])


def site(x, y):
    # The unobscured 744x704 map is centered on world point (8, 8).
    return move(372 + (x + 0.5 - 8) * 35.2, 352 + (y + 0.5 - 8) * 35.2)


def select(index):
    return [move(884, 247 + 88 * index), DOWN, UP]


def drag(x, y, end):
    return [site(x, y), DOWN, site(end, y)]


def line(start, end, y):
    return [cell(x, y) for x in range(start, end + 1)]


def built(anchors, kind):
    return {k: v for anchor in anchors for k, v in building(anchor, kind).items()}


def candidate(x, y, reason=0, size=1, anchor=None):
    return dict(cell=[x, y], anchor=anchor or [x, y], size=size, reason=reason)


def trial(run, project, name, actions, steps, *, selected, reason=None, hovered=None,
          previews=(), pending=()):
    """Each expected tick lists submitted cells and the exact committed changes."""
    fixed = run.run(name, actions, project=project)
    report = read_json(run.folder / name / "report.json")
    compare(None, fixed["error"], name + ".error")
    initial = read_json(project / "project.json")["simulation"]["initial"]
    compare(initial, fixed["recording"]["initial"], name + ".initial")
    state = initial.copy()
    events, trace = [], []
    for tick, (batches, changes) in enumerate(steps, 1):
        commands = []
        for action, cells in batches:
            for arg in cells:
                event = dict(command(len(events) + 1, tick, action), arg=arg)
                events.append(dict(at=tick - 1, **event))
                commands.append({k: v for k, v in event.items() if k != "op"})
        state.update(changes)
        trace.append(dict(session=1, tick=tick, commands=commands, command_calls=len(commands),
                          tick_calls=1, state=state.copy()))
    for target, action, arg in pending:
        events.append(dict(command(len(events) + 1, target, action), at=len(steps), arg=arg))
    compare(events, fixed["recording"]["events"], name + ".events")
    compare(len(steps), fixed["recording"]["stop_tick"], name + ".stop_tick")
    compare(trace, fixed["trace"], name + ".trace")
    compare(state, fixed["state"], name + ".state")
    hud = dict(funds=state["funds"], alloy=state["alloy"], count=state["count"],
               tools=CARDS, atlas="reef", selected=selected, hovered=hovered, reason=reason,
               valid=sum(p["reason"] == 0 for p in previews), total=len(previews),
               previews=list(previews))
    compare(hud, report["builder"], name + ".hud")
    return report


# A drill on ore, seven belts and a depot. The three strokes are released
# on separate ticks so each intermediate balance and footprint is observable.
DRILL, DEPOT = cell(1, 3), cell(10, 3)
BASE = [
    site(1, 3), DOWN, UP, advance(1),
    *select(1), *drag(3, 4, 9), UP, advance(1),
    *select(2), site(10, 3), DOWN, UP, advance(1),
]
STEPS = [
    ([("drill", [DRILL])], dict(funds=95, alloy=22, count=1, version=1, **building(DRILL, 1))),
    ([("belt", line(3, 9, 4))], dict(funds=81, count=8, version=8, **built(line(3, 9, 4), 2))),
    ([("depot", [DEPOT])], dict(funds=69, alloy=18, count=9, version=9, **building(DEPOT, 3))),
]
MIXED = [*select(1), *drag(8, 7, 14)]
# Start on a non-anchor cell and backtrack across the same depot to empty ground.
REMOVE = [*select(3), *drag(11, 4, 10), site(12, 4)]
IDLE = ([], {})


def check_input(run, project):
    # Start a drag over the panel, cross it from the map, cancel and leave.
    # None may release a command. The wheel over the panel must not zoom.
    guards = [
        move(884, 100), pointer("wheel", lines=1), DOWN, site(4, 8), UP,
        *select(2), *drag(4, 8, 6), move(884, 335), site(8, 8), UP,
        *drag(4, 8, 6), *CANCEL, *drag(4, 8, 6), pointer("leave"), UP,
        advance(1), move(884, 511),
    ]
    report = trial(run, project, "guards", guards, [IDLE], selected=2, hovered=3)
    compare([29.09091, 20.0], [round(n, 5) for n in report["camera_rect"][2:]], "sidebar wheel")
    trial(run, project, "coast", drag(13, -2, 17), [], selected=0, reason=3,
          previews=[candidate(13, -2, 3, 2), candidate(15, -2, 0, 2), candidate(17, -2, 2, 2)])

    # An earlier release at the next tick must block both covered cells.
    # A command queued for a later tick must not affect this preview.
    future = dict(command(2, 3, "belt"), arg=cell(8, 8))
    trial(run, project, "pending", [
        site(6, 8), DOWN, UP, future, *select(1), *drag(6, 8, 8),
    ], [], selected=1, reason=5, pending=[(1, "drill", cell(6, 8)), (3, "belt", cell(8, 8))],
          previews=[candidate(6, 8, 5), candidate(7, 8, 5), candidate(8, 8)])

    # Six depots are affordable. Five pending ones leave room for one more.
    trial(run, project, "alloy", [
        *select(2), *drag(0, 8, 8), UP, *drag(10, 8, 12),
    ], [], selected=2, reason=8, pending=[(1, "depot", cell(x, 8)) for x in range(0, 10, 2)],
          previews=[candidate(10, 8, size=2), candidate(12, 8, 8, 2)])

    belts = line(0, 15, 8) + line(0, 15, 9) + line(1, 17, 14)
    trial(run, project, "funds", [
        *select(1), *drag(0, 8, 15), UP, *drag(0, 9, 15), UP, *drag(1, 14, 17), UP,
        advance(1), *drag(4, 4, 5),
    ], [([("belt", belts)], dict(funds=2, count=49, version=49, **built(belts, 2)))],
          selected=1, reason=6, previews=[candidate(4, 4), candidate(5, 4, 6)])

    trial(run, project, "removal", [*BASE, *REMOVE], STEPS, selected=3, reason=7,
          previews=[candidate(11, 4, size=2, anchor=[10, 3]), candidate(12, 4, 7)])
    # Removing across two cells of a pending drill should queue just one refund.
    trial(run, project, "pending-remove", [
        site(6, 8), DOWN, UP, *select(3), *drag(7, 9, 6), UP, advance(1),
    ], [([("drill", [cell(6, 8)]), ("remove", [cell(7, 9)])],
         dict(version=2, **building(cell(6, 8), 1, removed=True)))], selected=3, reason=0)


def check_pixels(folder, captures, project):
    from PIL import Image

    images = {}
    for shot in captures:
        label = shot["label"]
        path = folder / (label + ".png")
        compare(sha256(path), shot["sha256"], label + ".sha256")
        with Image.open(path) as frame:
            compare((1024, 704), frame.size, label + ".size")
            images[label] = frame.convert("RGB")

    def color(label, point, expected):
        actual = images[label].getpixel(point)
        if any(abs(a - b) > 3 for a, b in zip(actual, expected)):
            raise AssertionError(f"{label} pixel {point}: expected {expected}, got {actual}")

    for label, index in [("start", 0), ("built", 2), ("preview", 0), ("remove", 3), ("mixed", 1)]:
        color(label, (762, 247 + 88 * index), (255, 136, 115) if index == 3 else (255, 191, 69))
    # Check that each footprint contains its own sprite at the right scale.
    with Image.open(project / "art/reef.png") as source:
        atlas = source.convert("RGB")
    anchors = [(1, 3, 0), *((x, 4, 1) for x in range(3, 10)), (10, 3, 2)]
    for x, y, tool in anchors:
        card = CARDS[tool]
        scale = card["size"] * 35.2 / 32
        for u in range(3, 31, 4):
            for v in range(3, 31, 4):
                px = int(372 + (x - 8) * 35.2 + (u + 0.5) * scale)
                py = int(352 + (y - 8) * 35.2 + (v + 0.5) * scale)
                color("built", (px, py), atlas.getpixel((card["rect"][0] + u, v)))
    # All three counter regions change on commit and stay unchanged during previews.
    for rect in [(774, 94, 870, 124), (898, 94, 994, 124), (935, 133, 995, 158)]:
        balances = {k: im.crop(rect).tobytes() for k, im in images.items()}
        if balances["start"] == balances["built"]:
            raise AssertionError(f"counter did not update in {rect}")
        for label in ("preview", "remove", "mixed"):
            if balances["built"] != balances[label]:
                raise AssertionError(f"{label} changed a committed counter in {rect}")
    # Hovering the lower-right cell must mark all four edges of the depot.
    for point in [(443, 210), (511, 210), (477, 177), (477, 245)]:
        color("remove", point, (255, 188, 56))
    for i in range(7):
        point = (round(372 + (i + 0.5) * 35.2), 318)
        color("mixed", point, (255, 66, 80) if i in (3, 4) else (89, 252, 197))
    # The meter shows five sevenths of a 240 px rail, rounded to 171 pixels.
    for i in range(240):
        color("mixed", (764 + i, 614), (105, 227, 218) if i < 171 else (119, 63, 66))


def check_frames(run, project):
    actions = [
        capture("start"), *drag(3, 8, 9), capture("held"), advance(1), *CANCEL,
        capture("cancelled"), *BASE, capture("built"),
        *select(0), *drag(3, 8, 9), capture("preview"), *CANCEL,
        *select(3), site(11, 4), capture("remove"),
        *MIXED, advance(2), capture("mixed"),
    ]
    report = trial(run, project, "frames", actions, [IDLE, *STEPS, IDLE, IDLE],
                   selected=1, reason=4,
                   previews=[candidate(x, 7, 4 if x in (11, 12) else 0) for x in range(8, 15)])
    shots = report["captures"]
    compare(["start", "held", "cancelled", "built", "preview", "remove", "mixed"],
            [s["label"] for s in shots], "frames")
    compare(shots[0]["sha256"], shots[2]["sha256"], "cancel restores the original scene")
    compare(6, len({s["sha256"] for s in shots}), "distinct images")
    compare([0] * 6, [s["rebuilt_chunks_delta"] for s in shots[1:]], "static terrain")
    check_pixels(run.folder / "frames", shots, project)


def export(studio, project, folder):
    folder.mkdir()
    staged = folder / "source"
    shutil.copytree(project, staged)
    package = folder / "builder.pck"
    recipe = write_json(folder / "pack.json", [
        dict(op="export_pck", title=read_json(project / "project.json")["title"],
             platform="desktop_win64", entry_point="project.json",
             out_pck=package.name, out_manifest="manifest.json")])
    invoke(studio, ["--work-dir", staged, "--script", recipe], folder, folder)
    manifest = read_json(folder / "manifest.json")
    compare(sorted(FILES), sorted(e["path"] for e in manifest["entries"]), "package files")
    compare(sha256(package), manifest["pck_sha256"], "package")
    with package.open("rb") as stream:
        for entry in manifest["entries"]:
            name = entry["path"]
            compare(sha256(project / name), entry["sha256"], name)
            stream.seek(entry["offset"])
            if stream.read(entry["size"]) != (project / name).read_bytes():
                raise AssertionError(f"unexpected PCK payload for {name}")
    staged.rename(folder / "archived-source")
    return package


def check_replay(run, project, studio):
    # Release the same 5/7 row. The bad anchors remain in the ordered recording.
    # Removing across two cells of one depot refunds once, then rejects empty land.
    legal = line(8, 10, 7) + line(13, 14, 7)
    actions = [*BASE, *MIXED, UP, advance(1), *REMOVE, UP, advance(1)]
    report = trial(run, project, "release", actions, [
        *STEPS,
        ([("belt", line(8, 14, 7))], dict(funds=59, count=14, version=14, **built(legal, 2))),
        ([("remove", [cell(11, 4), cell(12, 4)])],
         dict(funds=71, alloy=22, count=13, version=15, result=7, **building(DEPOT, 3, removed=True))),
    ], selected=3, reason=7)
    replay(run, project, report["fixed"], False)
    run.package = export(studio, project, run.folder / "export")
    # Exercise the packaged input controller as well as the command-only replay.
    packed = run.run("packed-input", actions, packed=True)
    for key in ("trace", "state", "session", "tick", "recording", "error"):
        compare(report["fixed"][key], packed[key], "packed-input." + key)
    compare(report["builder"], read_json(run.folder / "packed-input/report.json")["builder"],
            "packed-input.builder")
    replay(run, project, report["fixed"], True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--case", required=True, choices=("frames", "input", "replay"))
    for name in ("player", "project", "out"):
        cli.add_argument("--" + name, required=True, type=Path)
    cli.add_argument("--studio", type=Path, help="required for replay")
    args = cli.parse_args()
    if args.case == "replay" and not args.studio:
        cli.error("--case replay requires --studio")
    project = args.project.resolve(strict=True)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    times = {}
    success = False
    try:
        run = Verifier(args.player.resolve(strict=True), out)
        baseline = out / "baseline"
        create(baseline)
        for name in sorted(FILES):
            compare(sha256(baseline / name), sha256(project / name), name)
        write_json(out / "inputs.json", dict(argv=sys.argv, player=sha256(run.player),
                   studio=sha256(args.studio) if args.studio else None,
                   project={f: sha256(project / f) for f in sorted(FILES)}))
        if args.case == "replay":
            timed(times, "V02.replay", check_replay, run, project, args.studio.resolve(strict=True))
        elif args.case == "frames":
            timed(times, "V02.frames", check_frames, run, project)
        else:
            timed(times, "V02.input", check_input, run, project)
        success = True
    finally:
        passed = finish(times, "verify_builder.py", START, "PASS" if success else "FAIL")
        write_json(out / "timings.json", times)
    if not passed:
        raise SystemExit("verify_builder.py exceeded 10.000 seconds")


if __name__ == "__main__":
    main()
