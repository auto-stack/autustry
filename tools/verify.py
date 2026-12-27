"""Run Autustry through the actual AGE desktop player's offscreen script runner."""
import argparse
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT.parent / "auto-ui" / "crates" / "autographics-auto-driver" / "target" / "release"
OUT = ROOT / "out" / "verify"


def key(n):
    return {"op": "dispatch_ui_action", "action": f"key_{n}"}


def click(x, y):
    return {"op": "ui_click", "px": [x, y]}


def step(pulses):
    # The desktop runs at 60 Hz. Rearming the 0.32 s timer takes 20 fixed steps.
    return {"op": "script_step", "steps": 20 * pulses, "dx": 0, "dy": 0, "dt": 1 / 60}


def capture(name):
    return {"op": "capture", "label": name}


def invoke(exe, args):
    cp = subprocess.run([exe, *args], cwd=OUT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                        encoding="utf-8", errors="replace", timeout=120)
    if cp.returncode:
        raise RuntimeError(f"{exe} exited {cp.returncode}\n{cp.stdout[-1200:]}\n{cp.stderr[-2000:]}")


def pack(studio):
    ops = [{"op": "export_pck", "title": "Autustry", "platform": "desktop_win64",
            "entry_point": "project.json", "out_pck": "Autustry.pck",
            "out_manifest": "Autustry.manifest.json"}]
    script = OUT / "pack.json"
    script.write_text(json.dumps(ops), encoding="utf8")
    invoke(studio, ["--work-dir", ROOT / "game", "--script", script, "--out-dir", OUT,
                    "--report", OUT / "pack-report.json"])
    manifest = json.loads((OUT / "Autustry.manifest.json").read_text(encoding="utf8"))
    entries = {e["path"] if isinstance(e, dict) else e for e in manifest["entries"]}
    assert entries == {"project.json", "scripts/reef.at", "reef.tilemap.json", "tileset.json",
                       "art/reef.png", "hud.json"}, entries
    return OUT / "Autustry.pck"


def main():
    if not __debug__:
        raise SystemExit("Run verify.py without Python -O so assertions are enabled.")
    p = argparse.ArgumentParser()
    p.add_argument("--player", type=Path, default=os.getenv("AGE_2D_WINDOW", RELEASE / "age-2d-window.exe"))
    p.add_argument("--studio", type=Path, default=RELEASE / "age-2d-studio.exe")
    p.add_argument("--pack", action="store_true", help="also export and verify the PCK")
    p.add_argument("--legacy", action="store_true", help="skip map clicks for unpatched AGE builds")
    args = p.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    def check(name, actions, *, pck=None, **expected):
        script = OUT / f"{name}.json"
        report = OUT / f"{name}-report.json"
        script.write_text(json.dumps(actions, indent=2), encoding="utf8")
        source = ["--pck", pck] if pck else ["--project", ROOT / "game"]
        invoke(args.player.resolve(), [*source, "--script", script, "--out-dir", OUT, "--report", report])
        data = json.loads(report.read_text(encoding="utf8"))
        assert data["script_error_count"] == 0, data["last_script_error"]
        kv = data["script_kv"]
        for k, v in expected.items():
            assert kv[k] == str(v), (name, k, v, kv)
        assert int(kv["mined"]) == sum(int(kv[k]) for k in ("transit", "shipped", "ammo", "kills")), kv
        assert int(kv["leaks"]) + int(kv["kills"]) == int(kv["waves"]), kv
        assert int(kv["hull"]) + int(kv["leaks"]) == 2 and 0 <= int(kv["ammo"]) <= 3, kv
        shots = data["captures"]
        assert len(shots) == sum(a["op"] == "capture" for a in actions)
        assert len({s["sha256"] for s in shots}) == len(shots)
        for shot in shots:
            png = Path(shot["path"]).read_bytes()
            assert png[:8] == b"\x89PNG\r\n\x1a\n" and len(png) > 10000
            assert int.from_bytes(png[16:20], "big") == 1280 and int.from_bytes(png[20:24], "big") == 720
        print(f"{name:14} tick={kv['tick']:>2} mined={kv['mined']:>2} dock={kv['shipped']:>2} "
              f"ammo={kv['ammo']} kills={kv['kills']} transit={kv['transit']} ffi={data['script3_calls_executed']}")
        return kv

    # With a gap at x=6 the three upstream tiles fill. Waiting cannot create or destroy ore.
    check("backpressure", [capture("start"), key(1), step(20), capture("jam")],
          tick=20, mined=3, transit=3, shipped=0)
    check("resume", [key(1), step(14), key(1), step(8), key(3), key(1), step(11)],
          tick=25, phase="运转中", shipped=3)
    check("full_magazine", [key(3), key(2), key(1), step(30)], ammo=3, shipped=0, kills=0)
    check("loss", [key(3), key(1), step(80), key(2)], phase="矿站失守", tick=64, leaks=2, hull=0)
    check("reset", [key(3), key(1), step(24), key(4), step(2)],
          phase="待部署", tick=0, mined=0, transit=0, waves=0, hull=2)
    # Win with no damage. Also verify the HUD mouse path, without passing action IDs.
    trace = [click(1120, 431), click(1120, 372), click(1120, 313), step(18),
             click(1120, 372), step(6), capture("approach"), step(8), capture("intercept"),
             step(66), capture("victory")]
    win = check("win", trace, phase="任务完成", tick=96, mined=24, shipped=19, transit=2, kills=3, hull=2)
    if not args.legacy:
        # Real pixel clicks on the gap and the switch. Compare to an equivalent HUD-only replay.
        trace = [click(416, 352), click(608, 352), key(1), step(18), click(608, 352), step(78)]
        map_result = check("map", trace)
        assert map_result == win, (map_result, win)
        # East -> south on a filled tile jams it. Rotating back through north must keep the box.
        tile = click(224, 352)
        check("loaded_turn", [key(3), key(1), step(1), tile, step(8), tile, tile, tile, step(10)],
              tick=19, shipped=1)
        # Build a four-tile detour around the missing belt using only board clicks.
        bend = [click(352, 352), click(352, 416), click(416, 416)] + [click(480, 416)] * 4
        check("detour", [*bend, key(1), step(20), capture("detour")], shipped=3, transit=2, mined=5)
    if args.pack:
        packed = check("pck", trace, pck=pack(args.studio.resolve()))
        assert packed == win, (packed, win)
    print(f"PASS   Reports and captures in {OUT}")


if __name__ == "__main__":
    main()
