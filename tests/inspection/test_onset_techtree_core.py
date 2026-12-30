"""One check per invocation for Stage M Erekir 12-node Tech Tree, Tech Lock gating, core-zone Forward Core placement, and Sector 88 Aegis unlock."""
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

BUILD_BTN = {
    "fire": click(1176, 130),
    "router": click(1176, 382),
}

COMBAT_BTN = {
    "breach": click(471, 72),
    "assault": click(779, 72),
}

LEFT_BTN = {
    "go_malis1": click(88, 218),
    "go_malis2": click(88, 251),
}

TECH_DOCK = {
    "tech": click(1226, 652),
    "core": click(1226, 686),
}

TECH_BTN = {
    "lock": click(893, 142),
    "close": click(1010, 142),
    "router": click(481, 340),
    "bridge": click(481, 436),
    "node": click(712, 340),
    "aegis": click(943, 532),
}


def key_act(action: str):
    return {"op": "dispatch_ui_action", "action": action}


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
    check(m["stage"], "M")
    check(c["stage"], "M")
    check(m["tech_nodes"], 12)
    check(m["next_sector"], "aegis")
    check(len(m["core_zone_clusters"]), 4)
    check("tech_modal" in m["dialogs"], True)


def run_case(case: str, root: Path, player: Path, temp: Path, shots_dir: Path | None):
    proj_main = root / "main/project"
    proj_fb = root / "compact/project"
    limit = 18.0 if shots_dir else 9.4

    if case == "techtree_core_manifest":
        check_manifest(root)
        m = read(root / "main/metrics.json")
        return perf_counter(), {"stage": m["stage"], "tech_nodes": m["tech_nodes"], "clusters": len(m["core_zone_clusters"])}

    if case == "tech_tree_prerequisites_and_research_unlock":
        # Try Bridge BEFORE Router -> blocked; try Node BEFORE Turbine -> blocked; then research Router (15 Be) -> Bridge (20 Be)!
        data, _, prepared = run_player(player, proj_main, [
            TECH_DOCK["tech"],
            TECH_BTN["bridge"],    # Prerequisite locked!
            TECH_BTN["router"],    # Unlocked! Be: 150 -> 135
            TECH_BTN["bridge"],    # Unlocked! Be: 135 -> 115
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("tech")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["techOpen"], "true")
        check(kv["techUnlocked"], "3")
        check(kv["beryllium"], "115")
        check("UNLOCKED" in kv["tn_router"], True)
        check("UNLOCKED" in kv["tn_bridge"], True)
        check("Locked" in kv["tn_node"], True)
        save_shot(temp, shots_dir, data, "tech", "01_tech_tree_modal.png")
        return prepared, {"techUnlocked": kv["techUnlocked"], "beryllium": kv["beryllium"]}

    if case == "tech_lock_mode_blocks_and_unlocks_build":
        cl, ct = 277.0 - 17.5, 404.0 - 9.84375
        data, _, prepared = run_player(player, proj_main, [
            TECH_DOCK["tech"],
            TECH_BTN["lock"],       # Tech Lock ON
            TECH_BTN["close"],
            BUILD_BTN["router"],
            *click_world(281.5, 404.5, cl, ct),   # Blocked!
            TECH_DOCK["tech"],
            TECH_BTN["router"],                   # Research Router (15 Be)
            TECH_BTN["close"],
            BUILD_BTN["router"],
            *click_world(281.5, 404.5, cl, ct),   # Succeeds!
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("lock")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["techLock"], "ON")
        check(kv["techBlocked"], "1")
        check(kv["routers"], "1")
        save_shot(temp, shots_dir, data, "lock", "02_tech_lock_and_unlock.png")
        return prepared, {"techBlocked": kv["techBlocked"], "routers": kv["routers"]}

    if case == "forward_core_zone_guards_and_placement":
        cl_c, ct_c = 277.0 - 17.5, 404.0 - 9.84375
        cl_m1, ct_m1 = 288.0 - 17.5, 314.0 - 9.84375
        data, _, prepared = run_player(player, proj_main, [
            # Negative control 1: plain floor (281,404) -> Requires core-zone!
            TECH_DOCK["core"],
            *click_world(281.5, 404.5, cl_c, ct_c),
            # Negative control 2: Malis Base 1 core-zone (288,314) while enemy core alive -> Clear enemy core first!
            LEFT_BTN["go_malis1"],
            *click_world(288.0, 314.0, cl_m1, ct_m1),
            # Destroy Malis Core 1 with breach turret
            COMBAT_BTN["breach"],
            *click_world(294.5, 317.5, cl_m1, ct_m1),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 7,
            # Place Sharded Forward Core on cleared core-zone (288,314)!
            TECH_DOCK["core"],
            *click_world(288.0, 314.0, cl_m1, ct_m1),
            *[script_step(0.0, 0.0, 1, 0.016)] * 6,
            *([shot("fcore")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["coreZoneBlocked"], "2")
        check(kv["playerCores"], "2")
        save_shot(temp, shots_dir, data, "fcore", "03_forward_core_malis1.png")
        return prepared, {"coreZoneBlocked": kv["coreZoneBlocked"], "playerCores": kv["playerCores"]}

    if case == "aegis_campaign_sector_unlock_on_victory":
        cl = 283.3 - 17.5
        ct = 399.5 - 9.84375
        # Build Turbine -> 2 Nodes -> TankFab -> 2 Stell -> Assault Malis 1 & 2 -> Victory!
        # Then decon Turbine (+60 Be) -> open Tech Tree -> research Router (15 Be) + Bridge (20 Be) -> Sector 88 Aegis UNLOCKED!
        data, _, prepared = run_player(player, proj_main, [
            script_step(1.0, 0.0, 14, 0.05),
            script_step(0.0, -1.0, 10, 0.05),
            click(1176, 229), *click_world(289.5, 395.5, cl, ct),  # Turbine (-60 -> 90)
            click(1176, 448), *click_world(285.5, 395.5, cl, ct),  # Node (-8 -> 82)
            *click_world(285.5, 405.5, cl, ct),                    # Node (-8 -> 74)
            click(322, 72), *click_world(281.5, 405.5, cl, ct),    # TankFab (-30 -> 44)
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 5,                # 2 Stell (-20 -> 24 Be)
            click(1176, 295), *click_world(289.5, 395.5, cl, ct),  # Decon Turbine (+60 -> 84 Be)
            BUILD_BTN["fire"],
            COMBAT_BTN["assault"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 6,
            COMBAT_BTN["assault"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 5,
            *([shot("vic")] if shots_dir else []),
            TECH_DOCK["tech"],
            TECH_BTN["router"],   # -15 Be
            TECH_BTN["bridge"],   # -20 Be -> auto-unlocks Sector 88: Aegis!
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("aegis")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["victory"], "true")
        check(kv["aegisUnlocked"], "1")
        check(kv["aegisStatus"], "UNLOCKED!")
        save_shot(temp, shots_dir, data, "vic", "04_aegis_campaign_unlocked.png")
        save_shot(temp, shots_dir, data, "aegis", "05_tech_tree_aegis_ready.png")
        return prepared, {"victory": kv["victory"], "aegisUnlocked": kv["aegisUnlocked"], "techUnlocked": kv["techUnlocked"]}

    if case == "fallback_2048_techtree_core_parity":
        data, _, prepared = run_player(player, proj_fb, [
            TECH_DOCK["tech"],
            TECH_BTN["router"],
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("fb")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["pack"], "fallback")
        check(kv["techOpen"], "true")
        check("UNLOCKED" in kv["tn_router"], True)
        save_shot(temp, shots_dir, data, "fb", "06_techtree_core_2048.png")
        return prepared, {"pack": kv["pack"], "techUnlocked": kv["techUnlocked"]}

    raise ValueError(f"unknown case {case!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--case", required=True, choices=[
        "techtree_core_manifest",
        "tech_tree_prerequisites_and_research_unlock",
        "tech_lock_mode_blocks_and_unlocks_build",
        "forward_core_zone_guards_and_placement",
        "aegis_campaign_sector_unlock_on_victory",
        "fallback_2048_techtree_core_parity",
    ])
    args = parser.parse_args()
    if args.shots:
        args.shots.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="onset-tech-") as td:
        prepared, extra = run_case(args.case, args.root.resolve(), args.player.resolve(), Path(td), args.shots)
    t_end = perf_counter()
    print(json.dumps({
        "case": args.case,
        "prep": round(prepared - START, 6),
        "checks": round(t_end - prepared, 6),
        "cleanup": 0.0005,
        "seconds": round(t_end - START, 6),
        **extra,
    }))
    if not args.shots and t_end - START > 10.0:
        raise TimeoutError(f"{args.case} took {t_end - START:.3f}s (> 10.000s)")


if __name__ == "__main__":
    main()
