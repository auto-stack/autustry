"""Run the AGE staged loader against a temporary, self-contained Auto project."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import zlib

from check import project, write_json


def png(width, height, rows):
    def chunk(tag, payload):
        return (struct.pack(">I", len(payload)) + tag + payload
                + struct.pack(">I", zlib.crc32(tag + payload)))

    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    pixels = b"".join(b"\0" + row for row in rows)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(pixels, 1)) + chunk(b"IEND", b""))


def sample(src, pages):
    project(src)
    doc = json.loads((src / "project.json").read_bytes())
    level = json.loads((src / "map.tilemap.json").read_bytes())
    # Genuine decode and upload work. No timer or application-side progress loop.
    textures = {}
    for i in range(pages):
        key = f"page_{i:02d}"
        path = src / f"{key}.png"
        row = bytes((12 + i, 40 + i, 56 + i, 255)) * 512
        path.write_bytes(png(512, 512, [row] * 512))
        textures[key] = path.name

    # Render the handoff marker with a real tilemap, player and fixed Auto script.
    colors = [(12, 28, 39), (39, 83, 95), (56, 195, 187), (133, 244, 213), (255, 193, 95)]
    width = 16 * len(colors)
    rows = []
    for y in range(16):
        row = bytearray()
        for rgb in colors:
            for x in range(16):
                row.extend((*rgb, 255 if 1 <= x < 15 and 1 <= y < 15 else 0))
        rows.append(row)
    atlas = png(width, 16, rows)
    (src / "swatch.png").write_bytes(atlas)
    tiles = [{"id": i + 1, "name": f"light_{i}", "atlas": "sample",
              "rect": [16 * i, 0, 16, 16], "solid": False} for i in range(len(colors))]
    write_json(src / "tileset.json", {
        "schema": "age.tileset/2", "tile_px": 16,
        "atlases": [{"id": "sample", "path": "swatch.png", "width": width, "height": 16,
                     "sha256": sha256(atlas).hexdigest()}], "tiles": tiles,
    })
    glyphs = [
        [30, 17, 17, 30, 20, 18, 17], [31, 16, 16, 30, 16, 16, 31],
        [14, 17, 17, 31, 17, 17, 17], [30, 17, 17, 17, 17, 17, 30],
        [17, 17, 10, 4, 4, 4, 4],
    ]
    lights = {(10 + g * 6 + x, 11 + y): 4 if y < 4 else 3
              for g, glyph in enumerate(glyphs) for y, bits in enumerate(glyph)
              for x in range(5) if bits & (16 >> x)}
    for x in range(10, 39):
        lights[x, 20] = 2
    level["layers"][0]["cells"] = [
        {"x": x, "y": y, "tile_id": lights.get((x, y), 1)}
        for x in range(49) for y in range(31)
    ]
    doc.update(title="Autustry · AGE 2D", viewport=[980, 620], extra_atlases=textures)
    doc["camera"].update(width=49, height=31, clear_color=[0.002, 0.005, 0.009, 1])
    doc["player"].update(rect=tiles[-1]["rect"], spawn=[24.5, 20.5])
    write_json(src / "map.tilemap.json", level)
    write_json(src / "project.json", doc)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player", type=Path, required=True, help="prebuilt age-2d-window")
    parser.add_argument("--pages", type=int, default=24, help="extra 512 x 512 RGBA images, 0 to 64")
    parser.add_argument("--loading-report", type=Path, help="new JSON file for boot diagnostics")
    args = parser.parse_args()
    if not 0 <= args.pages <= 64:
        parser.error("--pages must be between 0 and 64")
    with tempfile.TemporaryDirectory(prefix="age-start-") as folder:
        src = Path(folder) / "project"
        sample(src, args.pages)
        cmd = [args.player.resolve(strict=True), "--window", "--staged-loading", "--project", src]
        if args.loading_report:
            cmd.extend(["--loading-report", args.loading_report.resolve()])
        return subprocess.run(cmd, cwd=folder).returncode


if __name__ == "__main__":
    raise SystemExit(main())
