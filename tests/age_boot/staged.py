"""Exercise one staged AGE desktop startup on Windows. Use prebuilt debug tools."""
from time import perf_counter, sleep

START = perf_counter()

import argparse
from contextlib import contextmanager
import ctypes as c
from ctypes import wintypes as w
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from check import TITLE, project, swatch, write_json


FAILURES = {
    "bad-project": ("project", "game2d.project"),
    "bad-pck": ("source", "broken.pck", "invalid AGEPCK01 header"),
    "missing": ("atlases", "swatch.png"),
    "corrupt": ("atlases", "swatch.png", "invalid: PNG"),
    "dimensions": ("upload", "atlas dimensions mismatch for sample: 2x2 != 4x2"),
}
# Deliberately absent inputs. The CLI must diagnose the conflicting flags first.
STAGED = "--staged-loading"
REQUIRED = "--staged-loading requires --window"
ARGS = {
    "no-window": ([STAGED, "--project", "absent"], REQUIRED),
    "no-source": (["--window", STAGED], REQUIRED),
    "both": (["--window", STAGED, "--project", "absent", "--pck", "absent.pck"],
             "cannot pass both --project and --pck"),
    "script": (["--window", STAGED, "--project", "absent", "--script", "x"], REQUIRED),
    "replay": (["--window", STAGED, "--project", "absent", "--replay", "x"],
               "--replay cannot be combined"),
    "no-staged": (["--window", "--project", "absent"], "--loading-report requires"),
    "alias-record": (["--window", STAGED, "--project", "absent", "--record", "./LOADING.json"],
                     "separate output file"),
    "same-report": (["--window", STAGED, "--project", "absent", "--report", "loading.json"],
                    "separate output file"),
}
CASES = ["directory", "pck", "resize", "cancel", *FAILURES, *ARGS]
CPU_STAGES = ("source", "project", "map", "atlases", "zones")


def remaining():
    return max(0, START + 8.8 - perf_counter())  # Reserve time for reaping and cleanup.


def require(ok, detail):
    if not ok:
        raise AssertionError(detail)


def prepare(root, args):
    """Return the source arguments, expected title and optional file to stall."""
    if args.external_project:
        path = args.external_project.resolve(strict=True)
        title = json.loads((path / "project.json").read_bytes())["title"]
        return ["--project", path], title, None
    case = args.case
    if case == "bad-pck":
        pack = root / "broken.pck"
        pack.write_bytes(b"broken header")
        return ["--pck", pack], TITLE, None

    src = root / "source"
    project(src)
    doc = src / "project.json"
    stall = None
    if case == "pck":
        export = write_json(root / "export.json", [
            {"op": "export_pck", "title": TITLE, "platform": "desktop_win64",
             "entry_point": "project.json", "out_pck": "boot.pck", "out_manifest": "manifest.json"}
        ])
        subprocess.run([args.studio, "--work-dir", src, "--script", export, "--out-dir", root,
                        "--report", root / "exported.json"], cwd=root, check=True,
                       stdout=subprocess.DEVNULL, timeout=remaining())
        pack = root / "boot.pck"
        print("PCK sha256", sha256(pack.read_bytes()).hexdigest())
        shutil.rmtree(src)  # No directory fallback or loose texture.
        return ["--pck", pack], TITLE, pack
    if case == "directory":
        stall = doc
    elif case in ("resize", "cancel"):
        stall = src / "wait.png"
        stall.write_bytes(swatch(200))
        data = json.loads(doc.read_bytes())
        data["extra_atlases"] = {"wait": stall.name}
        write_json(doc, data)
    elif case == "bad-project":
        doc.write_bytes(b"{")
    elif case == "missing":
        (src / "swatch.png").unlink()
    elif case == "corrupt":
        body = b"truncated"
        (src / "swatch.png").write_bytes(body)
        tileset = src / "tileset.json"
        data = json.loads(tileset.read_bytes())
        data["atlases"][0]["sha256"] = sha256(body).hexdigest()
        write_json(tileset, data)
    elif case == "dimensions":
        tileset = src / "tileset.json"
        data = json.loads(tileset.read_bytes())
        data["atlases"][0]["width"] = 4
        write_json(tileset, data)
    return ["--project", src], TITLE, stall


def bind(lib, name, result, *args):
    fn = getattr(lib, name)
    fn.restype, fn.argtypes = result, args
    return fn


@contextmanager
def stall_open(path):
    """A local level-1 oplock signals a competing open and holds it until close."""
    if path is None:
        yield None
        return

    class Overlapped(c.Structure):
        _fields_ = [("internal", c.c_size_t), ("high", c.c_size_t),
                    ("offset", c.c_uint64), ("event", w.HANDLE)]

    kernel = c.WinDLL("kernel32", use_last_error=True)
    create = bind(kernel, "CreateFileW", w.HANDLE, w.LPCWSTR, w.DWORD, w.DWORD,
                  w.LPVOID, w.DWORD, w.DWORD, w.HANDLE)
    ioctl = bind(kernel, "DeviceIoControl", w.BOOL, w.HANDLE, w.DWORD, w.LPVOID,
                 w.DWORD, w.LPVOID, w.DWORD, w.LPDWORD, c.POINTER(Overlapped))
    result = bind(kernel, "GetOverlappedResult", w.BOOL, w.HANDLE, c.POINTER(Overlapped),
                  w.LPDWORD, w.BOOL)
    cancel = bind(kernel, "CancelIoEx", w.BOOL, w.HANDLE, c.POINTER(Overlapped))
    close = bind(kernel, "CloseHandle", w.BOOL, w.HANDLE)
    # GENERIC_READ, share all, OPEN_EXISTING, FILE_FLAG_OVERLAPPED. This handle
    # has a single outstanding operation, so it also serves as its wait object.
    handle = create(str(path), 0x80000000, 7, None, 3, 0x40000000, None)
    if handle == w.HANDLE(-1).value:
        raise c.WinError(c.get_last_error())
    op, count = c.byref(Overlapped()), c.byref(w.DWORD())

    def opening():
        if result(handle, op, count, False):
            return True
        if c.get_last_error() != 996:  # ERROR_IO_INCOMPLETE
            raise c.WinError(c.get_last_error())
        return False

    try:
        # FSCTL_REQUEST_OPLOCK_LEVEL_1 is granted as ERROR_IO_PENDING.
        if ioctl(handle, 0x90000, None, 0, None, 0, count, op) or c.get_last_error() != 997:
            raise c.WinError(c.get_last_error())
        try:
            yield opening
        finally:
            if cancel(handle, op):
                result(handle, op, count, True)  # Keep OVERLAPPED alive through cancellation.
    finally:
        close(handle)


class Window:
    def __init__(self, proc):
        self.proc = proc
        user = c.WinDLL("user32", use_last_error=True)
        bind(user, "SetThreadDpiAwarenessContext", w.HANDLE, w.HANDLE)(-4)
        self.find = bind(user, "FindWindowExW", w.HWND, w.HWND, w.HWND, w.LPCWSTR, w.LPCWSTR)
        self.owner = bind(user, "GetWindowThreadProcessId", w.DWORD, w.HWND, w.LPDWORD)
        self.visible = bind(user, "IsWindowVisible", w.BOOL, w.HWND)
        self.post = bind(user, "PostMessageW", w.BOOL, w.HWND, w.UINT, w.WPARAM, w.LPARAM)
        self.rect = bind(user, "GetClientRect", w.BOOL, w.HWND, c.POINTER(w.RECT))
        self.move = bind(user, "SetWindowPos", w.BOOL, w.HWND, w.HWND, c.c_int, c.c_int,
                         c.c_int, c.c_int, w.UINT)
        self.redraw = bind(user, "InvalidateRect", w.BOOL, w.HWND, c.POINTER(w.RECT), w.BOOL)
        self.hwnd = self.wait(lambda: self.named("Loading"), "visible startup window")
        print(f"PID={proc.pid} loading HWND={self.hwnd}")

    def wait(self, probe, what):
        while remaining() > 0 and self.proc.poll() is None:
            value = probe()
            if value:
                return value
            sleep(0.01)
        raise RuntimeError(f"waiting for {what}, exit={self.proc.poll()}")

    def named(self, title):
        hwnd, pid = None, w.DWORD()
        while hwnd := self.find(None, hwnd, None, f"AGE 2D — {title}"):
            if (self.owner(hwnd, c.byref(pid)) and pid.value == self.proc.pid
                    and self.visible(hwnd)):
                return hwnd

    def size(self):
        rect = w.RECT()
        if not self.rect(self.hwnd, c.byref(rect)):
            raise c.WinError(c.get_last_error())
        return [rect.right, rect.bottom]

    def resize(self, width, height):
        require(self.named("Loading") == self.hwnd, "lost loading window")
        old = self.size()
        # Async, no activation, no move, preserve Z order.
        if not self.move(self.hwnd, None, 0, 0, width, height, 0x4016):
            raise c.WinError(c.get_last_error())
        self.wait(lambda: self.size() != old, "WM_SIZE during loading")
        return self.size()

    def close(self, title):
        require(self.named(title) == self.hwnd, "child window changed before WM_CLOSE")
        if not self.post(self.hwnd, 0x0010, 0, 0):
            raise c.WinError(c.get_last_error())

    def handoff(self, title):
        hwnd = self.wait(lambda: self.named(title), "project title")
        print(f"project HWND={hwnd} client={self.size()}")
        require(hwnd == self.hwnd, "project replaced the loading window")
        if not self.redraw(hwnd, None, False):
            raise c.WinError(c.get_last_error())
        sleep(0.3)
        size = self.size()
        self.close(title)
        return size


def check_worker(case, rows, worker):
    start = next(r for r in rows if r["event"] == "start_io")
    previous = start
    keys = ("stage", "completed", "total", "percent")
    observed = {tuple(start[k] for k in keys): start["elapsed_us"]}
    for item in worker:
        require(previous["elapsed_us"] <= item["elapsed_us"] <= rows[-1]["elapsed_us"]
                and previous["percent"] <= item["percent"] < 100
                and item["stage"] in CPU_STAGES, (previous, item))
        observed[tuple(item[k] for k in keys)] = item["elapsed_us"]
        previous = item
    if case == "bad-pck":
        require(not worker, worker)
    else:
        require(worker and worker[0]["stage"] == "source", worker)
        print(f"start_io={start['elapsed_us']}us source={worker[0]['elapsed_us']}us")
    # A shown CPU milestone must already have happened on the worker.
    for row in rows:
        if row["stage"] in CPU_STAGES:
            require(observed[tuple(row[k] for k in keys)] <= row["elapsed_us"], row)


def check_trace(case, trace, sizes, client):
    outcome = "failed" if case in FAILURES else "cancelled" if case == "cancel" else "ready"
    rows = trace["events"]
    print("trace", " ".join(f"{r['event']}/{r['stage']}={r['percent']}@{r['elapsed_us']}"
                            for r in rows))
    require(trace["version"] == 1 and trace["outcome"] == outcome, trace)
    events = [r["event"] for r in rows if r["event"] != "resize"]
    require(events[:3] == ["window_created", "present", "start_io"]
            and events.count("start_io") == 1 and events[-1] == outcome, events)
    require([r["event"] for r in rows if r["event"] in ("failed", "ready", "cancelled")]
            == [outcome], events)
    check_worker(case, rows, trace["worker"])
    stages = ["window", *CPU_STAGES, "upload", "session", "frame"]
    last = FAILURES[case][0] if case in FAILURES else "atlases" if case == "cancel" else "frame"
    shown = [r["stage"] for r in rows if r["event"] == "present"]
    require([name for name, _ in groupby(shown)] == stages[:stages.index(last) + 1], shown)
    require(rows[0]["percent"] == 0 and rows[0]["elapsed_us"] >= 0, rows[0])
    built = False
    for i, row in enumerate(rows):
        if i:
            prev = rows[i - 1]
            require(row["elapsed_us"] >= prev["elapsed_us"]
                    and row["percent"] >= prev["percent"], (prev, row))
        require(0 <= row["completed"] <= row["total"] and row["total"] > 0, row)
        if row["event"] == "session_built":
            built = True
        require(row["fixed_tick"] == (0 if built and case != "external" else None), row)
        if row["event"] in ("project_frame", "ready"):
            require(row["stage"] == "ready" and row["percent"] == 100, row)
        else:
            require(0 <= row["percent"] < 100 and row["stage"] != "ready", row)
    require(events.count("session_built") == int(last == "frame"), events)
    if sizes:
        # Both WM_SIZE events were sent while the second atlas open was pending.
        observed = [r for r in rows if r["event"] == "resize" and r["size"] in sizes]
        require([r["size"] for r in observed] == sizes, observed)
        require(observed[-1]["elapsed_us"] - observed[0]["elapsed_us"] >= 100_000, observed)
        for row in observed:
            require((row["stage"], row["completed"], row["total"], row["percent"])
                    == ("atlases", 1, 2, 52), row)
        if client:
            require(client == sizes[-1], (client, sizes))

    if outcome == "ready":
        require(events[-2:] == ["project_frame", "ready"] and events.count("project_frame") == 1,
                events)
        require(rows[-2]["size"] == client == rows[-1]["size"], rows[-2:])
        for stage in (*CPU_STAGES, "upload"):
            done = [r for r in rows if r["stage"] == stage and r["event"] == "present"]
            require(done[0]["completed"] == 0 and done[-1]["completed"] == done[-1]["total"]
                    and done[0]["percent"] < done[-1]["percent"], done)
    else:
        require("project_frame" not in events and rows[-1]["stage"] == last, rows[-1])
    if outcome == "failed":
        require(trace["error"].startswith(f"startup/{last}:")
                and all(token in trace["error"] for token in FAILURES[case][1:]), trace["error"])
    else:
        require(trace["error"] is None, trace["error"])


def check_fixed(report, record, budget):
    data = json.loads(report.read_bytes())
    fixed = data["fixed"]
    ticks = fixed["tick"]
    recorded = json.loads(record.read_bytes())
    require(recorded == fixed["recording"] and recorded["mode"] == "fixed_v1"
            and recorded["project"] == TITLE and recorded["stop_tick"] == ticks
            and not recorded["events"], recorded)
    require(not data["ui_actions_triggered"] and fixed["error"] is None and not fixed["paused"]
            and fixed["session"] == 1 and ticks >= 2 and ticks == len(fixed["trace"])
            and fixed["state"] == {"ack": 0}, fixed)
    for step, row in enumerate(fixed["trace"], 1):
        require(row == {"session": 1, "tick": step, "commands": [], "command_calls": 0,
                        "tick_calls": 1, "state": {"ack": 0}}, row)
    # Include capped time debt. Resetting only the tick count at handoff would
    # still leak the startup delay into the first feed of the 60 Hz clock.
    fed_ns = ticks * 16_666_667 + fixed["dropped_ns"] + fixed["remainder_ns"]
    require(fed_ns <= budget * 1e9, f"startup time leaked: {fed_ns} ns > {budget:.9f} s")
    print(f"project_frame tick=0 final tick={ticks} fed_ns={fed_ns} content={recorded['content']}")


def run(root, args):
    case = args.case
    loading, report, record = root / "loading.json", root / "report.json", root / "record.json"
    print(f"case={case} player={args.player}")
    if case in ARGS:
        flags, diagnostic = ARGS[case]
        prep = perf_counter() - START
        result = subprocess.run([args.player, *flags, "--loading-report", loading.name], cwd=root,
                                capture_output=True, encoding="utf-8", errors="replace",
                                timeout=remaining())
        print(f"exit={result.returncode} {result.stderr.strip()}")
        require(result.returncode == 2 and diagnostic in result.stderr
                and not loading.exists() and not report.exists(), result)
        return prep

    source, title, stall = prepare(root, args)
    cmd = [args.player, *source, "--window", STAGED, "--loading-report", loading,
           "--out-dir", root, "--report", report]
    if case != "external":
        cmd.extend(["--record", record])
    sizes, client, proc = [], None, None
    with (root / "player.log").open("w+b") as log:
        try:
            with stall_open(stall) as opening:
                start = perf_counter()
                proc = subprocess.Popen(cmd, cwd=root, stdin=subprocess.DEVNULL, stdout=log,
                                        stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
                window = Window(proc)
                if opening:
                    window.wait(opening, f"reader of {stall.name}")
                if case in ("resize", "cancel"):
                    sleep(0.5)  # Let the display consume queued milestones up to the blocked read.
                    sizes.append(window.resize(812, 508))
                    sleep(0.25)
                    sizes.append(window.resize(868, 548))
                    sleep(0.1)
                    print(f"blocked on {stall.name}, clients={sizes}")
                    require(not loading.exists(), "reported completion with an outstanding read")
                if case == "cancel":
                    window.close("Loading")
                    proc.wait(timeout=remaining())  # Must exit without releasing the atlas.
            if case not in FAILURES and case != "cancel":
                client = window.handoff(title)
            proc.wait(timeout=remaining())
        finally:
            if proc and proc.poll() is None:
                proc.kill()
                proc.wait(timeout=0.6)
            log.seek(0)
            output = log.read().decode(errors="replace")
            if proc and proc.returncode:
                print(output[-1000:])

    wall = perf_counter() - start
    print(f"exit={proc.returncode} child={wall:.9f}s")
    require(proc.returncode == int(case in FAILURES), proc.returncode)
    trace = json.loads(loading.read_bytes())
    check_trace(case, trace, sizes, client)
    if case in FAILURES:
        require(trace["error"] in output, output[-1000:])
    if client and case != "external":
        check_fixed(report, record, wall - trace["events"][-2]["elapsed_us"] / 1e6)
    else:
        require(not report.exists() and not record.exists(), "unexpected simulation output")
    return start - START


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--studio", type=Path, help="prebuilt PCK exporter for --case pck")
    parser.add_argument("--scratch", type=Path, help="local parent for disposable test inputs")
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--case", choices=CASES)
    which.add_argument("--external-project", type=Path, help="existing non-fixed project directory")
    args = parser.parse_args()
    if sys.platform != "win32":
        parser.error("requires Windows with an interactive desktop")
    if args.case == "pck" and not args.studio:
        parser.error("--case pck requires --studio")
    if args.external_project:
        args.case = "external"
    args.player = args.player.resolve(strict=True)
    if args.case == "pck":
        args.studio = args.studio.resolve(strict=True)
    with tempfile.TemporaryDirectory(dir=args.scratch, prefix="age-staged-") as tmp:
        prep = run(Path(tmp).resolve(), args)
        finished = perf_counter()
    print(f"prepare={prep:.9f}s exercise={finished - START - prep:.9f}s "
          f"cleanup={perf_counter() - finished:.9f}s")


if __name__ == "__main__":
    try:
        main()
    finally:
        elapsed = perf_counter() - START
        print(f"elapsed including cleanup {elapsed:.9f}s")
    if elapsed > 10:
        raise TimeoutError("staged startup exceeded 10 s")
    print("PASS")
