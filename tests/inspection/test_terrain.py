"""One check per invocation against prebuilt layered terrain projects and dev player."""
from time import perf_counter
START = perf_counter()

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image
from test_msav import REFERENCE, ROOT, check

sys.path.insert(0, str(ROOT / "tests" / "client"))
from menu_probe import click, shot, read_capture, ESC
from world_probe import pan, zoom

# Button centers matching examples/terrain/build.py (1280x720 logical viewport).
# rail is at (12, 12); layer button i is at (12, 42+i*40, 128, 32) relative to rail.
BTN = {
    "floor": click(88, 70),
    "edges": click(88, 110),
    "vents": click(88, 150),
    "shadows": click(88, 190),
    "walls": click(88, 230),
    "overlays": click(88, 270),
    "buildings": click(88, 310),
    "all": click(88, 358),
    "base": click(88, 396),
    "reset": click(88, 434),
    "pack_4096": click(88, 510),
    "pack_2048": click(88, 548),
}

EXPECTED_ORACLE = "887f282b63a782e21b22f6e995d621a1f3ff7ebf18cdfa150a4fc0e8b1e842eb"
EXPECTED_COUNTS = {
    "cells": 792,
    "floor_variants": 792,
    "edge_placements": 275,
    "vents": 1,
    "shadows": 81,
    "walls": 65,
    "large_wall_cells": 21,
    "overlays": 6,
    "buildings": 1,
}


def read(path):
    return json.loads(path.read_bytes())


def world_to_px(cam, wx, wy, vw=1280, vh=720):
    left, top, width, height = cam
    return (round((wx - left) / width * vw), round((wy - top) / height * vh))


def run_player(player, project, actions, temp, limit_sec=9.3):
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


def check_manifest(root: Path, compiled: Path | None, mode: str):
    m = read(root / "main/metrics.json")
    c = read(root / "compact/metrics.json")
    check(m.get("mode", "synthetic"), mode)
    check(c.get("mode", "synthetic"), mode)
    check(m["source_sha256"], REFERENCE["onset"][0])
    check(m["oracle_sha256"], EXPECTED_ORACLE)
    check(c["oracle_sha256"], EXPECTED_ORACLE)
    check(m["injected_limit"], 4096)
    check(c["injected_limit"], 2048)
    check(m["core_file"], [276, 107])
    check(m["eye_age"], [277, 404])
    check(m["counts"], EXPECTED_COUNTS)
    check(c["counts"], EXPECTED_COUNTS)

    if mode == "mindustry":
        check(m["region_count_full"], {"main": 5200, "fallback": 5200})
        check(m["page_count_full"], {"main": 4, "fallback": 8})
        main_pages = m["atlases"]["main"]
        fb_pages = m["atlases"]["fallback"]
        check([(p["path"], p["width"], p["height"]) for p in main_pages[:2]],
              [("main_sprites.png", 4096, 4096), ("main_sprites2.png", 2048, 2048)])
        check([(p["path"], p["width"], p["height"]) for p in fb_pages[:2]],
              [("fallback_sprites3.png", 2048, 2048), ("fallback_sprites5.png", 2048, 2048)])
        # Verify cross-page binding and exact AATLS sub-rects.
        for pack, p_core, p_floor in (("main", "main_sprites", "main_sprites2"),
                                      ("fallback", "fallback_sprites3", "fallback_sprites5")):
            rects = m["rects"][pack]
            check(rects["core-bastion"][0], p_core)
            check(rects["core-bastion"][1][2:], [128, 128])
            check(rects["core-bastion-team-sharded"][0], p_core)
            check(rects["rhyolite1"][0], p_floor)
            check(rects["yellow-stone1"][0], p_floor)
            check(rects["yellow-stone-wall1"][0], p_floor)
            check(rects["ore-wall-beryllium1"][0], p_floor)
            check(rects["yellow-stone-vent1"][1][2:], [96, 96])
            check(rects["yellow-stone-edge-0-1"][1][2:], [32, 32])
            check(rects["yellow-stone-wall-large-0-0"][1][2:], [32, 32])
            check(rects["shadow-map"], ["shadow_map", [0, 0, 1152, 704]])

        # Every embedded Mindustry PNG must match repo assets (or --compiled) byte-for-byte.
        assets_dir = (compiled / "core/assets/sprites") if compiled else (ROOT / "assets/sprites")
        expected_sha = {
            "main_sprites.png": sha256((assets_dir / "sprites.png").read_bytes()).hexdigest(),
            "main_sprites2.png": sha256((assets_dir / "sprites2.png").read_bytes()).hexdigest(),
            "fallback_sprites3.png": sha256((assets_dir / "fallback/sprites3.png").read_bytes()).hexdigest(),
            "fallback_sprites5.png": sha256((assets_dir / "fallback/sprites5.png").read_bytes()).hexdigest(),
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
            ts4 = read(proj / "tileset_4096.json")
            ts2 = read(proj / "tileset_2048.json")
            check(ts4.get("max_atlas_edge"), 4096)
            check("max_atlas_edge" in ts2, False)
    else:
        # Verify synthetic atlas page sizes and active origin/far-corner tile placements.
        for pack, edge, tpx in (("main", 4096, 128), ("fallback", 2048, 64)):
            pages = m["atlases"][pack]
            check([(p["width"], p["height"]) for p in pages[:2]], [(edge, edge), (edge, edge)])
            rects = m["rects"][pack]
            check(rects["rhyolite1"], [f"{pack}_p0", [0, 0, tpx, tpx]])
            check(rects["yellow-stone-wall1"], [f"{pack}_p1", [edge - tpx, edge - tpx, tpx, tpx]])
            # Cross-page split check: floor on p0, walls/core/ore on p1.
            check(rects["yellow-stone1"][0], f"{pack}_p0")
            check(rects["core-bastion"][0], f"{pack}_p1")
            check(rects["ore-wall-beryllium1"][0], f"{pack}_p1")

        # Verify zero original MSAV or compiled sprite page SHA-256 overlap.
        forbidden = set()
        if compiled:
            for rel in ("sprites", "sprites/fallback"):
                d = compiled / "core/assets" / rel
                if d.exists():
                    for png in d.glob("*.png"):
                        forbidden.add(sha256(png.read_bytes()).hexdigest())
        for folder in ("main", "compact"):
            proj = root / folder / "project"
            check(list(proj.rglob("*.msav")), [])
            for ts_name in ("tileset_4096.json", "tileset_2048.json"):
                ts = read(proj / ts_name)
                for a in ts["atlases"]:
                    digest = sha256((proj / a["path"]).read_bytes()).hexdigest()
                    check(digest, a["sha256"])
                    if forbidden:
                        check(digest in forbidden, False)
            ts4 = read(proj / "tileset_4096.json")
            ts2 = read(proj / "tileset_2048.json")
            check(ts4.get("max_atlas_edge"), 4096)
            check("max_atlas_edge" in ts2, False)


def run_case(case, root: Path, player: Path, temp: Path, shots_dir: Path | None, mode: str):
    proj_main = root / "main/project"
    proj_compact = root / "compact/project"
    metrics = read(root / "main/metrics.json")

    if case == "atlas_4096":
        data, frames, prepared = run_player(player, proj_main, [shot("all_4096")], temp)
        check(data["current_map"], "terrain_4096")
        check(data["script_kv"]["pack"], "main")
        gpu_max = data.get("gpu_max_texture_dimension_2d")
        check(gpu_max is not None and gpu_max >= 4096, True)
        cam = data["camera_rect"]
        im = frames["all_4096"]
        check(im.size, (1280, 720))
        # Core center (277, 404) sampled from main_p1 shows gold-amber team emblem.
        core_px = im.getpixel(world_to_px(cam, 277.0, 404.0))
        check(core_px[0] > 200 and core_px[1] > 130, True)
        # Active far-corner wall tile yellow-stone-wall1 on main_p1 is visibly drawn.
        wall_cell = next(c for c in metrics["all_cells"] if c["wall"] == "yellow-stone-wall1")
        wx, wy = wall_cell["age"]
        wpx = im.getpixel(world_to_px(cam, wx + 0.5, wy + 0.5))
        check(wpx != (2, 3, 5), True)
        # Origin tile rhyolite1 on main_p0 is visibly drawn.
        floor_cell = next(c for c in metrics["all_cells"] if c["floor_tile"] == "rhyolite1" and not c["block"].endswith("-wall") and not c["edges"])
        fx, fy = floor_cell["age"]
        fpx = im.getpixel(world_to_px(cam, fx + 0.5, fy + 0.5))
        check(fpx[0] > fpx[2] and fpx[0] > 80, True)
        if shots_dir:
            im.save(shots_dir / "01_all_4096.png")
        return prepared, {"gpu_max_texture_dimension_2d": gpu_max, "injected_limit": 4096}

    if case == "atlas_2048":
        data, frames, prepared = run_player(player, proj_compact, [shot("all_2048")], temp)
        check(data["current_map"], "terrain_2048")
        check(data["script_kv"]["pack"], "fallback")
        gpu_max = data.get("gpu_max_texture_dimension_2d")
        check(gpu_max is not None and gpu_max >= 2048, True)
        im = frames["all_2048"]
        cam = data["camera_rect"]
        core_px = im.getpixel(world_to_px(cam, 277.0, 404.0))
        check(core_px[0] > 200 and core_px[1] > 130, True)
        if shots_dir:
            im.save(shots_dir / "02_all_2048.png")
        return prepared, {"gpu_max_texture_dimension_2d": gpu_max, "injected_limit": 2048}

    if case == "pack_switch":
        actions = [
            BTN["buildings"], shot("no_bldg_4096"),
            BTN["pack_2048"], shot("no_bldg_2048"),
            BTN["pack_4096"], shot("no_bldg_back"),
        ]
        data, frames, prepared = run_player(player, proj_main, actions, temp)
        check(data["current_map"], "terrain_4096")
        check(data["script_kv"]["pack"], "main")
        check(data["script_kv"]["l_buildings"], "false")
        cam = data["camera_rect"]
        pt = world_to_px(cam, 277.0, 404.0)
        # With buildings hidden on both packs, core center shows underlying floor (not team gold).
        for label in ("no_bldg_4096", "no_bldg_2048", "no_bldg_back"):
            px = frames[label].getpixel(pt)
            check(px[0] < 230 or px[1] < 150, True)
        if shots_dir:
            frames["no_bldg_2048"].save(shots_dir / "03_switch_2048_no_bldg.png")
        return prepared, {"kept_layer_state_across_warp": True}

    if case == "layers":
        actions = [
            shot("all"),
            BTN["base"], shot("floor_only"),
            BTN["edges"], shot("plus_edges"),
            BTN["vents"], shot("plus_vents"),
            BTN["shadows"], shot("plus_shadows"),
            BTN["walls"], shot("plus_walls"),
            BTN["overlays"], shot("plus_overlays"),
            BTN["buildings"], shot("rebuilt_all"),
            BTN["shadows"], shot("no_shadows"),
        ]
        data, frames, prepared = run_player(player, proj_main, actions, temp)
        cam = data["camera_rect"]

        # 1. Floor variants differ visually (pick rhyolite1 vs rhyolite3 with no edges/block).
        r1 = next(c for c in metrics["all_cells"] if c["floor_tile"] == "rhyolite1" and not c["edges"] and c["block"] == "air")
        r3 = next(c for c in metrics["all_cells"] if c["floor_tile"] == "rhyolite3" and not c["edges"] and c["block"] == "air")
        p_r1 = [world_to_px(cam, r1["age"][0] + 0.25 + dx * 0.1, r1["age"][1] + 0.25) for dx in range(4)]
        p_r3 = [world_to_px(cam, r3["age"][0] + 0.25 + dx * 0.1, r3["age"][1] + 0.25) for dx in range(4)]
        # Verify tile crops differ.
        crop1 = frames["floor_only"].crop((*world_to_px(cam, r1["age"][0] + 0.05, r1["age"][1] + 0.05),
                                            *world_to_px(cam, r1["age"][0] + 0.95, r1["age"][1] + 0.95)))
        crop3 = frames["floor_only"].crop((*world_to_px(cam, r3["age"][0] + 0.05, r3["age"][1] + 0.05),
                                            *world_to_px(cam, r3["age"][0] + 0.95, r3["age"][1] + 0.95)))
        check(crop1.tobytes() != crop3.tobytes(), True)

        # 2. Edges blend on a cell that has yellow-stone neighbor edge.
        ec = next(c for c in metrics["all_cells"] if any(e.startswith("yellow-stone-edge") for e in c["edges"]) and c["block"] == "air")
        ec_box = (*world_to_px(cam, ec["age"][0] + 0.05, ec["age"][1] + 0.05),
                  *world_to_px(cam, ec["age"][0] + 0.95, ec["age"][1] + 0.95))
        check(frames["floor_only"].crop(ec_box).tobytes() != frames["plus_edges"].crop(ec_box).tobytes(), True)

        # 3. 3x3 vent center (289, 116) -> AGE (289, 395).
        vent_pt = world_to_px(cam, 289.5, 395.5)
        check(frames["plus_edges"].getpixel(vent_pt) != frames["plus_vents"].getpixel(vent_pt), True)

        # 4. Shadow darkens ground adjacent to the 4x4 core compared to floor+edges+vents,
        #    and turning shadows off restores brighter ground.
        sh_pt = world_to_px(cam, 279.15, 404.0) if mode == "mindustry" else world_to_px(cam, 278.95, 405.95)
        lum = lambda rgb: rgb[0] + rgb[1] + rgb[2]
        check(lum(frames["plus_shadows"].getpixel(sh_pt)) < lum(frames["plus_vents"].getpixel(sh_pt)), True)
        check(lum(frames["rebuilt_all"].getpixel(sh_pt)) < lum(frames["no_shadows"].getpixel(sh_pt)), True)

        # 5. Walls layer draws at a wall cell (290, 105) -> AGE (290, 406).
        ore_pt = world_to_px(cam, 290.5, 406.5)
        check(frames["plus_shadows"].getpixel(ore_pt) != frames["plus_walls"].getpixel(ore_pt), True)

        # 6. Beryllium ore overlay draws ON TOP of yellow-stone-wall at (290, 105).
        ore_box = (*world_to_px(cam, 290.05, 406.05), *world_to_px(cam, 290.95, 406.95))
        check(frames["plus_walls"].crop(ore_box).tobytes() != frames["plus_overlays"].crop(ore_box).tobytes(), True)

        # 7. Core building draws on top at (277, 404).
        core_pt = world_to_px(cam, 277.0, 404.0)
        check(frames["plus_overlays"].getpixel(core_pt) != frames["rebuilt_all"].getpixel(core_pt), True)
        # Rebuilt full stack matches initial all frame outside button highlight.
        check(frames["all"].getpixel(core_pt), frames["rebuilt_all"].getpixel(core_pt))

        if shots_dir:
            frames["floor_only"].save(shots_dir / "04_floor_only.png")
            frames["plus_edges"].save(shots_dir / "05_floor_edges.png")
            frames["plus_shadows"].save(shots_dir / "06_with_shadows.png")
            frames["plus_overlays"].save(shots_dir / "07_walls_ores.png")
            frames["no_shadows"].save(shots_dir / "08_all_no_shadows.png")
        return prepared, {"layer_checks": 7}

    if case == "camera":
        # Initial camera: core at (277, 404) -> screen (640, 360).
        # Ore sample (290, 105) -> AGE (290, 406) center (290.5, 406.5).
        init_cam = [259.5, 394.15625, 35.0, 19.6875]
        ore_sx, ore_sy = world_to_px(init_cam, 290.5, 406.5)
        actions = [
            shot("init"),
            click(640, 360), shot("picked_core"),
            click(ore_sx, ore_sy), shot("picked_ore"),
            *zoom(640, 360, 2), shot("zoomed"),
            *pan((640, 360), (500, 320)), shot("panned"),
            BTN["reset"], shot("reset"),
        ]
        data, frames, prepared = run_player(player, proj_main, actions, temp)
        check(round(data["camera_rect"][0], 2), 259.5)
        check(round(data["camera_rect"][1], 2), 394.16)
        check(round(data["camera_rect"][2], 2), 35.0)
        check(data["script_kv"]["coord"], "File (276, 107)   AGE (277, 404)")
        # Distinguish zoomed and panned frames from init over the map viewport.
        box = (200, 80, 1200, 620)
        check(frames["zoomed"].crop(box).tobytes() != frames["init"].crop(box).tobytes(), True)
        check(frames["panned"].crop(box).tobytes() != frames["zoomed"].crop(box).tobytes(), True)
        check(frames["reset"].crop(box).tobytes() != frames["panned"].crop(box).tobytes(), True)
        # Verify ore click updated the bottom status bar text.
        bar_box = (24, 644, 740, 676)
        check(frames["picked_ore"].crop(bar_box).tobytes() != frames["picked_core"].crop(bar_box).tobytes(), True)
        if shots_dir:
            frames["picked_ore"].save(shots_dir / "09_picked_ore.png")
            frames["zoomed"].save(shots_dir / "10_camera_zoomed.png")
            frames["panned"].save(shots_dir / "11_camera_panned.png")
        return prepared, {"camera_reset": data["camera_rect"], "ore_click_px": [ore_sx, ore_sy]}

    raise ValueError(f"unknown case {case}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--compiled", type=Path, default=None)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--mode", choices=["mindustry", "synthetic"], default="mindustry")
    parser.add_argument("--case", required=True,
                        choices=["manifest", "atlas_4096", "atlas_2048", "pack_switch", "layers", "camera"])
    args = parser.parse_args()
    extra = {}
    with TemporaryDirectory(prefix="terrain-check-") as temp:
        prepared = perf_counter()
        if args.case == "manifest":
            check_manifest(args.root.resolve(), args.compiled.resolve() if args.compiled else None, args.mode)
        else:
            if args.shots:
                args.shots.mkdir(parents=True, exist_ok=True)
            prepared, extra = run_case(
                args.case, args.root.resolve(), args.player.resolve(), Path(temp),
                args.shots.resolve() if args.shots else None, args.mode,
            )
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case=args.case, mode=args.mode, prep=round(prepared - START, 6),
                          checks=round(checked - prepared, 6),
                          cleanup=round(end - checked, 6),
                          seconds=round(end - START, 6), **extra)))
    if end - START > 10.0:
        raise TimeoutError(f"{args.case} took {end - START:.3f}s (> 10.000s)")
