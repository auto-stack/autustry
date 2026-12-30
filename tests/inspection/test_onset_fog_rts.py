"""One check per invocation for Stage H Fog of War, realtime Minimap, Grid BFS Pathfinder, and RTS Box-Selection."""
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
    "follow": click(100, 152),
    "go_core": click(100, 185),
    "go_malis1": click(100, 218),
    "go_malis2": click(100, 251),
    "pack_2048": click(100, 578),
}

# build_bar starts at (1084, 12).
BUILD_BTN = {
    "fire": click(1176, 130),
    "turbine": click(1176, 229),
    "wall": click(1176, 262),
    "node": click(1176, 448),
    "map": click(1134, 576),   # b_mm (12, 553, 77, 23)
    "fog": click(1217, 576),   # b_fog (95, 553, 73, 23)
    "box": click(1176, 604),   # b_box (12, 581, 160, 23)
}

COMBAT_BTN = {
    "fab": click(322, 72),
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


def mean_luma(img, box):
    crop = img.crop(box).convert("RGB")
    px = list(crop.get_flattened_data())
    return sum(0.299 * r + 0.587 * g + 0.114 * b for r, g, b in px) / max(1, len(px))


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
    check(m["stage"] in ("H", "I", "J", "K", "L", "M"), True)
    check(c["stage"] in ("H", "I", "J", "K", "L", "M"), True)
    check(m["fog"]["layer_index"], c["fog"]["layer_index"])
    check(m["fog"]["tile_id"], c["fog"]["tile_id"])
    check(m["fog"]["shrouded"] > 3000, True)
    check(m["fog"]["initial_revealed"] > 50, True)
    check(m["nav_corridor"]["rects"] > 100, True)
    for folder in ("main", "compact"):
        proj = root / folder / "project"
        pj = read(proj / "project.json")
        check(pj["minimap"]["enabled"], True)
        mm_sha = sha256((proj / "minimap_onset.png").read_bytes()).hexdigest()
        check(mm_sha, m["minimap"]["sha256"])
        tm4 = [ly["name"] for ly in read(proj / "map_4096.tilemap.json")["layers"]]
        tm2 = [ly["name"] for ly in read(proj / "map_2048.tilemap.json")["layers"]]
        check(tm4, tm2)
        check(tm4[m["fog"]["layer_index"]], "fog")
        for ts_name in ("tileset_4096.json", "tileset_2048.json"):
            ts = read(proj / ts_name)
            ids = {a["id"]: a for a in ts["atlases"]}
            check("fog_shroud" in ids, True)
            check("minimap_onset" in ids, True)
            check(ids["minimap_onset"]["sha256"], mm_sha)


def run_case(case: str, root: Path, player: Path, temp: Path, shots_dir: Path | None):
    proj_main = root / "main/project"
    limit = 18.0 if shots_dir else 9.4

    if case == "fog_minimap_nav_manifest":
        check_manifest(root)
        m = read(root / "main/metrics.json")
        return perf_counter(), {"fog": m["fog"], "nav_corridor": m["nav_corridor"]}

    if case == "fog_of_war_shroud_and_dynamic_reveal":
        # Sub-check A: jump to unexplored Malis Base 1 -> shrouded!
        actions_shroud = [
            LEFT_BTN["go_malis1"],
            script_step(0.0, 0.0, 1, 0.016),
            shot("shroud"),
        ]
        with TemporaryDirectory(prefix="onset-fog-s-") as td_s:
            ds, fs, _ = run_player(player, proj_main, actions_shroud, Path(td_s), limit_sec=limit)
            check(int(ds["script_kv"]["fogRevealed"]), 0)
            luma_shroud = mean_luma(fs["shroud"], (480, 220, 800, 460))
            save_shot(Path(td_s), shots_dir, ds, "shroud", "01_fog_shroud_malis1.png")

        # Sub-check B: fly evoke north directly into Malis Base 1 -> clears fog, luminance rises sharply!
        actions_reveal = [
            script_step(1.0, 0.0, 24, 0.05),   # east slightly to x=287.8
            script_step(0.0, -1.0, 200, 0.05),  # north 90 tiles -> y=314.0 (Malis Base 1)
            script_step(0.0, 0.0, 1, 0.016),
            shot("revealed"),
            BUILD_BTN["fog"],
            script_step(0.0, 0.0, 1, 0.016),
        ]
        data, frames, prepared = run_player(player, proj_main, actions_reveal, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(int(kv["fogRevealed"]) >= 8, True)
        check(kv["l_fog"], "false")
        luma_reveal = mean_luma(frames["revealed"], (480, 220, 800, 460))
        check(luma_reveal > luma_shroud + 15.0, True)
        save_shot(temp, shots_dir, data, "revealed", "02_fog_revealed_advance.png")
        return prepared, {
            "fogRevealed": kv["fogRevealed"],
            "lumaShroud": round(luma_shroud, 2),
            "lumaReveal": round(luma_reveal, 2),
            "l_fog_after_toggle": kv["l_fog"],
        }

    if case == "realtime_minimap_render_and_toggle":
        # Always emit shot() so headless mode invokes render.rs and populates minimap_rendered.
        actions = [
            script_step(0.0, 0.0, 1, 0.016),
            shot("mm_on"),
        ]
        data_on, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        check(data_on["minimap_rendered"], True)
        check(data_on["script_kv"]["minimap"], "true")
        save_shot(temp, shots_dir, data_on, "mm_on", "03_minimap_active.png")

        with TemporaryDirectory(prefix="onset-mm-off-") as td_off:
            d_off, _, _ = run_player(player, proj_main, [
                BUILD_BTN["map"],
                script_step(0.0, 0.0, 1, 0.016),
                shot("mm_off"),
            ], Path(td_off), limit_sec=limit)
            check(d_off["minimap_rendered"], False)
            check(d_off["script_kv"]["minimap"], "false")

        with TemporaryDirectory(prefix="onset-mm-on2-") as td_on2:
            d_on2, _, _ = run_player(player, proj_main, [
                BUILD_BTN["map"],
                BUILD_BTN["map"],
                script_step(0.0, 0.0, 1, 0.016),
                shot("mm_on2"),
            ], Path(td_on2), limit_sec=limit)
            check(d_on2["minimap_rendered"], True)
            check(d_on2["script_kv"]["minimap"], "true")
        return prepared, {"minimap_on": True, "minimap_toggled_off": True, "minimap_restored": True}

    if case == "pathfinder_obstacle_avoidance_and_blocked_guard":
        # Produce 1 stell tank, erect 3-tile beryllium wall east of it, command move beyond wall -> BFS detour!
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
            *[script_step(0.0, 0.0, 1, 0.016)] * 3,
            # Place a 3-tile vertical wall barrier at x=286, y=403..405 between stell (283.9, 404.5) and (289.5, 404.5).
            BUILD_BTN["wall"],
            *click_world(286.5, 403.5, cl, ct),
            *click_world(286.5, 404.5, cl, ct),
            *click_world(286.5, 405.5, cl, ct),
            # Select stell & issue move order across wall -> triggers real BFS detour + cyan breadcrumbs!
            COMBAT_BTN["select"],
            *click_world(289.5, 404.5, cl, ct),
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("detour")] if shots_dir else []),
            # Negative control: click solid yellow-stone-wall rock (292.5, 404.5, screen x=976.5) -> rejected with pathBlocked >= 1.
            *click_world(292.5, 404.5, cl, ct),
            script_step(0.0, 0.0, 1, 0.016),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(int(kv["tanks"]) >= 1, True)
        check(int(kv["pathDetours"]) >= 1, True)
        check(int(kv["pathWaypoints"]) >= 2, True)
        check(int(kv["pathBlocked"]) >= 1, True)
        check(kv["buildMsg"], "Path Blocked")
        save_shot(temp, shots_dir, data, "detour", "04_pathfinder_wall_detour.png")
        return prepared, {
            "tanks": kv["tanks"],
            "pathDetours": kv["pathDetours"],
            "pathWaypoints": kv["pathWaypoints"],
            "pathBlocked": kv["pathBlocked"],
        }

    if case == "rts_box_selection_subset_and_move":
        # Build 1st stell, order it north-west to (277.5, 396.5), wait for 2nd stell near fab (283.9, 406.5).
        # Then box-select ONLY stell 0 (far NW) -> verify selectedTanks == 1 and boxMovedCount == 1!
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
            *[script_step(0.0, 0.0, 1, 0.016)] * 3,
            COMBAT_BTN["select"],
            *click_world(275.5, 395.5, cl, ct),
            *[script_step(0.0, 0.0, 1, 0.016)] * 10,
            # Now stell 0 is near (275.5, 395.5) and stell 1 is near (283.9, 406.5)!
            BUILD_BTN["box"],
            *click_world(272.0, 392.0, cl, ct),
            *click_world(279.0, 399.0, cl, ct),
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("box")] if shots_dir else []),
            *click_world(271.5, 396.5, cl, ct),
            script_step(0.0, 0.0, 1, 0.016),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(int(kv["tanks"]) >= 2, True)
        check(int(kv["boxSelections"]) >= 1, True)
        check(kv["selectedTanks"], "1")
        check(kv["boxMovedCount"], "1")
        save_shot(temp, shots_dir, data, "box", "05_rts_box_select_subset.png")
        return prepared, {
            "tanks": kv["tanks"],
            "boxSelections": kv["boxSelections"],
            "selectedTanks": kv["selectedTanks"],
            "boxMovedCount": kv["boxMovedCount"],
        }

    if case == "fallback_2048_fog_minimap_persist":
        actions = [
            script_step(1.0, 0.0, 10, 0.05),
            script_step(0.0, -1.0, 120, 0.05),  # reveal north corridor fog
            LEFT_BTN["pack_2048"],
            script_step(0.0, 0.0, 1, 0.016),
            shot("h2048"),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(data["current_map"], "onset_2048")
        check(kv["pack"], "fallback")
        check(data["minimap_rendered"], True)
        check(int(kv["fogRevealed"]) >= 4, True)
        save_shot(temp, shots_dir, data, "h2048", "06_fog_minimap_2048.png")
        return prepared, {"pack": kv["pack"], "fogRevealed": kv["fogRevealed"], "minimap_rendered": data["minimap_rendered"]}

    raise ValueError(f"unknown case {case}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--case", required=True,
                        choices=["fog_minimap_nav_manifest",
                                 "fog_of_war_shroud_and_dynamic_reveal",
                                 "realtime_minimap_render_and_toggle",
                                 "pathfinder_obstacle_avoidance_and_blocked_guard",
                                 "rts_box_selection_subset_and_move",
                                 "fallback_2048_fog_minimap_persist"])
    args = parser.parse_args()
    extra = {}
    with TemporaryDirectory(prefix="onset-fog-rts-") as temp:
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
