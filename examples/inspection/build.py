"""Build an independent AGE data viewer from two local, read-only MSAV audits."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from client.build import button, control, style, text, write
from tools.msav_inspect import inspect_map
from tools.sprite_audit import audit_sprites, KINDS

SOURCES = {"onset": "The Onset", "aegis": "Aegis"}
TABS = {"layers": "Layers", "file": "Regions", "art": "Sprites"}
BASE = [0.005, .009, .016, 1]
CARD = [.015, .025, .041, 1]
TRACK = [.042, .065, .090, 1]
AMBER = [.99, .44, .095, 1]
MINT = [.085, .73, .58, 1]
BLUE = [.19, .41, .86, 1]
THEME = dict(panel=style(CARD), button_normal=style(TRACK),
             button_focused=style([.073, .11, .147, 1]), button_disabled=style(CARD),
             accent_color=AMBER, text_color=[.91, .94, .97, 1],
             progress_bg=style(TRACK), progress_fill=AMBER)


def measure(repo, key):
    path = repo / "core" / "assets" / "maps" / "erekir" / f"{key}.msav"
    stats = inspect_map(path)
    if stats["name"] != SOURCES[key]:
        raise ValueError(f"unexpected metadata name in {path.name}")
    counts = stats.pop("counts")
    sprites = audit_sprites(repo, counts)
    summary = sprites["summary"]
    if sum(summary[k] for k in KINDS) != summary["names"]:
        raise ValueError("sprite classification totals disagree")
    if any(sum(row.values()) != stats["cells"] for row in counts.values()):
        raise ValueError("layer totals disagree")
    # Only a short ranked list and scalar totals enter the UI. Never turn
    # arbitrary metadata, map text or content identifiers into Auto source.
    ranked = sorted(counts["floor"].items(), key=lambda pair: (-pair[1], pair[0]))[:5]
    if not all(re.fullmatch(r"[a-zA-Z0-9_-]{1,24}", name) for name, _ in ranked):
        raise ValueError("unsafe or oversized floor label")
    stats.update(floors=ranked, names=summary, atlas=sprites["atlas_present"],
                 fallback=sprites["fallback_present"], pngs=sprites["png_count"],
                 distinct={k: len(row) for k, row in counts.items()},
                 nonempty={k: stats["cells"] - row.get("air", 0) for k, row in counts.items()})
    return stats


def accessors(samples):
    table = ["fn summary_values(sample str) Str {"]
    for key, item in samples.items():
        if key not in SOURCES:
            raise ValueError("unrecognized sample")
        fields = dict(title=SOURCES[key], size=f"{item['width']} x {item['height']}",
                      cells=f"{item['cells']:,}", used=str(item["names"]["names"]),
                      packed=f"{item['compressed_bytes']:,} B")
        if any(not re.fullmatch(r"[a-zA-Z0-9 ,]{1,24}", s) for s in fields.values()):
            raise ValueError("invalid summary string")
        commands = ";".join(f"kv_set|{k}|{v}" for k, v in fields.items())
        table.append(f'    if sample == "{key}" {{ return "{commands}" }}')
    table.extend(['    return ""', '}', ''])
    return "\n".join(table)


def muted(label):
    return f"[color=#9CB3CA]{label}[/color]"


def tab_button(name, bounds, title, action):
    return dict(button(name, bounds, title, action), font_scale=.88)


def box(key, xywh, color, children=(), show=True):
    return control(key, xywh, dict(type="panel", style=style(color)),
                   children=list(children), visible=show)


def breakdown(key, tab, item):
    prefix = key + "_" + tab
    colors = [AMBER, MINT, BLUE, [.62, .38, .87, 1], [.88, .28, .31, 1], [.50, .61, .72, 1]]
    if tab == "layers":
        title, unit = "Top floor types", "cells"
        entries = item["floors"]
        meta = [("Floor types", item["distinct"]["floor"]),
                ("Overlay cells", item["nonempty"]["overlay"]),
                ("Non-air cells", item["nonempty"]["block"]),
                ("Building cells", item["building_cells"]),
                ("Building centers", item["building_centers"])]
        aside = "Stored layers"
        note = "Building cells include footprints. Each center counts once."
    elif tab == "file":
        title, unit = "Region payloads", "bytes"
        entries = list(item["regions"].items())
        meta = [("File version", item["version"]), ("Inflated bytes", item["inflated_bytes"]),
                ("Block names", item["content_count"]), ("Patches", item["patch_count"]),
                ("Framing bytes", item["inflated_bytes"] - sum(item["regions"].values()))]
        aside = "MSAV envelope"
        note = "Regions follow the v11 stream order. Sizes exclude the four-byte length fields."
    else:
        title, unit = "Raw sprite candidates", "names"
        labels = ("Exact stem", "Numbered variants", "Partial series", "No candidate", "Ambiguous", "Excluded")
        entries = [(label, item["names"][kind]) for label, kind in zip(labels, KINDS, strict=True)]
        def status(flag):
            return "Present" if flag else "Absent"

        meta = [("Raw PNG files", item["pngs"]), ("Used names", item["names"]["names"]),
                ("Main atlas", status(item["atlas"])), ("Fallback atlas", status(item["fallback"])),
                ("UV binding", "Unverified")]
        aside = "Local source tree"
        note = "A name match is a candidate only. The engine may use packed, derived or composite regions."

    bars = [text(prefix+"Title", 20, 11, 408, title, 1.02),
            text(prefix+"Unit", 475, 11, 88, muted(unit), .78, True),
            box(prefix+"Line", (20, 57, 526, 1), TRACK)]
    step = 238 // len(entries)
    ceiling = max(1, max(value for _, value in entries))
    for i, (label, value) in enumerate(entries):
        name = f"{prefix}Bar{i}"
        y = 61 + i * step + (step - 43) // 2
        bars.append(text(name+"Key", 20, y, 206, label, .81))
        bars.append(box(name+"Rail", (230, y+8, 214, 9), TRACK))
        if value:
            width = max(1, round(214 * value / ceiling))
            bars.append(box(name, (230, y+8, width, 9), colors[i % len(colors)]))
        bars.append(text(name+"Value", 454, y, 100, f"{value:,}", .83, True))
    details = [text(prefix+"Side", 20, 11, 278, aside, 1.02)]
    for i, (label, value) in enumerate(meta):
        name = f"{prefix}Stat{i}"
        y = 57 + i * 47
        details.extend([box(name+"Line", (20, y, 282, 1), TRACK),
                        text(name+"Key", 20, y+7, 174, muted(label), .80),
                        text(name+"Value", 188, y+7, 122,
                             f"{value:,}" if isinstance(value, int) else value, .82, True)])
    return box(prefix, (0, 0, 960, 540), [0, 0, 0, 0], [
        box(prefix+"Chart", (26, 177, 566, 303), CARD, bars),
        box(prefix+"Info", (608, 177, 326, 303), CARD, details),
        box(prefix+"Hint", (26, 496, 5, 12), MINT),
        text(prefix+"Note", 43, 488, 887, muted(note), .765),
    ], show=False)


def interface(samples):
    rows = [box("topLine", (0, 0, 960, 3), AMBER),
            box("brandBar", (27, 20, 4, 16), MINT),
            text("eyebrow", 39, 14, 485, muted("AUTUSTRY   /   MSAV INSPECTOR"), .77),
            text("heading", 25, 59, 343, "{kv.title}", 1.73)]
    for i, (name, label) in enumerate(SOURCES.items()):
        x = 628 + 156 * i
        rows += [tab_button(name, (x, 9, 150, 36), label, "sample_"+name),
                 box("mark_"+name, (x, 43, 150, 3), AMBER, show=False)]
    for i, (name, label) in enumerate([("size", "Grid"), ("cells", "Cells"),
                                       ("used", "Used names"), ("packed", "Source file")]):
        x = 350 + 146 * i
        rows += [box(name+"Rule", (x, 67, 1, 43), TRACK),
                 text(name+"Label", x+10, 58, 130, muted(label), .73),
                 text(name+"Data", x+10, 81, 136, "{kv."+name+"}", .91)]
    for i, (name, label) in enumerate(TABS.items()):
        x = 26 + i * 160
        rows += [tab_button(name, (x, 125, 152, 38), label, "tab_"+name),
                 box("mark_"+name, (x, 160, 152, 3), MINT, show=False)]
    rows.append(text("scope", 674, 131, 270, muted("Erekir   /   Read-only"), .8, True))
    for key, item in samples.items():
        rows += [breakdown(key, tab, item) for tab in TABS]
    return dict(root=box("root", (0, 0, 960, 540), BASE, rows),
                strict_textures=True, focused_id="onset", theme=THEME, skin=dict(modals=[]))


def build(repo, root):
    samples = {key: measure(repo, key) for key in SOURCES}
    ui = interface(samples)
    script = (HERE/"viewer.at").read_text(encoding="utf8") + "\n" + accessors(samples)
    root.mkdir(parents=True, exist_ok=False)
    project = root/"project"
    project.mkdir()
    write(root/"metrics.json", samples)
    # The current AGE desktop host needs a valid scene even for a UI-only
    # tool. A transparent sentinel is the only texture in the output.
    png = project/"blank.png"
    Image.new("RGBA", (1, 1)).save(png)
    page = dict(id="blank", path=png.name, width=1, height=1, sha256=sha256(png.read_bytes()).hexdigest())
    write(project/"tileset.json", dict(schema="age.tileset/2", tile_px=1, atlases=[page],
          tiles=[dict(id=1, name="empty", atlas="blank", rect=[0, 0, 1, 1], solid=False)]))
    write(project/"map.tilemap.json", dict(schema="age.tilemap/2", tileset="tileset.json",
          projection=dict(layout="square", tile_w=1, tile_h=1),
          layers=[{"name": "backdrop", "pass": "ground", "order": 0,
                   "cells": [dict(x=0, y=0, tile_id=1)]}]))
    (project/"viewer.at").write_bytes(script.encode("utf8"))
    write(project/"project.json", dict(schema="age.game2d/2", title="Autustry Inspection",
          viewport=[960, 540], base_viewport=[960, 540], stretch_mode="canvas_items",
          stretch_aspect="keep", tilemap="map.tilemap.json",
          camera=dict(left=0, top=0, width=16, height=9, clear_color=BASE),
          player=dict(spawn=[20, 18], atlas="blank", rect=[0, 0, 1, 1],
                      size=[1, 1], radius=.3, speed=0, jump_impulse=0),
          ui_tree=ui, sandbox_scripts=True,
          auto_scripts=dict(node_scripts=[dict(node_name="Inspector", script="viewer.at",
                                              on_ready="ready", on_ui_action="navigate")])))
    return project


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(build(args.repo.resolve(strict=True), args.out.resolve()))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
