"""Build a browsable layered terrain AGE 2D verification project with original test textures."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from client.build import button, control, style, text, write
from examples.terrain.rules import extract_terrain
from examples.terrain.textures import pack_atlas_set

BG = [.008, .012, .020, 1]
CARD = [.012, .020, .034, .92]
LINE = [.06, .09, .14, 1]
ACCENT = [1, .56, .20, 1]
GOOD = [.38, .90, .58, 1]
THEME = dict(panel=style(CARD), button_normal=style([.024, .042, .070, 1]),
             button_focused=style([.055, .105, .160, 1]), button_disabled=style(CARD),
             progress_bg=style(LINE), progress_fill=ACCENT, accent_color=ACCENT,
             text_color=[.93, .95, .99, 1])

LAYER_ORDER = [
    ("floor", "ground", 0),
    ("edge_0", "ground", 10),
    ("edge_1", "ground", 11),
    ("edge_2", "ground", 12),
    ("vents", "ground", 20),
    ("shadows", "overlay", 30),
    ("walls", "overlay", 40),
    ("overlays", "overlay", 50),
    ("bldg_base", "canopy", 60),
    ("bldg_team", "canopy", 61),
    ("bldg_thruster1", "canopy", 62),
    ("bldg_thruster2", "canopy", 63),
]

TOGGLE_BUTTONS = [
    ("floor", "Floor"),
    ("edges", "Edges"),
    ("vents", "Vents"),
    ("shadows", "Shadows"),
    ("walls", "Walls"),
    ("overlays", "Overlays"),
    ("buildings", "Buildings"),
]


def panel(key, bounds, color, children=(), visible=True):
    return control(key, bounds, dict(type="panel", style=style(color)),
                   children=list(children), visible=visible)


def btn(key, xywh, caption, action):
    return dict(button(key, xywh, caption, action), font_scale=.78)


def interface(limit: int):
    # Clean left rail (layers + actions + pack switch) leaves top-right vent and right walls unobstructed.
    ui = [
        panel("rail", (12, 12, 152, 560), CARD, [
            panel("accent", (0, 0, 4, 560), ACCENT),
            text("hdr", 14, 10, 126, "[color=#ffbd68]LAYERS[/color]", .80),
            *[
                item
                for idx, (key, label) in enumerate(TOGGLE_BUTTONS)
                for item in (
                    btn(f"b_{key}", (12, 42 + idx * 40, 128, 32), f"   {label}", f"tog_{key}"),
                    panel(f"dot_{key}", (20, 53 + idx * 40, 9, 9), GOOD, visible=True),
                )
            ],
            btn("b_all", (12, 330, 128, 32), "All On", "all_on"),
            btn("b_fl", (12, 368, 128, 32), "Floor Only", "floor_only"),
            btn("b_rst", (12, 406, 128, 32), "Reset Core", "reset_core"),
            panel("sep", (12, 448, 128, 1), LINE),
            text("phdr", 14, 456, 126, "[color=#ffbd68]ATLAS PACK[/color]", .70),
            btn("p4096", (12, 482, 128, 32), "Main 4096", "pack_4096"),
            btn("p2048", (12, 520, 128, 32), "Fallback 2048", "pack_2048"),
        ]),
        panel("status", (12, 610, 740, 98), CARD, [
            text("st_pack", 14, 5, 712, "[color=#ffbd68]{kv.packLabel}[/color]  /  The Onset Core (X 259-294, Y 97-118)", .74),
            text("st_coord", 14, 35, 712, "{kv.coord}  /  {kv.info}", .72),
            text("st_hint", 14, 65, 712, "[color=#93aec5]Middle drag: pan  /  Wheel: zoom  /  Click: inspect  /  Esc: reset[/color]", .62),
        ]),
    ]
    return dict(root=panel("root", (0, 0, 1280, 720), [0, 0, 0, 0], ui),
                theme=THEME, focused_id="b_floor", strict_textures=True,
                skin=dict(modals=[]))


def build_tileset(project: Path, prefix: str, edge: int, tile_px: int, frame_doc: dict, max_edge_opt: bool):
    atlases, rects = pack_atlas_set(project, prefix, edge, tile_px)
    atlases.append(frame_doc)
    tiles = []
    name_to_id = {}
    for tid, name in enumerate(sorted(rects), start=1):
        atlas_id, rect = rects[name]
        doc = dict(id=tid, name=name, atlas=atlas_id, rect=rect, solid=False)
        if name.startswith("yellow-stone-vent"):
            doc["size_world"] = [3, 3]
        elif name.startswith("core-bastion"):
            # Center 4x4 sprite at AGE (277, 404) when placed at cell (276, 404) whose center is (276.5, 404.5).
            doc["size_world"] = [4, 4]
            doc["anchor"] = [0.375, 0.625]
        elif name == "shadow-tile":
            doc["anchor"] = [0.38, 0.38]
        tiles.append(doc)
        name_to_id[name] = tid
    ts_doc = dict(schema="age.tileset/2", tile_px=tile_px, atlases=atlases, tiles=tiles)
    if max_edge_opt:
        ts_doc["max_atlas_edge"] = 4096
    ts_name = f"tileset_{edge}.json"
    write(project / ts_name, ts_doc)
    return ts_name, atlases, rects, name_to_id


def build_tilemap(project: Path, map_name: str, ts_name: str, sample, name_to_id: dict[str, int]):
    layer_docs = []
    for lname, lpass, lorder in LAYER_ORDER:
        cells = [
            dict(x=item["x"], y=item["y"], tile_id=name_to_id[item["tile"]])
            for item in sample.layers[lname]
        ]
        layer_docs.append({"name": lname, "pass": lpass, "order": lorder, "visible": True, "cells": cells})
    write(project / map_name, dict(
        schema="age.tilemap/2",
        tileset=ts_name,
        projection=dict(layout="square", tile_w=1, tile_h=1),
        layers=layer_docs,
    ))


def build_script(sample, limit: int) -> str:
    # Split lookup into small per-row functions so Auto MIR ownership stays tiny.
    by_y: dict[int, list[dict]] = {}
    for cell in sample.cells.values():
        by_y.setdefault(cell["age"][1], []).append(cell)
    lines = [
        (HERE / "terrain.at").read_text(encoding="utf8"),
        f"fn device_limit() int {{ return {limit} }}",
        'fn cell_pick(coord str, info str, sx str, top str, bot str) Str {',
        '    return "kv_set|coord|" + coord + ";kv_set|info|" + info + ";remove_prop|sel_n;remove_prop|sel_e;remove_prop|sel_s;remove_prop|sel_w;spawn_prop|sel_n|frame|" + sx + "|" + top + "|1|0.08;spawn_prop|sel_s|frame|" + sx + "|" + bot + "|1|0.08"',
        "}",
    ]
    for ay in sorted(by_y):
        lines.append(f"fn row_{ay}(ctx str) Str {{")
        for c in sorted(by_y[ay], key=lambda item: item["age"][0]):
            ax = c["age"][0]
            fx, fy = c["file"]
            extra = c["overlay"] or (c["wall"] or c["block"])
            info = f"floor={c['floor_tile']} / {extra}"
            lines.append(
                f'    if ctx.contains("event=tile_click:{ax},{ay};") {{ '
                f'return cell_pick("File ({fx}, {fy})   AGE ({ax}, {ay})", "{info}", "{ax + 0.5}", "{ay}", "{ay + 1}") }}'
            )
        lines.extend(['    return ""', "}"])
    lines.append("fn lookup_cell(ctx str) Str {")
    for ay in sorted(by_y):
        lines.append(f'    if ctx.contains(",{ay};") {{ return row_{ay}(ctx) }}')
    lines.extend(['    return ""', "}", ""])
    return "\n".join(lines)


def build(repo: Path, out: Path, limit: int = 4096) -> Path:
    if out.exists():
        raise FileExistsError(out)
    msav = repo / "core/assets/maps/erekir/onset.msav"
    sample = extract_terrain(msav)
    project = out / "project"
    project.mkdir(parents=True, exist_ok=False)

    # Tiny shared frame marker image for cell inspection border and blank player placeholder.
    frame_img = Image.new("RGBA", (16, 16), (255, 212, 92, 240))
    frame_path = project / "frame.png"
    frame_img.save(frame_path, format="PNG")
    frame_doc = dict(id="frame", path=frame_path.name, width=16, height=16,
                     sha256=sha256(frame_path.read_bytes()).hexdigest())
    blank_img = Image.new("RGBA", (4, 4), (0, 0, 0, 0))
    blank_path = project / "blank.png"
    blank_img.save(blank_path, format="PNG")
    blank_doc = dict(id="blank", path=blank_path.name, width=4, height=4,
                     sha256=sha256(blank_path.read_bytes()).hexdigest())

    ts4096, atl4096, rects4096, ids4096 = build_tileset(project, "main", 4096, 128, frame_doc, max_edge_opt=True)
    ts2048, atl2048, rects2048, ids2048 = build_tileset(project, "fallback", 2048, 64, frame_doc, max_edge_opt=False)
    for ts_file in (ts4096, ts2048):
        ts_path = project / ts_file
        import json
        ts_data = json.loads(ts_path.read_bytes())
        ts_data["atlases"].append(blank_doc)
        write(ts_path, ts_data)
    build_tilemap(project, "map_4096.tilemap.json", ts4096, sample, ids4096)
    build_tilemap(project, "map_2048.tilemap.json", ts2048, sample, ids2048)

    (project / "terrain.at").write_bytes(build_script(sample, limit).encode("utf8"))

    x0, y0, x1, y1 = sample.bounds
    h = sample.map_height
    age_left = x0
    age_right = x1 + 1
    age_top = h - 1 - y1
    age_bottom = h - y0
    eye = [float(sample.eye_age[0]), float(sample.eye_age[1])]
    initial_zone = "terrain_4096" if limit >= 4096 else "terrain_2048"
    initial_map = "map_4096.tilemap.json" if limit >= 4096 else "map_2048.tilemap.json"

    write(project / "project.json", dict(
        schema="age.game2d/2",
        title="Autustry Layered Terrain",
        viewport=[1280, 720],
        base_viewport=[1280, 720],
        stretch_mode="canvas_items",
        stretch_aspect="keep",
        tilemap=initial_map,
        initial_map=initial_zone,
        zones=dict(
            terrain_4096=dict(
                tilemap="map_4096.tilemap.json",
                browse_camera=True,
                camera_bounds=[age_left, age_top, age_right, age_bottom],
                spawn=eye,
            ),
            terrain_2048=dict(
                tilemap="map_2048.tilemap.json",
                browse_camera=True,
                camera_bounds=[age_left, age_top, age_right, age_bottom],
                spawn=eye,
            ),
        ),
        camera=dict(left=eye[0] - 17.5, top=eye[1] - 9.84375, width=35.0, height=19.6875, clear_color=BG),
        player=dict(spawn=[age_left - 10, age_top - 10], atlas="blank", rect=[0, 0, 1, 1],
                    size=[1, 1], radius=.2, speed=0, jump_impulse=0),
        ui_tree=interface(limit),
        sandbox_scripts=True,
        auto_scripts=dict(node_scripts=[dict(
            node_name="TerrainCtrl",
            script="terrain.at",
            on_ready="ready",
            on_ui_action="navigate",
            on_signal="on_sig",
            on_tile_click="inspect",
        )]),
    ))

    metrics = dict(
        source_sha256=sample.source_sha256,
        oracle_sha256=sample.oracle_sha256,
        injected_limit=limit,
        initial_zone=initial_zone,
        bounds_file=list(sample.bounds),
        bounds_age=[age_left, age_top, age_right, age_bottom],
        core_file=list(sample.core_file),
        eye_age=list(sample.eye_age),
        counts=sample.counts,
        atlases=dict(main=atl4096, fallback=atl2048),
        rects=dict(main=rects4096, fallback=rects2048),
        key_cells={
            "core_ref": sample.cells[sample.core_file],
            "vent_center": sample.cells[(289, 116)],
            "vent_trigger": sample.cells[(290, 117)],
            "ore_sample": sample.cells[(290, 105)],
            "crater": sample.cells[(267, 115)],
        },
        all_cells=[sample.cells[k] for k in sorted(sample.cells)],
    )
    write(out / "metrics.json", metrics)
    return project


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=4096)
    args = parser.parse_args()
    try:
        print(build(args.repo.resolve(strict=True), args.out.resolve(), args.limit))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
