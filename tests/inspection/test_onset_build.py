"""One check per invocation for Stage C build/mining/duct/turbine economy on 512x512 The Onset."""
from time import perf_counter
START = perf_counter()

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "client"))
from menu_probe import click, shot, read_capture

# Left rail buttons (identical coordinates to Stage B test_onset_play.py).
LEFT_BTN = {
    "follow": click(100, 152),
    "core": click(100, 185),
    "pack_4096": click(100, 545),
    "pack_2048": click(100, 578),
}

# Right-side build palette button centers matching examples/onset_play/build.py (1280x720).
# build_bar is at (1084, 12); button at (12, y, 160, 28) -> center x = 1176, y = 12 + y + 14.
BUILD_BTN = {
    "fire": click(1176, 130),
    "duct": click(1176, 163),
    "bore": click(1176, 196),
    "turbine": click(1176, 229),
    "wall": click(1176, 262),
    "decon": click(1176, 295),
    "rot": click(1176, 342),
}

STAGE_B_REGIONS = ["evoke", "evoke-cell", "circle-shadow", "bullet", "bullet-back"]
STAGE_C_REGIONS = [
    "duct-bottom", "duct-top-0",
    "plasma-bore", "plasma-bore-top", "minelaser",
    "turbine-condenser", "turbine-condenser-rotator",
    "beryllium-wall", "item-beryllium",
]


def move_ptr(x: float, y: float):
    return {"op": "world_pointer", "event": {"kind": "move", "position": [x, y]}}


def script_step(dx: float, dy: float, steps: int, dt: float):
    return {"op": "script_step", "dx": dx, "dy": dy, "steps": steps, "dt": dt}


def world_px(wx: float, wy: float, cam_left: float, cam_top: float, cam_w=35.0, cam_h=19.6875):
    return (wx - cam_left) / cam_w * 1280.0, (wy - cam_top) / cam_h * 720.0


def move_world(wx: float, wy: float, cam_left: float, cam_top: float):
    px, py = world_px(wx, wy, cam_left, cam_top)
    return move_ptr(px, py)


def click_world(wx: float, wy: float, cam_left: float, cam_top: float):
    px, py = world_px(wx, wy, cam_left, cam_top)
    return [move_ptr(px, py), click(px, py)]


def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"{actual!r} != {expected!r}")


def read(path: Path):
    return json.loads(path.read_bytes())


def run_player(player: Path, project: Path, actions, temp: Path, limit_sec=9.4):
    script, report = temp / "steps.json", temp / "report.json"
    script.write_text(json.dumps(actions), encoding="utf8")
    prepared = perf_counter()
    proc = subprocess.run(
        [player, "--project", project, "--script", script, "--report", report, "--out-dir", temp],
        cwd=temp, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE, timeout=max(0.1, limit_sec - (prepared - START)),
    )
    if proc.returncode:
        raise RuntimeError((proc.returncode, proc.stderr[-1200:]))
    data = read(report)
    check((data["script_error_count"], data["last_script_error"]), (0, None))
    frames = {r["label"]: read_capture(temp, r) for r in data["captures"]}
    return data, frames, prepared


def check_manifest(root: Path):
    m = read(root / "main/metrics.json")
    c = read(root / "compact/metrics.json")
    check(m["size"], [512, 512])
    check(c["size"], [512, 512])
    check(m["stage"] in ("C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M"), True)
    check(c["stage"] in ("C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M"), True)
    check(m["injected_limit"], 4096)
    check(c["injected_limit"], 2048)
    check(len(m["ore_wall_beryllium_basin"]) >= 6, True)
    check(m["vent_basin_tiles"] >= 9, True)
    for folder in ("main", "compact"):
        proj = root / folder / "project"
        check(list(proj.rglob("*.msav")), [])
        for ts_name in ("tileset_4096.json", "tileset_2048.json"):
            ts = read(proj / ts_name)
            for a in ts["atlases"]:
                check(sha256((proj / a["path"]).read_bytes()).hexdigest(), a["sha256"])
        for reg_key in STAGE_B_REGIONS + STAGE_C_REGIONS:
            check(reg_key in m["unit_regions"]["main"], True)
            check(reg_key in m["unit_regions"]["fallback"], True)


def save_shot(temp: Path, shots_dir: Path | None, data: dict, label: str, out_name: str):
    if not shots_dir:
        return
    rec = next(r for r in data["captures"] if r["label"] == label)
    (shots_dir / out_name).write_bytes((temp / rec["path"]).read_bytes())


def fly_to_cam_east():
    # Fly player east ~8 tiles so core (275..278) and bore/ore (288..291) both sit inside open canvas
    # between left rail (188 px) and right build palette (1084 px).
    # Player starts at (277, 404), speed = 9.0 -> 0.9s east = +8.1 -> ~(285.1, 404.0).
    return script_step(1.0, 0.0, 18, 0.05)


def run_case(case: str, root: Path, player: Path, temp: Path, shots_dir: Path | None):
    proj_main = root / "main/project"

    # Initial camera around core (277, 404): left = 259.5, top = 394.15625.
    cl0, ct0 = 259.5, 394.15625

    if case == "build_ghost_and_rotate":
        # 14 steps (1,0) * 0.05 * 9.0 = +6.3 -> camera_center = [283.3, 404.0].
        cl = 283.3 - 17.5
        ct = 404.0 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            BUILD_BTN["bore"],
            # Invalid open floor far from ore wall: click must be rejected.
            *click_world(281.5, 405.5, cl, ct),
            # Rotate 4x via Rotate [R] -> back to East.
            BUILD_BTN["rot"],
            BUILD_BTN["rot"],
            BUILD_BTN["rot"],
            BUILD_BTN["rot"],
            # Hover valid bore spot (288, 405) facing ore-wall-beryllium at (290, 405..406).
            move_world(288.5, 405.5, cl, ct),
            script_step(0.0, 0.0, 1, 0.02),
            *([shot("ghost")] if shots_dir else []),
            *click_world(288.5, 405.5, cl, ct),
            script_step(0.0, 0.0, 1, 0.02),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp)
        check(data["script_kv"]["bores"], "1")
        check(data["script_kv"]["beryllium"], "110")
        check(data["script_kv"]["dirName"], "East")
        check(data["script_kv"]["toolName"], "Plasma Bore")
        save_shot(temp, shots_dir, data, "ghost", "01_build_ghost.png")
        return prepared, {"player_pos": data["player_pos"], "bores": "1", "beryllium": "110"}

    if case == "mine_and_transport_to_core":
        # Center camera at (283.3, 404.0): 277->283.3 is +6.3 tiles (14 steps * 0.05 * 9.0 = 6.3).
        cl = 283.3 - 17.5
        ct = 404.0 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            # Place Plasma Bore at (288, 405) facing East into ore-wall-beryllium at (290, 405..406).
            BUILD_BTN["bore"],
            *click_world(288.5, 405.5, cl, ct),
            # Select Duct, rotate East -> North -> West (2 clicks).
            BUILD_BTN["duct"],
            BUILD_BTN["rot"],
            BUILD_BTN["rot"],
        ]
        for tx in range(287, 278, -1):
            actions.extend(click_world(tx + 0.5, 405.5, cl, ct))
        # Issue 1-step ticks so mining (2 ticks/item) + 9-duct travel (1 tile/tick) advance cleanly!
        actions.append(BUILD_BTN["fire"])
        actions.extend([script_step(0.0, 0.0, 1, 0.016)] * 8)
        if shots_dir:
            actions.append(shot("mid_transport"))
        actions.extend([script_step(0.0, 0.0, 1, 0.016)] * 7)
        if shots_dir:
            actions.append(shot("delivered"))
        data, _, prepared = run_player(player, proj_main, actions, temp)
        mined = int(data["script_kv"]["mined"])
        be = int(data["script_kv"]["beryllium"])
        check(data["script_kv"]["bores"], "1")
        check(data["script_kv"]["ducts"], "9")
        check(mined >= 3, True)
        check(be, 101 + mined)
        save_shot(temp, shots_dir, data, "mid_transport", "02_mining_and_ducts.png")
        save_shot(temp, shots_dir, data, "delivered", "03_core_delivered.png")
        return prepared, {"ducts": "9", "bores": "1", "mined": mined, "beryllium": be}

    if case == "turbine_power_on_vent":
        cl = 283.3 - 17.5
        ct = 396.8 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            script_step(0.0, -1.0, 16, 0.05),
            BUILD_BTN["turbine"],
            # Negative control: non-vent floor must reject placement.
            *click_world(281.5, 399.5, cl, ct),
            # Valid 3x3 vent centered at (289, 395).
            *click_world(289.5, 395.5, cl, ct),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 6,
            *([shot("turbine")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp)
        check(data["script_kv"]["power"], "60")
        check(data["script_kv"]["beryllium"], "90")
        save_shot(temp, shots_dir, data, "turbine", "04_turbine_vent.png")
        return prepared, {"power": "60", "beryllium": "90", "camera_rect": data["camera_rect"]}

    if case == "wall_and_deconstruct_refund":
        cl = 283.3 - 17.5
        ct = 404.0 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            BUILD_BTN["wall"],
            *click_world(279.5, 403.5, cl, ct),
            BUILD_BTN["bore"],
            *click_world(288.5, 405.5, cl, ct),
            # Switch to Deconstruct, click wall (279,403) and sub-cell (289,406) of 2x2 bore at (288,405).
            BUILD_BTN["decon"],
            *click_world(279.5, 403.5, cl, ct),
            *click_world(289.5, 406.5, cl, ct),
            script_step(0.0, 0.0, 2, 0.05),
            *([shot("decon")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp)
        check(data["script_kv"]["walls"], "0")
        check(data["script_kv"]["bores"], "0")
        check(data["script_kv"]["beryllium"], "150")
        save_shot(temp, shots_dir, data, "decon", "05_deconstruct_refund.png")
        return prepared, {"walls": "0", "bores": "0", "beryllium": "150"}

    if case == "pack_2048_economy":
        cl = 283.3 - 17.5
        ct = 404.0 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            BUILD_BTN["bore"],
            *click_world(288.5, 405.5, cl, ct),
            BUILD_BTN["duct"],
            BUILD_BTN["rot"],
            BUILD_BTN["rot"],
            *click_world(287.5, 405.5, cl, ct),
            *click_world(286.5, 405.5, cl, ct),
            *click_world(285.5, 405.5, cl, ct),
            BUILD_BTN["wall"],
            *click_world(279.5, 403.5, cl, ct),
            BUILD_BTN["fire"],
            LEFT_BTN["pack_2048"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 3,
            *([shot("econ_2048")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp)
        check(data["current_map"], "onset_2048")
        check(data["script_kv"]["pack"], "fallback")
        check(data["script_kv"]["bores"], "1")
        check(data["script_kv"]["ducts"], "3")
        check(data["script_kv"]["walls"], "1")
        check(data["script_kv"]["beryllium"], "101")
        save_shot(temp, shots_dir, data, "econ_2048", "06_economy_2048.png")
        return prepared, {"pack": "fallback", "bores": "1", "ducts": "3", "walls": "1", "beryllium": "101"}

    raise ValueError(f"unknown case {case}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--case", required=True,
                        choices=["manifest", "build_ghost_and_rotate", "mine_and_transport_to_core",
                                 "turbine_power_on_vent", "wall_and_deconstruct_refund", "pack_2048_economy"])
    args = parser.parse_args()
    extra = {}
    with TemporaryDirectory(prefix="onset-build-") as temp:
        prepared = perf_counter()
        if args.case == "manifest":
            check_manifest(args.root.resolve())
        else:
            if args.shots:
                args.shots.mkdir(parents=True, exist_ok=True)
            prepared, extra = run_case(
                args.case, args.root.resolve(), args.player.resolve(), Path(temp),
                args.shots.resolve() if args.shots else None,
            )
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case=args.case, prep=round(prepared - START, 6),
                          checks=round(checked - prepared, 6),
                          cleanup=round(end - checked, 6),
                          seconds=round(end - START, 6), **extra)))
    if end - START > 10.0:
        raise TimeoutError(f"{args.case} took {end - START:.3f}s (> 10.000s)")
