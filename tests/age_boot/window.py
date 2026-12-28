"""Verify an AGE desktop window on an interactive Windows desktop."""
import argparse
import ctypes as c
from ctypes import wintypes as w
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter, sleep

from check import HERE, TITLE, project


def exercise(proc, deadline):
    api = c.WinDLL("user32", use_last_error=True)

    def bind(name, result, *args):
        fn = getattr(api, name)
        fn.restype, fn.argtypes = result, args
        return fn

    find = bind("FindWindowExW", w.HWND, w.HWND, w.HWND, w.LPCWSTR, w.LPCWSTR)
    owner = bind("GetWindowThreadProcessId", w.DWORD, w.HWND, c.POINTER(w.DWORD))
    visible = bind("IsWindowVisible", w.BOOL, w.HWND)
    ping = bind("SendMessageTimeoutW", c.c_ssize_t, w.HWND, w.UINT, w.WPARAM,
                w.LPARAM, w.UINT, w.UINT, c.POINTER(c.c_size_t))
    redraw = bind("InvalidateRect", w.BOOL, w.HWND, c.POINTER(w.RECT), w.BOOL)
    post = bind("PostMessageW", w.BOOL, w.HWND, w.UINT, w.WPARAM, w.LPARAM)

    def owned(hwnd):
        pid = w.DWORD()
        return hwnd and owner(hwnd, c.byref(pid)) and pid.value == proc.pid

    def guard(hwnd=None):
        if perf_counter() >= deadline:
            raise TimeoutError(f"window timeout for PID {proc.pid}")
        if proc.poll() is not None or (hwnd and not owned(hwnd)):
            raise RuntimeError(f"lost child window before WM_CLOSE, exit={proc.returncode}")

    hwnd = None
    while True:
        guard()
        hwnd = find(None, hwnd, None, f"AGE 2D — {TITLE}")
        if owned(hwnd) and visible(hwnd):
            break
        if not hwnd:
            sleep(0.02)

    # The window can become visible before GPU setup finishes. Wait for its
    # message loop (WM_NULL, SMTO_ABORTIFHUNG) and request two repaints.
    for _ in range(2):
        while True:
            guard(hwnd)
            if ping(hwnd, 0, 0, 0, 2, 100, None):
                break
        guard(hwnd)
        if not redraw(hwnd, None, False):
            raise c.WinError(c.get_last_error())
        sleep(0.25)
    guard(hwnd)
    if not post(hwnd, 0x0010, 0, 0):  # WM_CLOSE
        raise c.WinError(c.get_last_error())


def run(root, player, deadline):
    src, report = root / "source", root / "report.json"
    project(src)
    cmd = [player, "--project", src, "--window", "--report", report, "--out-dir", root]
    with (root / "player.log").open("w+b") as log:
        proc = subprocess.Popen(cmd, cwd=root, stdin=subprocess.DEVNULL, stdout=log,
                                stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            exercise(proc, deadline)
            if proc.wait(timeout=max(0, deadline - perf_counter())) or not report.is_file():
                raise RuntimeError(f"player exit={proc.returncode}, report={report.is_file()}")
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=0.5)
            if proc.returncode:
                log.seek(0)
                print(log.read()[-1000:].decode(errors="replace"), file=sys.stderr)

    data = json.loads(report.read_bytes())
    fixed = data["fixed"]
    ticks = fixed["tick"]
    # Window reports expose failures through fixed.error, not the headless counters.
    record = fixed["recording"]
    if (fixed["error"] is not None or fixed["paused"] or fixed["session"] != 1
            or record["project"] != TITLE or record["mode"] != "fixed_v1"
            or record["events"] or record["stop_tick"] != ticks
            or data["ui_actions_triggered"] or ticks < 2 or ticks != len(fixed["trace"])
            or fixed["state"] != {"ack": 0}):
        raise AssertionError(f"unexpected window report: {fixed!r}")
    for step, row in enumerate(fixed["trace"], 1):
        if row != {"session": 1, "tick": step, "commands": [], "command_calls": 0,
                   "tick_calls": 1, "state": {"ack": 0}}:
            raise AssertionError(f"unexpected tick: {row!r}")
    print(f"PID={proc.pid} exit=0 ticks={ticks} content={fixed['recording']['content']}")


if __name__ == "__main__":
    start = perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player", type=Path, required=True)
    args = parser.parse_args()
    if sys.platform != "win32":
        parser.error("requires Windows with an interactive desktop")
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        run(Path(tmp), args.player.resolve(), start + 8.5)
    elapsed = perf_counter() - start
    if elapsed > 10:
        raise TimeoutError(f"window check took {elapsed:.3f}s including cleanup")
    print(f"PASS including cleanup {elapsed:.3f}s")
