"""PLAN-003 V03. Drive the prepared camera scene on an interactive Windows desktop.

Post messages only to the AGE child window. No global mouse or focus changes.
"""
from time import perf_counter_ns

START_NS = perf_counter_ns()

import argparse
import ctypes as c
from ctypes import wintypes as w
import math
from pathlib import Path
import subprocess
import sys

from verify_fixed import LIMIT_NS, command, compare, finish, read_json, sha256, timed, write_json
from verify_fixed_window import (WM_CLOSE, WM_LBUTTONDOWN, WM_LBUTTONUP, WM_MOUSEMOVE,
                                 WM_NCACTIVATE, WM_SETFOCUS, Window, remaining)
from verify_world import cell

WM_RBUTTONDOWN, WM_RBUTTONUP = 0x204, 0x205
WM_MBUTTONDOWN, WM_MBUTTONUP, WM_MOUSEWHEEL = 0x207, 0x208, 0x20A
LEFT, RIGHT, MIDDLE = 1, 2, 16


def position(x, y):
    return (x & 0xffff) | ((y & 0xffff) << 16)


def exercise(win, out):
    win.post(WM_NCACTIVATE, 1)
    win.post(WM_SETFOCUS)
    rect = w.RECT()
    if not win.rect(win.hwnd, c.byref(rect)):
        raise c.WinError(c.get_last_error())
    width, height = rect.right, rect.bottom
    if min(width, height) < 32:
        raise RuntimeError(f"invalid client size {width}x{height}")

    # A single move crosses three 2-cell intervals. Use a different row for
    # cancellation so an unintended earlier submission cannot fake success.
    # Keep each synthetic gesture in one message burst. A desktop pointer
    # outside the child can otherwise cause a real WM_MOUSELEAVE in mid-drag.
    # Explicit leave, focus loss, and right-button cancellation are independent
    # negative controls. The offscreen test holds a preview across ticks.
    for y, cancel in [(12.5, "right"), (13.5, "leave"), (11.5, "focus"), (8.5, None)]:
        start, end = [position(round(width * x / 16), round(height * y / 16))
                      for x in (6.5, 12.5)]
        win.post(WM_MOUSEMOVE, 0, start)
        win.post(WM_LBUTTONDOWN, LEFT, start)
        win.post(WM_MOUSEMOVE, LEFT, end)
        if cancel == "leave":
            win.post(0x02A3)  # WM_MOUSELEAVE
        elif cancel == "focus":
            win.post(0x0008)  # WM_KILLFOCUS
            win.post(WM_SETFOCUS)
        elif cancel == "right":
            win.post(WM_RBUTTONDOWN, LEFT | RIGHT, end)
            win.post(WM_RBUTTONUP, LEFT, end)
        win.post(WM_LBUTTONUP, 0, end)
        win.delay(0.12, "cancelled drag" if cancel else "committed drag")

    dx = round(width / 16)
    start = position(width // 2, height // 2)
    end = position(width // 2 + dx, height // 2)
    win.post(WM_MOUSEMOVE, 0, start)
    win.post(WM_MBUTTONDOWN, MIDDLE, start)
    win.post(WM_MOUSEMOVE, MIDDLE, end)
    win.post(WM_MBUTTONUP, 0, end)
    win.delay(0.1, "pan")

    # WM_MOUSEWHEEL is the one mouse message here using screen coordinates.
    ax, ay = width // 4, height // 4
    point = w.POINT(ax, ay)
    screen = c.WinDLL("user32", use_last_error=True).ClientToScreen
    screen.argtypes, screen.restype = [w.HWND, c.POINTER(w.POINT)], w.BOOL
    if not screen(win.hwnd, c.byref(point)):
        raise c.WinError(c.get_last_error())
    win.post(WM_MOUSEMOVE, 0, position(ax, ay))
    win.post(WM_MOUSEWHEEL, 120 << 16, position(point.x, point.y))
    win.delay(0.2, "anchored zoom")
    geometry = dict(client=[width, height], pan_dx=dx, anchor=[ax, ay])
    write_json(out / "gesture.json", geometry)


def launch(player, project, out, deadline, replay=False):
    name = "replay" if replay else "window"
    report = out / (name + ".json")
    record = out / "record.json"
    log = out / (name + ".log")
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
    return read_json(report)


def verify_camera(rect, geometry):
    left, top, span_x, span_y = rect
    if not all(math.isfinite(n) for n in rect) or max(abs(span_x - 12.8), abs(span_y - 12.8)) > 1e-4:
        raise AssertionError(f"expected one 1.25x zoom, got camera {rect}")
    width, height = geometry["client"]
    x, y = geometry["anchor"]
    # Independent expected world point after a rightward middle drag.
    wx = (x - geometry["pan_dx"]) * 16 / width
    wy = y * 16 / height
    drift = math.hypot((wx - left) * width / span_x - x, (wy - top) * height / span_y - y)
    if drift > 1:
        raise AssertionError(f"pointer drift {drift:.6f}px, camera={rect}, input={geometry}")
    return drift


def verify(player, project, out, deadline):
    window = launch(player, project, out, deadline)
    drift = verify_camera(window["camera_rect"], read_json(out / "gesture.json"))
    fixed = window["fixed"]
    record = read_json(out / "record.json")
    compare(record, fixed["recording"], "window.recording")
    compare(None, fixed["error"], "window.error")
    compare("fixed_v1", record["mode"], "mode")
    initial = read_json(project / "project.json")["simulation"]["initial"]
    compare(initial, record["initial"], "record.initial")
    compare(100, initial["funds"], "initial funds")
    events = record["events"]
    compare(4, len(events), "only the released drag issues commands")
    at, stop = events[0]["at"], record["stop_tick"]
    if not 0 <= at < stop:
        raise AssertionError(f"submission {at} was not consumed before tick {stop}")
    commands = []
    built = dict(initial, count=4, version=4, funds=80, result=0, candidate=0)
    for seq, x in enumerate((6, 8, 10, 12), 1):
        anchor = cell(x, 8)
        event = dict(command(seq, at + 1, "place"), arg=anchor)
        compare(dict(at=at, **event), events[seq - 1], f"record event {seq}")
        commands.append({k: v for k, v in event.items() if k != "op"})
        for i in (x, x + 1):
            for j in (8, 9):
                built[f"owner/{cell(i, j)}"] = anchor + 1
    compare(stop, fixed["tick"], "window.tick")
    compare(stop, len(fixed["trace"]), "trace length")
    for tick, row in enumerate(fixed["trace"], 1):
        calls = commands if tick == at + 1 else []
        expected = dict(session=1, tick=tick, commands=calls, command_calls=len(calls),
                        tick_calls=1, state=initial if tick <= at else built)
        compare(expected, row, f"trace[tick={tick}]")
    compare(built, fixed["state"], "window.state")
    playback = launch(player, project, out, deadline, replay=True)["fixed"]
    for field in ("recording", "session", "tick", "trace", "state", "error"):
        compare(fixed[field], playback[field], "replay." + field)
    print(f"four buildings at tick {at + 1}, replay through {stop}, anchor drift {drift:.6f}px")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("player", "project", "out"):
        parser.add_argument("--" + option, required=True, type=Path)
    args = parser.parse_args()
    if sys.platform != "win32":
        parser.error("an interactive Windows desktop is required")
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
        timed(times, "V03.window", verify, player, project, out, START_NS + LIMIT_NS - 300_000_000)
        success = True
    finally:
        passed = finish(times, "verify_camera_window.py", START_NS, "PASS" if success else "FAIL")
        write_json(out / "timings.json", times)
    if not passed:
        raise SystemExit("verify_camera_window.py exceeded 10.000 seconds")


if __name__ == "__main__":
    main()
