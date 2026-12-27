"""PLAN-001 V06/V08 on Windows. Use a built player and an interactive desktop.

python -B tools/verify_fixed_window.py --player PATH [--case v06|v08] [--out DIR]

Send Win32 messages only to the AGE window of the child started by this test.
No foreground activation, cursor movement, global input or build commands.
"""
from time import perf_counter_ns

START_NS = perf_counter_ns()

import argparse
import ctypes as c
from ctypes import wintypes as w
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

from verify_fixed import (
    LIMIT_NS, command, compare, finish, read_json, sha256, stage_probe, timed, write_json,
)


OUT = Path(__file__).resolve().parents[1] / "out" / "verify-fixed-window"
WM_CLOSE, WM_NCACTIVATE, WM_SETFOCUS, WM_KILLFOCUS = 0x10, 0x86, 7, 8
WM_KEYDOWN, WM_KEYUP = 0x100, 0x101
WM_MOUSEMOVE, WM_LBUTTONDOWN, WM_LBUTTONUP = 0x200, 0x201, 0x202


def remaining(deadline, stage):
    seconds = (deadline - perf_counter_ns()) / 1e9
    if seconds <= 0:
        raise TimeoutError(f"10s budget exhausted at {stage}")
    return seconds


class Window:
    def __init__(self, proc, title, deadline):
        self.proc, self.deadline = proc, deadline
        self.hwnd = None
        api = c.WinDLL("user32", use_last_error=True)

        def bind(name, result, *args):
            fn = getattr(api, name)
            fn.restype, fn.argtypes = result, args
            return fn

        enum_proc = c.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
        enumerate_windows = bind("EnumWindows", w.BOOL, enum_proc, w.LPARAM)
        visible = bind("IsWindowVisible", w.BOOL, w.HWND)
        get_title = bind("GetWindowTextW", c.c_int, w.HWND, w.LPWSTR, c.c_int)
        self.owner = bind("GetWindowThreadProcessId", w.DWORD, w.HWND, c.POINTER(w.DWORD))
        self.rect = bind("GetClientRect", w.BOOL, w.HWND, c.POINTER(w.RECT))
        self.send = bind("PostMessageW", w.BOOL, w.HWND, w.UINT, w.WPARAM, w.LPARAM)
        ping = bind("SendMessageTimeoutW", c.c_ssize_t, w.HWND, w.UINT, w.WPARAM,
                    w.LPARAM, w.UINT, w.UINT, c.POINTER(c.c_size_t))

        @enum_proc
        def match(hwnd, _):
            if self.owned(hwnd) and visible(hwnd):
                caption = c.create_unicode_buffer(256)
                get_title(hwnd, caption, len(caption))
                if caption.value.startswith(f"AGE 2D — {title}"):
                    self.hwnd = hwnd
            return True

        while not self.hwnd:
            self.delay(0.02, f"locating child PID {proc.pid} / {title!r}")
            if not enumerate_windows(match, 0):
                raise c.WinError(c.get_last_error())
        # A visible HWND can precede GPU setup. Probe only this child with
        # WM_NULL, bounded by SMTO_ABORTIFHUNG, before posting real events.
        while True:
            self.check("waiting for the window message loop")
            timeout_ms = max(1, min(100, int(remaining(deadline, "WM_NULL") * 1000)))
            if ping(self.hwnd, 0, 0, 0, 2, timeout_ms, None):
                break
        self.delay(0.25, "initial redraw")
        # The first swapchain presentation can block for pipeline creation
        # after the initial WM_NULL response. Wait through that frame as well.
        while not ping(self.hwnd, 0, 0, 0, 2, 100, None):
            self.check("first presentation")
        self.delay(0.15, "first presentation complete")

    def owned(self, hwnd):
        pid = w.DWORD()
        return self.owner(hwnd, c.byref(pid)) and pid.value == self.proc.pid

    def check(self, stage):
        remaining(self.deadline, stage)
        if self.proc.poll() is not None:
            raise RuntimeError(f"player exited {self.proc.returncode} before WM_CLOSE at {stage}")
        if self.hwnd and not self.owned(self.hwnd):
            raise RuntimeError(f"lost the test child's HWND at {stage}")

    def delay(self, seconds, stage):
        self.check(stage)
        time.sleep(min(seconds, remaining(self.deadline, stage)))
        self.check(stage)

    def post(self, msg, wp=0, lp=0):
        self.check(f"posting message {msg:#x}")
        if not self.send(self.hwnd, msg, wp, lp):
            raise c.WinError(c.get_last_error())

    def digit(self, repeat=False):
        # Scan code 02 is the top-row 1. Bit 30 marks a repeated keydown.
        code = 1 | (2 << 16)
        self.post(WM_KEYDOWN, 0x31, code)
        if repeat:
            self.post(WM_KEYDOWN, 0x31, code | (1 << 30))
        self.post(WM_KEYUP, 0x31, code | (3 << 30))

    def click(self, y):
        self.check("measuring the client area")
        rect = w.RECT()
        if not self.rect(self.hwnd, c.byref(rect)):
            raise c.WinError(c.get_last_error())
        width, height = rect.right, rect.bottom
        scale = min(width / 640, height / 360)  # canvas_items / keep
        if scale <= 0:
            raise RuntimeError(f"empty client area {width}x{height}")
        pos = (width // 2) | (round(height / 2 + (y - 180) * scale) << 16)
        self.post(WM_MOUSEMOVE, 0, pos)
        self.post(WM_LBUTTONDOWN, 1, pos)
        self.post(WM_LBUTTONUP, 0, pos)


def stage_modal(project):
    path = project / "hud.json"
    ui = read_json(path)
    ui["skin"] = {"modals": ["dialog"]}
    ui["root"]["children"].append({
        "id": "dialog", "anchor": "full_rect", "kind": {"type": "panel"},
        "children": [{
            "id": "dismiss", "focus_mode": "all", "offset": [180, 28, 460, 92],
            "kind": {"type": "button", "label": "Close", "action_id": "close_modal"},
        }],
    })
    write_json(path, ui)


def exercise(win):
    # winit checks both active and focused flags. These messages only change
    # the test window's local routing, even if another app has the foreground.
    win.post(WM_NCACTIVATE, 1)
    win.post(WM_SETFOCUS)
    win.digit()       # modal consumes the hotkey
    win.click(180)    # covered Triple button
    win.delay(0.12, "modal input")
    win.click(60)     # local close_modal
    win.digit(repeat=True)
    win.click(180)
    win.delay(0.15, "first key and button")
    win.post(WM_KILLFOCUS)
    win.digit()       # ignored during loss of focus
    win.delay(0.12, "unfocused input")
    win.post(WM_SETFOCUS)
    win.click(180)
    win.digit()
    win.delay(0.35, "second button and key")


def launch(player, folder, deadline, *, replay=False, fault=False):
    name = "replay" if replay else "window"
    project = folder / "project"
    recording = folder / "record.json"
    report = folder / f"{name}.json"
    cmd = [player, "--project", project, "--report", report, "--out-dir", folder / "frames"]
    cmd += ["--replay", recording] if replay else ["--window", "--record", recording]
    log = folder / f"{name}.log"
    remaining(deadline, f"starting {name}")
    with log.open("wb") as output:
        proc = subprocess.Popen(cmd, cwd=folder, stdin=subprocess.DEVNULL, stdout=output,
                                stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            if not replay:
                title = read_json(project / "project.json")["title"]
                win = Window(proc, title, deadline)
                if fault:
                    win.delay(0.75, "failed step 3 must remain frozen until WM_CLOSE")
                else:
                    exercise(win)
                win.post(WM_CLOSE)
            try:
                code = proc.wait(timeout=remaining(deadline, f"waiting for {name} exit"))
            except subprocess.TimeoutExpired:
                raise TimeoutError(f"{name} did not exit, see {log}") from None
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=0.2)
    compare(1 if fault else 0, code, f"{name} exit code (see {log})")
    return read_json(report)


def verify_trace(source, fixed, stop, events):
    """Reconstruct every expected step from the original submission boundaries."""
    compare(1, fixed["session"], f"{source}.session")
    compare(stop, fixed["tick"], f"{source}.tick")
    compare(stop, len(fixed["trace"]), f"{source}.trace length")
    q = 0
    for tick, row in enumerate(fixed["trace"], 1):
        commands = []
        for event in events:
            if event["at"] != tick - 1:
                continue
            commands.append({k: event[k] for k in ("session", "seq", "target_tick", "action")})
            q = q + 2 if event["action"] == "add2" else q * 3
        q += 1
        expected = dict(session=1, tick=tick, commands=commands, command_calls=len(commands),
                        tick_calls=1, state={"q": q})
        compare(expected, row, f"{source}.trace[tick={tick}]")
    compare({"q": q}, fixed["state"], f"{source}.state")


def verify_fault(player, folder, deadline):
    # Without prequeued commands the probe reaches q=2 before the third tick.
    stage_probe(folder / "project", fault=True, fault_q=2)
    fixed = launch(player, folder, deadline, fault=True)["fixed"]
    verify_trace("fault", fixed, 2, [])
    error = fixed["error"]
    for key, value in (("tick", 3), ("node", "Probe"), ("hook", "on_fixed_tick"),
                       ("staged", {"q": 2})):
        compare(value, error[key], f"fault.error.{key}")
    if not re.search(r"div(?:ision)?[- ]?by[- ]?zero", error["message"], re.I):
        raise AssertionError(f"expected AutoVM division by zero, got {error['message']!r}")
    return f"frozen tick=2, q=2, error={error['message']}"


def verify_input(player, folder, deadline):
    stage_modal(stage_probe(folder / "project"))
    desktop = launch(player, folder, deadline)
    compare(["close_modal", "triple", "triple"], desktop["ui_actions_triggered"],
            "window.ui_actions_triggered")
    record = read_json(folder / "record.json")
    compare(record, desktop["fixed"]["recording"], "window.recording")
    compare("fixed_v1", record["mode"], "record.mode")
    compare(1, record["version"], "record.version")
    compare({}, record["initial"], "record.initial")
    if not record["project"] or not record["content"]:
        raise AssertionError("missing project or content fingerprint")
    stop, events = record["stop_tick"], record["events"]
    compare(["add2", "triple", "triple", "add2"], [e["action"] for e in events], "record.actions")
    prev = 0
    for seq, event in enumerate(events, 1):
        at = event["at"]
        if not prev <= at < stop:
            raise AssertionError(f"record event {seq}: at={at}, previous={prev}, stop={stop}")
        prev = at
        compare(dict(at=at, **command(seq, at + 1, event["action"])), event, f"record event {seq}")
    compare(None, desktop["fixed"]["error"], "window.error")
    verify_trace("window", desktop["fixed"], stop, events)
    replay = launch(player, folder, deadline, replay=True)["fixed"]
    compare(None, replay["error"], "replay.error")
    compare(record, replay["recording"], "replay.recording")
    verify_trace("replay", replay, stop, events)
    return f"ticks={stop}, q={replay['state']['q']}, targets={[e['target_tick'] for e in events]}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player", type=Path, required=True)
    cases = {"v06": verify_fault, "v08": verify_input}
    parser.add_argument("--case", choices=cases)
    parser.add_argument("--out", type=Path, default=OUT, help="parent of a new evidence directory")
    args = parser.parse_args()
    if sys.platform != "win32":
        parser.error("an interactive Windows desktop is required")
    player = args.player.resolve(strict=True)
    # Match winit physical client pixels on scaled desktops. Thread-local.
    c.WinDLL("user32").SetThreadDpiAwarenessContext(c.c_void_p(-4))
    args.out.mkdir(parents=True, exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix="fixed-window-", dir=args.out)).resolve()
    print(f"Evidence: {root}", flush=True)
    selected = [args.case] if args.case else list(cases)
    times = {name: {"status": "NOT_RUN"} for name in selected}
    success = False
    try:
        write_json(root / "inputs.json", {"argv": sys.argv, "python": sys.version,
                   "player": str(player), "player_sha256": sha256(player), "cases": selected})
        for name in selected:
            # Reserve time for terminating a stuck child and writing evidence.
            deadline = START_NS + LIMIT_NS - 300_000_000
            detail = timed(times, name, cases[name], player, root / name, deadline)
            print(f"{name} {detail}", flush=True)
        success = True
    finally:
        passed = finish(times, "verify_fixed_window.py", START_NS, "PASS" if success else "FAIL")
        write_json(root / "timings.json", times)
    if not passed:
        raise SystemExit("verify_fixed_window.py exceeded 10.000 seconds")


if __name__ == "__main__":
    main()
