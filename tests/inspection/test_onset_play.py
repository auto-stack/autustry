"""One check per invocation for Stage B playable Evoke ship on full 512x512 The Onset."""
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

# Left rail button centers matching examples/onset_play/build.py (1280x720 logical viewport).
# rail is at (12, 12); button at (12, y, 152, h) -> center x = 100, y = 12 + y + h/2.
BTN = {
    "follow": click(100, 152),
    "core": click(100, 185),
    "malis1": click(100, 218),
    "malis2": click(100, 251),
    "fire": click(100, 317),
    "walls": click(100, 382),
    "dark": click(100, 414),
    "buildings": click(100, 446),
    "all": click(100, 478),
    "pack_4096": click(100, 545),
    "pack_2048": click(100, 578),
}


def move_ptr(x: float, y: float):
    return {"op": "world_pointer", "event": {"kind": "move", "position": [x, y]}}


def script_step(dx: float, dy: float, steps: int, dt: float):
    return {"op": "script_step", "dx": dx, "dy": dy, "steps": steps, "dt": dt}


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
        raise RuntimeError((proc.returncode, proc.stderr[-800:]))
    data = read(report)
    check((data["script_error_count"], data["last_script_error"]), (0, None))
    frames = {r["label"]: read_capture(temp, r) for r in data["captures"]}
    return data, frames, prepared


def check_manifest(root: Path):
    m = read(root / "main/metrics.json")
    c = read(root / "compact/metrics.json")
    check(m["size"], [512, 512])
    check(c["size"], [512, 512])
    check(m["injected_limit"], 4096)
    check(c["injected_limit"], 2048)
    for folder in ("main", "compact"):
        proj = root / folder / "project"
        check(list(proj.rglob("*.msav")), [])
        for ts_name in ("tileset_4096.json", "tileset_2048.json"):
            ts = read(proj / ts_name)
            for a in ts["atlases"]:
                check(sha256((proj / a["path"]).read_bytes()).hexdigest(), a["sha256"])
        for reg_key in ("evoke", "evoke-cell", "circle-shadow", "bullet", "bullet-back"):
            check(reg_key in m["unit_regions"]["main"], True)
            check(reg_key in m["unit_regions"]["fallback"], True)


def run_case(case: str, root: Path, player: Path, temp: Path, shots_dir: Path | None):
    proj_main = root / "main/project"
    proj_compact = root / "compact/project"

    if case == "spawn_and_fly":
        actions = [
            shot("spawn"),
            script_step(1.0, -1.0, 20, 0.05),
            shot("flying"),
        ]
        data, frames, prepared = run_player(player, proj_main, actions, temp)
        px, py = data["player_pos"]
        check(px > 282.0 and py < 399.0, True)
        cam = data["camera_rect"]
        cx = cam[0] + cam[2] * 0.5
        cy = cam[1] + cam[3] * 0.5
        check(abs(cx - px) < 0.25 and abs(cy - py) < 0.25, True)
        box = (220, 60, 1220, 600)
        check(frames["spawn"].crop(box).tobytes() != frames["flying"].crop(box).tobytes(), True)
        if shots_dir:
            frames["spawn"].save(shots_dir / "01_evoke_spawn.png")
            frames["flying"].save(shots_dir / "02_evoke_flying.png")
        return prepared, {"player_pos": [round(px, 3), round(py, 3)], "camera_center": [round(cx, 3), round(cy, 3)]}

    if case == "aim_and_fire":
        actions = [
            move_ptr(980.0, 240.0),
            script_step(0.0, 0.0, 1, 0.05),
            shot("aimed"),
            click(980, 240),
            script_step(0.0, 0.0, 4, 0.04),
            shot("firing"),
        ]
        data, frames, prepared = run_player(player, proj_main, actions, temp)
        check(int(float(data["script_kv"]["shots"])) >= 1, True)
        box = (220, 60, 1220, 600)
        check(frames["aimed"].crop(box).tobytes() != frames["firing"].crop(box).tobytes(), True)
        if shots_dir:
            frames["firing"].save(shots_dir / "03_evoke_firing.png")
        return prepared, {"shots": data["script_kv"]["shots"], "status": data["script_kv"].get("status")}

    if case == "camera_modes":
        actions = [
            BTN["malis1"],
            script_step(0.0, 0.0, 1, 0.05),
            shot("scout"),
            BTN["follow"],
            script_step(0.0, 0.0, 1, 0.05),
            shot("refollow"),
        ]
        data, frames, prepared = run_player(player, proj_main, actions, temp)
        cam = data["camera_rect"]
        check(data["script_kv"]["follow"], "true")
        check(abs((cam[0] + cam[2] * 0.5) - 277.0) < 0.25, True)
        check(abs((cam[1] + cam[3] * 0.5) - 404.0) < 0.25, True)
        box = (220, 60, 1220, 600)
        check(frames["scout"].crop(box).tobytes() != frames["refollow"].crop(box).tobytes(), True)
        if shots_dir:
            frames["scout"].save(shots_dir / "04_scout_malis1.png")
            frames["refollow"].save(shots_dir / "05_refollow_ship.png")
        return prepared, {"follow": data["script_kv"]["follow"], "cam_center": [round(cam[0] + cam[2] * 0.5, 2), round(cam[1] + cam[3] * 0.5, 2)]}

    if case == "pack_2048":
        actions = [
            script_step(1.0, -1.0, 12, 0.05),
            shot("fb"),
        ]
        data, frames, prepared = run_player(player, proj_compact, actions, temp)
        check(data["current_map"], "onset_2048")
        check(data["script_kv"]["pack"], "fallback")
        px, py = data["player_pos"]
        check(px > 280.0 and py < 401.0, True)
        if shots_dir:
            frames["fb"].save(shots_dir / "06_evoke_2048.png")
        return prepared, {"player_pos": [round(px, 3), round(py, 3)], "pack": "fallback"}

    if case == "pack_switch_and_layers":
        actions = [
            BTN["dark"],
            BTN["pack_2048"],
            script_step(0.0, 0.0, 1, 0.05),
            shot("switched"),
        ]
        data, frames, prepared = run_player(player, proj_main, actions, temp)
        check(data["current_map"], "onset_2048")
        check(data["script_kv"]["pack"], "fallback")
        check(data["script_kv"]["l_dark"], "false")
        return prepared, {"kept_dark_off": True, "pack": "fallback"}

    raise ValueError(f"unknown case {case}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--shots", type=Path, default=None)
    parser.add_argument("--case", required=True,
                        choices=["manifest", "spawn_and_fly", "aim_and_fire",
                                 "camera_modes", "pack_2048", "pack_switch_and_layers"])
    args = parser.parse_args()
    extra = {}
    with TemporaryDirectory(prefix="onset-play-") as temp:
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
