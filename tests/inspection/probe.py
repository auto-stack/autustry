"""Check the two fixed reference datasets using a prebuilt AGE player."""
from time import perf_counter

START = perf_counter()

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile

from PIL import Image


def require(ok, detail):
    if not ok:
        raise AssertionError(detail)


MINT, AMBER = (82, 222, 200), (254, 177, 87)
TRACK, PURPLE = (58, 72, 85), (206, 166, 240)
STATS = {
    "onset": dict(title="The Onset", cells="262,144", packed="47,020 B", size="512 x 512", used="45"),
    "aegis": dict(title="Aegis", cells="160,000", packed="43,467 B", size="400 x 400", used="41")
}
CLICKS = {"tab_art": [400, 144], "tab_layers": [95, 144], "tab_file": [241, 144],
          "sample_aegis": [850, 28], "sample_onset": [690, 28]}
CASES = {
    "layers": [],
    "regions": ["tab_file"],
    "sprites": ["tab_art"],
    "switch": ["tab_art", "sample_aegis", "tab_file", "sample_onset"],
    "escape": ["sample_aegis", "tab_file", "key_esc"],
    "repeat": ["sample_aegis", "tab_layers", "tab_art", "tab_art"],
}


def verify(path, sample, page):
    with Image.open(path) as img:
        require(img.size == (960, 540), img.size)
        def check(x, y, rgb):
            actual = img.getpixel((x, y))[:3]
            require(max(abs(a-b) for a, b in zip(actual, rgb)) <= 3, (path, x, y, actual, rgb))

        for name, x in [("onset", 689), ("aegis", 902)]:
            if name == sample:
                check(x, 44, AMBER)
            else:
                require(img.getpixel((x, 44))[0] < 120, "obsolete sample marker")
        for name, x in [("layers", 60), ("file", 240), ("art", 414)]:
            if name == page:
                check(x, 161, MINT)
            else:
                require(img.getpixel((x, 161))[1] < 140, "obsolete page marker")
        if page == "layers":
            check(445, 300, TRACK if sample == "onset" else MINT)
            check(445, 249, AMBER)
        elif page == "file":
            check(268, 345, PURPLE)
        else:
            check(445, 249, TRACK if sample == "onset" else AMBER)
            check(268, 345, (33, 44, 57))
    print(path.name, sample, page, sha256(path.read_bytes()).hexdigest())


def exercise(args, out):
    actions, frames = [], []
    sample, tab = "onset", "layers"
    for act in [None] + CASES[args.case]:
        if act == "key_esc":
            actions.append(dict(op="dispatch_ui_action", action=act))
            tab = "layers"
        elif act:
            actions.append(dict(op="ui_click", px=CLICKS[act]))
            kind, target = act.split("_")
            if kind == "sample":
                sample = target
            else:
                tab = target
        label = f"step{len(frames)}"
        actions.append(dict(op="capture", label=label))
        frames.append((out / (label + ".png"), sample, tab))
    script, report = out / "script.json", out / "report.json"
    script.write_text(json.dumps(actions), encoding="utf-8")
    source = ["--pck", args.pck] if args.pck else ["--project", args.project]
    ready = perf_counter()
    subprocess.run([args.player, *source, "--script", script, "--out-dir", out, "--report", report],
                   cwd=out, check=True, timeout=max(.1, 8.75 - (ready - START)))
    result = json.loads(report.read_bytes())
    require(result["script_error_count"] == 0 and result["last_script_error"] is None,
            result["last_script_error"])
    require(result["ui_actions_triggered"] == CASES[args.case], result["ui_actions_triggered"])
    require(result["script_kv"] == dict(sample=sample, tab=tab, **STATS[sample]), result["script_kv"])
    for frame in frames:
        verify(*frame)
    return ready


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    path = lambda s: Path(s).resolve(strict=True)
    parser.add_argument("--player", type=path, required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--pck", type=path)
    group.add_argument("--project", type=path)
    parser.add_argument("--case", choices=CASES, required=True)
    parser.add_argument("--out", type=Path, help="keep frames in a new directory")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="inspection-") as temp:
        root = Path(temp)
        if args.out:
            root = args.out.resolve()
            root.mkdir(parents=True)
        ready = exercise(args, root)
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(prep=ready-START, exercise=checked-ready, cleanup=end-checked, total=end-START)))
    require(end - START <= 10, "budget exceeded")
