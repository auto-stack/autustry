"""Run one AGE TextureRect pixel, diagnostic or desktop presentation check."""
from time import perf_counter, sleep

START = perf_counter()

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from examples.catalog.build import build, write

CASES = ("legacy", "contain", "stretch", "clip", "missing", "outside",
         "hidden", "dynamic-error", "window-error", "staged-error")
WIDE = [(24, 130, 210), (25, 206, 212)]
# The second page has orange at (1,1) and the magenta sentinel at (1,2).
TALL = [(255, 160, 60), (148, 48, 184)]


def check(value, expected, key):
    if value != expected:
        raise AssertionError(f"{key}: got {value!r}, expected {expected!r}")


def prepare(root, case):
    project = build(root/"fixture", "vertical" if case == "clip" else "normal")
    doc = json.loads((project/"project.json").read_bytes())
    tree = doc["ui_tree"]
    icon, _, _, _, flux, *_ = tree["root"]["children"]
    tree["root"]["children"] = [icon, flux]
    icon["offset"] = [80, 16, 240, 116]
    kind = icon["kind"]
    kind["rect"] = [1, 1, 2, 1]
    if case != "legacy":
        tree["strict_textures"] = True
        kind["fit"] = "stretch" if case in ("stretch", "clip") else "contain"
    actions = [dict(op="capture", label="before")]
    del doc["auto_scripts"]
    if case in ("missing", "hidden"):
        kind["atlas"] = "absent"
        icon["visible"] = case != "hidden"
    elif case == "outside":
        kind["rect"] = [3, 1, 2, 1]
    elif case == "clip":
        # 196px inner height, scrolled 68px. The first source texel ends
        # at y=48, leaving 32px above the seam and 88px below it.
        kind["rect"] = [1, 1, 1, 2]
        del icon["offset"]
        icon["min_size"] = [160, 200]
        tree["root"]["children"] = [
            dict(id="scroll", offset=[80, 16, 250, 136],
                 kind=dict(type="scroll_container", scroll_y=68), children=[icon])]
    elif case in ("contain", "stretch") or case.endswith("-error"):
        tree["focused_id"] = "pick1"
        page = "absent" if case.endswith("-error") else "second"
        script = ('pub fn choose(ctx str) Str {\n'
                  '    if ctx.contains("event=ui_action:select.item.flux;") {\n'
                  f'        return "ui_set_tex|icon|{page}|1|1|1|2"\n'
                  '    }\n    return ""\n}\n')
        (project/"selection.at").write_text(script, encoding="utf8")
        doc["auto_scripts"] = dict(node_scripts=[
            dict(node_name="Preview", script="selection.at", on_ui_action="choose")])
        actions.extend([dict(op="ui_click", px=[552, 216]), dict(op="capture", label="after")])
    write(project/"project.json", doc)
    write(root/"actions.json", actions)
    return project, doc["title"]


def pixels(path, case, label):
    with Image.open(path) as image:
        frame = image.convert("RGB")
    check(frame.size, (640, 320), "viewport")
    # Compare the entire icon and its gutters, including both sides of
    # the color boundary, against independently specified pixel bounds.
    crop = frame.crop((400, 16, 560, 136))
    expected = Image.new("RGB", crop.size, frame.getpixel((390, 66)))
    if case == "clip":
        expected.paste(WIDE[0], (2, 0, 158, 32))
        expected.paste(WIDE[1], (2, 32, 158, 120))
    elif case != "hidden":
        after = label == "after"
        if case == "legacy":
            box = (32, 2, 128, 98)
        elif case == "stretch":
            box = (2, 2, 158, 98)
        else:
            box = (56, 2, 104, 98) if after else (2, 11, 158, 89)
        x, y, r, b = box
        if after:
            expected.paste(TALL[0], (x, y, r, 50))
            expected.paste(TALL[1], (x, 50, r, b))
        else:
            expected.paste(WIDE[0], (x, y, 80, b))
            expected.paste(WIDE[1], (80, y, r, b))
    check(ImageChops.difference(crop, expected).getbbox(), None, f"{label} differing bounds")


def confirm_in_owned_window(proc, title):
    # Use only the new player's window. Do not move the mouse or send
    # global input to another application while desktop tests run.
    import ctypes as c
    from ctypes import wintypes as w
    user = c.WinDLL("user32", use_last_error=True)
    find = user.FindWindowExW
    find.argtypes, find.restype = (w.HWND, w.HWND, w.LPCWSTR, w.LPCWSTR), w.HWND
    owner = user.GetWindowThreadProcessId
    owner.argtypes, owner.restype = (w.HWND, c.POINTER(w.DWORD)), w.DWORD
    post = user.PostMessageW
    post.argtypes, post.restype = (w.HWND, w.UINT, w.WPARAM, w.LPARAM), w.BOOL
    pid, hwnd = w.DWORD(), None
    while perf_counter() < START + 8 and proc.poll() is None:
        hwnd = find(None, hwnd, None, f"AGE 2D — {title}")
        if hwnd and owner(hwnd, c.byref(pid)) and pid.value == proc.pid:
            # VK_RETURN activates the focused Flux button.
            if not post(hwnd, 0x100, 13, 0x001C0001):
                raise c.WinError(c.get_last_error())
            return
        if not hwnd:
            sleep(.02)
    raise RuntimeError(f"no project window for PID {proc.pid}, exit={proc.poll()}")


def run(root, args):
    case = args.case
    project, title = prepare(root, case)
    desktop = case in ("window-error", "staged-error")
    cmd = [args.player, "--project", project]
    if desktop:
        cmd.extend(["--window"])
        if case == "staged-error":
            cmd.extend(["--staged-loading", "--loading-report", root/"boot.json"])
    else:
        cmd.extend(["--script", root/"actions.json", "--out-dir", root,
                    "--report", root/"report.json"])
    prepared = perf_counter()
    with (root/"log").open("w+b") as log:
        proc = subprocess.Popen(cmd, cwd=root, stdin=subprocess.DEVNULL, stdout=log,
                                stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            if desktop:
                confirm_in_owned_window(proc, title)
            proc.wait(timeout=max(.01, START+9.3-perf_counter()))
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=.4)
            log.seek(0)
            output = log.read().decode("utf8", errors="replace")
            if proc.returncode:
                print(output[-600:])
    if case in ("missing", "outside") or case.endswith("-error"):
        check(proc.returncode, 1, "strict failure exit")
        fields = ['texture_rect "icon"']
        if case == "outside":
            fields.extend(['atlas "first" (4x4)', "[3, 1, 2, 1]", "sprite frame outside image"])
        else:
            fields.extend(['missing atlas "absent"', "[1, 1, 1, 2]" if case.endswith("-error")
                           else "[1, 1, 2, 1]"])
        for field in fields:
            check(field in output, True, field)
        if case == "dynamic-error":
            pixels(root/"before.png", case, "before")
        if not desktop:
            check((root/("after.png" if case == "dynamic-error" else "before.png")).exists(),
                  False, "failed frame must not be saved")
        if case == "staged-error":
            boot = json.loads((root/"boot.json").read_bytes())
            check(boot["outcome"], "ready", "completed startup before rebind")
            check(boot["events"][-2]["event"], "project_frame", "presented first frame")
    else:
        check(proc.returncode, 0, "exit")
        report = json.loads((root/"report.json").read_bytes())
        check(report["script_error_count"], 0, "script errors")
        changed = case in ("contain", "stretch")
        check(report["ui_actions_triggered"], ["select.item.flux"] if changed else [], "actions")
        frames = report["captures"]
        check([f["label"] for f in frames], ["before", "after"] if changed else ["before"], "captures")
        for frame in frames:
            path = root/(frame["label"]+".png")
            check(sha256(path.read_bytes()).hexdigest(), frame["sha256"], "capture digest")
            pixels(path, case, frame["label"])
    print(f"prep {prepared-START:.7f} execution {perf_counter()-prepared:.7f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player", required=True, type=Path)
    parser.add_argument("--case", required=True, choices=CASES)
    args = parser.parse_args()
    args.player = args.player.resolve(strict=True)
    try:
        with tempfile.TemporaryDirectory(prefix="age-texture-") as tmp:
            run(Path(tmp).resolve(), args)
            done = perf_counter()
        print(f"cleanup {perf_counter()-done:.7f}")
    finally:
        elapsed = perf_counter()-START
        print(f"{args.case} including cleanup {elapsed:.7f}s")
    if elapsed > 10:
        raise TimeoutError(args.case)
