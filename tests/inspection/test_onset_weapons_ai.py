"""One check per invocation for Stage G flying projectiles, armor/pierce, 16 preset Malis structures, tilemap erasure, AI counter-fire/spawning, chain explosions, and evoke repair."""
from time import perf_counter
START = perf_counter()

import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "client"))
from menu_probe import click, shot, read_capture

LEFT_BTN = {
    "go_core": click(100, 185),
    "go_malis1": click(100, 218),
    "go_malis2": click(100, 251),
    "pack_2048": click(100, 578),
}

BUILD_BTN = {
    "fire": click(1176, 130),
    "turbine": click(1176, 229),
    "wall": click(1176, 262),
    "node": click(1176, 448),
}

COMBAT_BTN = {
    "fab": click(322, 72),
    "breach": click(471, 72),
    "select": click(623, 72),
    "assault": click(779, 72),
}


def move_ptr(x: float, y: float):
    return {"op": "world_pointer", "event": {"kind": "move", "position": [x, y]}}


def script_step(dx: float, dy: float, steps: int, dt: float):
    return {"op": "script_step", "dx": dx, "dy": dy, "steps": steps, "dt": dt}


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


def save_shot(temp: Path, shots_dir: Path | None, data: dict, label: str, out_name: str):
    if not shots_dir:
        return
    rec = next(r for r in data["captures"] if r["label"] == label)
    (shots_dir / out_name).write_bytes((temp / rec["path"]).read_bytes())


def check_manifest(root: Path):
    m = read(root / "main/metrics.json")
    c = read(root / "compact/metrics.json")
    check(m["stage"] in ("G", "H", "I", "J", "K", "L", "M"), True)
    check(c["stage"] in ("G", "H", "I", "J", "K", "L", "M"), True)
    pb = m["preset_buildings"]
    check(pb["total"], 743)
    check(pb["team1"], 6)
    check(pb["team3"], 737)
    check(len(pb["tactical_malis"]), 14)
    check(pb["bldg_layers"], c["preset_buildings"]["bldg_layers"])
    by_blk = {}
    for entry in pb["tactical_malis"]:
        by_blk[entry["block"]] = by_blk.get(entry["block"], 0) + 1
    check(by_blk, {"core-bastion": 2, "breach": 4, "tank-fabricator": 2, "beryllium-wall-large": 6})
    tm4 = [ly["name"] for ly in read(root / "main/project/map_4096.tilemap.json")["layers"]]
    tm2 = [ly["name"] for ly in read(root / "main/project/map_2048.tilemap.json")["layers"]]
    check(tm4, tm2)
    check(tm4[pb["bldg_layers"]["base"]], "bldg_base")
    check(tm4[pb["bldg_layers"]["top"]], "bldg_top")
    check(tm4[pb["bldg_layers"]["team"]], "bldg_team")


def run_case(case: str, root: Path, player: Path, temp: Path, shots_dir: Path | None):
    proj_main = root / "main/project"
    limit = 18.0 if shots_dir else 9.4

    if case == "preset_743_manifest_and_layers":
        check_manifest(root)
        return perf_counter(), {"total": 743, "tactical_malis": 14}

    if case == "real_flying_projectile_armor_and_pierce":
        # Ray from (301.5, 352.5) through beryllium-wall-large (302.5, 347.5) pierces straight into Malis breach (303.5, 342.5)!
        cl, ct = 303.1 - 17.5, 351.8 - 9.84375
        actions = [
            script_step(1.0, 0.0, 58, 0.05),
            script_step(0.0, -1.0, 116, 0.05),
            COMBAT_BTN["breach"],
            *click_world(301.5, 352.5, cl, ct),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 7,
            *([shot("pierce")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(int(kv["projHits"]) >= 2, True)
        check(int(kv["pierceHits"]) >= 1, True)
        check(int(kv["malisBldgsDestroyed"]) >= 1, True)
        save_shot(temp, shots_dir, data, "pierce", "01_pierce_wall_breach.png")
        return prepared, {"projHits": kv["projHits"], "pierceHits": kv["pierceHits"], "malisBldgsDestroyed": kv["malisBldgsDestroyed"]}

    if case == "enemy_malis_breach_counterfire_and_repair":
        cl, ct = 283.3 - 17.5, 399.5 - 9.84375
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
            # Assault Malis Base 1 then Base 2 -> in range of real Malis breach (288, 246)!
            COMBAT_BTN["assault"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 6,
            COMBAT_BTN["assault"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 2,
            # Fly evoke north near Malis Base 2 (294, 232) to trigger RepairBeamWeapon on damaged stell!
            script_step(1.0, 0.0, 24, 0.05),
            script_step(0.0, -1.0, 372, 0.05),
            *[script_step(0.0, 0.0, 1, 0.016)] * 2,
            *([shot("counter")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(int(kv["enemyTurretShots"]) >= 1, True)
        check(int(kv["stell0Hp"]) < 850 or int(kv["repaired"]) >= 1, True)
        check(int(kv["repaired"]) >= 1, True)
        save_shot(temp, shots_dir, data, "counter", "02_malis_breach_counterfire.png")
        return prepared, {"enemyTurretShots": kv["enemyTurretShots"], "stell0Hp": kv["stell0Hp"], "repaired": kv["repaired"]}

    if case == "enemy_tank_fabricator_spawns_malis_stell":
        cl, ct = 283.3 - 17.5, 399.5 - 9.84375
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
            COMBAT_BTN["assault"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 3,
            LEFT_BTN["go_malis2"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 1,
            *([shot("mfab")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(int(kv["enemyUnitsSpawned"]) >= 1, True)
        save_shot(temp, shots_dir, data, "mfab", "03_malis_fab_spawns.png")
        return prepared, {"enemyUnitsSpawned": kv["enemyUnitsSpawned"]}

    if case == "core_destruction_chain_explosion_and_ammo_guard":
        # Sub-check A (organic ammo guard negative control): drain Be to 4 -> breach loads 4, fires 2, then turretNoAmmo==1!
        cl_c, ct_c = 277.0 - 17.5, 404.0 - 9.84375
        cl_m1, ct_m1 = 288.0 - 17.5, 314.0 - 9.84375
        cl_e, ct_e = 283.3 - 17.5, 399.5 - 9.84375
        actions_ammo = [
            script_step(1.0, 0.0, 14, 0.05),
            script_step(0.0, -1.0, 10, 0.05),
            BUILD_BTN["turbine"],
            *click_world(289.5, 395.5, cl_e, ct_e),  # -60 (90 left)
            BUILD_BTN["wall"],
            *click_world(280.5, 401.5, cl_e, ct_e),
            *click_world(281.5, 401.5, cl_e, ct_e),
            *click_world(282.5, 401.5, cl_e, ct_e),
            *click_world(283.5, 401.5, cl_e, ct_e),
            *click_world(284.5, 401.5, cl_e, ct_e),
            *click_world(285.5, 401.5, cl_e, ct_e),  # -36 (54 left)
            COMBAT_BTN["breach"],
            *click_world(282.5, 404.5, cl_e, ct_e),  # -25 (29 left)
            LEFT_BTN["go_malis1"],
            *click_world(294.5, 317.5, cl_m1, ct_m1),  # -25 (4 left!)
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 4,
        ]
        with TemporaryDirectory(prefix="onset-ammo-") as td_a:
            da, _, _ = run_player(player, proj_main, actions_ammo, Path(td_a), limit_sec=limit)
        check(da["script_kv"]["turretNoAmmo"], "1")

        # Sub-check B: destroy both Malis cores -> chain destruction erases all surviving base 1 & 2 tactical buildings!
        actions_chain = [
            script_step(1.0, 0.0, 14, 0.05),
            script_step(0.0, -1.0, 10, 0.05),
            BUILD_BTN["turbine"],
            *click_world(289.5, 395.5, cl_e, ct_e),
            BUILD_BTN["node"],
            *click_world(285.5, 395.5, cl_e, ct_e),
            *click_world(285.5, 405.5, cl_e, ct_e),
            COMBAT_BTN["fab"],
            *click_world(281.5, 405.5, cl_e, ct_e),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 5,
            COMBAT_BTN["assault"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 6,
            *([shot("c1_chain")] if shots_dir else []),
            COMBAT_BTN["assault"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 5,
            *([shot("c2_vic")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions_chain, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["victory"], "true")
        check(int(kv["chainDestroyed"]) >= 4, True)
        check(int(kv["malisBldgsDestroyed"]) >= 6, True)
        save_shot(temp, shots_dir, data, "c1_chain", "04_core1_chain_boom.png")
        save_shot(temp, shots_dir, data, "c2_vic", "05_core2_victory_erased.png")
        return prepared, {"turretNoAmmo": da["script_kv"]["turretNoAmmo"], "chainDestroyed": kv["chainDestroyed"], "malisBldgsDestroyed": kv["malisBldgsDestroyed"], "victory": kv["victory"]}

    if case == "fallback_2048_destroyed_buildings_persist":
        cl, ct = 303.1 - 17.5, 351.8 - 9.84375
        actions = [
            script_step(1.0, 0.0, 58, 0.05),
            script_step(0.0, -1.0, 116, 0.05),
            COMBAT_BTN["breach"],
            *click_world(301.5, 352.5, cl, ct),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 7,
            LEFT_BTN["pack_2048"],
            script_step(1.0, 0.0, 58, 0.05),
            script_step(0.0, -1.0, 116, 0.05),
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("g2048")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(data["current_map"], "onset_2048")
        check(kv["pack"], "fallback")
        check(int(kv["malisBldgsDestroyed"]) >= 1, True)
        save_shot(temp, shots_dir, data, "g2048", "06_weapons_ai_2048.png")
        return prepared, {"pack": kv["pack"], "malisBldgsDestroyed": kv["malisBldgsDestroyed"]}

    raise ValueError(f"unknown case {case}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--case", required=True,
                        choices=["preset_743_manifest_and_layers",
                                 "real_flying_projectile_armor_and_pierce",
                                 "enemy_malis_breach_counterfire_and_repair",
                                 "enemy_tank_fabricator_spawns_malis_stell",
                                 "core_destruction_chain_explosion_and_ammo_guard",
                                 "fallback_2048_destroyed_buildings_persist"])
    args = parser.parse_args()
    extra = {}
    with TemporaryDirectory(prefix="onset-weapons-ai-") as temp:
        prepared = perf_counter()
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
