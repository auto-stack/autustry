"""Prepare a read-only AGE survey of a local v11 file."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from client.build import THEME, GOLD, button, control, style, text, write
from examples.survey.chart import focus, render, SCALE, SPAN
from tools.msav_inspect import load_grid

CARD = [.006, .012, .024, .965]
CLEAR = [0, 0, 0, 0]
WINDOW = (0, 0, 1280, 720)


def panel(key, bounds, color, children=(), visible=True):
    return control(key, bounds, dict(type="panel", style=style(color)),
                   children=list(children), visible=visible)


def interface(title, grid):
    w, h = grid.width, grid.height
    total = grid.summary["building_centers"]
    overlays = w*h - grid.overlay.count(grid.names.index("air"))
    size = f"{w} x {h}"
    table = [
        text("series", 572, 4, 304, "[color=#ffbd68]MSAV    /    TERRAIN SURVEY[/color]", .8),
        text("name", 572, 47, 306, title, 1.45),
        text("size", 572, 87, 302, f"{size}    /    {w*h:,} cells", .95),
        text("nCenters", 572, 143, 306, f"{total:,}  building centers"),
        text("nOverlays", 572, 178, 306, f"{overlays:,}  overlay cells"),
        panel("rule", (572, 238, 287, 1), [.10, .15, .20, 1]),
        button("close", (572, 477, 287, 48), "Return to map", "close"),
        control("mapImage", (14, 14, 516, 516), dict(type="texture_rect", fit="contain",
                atlas="overview_image", rect=[0, 0, w, h])),
    ]
    for i, (color, description) in enumerate([
            ("ffca58", "Core"), ("40e4d6", "Duct or conduit"), ("fff1cf", "Other building"),
            ("c6abff", "Other overlay"), ("98f384", "Wall beryllium")]):
        table.append(text("key"+str(i), 572, 254+37*i, 298,
                          f"[color=#{color}]++[/color]    {description}", .95))
    children = [
        panel("heading", (22, 20, 346, 84), CARD, [
            panel("stripe", (0, 0, 4, 84), GOLD),
            text("title", 19, 5, 314, title, 1.2),
            text("mode", 19, 39, 318, f"[color=#afc4d7]MSAV   /   {size}   /   READ ONLY[/color]", .75),
        ]),
        button("overview", (1088, 20, 170, 48), "Overview", "overview"),
        panel("help", (22, 653, 632, 46), CARD, [
            text("keys", 16, 6, 604, "Wheel  Zoom    /    Middle drag  Pan    /    Click  Inspect", .84),
        ]),
        panel("details", (22, 596, 632, 50), CARD, [
            text("stats", 16, 8, 604, "", .85),
        ], False),
        panel("sheet", WINDOW, [.002, .005, .012, .83], [
            panel("guide", (198, 88, 884, 544), CARD, table),
        ], False),
    ]
    return dict(root=panel("root", WINDOW, CLEAR, children), strict_textures=True,
                focused_id="overview", theme=THEME, skin=dict(modals=["sheet"]))


def script(sectors):
    # Only numeric counts, coordinates and computed sector names enter Auto.
    code = [(HERE/"survey.at").read_text(encoding="utf8"), "fn lookup(ctx str) Str {"]
    for (x, y), info in sectors.items():
        label = info["label"]
        left, right = info["x"][0], info["x"][1]+1
        top = y*SPAN
        bottom = top+info["y"][1]-info["y"][0]+1
        cx, cy = (left+right)/2, (top+bottom)/2
        # SpawnProp samples the first 16x16. Four narrow quads keep borders thin.
        edges = (f";spawn_prop|north|frame|{cx}|{top}|{right-left}|0.25"
                 f";spawn_prop|east|frame|{right}|{cy}|0.25|{bottom-top}"
                 f";spawn_prop|south|frame|{cx}|{bottom}|{right-left}|0.25"
                 f";spawn_prop|west|frame|{left}|{cy}|0.25|{bottom-top}")
        data = (f"{label}    X {info['x'][0]}-{info['x'][1]}    Y {info['y'][0]}-{info['y'][1]}"
                f"    {info['centers']} centers    {info['overlays']} overlays")
        code.append(f'    if ctx.contains("event=tile_click:{x},{y};") {{ '
                    f'return select_sector("{label}", "{data}", "{edges}") }}')
    return "\n".join([*code, '    return ""', "}", ""])


def export_tiles(project, chart, overview, sectors):
    atlases, tiles, cells = [], [], []

    def save(key, image):
        path = project/(key+".png")
        image.save(path, compress_level=2)
        atlases.append(dict(id=key, path=path.name, width=image.width, height=image.height,
                            sha256=sha256(path.read_bytes()).hexdigest()))

    save("blank", Image.new("RGBA", (1, 1)))
    save("overview_image", overview)
    save("frame", Image.new("RGBA", (16, 16), "#ffcf6ade"))
    side = SPAN*SCALE
    # Each square chart patch spans 64 world units. Pad partial outer tiles only.
    for y in range(0, chart.height, side*4):
        for x in range(0, chart.width, side*4):
            name = f"page{x//(4*side)}_{y//(4*side)}"
            save(name, chart.crop((x, y, x+4*side, y+4*side)))
    for ident, (x, y) in enumerate(sectors, start=1):
        tiles.append(dict(id=ident, name=f"patch{ident}", atlas=f"page{x//4}_{y//4}",
                          rect=[x%4*side, y%4*side, side, side], solid=False))
        cells.append(dict(x=x, y=y, tile_id=ident))
    write(project/"tileset.json", dict(schema="age.tileset/2", tile_px=1, atlases=atlases, tiles=tiles))
    write(project/"map.tilemap.json", dict(schema="age.tilemap/2", tileset="tileset.json",
          projection=dict(layout="square", tile_w=SPAN, tile_h=SPAN),
          layers=[{"name": "survey", "pass": "ground", "order": 0, "cells": cells}]))


def build(path, out, *, team=1, wide=False):
    grid = load_grid(path)
    w, h = grid.width, grid.height
    if max(w, h) > 512 or "air" not in grid.names:
        raise ValueError("survey requires axes <= 512 and an air entry")
    title = grid.name if re.fullmatch(r"[A-Za-z0-9 -]{1,20}", grid.name) else "MSAV survey"
    eye, anchor = focus(grid, team)
    width = 160 if wide else 40
    out.mkdir(parents=True, exist_ok=False)
    project = out/"project"
    project.mkdir()
    chart, overview, sectors = render(grid)
    write(out/"metrics.json", dict(sha256=grid.source_sha256,
          width=w, height=h, team=team, core=anchor, eye=eye, sectors=list(sectors.values())))
    export_tiles(project, chart, overview, sectors)
    (project/"survey.at").write_bytes(script(sectors).encode("utf8"))
    world = "map.tilemap.json"
    write(project/"project.json", dict(schema="age.game2d/2", title="Autustry Survey - "+title,
          viewport=[1280, 720], base_viewport=[1280, 720], stretch_mode="canvas_items",
          stretch_aspect="keep", tilemap=world, initial_map="survey",
          zones=dict(survey=dict(tilemap=world, browse_camera=True, camera_bounds=[0, 0, w, h], spawn=eye)),
          camera=dict(left=0, top=0, width=width, height=width*9/16, clear_color=CARD),
          player=dict(spawn=eye, atlas="blank", rect=[0, 0, 1, 1], size=[1, 1],
                      radius=.3, speed=0, jump_impulse=0),
          ui_tree=interface(title, grid), sandbox_scripts=True,
          auto_scripts=dict(node_scripts=[dict(node_name="Survey", script="survey.at",
                 on_ready="ready", on_ui_action="navigate", on_tile_click="inspect")])))
    return project


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--map", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--team", type=int, default=1, help="inspection team ID (default 1)")
    parser.add_argument("--wide", action="store_true", help="show 160 cells across instead of 40")
    args = parser.parse_args()
    try:
        print(build(args.map.resolve(strict=True), args.out.resolve(), team=args.team, wide=args.wide))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
