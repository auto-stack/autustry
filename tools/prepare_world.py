"""Build the world probe's AGE map and replay-bound simulation inputs together."""
import argparse
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "tests/world/map.json"
TITLE = "Autustry World Grid"
FILES = {"project.json", "world.at", "world.tilemap.json", "tileset.json", "art/reef.png"}


def pair(value, name):
    if type(value) is not list or len(value) != 2 or any(type(n) is not int for n in value):
        raise ValueError(f"{name} requires two integers")
    return tuple(value)


def pack(x, y):
    if not (-128 <= x <= 127 and -128 <= y <= 127):
        raise ValueError(f"unencodable cell {(x, y)}")
    return (y + 128) * 256 + x + 128


def compile_map(data):
    """Validate the v1 map before generating either representation."""
    fields = {"schema", "origin", "size", "holes", "rocks", "ore", "funds", "facility"}
    if (type(data) is not dict or data.keys() != fields
            or data["schema"] != "autustry.world/1"):
        raise ValueError("expected autustry.world/1 fields")
    left, top = pair(data["origin"], "origin")
    w, h = pair(data["size"], "size")
    if w <= 0 or h <= 0:
        raise ValueError("empty map")
    right, bottom = left + w, top + h
    pack(left, top)
    pack(right - 1, bottom - 1)
    spec = data["facility"]
    if type(spec) is not dict or spec.keys() != {"size", "cost", "east_port"}:
        raise ValueError("invalid facility")
    if pair(spec["size"], "facility.size") != (2, 2):
        raise ValueError("v1 supports a 2x2 footprint")
    px, py = pair(spec["east_port"], "east_port")
    if px != 1 or py not in (0, 1):
        raise ValueError("east_port must lie on the east edge")
    funds, cost = data["funds"], spec["cost"]
    if (type(funds) is not int or type(cost) is not int
            or not 0 <= funds <= 2147483647 or not 1 <= cost <= 2147483647):
        raise ValueError("invalid funds or cost")

    # The default cell is deck. Only deviations need a key in the fixed state.
    initial = {"schema": 1, "left": left, "top": top, "right": right, "bottom": bottom,
               "cost": cost, "funds": funds, "port_y": py, "count": 0, "version": 0,
               "result": 0, "candidate": 0}
    terrain = {}
    for name, tile in [("holes", 0), ("rocks", 8), ("ore", 22)]:
        if type(data[name]) is not list:
            raise ValueError(f"{name} requires a cell list")
        for cell in data[name]:
            x, y = pair(cell, name)
            if not (left <= x < right and top <= y < bottom):
                raise ValueError(f"{name} outside map at {cell}")
            if (x, y) in terrain:
                raise ValueError(f"duplicate terrain at {cell}")
            terrain[x, y] = tile

    ground, ore = [], []
    for y in range(top, bottom):
        for x in range(left, right):
            tile = terrain.get((x, y), 9)
            if tile != 9:
                initial[f"tile/{pack(x, y)}"] = tile
            if tile:
                ground.append(dict(x=x, y=y, tile_id=8 if tile == 8 else 9))
            if tile == 22:
                ore.append(dict(x=x, y=y, tile_id=22))
    tilemap = {"schema": "age.tilemap/2", "tileset": "tileset.json",
               "projection": {"layout": "square", "tile_w": 1, "tile_h": 1},
               "layers": [{"name": "ground", "pass": "ground", "order": 0, "cells": ground},
                          {"name": "ore", "pass": "ground", "order": 1, "cells": ore}]}
    return initial, tilemap


def prepare(out, data):
    initial, tilemap = compile_map(data)
    project = {
        "schema": "age.game2d/2", "title": TITLE, "tilemap": "world.tilemap.json",
        "sandbox_scripts": True, "viewport": [640, 640],
        "camera": dict(left=initial["left"], top=initial["top"],
                       width=data["size"][0], height=data["size"][1]),
        # This AGE schema requires a player. It never drives the world or camera.
        "player": {"atlas": "reef", "rect": [576, 0, 32, 32], "size": [1, 1],
                   "spawn": [0, 0], "radius": 0.25, "speed": 0, "jump_impulse": 0},
        "simulation": {"mode": "fixed_v1", "initial": initial,
                       "commands": ["inspect", "preview", "cancel", "place", "remove"]},
        "auto_scripts": {"node_scripts": [{
            "node_name": "World", "script": "world.at", "typed_ffi": True,
            "on_fixed_command": "on_fixed_command", "on_fixed_tick": "on_fixed_tick"
        }]},
    }
    out.mkdir(parents=True, exist_ok=False)
    (out / "art").mkdir()
    for asset in ("tileset.json", "art/reef.png"):
        shutil.copyfile(ROOT / "game" / asset, out / asset)
    shutil.copyfile(ROOT / "src/world.at", out / "world.at")
    for name, contents in [("project.json", project), ("world.tilemap.json", tilemap)]:
        (out / name).write_bytes((json.dumps(contents, indent=2) + "\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--map", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, required=True, help="new AGE project directory")
    args = parser.parse_args()
    prepare(args.out, json.loads(args.map.read_text(encoding="utf-8")))
    print(args.out.resolve())
