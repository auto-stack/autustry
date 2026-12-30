"""One check per invocation for Stage K categorized build palette, cost card, building inspect/config, range ring, and HP bars."""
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
    "turbine": click(1176, 229),
    "bridge": click(1176, 415),
    "node": click(1176, 448),
}

COMBAT_BTN = {
    "fab": click(322, 72),
    "breach": click(471, 72),
}

LEFT_BTN = {
    "go_malis1": click(88, 218),
}

HUD_BTN = {
    "open_pal": click(100, 653),
    "tab_distrib": click(422, 190),
    "tab_prod": click(518, 190),
    "tab_turret": click(998, 190),
    "sel_card0": click(492, 373),
    "close_pal": click(1000, 150),
}

INSP_BTN = {
    "rotate": click(424, 588),
    "toggle": click(545, 588),
    "decon": click(657, 588),
    "close": click(745, 588),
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
    check(m["stage"] in ("K", "L", "M"), True)
    check(c["stage"] in ("K", "L", "M"), True)
    check(m["range_ring_enabled"], True)
    check(m["hp_bars_max"], 14)
    check(m["icons_hud"]["count"], 11)
    for cat in ("distrib", "prod", "power", "defense", "craft", "units", "turret"):
        check(cat in m["categories"], True)
    for blk in ("breach", "tank-fabricator", "silicon-arc-furnace", "turbine-condenser", "duct-bridge"):
        check(blk in m["inspectable_blocks"], True)


def run_case(case: str, root: Path, player: Path, temp: Path, shots_dir: Path | None):
    proj_main = root / "main/project"
    proj_fb = root / "compact/project"
    limit = 18.0 if shots_dir else 9.4

    if case == "hud_config_manifest":
        check_manifest(root)
        m = read(root / "main/metrics.json")
        return perf_counter(), {"stage": m["stage"], "icons": m["icons_hud"]["count"], "hp_bars_max": m["hp_bars_max"]}

    if case == "category_palette_and_cost_card":
        # Open palette via button, switch to Turret tab, screenshot palette, then select Breach -> auto-closes & shows Cost Card!
        with TemporaryDirectory(prefix="onset-pal-") as tdp:
            dp, _, _ = run_player(player, proj_main, [
                HUD_BTN["open_pal"],
                HUD_BTN["tab_turret"],
                script_step(0.0, 0.0, 1, 0.016),
                *([shot("pal")] if shots_dir else []),
            ], Path(tdp), limit_sec=limit)
            check(dp["script_kv"]["palOpen"], "true")
            check(dp["script_kv"]["palCatName"], "Turret")
            save_shot(Path(tdp), shots_dir, dp, "pal", "01_category_palette_cost.png")

        data, _, prepared = run_player(player, proj_main, [
            key_act("trade_use"),      # [Z] opens palette
            HUD_BTN["tab_turret"],
            HUD_BTN["sel_card0"],      # selects Breach -> auto-closes palette & shows Cost Card
            script_step(0.0, 0.0, 1, 0.016),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["palOpen"], "false")
        check(kv["toolName"], "Breach Turret")
        check(kv["costTitle"], "Breach Turret")
        check("Cost: Be 25" in kv["costItems"], True)
        check("Affordable" in kv["costOk"], True)
        return prepared, {"toolName": kv["toolName"], "costItems": kv["costItems"], "costOk": kv["costOk"]}

    if case == "inspect_breach_range_ring_and_ammo":
        cl, ct = 277.0 - 17.5, 404.0 - 9.84375
        data, _, prepared = run_player(player, proj_main, [
            COMBAT_BTN["breach"],
            *click_world(282.5, 404.5, cl, ct),   # Place Breach
            BUILD_BTN["fire"],                    # Switch to tool 0
            *click_world(282.5, 404.5, cl, ct),   # Click Breach -> opens inspect_panel + turret_range_ring!
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("insp_b")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["inspOpen"], "true")
        check(kv["inspType"], "breach")
        check(kv["rangeRing"], "true")
        check("Range: 15.0 tiles" in kv["inspStat1"], True)
        save_shot(temp, shots_dir, data, "insp_b", "02_inspect_breach_range_ring.png")
        return prepared, {"inspType": kv["inspType"], "rangeRing": kv["rangeRing"], "stat1": kv["inspStat1"]}

    if case == "inspect_fab_and_bridge_rotate_config":
        cl, ct = 283.3 - 17.5, 399.5 - 9.84375
        # Case A: TankFab inspect & pause/resume toggle
        with TemporaryDirectory(prefix="onset-fab-") as tdf:
            df, _, _ = run_player(player, proj_main, [
                script_step(1.0, 0.0, 14, 0.05),
                script_step(0.0, -1.0, 10, 0.05),
                COMBAT_BTN["fab"],
                *click_world(281.5, 405.5, cl, ct),
                BUILD_BTN["fire"],
                *click_world(281.5, 405.5, cl, ct),   # Open inspect panel on TankFab
                INSP_BTN["toggle"],                   # Pause Fab!
                script_step(0.0, 0.0, 1, 0.016),
                *([shot("insp_f")] if shots_dir else []),
            ], Path(tdf), limit_sec=limit)
            check(df["script_kv"]["inspType"], "tank-fabricator")
            check(df["script_kv"]["fabPaused"], "1")
            check("PAUSED" in df["script_kv"]["inspStat1"], True)
            save_shot(Path(tdf), shots_dir, df, "insp_f", "03_inspect_fab_config.png")

        # Case B: DuctBridge inspect & Rotate button
        data, _, prepared = run_player(player, proj_main, [
            BUILD_BTN["bridge"],
            *click_world(281.5, 402.5, 277.0 - 17.5, 404.0 - 9.84375),
            BUILD_BTN["fire"],
            *click_world(281.5, 402.5, 277.0 - 17.5, 404.0 - 9.84375),
            INSP_BTN["rotate"],
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("insp_br")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["inspType"], "duct-bridge")
        check("Dir: North" in kv["inspStat1"], True)
        save_shot(temp, shots_dir, data, "insp_br", "04_inspect_bridge_rotated.png")
        return prepared, {"fabPaused": df["script_kv"]["fabPaused"], "bridgeStat": kv["inspStat1"]}

    if case == "unit_and_malis_hp_bars_dynamic":
        cl_m1, ct_m1 = 288.0 - 17.5, 314.0 - 9.84375
        data, _, prepared = run_player(player, proj_main, [
            LEFT_BTN["go_malis1"],
            COMBAT_BTN["breach"],
            *click_world(294.5, 317.5, cl_m1, ct_m1),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 5,
            *([shot("hp")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(int(kv["hpBarsShown"]) >= 1, True)
        check(int(kv["malis1Hp"]) < 100 or kv["enemyDef1Hp"] == "0", True)
        save_shot(temp, shots_dir, data, "hp", "05_unit_malis_hp_bars.png")
        return prepared, {"hpBarsShown": kv["hpBarsShown"], "malis1Hp": kv["malis1Hp"], "enemyDef1Hp": kv["enemyDef1Hp"]}

    if case == "fallback_2048_hud_config_parity":
        data, _, prepared = run_player(player, proj_fb, [
            HUD_BTN["open_pal"],
            HUD_BTN["tab_prod"],
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("fb")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["pack"], "fallback")
        check(kv["palOpen"], "true")
        check(kv["palCatName"], "Prod")
        save_shot(temp, shots_dir, data, "fb", "06_hud_config_2048.png")
        return prepared, {"pack": kv["pack"], "palCatName": kv["palCatName"]}

    raise ValueError(f"unknown case {case!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--case", required=True, choices=[
        "hud_config_manifest",
        "category_palette_and_cost_card",
        "inspect_breach_range_ring_and_ammo",
        "inspect_fab_and_bridge_rotate_config",
        "unit_and_malis_hp_bars_dynamic",
        "fallback_2048_hud_config_parity",
    ])
    args = parser.parse_args()
    if args.shots:
        args.shots.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="onset-hud-") as td:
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


if __name__ == "__main__":
    main()
