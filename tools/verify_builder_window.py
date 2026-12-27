"""PLAN-004 V02. Build and remove through the AGE child window, then replay."""
from time import perf_counter_ns

START_NS = perf_counter_ns()

import argparse
import ctypes as c
from ctypes import wintypes as w
from pathlib import Path
import subprocess
import sys

from verify_builder_rules import building
from verify_camera_window import LEFT, RIGHT, WM_RBUTTONDOWN, WM_RBUTTONUP, position
from verify_fixed import LIMIT_NS, command, compare, finish, read_json, sha256, timed, write_json
from verify_fixed_window import (WM_CLOSE, WM_LBUTTONDOWN, WM_LBUTTONUP, WM_MOUSEMOVE,
                                 WM_NCACTIVATE, WM_SETFOCUS, Window, remaining)
from verify_world import cell

WM_PAINT = 0x000F


def exercise(win, out):
    # Route messages solely to the owned child, never move the desktop pointer.
    win.post(WM_NCACTIVATE, 1)
    win.post(WM_SETFOCUS)
    rect = w.RECT()
    if not win.rect(win.hwnd, c.byref(rect)):
        raise c.WinError(c.get_last_error())
    width, height = rect.right, rect.bottom
    scale = min(width / 1024, height / 704)
    sidebar = round(280 * scale)
    if scale <= 0:
        raise RuntimeError(f"empty client area {width}x{height}")

    def world(x, y):
        return [round((x + 0.5 - 8) * height / 20 + (width - sidebar) / 2),
                round((y + 0.5 - 8) * height / 20 + height / 2)]

    def button(y):
        return [round(width - sidebar / 2), round(y * scale)]

    gestures = [
        ("select drill", button(247), None),
        ("build drill", world(6, 8), None),
        ("select belt", button(335), None),
        ("cancel", world(2, 8), world(5, 8)),
        ("lay belts", world(8, 8), world(11, 8)),
        ("select remove", button(511), None),
        ("remove drill", world(7, 9), None),
    ]
    write_json(out / "gesture.json", dict(client=[width, height], sidebar=sidebar,
                                          gestures=gestures))
    for label, start, end in gestures:
        # Post each gesture in one burst so that the desktop cursor outside
        # the window cannot cause a synthetic drag to pause across redraws.
        first, last = position(*start), position(*(end or start))
        win.post(WM_MOUSEMOVE, 0, first)
        win.post(WM_LBUTTONDOWN, LEFT, first)
        if end:
            win.post(WM_MOUSEMOVE, LEFT, last)
        if label == "cancel":
            win.post(WM_RBUTTONDOWN, LEFT | RIGHT, last)
            win.post(WM_RBUTTONUP, LEFT, last)
        win.post(WM_LBUTTONUP, 0, last)
        win.delay(0.20 if label == "remove drill" else 0.08, label)

    # A busy window may dequeue button-up and close in a single batch.
    # The player advances its fixed clock on redraw. Queue paints between
    # these events so removal gets a tick even with automatic paint pending.
    for _ in range(3):
        win.post(WM_PAINT)
        win.delay(0.08, "present removal")


def launch(player, project, out, deadline, replay=False):
    name = "replay" if replay else "window"
    report = out / f"{name}.json"
    record = out / "record.json"
    log = out / f"{name}.log"
    argv = [player, "--project", project, "--report", report, "--out-dir", out / "frames"]
    argv += ["--replay", record] if replay else ["--window", "--record", record]
    remaining(deadline, name)
    with log.open("wb") as stream:
        child = subprocess.Popen(argv, cwd=out, stdin=subprocess.DEVNULL, stdout=stream,
                                 stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            if not replay:
                title = read_json(project / "project.json")["title"]
                win = Window(child, title, deadline)
                exercise(win, out)
                win.post(WM_CLOSE)
            code = child.wait(timeout=remaining(deadline, f"{name} exit"))
        finally:
            if child.poll() is None:
                child.kill()
                child.wait(timeout=0.2)
    compare(0, code, f"{name} exit code (see {log})")
    return read_json(report)["fixed"]


def verify_trace(fixed, record, initial):
    compare(None, fixed["error"], "window.error")
    compare(1, fixed["session"], "window.session")
    compare(record, fixed["recording"], "window.recording")
    compare("fixed_v1", record["mode"], "mode")
    compare(initial, record["initial"], "record.initial")
    compare([100, 24, 0, 0, 0], [initial[k] for k in ("funds", "alloy", "count", "version", "result")],
            "starting resources and counters")
    events, stop = record["events"], record["stop_tick"]
    compare(6, len(events), "no command from sidebar clicks or the cancelled drag")
    drill = cell(6, 8)
    belts = [cell(x, 8) for x in range(8, 12)]
    actions = [("drill", drill), *(("belt", a) for a in belts), ("remove", cell(7, 9))]
    drill_at, belt_at, remove_at = (events[i]["at"] for i in (0, 1, 5))
    if not 0 <= drill_at <= belt_at <= remove_at < stop:
        raise AssertionError(f"unexpected submission ticks {drill_at}, {belt_at}, {remove_at}, stop={stop}")
    # A delayed redraw may consume several releases at once. All four belts
    # must still be queued together, in order, for the same next tick.
    calls = {}
    submitted = [drill_at, *([belt_at] * 4), remove_at]
    for seq, ((action, arg), at) in enumerate(zip(actions, submitted), 1):
        event = dict(command(seq, at + 1, action), arg=arg)
        compare(dict(at=at, **event), events[seq - 1], f"record event {seq}")
        calls.setdefault(at + 1, []).append({k: v for k, v in event.items() if k != "op"})

    drilled = dict(initial, funds=95, alloy=22, count=1, version=1, **building(drill, 1))
    laid = dict(drilled, funds=87, count=5, version=5)
    for anchor in belts:
        laid.update(building(anchor, 2))
    refunded = dict(laid, funds=92, alloy=24, count=4, version=6, **building(drill, 1, removed=True))
    compare(stop, fixed["tick"], "window.tick")
    compare(stop, len(fixed["trace"]), "trace length")
    state = initial
    for tick, row in enumerate(fixed["trace"], 1):
        if tick == drill_at + 1:
            state = drilled
        if tick == belt_at + 1:
            state = laid
        if tick == remove_at + 1:
            state = refunded
        commands = calls.get(tick, [])
        expected = dict(session=1, tick=tick, commands=commands, command_calls=len(commands),
                        tick_calls=1, state=state)
        compare(expected, row, f"trace[tick={tick}]")
    compare(refunded, fixed["state"], "window.state")


def verify(player, project, out, deadline):
    initial = read_json(project / "project.json")["simulation"]["initial"]
    fixed = launch(player, project, out, deadline)
    verify_trace(fixed, read_json(out / "record.json"), initial)
    playback = launch(player, project, out, deadline, replay=True)
    for field in ("recording", "session", "tick", "trace", "state", "error"):
        compare(fixed[field], playback[field], "replay." + field)
    print(f"Four belts and one drill refund, replay through tick {fixed['tick']}")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for option in ("player", "project", "out"):
        cli.add_argument("--" + option, required=True, type=Path)
    args = cli.parse_args()
    if sys.platform != "win32":
        cli.error("an interactive Windows desktop is required")
    c.WinDLL("user32").SetThreadDpiAwarenessContext(c.c_void_p(-4))
    player, project = args.player.resolve(strict=True), args.project.resolve(strict=True)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    times = {}
    success = False
    try:
        write_json(out / "inputs.json", dict(argv=sys.argv, python=sys.version,
                   player=str(player), player_sha256=sha256(player),
                   project={p.relative_to(project).as_posix(): sha256(p)
                            for p in project.rglob("*") if p.is_file()}))
        timed(times, "V02.window", verify, player, project, out, START_NS + LIMIT_NS - 300_000_000)
        success = True
    finally:
        passed = finish(times, "verify_builder_window.py", START_NS, "PASS" if success else "FAIL")
        write_json(out / "timings.json", times)
    if not passed:
        raise SystemExit("verify_builder_window.py exceeded 10.000 seconds")


if __name__ == "__main__":
    main()
