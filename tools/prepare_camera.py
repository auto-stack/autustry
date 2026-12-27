"""Prepare an opt-in AGE camera scene without changing the PLAN-002 probe."""
import argparse
import json
from pathlib import Path

from prepare_world import SOURCE, prepare

# One cell per character. Water has no buildable ground, # is reef and + is ore.
# The central platform has a clear east-west path for the desktop drag check.
ISLAND = (
    "~~~~~~...~~~~~~~....",
    "~~~~......~~~~.....~",
    "~~~..##....~~...++..",
    "~~...###.......++...",
    "~.....#.........+..~",
    "~..++..............~",
    "...+++...........~~~",
    "....+...........~~~~",
    ".............#....~~",
    ".............##....~",
    "~.................~~",
    "~~................~~",
    "~~~..##............~",
    "~~...#.....++.......",
    "~~........+++....##.",
    "~~..........+....#..",
    "~~~.................",
    "~~~~..~~.....~~....~",
    "~~~~~~~.....~~~~..~~",
    "~~~~~~~...~~~~~~~~~~",
)


def create(out):
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    left, top = data["origin"]
    width, height = data["size"]
    if len(ISLAND) != height or any(len(row) != width or set(row) - set("~.#+") for row in ISLAND):
        raise ValueError("camera terrain does not fit the world")
    for key, symbol in [("holes", "~"), ("rocks", "#"), ("ore", "+")]:
        data[key] = [[left + x, top + y] for y, row in enumerate(ISLAND)
                     for x, tile in enumerate(row) if tile == symbol]
    data["funds"] = 100
    prepare(out, data)
    project = json.loads((out / "project.json").read_text(encoding="utf-8"))
    project.update(title="Autustry / Breakwater", camera=dict(
        left=0, top=0, width=16, height=16, clear_color=[0.01, 0.05, 0.075, 1]))
    project["simulation"].update(
        keys={"key_r": "reset_session"},
        world_input=dict(
            bounds=[left, top, left + width, top + height], footprint=data["facility"]["size"],
            min_zoom=0.8, max_zoom=4, command="place",
            display=dict(owner_prefix="owner/", atlas="reef", built_rect=[416, 0, 32, 32],
                         preview_rect=[416, 0, 32, 32])))
    tilemap = json.loads((out / "world.tilemap.json").read_text(encoding="utf-8"))
    # Decorative water sits below the ground and never enters the simulation.
    water = [dict(x=x, y=y, tile_id=1 + ((x * 7 + y * 19 + x * y) % 4))
             for x, y in data["holes"]]
    tilemap["layers"].insert(0, dict(name="water", order=-1, cells=water, **{"pass": "ground"}))
    for file, value in [("project.json", project), ("world.tilemap.json", tilemap)]:
        (out / file).write_bytes((json.dumps(value, indent=2) + "\n").encode())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", required=True, type=Path, help="new project directory")
    args = cli.parse_args()
    create(args.out)
    print(args.out.resolve())
