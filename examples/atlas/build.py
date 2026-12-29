"""Prepare an AGE atlas index inspector without packaging source art."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from client.build import button, control, style, text, write
from examples.atlas.area import fields, measure, SPECS
from examples.atlas.calibration import create_targets
from tools.catalog_auto import literal

SIDE = 384
BG = [.004, .008, .016, 1]
CARD = [.010, .019, .033, 1]
LINE = [.042, .069, .105, 1]
FOCUS = [.042, .092, .135, 1]
ACCENT = [1, .49, .13, 1]
THEME = dict(panel=style(CARD), button_normal=style([.020, .037, .062, 1]),
             button_focused=style(FOCUS), button_disabled=style(CARD),
             progress_bg=style(LINE), progress_fill=ACCENT, accent_color=ACCENT,
             text_color=[.91, .94, .99, 1])


def panel(key, bounds, color, children=(), show=True):
    return control(key, bounds, dict(type="panel", style=style(color)),
                   children=list(children), visible=show)


def muted(s):
    return f"[color=#93AEC5]{s}[/color]"


def btn(key, xywh, caption, action):
    return dict(button(key, xywh, caption, action), font_scale=.86)


def interface(calibrate):
    ui = [
        panel("accent", (24, 24, 5, 52), ACCENT),
        text("title", 42, 13, 450, "Atlas inspector", 1.4),
        text("scope", 43, 49, 750, muted("The Onset    /    Player core    /    X 259-294    Y 97-118"), .84),
        btn("normal", (878, 28, 178, 46), "Main   4096", "main"),
        btn("small", (1066, 28, 190, 46), "Fallback   2048", "fallback"),
        panel("line", (24, 96, 1232, 1), LINE),
        text("listHeading", 26, 111, 330, muted("CONTENT    /    9 types"), .86),
    ]
    for i, name in enumerate(SPECS):
        y = 163 + i*52
        ui += [btn("pick"+str(i), (24, y, 296, 46), name, "pick."+name),
               panel("mark_"+name, (24, y, 5, 46), ACCENT, show=False)]
    ui += [
        panel("map", (340, 119, 474, 512), CARD, [
            text("mapTitle", 24, 7, 430, "UV calibration" if calibrate else "Page layout", 1.08),
            text("mapHint", 24, 448, 440, muted("Corner targets and region code" if calibrate else "Orange marks the selected bounds"), .84),
            text("mapCaption", 24, 475, 435, muted("Test pattern   /   no artwork" if calibrate else "Geometry only   /   no artwork"), .76),
            control("chart", (43, 55, SIDE+4, SIDE+4), dict(type="texture_rect",
                    atlas="blank", rect=[0, 0, 1, 1], fit="contain")),
            text("missing", 46, 213, 382, "Region unavailable", 1.1, True) | dict(visible=False),
        ]),
        panel("details", (834, 119, 422, 512), CARD),
        text("regionHeading", 856, 128, 380, muted("BOUND REGION"), .82),
        text("regionValue", 856, 164, 389, "{kv.region}", .9),
        panel("rule", (856, 212, 378, 1), LINE),
        btn("advance", (856, 563, 376, 48), "Next field", "next"),
        text("sourceLabel", 26, 654, 783, muted("MSAV v11    /    36 x 22 cells    /    Local read-only sample"), .83),
        btn("tryOther", (834, 652, 200, 44), "Test fallback", "backup"),
        btn("tryMiss", (1044, 652, 212, 44), "Test missing", "missing"),
    ]
    for i, (label, value) in enumerate([
            ("Profile", "{kv.pack}"), ("Field", "{kv.role}"), ("Lookup", "{kv.route}"),
            ("Page", "{kv.page}"), ("X Y W H", "{kv.rect}"), ("RGBA", "{kv.hash}"),
            ("Sample", "{kv.coord}"), ("Layer", "{kv.stats}")]):
        y = 219+i*41
        ui += [text(f"key{i}", 855, y, 102, muted(label), .8),
               text(f"val{i}", 974, y, 271, value, .83)]
    return dict(root=panel("root", (0, 0, 1280, 720), BG, ui), theme=THEME,
                focused_id="pick0", strict_textures=True, skin=dict(modals=[]))


def rectangle(page, region):
    x, y, w, h = region.rect
    return (x*SIDE//page.width, y*SIDE//page.height,
            (x+w-1)*SIDE//page.width, (y+h-1)*SIDE//page.height)


def layout(atlas, page_id):
    """A page occupancy plot made exclusively from numeric bounding boxes."""
    image = Image.new("RGB", (SIDE, SIDE), "#101a2a")
    page = atlas.pages[page_id]
    draw = ImageDraw.Draw(image)
    tones = ["#26425c", "#28546a", "#2c6277", "#447c8f"]
    for r in atlas.regions:
        if r.page == page_id:
            fill = tones[(r.rect[2] + r.rect[3] + r.rect[0]) % 4]
            draw.rectangle(rectangle(page, r), fill, outline="#142839")
    return image


def locate(atlas, bases, key):
    r = atlas.by_name[key]
    if r.page not in bases:
        bases[r.page] = layout(atlas, r.page)
    chart = bases[r.page].copy()
    x0, y0, x1, y1 = rectangle(atlas.pages[r.page], r)
    x, y = (x0+x1)//2, (y0+y1)//2
    draw = ImageDraw.Draw(chart)
    draw.line((0, y, SIDE, y), "#ed9652")
    draw.line((x, 0, x, SIDE), "#ed9652")
    draw.rectangle((x0-2, y0-2, x1+2, y1+2), outline="#071825", width=2)
    draw.rectangle((x0, y0, x1, y1), "#ffc36a")
    return chart


def textures(project, atlases, metrics):
    pages = []

    def save(key, img):
        path = project/(key+".png")
        img.save(path, compress_level=2)
        pages.append(dict(id=key, path=path.name, width=img.width, height=img.height,
                          sha256=sha256(path.read_bytes()).hexdigest()))

    save("blank", Image.new("RGBA", (1, 1)))
    if metrics["calibrate"]:
        create_targets(metrics, save)
        return pages
    for pack, atlas in atlases.items():
        bases = {}
        keys = sorted(metrics["packs"][pack]["records"])
        for start in range(0, len(keys), 16):
            name = f"{pack}{start//16}"
            sheet = Image.new("RGB", (4*SIDE, 4*SIDE))
            for i, key in enumerate(keys[start:start+16]):
                x, y = i%4*SIDE, i//4*SIDE
                sheet.paste(locate(atlas, bases, key), (x, y))
                metrics["packs"][pack]["records"][key]["chart"] = [name, x, y, SIDE, SIDE]
            save(name, sheet)
    return pages


def script(metrics, limit):
    # Only whitelisted IDs and generated numeric fields enter Auto or host commands.
    lines = [(HERE/"binding.at").read_text(encoding="utf8"), f"fn device_limit() int {{ return {limit} }}"]

    def table(fn, mapping, token=None):
        lines.append(f"fn {fn}(id str) Str {{")
        for key, value in mapping.items():
            literal(key)
            test = f'id == "{key}"' if not token else f'id.contains("{token}{key};")'
            lines.append(f'    if {test} {{ return "{value}" }}')
        lines.extend(['    return ""', '}'])

    names = {name: name for name in SPECS}
    table("selected_content", names, ";kv.selected=")
    table("clicked_content", names, "event=ui_action:pick.")
    table("selected_role", {role: role for k in SPECS for role in fields(k)}, ";kv.role=")
    table("first_role", {k: next(iter(fields(k))) for k in SPECS})
    lines.append("fn next_role(name str, role str) Str {")
    for name in SPECS:
        roles = list(fields(name))
        lines.append(f'    if name == "{name}" {{')
        for role, nxt in zip(roles, roles[1:]):
            lines.append(f'        if role == "{role}" {{ return "{nxt}" }}')
        lines.extend([f'        return "{roles[0]}"', '    }'])
    lines.extend(['    return ""', '}'])
    info = {}
    for name, item in metrics["area"]["content"].items():
        x, y = item["sample"]
        info[name] = (f"kv_set|coord|{x}, {y};kv_set|stats|{item['layer']}   /   {item['cells']} cells")
    table("sample_info", info)
    for pack, atlas in metrics["packs"].items():
        lines.append(f"fn {pack}_record(id str) AtlasRegion {{")
        for key, r in atlas["records"].items():
            literal(key)
            page = atlas["pages"][r["page"]]
            size = " x ".join(map(str, page["size"]))
            rect = "   ".join(map(str, r["rect"]))
            frame = "|".join(map(str, r["chart"]))
            lines.append(f'    if id == "{key}" {{ return AtlasRegion {{ name: "{key}", '
                         f'page: "{r["page"]+1}   /   {size}", rect: "{rect}", '
                         f'digest: "{r["pixel_sha256"][:16]}", chart: "{frame}" }} }}')
        lines.extend(["    return unbound()", "}"])
    return "\n".join(lines)+"\n"


def build(repo, compiled, out, limit, calibrate=False):
    if not 2048 <= limit <= 65536:
        raise ValueError("inspection limit must be between 2048 and 65536")
    if out.exists():
        raise FileExistsError(out)
    tables, metrics = measure(repo, compiled)
    project = out/"project"
    project.mkdir(parents=True, exist_ok=False)
    metrics["calibrate"] = calibrate
    pages = textures(project, tables, metrics)
    metrics["limit"] = limit
    write(out/"metrics.json", metrics)
    (project/"binding.at").write_bytes(script(metrics, limit).encode("utf8"))
    write(project/"tileset.json", dict(schema="age.tileset/2", tile_px=1, atlases=pages,
          tiles=[dict(id=1, name="empty", atlas="blank", rect=[0, 0, 1, 1], solid=False)]))
    write(project/"map.tilemap.json", dict(schema="age.tilemap/2", tileset="tileset.json",
          projection=dict(layout="square", tile_w=1, tile_h=1),
          layers=[{"name": "backdrop", "pass": "ground", "order": 0,
                   "cells": [dict(x=0, y=0, tile_id=1)]}]))
    write(project/"project.json", dict(schema="age.game2d/2", title="Autustry Atlas Inspector",
          viewport=[1280, 720], base_viewport=[1280, 720], stretch_mode="canvas_items",
          stretch_aspect="keep", tilemap="map.tilemap.json",
          camera=dict(left=0, top=0, width=16, height=9, clear_color=BG),
          player=dict(spawn=[20, 18], atlas="blank", rect=[0, 0, 1, 1],
                      size=[1, 1], radius=.3, speed=0, jump_impulse=0),
          ui_tree=interface(calibrate), sandbox_scripts=True,
          auto_scripts=dict(node_scripts=[dict(node_name="AtlasInspector", script="binding.at",
                 on_ready="ready", on_ui_action="navigate")])))
    return project


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--compiled", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=4096)
    parser.add_argument("--calibrate", action="store_true", help="sample synthetic UV target pages")
    args = parser.parse_args()
    try:
        print(build(args.repo.resolve(strict=True), args.compiled.resolve(strict=True),
                    args.out.resolve(), args.limit, args.calibrate))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
