"""One check per invocation for Stage I CTE registry/scheduler, verbatim MLog processors, evoke build beam, and G7/E5 save/load."""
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

LEFT_BTN = {
    "go_malis1": click(100, 218),
    "pack_2048": click(100, 578),
}

# res_bar starts at (240, 12); b_save=(648, 6, 68, 26), b_load=(722, 6, 68, 26).
RES_BTN = {
    "save": click(922, 31),
    "load": click(996, 31),
}

BUILD_BTN = {
    "fire": click(1176, 130),
    "turbine": click(1176, 229),
    "wall": click(1176, 262),
    "decon": click(1176, 295),
    "node": click(1176, 448),
}

COMBAT_BTN = {
    "fab": click(322, 72),
    "breach": click(471, 72),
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


def clean_saves(project: Path):
    sdir = project / "saves"
    if sdir.exists():
        shutil.rmtree(sdir)


def check_manifest(root: Path):
    m = read(root / "main/metrics.json")
    c = read(root / "compact/metrics.json")
    check(m["stage"] in ("I", "J", "K", "L", "M"), True)
    check(c["stage"] in ("I", "J", "K", "L", "M"), True)
    check(m["save_dir"], "saves")
    mp = m["mlog_processors"]
    check(mp["count"], 4)
    check(set(mp["flags"]), {"breachAmmo", "defStart", "defDone", "openMap"})
    check(m["cte_model"]["registry_capacity"], 128)
    check(m["cte_model"]["groups"], ["economy", "combat", "mlog_world", "fx"])
    for folder in ("main", "compact"):
        pj = read(root / folder / "project/project.json")
        check(pj["save_dir"], "saves")


def run_case(case: str, root: Path, player: Path, temp: Path, shots_dir: Path | None):
    proj_main = root / "main/project"
    limit = 18.0 if shots_dir else 9.4

    if case == "cte_mlog_save_manifest":
        check_manifest(root)
        m = read(root / "main/metrics.json")
        return perf_counter(), {"mlog_count": m["mlog_processors"]["count"], "groups": m["cte_model"]["groups"]}

    if case == "cte_registry_tickets_reuse_and_scheduler":
        cl, ct = 283.3 - 17.5, 399.5 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            script_step(0.0, -1.0, 10, 0.05),
            BUILD_BTN["turbine"],
            *click_world(289.5, 395.5, cl, ct),   # ticket 1
            BUILD_BTN["node"],
            *click_world(285.5, 395.5, cl, ct),   # ticket 2
            BUILD_BTN["wall"],
            *click_world(282.5, 404.5, cl, ct),   # ticket 3
            BUILD_BTN["decon"],
            *click_world(282.5, 404.5, cl, ct),   # despawn ticket 3 -> slot free
            BUILD_BTN["wall"],
            *click_world(282.5, 404.5, cl, ct),   # ticket 4 reuses freed slot!
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("cte")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(int(kv["cteSerial"]) >= 4, True)
        check(int(kv["cteReused"]) >= 1, True)
        check(int(kv["cteLive"]), 3)
        check(int(kv["cteVisits"]) >= 4, True)
        save_shot(temp, shots_dir, data, "cte", "01_cte_registry_build_beam.png")
        return prepared, {
            "cteSerial": kv["cteSerial"],
            "cteReused": kv["cteReused"],
            "cteLive": kv["cteLive"],
            "cteVisits": kv["cteVisits"],
        }

    if case == "evoke_build_beam_on_place_and_decon":
        cl, ct = 277.0 - 17.5, 404.0 - 9.84375
        actions = [
            BUILD_BTN["wall"],
            *click_world(282.5, 400.5, cl, ct),
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("beam")] if shots_dir else []),
            BUILD_BTN["decon"],
            *click_world(282.5, 400.5, cl, ct),
            script_step(0.0, 0.0, 1, 0.016),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(int(kv["buildBeams"]) >= 2, True)
        save_shot(temp, shots_dir, data, "beam", "02_evoke_build_beam.png")
        return prepared, {"buildBeams": kv["buildBeams"]}

    if case == "mlog_world_processor_objectives_and_raiders":
        cl, ct = 283.3 - 17.5, 399.5 - 9.84375
        actions = [
            script_step(1.0, 0.0, 14, 0.05),
            script_step(0.0, -1.0, 10, 0.05),
            BUILD_BTN["turbine"],
            *click_world(289.5, 395.5, cl, ct),   # Obj 1 -> 2 (power >= 60)
            BUILD_BTN["node"],
            *click_world(285.5, 395.5, cl, ct),
            *click_world(285.5, 405.5, cl, ct),
            COMBAT_BTN["breach"],
            *click_world(281.5, 398.5, cl, ct),   # Obj 2 -> 3 (breachAmmo + defStart -> 2 raiders!)
            script_step(0.0, 0.0, 1, 0.016),
            BUILD_BTN["decon"],
            *click_world(281.5, 398.5, cl, ct),   # refund 25 Be for TankFab
            COMBAT_BTN["fab"],
            *click_world(281.5, 405.5, cl, ct),   # Obj 3 -> 4 after stell built (defDone)
            BUILD_BTN["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 5,
            *([shot("mlog_raiders")] if shots_dir else []),
            COMBAT_BTN["assault"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 6,  # Obj 4 -> 5 after Malis Base 1 destroyed (openMap!)
            *([shot("mlog_openmap")] if shots_dir else []),
        ]
        data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
        kv = data["script_kv"]
        check(int(kv["mlogStep"]), 5)
        check(kv["mlogFlags"], "breachAmmo,defStart,defDone,openMap")
        check(int(kv["mlogRaiders"]) >= 2, True)
        save_shot(temp, shots_dir, data, "mlog_raiders", "03_mlog_objectives_raiders.png")
        save_shot(temp, shots_dir, data, "mlog_openmap", "04_mlog_openmap_base1.png")
        return prepared, {
            "mlogStep": kv["mlogStep"],
            "mlogObj": kv["mlogObj"],
            "mlogFlags": kv["mlogFlags"],
            "mlogRaiders": kv["mlogRaiders"],
        }

    if case == "session_save_load_cross_process_and_empty_guard":
        # Work in an isolated copy of project metadata? No, save_dir resolves inside proj_main; always clean in finally!
        clean_saves(proj_main)
        try:
            # Sub-check A: negative control — cold Load with no save file must NOT wipe session.
            with TemporaryDirectory(prefix="onset-load-empty-") as td_e:
                de, _, _ = run_player(player, proj_main, [
                    RES_BTN["load"],
                    script_step(0.0, 0.0, 1, 0.016),
                ], Path(td_e), limit_sec=limit)
                check(int(de["script_kv"]["loadBlocked"]) >= 1, True)
                check(de["script_kv"]["buildMsg"], "No Save Found")
                check(de["script_kv"]["beryllium"], "150")

            # Sub-check B: Process 1 builds turbine + node + wall, reveals fog, clicks Save -> writes disk save!
            cl, ct = 283.3 - 17.5, 399.5 - 9.84375
            with TemporaryDirectory(prefix="onset-save-p1-") as td_1:
                d1, _, _ = run_player(player, proj_main, [
                    script_step(1.0, 0.0, 14, 0.05),
                    script_step(0.0, -1.0, 10, 0.05),
                    BUILD_BTN["turbine"],
                    *click_world(289.5, 395.5, cl, ct),
                    BUILD_BTN["node"],
                    *click_world(285.5, 395.5, cl, ct),
                    BUILD_BTN["wall"],
                    *click_world(282.5, 404.5, cl, ct),
                    script_step(0.0, -1.0, 100, 0.05),
                    RES_BTN["save"],
                    script_step(0.0, 0.0, 1, 0.016),
                ], Path(td_1), limit_sec=limit)
                check(d1["save_verified"], True)
                check(bool(d1["disk_save_path"]), True)
                check(Path(d1["disk_save_path"]).exists(), True)
                check(d1["script_kv"]["saves"], "1")
                saved_fog = int(d1["script_kv"]["fogRevealed"])
                check(saved_fog >= 4, True)

            # Sub-check C: Process 2 (fresh cold-boot!) clicks Load -> restores power, buildings, CTE, fog & MLog!
            data, _, prepared = run_player(player, proj_main, [
                RES_BTN["load"],
                script_step(0.0, 0.0, 2, 0.016),
                shot("restored"),
            ], temp, limit_sec=limit)
            kv = data["script_kv"]
            check(data["save_verified"], True)
            check(kv["loads"], "1")
            check(kv["power"], "60")
            check(int(kv["fogRevealed"]) >= 4, True)
            check(int(kv["cteLive"]), 3)
            check(int(kv["mlogStep"]) >= 2, True)
            save_shot(temp, shots_dir, data, "restored", "05_save_load_restored.png")
            return prepared, {
                "loadBlocked": de["script_kv"]["loadBlocked"],
                "saves": d1["script_kv"]["saves"],
                "loads": kv["loads"],
                "power": kv["power"],
                "fogRevealed": kv["fogRevealed"],
                "cteLive": kv["cteLive"],
                "mlogStep": kv["mlogStep"],
            }
        finally:
            clean_saves(proj_main)

    if case == "fallback_2048_cte_mlog_save_parity":
        clean_saves(proj_main)
        try:
            cl, ct = 283.3 - 17.5, 399.5 - 9.84375
            actions = [
                LEFT_BTN["pack_2048"],
                script_step(1.0, 0.0, 14, 0.05),
                script_step(0.0, -1.0, 10, 0.05),
                BUILD_BTN["turbine"],
                *click_world(289.5, 395.5, cl, ct),
                script_step(0.0, 0.0, 1, 0.016),
                RES_BTN["save"],
                script_step(0.0, 0.0, 1, 0.016),
                RES_BTN["load"],
                script_step(0.0, 0.0, 2, 0.016),
                shot("i2048"),
            ]
            data, _, prepared = run_player(player, proj_main, actions, temp, limit_sec=limit)
            kv = data["script_kv"]
            check(data["current_map"], "onset_2048")
            check(kv["pack"], "fallback")
            check(kv["loads"], "1")
            check(int(kv["cteLive"]) >= 1, True)
            check(int(kv["mlogStep"]) >= 2, True)
            save_shot(temp, shots_dir, data, "i2048", "06_cte_mlog_save_2048.png")
            return prepared, {
                "pack": kv["pack"],
                "loads": kv["loads"],
                "cteLive": kv["cteLive"],
                "mlogStep": kv["mlogStep"],
            }
        finally:
            clean_saves(proj_main)

    raise ValueError(f"unknown case {case}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--case", required=True,
                        choices=["cte_mlog_save_manifest",
                                 "cte_registry_tickets_reuse_and_scheduler",
                                 "evoke_build_beam_on_place_and_decon",
                                 "mlog_world_processor_objectives_and_raiders",
                                 "session_save_load_cross_process_and_empty_guard",
                                 "fallback_2048_cte_mlog_save_parity"])
    args = parser.parse_args()
    extra = {}
    with TemporaryDirectory(prefix="onset-cte-mlog-save-") as temp:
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
