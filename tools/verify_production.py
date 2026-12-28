"""PLAN-005 V02. Capture production and a broken route (Pillow), or replay (Studio)."""
from time import perf_counter_ns

START = perf_counter_ns()

import argparse
from pathlib import Path
import sys

from prepare_production import create
from prepare_world import FILES
from verify_builder import DOWN, UP, DRILL, DEPOT, candidate, drag, export, line, move, site
from verify_builder_rules import building
from verify_camera import capture, pointer
from verify_fixed import (LIMIT_NS, Verifier, advance, command, compare, finish, read_json,
                          sha256, timed, write_json)

LINE = [DRILL, *line(3, 9, 4), DEPOT]
BELT = LINE[1]
EXTRA = line(6, 8, 8)
STEP = dict(op="single_step")
TURN = [move(884, 300), DOWN, UP]
SHIP = [move(884, 250), DOWN, UP]
PAUSE = [move(990, 27), DOWN, UP]


def select(i):
    return [move(884, 358 + 57 * i), DOWN, UP]


def queued(seq, at, action, arg=None, session=1):
    event = dict(command(seq, at + 1, action, session), at=at)
    if arg is not None:
        event["arg"] = arg
    return event


def delivered(tick):
    return max(0, 1 + (tick - 108) // 36)


def line_state(initial, tick, shipped=0):
    """Open eastbound line before saturation. A unit visits slot i at 12*(i+1)+36*n."""
    pulse = tick // 12
    mined = (pulse + 2) // 3
    stored = delivered(tick) - shipped
    state = dict(initial, phase=tick % 12, cycle=pulse % 3, mined=mined,
                 transit=mined - delivered(tick), stored=stored, shipped=shipped, funds=69 + shipped)
    for i, anchor in enumerate(LINE):
        age = pulse - 1 - i
        cargo = int(age >= 0 and age % 3 == 0)
        state[f"cargo/{anchor}"] = stored if anchor == DEPOT else cargo
        if i > 0 and age >= 0:
            state[f"rotor/{anchor}"] = LINE[i - 1] + 1
            state[f"offer/{anchor}"] = 0
    return state


def add_site(state, anchor, kind, index, removed=False):
    state.update(building(anchor, kind, removed=removed))
    state[f"site/{index}"] = 0 if removed else anchor
    state[f"dir/{anchor}"] = 0 if removed else state["direction"]
    for key in ("cargo", "blocked", "entry", "rotor"):
        state[f"{key}/{anchor}"] = 0


def turned_row(state):
    state.update(direction=1, funds=63, count=12, version=3)
    for i, anchor in enumerate(EXTRA, 9):
        add_site(state, anchor, 2, i)


def verify_hud(hud, state, paused):
    nodes = []
    for i in range(state["count"]):
        a = state[f"site/{i}"]
        nodes.append(dict(anchor=[a % 256 - 128, a // 256 - 128], kind=state[f"kind/{a}"],
                          direction=state[f"dir/{a}"], entry=state[f"entry/{a}"],
                          cargo=state[f"cargo/{a}"], blocked=state[f"blocked/{a}"]))
    fields = ("direction", "phase", "mined", "transit", "stored", "capacity", "depot_size",
              "shipped", "recovered")
    compare(dict(nodes=nodes, paused=paused, cargo_rect=[512, 0, 32, 32], **{k: state[k] for k in fields}),
            hud["production"], "builder.production")
    for key in ("funds", "alloy", "count"):
        compare(state[key], hud[key], "builder." + key)


def verify_report(report, initial, events, stops, expected, *, paused=False):
    """Check the recording and every command, hook count and integer, across resets."""
    fixed = report["fixed"]
    record = fixed["recording"]
    compare(None, fixed["error"], "error")
    compare("fixed_v1", record["mode"], "mode")
    compare(1, record["version"], "version")
    compare(initial, record["initial"], "initial")
    compare(events, record["events"], "events")
    compare(stops[-1], record["stop_tick"], "stop_tick")
    compare(len(stops), fixed["session"], "session")
    compare(stops[-1], fixed["tick"], "tick")
    compare(paused, fixed["paused"], "paused")
    compare(sum(stops), len(fixed["trace"]), "trace length")
    calls = {}
    for event in events:
        if event["op"] == "queue_command":
            key = (event["session"], event["target_tick"])
            calls.setdefault(key, []).append({k: v for k, v in event.items() if k not in ("op", "at")})
    rows = iter(fixed["trace"])
    for session, stop in enumerate(stops, 1):
        state = initial
        for tick in range(1, stop + 1):
            state = expected(initial, session, tick)
            commands = calls.get((session, tick), [])
            row = dict(session=session, tick=tick, commands=commands, command_calls=len(commands),
                       tick_calls=1, state=state)
            compare(row, next(rows), f"session[{session}].trace[tick={tick}]")
    compare(state, fixed["state"], "state")
    verify_hud(report["builder"], state, paused)


def playback(reference, actual, name):
    # Remainder and dropped wall-clock debt are not simulation inputs.
    for key in ("recording", "session", "tick", "paused", "trace", "state", "error"):
        compare(reference["fixed"][key], actual["fixed"][key], name + "." + key)
    compare(reference["builder"]["production"], actual["builder"]["production"], name + ".hud")


def run_script(run, project, name, actions, packed=False):
    run.run(name, actions, project=project, packed=packed)
    return read_json(run.folder / name / "report.json")


def frames(run, project, name, actions):
    from PIL import Image

    report = run_script(run, project, name, actions)
    labels = [a["label"] for a in actions if a["op"] == "capture"]
    captures = report["captures"]
    compare(labels, [c["label"] for c in captures], name + ".captures")
    images = {}
    for shot in captures:
        label = shot["label"]
        file = run.folder / name / (label + ".png")
        compare(sha256(file), shot["sha256"], label + ".sha256")
        with Image.open(file) as frame:
            compare((1024, 704), frame.size, label + ".size")
            images[label] = frame.convert("RGB")
        if label != labels[0]:
            compare(0, shot["rebuilt_chunks_delta"], label + ".rebuilt_chunks")
    return report, images


def color(images, label, point, expected):
    actual = images[label].getpixel(point)
    if any(abs(a - b) > 3 for a, b in zip(actual, expected)):
        raise AssertionError(f"{label} {point}: expected {expected}, got {actual}")


def packets(images, label, *centres):
    # Each crate in reef.png has a distinct yellow 4x2 centre. Look for all
    # of them along the entire line, including the drill and the south turn.
    frame = images[label]
    groups = []
    for x in range(125, 443):
        for y in range(195, 250):
            r, g, b = frame.getpixel((x, y))
            if r >= 252 and abs(g - 204) <= 3 and abs(b - 56) <= 3:
                if not groups or x + 0.5 - groups[-1][-1][0] > 1:
                    groups.append([])
                groups[-1].append((x + 0.5, y + 0.5))
    compare(len(centres), len(groups), label + ".packets")
    for (x, y), points in zip(centres, groups):
        want = (372 + (x - 8) * 35.2, 352 + (y - 8) * 35.2)
        got = tuple(sum(values) / len(points) for values in zip(*points))
        if len(points) < 6 or any(abs(a - b) > 1 for a, b in zip(want, got)):
            raise AssertionError(f"{label} crate at {want}, observed {got} ({len(points)} pixels)")


def check_frames(run, project, initial):
    report, images = frames(run, project, "frames", [
        capture("start"), advance(12), capture("mined"), advance(18), capture("belt"),
        advance(6), capture("crossing"), advance(78), capture("stored"),
        *PAUSE, capture("paused"), advance(72), capture("frozen"),
        *SHIP, STEP, capture("shipped"), *PAUSE, advance(5),
    ])
    events = [dict(at=114, op="pause"), queued(1, 114, "ship"),
              dict(at=114, **STEP), dict(at=115, op="resume")]
    verify_report(report, initial, events, [120],
                  lambda data, _, t: line_state(data, t, int(t >= 115)))
    packets(images, "start")
    packets(images, "mined", (2, 4))
    packets(images, "belt", (3.5, 4.5))
    packets(images, "crossing", (4, 4.5))
    packets(images, "stored", (4.5, 4.5), (7.5, 4.5))
    # The east output arrow and the leading 1/16 of the warehouse bar.
    mint = (80, 245, 221)
    color(images, "start", (192, 229), mint)
    color(images, "stored", (450, 241), mint)
    # 1/16 of the 244px storage meter rounds to 15 filled pixels.
    for x in range(244):
        empty = (54, 83, 105)
        color(images, "stored", (762 + x, 136), (105, 227, 218) if x < 15 else empty)
        color(images, "shipped", (762 + x, 136), empty)
    color(images, "stored", (985, 27), (105, 227, 218))
    color(images, "paused", (985, 27), (255, 191, 69))
    shots = report["captures"]
    compare(shots[5]["sha256"], shots[6]["sha256"], "pause freezes the rendered frame")
    compare(len(shots) - 1, len({s["sha256"] for s in shots}), "distinct frames")
    for rect, before, after in [
        ((448, 239, 452, 243), "stored", "shipped"),
        ((795, 56, 880, 90), "paused", "shipped"),     # funds
        ((870, 99, 1008, 128), "paused", "shipped"),   # stock
        ((830, 183, 880, 207), "paused", "shipped"),   # shipped
        ((830, 151, 880, 175), "start", "mined"),      # mined
        ((957, 151, 1008, 175), "start", "mined"),     # moving
    ]:
        if images[before].crop(rect).tobytes() == images[after].crop(rect).tobytes():
            raise AssertionError(f"unchanged {rect} between {before} and {after}")


def route_state(initial, _, tick):
    # Turn the first belt south. The first unit sticks there at 36, the
    # second queues at the drill at 60 and leaves after the repair at 72.
    state = line_state(initial, min(tick, 24))
    state.update(phase=tick % 12, cycle=tick // 12 % 3, direction=1, version=2)
    state["site/1"], state["site/8"] = DEPOT, BELT
    state[f"dir/{BELT}"] = 1
    if tick >= 36:
        state[f"blocked/{BELT}"] = 1
    if tick >= 48:
        state.update(mined=2, transit=2)
        state[f"cargo/{DRILL}"] = 1
    if tick >= 60:
        state[f"blocked/{DRILL}"] = 2
    if tick >= 61:
        removed = tick == 61
        state.update(recovered=1, transit=1, version=3 if removed else 4,
                     funds=71 if removed else 69, count=8 if removed else 9,
                     direction=1 if removed else 0)
        add_site(state, BELT, 2, 8, removed)
    if tick >= 72:
        state[f"blocked/{DRILL}"] = state[f"cargo/{DRILL}"] = 0
        state[f"rotor/{BELT}"] = DRILL + 1
        state[f"cargo/{BELT}"] = 1
    return state


def check_saturation(run, project, initial):
    from verify_production_rules import expect, play

    # Run the actual opening without seeded inventories through a complete
    # stop and restart. Every tick is checked for conservation by play().
    states = play(run, project, "saturation", 1020, [(901, "ship", None)])
    for tick, state in enumerate(states[:901]):
        expect(state, mined=min(24, (tick + 24) // 36), stored=min(16, delivered(tick)),
               shipped=0, recovered=0, funds=69)
    for state in states[852:901]:
        compare([1] * 8, [state[f"cargo/{p}"] for p in LINE[:-1]], "saturated inventory")
        compare([2] * 7 + [3], [state[f"blocked/{p}"] for p in LINE[:-1]], "backpressure")
    for tick in range(901, 1021):
        expect(states[tick], shipped=16, recovered=0, funds=85,
               stored=(tick - 888) // 24, mined=24 + int(tick >= 1020))
    expect(states[996], **{f"cargo/{DRILL}": 0, f"blocked/{DRILL}": 0})
    expect(states[1020], **{f"cargo/{DRILL}": 1})


def check_partial(run, project, initial):
    from verify_production_rules import seeded

    # Only the connected warehouse is full. Global free space cannot
    # resolve this blockage, but shipping should restore the line.
    direct = seeded(run, "direct", [
        (1, 1, 3, 0, 1), (3, 3, 3, 0, 16), (3, 10, 3, 0, 0)],
        phase=11, mined=17, transit=1, stored=16)
    report, images = frames(run, direct, "partial", [
        advance(1), capture("partial"), *SHIP, advance(12), capture("resumed")])
    color(images, "partial", (768, 592), (255, 191, 69))
    color(images, "resumed", (768, 592), (105, 227, 218))
    for x in range(244):
        expected = (105, 227, 218) if x < 122 else (54, 83, 105)
        color(images, "partial", (762 + x, 136), expected)
    view = report["builder"]["production"]
    compare([17, 16, 1, 32, 0], [view[k] for k in
            ("mined", "shipped", "stored", "capacity", "transit")], "partial.balance")
    compare([0, 1, 0], [n["cargo"] for n in view["nodes"]], "partial.delivery")
    compare(0, view["nodes"][0]["blocked"], "partial.unblocked")


def check_route(run, project, initial):
    from PIL import Image

    click = [site(3, 4), DOWN, UP, pointer("leave")]
    report, images = frames(run, project, "route", [
        capture("east"), *select(3), *click, *TURN, *select(1), *click, advance(1),
        capture("south"), advance(32), capture("bend"), advance(27), capture("blocked"),
        *select(3), *click, advance(1), capture("recovered"),
        *TURN, *TURN, *TURN, *select(1), *click, advance(17), capture("restored"),
        *select(0), site(6, 8), capture("needs-ore"),
    ])
    events = [queued(1, 0, "remove", BELT), queued(2, 0, "turn"), queued(3, 0, "belt", BELT),
              queued(4, 60, "remove", BELT), *(queued(i, 61, "turn") for i in range(5, 8)),
              queued(8, 61, "belt", BELT)]
    verify_report(report, initial, events, [78], route_state)
    hud = report["builder"]
    compare([candidate(6, 8, 9, 2)], hud["previews"], "drill needs ore")
    compare([0, 9, 0, 1], [hud[k] for k in ("selected", "reason", "valid", "total")], "preview")
    color(images, "needs-ore", (302, 380), (255, 66, 80))
    # Verify the first belt's orientation against the two actual atlas tiles.
    with Image.open(project / "art/reef.png") as source:
        atlas = source.convert("RGB")
    for label, left in [("east", 288), ("south", 320)]:
        for u in range(7, 31, 4):
            for v in range(3, 31, 4):
                point = (int(196 + (u + 0.5) * 1.1), int(211.2 + (v + 0.5) * 1.1))
                color(images, label, point, atlas.getpixel((left + u, v)))
    packets(images, "bend", (3.5, 4.75))
    packets(images, "blocked", (2, 4), (3.5, 4.5))
    packets(images, "recovered", (2, 4))
    packets(images, "restored", (3.5, 4.5))
    color(images, "blocked", (208, 209), (255, 97, 56))
    color(images, "blocked", (155, 174), (255, 202, 69))
    color(images, "blocked", (768, 592), (255, 136, 115))
    color(images, "restored", (768, 592), (105, 227, 218))
    salvage = (957, 183, 1008, 207)
    if images["blocked"].crop(salvage).tobytes() == images["recovered"].crop(salvage).tobytes():
        raise AssertionError("salvage counter did not update on removal")
    for label, i in [("east", 0), ("south", 1), ("recovered", 3), ("restored", 1)]:
        color(images, label, (762, 358 + 57 * i), (255, 136, 115) if i == 3 else (255, 191, 69))
    for point in [(208, 209), (155, 174)]:
        color(images, "restored", point, images["east"].getpixel(point))


def check_replay(run, project, initial, studio):
    # A second turn is pending at reset. It must not enter the new session.
    # Zoom away from the entire line, then run to the first shipment.
    actions = [advance(11), *PAUSE, *TURN, *select(1), *drag(6, 8, 8), UP, advance(36),
               STEP, *TURN, dict(op="reset_session"), move(600, 575),
               pointer("wheel", lines=8), pointer("leave"), advance(108),
               *PAUSE, *SHIP, advance(12), STEP, *PAUSE, advance(11)]
    events = [dict(at=11, op="pause"), queued(1, 11, "turn"),
              *(queued(i, 11, "belt", a) for i, a in enumerate(EXTRA, 2)),
              dict(at=11, **STEP), queued(5, 12, "turn"), dict(at=12, op="reset_session"),
              dict(at=108, op="pause"), queued(1, 108, "ship", session=2),
              dict(at=108, **STEP), dict(at=109, op="resume")]

    def expected(data, session, t):
        state = line_state(data, t, int(session == 2 and t >= 109))
        if session == 1 and t == 12:
            turned_row(state)
        return state

    original = run_script(run, project, "input", actions)
    verify_report(original, initial, events, [12, 120], expected)
    compare(0, original["builder"]["selected"], "reset restores drill tool")
    if original["camera_rect"][1] <= 5:
        raise AssertionError(f"expected the line out of view, got {original['camera_rect']}")
    run.package = export(studio, project, run.folder / "export")
    packed = run_script(run, project, "packed-input", actions, packed=True)
    playback(original, packed, "packed-input")
    compare(original["camera_rect"], packed["camera_rect"], "packed-input.camera")
    compare(original["builder"], packed["builder"], "packed-input.builder")
    for name, packed in (("replay", False), ("pck", True)):
        run.run(name, project=project, packed=packed, replay=original["fixed"]["recording"])
        playback(original, read_json(run.folder / name / "report.json"), name)


def main(start=START, window=None):
    cli = argparse.ArgumentParser(description=window.__doc__ if window else __doc__)
    cases = {"frames": check_frames, "route": check_route, "partial": check_partial,
             "saturation": check_saturation, "replay": check_replay}
    if window:
        cli.set_defaults(case="window", studio=None)
    else:
        cli.add_argument("--case", required=True, choices=cases)
        cli.add_argument("--studio", type=Path, help="required for replay")
    for name in ("player", "project", "out"):
        cli.add_argument("--" + name, required=True, type=Path)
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
        hashes = {name: sha256(project / name) for name in sorted(FILES)}
        compare({name: sha256(baseline / name) for name in sorted(FILES)}, hashes, "production")
        write_json(out / "inputs.json", dict(argv=sys.argv, python=sys.version, player=sha256(run.player),
                   studio=sha256(args.studio) if args.studio else None, project=hashes))
        initial = read_json(project / "project.json")["simulation"]["initial"]
        extra = []
        if window:
            extra.append(start + LIMIT_NS - 300_000_000)
        elif args.case == "replay":
            extra.append(args.studio.resolve(strict=True))
        timed(times, "V02." + args.case, window or cases[args.case], run, project, initial, *extra)
        success = True
    finally:
        script = Path(sys.argv[0]).name
        passed = finish(times, script, start, "PASS" if success else "FAIL")
        write_json(out / "timings.json", times)
    if not passed:
        raise SystemExit(f"{script} exceeded 10.000 seconds")


if __name__ == "__main__":
    main()
