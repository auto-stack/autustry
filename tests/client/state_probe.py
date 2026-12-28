"""Check both HUD bindings around real fixed-mode pointer events in a prebuilt player."""
from time import perf_counter

START = perf_counter()

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "catalog"))
from fixed_probe import COMMITTED, INITIAL, LABEL_ROWS, fixture, same, write_json

CASES = ("commit", "kv-control", "paused-reset")
FIXED_Y = 264


def prepare(src, case):
    # Reuse the two pointer clicks, KV field and reference labels from PLAN-007.
    clicks = fixture(src, "queued")
    path = src / "project.json"
    doc = json.loads(path.read_bytes())
    kv = "9" if case == "kv-control" else "7"
    doc["initial_kv"]["count"] = kv
    doc["ui_tree"]["root"]["children"].append({
        "id": "committed_label", "offset": [32, FIXED_Y, 224, FIXED_Y + 36],
        "kind": {"type": "label", "text": "{fixed.count}"},
    })
    write_json(path, doc)

    actions = []
    frames = {}

    def snapshot(name, value):
        actions.append({"op": "capture", "label": name})
        frames[name] = value

    paused = case == "paused-reset"
    if paused:
        actions.append({"op": "pause"})
    actions.extend(clicks)
    snapshot("queued", "7")
    if paused:
        actions.append({"op": "advance_ticks", "steps": 4})
        snapshot("paused", "7")
        actions.append({"op": "single_step"})
    else:
        actions.append({"op": "advance_ticks", "steps": 1})
    snapshot("committed", "9")
    if paused:
        actions.append({"op": "reset_session"})
        snapshot("reset", "7")
    return actions, frames, kv


def check_pixels(root, captures, frames, kv):
    same([c["label"] for c in captures], list(frames), "frame order")
    for capture in captures:
        name = capture["label"]
        path = root / (name + ".png")
        same(sha256(path.read_bytes()).hexdigest(), capture["sha256"], name + " digest")
        with Image.open(path) as image:
            same(image.size, (320, 320), "viewport")
            rows = [image.crop((32, y, 224, y + 36)).convert("RGB") for y in (*LABEL_ROWS, FIXED_Y)]
        if any(row.getcolors(1) is not None for row in rows):
            raise AssertionError(name + " blank label")
        legacy, seven, nine, current = [row.tobytes() for row in rows]
        same(seven == nine, False, "distinct references")
        expected = {"7": seven, "9": nine}
        same(legacy == expected[kv], True, name + " {kv.count}")
        same(current == expected[frames[name]], True, name + " {fixed.count}")
        print(name, "fixed", frames[name], "kv", kv, "fixed crop", sha256(current).hexdigest())


def run(root, case, player):
    src = root / "src"
    actions, frames, kv = prepare(src, case)
    script = write_json(root / "actions.json", actions)
    recording = root / "recording.json"

    def invoke(name, *args):
        report = root / (name + ".json")
        child = subprocess.run(
            [player, "--project", src, "--out-dir", root, "--report", report, *args],
            cwd=root, capture_output=True, timeout=max(.01, START + 9 - perf_counter()))
        if child.returncode:
            raise AssertionError(f"{name} exited {child.returncode}: {child.stderr[-640:]!r}")
        value = json.loads(report.read_bytes())
        same(value["script_error_count"], 0, name + " script errors")
        same(value["script_kv"]["count"], kv, name + " independent KV")
        return value

    ready = perf_counter()
    result = invoke("input", "--script", script, "--record", recording)
    rendered = perf_counter()
    fixed = result["fixed"]
    same(result["ui_actions_triggered"], ["add", "add"], "pointer actions")
    commands = [{"session": 1, "target_tick": 1, "seq": seq, "action": "add"} for seq in (1, 2)]
    events = [{"at": 0, "op": "queue_command", **command} for command in commands]
    reset = case == "paused-reset"
    if reset:
        events.insert(0, {"at": 0, "op": "pause"})
        events.extend([{"at": 0, "op": "single_step"}, {"at": 1, "op": "reset_session"}])
    same(fixed["error"], None, "fixed error")
    same(fixed["trace"], [{"session": 1, "tick": 1, "commands": commands,
                          "command_calls": 2, "tick_calls": 1, "state": COMMITTED}], "commits")
    same(fixed["state"], INITIAL if reset else COMMITTED, "final authority")
    same((fixed["session"], fixed["tick"], fixed["paused"]),
         (2, 0, False) if reset else (1, 1, False), "final clock")
    same(fixed["recording"]["events"], events, "recorded inputs")
    same(fixed["recording"]["stop_tick"], fixed["tick"], "stop tick")
    same(json.loads(recording.read_bytes()), fixed["recording"], "recorded file")
    check_pixels(root, result["captures"], frames, kv)
    checked = perf_counter()
    # Replay has no rendering actions. Compare the entire simulation, including its trace.
    replay = invoke("replay", "--replay", recording)
    same(replay["fixed"], fixed, "replay")
    print(f"setup {ready - START:.7f}s player {rendered - ready:.7f}s "
          f"checks {checked - rendered:.7f}s replay {perf_counter() - checked:.7f}s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory(prefix="age-fixed-labels-") as tmp:
            run(Path(tmp).resolve(), args.case, args.player.resolve(strict=True))
            finished = perf_counter()
        print(f"cleanup {perf_counter() - finished:.7f}s")
    finally:
        elapsed = perf_counter() - START
        print(f"{args.case} including cleanup {elapsed:.7f}s")
    if elapsed > 10:
        raise TimeoutError(args.case)
