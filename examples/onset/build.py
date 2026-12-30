"""Build the full 512x512 The Onset static map viewer project using bundled Mindustry GPL-3.0 assets."""
import argparse
from hashlib import sha256
from pathlib import Path
import shutil
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
DEFAULT_ASSETS = REPO_ROOT / "assets"
sys.path.insert(0, str(REPO_ROOT))
from client.build import button, control, style, text, write
from examples.onset.rules import (
    BUILDING_SIZES,
    EDGE_GROUPS,
    FLOOR_ORE_VARIANTS,
    FLOOR_VARIANTS,
    TALL_VARIANTS,
    VENT_PARENT,
    WALL_ORE_VARIANTS,
    WALL_VARIANTS,
    extract_onset,
)
from tools.aatls import load_atlas

BG = [.008, .012, .020, 1]
CARD = [.012, .020, .034, .92]
LINE = [.06, .09, .14, 1]
ACCENT = [1, .56, .20, 1]
GOOD = [.38, .90, .58, 1]
THEME = dict(panel=style(CARD), button_normal=style([.024, .042, .070, 1]),
             button_focused=style([.055, .105, .160, 1]), button_disabled=style(CARD),
             progress_bg=style(LINE), progress_fill=ACCENT, accent_color=ACCENT,
             text_color=[.93, .95, .99, 1])

TOGGLE_BUTTONS = [
    ("floor", "Floor"),
    ("edges", "Edges"),
    ("vents", "Vents"),
    ("shadows", "Shadows"),
    ("walls", "Walls"),
    ("dark", "Darkness"),
    ("overlays", "Overlays"),
    ("buildings", "Buildings"),
]

SINGLE_REGIONS = [
    "beam-node", "beryllium-wall", "beryllium-wall-large", "breach",
    "cliff-crusher", "cliff-crusher-top",
    "core-bastion", "core-bastion-team", "core-bastion-team-sharded", "core-bastion-team-malis",
    "duct-bottom", "duct-top-0", "duct-top-1", "duct-top-2", "duct-top-3", "duct-top-4",
    "duct-bridge", "duct-bridge-dir", "duct-router", "duct-router-top",
    "overflow-duct", "overflow-duct-top",
    "plasma-bore", "plasma-bore-top",
    "reinforced-block-3",
    "reinforced-bridge-conduit",
    "reinforced-conduit-top-0", "reinforced-conduit-top-1", "reinforced-conduit-top-2",
    "reinforced-conduit-top-3", "reinforced-conduit-top-4",
    "reinforced-liquid-tank", "reinforced-liquid-tank-bottom",
    "reinforced-payload-conveyor",
    "silicon-arc-furnace", "tank-fabricator", "tank-fabricator-top",
    "turbine-condenser", "turbine-condenser-rotator",
    "world-processor",
]


def panel(key, bounds, color, children=(), visible=True):
    return control(key, bounds, dict(type="panel", style=style(color)),
                   children=list(children), visible=visible)


def btn(key, xywh, caption, action):
    return dict(button(key, xywh, caption, action), font_scale=.74)


def interface():
    # Compact left rail holds 8 layer toggles, quick actions, 3 base bookmarks, and pack switch.
    ui = [
        panel("rail", (12, 12, 156, 616), CARD, [
            panel("accent", (0, 0, 4, 616), ACCENT),
            text("hdr", 14, 8, 130, "[color=#ffbd68]LAYERS[/color]", .76),
            *[
                item
                for idx, (key, label) in enumerate(TOGGLE_BUTTONS)
                for item in (
                    btn(f"b_{key}", (12, 34 + idx * 33, 132, 27), f"   {label}", f"tog_{key}"),
                    panel(f"dot_{key}", (20, 43 + idx * 33, 9, 9), GOOD, visible=True),
                )
            ],
            btn("b_all", (12, 304, 132, 27), "All On", "all_on"),
            btn("b_fl", (12, 336, 132, 27), "Floor Only", "floor_only"),
            panel("sep1", (12, 371, 132, 1), LINE),
            text("bhdr", 14, 378, 130, "[color=#ffbd68]BASES[/color]", .70),
            btn("g_p", (12, 402, 132, 28), "Player Core", "go_player"),
            btn("g_m1", (12, 434, 132, 28), "Malis Base 1", "go_malis1"),
            btn("g_m2", (12, 466, 132, 28), "Malis Base 2", "go_malis2"),
            panel("sep2", (12, 502, 132, 1), LINE),
            text("phdr", 14, 509, 130, "[color=#ffbd68]ATLAS PACK[/color]", .70),
            btn("p4096", (12, 534, 132, 28), "Main 4096", "pack_4096"),
            btn("p2048", (12, 566, 132, 28), "Fallback 2048", "pack_2048"),
        ]),
        panel("status", (180, 628, 880, 80), CARD, [
            text("st_pack", 14, 6, 852, "[color=#ffbd68]{kv.packLabel}[/color]  /  {kv.focus}", .72),
            text("st_hint", 14, 40, 852, "[color=#93aec5]Middle drag: pan  /  Wheel: zoom  /  Esc: Player Core[/color]", .64),
        ]),
    ]
    return dict(root=panel("root", (0, 0, 1280, 720), [0, 0, 0, 0], ui),
                theme=THEME, focused_id="g_p", strict_textures=True,
                skin=dict(modals=[]))


def _save_alpha_map(path: Path, width: int, height: int, data: bytearray, out_side: int) -> dict:
    # Write 512x512 alpha mask and bilinearly upscale to 2048x2048 matching Arc TextureFilter.linear.
    mask = Image.frombytes("L", (width, height), bytes(data))
    alpha = mask.resize((out_side, out_side), Image.Resampling.BILINEAR)
    img = Image.new("RGBA", alpha.size, (0, 0, 0, 0))
    img.putalpha(alpha)
    img.save(path, format="PNG")
    return dict(
        id=path.stem,
        path=path.name,
        width=out_side,
        height=out_side,
        sha256=sha256(path.read_bytes()).hexdigest(),
    )


def _encode_rle(tiles: list[int], rots: list[int] | None = None) -> list:
    runs = []
    if not tiles:
        return runs
    cur_t = tiles[0]
    cur_r = rots[0] if rots is not None else 0
    count = 1
    for i in range(1, len(tiles)):
        t = tiles[i]
        r = rots[i] if rots is not None else 0
        if t == cur_t and (t == 0 or r == cur_r):
            count += 1
        else:
            runs.append([cur_t, count, cur_r] if (cur_t != 0 and cur_r != 0) else [cur_t, count])
            cur_t, cur_r, count = t, r, 1
    runs.append([cur_t, count, cur_r] if (cur_t != 0 and cur_r != 0) else [cur_t, count])
    return runs


def _sparse_rle(items: list[tuple[int, int, str]], width: int, height: int,
                name_to_id: dict[str, int]) -> list:
    arr = [0] * (width * height)
    for x, y, name in items:
        arr[y * width + x] = name_to_id[name]
    return _encode_rle(arr)


def _anchored_extra(reg, size_world: list[float], tile_px: int = 32) -> dict:
    # Account for AATLS transparent trimming offset=(left, bottom, orig_w, orig_h) (Arc Y-up).
    rw, rh = reg.rect[2], reg.rect[3]
    if reg.offset is None:
        return {"size_world": size_world}
    left, bottom, ow, oh = reg.offset
    # Sprite draws as full un-trimmed size_world; trimmed quad size scales proportionally.
    sw, sh = size_world
    tw = sw * (rw / ow)
    th = sh * (rh / oh)
    # Trim box center relative to original box center (in original pixel coords, Y down).
    orig_cx, orig_cy = ow * 0.5, oh * 0.5
    top = oh - bottom - rh
    trim_cx, trim_cy = left + rw * 0.5, top + rh * 0.5
    dx_world = (trim_cx - orig_cx) / ow * sw
    dy_world = (trim_cy - orig_cy) / oh * sh
    # In TileMapV2: center = world + (0.5 - anchor) * trimmed_size; we want world + d_world.
    ax = 0.5 - dx_world / tw
    ay = 0.5 - dy_world / th
    return {"size_world": [round(tw, 6), round(th, 6)], "anchor": [round(ax, 6), round(ay, 6)]}


def _building_extra(name: str, reg) -> dict:
    if name.startswith("core-bastion"):
        # Center 4x4 sprite at AGE (cx+1, ay) when placed at cell (cx, ay).
        return {"size_world": [4.0, 4.0], "anchor": [0.375, 0.625]}
    if name in ("beryllium-wall-large", "plasma-bore", "plasma-bore-top",
                "cliff-crusher", "cliff-crusher-top"):
        # Even-sized 2x2 placed at file center (cx, cy) -> AGE (cx+0.5, ay-0.5).
        ex = _anchored_extra(reg, [2.0, 2.0])
        size = ex["size_world"]
        ax, ay = ex.get("anchor", [0.5, 0.5])
        return {"size_world": size, "anchor": [round(ax - 0.5 / size[0], 6), round(ay + 0.5 / size[1], 6)]}
    if name in ("reinforced-liquid-tank", "reinforced-liquid-tank-bottom",
                "reinforced-payload-conveyor",
                "turbine-condenser", "turbine-condenser-rotator",
                "silicon-arc-furnace", "tank-fabricator", "tank-fabricator-top",
                "reinforced-block-3", "breach"):
        return _anchored_extra(reg, [3.0, 3.0])
    return _anchored_extra(reg, [1.0, 1.0])


def build_tileset(project: Path, sprites_dir: Path, prefix: str, edge: int,
                  shadow_doc: dict, dark_doc: dict, blank_doc: dict,
                  win_w: int, win_h: int, max_edge_opt: bool):
    aatls_path = sprites_dir / "sprites.aatls"
    atlas = load_atlas(aatls_path)
    tile_px = 32

    def need(name: str):
        reg = atlas.by_name.get(name)
        if reg is None:
            raise ValueError(f"missing AATLS region {name!r} in {aatls_path}")
        return reg

    entries = []
    used_pages: set[int] = set()

    # Floors (single + numbered variants).
    for name, count in FLOOR_VARIANTS.items():
        if count == 0:
            reg = need(name)
            used_pages.add(reg.page)
            entries.append((name, reg.page, list(reg.rect), {}))
        else:
            for i in range(1, count + 1):
                rname = f"{name}{i}"
                reg = need(rname)
                used_pages.add(reg.page)
                entries.append((rname, reg.page, list(reg.rect), {}))

    # 3x3 edges for all blend groups.
    for grp in EDGE_GROUPS:
        reg = need(f"{grp}-edge")
        rx, ry, rw, rh = reg.rect
        if (rw, rh) != (96, 96):
            raise ValueError(f"{grp}-edge expected 96x96, got {reg.rect}")
        used_pages.add(reg.page)
        for col in range(3):
            for row in range(3):
                entries.append((f"{grp}-edge-{col}-{row}", reg.page,
                                [rx + col * 32, ry + row * 32, 32, 32], {}))

    # 3x3 steam vents.
    for name in VENT_PARENT:
        for i in (1, 2):
            rname = f"{name}{i}"
            reg = need(rname)
            used_pages.add(reg.page)
            entries.append((rname, reg.page, list(reg.rect), {"size_world": [3, 3]}))

    # Static walls + 2x2 large quadrants.
    for name, count in WALL_VARIANTS.items():
        for i in range(1, count + 1):
            rname = f"{name}{i}"
            reg = need(rname)
            used_pages.add(reg.page)
            entries.append((rname, reg.page, list(reg.rect), {}))
        reg = need(f"{name}-large")
        rx, ry, rw, rh = reg.rect
        if (rw, rh) != (64, 64):
            raise ValueError(f"{name}-large expected 64x64, got {reg.rect}")
        used_pages.add(reg.page)
        for qx in range(2):
            for qy in range(2):
                entries.append((f"{name}-large-{qx}-{qy}", reg.page,
                                [rx + qx * 32, ry + qy * 32, 32, 32], {}))

    # Overlays.
    for table in (FLOOR_ORE_VARIANTS, WALL_ORE_VARIANTS):
        for name, count in table.items():
            for i in range(1, count + 1):
                rname = f"{name}{i}"
                reg = need(rname)
                used_pages.add(reg.page)
                entries.append((rname, reg.page, list(reg.rect), {}))

    # Tall crystals + shadows (scale raw pixels to world units: 32px = 1 tile).
    for name, count in TALL_VARIANTS.items():
        for i in range(1, count + 1):
            for suffix in (f"{i}", f"-shadow{i}"):
                rname = f"{name}{suffix}"
                reg = need(rname)
                used_pages.add(reg.page)
                ow, oh = (reg.offset[2], reg.offset[3]) if reg.offset else reg.rect[2:]
                extra = _anchored_extra(reg, [ow / 32.0, oh / 32.0])
                entries.append((rname, reg.page, list(reg.rect), extra))

    # Buildings (single & layered sprites).
    for rname in SINGLE_REGIONS:
        reg = need(rname)
        used_pages.add(reg.page)
        entries.append((rname, reg.page, list(reg.rect), _building_extra(rname, reg)))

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
            raise ValueError(f"sha mismatch for {dst_name}")
        atlas_id = f"{prefix}_{Path(page.name).stem}"
        page_ids[p_idx] = atlas_id
        atlases.append(dict(id=atlas_id, path=dst_name, width=page.width,
                            height=page.height, sha256=digest))
    atlases.extend([shadow_doc, dark_doc, blank_doc])

    tiles = []
    name_to_id: dict[str, int] = {}
    for tid, (name, p_idx, rect, extra) in enumerate(sorted(entries, key=lambda e: e[0]), start=1):
        tiles.append(dict(id=tid, name=name, atlas=page_ids[p_idx], rect=rect, solid=False, **extra))
        name_to_id[name] = tid

    # Chunk-aligned 16x16 shadow & darkness tiles (64x64 px rects inside the single 2048x2048 PNGs)
    # so TileMapV2 chunk culling always renders the visible region with zero off-screen culling.
    chunk_cells = 16
    px_per_chunk = chunk_cells * (shadow_doc["width"] // win_w)
    chunks_per_side = win_w // chunk_cells
    for doc, tname in ((shadow_doc, "shadow-map"), (dark_doc, "dark-map")):
        for cy in range(chunks_per_side):
            for cx in range(chunks_per_side):
                tid = len(tiles) + 1
                name = f"{tname}-{cx}-{cy}"
                tiles.append(dict(
                    id=tid,
                    name=name,
                    atlas=doc["id"],
                    rect=[cx * px_per_chunk, cy * px_per_chunk, px_per_chunk, px_per_chunk],
                    solid=False,
                    size_world=[float(chunk_cells), float(chunk_cells)],
                    anchor=[0.5 / chunk_cells, 0.5 / chunk_cells],
                ))
                name_to_id[name] = tid

    ts_doc = dict(schema="age.tileset/2", tile_px=tile_px, atlases=atlases, tiles=tiles)
    if max_edge_opt:
        ts_doc["max_atlas_edge"] = 4096
    ts_name = f"tileset_{edge}.json"
    write(project / ts_name, ts_doc)
    meta = dict(
        aatls_sha256=atlas.sha256,
        used_pages=[atlas.pages[i].name for i in sorted(used_pages)],
        page_count_full=len(atlas.pages),
        region_count_full=len(atlas.regions),
        tile_count=len(tiles),
    )
    return ts_name, atlases, name_to_id, meta


def build_tilemap(project: Path, map_name: str, ts_name: str, data, name_to_id: dict[str, int]):
    w, h = data.width, data.height
    layers = [
        {
            "name": "floor",
            "pass": "ground",
            "order": 0,
            "visible": True,
            "rle": {
                "origin": [0, 0],
                "width": w,
                "height": h,
                "runs": _encode_rle([name_to_id[n] for n in data.floor_grid]),
            },
        },
    ]
    for bid in range(11):
        items = data.edge_layers[bid]
        layers.append({
            "name": f"edge_{bid}",
            "pass": "ground",
            "order": 10 + bid,
            "visible": True,
            "rle": {
                "origin": [0, 0],
                "width": w,
                "height": h,
                "runs": _sparse_rle(items, w, h, name_to_id),
            } if items else None,
            "cells": [],
        })
        if not items:
            del layers[-1]["rle"]
    layers.append({
        "name": "vents",
        "pass": "ground",
        "order": 30,
        "visible": True,
        "cells": [dict(x=x, y=y, tile_id=name_to_id[n]) for x, y, n in data.vents],
    })
    layers.append({
        "name": "floor_overlays",
        "pass": "ground",
        "order": 35,
        "visible": True,
        "rle": {
            "origin": [0, 0],
            "width": w,
            "height": h,
            "runs": _sparse_rle(data.floor_overlays, w, h, name_to_id),
        },
    })
    def _chunk_cells(mask: bytearray, prefix: str):
        # Emit only chunks whose 16x16 region (with 1-cell bilinear bleed border) has non-zero alpha.
        out = []
        chunk = 16
        side = w // chunk
        for cy in range(side):
            y0 = max(0, cy * chunk - 1)
            y1 = min(h, (cy + 1) * chunk + 1)
            for cx in range(side):
                x0 = max(0, cx * chunk - 1)
                x1 = min(w, (cx + 1) * chunk + 1)
                has_any = False
                for yy in range(y0, y1):
                    row = yy * w
                    if any(mask[row + x0 : row + x1]):
                        has_any = True
                        break
                if has_any:
                    out.append(dict(x=cx * chunk, y=cy * chunk, tile_id=name_to_id[f"{prefix}-{cx}-{cy}"]))
        return out

    layers.append({
        "name": "shadows",
        "pass": "overlay",
        "order": 40,
        "visible": True,
        "cells": _chunk_cells(data.shadow_mask, "shadow-map"),
    })
    layers.append({
        "name": "walls",
        "pass": "overlay",
        "order": 50,
        "visible": True,
        "rle": {
            "origin": [0, 0],
            "width": w,
            "height": h,
            "runs": _sparse_rle(data.walls, w, h, name_to_id),
        },
    })
    layers.append({
        "name": "wall_overlays",
        "pass": "overlay",
        "order": 55,
        "visible": True,
        "rle": {
            "origin": [0, 0],
            "width": w,
            "height": h,
            "runs": _sparse_rle(data.wall_overlays, w, h, name_to_id),
        },
    })
    layers.append({
        "name": "darkness",
        "pass": "overlay",
        "order": 60,
        "visible": True,
        "cells": _chunk_cells(data.dark_alpha, "dark-map"),
    })
    layers.append({
        "name": "tall_shadows",
        "pass": "canopy",
        "order": 70,
        "visible": True,
        "cells": [dict(x=x, y=y, tile_id=name_to_id[n]) for x, y, n in data.tall_shadows],
    })
    layers.append({
        "name": "tall_blocks",
        "pass": "canopy",
        "order": 72,
        "visible": True,
        "cells": [dict(x=x, y=y, tile_id=name_to_id[n]) for x, y, n in data.tall_blocks],
    })
    layers.append({
        "name": "bldg_base",
        "pass": "canopy",
        "order": 80,
        "visible": True,
        "cells": [dict(x=x, y=y, tile_id=name_to_id[n], rot90=r) for x, y, n, r in data.bldg_base],
    })
    layers.append({
        "name": "bldg_top",
        "pass": "canopy",
        "order": 82,
        "visible": True,
        "cells": [dict(x=x, y=y, tile_id=name_to_id[n], rot90=r) for x, y, n, r in data.bldg_top],
    })
    layers.append({
        "name": "bldg_team",
        "pass": "canopy",
        "order": 84,
        "visible": True,
        "cells": [dict(x=x, y=y, tile_id=name_to_id[n], rot90=r) for x, y, n, r in data.bldg_team],
    })

    import json
    out_bytes = json.dumps(dict(
        schema="age.tilemap/2",
        tileset=ts_name,
        projection=dict(layout="square", tile_w=1, tile_h=1),
        layers=layers,
    ), separators=(",", ":")).encode("utf8")
    (project / map_name).write_bytes(out_bytes)


def build(assets_root: Path, out: Path, limit: int = 4096) -> Path:
    if out.exists():
        raise FileExistsError(out)
    msav = assets_root / "maps/erekir/onset.msav"
    data = extract_onset(msav)
    project = out / "project"
    project.mkdir(parents=True, exist_ok=False)

    blank_img = Image.new("RGBA", (4, 4), (0, 0, 0, 0))
    blank_path = project / "blank.png"
    blank_img.save(blank_path, format="PNG")
    blank_doc = dict(id="blank", path=blank_path.name, width=4, height=4,
                     sha256=sha256(blank_path.read_bytes()).hexdigest())

    shadow_doc = _save_alpha_map(project / "shadow_map.png", data.width, data.height, data.shadow_mask, 2048)
    dark_doc = _save_alpha_map(project / "dark_map.png", data.width, data.height, data.dark_alpha, 2048)

    ts4096, atl4096, ids4096, meta4 = build_tileset(
        project, assets_root / "sprites", "main", 4096,
        shadow_doc, dark_doc, blank_doc, data.width, data.height, max_edge_opt=True,
    )
    ts2048, atl2048, ids2048, meta2 = build_tileset(
        project, assets_root / "sprites/fallback", "fallback", 2048,
        shadow_doc, dark_doc, blank_doc, data.width, data.height, max_edge_opt=False,
    )
    build_tilemap(project, "map_4096.tilemap.json", ts4096, data, ids4096)
    build_tilemap(project, "map_2048.tilemap.json", ts2048, data, ids2048)

    script_text = "\n".join([
        (HERE / "onset.at").read_text(encoding="utf8"),
        f"fn device_limit() int {{ return {limit} }}",
        "",
    ])
    (project / "onset.at").write_bytes(script_text.encode("utf8"))

    player_core = next(c for c in data.cores if c["team"] == 1)
    eye = [float(player_core["age"][0]), float(player_core["age"][1])]
    initial_zone = "onset_4096" if limit >= 4096 else "onset_2048"
    initial_map = "map_4096.tilemap.json" if limit >= 4096 else "map_2048.tilemap.json"

    write(project / "project.json", dict(
        schema="age.game2d/2",
        title="Autustry · The Onset (512x512)",
        viewport=[1280, 720],
        base_viewport=[1280, 720],
        stretch_mode="canvas_items",
        stretch_aspect="keep",
        tilemap=initial_map,
        initial_map=initial_zone,
        zones=dict(
            onset_4096=dict(
                tilemap="map_4096.tilemap.json",
                browse_camera=True,
                camera_bounds=[0, 0, data.width, data.height],
                spawn=eye,
            ),
            onset_2048=dict(
                tilemap="map_2048.tilemap.json",
                browse_camera=True,
                camera_bounds=[0, 0, data.width, data.height],
                spawn=eye,
            ),
        ),
        camera=dict(left=eye[0] - 17.5, top=eye[1] - 9.84375, width=35.0, height=19.6875, clear_color=BG),
        player=dict(spawn=[-10, -10], atlas="blank", rect=[0, 0, 1, 1],
                    size=[1, 1], radius=.2, speed=0, jump_impulse=0),
        ui_tree=interface(),
        sandbox_scripts=True,
        auto_scripts=dict(node_scripts=[dict(
            node_name="OnsetCtrl",
            script="onset.at",
            on_ready="ready",
            on_ui_action="navigate",
            on_signal="on_sig",
        )]),
    ))

    # Find a deep interior wall sample (darkness >= 2) near Player Core for automated verification.
    deep_wall = None
    for ay in range(380, 428):
        for ax in range(250, 305):
            if data.dark_alpha[ay * data.width + ax] >= 150:
                deep_wall = [ax, ay]
                break
        if deep_wall:
            break

    metrics = dict(
        source_sha256=data.source_sha256,
        injected_limit=limit,
        initial_zone=initial_zone,
        size=[data.width, data.height],
        cores=data.cores,
        counts=data.counts,
        deep_wall_sample=deep_wall,
        map_json_bytes=dict(
            main=(project / "map_4096.tilemap.json").stat().st_size,
            fallback=(project / "map_2048.tilemap.json").stat().st_size,
        ),
        atlases=dict(main=atl4096, fallback=atl2048),
        pack_meta=dict(main=meta4, fallback=meta2),
    )
    write(out / "metrics.json", metrics)
    return project


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, default=DEFAULT_ASSETS)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=4096)
    args = parser.parse_args()
    try:
        print(build(args.assets.resolve(strict=True), args.out.resolve(), args.limit))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
