"""One check per invocation for Stage J GameState pause, PausedDialog, SettingsMenuDialog, Objective modal, MenuFragment, multi-slot save/load, and hotkeys."""
from time import perf_counter
START = perf_counter()

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "client"))
from menu_probe import click, shot, read_capture

RAIL_BTN = {
    "pause": click(60, 605),
    "menu": click(139, 605),
}

BUILD_BTN = {
    "turbine": click(1176, 229),
    "wall": click(1176, 262),
}

PAUSE_BTN = {
    "resume": click(512, 189),
    "obj": click(768, 189),
    "settings": click(512, 233),
    "restart": click(768, 233),
    "s1": click(470, 308),
    "s2": click(640, 308),
    "s3": click(810, 308),
    "l1": click(470, 350),
    "l2": click(640, 350),
    "l3": click(810, 350),
    "quit": click(640, 558),
}

SET_BTN = {
    "bgm_dn": click(702, 228),
    "sfx_dn": click(702, 264),
    "p2048": click(912, 335),
    "back": click(640, 563),
}

OBJ_BTN = {
    "close": click(640, 507),
}

MENU_BTN = {
    "play": click(214, 257),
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


def clean_saves(project: Path):
    sdir = project / "saves"
    if sdir.exists():
        shutil.rmtree(sdir)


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
    check(m["stage"] in ("J", "K", "L", "M"), True)
    check(c["stage"] in ("J", "K", "L", "M"), True)
    check(m["java_source_ref"], "40da0047a1")
    check(m["save_slots"], 3)
    for d in ("pause_modal", "settings_modal", "objective_modal", "menu_modal"):
        check(d in m["dialogs"], True)
    for k in ("P", "O", "J", "N", "H", "T", "V", "F5", "F9", "Esc"):
        check(k in m["hotkeys"], True)


def run_case(case: str, root: Path, player: Path, temp: Path, shots_dir: Path | None):
    proj_main = root / "main/project"
    limit = 18.0 if shots_dir else 9.4

    if case == "menu_pause_hotkeys_manifest":
        check_manifest(root)
        m = read(root / "main/metrics.json")
        return perf_counter(), {"java_source_ref": m["java_source_ref"], "save_slots": m["save_slots"]}

    if case == "true_pause_freezes_simulation_and_resumes":
        cl, ct = 277.0 - 17.5, 404.0 - 9.84375
        actions_before = [
            script_step(0.0, 0.0, 2, 0.016),
            key_act("key_shop"),  # P -> pause (banner only)
        ]
        with TemporaryDirectory(prefix="onset-p0-") as td0:
            d0, _, _ = run_player(player, proj_main, actions_before, Path(td0), limit_sec=limit)
            visits_paused_start = int(d0["script_kv"]["cteVisits"])
            check(d0["script_kv"]["gameState"], "paused")
            check(d0["script_kv"]["paused"], "true")

        actions_frozen = [
            script_step(0.0, 0.0, 2, 0.016),
            key_act("key_shop"),  # P -> pause
            BUILD_BTN["wall"],
            *click_world(282.5, 404.5, cl, ct),  # blocked while paused!
            script_step(0.0, 0.0, 6, 0.05),      # 6 ticks MUST NOT advance cteVisits!
            *([shot("paused")] if shots_dir else []),
        ]
        data_f, _, prepared = run_player(player, proj_main, actions_frozen, temp, limit_sec=limit)
        kv_f = data_f["script_kv"]
        check(kv_f["gameState"], "paused")
        check(int(kv_f["cteVisits"]), visits_paused_start)
        check(kv_f["walls"], "0")
        check(kv_f["beryllium"], "150")
        save_shot(temp, shots_dir, data_f, "paused", "01_paused_freeze_banner.png")

        with TemporaryDirectory(prefix="onset-pr-") as tdr:
            dr, _, _ = run_player(player, proj_main, [
                script_step(0.0, 0.0, 2, 0.016),
                key_act("key_shop"),
                script_step(0.0, 0.0, 4, 0.05),
                key_act("key_shop"),  # resume!
                script_step(0.0, 0.0, 2, 0.016),
            ], Path(tdr), limit_sec=limit)
            check(dr["script_kv"]["gameState"], "playing")
            check(int(dr["script_kv"]["cteVisits"]) > visits_paused_start, True)
        return prepared, {"visitsFrozenAt": visits_paused_start, "visitsAfterResume": dr["script_kv"]["cteVisits"]}

    if case == "esc_pause_dialog_objective_and_settings_audio":
        with TemporaryDirectory(prefix="onset-pm-") as tdp:
            dp, _, _ = run_player(player, proj_main, [
                key_act("key_esc"),
                script_step(0.0, 0.0, 1, 0.016),
                *([shot("pause_dlg")] if shots_dir else []),
            ], Path(tdp), limit_sec=limit)
            check(dp["script_kv"]["modal"], "pause")
            check(dp["script_kv"]["gameState"], "paused")
            save_shot(Path(tdp), shots_dir, dp, "pause_dlg", "02_paused_dialog.png")

        with TemporaryDirectory(prefix="onset-ob-") as tdo:
            do, _, _ = run_player(player, proj_main, [
                key_act("key_esc"),
                PAUSE_BTN["obj"],
                script_step(0.0, 0.0, 1, 0.016),
                *([shot("obj_dlg")] if shots_dir else []),
                OBJ_BTN["close"],
            ], Path(tdo), limit_sec=limit)
            check(do["script_kv"]["modal"], "pause")
            save_shot(Path(tdo), shots_dir, do, "obj_dlg", "03_sector_objective_dialog.png")

        data, _, prepared = run_player(player, proj_main, [
            key_act("key_esc"),
            PAUSE_BTN["settings"],
            SET_BTN["bgm_dn"],
            SET_BTN["bgm_dn"],  # 100 -> 50%
            SET_BTN["sfx_dn"],  # 100 -> 75%
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("set_dlg")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["modal"], "settings")
        check(kv["volMusic"], "50")
        check(kv["volSfx"], "75")
        check(kv["audio.bus.bgm"], "0.50")
        check(kv["audio.bus.sfx"], "0.75")
        save_shot(temp, shots_dir, data, "set_dlg", "04_settings_audio_graphics.png")
        return prepared, {"volMusic": kv["volMusic"], "volSfx": kv["volSfx"], "busBgm": kv["audio.bus.bgm"], "busSfx": kv["audio.bus.sfx"]}

    if case == "multi_slot_save_load_and_restart_sector":
        clean_saves(proj_main)
        try:
            cl, ct = 283.3 - 17.5, 399.5 - 9.84375
            actions = [
                script_step(1.0, 0.0, 14, 0.05),
                script_step(0.0, -1.0, 10, 0.05),
                BUILD_BTN["wall"],
                *click_world(282.5, 404.5, cl, ct),   # Be=144, walls=1
                key_act("key_esc"),
                PAUSE_BTN["s1"],                      # Slot 1: Be=144, power=0, walls=1
                PAUSE_BTN["resume"],
                BUILD_BTN["turbine"],
                *click_world(289.5, 395.5, cl, ct),   # Be=84, power=60, walls=1
                key_act("key_esc"),
                PAUSE_BTN["s2"],                      # Slot 2: Be=84, power=60, walls=1
                PAUSE_BTN["restart"],                 # Full clean reset -> Be=150, power=0, walls=0
                script_step(0.0, 0.0, 2, 0.016),
            ]
            with TemporaryDirectory(prefix="onset-rst-") as tdr:
                dr, _, _ = run_player(player, proj_main, actions, Path(tdr), limit_sec=limit)
                check(dr["script_kv"]["beryllium"], "150")
                check(dr["script_kv"]["power"], "0")
                check(dr["script_kv"]["walls"], "0")
                check(dr["script_kv"]["cteLive"], "0")

            # Load Slot 1 -> Be=144, power=0
            with TemporaryDirectory(prefix="onset-l1-") as tdl1:
                d1, _, _ = run_player(player, proj_main, [
                    key_act("key_esc"),
                    PAUSE_BTN["l1"],
                    script_step(0.0, 0.0, 2, 0.016),
                ], Path(tdl1), limit_sec=limit)
                check(d1["script_kv"]["activeSlot"], "1")
                check(d1["script_kv"]["beryllium"], "144")
                check(d1["script_kv"]["power"], "0")

            # Load Slot 2 -> Be=84, power=60
            data, _, prepared = run_player(player, proj_main, [
                key_act("key_esc"),
                PAUSE_BTN["l2"],
                script_step(0.0, 0.0, 2, 0.016),
            ], temp, limit_sec=limit)
            kv = data["script_kv"]
            check(kv["activeSlot"], "2")
            check(kv["beryllium"], "84")
            check(kv["power"], "60")
            return prepared, {"resetOk": True, "slot1Be": d1["script_kv"]["beryllium"], "slot2Be": kv["beryllium"], "slot2Pwr": kv["power"]}
        finally:
            clean_saves(proj_main)

    if case == "menu_fragment_roundtrip_and_hotkeys":
        actions = [
            key_act("key_esc"),
            PAUSE_BTN["quit"],
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("menu_dlg")] if shots_dir else []),
        ]
        with TemporaryDirectory(prefix="onset-mn-") as tdm:
            dm, _, _ = run_player(player, proj_main, actions, Path(tdm), limit_sec=limit)
            check(dm["script_kv"]["gameState"], "menu")
            check(dm["script_kv"]["modal"], "menu")
            save_shot(Path(tdm), shots_dir, dm, "menu_dlg", "05_main_menu_fragment.png")

        data, _, prepared = run_player(player, proj_main, [
            key_act("key_esc"),
            PAUSE_BTN["quit"],
            MENU_BTN["play"],
            key_act("key_h"),   # TankFab (tool 12)
            key_act("key_t"),   # Breach (tool 13)
            key_act("key_bag"), # Box Select (tool 15)
            key_act("key_n"),   # Toggle Minimap off
            key_act("key_v"),   # Core focus (resets tool 0)
            script_step(0.0, 0.0, 1, 0.016),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["gameState"], "playing")
        check(kv["minimap"], "false")
        check(kv["toolName"], "Fly / Fire")
        return prepared, {"gameState": kv["gameState"], "minimapAfterN": kv["minimap"], "toolAfterV": kv["toolName"]}

    if case == "fallback_2048_menu_settings_parity":
        data, _, prepared = run_player(player, proj_main, [
            key_act("key_esc"),
            PAUSE_BTN["settings"],
            SET_BTN["p2048"],
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("j2048")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(data["current_map"], "onset_2048")
        check(kv["pack"], "fallback")
        check(kv["modal"], "settings")
        save_shot(temp, shots_dir, data, "j2048", "06_menu_pause_2048.png")
        return prepared, {"pack": kv["pack"], "modal": kv["modal"]}

    raise ValueError(f"unknown case {case}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--case", required=True,
                        choices=["menu_pause_hotkeys_manifest",
                                 "true_pause_freezes_simulation_and_resumes",
                                 "esc_pause_dialog_objective_and_settings_audio",
                                 "multi_slot_save_load_and_restart_sector",
                                 "menu_fragment_roundtrip_and_hotkeys",
                                 "fallback_2048_menu_settings_parity"])
    args = parser.parse_args()
    extra = {}
    with TemporaryDirectory(prefix="onset-menu-pause-") as temp:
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
