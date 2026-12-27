"""PLAN-005 V02. Send keyboard and mouse events only to the AGE test window."""
from time import perf_counter_ns

START = perf_counter_ns()

import ctypes as c
from ctypes import wintypes as w
import subprocess
import sys

from verify_camera_window import LEFT, position
from verify_fixed import compare, read_json, write_json
from verify_fixed_window import (WM_CLOSE, WM_KEYDOWN, WM_KEYUP, WM_LBUTTONDOWN, WM_LBUTTONUP,
                                 WM_MOUSEMOVE, WM_NCACTIVATE, WM_SETFOCUS, Window, remaining)
from verify_production import (EXTRA, STEP, add_site, delivered, line_state, main, playback,
                               queued, turned_row, verify_report)
from verify_world import cell

SCAN = {"1": 2, "2": 3, "3": 4, "4": 5, "Q": 16, "R": 19, "O": 24, "P": 25, "F": 33, "N": 49}
WM_PAINT = 0x000F


def exercise(win, out):
    win.post(WM_NCACTIVATE, 1)
    win.post(WM_SETFOCUS)
    rect = w.RECT()
    if not win.rect(win.hwnd, c.byref(rect)):
        raise c.WinError(c.get_last_error())
    width, height = rect.right, rect.bottom
    if min(width, height) <= 0:
        raise RuntimeError(f"empty client area {width}x{height}")
    sidebar = round(280 * min(width / 1024, height / 704))
    gestures = []

    def world(x, y):
        return [round((x + 0.5 - 8) * height / 20 + (width - sidebar) / 2),
                round((y + 0.5 - 8) * height / 20 + height / 2)]

    def key(k, count=1, repeat=False):
        gestures.append(dict(key=k, count=count, repeat=repeat))
        code = 1 | (SCAN[k] << 16)
        for _ in range(count):
            win.post(WM_KEYDOWN, ord(k), code)
            if repeat:
                win.post(WM_KEYDOWN, ord(k), code | (1 << 30))
            win.post(WM_KEYUP, ord(k), code | (3 << 30))

    def place(tool, start, end=None):
        key(tool)
        gestures.append(dict(start=start, end=end))
        first, last = position(*start), position(*(end or start))
        win.post(WM_MOUSEMOVE, 0, first)
        win.post(WM_LBUTTONDOWN, LEFT, first)
        if end:
            win.post(WM_MOUSEMOVE, LEFT, last)
        win.post(WM_LBUTTONUP, 0, last)
        key("N")
        win.delay(0.08, "paused placement " + tool)

    key("P")
    win.delay(0.12, "pause")
    # Give winit redraws in queue order between O and P. Under GPU load,
    # both keys can otherwise arrive before the next automatic paint.
    key("O")
    for _ in range(3):
        win.delay(0.08, "resume")
        win.post(WM_PAINT)
    key("P")
    key("Q", repeat=True)  # OS repeat must not rotate twice.
    place("2", world(6, 8), world(8, 8))
    place("3", world(10, 8))
    place("1", world(6, 6))     # No ore here.
    place("4", world(11, 9))    # Refund the depot via its lower-right tile.
    key("R")
    key("P")
    # Exercise actual single-step routing right through the first deposit.
    # Do not assume a particular frame or wall-clock rate during GPU startup.
    key("N", count=108)
    key("F")
    key("N")
    win.delay(0.12, "paused shipment")
    write_json(out / "gesture.json", dict(client=[width, height], sidebar=sidebar, gestures=gestures))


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
    return read_json(report)


def verify(run, project, initial, deadline):
    """Exercise the production hotkeys and mouse in a real Windows child and replay its recording."""
    report = launch(run.player, project, run.folder, deadline)
    record = read_json(run.folder / "record.json")
    compare(record, report["fixed"]["recording"], "window.recording")
    # Only the unpaused spans are variable. Rebuild the entire input stream
    # from their boundaries, including the session and sequence reset.
    pauses = [e["at"] for e in record["events"] if e["op"] == "pause"]
    compare(3, len(pauses), "pause count")
    start, first, second = pauses
    ship = second + 108
    stop = ship + 1
    if first <= start:
        raise AssertionError(f"resume at {start} did not advance (next pause={first})")
    depot = cell(10, 8)
    events = [
        dict(op="pause", at=start), dict(op="resume", at=start),
        dict(op="pause", at=first), queued(1, first, "turn"),
        *(queued(i, first, "belt", a) for i, a in enumerate(EXTRA, 2)), dict(at=first, **STEP),
        queued(5, first + 1, "depot", depot), dict(at=first + 1, **STEP),
        queued(6, first + 2, "drill", cell(6, 6)), dict(at=first + 2, **STEP),
        queued(7, first + 3, "remove", cell(11, 9)), dict(at=first + 3, **STEP),
        dict(op="reset_session", at=first + 4), dict(op="pause", at=second),
        *(dict(at=t, **STEP) for t in range(second, ship)),
        queued(1, ship, "ship", session=2), dict(at=ship, **STEP),
    ]

    def expected(data, session, t):
        if session == 2:
            return line_state(data, t, delivered(ship) if t > ship else 0)
        state = line_state(data, t)
        if t > first:
            turned_row(state)
        if t >= first + 2:
            removed = t == first + 4
            add_site(state, depot, 3, 12, removed)
            if removed:
                state.update(version=5)
            else:
                state.update(funds=51, alloy=14, count=13, version=4, capacity=32)
        if t == first + 3:
            state.update(result=9)
        return state

    verify_report(report, initial, events, [first + 4, stop], expected, paused=True)
    compare(0, report["builder"]["selected"], "reset restores drill tool")
    actual = launch(run.player, project, run.folder, deadline, replay=True)
    playback(report, actual, "replay")
    print(f"Paused at {pauses}, shipped {delivered(ship)}, replayed both sessions through tick {stop}")


if __name__ == "__main__":
    if sys.platform != "win32":
        raise SystemExit("an interactive Windows desktop is required")
    c.WinDLL("user32").SetThreadDpiAwarenessContext(c.c_void_p(-4))
    main(START, verify)
