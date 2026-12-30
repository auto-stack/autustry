"""One check per invocation for Stage E tank-fabricator, stell RTS command, breach turret, Malis siege, and Stage 1 victory."""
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
    "go_malis1": click(100, 218),
    "go_malis2": click(100, 251),
    "pack_2048": click(100, 578),
}

BUILD_BTN = {
    "fire": click(1176, 130),
    "turbine": click(1176, 229),
    "node": click(1176, 448),
}

# Top-center combat_bar at (240, 54, 800, 50)
COMBAT_BTN = {
    "fab": click(322, 72),
    "breach": click(471, 72),
    "select": click(623, 72),
    "assault": click(779, 72),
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
    "tank-fabricator", "tank-fabricator-top",
    "stell", "stell-cell", "stell-treads", "stell-weapon",
    "breach", "breach-heat", "reinforced-block-3",
    "shell", "missile", "rubble-4-0", "scorch-1-0", "block-select", "circle",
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
    check(m["stage"] in ("E", "F", "G", "H", "I", "J", "K", "L", "M"), True)
    check(c["stage"] in ("E", "F", "G", "H", "I", "J", "K", "L", "M"), True)
    check(m["injected_limit"], 4096)
    check(c["injected_limit"], 2048)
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

    if case == "fabricate_stell_tank":
        # Fly East +6.3, North -4.5 so turbine (289,395), nodes (285,395)/(285,405), and tank-fabricator (281,405) all fit.
        cl = 283.3 - 17.5
        ct = 399.5 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            script_step(0.0, -1.0, 10, 0.05),
            COMBAT_BTN["fab"],
            *click_world(281.5, 405.5, cl, ct),
            # Negative control: tick 3 times BEFORE power -> fabBlocked == 1, tanks == 0!
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 3,
            # Now wire power: turbine (289,395) -> node (285,395) -> node (285,405) -> fab (282,405)!
            BUILD_BTN["turbine"],
            *click_world(289.5, 395.5, cl, ct),
            BUILD_BTN["node"],
            *click_world(285.5, 395.5, cl, ct),
            *click_world(285.5, 405.5, cl, ct),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 5,
            *([shot("fab")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["fabBlocked"], "1")
        check(kv["fabPowered"], "1")
        check(int(kv["tanks"]) >= 2, True)
        save_shot(temp, shots_dir, data, "fab", "01_fabricate_stell.png")
        return prepared, {"fabBlocked": kv["fabBlocked"], "fabPowered": kv["fabPowered"], "tanks": kv["tanks"], "si": kv["silicon"]}

    if case == "rts_command_and_move":
        cl = 283.3 - 17.5
        ct = 399.5 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            script_step(0.0, -1.0, 10, 0.05),
            BUILD_BTN["turbine"],
            *click_world(289.5, 395.5, cl, ct),
            BUILD_BTN["node"],
            *click_world(285.5, 395.5, cl, ct),
            *click_world(285.5, 405.5, cl, ct),
            COMBAT_BTN["fab"],
            *click_world(281.5, 405.5, cl, ct),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 5,
            # Select all stell tanks via [G] (key_fish) and issue move order to (277, 397)!
            key_act("key_fish"),
            *click_world(277.5, 397.5, cl, ct),
            *[script_step(0.0, 0.0, 1, 0.016)] * 4,
            *([shot("rts")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(int(kv["tanks"]) >= 2, True)
        check(int(kv["selectedTanks"]) >= 2, True)
        check(int(kv["cmdOrders"]) >= 1, True)
        check(kv["tank0Moved"], "1")
        save_shot(temp, shots_dir, data, "rts", "02_rts_command.png")
        return prepared, {"tanks": kv["tanks"], "selectedTanks": kv["selectedTanks"], "cmdOrders": kv["cmdOrders"], "tank0Moved": kv["tank0Moved"]}

    if case == "breach_turret_and_damage":
        cl_core = 277.0 - 17.5
        ct_core = 404.0 - 9.84375
        cl_m1 = 288.0 - 17.5
        ct_m1 = 314.0 - 9.84375
        actions = [
            # Negative control: place Breach at Player Core (no enemies in range) -> turretShots == 0!
            COMBAT_BTN["breach"],
            *click_world(282.5, 404.5, cl_core, ct_core),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 3,
            # Now jump camera to Malis Base 1 (288,314), place Breach in open east-south courtyard (294,317) -> auto-fires!
            LEFT_BTN["go_malis1"],
            COMBAT_BTN["breach"],
            *click_world(294.5, 317.5, cl_m1, ct_m1),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 5,
            *([shot("breach")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["turrets"], "2")
        check(int(kv["turretShots"]) >= 2, True)
        check(int(kv["malis1Hp"]) < 100 or kv["enemyDef1Hp"] == "0", True)
        save_shot(temp, shots_dir, data, "breach", "03_breach_combat.png")
        return prepared, {"turrets": kv["turrets"], "turretShots": kv["turretShots"], "malis1Hp": kv["malis1Hp"], "enemyDef1Hp": kv["enemyDef1Hp"]}

    if case == "destroy_malis_cores_victory":
        cl = 283.3 - 17.5
        ct = 399.5 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            script_step(0.0, -1.0, 10, 0.05),
            BUILD_BTN["turbine"],
            *click_world(289.5, 395.5, cl, ct),
            BUILD_BTN["node"],
            *click_world(285.5, 395.5, cl, ct),
            *click_world(285.5, 405.5, cl, ct),
            COMBAT_BTN["fab"],
            *click_world(281.5, 405.5, cl, ct),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 5,
            # Assault Malis Base 1 (288,314)
            COMBAT_BTN["assault"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 2,
            *([shot("siege")] if shots_dir else []),
            *[script_step(0.0, 0.0, 1, 0.016)] * 4,
            # Assault Malis Base 2 (294,223) -> destroy second core -> VICTORY!
            COMBAT_BTN["assault"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 5,
            *([shot("victory")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["enemyCores"], "0")
        check(kv["malis1Hp"], "0")
        check(kv["malis2Hp"], "0")
        check(kv["victory"], "true")
        save_shot(temp, shots_dir, data, "siege", "04_malis1_siege.png")
        save_shot(temp, shots_dir, data, "victory", "05_victory.png")
        return prepared, {"enemyCores": kv["enemyCores"], "malis1Hp": kv["malis1Hp"], "malis2Hp": kv["malis2Hp"], "victory": kv["victory"], "enemyShots": kv["enemyShots"]}

    if case == "pack_2048_combat":
        cl = 283.3 - 17.5
        ct = 399.5 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            script_step(0.0, -1.0, 10, 0.05),
            BUILD_BTN["turbine"],
            *click_world(289.5, 395.5, cl, ct),
            BUILD_BTN["node"],
            *click_world(285.5, 395.5, cl, ct),
            *click_world(285.5, 405.5, cl, ct),
            COMBAT_BTN["fab"],
            *click_world(281.5, 405.5, cl, ct),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 5,
            COMBAT_BTN["select"],
            LEFT_BTN["pack_2048"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 2,
            *([shot("c2048")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(data["current_map"], "onset_2048")
        check(kv["pack"], "fallback")
        check(kv["fabs"], "1")
        check(int(kv["tanks"]) >= 2, True)
        check(int(kv["selectedTanks"]) >= 2, True)
        save_shot(temp, shots_dir, data, "c2048", "06_combat_2048.png")
        return prepared, {"pack": kv["pack"], "fabs": kv["fabs"], "tanks": kv["tanks"], "selectedTanks": kv["selectedTanks"]}

    raise ValueError(f"unknown case {case}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--case", required=True,
                        choices=["manifest", "fabricate_stell_tank", "rts_command_and_move",
                                 "breach_turret_and_damage", "destroy_malis_cores_victory", "pack_2048_combat"])
    args = parser.parse_args()
    extra = {}
    with TemporaryDirectory(prefix="onset-combat-") as temp:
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
