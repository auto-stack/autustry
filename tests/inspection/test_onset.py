"""One check per invocation against prebuilt full 512x512 The Onset projects and dev player."""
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
from menu_probe import click, shot, read_capture, ESC
from world_probe import pan, zoom

# Button centers matching examples/onset/build.py (1280x720 logical viewport).
# rail is at (12, 12); layer button i is at (12, 34+i*33, 132, 27) relative to rail.
BTN = {
    "floor": click(90, 59),
    "edges": click(90, 92),
    "vents": click(90, 125),
    "shadows": click(90, 158),
    "walls": click(90, 191),
    "dark": click(90, 224),
    "overlays": click(90, 257),
    "buildings": click(90, 290),
    "all": click(90, 329),
    "base": click(90, 361),
    "player": click(90, 428),
    "malis1": click(90, 460),
    "malis2": click(90, 492),
    "pack_4096": click(90, 560),
    "pack_2048": click(90, 592),
}

EXPECTED_MSAV = "9a24aece5659ca6a1bd1c537b2897e9204803ad9145ab553362e4725e3a2d3d7"
EXPECTED_COUNTS = {
    "cells": 262144,
    "floors": 15,
    "overlays": 2,
    "blocks": 27,
    "building_centers": 743,
    "cores": 3,
}


def check(actual, expected):
    if actual != expected:
        raise AssertionError(f"{actual!r} != {expected!r}")


def read(path: Path):
    return json.loads(path.read_bytes())


def world_to_px(cam, wx, wy, vw=1280, vh=720):
    left, top, width, height = cam
    return (round((wx - left) / width * vw), round((wy - top) / height * vh))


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
        raise RuntimeError((proc.returncode, proc.stderr[-800:]))
    data = read(report)
    check((data["script_error_count"], data["last_script_error"], data["fixed_ticks"]), (0, None, 0))
    frames = {r["label"]: read_capture(temp, r) for r in data["captures"]}
    return data, frames, prepared


def check_manifest(root: Path):
    m = read(root / "main/metrics.json")
    c = read(root / "compact/metrics.json")
    check(m["source_sha256"], EXPECTED_MSAV)
    check(c["source_sha256"], EXPECTED_MSAV)
    check(m["size"], [512, 512])
    check(m["injected_limit"], 4096)
    check(c["injected_limit"], 2048)
    for k, v in EXPECTED_COUNTS.items():
        check(m["counts"][k], v)
        check(c["counts"][k], v)
    check(len(m["cores"]), 3)
    teams = sorted(core["team"] for core in m["cores"])
    check(teams, [1, 3, 3])
    # Compact RLE map JSON must stay far below 16 MiB.
    check(m["map_json_bytes"]["main"] < 8 * 1024 * 1024, True)
    check(m["map_json_bytes"]["fallback"] < 8 * 1024 * 1024, True)

    assets = ROOT / "assets/sprites"
    expected_sha = {
        "main_sprites.png": sha256((assets / "sprites.png").read_bytes()).hexdigest(),
        "main_sprites2.png": sha256((assets / "sprites2.png").read_bytes()).hexdigest(),
        "fallback_sprites2.png": sha256((assets / "fallback/sprites2.png").read_bytes()).hexdigest(),
        "fallback_sprites3.png": sha256((assets / "fallback/sprites3.png").read_bytes()).hexdigest(),
        "fallback_sprites4.png": sha256((assets / "fallback/sprites4.png").read_bytes()).hexdigest(),
        "fallback_sprites5.png": sha256((assets / "fallback/sprites5.png").read_bytes()).hexdigest(),
    }
    for folder in ("main", "compact"):
        proj = root / folder / "project"
        check(list(proj.rglob("*.msav")), [])
        for ts_name in ("tileset_4096.json", "tileset_2048.json"):
            ts = read(proj / ts_name)
            for a in ts["atlases"]:
                digest = sha256((proj / a["path"]).read_bytes()).hexdigest()
                check(digest, a["sha256"])
                if a["path"] in expected_sha:
                    check(digest, expected_sha[a["path"]])
            if ts_name == "tileset_4096.json":
                check(ts.get("max_atlas_edge"), 4096)
            else:
                check("max_atlas_edge" in ts, False)
        for name in ("shadow_map.png", "dark_map.png"):
            from PIL import Image
            with Image.open(proj / name) as im:
                check(im.size, (2048, 2048))


def run_case(case: str, root: Path, player: Path, temp: Path, shots_dir: Path | None):
    proj_main = root / "main/project"
    proj_compact = root / "compact/project"
    metrics = read(root / "main/metrics.json")

    if case == "full_4096":
        data, frames, prepared = run_player(player, proj_main, [shot("core_4096")], temp)
        check(data["current_map"], "onset_4096")
        check(data["script_kv"]["pack"], "main")
        gpu_max = data.get("gpu_max_texture_dimension_2d")
        check(gpu_max is not None and gpu_max >= 4096, True)
        im = frames["core_4096"]
        cam = data["camera_rect"]
        # Sharded core center (277, 404) shows gold-amber emblem.
        cpx = im.getpixel(world_to_px(cam, 277.0, 404.0))
        check(cpx[0] > 200 and cpx[1] > 130, True)
        if shots_dir:
            im.save(shots_dir / "01_player_core_4096.png")
        return prepared, {"gpu_max_texture_dimension_2d": gpu_max, "injected_limit": 4096}

    if case == "full_2048":
        data, frames, prepared = run_player(player, proj_compact, [shot("core_2048")], temp)
        check(data["current_map"], "onset_2048")
        check(data["script_kv"]["pack"], "fallback")
        gpu_max = data.get("gpu_max_texture_dimension_2d")
        check(gpu_max is not None and gpu_max >= 2048, True)
        im = frames["core_2048"]
        cam = data["camera_rect"]
        cpx = im.getpixel(world_to_px(cam, 277.0, 404.0))
        check(cpx[0] > 200 and cpx[1] > 130, True)
        if shots_dir:
            im.save(shots_dir / "02_player_core_2048.png")
        return prepared, {"gpu_max_texture_dimension_2d": gpu_max, "injected_limit": 2048}

    if case == "bases_jump":
        actions = [
            BTN["malis1"], shot("malis1"),
            BTN["malis2"], shot("malis2"),
            BTN["player"], shot("player"),
        ]
        data, frames, prepared = run_player(player, proj_main, actions, temp)
        cam = data["camera_rect"]
        check(round(cam[0] + cam[2] * 0.5, 1), 277.0)
        check(round(cam[1] + cam[3] * 0.5, 1), 404.0)
        # Verify both enemy Malis cores show distinct purple team emblem (not Sharded gold).
        for label in ("malis1", "malis2"):
            mpx = frames[label].getpixel((640, 360))
            ppx = frames["player"].getpixel((640, 360))
            check(mpx != ppx, True)
            check(mpx[2] > mpx[1] or mpx[0] > mpx[1], True)
        if shots_dir:
            frames["malis1"].save(shots_dir / "03_malis_base1.png")
            frames["malis2"].save(shots_dir / "04_malis_base2.png")
        return prepared, {"bases_verified": 3}

    if case == "layers_ground":
        actions = [
            BTN["base"], shot("floor_only"),
            BTN["edges"], shot("plus_edges"),
            BTN["vents"], shot("plus_vents"),
            BTN["shadows"], shot("plus_shadows"),
            BTN["walls"], shot("plus_walls"),
        ]
        data, frames, prepared = run_player(player, proj_main, actions, temp)
        map_box = (200, 80, 1200, 610)
        # Floor-only is not pure clear background.
        check(len(set(frames["floor_only"].crop(map_box).get_flattened_data())) > 1, True)
        check(frames["floor_only"].crop(map_box).tobytes() != frames["plus_edges"].crop(map_box).tobytes(), True)
        check(frames["plus_edges"].crop(map_box).tobytes() != frames["plus_vents"].crop(map_box).tobytes(), True)
        check(frames["plus_vents"].crop(map_box).tobytes() != frames["plus_shadows"].crop(map_box).tobytes(), True)
        check(frames["plus_shadows"].crop(map_box).tobytes() != frames["plus_walls"].crop(map_box).tobytes(), True)
        if shots_dir:
            frames["plus_edges"].save(shots_dir / "06_core_floor_edges.png")
        return prepared, {"layer_checks": 5}

    if case == "layers_top":
        from PIL import Image
        actions = [
            BTN["malis1"], shot("m1_all"),
            BTN["dark"], shot("m1_no_dark"),
            BTN["dark"], BTN["player"],
            BTN["base"], BTN["edges"], BTN["vents"], BTN["shadows"], BTN["walls"], BTN["dark"],
            shot("core_walls_dark"),
            BTN["overlays"], shot("core_plus_ov"),
            BTN["buildings"], shot("core_all"),
        ]
        data, frames, prepared = run_player(player, proj_main, actions, temp)
        map_box = (200, 80, 1200, 610)
        check(frames["m1_all"].crop(map_box).tobytes() != frames["m1_no_dark"].crop(map_box).tobytes(), True)
        # Data-driven deep-wall sample inside Malis Base 1 viewport (matching camera_focus 288, 314).
        # Camera size is preserved (22.4x12.6 or 35.0x19.6875); read initial zoom from report.
        cam_p = data["camera_rect"]
        m1_cam = [288.0 - cam_p[2] * 0.5, 314.0 - cam_p[3] * 0.5, cam_p[2], cam_p[3]]
        with Image.open(proj_main / "dark_map.png") as dm:
            alpha = dm.getchannel("A")
            dw_px = None
            for sy in range(20, 580, 6):
                for sx in range(220, 1240, 6):
                    wx = m1_cam[0] + (sx / 1280.0) * m1_cam[2]
                    wy = m1_cam[1] + (sy / 720.0) * m1_cam[3]
                    dx = int(wx * 4)
                    dy = int(wy * 4)
                    if 0 <= dx < dm.width and 0 <= dy < dm.height and alpha.getpixel((dx, dy)) >= 180:
                        dw_px = (sx, sy)
                        break
                if dw_px is not None:
                    break
        check(dw_px is not None, True)
        lum = lambda rgb: rgb[0] + rgb[1] + rgb[2]
        check(lum(frames["m1_all"].getpixel(dw_px)) < lum(frames["m1_no_dark"].getpixel(dw_px)), True)
        check(frames["core_walls_dark"].crop(map_box).tobytes() != frames["core_plus_ov"].crop(map_box).tobytes(), True)
        check(frames["core_plus_ov"].crop(map_box).tobytes() != frames["core_all"].crop(map_box).tobytes(), True)
        if shots_dir:
            frames["m1_no_dark"].save(shots_dir / "05_base1_no_darkness.png")
        return prepared, {"layer_checks": 3, "deep_wall_px": list(dw_px)}

    if case == "pack_to_2048":
        actions = [
            BTN["buildings"], BTN["dark"],
            BTN["pack_2048"], shot("off_2048"),
        ]
        data, frames, prepared = run_player(player, proj_main, actions, temp)
        check(data["current_map"], "onset_2048")
        check(data["script_kv"]["pack"], "fallback")
        check(data["script_kv"]["l_buildings"], "false")
        check(data["script_kv"]["l_dark"], "false")
        if shots_dir:
            frames["off_2048"].save(shots_dir / "07_switch_2048_no_bldg.png")
        return prepared, {"direction": "4096->2048", "kept_layer_state_across_warp": True}

    if case == "pack_to_4096":
        actions = [
            BTN["buildings"], BTN["dark"],
            BTN["pack_4096"], shot("off_4096"),
        ]
        data, frames, prepared = run_player(player, proj_compact, actions, temp)
        check(data["current_map"], "onset_4096")
        check(data["script_kv"]["pack"], "main")
        check(data["script_kv"]["l_buildings"], "false")
        check(data["script_kv"]["l_dark"], "false")
        return prepared, {"direction": "2048->4096", "kept_layer_state_across_warp": True}

    if case == "camera":
        actions = [
            BTN["malis1"], *zoom(640, 360, 2), shot("m1_zoom"),
            *pan((640, 360), (520, 300)), shot("m1_pan"),
            ESC, shot("reset_core"),
        ]
        data, frames, prepared = run_player(player, proj_main, actions, temp)
        cam = data["camera_rect"]
        check(round(cam[0] + cam[2] * 0.5, 1), 277.0)
        check(round(cam[1] + cam[3] * 0.5, 1), 404.0)
        box = (200, 80, 1200, 610)
        check(frames["m1_zoom"].crop(box).tobytes() != frames["m1_pan"].crop(box).tobytes(), True)
        check(frames["m1_pan"].crop(box).tobytes() != frames["reset_core"].crop(box).tobytes(), True)
        if shots_dir:
            frames["m1_zoom"].save(shots_dir / "08_base1_zoomed.png")
        return prepared, {"camera_reset": cam}

    raise ValueError(f"unknown case {case}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--case", required=True,
                        choices=["manifest", "full_4096", "full_2048", "bases_jump",
                                 "layers_ground", "layers_top", "pack_to_2048", "pack_to_4096",
                                 "camera"])
    args = parser.parse_args()
    extra = {}
    with TemporaryDirectory(prefix="onset-check-") as temp:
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
