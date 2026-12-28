"""Inspect one multi-page AGE loading scenario using two prebuilt tools."""
from time import perf_counter

START = perf_counter()

import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import zlib

from check import PING, STATE, TITLE, project, write_json


ERRORS = {
    "duplicate": "tileset.atlas-duplicate: sample",
    "outside": "tileset.tile-rect: tile 2",
    "missing": "game2d.atlas page.png",
    "missing-extra": "game2d.extra_atlas absent.png",
}
CASES = ("pair", *ERRORS, "shadow")


def page():
    """Use a different color at each end of the strip to catch reversal."""
    def chunk(tag, body):
        return (struct.pack(">I", len(body)) + tag + body
                + struct.pack(">I", zlib.crc32(tag + body)))

    other = bytes([32, 40, 240, 255])
    left = bytes([64, 208, 96, 255])
    right = bytes([238, 82, 35, 255])
    rows = b"\0" + other * 4 + b"\0" + other + left + right + other
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 4, 2, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def fixture(src, case):
    project(src)
    pixels = page()
    if case != "missing":
        (src / "page.png").write_bytes(pixels)
    tileset = src / "tileset.json"
    tiles = json.loads(tileset.read_bytes())
    tiles["atlases"].append({"id": "second",
                             "path": "page.png", "width": 4, "height": 2,
                             "sha256": sha256(pixels).hexdigest()})
    if case == "duplicate":
        tiles["atlases"].append(tiles["atlases"][0].copy())
    tiles["tiles"].append({"id": 2, "name": "strip", "atlas": "second", "solid": False,
                           "rect": [3 if case == "outside" else 1, 1, 2, 1]})
    write_json(tileset, tiles)
    path = src / "map.tilemap.json"
    level = json.loads(path.read_bytes())
    level["layers"][0]["cells"].append({"x": 1, "y": 0, "tile_id": 2})
    write_json(path, level)
    path = src / "project.json"
    doc = json.loads(path.read_bytes())
    # The default player overlaps the strip. Keep all sample points on the map.
    doc["player"]["spawn"] = [3, 3]
    if case in ("shadow", "missing-extra"):
        doc["extra_atlases"] = {"sample" if case == "shadow" else "unique": "absent.png"}
    write_json(path, doc)


def probe(root, case, player, studio):
    src = root / "source"
    fixture(src, case)
    actions = write_json(root / "actions.json", [
        {"op": "queue_command", **PING}, {"op": "advance_ticks", "steps": 1},
        {"op": "capture", "label": "frame"}])
    pack = root / "probe.pck"
    export = write_json(root / "export.json", [
        {"op": "export_pck", "title": TITLE, "entry_point": "project.json",
         "platform": "desktop_win64", "out_pck": pack.name, "out_manifest": "manifest.json"}])

    def invoke(tool, flag, path, script, label):
        report = root / f"{label}.json"
        run = subprocess.run([tool, flag, path, "--script", script, "--out-dir", root,
                              "--report", report], cwd=root, capture_output=True,
                             encoding="utf-8", errors="replace",
                             timeout=max(0.01, START + 9 - perf_counter()))
        return run, report

    def play(flag, path, label):
        run, report = invoke(player, flag, path, actions, label)
        frame = root / "frame.png"
        if case in ERRORS:
            print(label, run.returncode, run.stderr.strip()[-240:])
            if (run.returncode != 2 or ERRORS[case] not in run.stderr
                    or report.exists() or frame.exists()):
                raise AssertionError(f"{label}: expected rejection for {case}")
            return ERRORS[case]
        if run.returncode:
            raise RuntimeError(run.stderr[-500:])
        from PIL import Image
        data = json.loads(report.read_bytes())
        fixed = data["fixed"]
        digest = sha256(frame.read_bytes()).hexdigest()
        if (fixed["error"] or fixed["tick"] != 1 or fixed["state"] != STATE
                or data["script_error_count"] or data["captures"][0]["sha256"] != digest):
            raise AssertionError(f"{label}: invalid simulation or capture")
        with Image.open(frame) as image:
            w, h = image.size
            probes = [(1, 1), (5, 1), (7, 1), (7, 7)]
            colors = [image.getpixel((x * w // 8, y * h // 8)) for x, y in probes]
        frame.unlink()
        print(label, colors, digest)
        if colors != [(20, 120, 180, 255), (64, 208, 96, 255),
                      (238, 82, 35, 255), (0, 0, 0, 255)]:
            raise AssertionError(f"{label}: incorrect page, crop or background")
        return digest, fixed["recording"]

    expected = play("--project", src, "directory")
    run, report = invoke(studio, "--work-dir", src, export, "exported")
    if run.returncode or not report.is_file():
        raise RuntimeError(run.stderr[-500:])
    entries = json.loads((root / "manifest.json").read_bytes())["entries"]
    if sorted(e["path"] if isinstance(e, dict) else e for e in entries) != sorted(
            f.name for f in src.iterdir()):
        raise AssertionError("incorrect PCK file set")
    src.rename(root / "detached")
    if play("--pck", pack, "packed") != expected:
        raise AssertionError("directory and standalone PCK observations differ")
    if case == "shadow":
        print("Observed current loader skipping the conflicting extra ID. Do not rely on this.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player", required=True, type=Path)
    parser.add_argument("--studio", required=True, type=Path)
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="age-atlas-") as folder:
        probe(Path(folder).resolve(), args.case, args.player.resolve(strict=True),
              args.studio.resolve(strict=True))
    elapsed = perf_counter() - START
    print(f"{args.case} including cleanup {elapsed:.7f}s")
    if elapsed > 10:
        raise TimeoutError(args.case)
