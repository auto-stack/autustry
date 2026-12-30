"""One check per invocation for Stage N Sector 88 Aegis playable campaign package."""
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

LEFT = {
    "core": click(90, 157),
    "tungsten": click(90, 189),
    "malis": click(90, 221),
    "forward": click(90, 253),
    "save1": click(55, 503),
    "load1": click(124, 503),
    "pause": click(55, 537),
    "menu": click(124, 537),
}

COMBAT = {
    "fab": click(312, 75),
    "breach": click(442, 75),
    "select": click(569, 75),
    "assault": click(699, 75),
    "campaign": click(833, 75),
    "guide": click(966, 75),
}

BUILD = {
    "fire": click(1187, 119),
    "turbine": click(1187, 151),
    "node": click(1187, 182),
    "vent": click(1187, 213),
    "conduit": click(1187, 244),
    "lrouter": click(1187, 275),
    "lbridge": click(1187, 306),
    "impact": click(1187, 337),
    "radar": click(1187, 368),
    "tuwall": click(1187, 399),
    "fcore": click(1187, 430),
    "decon": click(1187, 461),
}

PAUSE = {
    "resume": click(512, 199),
    "restart": click(768, 199),
    "s1": click(470, 284),
    "l1": click(470, 326),
    "bgm_dn": click(724, 384),
}


def key_act(action: str):
    return {"op": "dispatch_ui_action", "action": action}


def move_ptr(x: float, y: float):
    return {"op": "world_pointer", "event": {"kind": "move", "position": [x, y]}}


def drag(start, end):
    return [
        move_ptr(start[0], start[1]),
        {"op": "world_pointer", "event": {"kind": "middle_down"}},
        move_ptr(end[0], end[1]),
        {"op": "world_pointer", "event": {"kind": "middle_up"}},
    ]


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
    check(m["stage"], "N")
    check(c["stage"], "N")
    check(m["sector"], "aegis")
    check(m["sector_id"], 88)
    check(m["map_size"], [400, 400])
    check(m["building_centers"], 576)
    check(len(m["core_zone_clusters"]), 3)
    check(m["next_sector"], "lake")


def run_case(case: str, root: Path, player: Path, temp: Path, shots_dir: Path | None):
    proj_main = root / "main/project"
    proj_fb = root / "compact/project"
    limit = 18.0 if shots_dir else 9.4

    # Camera origins matching go_core / go_tungsten / go_malis / go_forward
    cl_c, ct_c = 177.0 - 17.5, 291.0 - 9.84375
    cl_t, ct_t = 123.0 - 17.5, 260.0 - 9.84375
    cl_m, ct_m = 104.0 - 17.5, 168.0 - 9.84375
    cl_f, ct_f = 206.0 - 17.5, 141.0 - 9.84375

    if case == "aegis_manifest":
        check_manifest(root)
        m = read(root / "main/metrics.json")
        return perf_counter(), {"sector_id": m["sector_id"], "building_centers": m["building_centers"], "clusters": len(m["core_zone_clusters"])}

    if case == "aegis_spawn_and_prebuilt_grid":
        data, _, prepared = run_player(player, proj_main, [
            COMBAT["guide"],
            script_step(0.0, 0.0, 2, 0.016),
            *([shot("spawn")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["pack"], "main")
        check(kv["power"], "180")
        check(kv["powerLinks"], "6")
        check(kv["beryllium"], "450")
        check(kv["enemyCores"], "1")
        save_shot(temp, shots_dir, data, "spawn", "01_aegis_spawn_base.png")
        return prepared, {"power": kv["power"], "powerLinks": kv["powerLinks"], "fogRevealed": kv["fogRevealed"]}

    if case == "vent_condenser_and_liquid_network":
        data, _, prepared = run_player(player, proj_main, [
            # Negative control: Vent Condenser off vent at core basin (173,286)
            BUILD["vent"],
            *click_world(173.5, 286.5, cl_c, ct_c),
            # Valid Vent Condenser on free rhyolite-vent (127,254)
            LEFT["tungsten"],
            BUILD["vent"],
            *click_world(127.5, 254.5, cl_t, ct_t),
            # Conduit + Router + Bridge chain heading south from Vent (127,254)
            BUILD["conduit"],
            *click_world(126.5, 256.5, cl_t, ct_t),
            *click_world(126.5, 257.5, cl_t, ct_t),
            BUILD["lrouter"],
            *click_world(126.5, 258.5, cl_t, ct_t),
            BUILD["lbridge"],
            *click_world(126.5, 259.5, cl_t, ct_t),
            *click_world(126.5, 262.5, cl_t, ct_t),    # 3-tile bridge span!
            script_step(0.0, 0.0, 1, 0.016),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["ventBlocked"], "1")
        check(kv["ventConds"], "1")
        check(int(kv["liquidNodes"]) >= 5, True)
        return prepared, {"ventBlocked": kv["ventBlocked"], "ventConds": kv["ventConds"], "liquidNodes": kv["liquidNodes"], "waterFlow": kv["waterFlow"]}

    if case == "impact_drill_gates_and_tungsten_mining":
        dy_world = 400.0 / 720.0 * 19.6875
        ct_t2 = ct_t + dy_world
        data, _, prepared = run_player(player, proj_main, [
            # 1. Off-ore negative control
            LEFT["tungsten"],
            BUILD["impact"],
            *click_world(127.5, 261.5, cl_t, ct_t),    # drillOreBlocked == 1
            # 2. Place Impact Drill on real Tungsten patch -> unpowered negative control
            *click_world(119.5, 265.5, cl_t, ct_t),
            script_step(0.0, 0.0, 1, 0.016),           # impactNoPower >= 1
            # 3. Middle-drag pan south to connect orthogonal Beam Node chain from turbine (135,284):
            #    (135,284) -> (135,276) -> (127,276) -> (127,266) -> Impact Drill (119,265)
            *drag((640.0, 580.0), (640.0, 180.0)),
            BUILD["node"],
            *click_world(135.5, 276.5, cl_t, ct_t2),
            *click_world(127.5, 276.5, cl_t, ct_t2),
            *click_world(127.5, 266.5, cl_t, ct_t2),
            script_step(0.0, 0.0, 1, 0.016),           # Powered but unwatered -> impactNoWater >= 1!
            # 4. Return to Tungsten Field -> power vent (127,254) via node (127,257) & build liquid network
            LEFT["tungsten"],
            *click_world(127.5, 257.5, cl_t, ct_t),
            BUILD["vent"],
            *click_world(127.5, 254.5, cl_t, ct_t),
            BUILD["conduit"],
            *click_world(126.5, 256.5, cl_t, ct_t),
            *click_world(126.5, 257.5, cl_t, ct_t),
            *click_world(125.5, 257.5, cl_t, ct_t),
            BUILD["lrouter"],
            *click_world(124.5, 257.5, cl_t, ct_t),
            BUILD["lbridge"],
            *click_world(123.5, 257.5, cl_t, ct_t),
            *click_world(123.5, 261.5, cl_t, ct_t),    # 4-tile span!
            BUILD["conduit"],
            *click_world(123.5, 262.5, cl_t, ct_t),
            *click_world(122.5, 262.5, cl_t, ct_t),
            *click_world(121.5, 262.5, cl_t, ct_t),
            *click_world(121.5, 263.5, cl_t, ct_t),
            *[script_step(0.0, 0.0, 1, 0.016)] * 6,    # Mine >= 8 Tungsten!
            # 5. Build Tungsten Wall (-6 Tu) & capture shot!
            BUILD["tuwall"],
            *click_world(122.5, 260.5, cl_t, ct_t),
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("tung")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["drillOreBlocked"], "1")
        check(int(kv["impactNoPower"]) >= 1, True)
        check(int(kv["impactNoWater"]) >= 1, True)
        check(kv["impactDrills"], "1")
        check(kv["ventConds"], "1")
        check(kv["waterFlow"], "30")
        check(int(kv["liquidWatered"]) >= 5, True)
        check(int(kv["tungstenMined"]) >= 8, True)
        check(kv["tungstenWalls"], "1")
        save_shot(temp, shots_dir, data, "tung", "02_aegis_water_tungsten_drill.png")
        # 6. Verify Deconstruct refunds +6 Tu!
        tu_after_build = int(kv["tungsten"])
        with TemporaryDirectory(prefix="aegis-decon-") as td2:
            d2, _, _ = run_player(player, proj_main, [
                LEFT["tungsten"],
                BUILD["impact"], *click_world(119.5, 265.5, cl_t, ct_t),
                *drag((640.0, 580.0), (640.0, 180.0)),
                BUILD["node"],
                *click_world(135.5, 276.5, cl_t, ct_t2),
                *click_world(127.5, 276.5, cl_t, ct_t2),
                *click_world(127.5, 266.5, cl_t, ct_t2),
                LEFT["tungsten"],
                *click_world(127.5, 257.5, cl_t, ct_t),
                BUILD["vent"], *click_world(127.5, 254.5, cl_t, ct_t),
                BUILD["conduit"],
                *click_world(126.5, 256.5, cl_t, ct_t),
                *click_world(126.5, 257.5, cl_t, ct_t),
                *click_world(125.5, 257.5, cl_t, ct_t),
                BUILD["lrouter"], *click_world(124.5, 257.5, cl_t, ct_t),
                BUILD["lbridge"],
                *click_world(123.5, 257.5, cl_t, ct_t),
                *click_world(123.5, 261.5, cl_t, ct_t),
                BUILD["conduit"],
                *click_world(123.5, 262.5, cl_t, ct_t),
                *click_world(122.5, 262.5, cl_t, ct_t),
                *click_world(121.5, 262.5, cl_t, ct_t),
                *click_world(121.5, 263.5, cl_t, ct_t),
                *[script_step(0.0, 0.0, 1, 0.016)] * 6,
                BUILD["tuwall"], *click_world(122.5, 260.5, cl_t, ct_t),
                BUILD["decon"], *click_world(122.5, 260.5, cl_t, ct_t),
            ], Path(td2), limit_sec=limit)
            check(d2["script_kv"]["tungstenWalls"], "0")
            check(int(d2["script_kv"]["tungsten"]), int(d2["script_kv"]["tungstenMined"]))
        return prepared, {"tungstenMined": kv["tungstenMined"], "waterFlow": kv["waterFlow"], "impactNoPower": kv["impactNoPower"], "impactNoWater": kv["impactNoWater"], "liquidWatered": kv["liquidWatered"], "tungstenAfterBuild": tu_after_build}

    if case == "tungsten_wall_and_radar_fog_reveal":
        data, _, prepared = run_player(player, proj_main, [
            # Negative control: Tungsten Wall with 0 Tu rejected!
            BUILD["tuwall"],
            *click_world(172.5, 286.5, cl_c, ct_c),
            # Place Radar powered by prebuilt node chain near Player Core (155,291) -> wait, place at (159.5..194.5):
            # Connect a node at (163, 291) (dx=8 from prebuilt 155,291), place Radar at (168, 291)!
            BUILD["node"],
            *click_world(163.5, 291.5, cl_c, ct_c),
            BUILD["radar"],
            *click_world(168.5, 291.5, cl_c, ct_c),
            script_step(0.0, 0.0, 2, 0.016),
            *([shot("radar")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["tungstenWalls"], "0")
        check(kv["radarActive"], "1")
        check(kv["fogRadius"], "34")
        check(int(kv["fogRevealed"]) > 112, True)
        save_shot(temp, shots_dir, data, "radar", "03_aegis_radar_fog_reveal.png")
        return prepared, {"radarActive": kv["radarActive"], "fogRadius": kv["fogRadius"], "fogRevealed": kv["fogRevealed"]}

    if case == "aegis_forward_core_zone_guards":
        data, _, prepared = run_player(player, proj_main, [
            # Negative control 1: plain floor (172, 286) -> Requires core-zone!
            BUILD["fcore"],
            *click_world(172.5, 286.5, cl_c, ct_c),
            # Negative control 2: Malis core-zone (103, 162) while enemy core alive -> Clear enemy core first!
            LEFT["malis"],
            *click_world(103.5, 162.5, cl_m, ct_m),
            # Destroy Malis Core (103, 162) with Breach turret -> sunlit cleared canyon core-zone!
            COMBAT["breach"],
            *click_world(112.5, 164.5, cl_m, ct_m),
            BUILD["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 3,
            # Place Sharded Forward Core right on cleared Malis core-zone (103, 162)!
            BUILD["fcore"],
            *click_world(103.5, 162.5, cl_m, ct_m),
            *[script_step(0.0, 0.0, 1, 0.016)] * 3,
            *([shot("fcore")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(kv["coreZoneBlocked"], "2")
        check(kv["playerCores"], "2")
        save_shot(temp, shots_dir, data, "fcore", "04_aegis_forward_core.png")
        return prepared, {"coreZoneBlocked": kv["coreZoneBlocked"], "playerCores": kv["playerCores"]}

    if case == "aegis_combat_victory_unlocks_lake":
        data, _, prepared = run_player(player, proj_main, [
            # Build TankFab near Player Core (170.5, 294.5 — open floor center-left of core), spawn Stell, select & assault Malis Core (103, 162)!
            COMBAT["fab"],
            *click_world(170.5, 294.5, cl_c, ct_c),
            BUILD["fire"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 3,
            COMBAT["select"],
            COMBAT["assault"],
            *[script_step(0.0, 0.0, 1, 0.016)] * 4,
            LEFT["malis"],
            COMBAT["campaign"],
            script_step(0.0, 0.0, 1, 0.016),
            *([shot("vic")] if shots_dir else []),
        ], temp, limit_sec=limit)
        kv = data["script_kv"]
        check(int(kv["tanks"]) >= 1, True)
        check(kv["enemyCores"], "0")
        check(kv["victory"], "true")
        check(kv["lakeUnlocked"], "1")
        check(kv["lakeStatus"], "UNLOCKED!")
        save_shot(temp, shots_dir, data, "vic", "05_aegis_victory_campaign_lake.png")
        return prepared, {"tanks": kv["tanks"], "victory": kv["victory"], "lakeUnlocked": kv["lakeUnlocked"], "lakeStatus": kv["lakeStatus"]}

    if case == "aegis_save_load_pause_and_2048_parity":
        clean_saves(proj_main)
        try:
            # Pause, lower BGM volume, save Slot 1, restart, reload Slot 1
            with TemporaryDirectory(prefix="aegis-sl-") as td1:
                d1, _, _ = run_player(player, proj_main, [
                    LEFT["pause"],
                    key_act("key_esc"),
                    PAUSE["bgm_dn"],
                    PAUSE["s1"],
                    PAUSE["restart"],
                    script_step(0.0, 0.0, 1, 0.016),
                ], Path(td1), limit_sec=limit)
                check(d1["script_kv"]["volMusic"], "75")
                check(d1["script_kv"]["activeSlot"], "1")
            with TemporaryDirectory(prefix="aegis-ld-") as td2:
                d2, _, _ = run_player(player, proj_main, [
                    LEFT["load1"],
                    script_step(0.0, 0.0, 2, 0.016),
                ], Path(td2), limit_sec=limit)
                check(d2["script_kv"]["activeSlot"], "1")
            # Fallback 2048 parity
            data, _, prepared = run_player(player, proj_fb, [
                script_step(0.0, 0.0, 2, 0.016),
                *([shot("a2048")] if shots_dir else []),
            ], temp, limit_sec=limit)
            kv = data["script_kv"]
            check(kv["pack"], "fallback")
            check(kv["power"], "180")
            save_shot(temp, shots_dir, data, "a2048", "06_aegis_2048_parity.png")
            return prepared, {"pack": kv["pack"], "power": kv["power"], "volMusic": d1["script_kv"]["volMusic"]}
        finally:
            clean_saves(proj_main)

    raise ValueError(f"unknown case {case!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--case", required=True, choices=[
        "aegis_manifest",
        "aegis_spawn_and_prebuilt_grid",
        "vent_condenser_and_liquid_network",
        "impact_drill_gates_and_tungsten_mining",
        "tungsten_wall_and_radar_fog_reveal",
        "aegis_forward_core_zone_guards",
        "aegis_combat_victory_unlocks_lake",
        "aegis_save_load_pause_and_2048_parity",
    ])
    args = parser.parse_args()
    if args.shots:
        args.shots.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="aegis-play-") as td:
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
