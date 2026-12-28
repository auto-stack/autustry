"""Export the self-contained Autustry client for an AGE 2D desktop player."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from client.art import skyline, terrain, wordmark, badge
from client.world import accessors, compile_worlds
from tools.catalog import export_catalog
from tools.catalog_auto import bind_script

WIDTH, HEIGHT = 960, 540


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8")


def assets(root, extra):
    pages, regions, items = [], [], []
    for key, art in (("dawn", skyline()), ("night", skyline(True)),
                     ("mesa", terrain(False)), ("delta", terrain(True)),
                     ("title", wordmark()), ("chart", badge(True)), ("sliders", badge(False)),
                     *extra.items()):
        name = key + ".png"
        art.save(root/name)
        pages.append(dict(id=key, path=name, width=art.width, height=art.height,
                          sha256=hashlib.sha256((root/name).read_bytes()).hexdigest()))
        regions.append(dict(id="art."+key, page=key, rect=[0, 0, *art.size]))
        items.append(dict(id=key, icon="art."+key, required=True))
    write(root/"source.json", dict(pages=pages, regions=regions, items=items, aliases=[]))
    return export_catalog(root/"source.json", root/"catalog.json")


def style(fill, border=None, thickness=0):
    return dict(bg_color=fill, border_color=border or fill, border_width=thickness)


DARK = [0.007, 0.014, 0.027, .985]
GOLD = [1, .46, .11, 1]
EDGE = [.09, .135, .19, 1]
BUTTON = [.021, .039, .069, 1]
HIGHLIGHT = [.068, .089, .129, 1]
THEME = dict(panel=style(DARK, EDGE, 1), button_normal=style(BUTTON, EDGE, 1),
             button_focused=style(HIGHLIGHT, GOLD, 2), button_disabled=style(DARK),
             progress_bg=style(DARK), progress_fill=GOLD, accent_color=GOLD,
             text_color=[.97, .965, .92, 1])


def control(key, xywh, kind, **opts):
    x, y, w, h = xywh
    return dict(id=key, offset=[x, y, x+w, y+h], kind=kind, **opts)


def text(key, x, y, w, label, scale=1, center=False):
    return control(key, (x, y, w, 43),
                   dict(type="label", text=label, align="center" if center else "left"),
                   font_scale=scale)


def button(key, xywh, caption, action):
    return control(key, xywh, dict(type="button", label=caption, action_id=action),
                   focus_mode="all", font_scale=1.05)


def panel(key, xywh, body, **opts):
    # Full-page backgrounds have a 2 px inset at the viewport boundary.
    return control(key, xywh, dict(type="panel", style=style([.005, .009, .018, 1])),
                   children=body, **opts)


def controls(catalog):
    regions = {r["id"]: r for r in catalog["regions"]}
    art = {item["id"]: regions[item["icon"]] for item in catalog["items"]}

    def texture(key, xywh, icon, fit="contain"):
        region = art[icon]
        x, y, w, h = xywh
        # AGE leaves 2 logical px inside each edge of a TextureRect.
        return control(key, (x-2, y-2, w+4, h+4), dict(type="texture_rect", fit=fit,
                       atlas=region["page"], rect=region["rect"]))

    full = (0, 0, WIDTH, HEIGHT)

    def sky(prefix):
        return texture(prefix+"Sky", (2, 2, WIDTH-4, HEIGHT-4), "dawn", "stretch")

    def modal(key, prefix, size, children):
        w, h = size
        body = control(prefix+"Card", ((WIDTH-w)//2, (HEIGHT-h)//2, w, h),
                       dict(type="panel"), children=children)
        return panel(key, full, [sky(prefix), body], visible=False)

    maps = modal("maps", "list", (760, 402), [
        text("mapHeading", 36, 20, 500, "Select a map", 1.52),
        text("mapIntro", 36, 62, 640, "Choose a region to inspect the terrain.", .94),
        button("pickMesa", (36, 102, 328, 224), "", "select.mesa"),
        button("pickDelta", (396, 102, 328, 224), "", "select.delta"),
        texture("mesaMap", (40, 106, 320, 176), "mesa"),
        texture("deltaMap", (400, 106, 320, 176), "delta"),
        text("mesaTitle", 40, 290, 320, "Copper Mesa", center=True),
        text("deltaTitle", 400, 290, 320, "Tidal Reach", center=True),
        button("returnList", (40, 344, 126, 40), "Back", "back"),
    ])
    detail = modal("detail", "detail", (564, 450), [
        text("place", 38, 15, 475, "", 1.55),
        text("habitat", 38, 58, 480, "", .96),
        texture("preview", (42, 98, 480, 264), "mesa"),
        button("returnDetail", (42, 382, 204, 46), "Back to maps", "back"),
        button("explore", (318, 382, 204, 46), "Explore", "explore"),
    ])
    settings = modal("settings", "settings", (496, 270), [
        text("displayTitle", 34, 23, 400, "Display settings", 1.52),
        text("skyTitle", 34, 83, 400, "Menu lighting", .93),
        button("nextSky", (38, 119, 420, 46), "<     {kv.lighting}     >", "cycle"),
        button("returnSettings", (38, 187, 135, 46), "Back", "back"),
    ])
    home = panel("home", full, [
        sky("home"),
        texture("brand", (60, 149, 282, 48), "title"),
        button("browse", (60, 239, 282, 56), "Select map", "browse"),
        texture("chartBadge", (82, 255, 24, 24), "chart"),
        button("configure", (60, 307, 282, 56), "Settings", "settings"),
        texture("displayBadge", (82, 323, 24, 24), "sliders"),
        text("controls", 56, 464, 435, "Tab   Navigate      Enter   Select      Esc   Back", .80),
    ])
    def surface(key, box, children, visible=True):
        return control(key, box, dict(type="panel", style=style([0, 0, 0, 0])),
                       children=children, visible=visible)

    def shield(key, box):
        # An ordinary non-focusable button also consumes pointer and wheel hits.
        return control(key, box, dict(type="button", label="", action_id="shield"))

    hud = surface("hud", full, [
        shield("regionBar", (16, 16, 241, 48)),
        texture("regionIcon", (30, 27, 26, 26), "chart"),
        text("regionName", 67, 24, 184, "", 1.05),
        button("exitRegion", (784, 16, 160, 48), "Back   Esc", "back"),
        shield("guide", (16, 480, 496, 44)),
        text("gesture", 32, 487, 465, "Pan  MMB      Zoom  Wheel      Inspect  Click", .83),
        surface("readout", (547, 432, 397, 92), [
            shield("infoBar", (0, 0, 397, 92)),
            text("siteName", 15, 10, 252, "", 1.15),
            text("siteInfo", 15, 50, 366, "", .88),
            button("deselect", (274, 9, 108, 36), "Clear", "clear"),
        ], visible=False),
    ], visible=False)
    root = surface("client", full, [home, maps, settings, detail, hud])
    return dict(root=root, strict_textures=True, focused_id="browse", theme=THEME,
                skin=dict(modals=["maps", "settings", "detail"]))


def build(root):
    root.mkdir(parents=True, exist_ok=False)
    extra, tiles, maps, zones = compile_worlds()
    catalog = assets(root, extra)
    project = root/"project"
    project.mkdir()
    for page in catalog["pages"]:
        shutil.copyfile(root/page["path"], project/page["path"])
    script = bind_script(catalog, HERE/"menu.at") + "\n" + accessors()
    (project/"menu.at").write_text(script, encoding="utf8")
    for key, data in maps.items():
        write(project/zones[key]["tilemap"], data)
    write(project/"tileset.json", dict(schema="age.tileset/2", tile_px=1,
          atlases=catalog["pages"], tiles=[dict(id=1, name="backdrop", solid=False,
                                                atlas="dawn", rect=[0, 0, 1, 1]), *tiles]))
    write(project/"map.tilemap.json", dict(schema="age.tilemap/2", tileset="tileset.json",
          projection=dict(layout="square", tile_w=1, tile_h=1),
          layers=[{"name":"backdrop", "pass":"ground", "order":0,
                   "cells":[dict(x=0, y=0, tile_id=1)]}]))
    write(project/"project.json", dict(schema="age.game2d/2", title="Autustry",
          viewport=[WIDTH, HEIGHT], base_viewport=[WIDTH, HEIGHT],
          stretch_mode="canvas_items", stretch_aspect="keep", tilemap="map.tilemap.json",
          camera=dict(left=0, top=0, width=16, height=9, clear_color=[0, 0, 0, 1]),
          zones=zones,
          player=dict(spawn=[20, 18], atlas="invisible", rect=[0, 0, 16, 16],
                      size=[1, 1], radius=.3, speed=0, jump_impulse=0),
          ui_tree=controls(catalog), sandbox_scripts=True,
          auto_scripts=dict(node_scripts=[dict(node_name="Client", script="menu.at",
                 on_ready="begin", on_ui_action="route", on_signal="world_changed",
                 on_tile_click="inspect")])))
    return project


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="New output directory")
    print(build(parser.parse_args().out.resolve()))
