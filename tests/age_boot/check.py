"""Headless AGE 2D boot check. Only explicitly supplied binaries are run."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import tempfile
from time import perf_counter
import zlib

HERE = Path(__file__).resolve().parent
TITLE = "AGE boot probe"
PING = {"session": 1, "seq": 1, "target_tick": 1, "action": "ping"}
STATE = {"ping": 1, "ack": 1}


def swatch(red):
    """Opaque 2x2 RGBA PNG, with no external assets or image libraries."""
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data)))

    header = struct.pack(">IIBBBBB", 2, 2, 8, 6, 0, 0, 0)
    row = b"\0" + bytes([red, 120, 180, 255]) * 2
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(row * 2)) + chunk(b"IEND", b""))


def write_json(path, data):
    path.write_bytes(json.dumps(data, sort_keys=True).encode())
    return path


def project(src):
    src.mkdir()
    (src / "boot.at").write_bytes((HERE / "boot.at").read_bytes())
    png = swatch(20)
    (src / "swatch.png").write_bytes(png)
    sprite = {"atlas": "sample", "rect": [0, 0, 2, 2]}
    write_json(src / "tileset.json", {
        "schema": "age.tileset/2", "tile_px": 2,
        "atlases": [{"id": "sample", "path": "swatch.png", "width": 2, "height": 2,
                     "sha256": sha256(png).hexdigest()}],
        "tiles": [{"id": 1, "name": "sample", **sprite, "solid": False}],
    })
    write_json(src / "map.tilemap.json", {
        "schema": "age.tilemap/2", "tileset": "tileset.json",
        "projection": {"layout": "square", "tile_w": 1, "tile_h": 1},
        "layers": [{"name": "test", "pass": "ground", "order": 0,
                    "cells": [{"x": 0, "y": 0, "tile_id": 1}]}],
    })
    write_json(src / "project.json", {
        "schema": "age.game2d/2", "title": TITLE, "tilemap": "map.tilemap.json",
        "camera": {"left": 0, "top": 0, "width": 2, "height": 2, "clear_color": [0, 0, 0, 1]},
        "player": {**sprite, "spawn": [1, 1], "size": [1, 1], "radius": 0.3,
                   "speed": 0, "jump_impulse": 0},
        "simulation": {"mode": "fixed_v1", "commands": ["ping"]},
        "sandbox_scripts": True,
        "auto_scripts": {"node_scripts": [{
            "node_name": "Boot", "script": "boot.at", "typed_ffi": True,
            "on_fixed_command": "on_fixed_command", "on_fixed_tick": "on_fixed_tick",
        }]},
    })


def check_capture(root, report):
    from PIL import Image

    shot, = report["captures"]
    frame = root / "frame.png"
    digest = sha256(frame.read_bytes()).hexdigest()
    if shot["label"] != "frame" or shot["sha256"] != digest:
        raise AssertionError(f"capture mismatch: {shot}")
    with Image.open(frame) as image:
        # The tile covers the upper left quarter of the camera. Sample away
        # from the required player sprite and use the far corner as a control.
        w, h = image.size
        tile = image.getpixel((w // 8, h // 8))
        clear = image.getpixel((7 * w // 8, 7 * h // 8))
        if tile != (20, 120, 180, 255) or clear != (0, 0, 0, 255):
            raise AssertionError(f"unexpected pixels: tile={tile}, clear={clear}")
        print(f"frame {w}x{h} tile={tile} clear={clear} sha256={digest}")
    frame.unlink()  # A second run must produce its own frame.
    return digest


def verify(root, player, studio, start, capture):
    src = root / "source"
    project(src)
    operations = [
        {"op": "queue_command", **PING}, {"op": "advance_ticks", "steps": 1},
    ]
    if capture:
        operations.append({"op": "capture", "label": "frame"})
    actions = write_json(root / "actions.json", operations)

    def run(name, exe, flag, path, script=actions, error=None, error_code=2):
        report = root / f"{name}.json"
        cmd = [exe, flag, path, "--script", script, "--out-dir", root, "--report", report]
        before = perf_counter()
        proc = subprocess.run(cmd, cwd=root, capture_output=True, encoding="utf-8",
                              errors="replace", timeout=max(0, start + 9 - before))
        print(f"{name}: exit={proc.returncode} {perf_counter() - before:.3f}s")
        if error and proc.returncode == error_code and error in proc.stderr and not report.exists():
            print(proc.stderr.strip()[-500:])
            return
        if error or proc.returncode or not report.is_file():
            raise RuntimeError(f"{name}: expected {error or 'success'}, got {proc.stderr[-1000:]}")
        return json.loads(report.read_bytes())

    def check(report):
        fixed = report["fixed"]
        expected = [{"session": 1, "tick": 1, "commands": [PING], "command_calls": 1,
                     "tick_calls": 1, "state": STATE}]
        if (report["title"] != TITLE or report["script_error_count"] or fixed["error"]
                or fixed["tick"] != 1 or fixed["state"] != STATE or fixed["trace"] != expected):
            raise AssertionError(f"unexpected boot report: {fixed!r}")
        print("Auto", fixed["state"], "content", fixed["recording"]["content"])
        return fixed["recording"], check_capture(root, report) if capture else None

    reference = check(run("directory", player, "--project", src))
    if studio:
        export = write_json(root / "export.json", [
            {"op": "export_pck", "title": TITLE, "platform": "desktop_win64",
             "entry_point": "project.json", "out_pck": "boot.pck", "out_manifest": "manifest.json"}
        ])
        run("exported", studio, "--work-dir", src, export)
        entries = json.loads((root / "manifest.json").read_bytes())["entries"]
        files = sorted(e["path"] if isinstance(e, dict) else e for e in entries)
        if files != sorted(p.name for p in src.iterdir()):
            raise AssertionError(f"unexpected pack manifest: {files}")

    if capture:
        # A valid PNG digest alone does not verify the declared atlas size.
        tileset = src / "tileset.json"
        saved = tileset.read_bytes()
        data = json.loads(saved)
        data["atlases"][0]["width"] = 4
        write_json(tileset, data)
        run("dimensions", player, "--project", src, error_code=1,
            error="atlas dimensions mismatch for sample: 2x2 != 4x2")
        tileset.write_bytes(saved)

    texture = src / "swatch.png"
    texture.write_bytes(swatch(200))
    run("changed", player, "--project", src, error="game2d.atlas sha256 mismatch for sample")
    texture.unlink()
    run("missing", player, "--project", src, error="game2d.atlas swatch.png")
    if studio:
        src.rename(root / "archived")
        pack = root / "boot.pck"
        print("PCK sha256", sha256(pack.read_bytes()).hexdigest())
        if check(run("packed", player, "--pck", pack)) != reference:
            raise AssertionError("directory and PCK recordings or frames differ")


if __name__ == "__main__":
    start = perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--studio", type=Path, help="also export and run a desktop_win64 PCK")
    parser.add_argument("--capture", action="store_true", help="verify an offscreen frame (requires Pillow)")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        verify(Path(tmp), args.player.resolve(), args.studio and args.studio.resolve(), start, args.capture)
    elapsed = perf_counter() - start
    if elapsed > 10:
        raise TimeoutError(f"boot check took {elapsed:.3f}s including cleanup")
    print(f"PASS including cleanup {elapsed:.3f}s")
