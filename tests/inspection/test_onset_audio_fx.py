"""One check per invocation for Stage F verbatim Mindustry audio, layered BGM, Fx particles, and shockwave rings."""
from time import perf_counter
START = perf_counter()

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "client"))
from menu_probe import click, shot, read_capture

LEFT_BTN = {
    "go_malis1": click(100, 218),
    "fire_btn": click(100, 317),
    "pack_2048": click(100, 578),
}

BUILD_BTN = {
    "fire": click(1176, 130),
    "duct": click(1176, 163),
    "turbine": click(1176, 229),
    "decon": click(1176, 295),
    "rot": click(1176, 342),
    "node": click(1176, 448),
    "mine": click(1176, 547),
}

COMBAT_BTN = {
    "fab": click(322, 72),
    "breach": click(471, 72),
    "select": click(623, 72),
    "assault": click(779, 72),
}

EXPECTED_SOUNDS = {
    "bgm_ambient": "audio/music/game1.ogg",
    "bgm_combat": "audio/music/boss1.ogg",
    "sfx_land": "audio/music/land.ogg",
    "sfx_place": "audio/sounds/blockPlace1.ogg",
    "sfx_break": "audio/sounds/blockBreak1.ogg",
    "sfx_rotate": "audio/sounds/blockRotate.ogg",
    "sfx_unit_create": "audio/sounds/unitCreate.ogg",
    "sfx_shoot_evoke": "audio/sounds/shootMissilePlasmaShort.ogg",
    "sfx_shoot_stell": "audio/sounds/shootStell.ogg",
    "sfx_shoot_breach": "audio/sounds/shootBreach.ogg",
    "sfx_core_explode": "audio/sounds/explosionCore.ogg",
    "sfx_unit_explode": "audio/sounds/unitExplode1.ogg",
    "sfx_block_explode": "audio/sounds/blockExplode1.ogg",
    "sfx_hit_plasma": "audio/sounds/explosionPlasmaSmall.ogg",
    "sfx_mine": "audio/sounds/loopMineBeam.ogg",
    "sfx_ui": "audio/sounds/uiButton.ogg",
    "sfx_victory": "audio/sounds/uiUnlock.ogg",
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
    attr_text = (ROOT / "assets" / "ATTRIBUTION.md").read_text(encoding="utf8")
    attr_sha = {
        m.group(1): m.group(2)
        for m in re.finditer(r"\| `((?:music|sounds)/[^`]+\.ogg)` \| \d+ \| `([0-9a-f]{64})` \|", attr_text)
    }
    check(len(attr_sha) >= 17, True)
    for rel, digest in attr_sha.items():
        p = ROOT / "assets" / rel
        check(p.exists(), True)
        check(sha256(p.read_bytes()).hexdigest(), digest)

    m = read(root / "main/metrics.json")
    c = read(root / "compact/metrics.json")
    check(m["stage"] in ("F", "G", "H", "I", "J", "K", "L", "M"), True)
    check(c["stage"] in ("F", "G", "H", "I", "J", "K", "L", "M"), True)
    for folder in ("main", "compact"):
        proj = root / folder / "project"
        pj = read(proj / "project.json")
        for _k, _v in EXPECTED_SOUNDS.items():
            check(pj["sound_assets"].get(_k), _v)
        check([b["name"] for b in pj["layered_bgm"]], ["ambient", "combat"])
        check([p["id"] for p in pj["particles"]], ["fx_dust", "fx_spark", "fx_explode"])
        for skey, srel in EXPECTED_SOUNDS.items():
            ap = proj / srel
            check(ap.exists(), True)
            raw_rel = srel.removeprefix("audio/")
            check(sha256(ap.read_bytes()).hexdigest(), attr_sha[raw_rel])


def run_case(case: str, root: Path, player: Path, temp: Path, shots_dir: Path | None):
    proj_main = root / "main/project"
    limit = 18.0 if shots_dir else 9.4

    if case == "ambient_bgm_and_build_sfx_fx":
        cl, ct = 277.0 - 17.5, 404.0 - 9.84375
        actions = [
            BUILD_BTN["duct"],
            BUILD_BTN["rot"],
            *click_world(281.5, 404.5, cl, ct),
            BUILD_BTN["decon"],
            *click_world(281.5, 404.5, cl, ct),
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("build_fx")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        sfx = data["node_script_sfx_played"]
        bw = data["bgm_layer_weights"]
        check(bw["ambient"] >= 0.99, True)
        check(bw["combat"] <= 0.01, True)
        for req in ("sfx_land", "sfx_ui", "sfx_rotate", "sfx_place", "sfx_break"):
            check(req in sfx, True)
        check(data["spatial_sfx_played"] >= 2, True)
        check(data["active_particles"] > 0, True)
        save_shot(temp, shots_dir, data, "build_fx", "01_build_dust_fx.png")
        return prepared, {"bgm": bw, "spatial": data["spatial_sfx_played"], "particles": data["active_particles"], "sfx_count": len(sfx)}

    if case == "evoke_fire_and_mine_beam_fx":
        cl, ct = 283.3 - 17.5, 404.0 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            LEFT_BTN["fire_btn"],
            BUILD_BTN["mine"],
            *click_world(290.5, 405.5, cl, ct),
            *[script_step(0.0, 0.0, 1, 0.016)] * 3,
            *([shot("evoke_fx")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        sfx = data["node_script_sfx_played"]
        check("sfx_shoot_evoke" in sfx, True)
        check("sfx_mine" in sfx, True)
        check(data["active_particles"] > 0, True)
        save_shot(temp, shots_dir, data, "evoke_fx", "02_evoke_fire_mine_fx.png")
        return prepared, {"particles": data["active_particles"], "has_shoot": True, "has_mine": True}

    if case == "fabricate_stell_and_turret_fire_fx":
        cl, ct = 283.3 - 17.5, 399.5 - 9.84375
        cl_m1, ct_m1 = 288.0 - 17.5, 314.0 - 9.84375
        actions = [
            # Place breach turret FIRST at Malis 1, fire 2 shots, deconstruct (+25 Be refund) so core has plenty of Be for fab + stell.
            LEFT_BTN["go_malis1"],
            COMBAT_BTN["breach"],
            *click_world(294.5, 317.5, cl_m1, ct_m1),
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 2,
            *([shot("turret_fx")] if shots_dir else []),
            click(1176, 295),  # Deconstruct breach (+25 Be refund, stops ammo drain during flight)
            *click_world(294.5, 317.5, cl_m1, ct_m1),
            click(100, 185),  # Player Core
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
            *[script_step(0.0, 0.0, 1, 0.016)] * 3,
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        sfx = data["node_script_sfx_played"]
        bw = data["bgm_layer_weights"]
        for req in ("sfx_unit_create", "sfx_shoot_breach", "sfx_hit_plasma"):
            check(req in sfx, True)
        check(bw["combat"] >= 0.99, True)
        check(data["spatial_sfx_played"] >= 1, True)
        check(data["active_particles"] > 0, True)
        save_shot(temp, shots_dir, data, "turret_fx", "03_turret_combat_fx.png")
        return prepared, {"bgm": bw, "particles": data["active_particles"], "tanks": data["script_kv"]["tanks"]}

    if case == "malis_core_explosion_and_victory_audio":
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
            *[script_step(0.0, 0.0, 1, 0.016)] * 4,
            *([shot("boom")] if shots_dir else []),
            *[script_step(0.0, 0.0, 1, 0.016)] * 2,
            COMBAT_BTN["assault"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 5,
            *([shot("vic_fx")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        sfx = data["node_script_sfx_played"]
        kv = data["script_kv"]
        bw = data["bgm_layer_weights"]
        check(kv["victory"], "true")
        check(kv["bgm"], "victory")
        for req in ("sfx_unit_explode", "sfx_core_explode", "sfx_block_explode", "sfx_victory"):
            check(req in sfx, True)
        check(bw["ambient"] >= 0.99, True)
        check(data["active_particles"] > 0, True)
        save_shot(temp, shots_dir, data, "boom", "04_core_explosion_fx.png")
        save_shot(temp, shots_dir, data, "vic_fx", "05_victory_audio_fx.png")
        return prepared, {"victory": kv["victory"], "bgm": kv["bgm"], "particles": data["active_particles"]}

    if case == "fallback_2048_audio_fx_parity":
        cl, ct = 277.0 - 17.5, 404.0 - 9.84375
        actions = [
            LEFT_BTN["pack_2048"],
            BUILD_BTN["duct"],
            *click_world(281.5, 404.5, cl, ct),
            LEFT_BTN["fire_btn"],
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("fx_2048")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        sfx = data["node_script_sfx_played"]
        bw = data["bgm_layer_weights"]
        check(data["current_map"], "onset_2048")
        check(data["script_kv"]["pack"], "fallback")
        for req in ("sfx_ui", "sfx_place", "sfx_shoot_evoke"):
            check(req in sfx, True)
        check(bw["ambient"] >= 0.99, True)
        check(data["active_particles"] > 0, True)
        save_shot(temp, shots_dir, data, "fx_2048", "06_audio_fx_2048.png")
        return prepared, {"pack": data["script_kv"]["pack"], "bgm": bw, "particles": data["active_particles"]}

    raise ValueError(f"unknown case {case}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--case", required=True,
                        choices=["audio_assets_and_manifest_parity", "ambient_bgm_and_build_sfx_fx",
                                 "evoke_fire_and_mine_beam_fx", "fabricate_stell_and_turret_fire_fx",
                                 "malis_core_explosion_and_victory_audio", "fallback_2048_audio_fx_parity"])
    args = parser.parse_args()
    extra = {}
    with TemporaryDirectory(prefix="onset-audio-fx-") as temp:
        prepared = perf_counter()
        if args.case == "audio_assets_and_manifest_parity":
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
