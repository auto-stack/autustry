"""Drive a single staged Windows client using only its own HWND. See README.md."""
from time import perf_counter, sleep

START = perf_counter()

import argparse
import ctypes as c
from ctypes import wintypes as w
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "age_boot"))
from staged import Window, bind, check_trace, remaining, require

user = c.WinDLL("user32", use_last_error=True)
gdi = c.WinDLL("gdi32", use_last_error=True)
get_dc = bind(user, "GetDC", w.HDC, w.HWND)
release = bind(user, "ReleaseDC", w.INT, w.HWND, w.HDC)
paint = bind(user, "PrintWindow", w.BOOL, w.HWND, w.HDC, w.UINT)
memory = bind(gdi, "CreateCompatibleDC", w.HDC, w.HDC)
bitmap = bind(gdi, "CreateCompatibleBitmap", w.HBITMAP, w.HDC, w.INT, w.INT)
select = bind(gdi, "SelectObject", w.HANDLE, w.HDC, w.HANDLE)
delete = bind(gdi, "DeleteObject", w.BOOL, w.HANDLE)
delete_dc = bind(gdi, "DeleteDC", w.BOOL, w.HDC)
get_pixel = bind(gdi, "GetPixel", w.DWORD, w.HDC, w.INT, w.INT)


class Player(Window):
    def owns_client(self):
        return self.proc.poll() is None and self.named("Autustry") == self.hwnd

    def point(self, x, y):
        width, height = self.client
        scale = min(width / 960, height / 540)
        return round(width / 2 + (x - 480) * scale), round(height / 2 + (y - 270) * scale)

    def sample(self, x, y):
        # Direct GetPixel on the window DC can return the initial swapchain
        # buffer after handoff. Ask DWM for this child's current client image.
        require(self.owns_client(), "lost game window")
        hdc = get_dc(self.hwnd)
        dc = memory(hdc)
        bit = bitmap(hdc, *self.client)
        old = select(dc, bit)
        try:
            require(hdc and dc and bit and old, "cannot allocate client surface")
            require(paint(self.hwnd, dc, 3), "PrintWindow failed")  # CLIENTONLY | RENDERFULLCONTENT
            value = get_pixel(dc, *self.point(x, y))
            require(value != 0xffffffff, "pixel outside client")
            return tuple((value >> shift) & 255 for shift in (0, 8, 16))
        finally:
            select(dc, old)
            delete(bit)
            delete_dc(dc)
            release(self.hwnd, hdc)

    def check(self, label, x, y, color):
        while remaining() > 0:
            actual = self.sample(x, y)
            if all(abs(a - b) <= 8 for a, b in zip(actual, color)):
                print(label, actual, perf_counter() - START, flush=True)
                return
            sleep(.01)
        raise TimeoutError(label)

    def gesture(self, *events):
        # Post a contiguous gesture. Never move the desktop cursor, activate
        # another window or disable the player's leave/focus cancellation.
        require(self.owns_client(), "lost game window before mouse input")
        for msg, flags, x, y in events:
            u, v = self.point(x, y)
            require(self.post(self.hwnd, msg, flags, u + (v << 16)), "PostMessage failed")

    def click(self, x, y):
        self.gesture((0x200, 0, x, y), (0x201, 1, x, y), (0x202, 0, x, y))


def exercise(win):
    win.wait(win.owns_client, "project title on original HWND")
    win.client = win.size()
    print("client", win.client, flush=True)
    win.check("home", 69, 158, (255, 242, 209))
    win.click(160, 264)
    win.check("choose", 160, 193, (217, 152, 88))
    win.click(188, 225)
    win.check("detail", 370, 265, (217, 152, 88))
    win.click(620, 450)
    win.check("entered", 480, 270, (255, 210, 118))
    win.click(480, 270)
    win.check("picked", 430, 220, (255, 246, 154))
    win.gesture((0x200, 0, 479, 270), (0x207, 16, 479, 270),
                (0x200, 16, 599, 270), (0x208, 0, 599, 270))
    win.check("pan", 600, 270, (255, 210, 118))
    win.check("marker moved", 550, 220, (255, 246, 154))
    win.gesture((0x200, 0, 600, 270), (0x20A, 120 << 16, 600, 270))
    win.check("zoom marker", 538, 208, (255, 246, 154))
    win.click(865, 38)
    win.check("home again", 69, 158, (255, 242, 209))
    win.close("Autustry")


def run(args, root):
    report = root / "loading.json"
    source = ["--pck", args.pck] if args.pck else ["--project", args.project]
    cmd = [args.player, "--window", "--staged-loading", *source, "--loading-report", report]
    prepared = perf_counter()
    with (root / "stderr.log").open("w+b") as errors:
        proc = subprocess.Popen(cmd, cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=errors, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            win = Player(proc)
            exercise(win)
            proc.wait(timeout=remaining())
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=.8)
        errors.seek(0)
        require(proc.returncode == 0, errors.read()[-800:])
    trace = json.loads(report.read_bytes())
    check_trace("external", trace, [], win.client)
    return prepared


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    path = lambda s: Path(s).resolve(strict=True)
    parser.add_argument("--player", type=path, required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--pck", type=path)
    group.add_argument("--project", type=path)
    with tempfile.TemporaryDirectory(prefix="autustry-window-") as temp:
        prepared = run(parser.parse_args(), Path(temp))
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(prep=prepared-START, exercise=checked-prepared,
                          cleanup=end-checked, total=end-START)))
    require(end - START <= 10, "window check exceeded 10 seconds")
