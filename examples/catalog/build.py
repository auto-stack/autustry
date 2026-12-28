"""Create a self-contained AGE project with synthetic swatches and an Auto controller."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from tools.catalog import export_catalog
from tools.catalog_auto import bind_script


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")


def inputs(root, layout):
    pages, regions = [], []
    for i, (icon, colors) in enumerate([
        ("ore", [(24, 130, 210), (25, 206, 212)]),
        ("flux", [(255, 160, 60), (232, 65, 94)]),
    ]):
        page = ("first", "second")[1-i if layout == "repacked" else i]
        out = root / (page + ".png")
        image = Image.new("RGB", (4, 4), (148, 48, 184))
        x, y = (2, 2) if layout == "repacked" else (1, 1)
        vertical = layout == "vertical"
        for j, color in enumerate(colors):
            image.putpixel((x if vertical else x+j, y+j if vertical else y), color)
        image.save(out)
        pages.append(dict(id=page, path=out.name, width=4, height=4,
                          sha256=sha256(out.read_bytes()).hexdigest()))
        rect = [x, y, 1, 2] if vertical else [x, y, 2, 1]
        regions.append(dict(id="icon."+icon, page=page, rect=rect))
    if layout == "available":
        regions.append(dict(regions[1], id="icon.bonus"))
    if layout == "reordered":
        pages.reverse()
    doc = dict(pages=pages, regions=regions, items=[
        dict(id="item.ore", icon="icon.ore", required=True),
        dict(id="item.flux", icon="icon.flux", required=True),
        dict(id="item.bonus", icon="icon.bonus", required=False, fallback="item.ore"),
    ], aliases=[
        dict(id="quick", target="ingot"),
        dict(id="ingot", target="item.flux"),
    ])
    write(root/"source.json", doc)


def ui():
    controls = [
        dict(id="icon", offset=[80, 16, 240, 96],
             kind=dict(type="texture_rect", atlas="first", rect=[0, 0, 1, 1])),
        dict(id="chosen", offset=[20, 100, 300, 132],
             kind=dict(type="label", text="{kv.shown}")),
        dict(id="mode", offset=[20, 140, 308, 172],
             kind=dict(type="label", text="{kv.request}   /   {kv.route}")),
    ]
    for i, (label, key) in enumerate([("Ore", "item.ore"), ("Flux", "item.flux"),
                                      ("Shortcut", "quick"), ("Bonus", "item.bonus")]):
        x, y = 16 + (i % 2)*148, 194 + (i // 2)*56
        controls.append(dict(id="pick"+str(i), offset=[x, y, x+136, y+44],
                             focus_mode="all", kind=dict(type="button", label=label,
                                                         action_id="select."+key)))
    return dict(root=dict(id="controls", offset=[320, 0, 640, 320],
                          kind=dict(type="panel"), children=controls))


def build(root: Path, layout="normal"):
    # Keep the original inputs and compiler output outside the packaged directory.
    root.mkdir(parents=True, exist_ok=False)
    inputs(root, layout)
    catalog = export_catalog(root/"source.json", root/"catalog.json")
    runtime = root/"project"
    runtime.mkdir()
    for page in catalog["pages"]:
        shutil.copyfile(root/page["path"], runtime/page["path"])
    script = bind_script(catalog, HERE/"selection.at")
    (runtime/"selection.at").write_text(script, encoding="utf8")
    icons = {r["id"]:r for r in catalog["regions"]}
    tiles = [dict(id=i, name=name, solid=False, atlas=icons["icon."+name]["page"],
                  rect=icons["icon."+name]["rect"]) for i, name in enumerate(("ore","flux"), 1)]
    pages = catalog["pages"]
    if layout == "reordered":
        pages = list(reversed(pages))
    write(runtime/"tileset.json", {"schema":"age.tileset/2", "tile_px":2,
                                  "atlases":pages, "tiles":tiles})
    write(runtime/"map.tilemap.json", {
        "schema":"age.tilemap/2", "tileset":"tileset.json",
        "projection":{"layout":"square", "tile_w":1, "tile_h":1},
        "layers":[{"name":"test", "pass":"ground", "order":0,
                   "cells":[{"x":0, "y":0, "tile_id":1}, {"x":1, "y":0, "tile_id":2}]}]})
    write(runtime/"project.json", {
        "schema":"age.game2d/2", "title":"Autustry  /  Catalog",
        "viewport":[640,320], "base_viewport":[640,320], "tilemap":"map.tilemap.json",
        "camera":{"left":0, "top":0, "width":4, "height":2, "clear_color":[0,0,0,1]},
        "player":{"spawn":[5,4], "atlas":"first", "rect":[0,0,1,1], "size":[1,1],
                  "radius":0.3, "speed":0, "jump_impulse":0},
        "ui_tree":ui(), "initial_kv":{"shown":"none", "selected":"none"},
        "auto_scripts":{"node_scripts":[{"node_name":"Catalog", "script":"selection.at",
            "on_ready":"ready", "on_ui_action":"choose", "on_signal":"refresh"}]},
        "sandbox_scripts":True,
    })
    return runtime


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New sample directory")
    args = parser.parse_args()
    print(build(args.out))
