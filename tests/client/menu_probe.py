"""One self-contained menu interaction per invocation, using a prebuilt AGE player."""
from time import perf_counter

START = perf_counter()

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image


def click(x, y):
    return dict(op="ui_click", px=[x, y])


def shot(label):
    return dict(op="capture", label=label)


def dispatch(action):
    return dict(op="dispatch_ui_action", action=action)


ESC = dispatch("key_esc")
TAB = dict(op="ui_focus_move", dir=[1, 0])
ENTER = dict(op="ui_confirm")
OPEN = click(160, 264)
PREFS = click(160, 332)
CYCLE = click(480, 279)
MESA = click(188, 225)
DELTA = click(710, 229)
CASES = {
    # Compare repeated visits and direct hits on previews, not only on their captions.
    "roundtrip": ([OPEN, shot("list"), MESA, shot("mesa"), click(330, 448), click(197, 432),
                   OPEN, DELTA, shot("delta"), ESC, ESC, shot("home")],
                  ["browse", "select.mesa", "back", "back", "browse", "select.delta",
                   "key_esc", "key_esc"], "home", "none", "Dawn"),
    # Stop one level earlier. Returning all the way home also clears candidate
    # and would otherwise hide a stale selection after dismissing the preview.
    "cancel": ([OPEN, MESA, shot("mesa"), click(330, 448), shot("list")],
               ["browse", "select.mesa", "back"], "maps", "none", "Dawn"),
    "settings": ([PREFS, CYCLE, shot("night"), click(338, 342), shot("darkHome"),
                  # Restore the same focus before comparing alpha-blended text.
                  PREFS, dict(op="ui_focus_move", dir=[0, 0]), shot("reopen"),
                  CYCLE, shot("dawn"), ESC],
                 ["settings", "cycle", "back", "settings", "cycle", "key_esc"],
                 "home", "none", "Dawn"),
    # These actions exercise the focus and confirmation routes used by Tab/Enter.
    "keyboard": ([TAB, ENTER, ENTER, ESC, ENTER, TAB, ENTER, shot("delta")],
                 ["settings", "cycle", "key_esc", "browse", "select.delta"],
                 "detail", "delta", "Night"),
    "scaled": ([dict(op="set_viewport", width=800, height=600), click(157, 297),
                click(594, 268), shot("scaled"), ESC, ESC],
               ["browse", "select.delta", "key_esc", "key_esc"], "home", "none", "Dawn"),
    "idle": ([shot("start"), dict(op="step", steps=120), shot("home")],
             [], "home", "none", "Dawn"),
    # Try a direct stale action and real coordinates outside the modal. A click
    # on the only populated background tile (0, 0) is checked separately.
    "modal": ([PREFS, OPEN, click(30, 30), dispatch("select.delta"), shot("blocked")],
              ["settings", "select.delta"], "settings", "none", "Dawn"),
    "uncovered": ([click(30, 30)], [], "home", "none", "Dawn"),
}


def expect(actual, wanted, where):
    if actual != wanted:
        raise AssertionError(f"{where}: expected {wanted!r}, got {actual!r}")


def world_sensor(project, target):
    """Instrument the same project with a callback that catches a leaked click."""
    shutil.copytree(project, target)
    doc = json.loads((target/"project.json").read_bytes())
    binding, = doc["auto_scripts"]["node_scripts"]
    binding["on_tile_click"] = "sentinel"
    (target/"project.json").write_text(json.dumps(doc), encoding="utf8")
    with (target/binding["script"]).open("a", encoding="utf8") as f:
        f.write('\npub fn sentinel(ctx str) Str { return "kv_set|world|hit" }\n')


def read_capture(root, row):
    path = root/(row["label"]+".png")
    expect(hashlib.sha256(path.read_bytes()).hexdigest(), row["sha256"], str(path))
    with Image.open(path) as raw:
        return raw.convert("RGB")


def check_frame(frame, label, night):
    def pixel(x, y, color):
        actual = frame.getpixel((x, y))
        if max(abs(a-b) for a, b in zip(actual, color)) > 2:
            raise AssertionError((label, x, y, actual, color))

    if label == "scaled":
        expect(frame.size, (800, 600), label)
        # Reference the same interior of the coastal swatch after letterboxing.
        pixel(433, 267, (166, 200, 155))
        return
    expect(frame.size, (960, 540), label)
    pixel(870, 58, (26, 34, 70) if night else (80, 56, 81))
    if label == "list":
        pixel(160, 193, (217, 152, 88))
        pixel(611, 290, (51, 121, 132))
    elif label in ("mesa", "delta"):
        pixel(370, 265, (217, 152, 88) if label == "mesa" else (51, 121, 132))
        pixel(520, 230, (217, 152, 88) if label == "mesa" else (166, 200, 155))
    elif label in ("start", "home", "darkHome"):
        pixel(69, 158, (255, 242, 209))
    else:
        pixel(391, 172, (20, 31, 46))


def exercise(args, root):
    actions, clicks, page, selected, lighting = CASES[args.case]
    project = args.project
    if args.case in ("modal", "uncovered"):
        if project is None:
            raise ValueError("world sensor requires a directory project")
        world_sensor(project, root/"sensor")
        project = root/"sensor"
    source = ["--project", project] if project else ["--pck", args.pck]
    script, report = root/"actions.json", root/"report.json"
    script.write_text(json.dumps(actions), encoding="utf8")
    prepared = perf_counter()
    proc = subprocess.run([args.player, *source, "--script", script, "--out-dir", root,
                           "--report", report], cwd=root, stdin=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                          timeout=max(.01, 9.4-(prepared-START)))
    played = perf_counter()
    if proc.returncode:
        raise RuntimeError((proc.returncode, proc.stderr[-800:]))
    data = json.loads(report.read_bytes())
    kv = dict(page=page, candidate=selected, lighting=lighting)
    if args.case == "uncovered":
        kv["world"] = "hit"
    for key, value in dict(title="Autustry", script_kv=kv, ui_actions_triggered=clicks,
                           script_error_count=0, last_script_error=None, economy_sim_days_run=0,
                           inventory_counts={}, shop_transactions=0, fixed_ticks=0,
                           economy_sim_final_gold=0, player_pos=[20, 18], current_map="main").items():
        expect(data[key], value, key)
    if args.case == "idle":
        # The generic host clock advances. There is no game economy attached to it.
        expect(data["clock_text"], "Y1 Spring D01 06:02", "idle stimulus")
    frames = data["captures"]
    expect([s["label"] for s in frames], [a["label"] for a in actions if a["op"] == "capture"],
           "capture order")
    hashes, captions = {}, {}
    for row in frames:
        label = row["label"]
        frame = read_capture(root, row)
        check_frame(frame, label, lighting == "Night" or label in ("night", "darkHome", "reopen"))
        hashes[label] = row["sha256"]
        if args.case == "settings":
            captions[label] = frame.crop((430, 255, 530, 298)).tobytes()
    if args.case == "settings":
        expect(hashes["night"], hashes["reopen"], "whole display on return")
        if min(max(captions[k]) for k in ("night", "dawn")) < 192 or captions["night"] == captions["dawn"]:
            raise AssertionError("setting label did not change")
    if args.case == "idle":
        expect(hashes["start"], hashes["home"], "idle presentation")
    return dict(case=args.case, source=source[0], state=kv, frames=hashes,
                preparation=prepared-START, player=played-prepared, checks=perf_counter()-played)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--case", choices=CASES, required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--project", type=Path)
    group.add_argument("--pck", type=Path)
    args = parser.parse_args()
    for name in ("player", "project", "pck"):
        if path := getattr(args, name):
            setattr(args, name, path.resolve(strict=True))
    with tempfile.TemporaryDirectory(prefix="client-menu-") as temp:
        result = exercise(args, Path(temp))
        checked = perf_counter()
    finished = perf_counter()
    result.update(cleanup=finished-checked, total=finished-START)
    print(json.dumps(result))
    if result["total"] > 10:
        raise TimeoutError(result)
