"""Build a browsable layered terrain AGE 2D project using real Mindustry GPL-3.0 assets or synthetic textures."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
DEFAULT_ASSETS = REPO_ROOT / "assets"
sys.path.insert(0, str(REPO_ROOT))
from client.build import button, control, style, text, write
from examples.terrain.rules import WALL_VARIANTS, extract_terrain
from examples.terrain.textures import pack_atlas_set
from tools.aatls import load_atlas
from tools.msav_inspect import load_grid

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

SINGLE_REGIONS = [
    "rhyolite1", "rhyolite2", "rhyolite3",
    "rough-rhyolite1", "rough-rhyolite2", "rough-rhyolite3",
    "rhyolite-crater1", "rhyolite-crater2", "rhyolite-crater3",
    "yellow-stone1", "yellow-stone2", "yellow-stone3",
    "yellow-stone-wall1", "yellow-stone-wall2",
    "rhyolite-wall1", "rhyolite-wall2",
    "ore-wall-beryllium1", "ore-wall-beryllium2", "ore-wall-beryllium3",
]
EDGE_GROUPS = ["rhyolite", "rough-rhyolite", "yellow-stone"]
LARGE_WALLS = ["yellow-stone-wall", "rhyolite-wall"]
VENT_REGIONS = ["yellow-stone-vent1", "yellow-stone-vent2"]
CORE_REGIONS = ["core-bastion", "core-bastion-team-sharded"]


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
        panel("status", (12, 610, 880, 98), CARD, [
            text("st_pack", 14, 5, 852, "[color=#ffbd68]{kv.packLabel}[/color]  /  The Onset Core (X 259-294, Y 97-118)", .74),
            text("st_coord", 14, 35, 852, "{kv.coord}  /  {kv.info}", .72),
            text("st_hint", 14, 65, 852, "[color=#93aec5]Middle drag: pan  /  Wheel: zoom  /  Click: inspect  /  Esc: reset[/color]", .62),
        ]),
    ]
    return dict(root=panel("root", (0, 0, 1280, 720), [0, 0, 0, 0], ui),
                theme=THEME, focused_id="b_floor", strict_textures=True,
                skin=dict(modals=[]))


def build_shadow_map(msav: Path, sample, project: Path) -> tuple[dict, int, int]:
    """Generate bilinearly filtered shadow map matching Mindustry BlockRenderer.drawShadows."""
    grid = load_grid(msav)
    x0, y0, x1, y1 = sample.bounds
    win_w = x1 - x0 + 1
    win_h = y1 - y0 + 1
    shadow_alpha = round(0.71 * 255)

    mask = Image.new("L", (win_w + 2, win_h + 2), 0)
    for r in range(win_h + 2):
        # AGE Y goes down, so row 0 corresponds to file y = y1 + 1 (north).
        fy = (y1 + 1) - r
        for c in range(win_w + 2):
            fx = (x0 - 1) + c
            if 0 <= fx < grid.width and 0 <= fy < grid.height:
                bl = grid.names[grid.block[fy * grid.width + fx]]
                if bl in WALL_VARIANTS or bl == "core-bastion":
                    mask.putpixel((c, r), shadow_alpha)

    scaled = mask.resize(((win_w + 2) * 32, (win_h + 2) * 32), Image.Resampling.BILINEAR)
    alpha = scaled.crop((32, 32, (win_w + 1) * 32, (win_h + 1) * 32))
    out_img = Image.new("RGBA", alpha.size, (0, 0, 0, 0))
    out_img.putalpha(alpha)
    out_path = project / "shadow_map.png"
    out_img.save(out_path, format="PNG")
    doc = dict(
        id="shadow_map",
        path=out_path.name,
        width=alpha.width,
        height=alpha.height,
        sha256=sha256(out_path.read_bytes()).hexdigest(),
    )
    return doc, win_w, win_h


def build_synthetic_tileset(project: Path, prefix: str, edge: int, tile_px: int,
                            frame_doc: dict, blank_doc: dict, max_edge_opt: bool):
    atlases, rects = pack_atlas_set(project, prefix, edge, tile_px)
    atlases.extend([frame_doc, blank_doc])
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
    return ts_name, atlases, rects, name_to_id, {}


def build_mindustry_tileset(project: Path, sprites_dir: Path, prefix: str, edge: int,
                            frame_doc: dict, blank_doc: dict, shadow_doc: dict,
                            win_w: int, win_h: int, max_edge_opt: bool):
    aatls_path = sprites_dir / "sprites.aatls"
    atlas = load_atlas(aatls_path)
    tile_px = 32

    def need(name: str):
        reg = atlas.by_name.get(name)
        if reg is None:
            raise ValueError(f"missing AATLS region {name!r} in {aatls_path}")
        return reg

    # Collect required entries: (tile_name, page_index, rect, extra_fields)
    entries = []
    used_pages: set[int] = set()

    for name in SINGLE_REGIONS:
        reg = need(name)
        if reg.rect[2:] != (32, 32):
            raise ValueError(f"{name}: expected 32x32, got {reg.rect}")
        used_pages.add(reg.page)
        entries.append((name, reg.page, list(reg.rect), {}))

    for group in EDGE_GROUPS:
        reg = need(f"{group}-edge")
        rx, ry, rw, rh = reg.rect
        if (rw, rh) != (96, 96):
            raise ValueError(f"{group}-edge: expected 96x96, got {reg.rect}")
        used_pages.add(reg.page)
        for col in range(3):
            for row in range(3):
                sub = [rx + col * 32, ry + row * 32, 32, 32]
                entries.append((f"{group}-edge-{col}-{row}", reg.page, sub, {}))

    for wall in LARGE_WALLS:
        reg = need(f"{wall}-large")
        rx, ry, rw, rh = reg.rect
        if (rw, rh) != (64, 64):
            raise ValueError(f"{wall}-large: expected 64x64, got {reg.rect}")
        used_pages.add(reg.page)
        for qx in range(2):
            for qy in range(2):
                sub = [rx + qx * 32, ry + qy * 32, 32, 32]
                entries.append((f"{wall}-large-{qx}-{qy}", reg.page, sub, {}))

    for name in VENT_REGIONS:
        reg = need(name)
        if reg.rect[2:] != (96, 96):
            raise ValueError(f"{name}: expected 96x96, got {reg.rect}")
        used_pages.add(reg.page)
        entries.append((name, reg.page, list(reg.rect), {"size_world": [3, 3]}))

    for name in CORE_REGIONS:
        reg = need(name)
        if reg.rect[2:] != (128, 128):
            raise ValueError(f"{name}: expected 128x128, got {reg.rect}")
        used_pages.add(reg.page)
        entries.append((name, reg.page, list(reg.rect),
                        {"size_world": [4, 4], "anchor": [0.375, 0.625]}))

    atlases = []
    page_ids: dict[int, str] = {}
    for p_idx in sorted(used_pages):
        page = atlas.pages[p_idx]
        src_png = sprites_dir / page.name
        dst_name = f"{prefix}_{page.name}"
        dst_png = project / dst_name
        shutil.copy2(src_png, dst_png)
        digest = sha256(dst_png.read_bytes()).hexdigest()
        if digest != page.sha256:
            raise ValueError(f"copied page {dst_name} sha mismatch: {digest} != {page.sha256}")
        atlas_id = f"{prefix}_{Path(page.name).stem}"
        page_ids[p_idx] = atlas_id
        atlases.append(dict(
            id=atlas_id,
            path=dst_name,
            width=page.width,
            height=page.height,
            sha256=digest,
        ))
    atlases.extend([shadow_doc, frame_doc, blank_doc])

    tiles = []
    rects: dict[str, list] = {}
    name_to_id: dict[str, int] = {}
    for tid, (name, p_idx, rect, extra) in enumerate(sorted(entries, key=lambda e: e[0]), start=1):
        atlas_id = page_ids[p_idx]
        doc = dict(id=tid, name=name, atlas=atlas_id, rect=rect, solid=False, **extra)
        tiles.append(doc)
        rects[name] = [atlas_id, rect]
        name_to_id[name] = tid

    # Single bilinearly filtered shadow map covering the 36x22 terrain window.
    sh_tid = len(tiles) + 1
    sh_rect = [0, 0, shadow_doc["width"], shadow_doc["height"]]
    tiles.append(dict(
        id=sh_tid,
        name="shadow-map",
        atlas=shadow_doc["id"],
        rect=sh_rect,
        solid=False,
        size_world=[win_w, win_h],
        anchor=[0.5 / win_w, 0.5 / win_h],
    ))
    rects["shadow-map"] = [shadow_doc["id"], sh_rect]
    name_to_id["shadow-map"] = sh_tid

    ts_doc = dict(schema="age.tileset/2", tile_px=tile_px, atlases=atlases, tiles=tiles)
    if max_edge_opt:
        ts_doc["max_atlas_edge"] = 4096
    ts_name = f"tileset_{edge}.json"
    write(project / ts_name, ts_doc)
    meta = dict(
        aatls_sha256=atlas.sha256,
        page_count_full=len(atlas.pages),
        region_count_full=len(atlas.regions),
        used_pages=[atlas.pages[i].name for i in sorted(used_pages)],
    )
    return ts_name, atlases, rects, name_to_id, meta


def build_tilemap(project: Path, map_name: str, ts_name: str, sample, name_to_id: dict[str, int],
                  mode: str, age_left: int, age_top: int):
    layer_docs = []
    for lname, lpass, lorder in LAYER_ORDER:
        if mode == "mindustry" and lname == "shadows":
            cells = [dict(x=age_left, y=age_top, tile_id=name_to_id["shadow-map"])]
        elif mode == "mindustry" and lname in ("bldg_thruster1", "bldg_thruster2"):
            # Settled CoreBuild.draw() does not draw landing thrusters (thrusterTime == 0).
            cells = []
        else:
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


def build_script(sample, limit: int, mode: str) -> str:
    # Split lookup into small per-row functions so Auto MIR ownership stays tiny.
    by_y: dict[int, list[dict]] = {}
    for cell in sample.cells.values():
        by_y.setdefault(cell["age"][1], []).append(cell)
    if mode == "mindustry":
        main_label = "Mindustry Main 4096 (sprites.aatls)"
        fb_label = "Mindustry Fallback 2048 (fallback/sprites.aatls)"
    else:
        main_label = "Main 4096 (2x 4096)"
        fb_label = "Fallback 2048 (2x 2048)"
    lines = [
        (HERE / "terrain.at").read_text(encoding="utf8"),
        f"fn device_limit() int {{ return {limit} }}",
        'fn pack_label_for(pack str) Str {',
        f'    if pack == "main" {{ return "{main_label}" }}',
        f'    return "{fb_label}"',
        '}',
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


def build(assets_root: Path, out: Path, limit: int = 4096, mode: str = "mindustry") -> Path:
    if out.exists():
        raise FileExistsError(out)
    msav = assets_root / "maps/erekir/onset.msav"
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

    x0, y0, x1, y1 = sample.bounds
    h = sample.map_height
    age_left = x0
    age_right = x1 + 1
    age_top = h - 1 - y1
    age_bottom = h - y0

    if mode == "mindustry":
        shadow_doc, win_w, win_h = build_shadow_map(msav, sample, project)
        ts4096, atl4096, rects4096, ids4096, meta4 = build_mindustry_tileset(
            project, assets_root / "sprites", "main", 4096,
            frame_doc, blank_doc, shadow_doc, win_w, win_h, max_edge_opt=True,
        )
        ts2048, atl2048, rects2048, ids2048, meta2 = build_mindustry_tileset(
            project, assets_root / "sprites/fallback", "fallback", 2048,
            frame_doc, blank_doc, shadow_doc, win_w, win_h, max_edge_opt=False,
        )
    else:
        ts4096, atl4096, rects4096, ids4096, meta4 = build_synthetic_tileset(
            project, "main", 4096, 128, frame_doc, blank_doc, max_edge_opt=True,
        )
        ts2048, atl2048, rects2048, ids2048, meta2 = build_synthetic_tileset(
            project, "fallback", 2048, 64, frame_doc, blank_doc, max_edge_opt=False,
        )

    build_tilemap(project, "map_4096.tilemap.json", ts4096, sample, ids4096, mode, age_left, age_top)
    build_tilemap(project, "map_2048.tilemap.json", ts2048, sample, ids2048, mode, age_left, age_top)

    (project / "terrain.at").write_bytes(build_script(sample, limit, mode).encode("utf8"))

    eye = [float(sample.eye_age[0]), float(sample.eye_age[1])]
    initial_zone = "terrain_4096" if limit >= 4096 else "terrain_2048"
    initial_map = "map_4096.tilemap.json" if limit >= 4096 else "map_2048.tilemap.json"

    write(project / "project.json", dict(
        schema="age.game2d/2",
        title="Autustry Layered Terrain (Mindustry)" if mode == "mindustry" else "Autustry Layered Terrain",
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
        mode=mode,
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
    if mode == "mindustry":
        metrics["atlas_aatls_sha256"] = dict(main=meta4["aatls_sha256"], fallback=meta2["aatls_sha256"])
        metrics["page_count_full"] = dict(main=meta4["page_count_full"], fallback=meta2["page_count_full"])
        metrics["region_count_full"] = dict(main=meta4["region_count_full"], fallback=meta2["region_count_full"])
        metrics["used_pages"] = dict(main=meta4["used_pages"], fallback=meta2["used_pages"])
    write(out / "metrics.json", metrics)
    return project


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=None,
                        help="Optional Mindustry repo root (reads <repo>/core/assets when --assets is omitted)")
    parser.add_argument("--assets", type=Path, default=None,
                        help="Assets root containing sprites/ and maps/erekir/onset.msav (default: repo assets/)")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=4096)
    parser.add_argument("--mode", choices=["mindustry", "synthetic"], default="mindustry")
    args = parser.parse_args()
    if args.assets is not None:
        assets_root = args.assets.resolve(strict=True)
    elif args.repo is not None:
        assets_root = (args.repo.resolve(strict=True) / "core/assets").resolve(strict=True)
    else:
        assets_root = DEFAULT_ASSETS.resolve(strict=True)
    try:
        print(build(assets_root, args.out.resolve(), args.limit, args.mode))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
