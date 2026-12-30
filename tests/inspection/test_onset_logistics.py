"""One check per invocation for Stage D power grid, router/bridge logistics, silicon smelting, and evoke mining."""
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

LEFT_BTN = {
    "pack_2048": click(100, 578),
}

# Right-side build palette button centers (build_bar at (1084,12); x = 1176, y = 12 + by + 14).
BUILD_BTN = {
    "fire": click(1176, 130),
    "duct": click(1176, 163),
    "bore": click(1176, 196),
    "turbine": click(1176, 229),
    "wall": click(1176, 262),
    "decon": click(1176, 295),
    "rot": click(1176, 342),
    "router": click(1176, 382),
    "bridge": click(1176, 415),
    "node": click(1176, 448),
    "crusher": click(1176, 481),
    "furnace": click(1176, 514),
    "mine": click(1176, 547),
}

ALL_REGIONS = [
    "evoke", "evoke-cell", "circle-shadow", "bullet", "bullet-back",
    "duct-bottom", "duct-top-0",
    "plasma-bore", "plasma-bore-top", "minelaser",
    "turbine-condenser", "turbine-condenser-rotator",
    "beryllium-wall", "item-beryllium",
    "beam-node", "laser",
    "duct-router", "duct-router-top",
    "duct-bridge", "duct-bridge-bridge",
    "cliff-crusher", "cliff-crusher-rotator", "cliff-crusher-top",
    "silicon-arc-furnace", "silicon-arc-furnace-bottom",
    "item-graphite", "item-sand", "item-silicon",
]


def move_ptr(x: float, y: float):
    return {"op": "world_pointer", "event": {"kind": "move", "position": [x, y]}}


def script_step(dx: float, dy: float, steps: int, dt: float):
    return {"op": "script_step", "dx": dx, "dy": dy, "steps": steps, "dt": dt}


def key_act(action: str):
    return {"op": "dispatch_ui_action", "action": action}


def world_px(wx: float, wy: float, cam_left: float, cam_top: float, cam_w=35.0, cam_h=19.6875):
    return (wx - cam_left) / cam_w * 1280.0, (wy - cam_top) / cam_h * 720.0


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
    check(m["stage"] in ("D", "E", "F", "G", "H", "I", "J", "K", "L", "M"), True)
    check(c["stage"] in ("D", "E", "F", "G", "H", "I", "J", "K", "L", "M"), True)
    check(m["injected_limit"], 4096)
    check(c["injected_limit"], 2048)
    check(len(m["ore_wall_beryllium_basin"]) >= 6, True)
    check(len(m["graphitic_wall_basin"]) >= 8, True)
    check(m["vent_basin_tiles"] >= 18, True)
    for folder in ("main", "compact"):
        proj = root / folder / "project"
        check(list(proj.rglob("*.msav")), [])
        for ts_name in ("tileset_4096.json", "tileset_2048.json"):
            ts = read(proj / ts_name)
            for a in ts["atlases"]:
                check(sha256((proj / a["path"]).read_bytes()).hexdigest(), a["sha256"])
        for reg_key in ALL_REGIONS:
            check(reg_key in m["unit_regions"]["main"], True)
            check(reg_key in m["unit_regions"]["fallback"], True)


def save_shot(temp: Path, shots_dir: Path | None, data: dict, label: str, out_name: str):
    if not shots_dir:
        return
    rec = next(r for r in data["captures"] if r["label"] == label)
    (shots_dir / out_name).write_bytes((temp / rec["path"]).read_bytes())


def run_case(case: str, root: Path, player: Path, temp: Path, shots_dir: Path | None):
    proj_main = root / "main/project"
    limit = 18.0 if shots_dir else 9.4

    if case == "power_grid_and_beam_node":
        # Fly East +6.3 and North -4.5 so turbine (289,395), nodes (285,395)/(285,405), and bore (288,405) all fit.
        cl = 283.3 - 17.5
        ct = 399.5 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            script_step(0.0, -1.0, 10, 0.05),
            BUILD_BTN["turbine"],
            *click_world(289.5, 395.5, cl, ct),
            BUILD_BTN["bore"],
            *click_world(288.5, 405.5, cl, ct),
            BUILD_BTN["node"],
            *click_world(285.5, 395.5, cl, ct),
            *click_world(285.5, 405.5, cl, ct),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 3,
            *([shot("pwr")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["power"], "60")
        check(int(kv["powerLinks"]) >= 3, True)
        check(kv["borePowered"], "1")
        save_shot(temp, shots_dir, data, "pwr", "01_power_grid.png")
        return prepared, {"power": kv["power"], "powerLinks": kv["powerLinks"], "borePowered": kv["borePowered"]}

    if case == "router_and_bridge_logistics":
        cl = 283.3 - 17.5
        ct = 404.0 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            BUILD_BTN["bore"],
            *click_world(288.5, 405.5, cl, ct),
            # Place a blocking Be wall at (285,405) to prove bridge jumps cleanly OVER solid walls!
            BUILD_BTN["wall"],
            *click_world(285.5, 405.5, cl, ct),
            BUILD_BTN["duct"],
            BUILD_BTN["rot"],
            BUILD_BTN["rot"],
            *click_world(287.5, 405.5, cl, ct),
            *click_world(282.5, 405.5, cl, ct),
            *click_world(281.5, 405.5, cl, ct),
            *click_world(280.5, 405.5, cl, ct),
            *click_world(279.5, 405.5, cl, ct),
            # North branch out of router (283,405) -> (283,404)
            BUILD_BTN["rot"],
            *click_world(283.5, 404.5, cl, ct),
            # Bridge pair facing West (East -> North -> West)
            BUILD_BTN["bridge"],
            BUILD_BTN["rot"],
            BUILD_BTN["rot"],
            BUILD_BTN["rot"],
            *click_world(286.5, 405.5, cl, ct),
            *click_world(284.5, 405.5, cl, ct),
            # Router splitter at (283,405)
            BUILD_BTN["router"],
            *click_world(283.5, 405.5, cl, ct),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 9,
            *([shot("logi")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(int(kv["bridged"]) >= 2, True)
        check(int(kv["routed"]) >= 2, True)
        check(int(kv["mined"]) >= 1, True)
        save_shot(temp, shots_dir, data, "logi", "02_router_bridge.png")
        return prepared, {"bridged": kv["bridged"], "routed": kv["routed"], "mined": kv["mined"], "be": kv["beryllium"]}

    if case == "smelt_silicon_chain":
        # Center camera at (261.7, 420.2) -> ALL of graphite bore (251,415), crusher (251,417),
        # furnace (255,416), beam-nodes (265,416)/(265,425), and turbine (272,425) fit in open canvas!
        # Start (277,404): 34 steps West (-15.3 -> 261.7), 36 steps South (+16.2 -> 420.2).
        cl = 261.7 - 17.5
        ct = 420.2 - 9.84375
        actions = [
            script_step(-1.0, 0.0, 34, 0.05),
            script_step(0.0, 1.0, 36, 0.05),
            # Total cost: bore(40)+crusher(10)+furnace(20)+3*duct(3)+turbine(60)+2*node(16) = 149 Be <= 150 Be!
            BUILD_BTN["bore"],
            BUILD_BTN["rot"],
            BUILD_BTN["rot"],
            *click_world(251.5, 415.5, cl, ct),
            BUILD_BTN["crusher"],
            *click_world(251.5, 417.5, cl, ct),
            BUILD_BTN["furnace"],
            *click_world(255.5, 416.5, cl, ct),
            BUILD_BTN["duct"],
            BUILD_BTN["rot"],
            BUILD_BTN["rot"],
            *click_world(253.5, 416.5, cl, ct),
            *click_world(253.5, 417.5, cl, ct),
            *click_world(257.5, 416.5, cl, ct),
            # Negative control: tick 4 times BEFORE power -> both inputs arrive but unpowered furnace refuses to smelt!
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 4,
            # Now wire South vent turbine (272,425) -> node (265,425) -> node (265,416) -> furnace (256,416)!
            BUILD_BTN["turbine"],
            *click_world(272.5, 425.5, cl, ct),
            BUILD_BTN["node"],
            *click_world(265.5, 425.5, cl, ct),
            *click_world(265.5, 416.5, cl, ct),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 5,
            *([shot("smelt")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["furnaceBlocked"], "1")
        check(kv["furnacePowered"], "1")
        check(int(kv["powerLinks"]) >= 3, True)
        check(int(kv["smelted"]) >= 2, True)
        save_shot(temp, shots_dir, data, "smelt", "03_silicon_smelt.png")
        return prepared, {"furnaceBlocked": kv["furnaceBlocked"], "furnacePowered": kv["furnacePowered"], "powerLinks": kv["powerLinks"], "smelted": kv["smelted"], "be": kv["beryllium"]}

    if case == "evoke_mine_and_controls":
        cl = 283.3 - 17.5
        ct = 404.0 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            # Test Q (CCW) and R (CW) rotation
            BUILD_BTN["duct"],
            key_act("key_r"),
            key_act("key_quests"),
            # Activate Mine Beam [M], click ore-wall-beryllium at (290,405) within range 8 of (283.3,404)
            BUILD_BTN["mine"],
            *click_world(290.5, 405.5, cl, ct),
            *[script_step(0.0, 0.0, 1, 0.016)] * 6,
            # Place a wall at (279,403), hover it, then Right-Click (key_use_item) to deconstruct with full refund!
            *([shot("evoke_mine")] if shots_dir else []),
            BUILD_BTN["wall"],
            *click_world(279.5, 403.5, cl, ct),
            move_ptr(*world_px(279.5, 403.5, cl, ct)),
            key_act("key_use_item"),
            script_step(0.0, 0.0, 1, 0.016),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["dirName"], "East")
        check(kv["walls"], "0")
        check(int(kv["beryllium"]) >= 152, True)
        save_shot(temp, shots_dir, data, "evoke_mine", "04_evoke_mine.png")
        return prepared, {"dirName": kv["dirName"], "walls": kv["walls"], "beryllium": kv["beryllium"], "mined": kv["mined"]}

    if case == "pack_2048_logistics":
        cl = 283.3 - 17.5
        ct = 399.5 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            script_step(0.0, -1.0, 10, 0.05),
            BUILD_BTN["turbine"],
            *click_world(289.5, 395.5, cl, ct),
            BUILD_BTN["node"],
            *click_world(285.5, 395.5, cl, ct),
            BUILD_BTN["router"],
            *click_world(284.5, 402.5, cl, ct),
            BUILD_BTN["bridge"],
            BUILD_BTN["rot"],
            BUILD_BTN["rot"],
            *click_world(286.5, 403.5, cl, ct),
            *click_world(284.5, 403.5, cl, ct),
            BUILD_BTN["fire"],
            LEFT_BTN["pack_2048"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 3,
            *([shot("logi_2048")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(data["current_map"], "onset_2048")
        check(kv["pack"], "fallback")
        check(kv["power"], "60")
        check(kv["nodes"], "1")
        check(kv["routers"], "1")
        check(kv["bridges"], "2")
        check(int(kv["powerLinks"]) >= 1, True)
        save_shot(temp, shots_dir, data, "logi_2048", "05_logistics_2048.png")
        return prepared, {"pack": kv["pack"], "powerLinks": kv["powerLinks"], "routers": kv["routers"], "bridges": kv["bridges"]}

    raise ValueError(f"unknown case {case}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--case", required=True,
                        choices=["manifest", "power_grid_and_beam_node", "router_and_bridge_logistics",
                                 "smelt_silicon_chain", "evoke_mine_and_controls", "pack_2048_logistics"])
    args = parser.parse_args()
    extra = {}
    with TemporaryDirectory(prefix="onset-logistics-") as temp:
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
    if not args.shots and end - START > 10.0:
        raise TimeoutError(f"{args.case} took {end - START:.3f}s (> 10.000s)")
