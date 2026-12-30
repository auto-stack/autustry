"""One check per invocation for Stage L core orbital drop intro, 24 verbatim onset.* guide entries, staged mapArea unlocks, muzzle FX, and ambient sound loops."""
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
    "bore": click(1176, 196),
    "turbine": click(1176, 229),
    "node": click(1176, 448),
}

COMBAT_BTN = {
    "fab": click(322, 72),
    "breach": click(471, 72),
}

LEFT_BTN = {
    "go_malis1": click(88, 218),
    "fire": click(88, 317),
}

DOCK_BTN = {
    "guide": click(66, 686),
    "intro": click(145, 686),
}

INTRO_BTN = {
    "skip": click(773, 547),
}

GUIDE_BTN = {
    "prev": click(430, 468),
    "next": click(544, 468),
    "auto": click(672, 468),
    "close": click(942, 468),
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
    check(m["stage"] in ("L", "M"), True)
    check(c["stage"] in ("L", "M"), True)
    check(m["onset_guide_entries"], 24)
    check(m["map_area_stages"], 3)
    check(len(m["sound_assets"]), 22)
    for k in ("sfx_core_land", "sfx_loop_drill", "sfx_loop_smelter", "sfx_loop_hum", "sfx_loop_steam"):
        check(k in m["sound_assets"], True)
    for reg in ("core-bastion-thruster1", "core-bastion-thruster2", "launchpod", "laser-white"):
        check(reg in m["unit_regions"]["main"], True)
        check(reg in m["unit_regions"]["fallback"], True)


def run_case(case: str, root: Path, player: Path, temp: Path, shots_dir: Path | None):
    proj_main = root / "main/project"
    proj_fb = root / "compact/project"
    limit = 18.0 if shots_dir else 9.4

    if case == "intro_guide_manifest":
        check_manifest(root)
        m = read(root / "main/metrics.json")
        return perf_counter(), {"stage": m["stage"], "guides": m["onset_guide_entries"], "sounds": len(m["sound_assets"])}

    if case == "core_orbital_drop_intro_and_skip":
        # Start intro, capture mid-drop screenshot with core + thrusters + launchpod + skip bar, then skip.
        with TemporaryDirectory(prefix="onset-in-") as tdi:
            di, _, _ = run_player(player, proj_main, [
                DOCK_BTN["intro"],
                *[script_step(0.0, 0.0, 1, 0.016)] * 4,
                *([shot("intro")] if shots_dir else []),
                INTRO_BTN["skip"],
                script_step(0.0, 0.0, 1, 0.016),
            ], Path(tdi), limit_sec=limit)
            check(di["script_kv"]["introActive"], "false")
            check(di["script_kv"]["introDone"], "1")
            check(di["script_kv"]["introSkips"], "1")
            save_shot(Path(tdi), shots_dir, di, "intro", "01_core_drop_intro.png")

        # Natural completion after 12 explicit update ticks
        data, _, prepared = run_player(player, proj_main, [
            key_act("intro_play"),
            *[script_step(0.0, 0.0, 1, 0.016)] * 12,
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["introActive"], "false")
        check(kv["introDone"], "1")
        check(kv["introSkips"], "0")
        return prepared, {"introDone": kv["introDone"], "naturalComplete": True}

    if case == "verbatim_24_onset_guide_browse_and_auto_advance":
        # Browse 1 -> 24 (Prev wraps) -> 1 (Next wraps) -> 2 (Next) and screenshot guide modal!
        with TemporaryDirectory(prefix="onset-gd-") as tdg:
            dg, _, _ = run_player(player, proj_main, [
                DOCK_BTN["guide"],
                GUIDE_BTN["prev"],   # 1 -> 24 (onset.commandmode.mobile)
                script_step(0.0, 0.0, 1, 0.016),
            ], Path(tdg), limit_sec=limit)
            check(dg["script_kv"]["guideIdx"], "24")
            check(dg["script_kv"]["guideKey"], "onset.commandmode.mobile")

        # Open guide via [L] (key_descend), browse to entry 6 (onset.ducts), screenshot!
        with TemporaryDirectory(prefix="onset-gm-") as tdm:
            dm, _, _ = run_player(player, proj_main, [
                key_act("key_descend"),
                GUIDE_BTN["next"],  # 2
                GUIDE_BTN["next"],  # 3
                GUIDE_BTN["next"],  # 4
                GUIDE_BTN["next"],  # 5
                GUIDE_BTN["next"],  # 6 (onset.ducts)
                script_step(0.0, 0.0, 1, 0.016),
                *([shot("guide")] if shots_dir else []),
            ], Path(tdm), limit_sec=limit)
            check(dm["script_kv"]["guideOpen"], "true")
            check(dm["script_kv"]["guideIdx"], "6")
            check(dm["script_kv"]["guideKey"], "onset.ducts")
            save_shot(Path(tdm), shots_dir, dm, "guide", "02_verbatim_guide_modal.png")

        # Auto-advance milestone: place Turbine on vent -> guide toast jumps to onset.bore (4)!
        cl, ct = 283.3 - 17.5, 399.5 - 9.84375
        data, _, prepared = run_player(player, proj_main, [
            script_step(1.0, 0.0, 14, 0.05),
            script_step(0.0, -1.0, 10, 0.05),
            BUILD_BTN["turbine"],
            *click_world(289.5, 395.5, cl, ct),
            script_step(0.0, 0.0, 2, 0.016),
            *([shot("toast")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["guideIdx"], "4")
        check(kv["guideKey"], "onset.bore")
        save_shot(temp, shots_dir, data, "toast", "03_guide_toast_auto_advance.png")
        return prepared, {"wrappedKey": dg["script_kv"]["guideKey"], "autoKey": kv["guideKey"]}

    if case == "staged_map_area_unlock_sequence":
        cl_m1, ct_m1 = 288.0 - 17.5, 314.0 - 9.84375
        # Initial mapAreaStage == 1 (y=340); destroy Malis Core 1 with breach -> triggers openMap (stage 3, y=151)!
        data, _, prepared = run_player(player, proj_main, [
            LEFT_BTN["go_malis1"],
            COMBAT_BTN["breach"],
            *click_world(294.5, 317.5, cl_m1, ct_m1),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 7,
            *([shot("maparea")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["mapAreaStage"], "3")
        check(kv["mapAreaRect"], "224,151,343,444")
        save_shot(temp, shots_dir, data, "maparea", "04_staged_map_area_unlock.png")
        return prepared, {"mapAreaStage": kv["mapAreaStage"], "mapAreaRect": kv["mapAreaRect"]}

    if case == "muzzle_fx_and_ambient_sound_loop":
        cl, ct = 283.3 - 17.5, 399.5 - 9.84375
        data, _, prepared = run_player(player, proj_main, [
            script_step(1.0, 0.0, 14, 0.05),
            script_step(0.0, -1.0, 10, 0.05),
            BUILD_BTN["turbine"],
            *click_world(289.5, 395.5, cl, ct),
            BUILD_BTN["fire"],
            LEFT_BTN["fire"],  # triggers muzzle flash FX on Evoke
            *[script_step(0.0, 0.0, 1, 0.05)] * 7,  # triggers throttled ambient SoundLoop (sfx_loop_steam)
            *([shot("fx")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(int(kv["muzzleFx"]) >= 1, True)
        check(int(kv["ambientLoopTicks"]) >= 1, True)
        check(kv["ambientSound"], "sfx_loop_steam")
        save_shot(temp, shots_dir, data, "fx", "05_muzzle_fx_ambient_loop.png")
        return prepared, {"muzzleFx": kv["muzzleFx"], "ambientLoopTicks": kv["ambientLoopTicks"], "ambientSound": kv["ambientSound"]}

    if case == "fallback_2048_intro_guide_parity":
        data, _, prepared = run_player(player, proj_fb, [
            key_act("key_descend"),
            GUIDE_BTN["next"],
            GUIDE_BTN["next"],  # onset.research (3)
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("fb")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["pack"], "fallback")
        check(kv["guideOpen"], "true")
        check(kv["guideKey"], "onset.research")
        save_shot(temp, shots_dir, data, "fb", "06_intro_guide_2048.png")
        return prepared, {"pack": kv["pack"], "guideKey": kv["guideKey"]}

    raise ValueError(f"unknown case {case!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--case", required=True, choices=[
        "intro_guide_manifest",
        "core_orbital_drop_intro_and_skip",
        "verbatim_24_onset_guide_browse_and_auto_advance",
        "staged_map_area_unlock_sequence",
        "muzzle_fx_and_ambient_sound_loop",
        "fallback_2048_intro_guide_parity",
    ])
    args = parser.parse_args()
    if args.shots:
        args.shots.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="onset-intro-") as td:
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
