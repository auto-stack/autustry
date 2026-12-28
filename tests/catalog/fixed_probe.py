"""Exercise one fixed_v1 input or label boundary using a prebuilt AGE player."""
from time import perf_counter

START = perf_counter()

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "age_boot"))
from check import project, write_json

CASES = ("queued", "commit", "kv-control", "legacy-click", "legacy-hook", "ui-write")
INITIAL = {"count": 7}
COMMITTED = {"count": 9, "observed": 9}
LABEL_ROWS = (16, 64, 112)
CLICK = [160, 224]


def same(got, expected, field):
    if got != expected:
        raise AssertionError(f"{field}: expected {expected!r}, got {got!r}")


def fixture(src, case):
    project(src)
    (src / "boot.at").write_bytes((HERE / "fixed_counter.at").read_bytes())
    path = src / "project.json"
    doc = json.loads(path.read_bytes())
    doc["viewport"] = doc["base_viewport"] = [320, 320]
    doc["simulation"].update(
        commands=["add", "write_ui", "place"], initial=INITIAL,
        world_input={"bounds": [0, 0, 2, 2], "footprint": [1, 1], "command": "place",
                     "min_zoom": 0.5, "max_zoom": 4})
    if case == "legacy-hook":
        doc["auto_scripts"]["node_scripts"][0]["on_ui_action"] = "on_fixed_command"
    # Keep command, identity and label unchanged in the control. Only the UI seed differs.
    doc["initial_kv"] = {"count": "9" if case == "kv-control" else "7"}
    controls = [
        {"id": name, "offset": [32, y, 224, y + 36], "kind": {"type": "label", "text": value}}
        for y, name, value in zip(LABEL_ROWS, ("status", "seven", "nine"), ("{kv.count}", "7", "9"))
    ]
    controls.append({"id": "add", "offset": [96, 192, 224, 256], "focus_mode": "all",
                     "kind": {"type": "button", "label": "Add",
                              "action_id": "write_ui" if case == "ui-write" else "add"}})
    doc["ui_tree"] = {"root": {
        "id": "hud", "anchor": "full_rect", "children": controls,
        "kind": {"type": "panel", "style": {"bg_color": [1, 1, 1, 1],
                                            "border_color": [1, 1, 1, 1], "border_width": 0}}}}
    write_json(path, doc)

    if case == "legacy-click":
        return [{"op": "ui_click", "px": CLICK}]
    actions = [{"op": "world_pointer", "event": {"kind": "move", "position": CLICK}}]
    for _ in range(1 if case == "ui-write" else 2):
        for kind in ("left_down", "left_up"):
            actions.append({"op": "world_pointer", "event": {"kind": kind}})
    if case in ("commit", "kv-control"):
        actions.append({"op": "capture", "label": "queued"})
    if case != "queued":
        actions.append({"op": "advance_ticks", "steps": 1})
    if case in ("commit", "kv-control"):
        actions.append({"op": "capture", "label": "committed"})
    return actions


def labels(root, captures, expected):
    from PIL import Image

    same([item["label"] for item in captures], ["queued", "committed"], "frame order")
    for item in captures:
        path = root / (item["label"] + ".png")
        same(sha256(path.read_bytes()).hexdigest(), item["sha256"], "frame hash")
        with Image.open(path) as image:
            regions = [image.crop((32, y, 224, y + 36)).convert("RGB") for y in LABEL_ROWS]
        status, seven, nine = [area.tobytes() for area in regions]
        if seven == nine or any(area.getcolors(1) is not None for area in regions):
            raise AssertionError("blank or indistinguishable label references")
        same(status == seven, expected == "7", "template matches rendered 7")
        same(status == nine, expected == "9", "template matches rendered 9")
        print(item["label"], "template matches", expected, "crop", sha256(status).hexdigest())


def run_case(root, case, player):
    src = root / "src"
    script = write_json(root / "actions.json", fixture(src, case))
    report = root / "report.json"
    print(f"setup {perf_counter() - START:.7f}s")
    run = subprocess.run([player, "--project", src, "--script", script, "--out-dir", root,
                          "--report", report], cwd=root, capture_output=True,
                         encoding="utf-8", errors="replace", timeout=max(.01, START + 9 - perf_counter()))
    if run.stderr:
        print(run.stderr[-640:])
    if case == "legacy-hook":
        same(run.returncode, 2, "project load rejection")
        same("fixed_v1 forbids legacy modules, state and hooks" in run.stderr, True, "reason")
        same(report.exists(), False, "failed load cannot produce a run report")
        return
    rejected = case in ("legacy-click", "ui-write")
    same(run.returncode, int(rejected), "player exit")
    result = json.loads(report.read_bytes())
    fixed = result["fixed"]
    recording = fixed["recording"]
    committed = case in ("commit", "kv-control")
    expected_kv = "9" if case == "kv-control" else "7"
    clicks = {"legacy-click": [], "ui-write": ["write_ui"]}.get(case, ["add", "add"])
    commands = [{"session": 1, "target_tick": 1, "seq": n, "action": action}
                for n, action in enumerate(clicks, 1)]
    events = [{"at": 0, "op": "queue_command", **command} for command in commands]
    if case == "ui-write":
        events.append({"at": 0, "op": "failed_tick", "paused": False})
    print(json.dumps({"actions": result["ui_actions_triggered"], "kv": result["script_kv"],
                      "events": recording["events"], "tick": fixed["tick"],
                      "trace": fixed["trace"], "state": fixed["state"], "error": fixed["error"]}))
    # The report counts a fixed error once, in addition to any sandbox errors.
    same(result["script_error_count"], int(rejected), "script error count")
    same(result["last_script_error"], fixed["error"]["message"] if rejected else None,
         "fixed diagnostic")
    same(result["ui_actions_triggered"], clicks, "button actions")
    same(result["script_kv"]["count"], expected_kv, "independent label data")
    same(recording["events"], events, "command queue")
    same(recording["stop_tick"], int(committed), "recorded tick")
    same(fixed["tick"], int(committed), "tick")
    same(fixed["state"], COMMITTED if committed else INITIAL, "authoritative state")
    step = {"session": 1, "tick": 1, "commands": commands, "command_calls": 2,
            "tick_calls": 1, "state": COMMITTED}
    same(fixed["trace"], [step] if committed else [], "committed steps")
    if rejected:
        error = fixed["error"]
        same(error["hook"], "input" if case == "legacy-click" else "on_fixed_command", "hook")
        same(error["commands"], commands, "failed commands")
        same(error["command_calls"], len(commands), "calls before rejection")
        same(error["tick_calls"], 0, "tick must not run")
        reason = ("fixed_v1 rejects legacy world actions" if case == "legacy-click"
                  else "requires an empty return string")
        same(reason in error["message"] and reason in run.stderr, True, "rejection")
        same(error["staged"], INITIAL, "rejected writes")
    else:
        same(fixed["error"], None, "fixed error")
    if committed:
        labels(root, result["captures"], expected_kv)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory(prefix="age-fixed-ui-") as tmp:
            run_case(Path(tmp).resolve(), args.case, args.player.resolve(strict=True))
            finished = perf_counter()
        print(f"cleanup {perf_counter() - finished:.7f}s")
    finally:
        elapsed = perf_counter() - START
        print(f"{args.case} including cleanup {elapsed:.7f}s")
    if elapsed > 10:
        raise TimeoutError(args.case)
