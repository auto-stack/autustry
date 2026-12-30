"""Build the Stage B+C playable The Onset (512x512 + Evoke ship + Build/Economy) project."""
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
from examples.onset.build import _save_alpha_map, build_tilemap, build_tileset
from examples.onset.rules import extract_onset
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

# 5 Stage B + 9 Stage C + 14 Stage D + 15 Stage E regions (all bundled Mindustry 40da0047 GPL-3.0 sprites).
UNIT_REGIONS = [
    "evoke", "evoke-cell", "circle-shadow", "bullet", "bullet-back",
    "duct-bottom", "duct-top-0",
    "plasma-bore", "plasma-bore-top", "minelaser",
    "turbine-condenser", "turbine-condenser-rotator",
    "beryllium-wall", "item-beryllium",
    "beam-node", "laser",
    "duct-router", "duct-router-top",
    "duct-bridge", "duct-bridge-bridge",
    "cliff-crusher", "cliff-crusher-rotator", "cliff-crusher-top",
    "silicon-arc-furnace", "silicon-arc-furnace-bottom",
    "item-graphite", "item-sand", "item-silicon",
    "tank-fabricator", "tank-fabricator-top",
    "stell", "stell-cell", "stell-treads", "stell-weapon",
    "breach", "breach-heat", "reinforced-block-3",
    "shell", "missile", "rubble-4-0", "scorch-1-0", "block-select", "circle",
]

# 17 Mindustry 40da0047 GPL-3.0 audio assets (3 music + 14 SFX).
SOUND_ASSETS = {
    "bgm_ambient": "music/game1.ogg",
    "bgm_combat": "music/boss1.ogg",
    "sfx_land": "music/land.ogg",
    "sfx_place": "sounds/blockPlace1.ogg",
    "sfx_break": "sounds/blockBreak1.ogg",
    "sfx_rotate": "sounds/blockRotate.ogg",
    "sfx_unit_create": "sounds/unitCreate.ogg",
    "sfx_shoot_evoke": "sounds/shootMissilePlasmaShort.ogg",
    "sfx_shoot_stell": "sounds/shootStell.ogg",
    "sfx_shoot_breach": "sounds/shootBreach.ogg",
    "sfx_core_explode": "sounds/explosionCore.ogg",
    "sfx_unit_explode": "sounds/unitExplode1.ogg",
    "sfx_block_explode": "sounds/blockExplode1.ogg",
    "sfx_hit_plasma": "sounds/explosionPlasmaSmall.ogg",
    "sfx_mine": "sounds/loopMineBeam.ogg",
    "sfx_ui": "sounds/uiButton.ogg",
    "sfx_victory": "sounds/uiUnlock.ogg",
}

# Starting player core basin in AGE coordinates (x_lo, x_hi, y_lo, y_hi inclusive).
# Covers Core (275..278,402..405), East vent (289,395) + Be ore, South vent (272,425) + graphitic-wall.
BASIN_BOUNDS = (245, 305, 385, 430)


def panel(key, bounds, color, children=(), visible=True):
    return control(key, bounds, dict(type="panel", style=style(color)),
                   children=list(children), visible=visible)


def btn(key, xywh, caption, action):
    return dict(button(key, xywh, caption, action), font_scale=.72)


def interface():
    ui = [
        # Left rail (12, 12, 176, 608) kept byte-identical in coordinates for Stage B compatibility.
        panel("rail", (12, 12, 176, 608), CARD, [
            panel("accent", (0, 0, 4, 608), ACCENT),
            text("u_hdr", 14, 8, 152, "[color=#ffbd68]UNIT · EVOKE[/color]", .74),
            text("u_pos", 14, 30, 152, "Mode: {kv.camMode}", .62),
            text("u_hdg", 14, 50, 152, "State: {kv.status}", .62),
            text("u_sh", 14, 70, 152, "Shots: {kv.shots}", .62),
            panel("sep0", (12, 96, 152, 1), LINE),
            text("c_hdr", 14, 102, 152, "[color=#ffbd68]CAMERA[/color]", .70),
            btn("b_fol", (12, 126, 152, 28), "   Follow [F]", "tog_follow"),
            panel("dot_follow", (20, 136, 9, 9), GOOD, visible=True),
            btn("g_core", (12, 159, 152, 28), "Player Core", "go_core"),
            btn("g_m1", (12, 192, 152, 28), "Malis Base 1", "go_malis1"),
            btn("g_m2", (12, 225, 152, 28), "Malis Base 2", "go_malis2"),
            panel("sep1", (12, 261, 152, 1), LINE),
            text("w_hdr", 14, 267, 152, "[color=#ffbd68]WEAPON[/color]", .70),
            btn("b_fire", (12, 291, 152, 28), "Fire Salvo [X]", "fire_btn"),
            panel("sep2", (12, 327, 152, 1), LINE),
            text("v_hdr", 14, 333, 152, "[color=#ffbd68]LAYERS[/color]", .70),
            btn("b_wl", (12, 357, 152, 27), "   Walls", "tog_walls"),
            panel("dot_walls", (20, 366, 9, 9), GOOD, visible=True),
            btn("b_dk", (12, 389, 152, 27), "   Darkness", "tog_dark"),
            panel("dot_dark", (20, 398, 9, 9), GOOD, visible=True),
            btn("b_bl", (12, 421, 152, 27), "   Buildings", "tog_buildings"),
            panel("dot_buildings", (20, 430, 9, 9), GOOD, visible=True),
            btn("b_all", (12, 453, 152, 27), "All On", "all_on"),
            panel("sep3", (12, 488, 152, 1), LINE),
            text("p_hdr", 14, 495, 152, "[color=#ffbd68]ATLAS PACK[/color]", .70),
            btn("p4096", (12, 519, 152, 28), "Main 4096", "pack_4096"),
            btn("p2048", (12, 552, 152, 28), "Fallback 2048", "pack_2048"),
        ]),
        # Top-center Core Resource Bar (Stage C+D).
        panel("res_bar", (240, 12, 800, 38), CARD, [
            text("r_line", 14, 9, 772,
                 "[color=#6ef0a4]Be: {kv.beryllium}[/color]   "
                 "[color=#9ec5ff]Gr: {kv.graphite}[/color]   "
                 "[color=#e5e9f0]Si: {kv.silicon}[/color]   "
                 "[color=#ffd37f]Pwr: +{kv.power} (L:{kv.powerLinks})[/color]   "
                 "Mined: {kv.mined}   Smelt: {kv.smelted}", .66),
        ]),
        # Top-center Combat & RTS Command Bar (Stage E).
        panel("combat_bar", (240, 54, 800, 50), CARD, [
            btn("b_fab", (8, 4, 148, 28), "   TankFab (30)", "tool_fab"),
            panel("dot_t12", (16, 14, 9, 9), GOOD, visible=False),
            btn("b_breach", (162, 4, 138, 28), "   Breach (25)", "tool_breach"),
            panel("dot_t13", (170, 14, 9, 9), GOOD, visible=False),
            btn("b_cmd", (306, 4, 154, 28), "   Select Stell [G]", "cmd_select"),
            panel("dot_t14", (314, 14, 9, 9), GOOD, visible=False),
            btn("b_atk", (466, 4, 146, 28), "Assault Malis", "cmd_assault"),
            text("c_stat", 620, 15, 172,
                 "[color=#ff9e7d]Stell:{kv.tanks}  Malis:{kv.enemyCores}/2[/color]", .62),
        ]),
        # Victory Banner (Stage E, hidden until both Malis cores destroyed; lower-center clears core crater).
        panel("victory_bar", (320, 480, 640, 88), CARD, [
            panel("v_acc", (0, 0, 640, 4), GOOD),
            text("v_title", 16, 14, 608,
                 "[color=#6ef0a4]VICTORY — THE ONSET CAPTURED![/color]", .95),
            text("v_sub", 16, 52, 608,
                 "Both Malis Cores Destroyed  /  Stell Built: {kv.tanks}  /  Turrets: {kv.turrets}  /  Press [Esc] for Core", .60),
        ], visible=False),
        # Right-side Build Palette (Stage C buttons kept at exact y=104..316; Stage D appended y=356..521).
        panel("build_bar", (1084, 12, 184, 608), CARD, [
            panel("b_acc", (180, 0, 4, 608), ACCENT),
            text("b_hdr", 12, 8, 160, "[color=#ffbd68]BUILD · STAGE G[/color]", .70),
            text("b_tool", 12, 30, 160, "Tool: {kv.toolName}", .60),
            text("b_dir", 12, 50, 160, "Dir: {kv.dirName}", .60),
            text("b_msg", 12, 70, 160, "[color=#93aec5]{kv.buildMsg}[/color]", .56),
            panel("b_sep0", (12, 94, 160, 1), LINE),
            btn("b_t0", (12, 104, 160, 28), "   [1] Fly / Fire", "tool_fire"),
            panel("dot_t0", (20, 114, 9, 9), GOOD, visible=True),
            btn("b_t1", (12, 137, 160, 28), "   [2] Duct (1)", "tool_duct"),
            panel("dot_t1", (20, 147, 9, 9), GOOD, visible=False),
            btn("b_t2", (12, 170, 160, 28), "   [3] Bore (40)", "tool_bore"),
            panel("dot_t2", (20, 180, 9, 9), GOOD, visible=False),
            btn("b_t3", (12, 203, 160, 28), "   [4] Turbine (60)", "tool_turbine"),
            panel("dot_t3", (20, 213, 9, 9), GOOD, visible=False),
            btn("b_t4", (12, 236, 160, 28), "   [5] Wall (6)", "tool_wall"),
            panel("dot_t4", (20, 246, 9, 9), GOOD, visible=False),
            btn("b_t5", (12, 269, 160, 28), "   [6] Deconstruct", "tool_decon"),
            panel("dot_t5", (20, 279, 9, 9), GOOD, visible=False),
            panel("b_sep1", (12, 306, 160, 1), LINE),
            btn("b_rot", (12, 316, 160, 28), "Rotate [Q/E/R]", "tool_rot"),
            panel("b_sep2", (12, 349, 160, 1), LINE),
            btn("b_t6", (12, 356, 160, 28), "   [7] Router (3)", "tool_router"),
            panel("dot_t6", (20, 366, 9, 9), GOOD, visible=False),
            btn("b_t7", (12, 389, 160, 28), "   [8] Bridge (5)", "tool_bridge"),
            panel("dot_t7", (20, 399, 9, 9), GOOD, visible=False),
            btn("b_t8", (12, 422, 160, 28), "   [9] BeamNode (8)", "tool_node"),
            panel("dot_t8", (20, 432, 9, 9), GOOD, visible=False),
            btn("b_t9", (12, 455, 160, 28), "   Crusher (10)", "tool_crusher"),
            panel("dot_t9", (20, 465, 9, 9), GOOD, visible=False),
            btn("b_t10", (12, 488, 160, 28), "   ArcFurnace (20)", "tool_furnace"),
            panel("dot_t10", (20, 498, 9, 9), GOOD, visible=False),
            btn("b_mine", (12, 521, 160, 28), "   Mine Beam [M]", "tool_mine"),
            panel("dot_mine", (20, 531, 9, 9), GOOD, visible=False),
            text("b_leg", 12, 580, 160,
                 "[color=#93aec5]Gr+Sa+Pwr -> Silicon[/color]", .54),
        ]),
        panel("status", (200, 628, 980, 80), CARD, [
            text("st_top", 14, 8, 952,
                 "[color=#ffbd68]{kv.packLabel}[/color]  /  Be: {kv.beryllium}  Gr: {kv.graphite}  Si: {kv.silicon}  /  Pwr: +{kv.power} (L:{kv.powerLinks})  /  Stell: {kv.tanks}  /  Malis: {kv.enemyCores}/2  /  BGM: {kv.bgm}", .60),
            text("st_hint", 14, 42, 952,
                 "[color=#93aec5]WASD: Fly  /  LMB: Fire/Build/Move  /  RMB: Decon/Cancel  /  1-9: Tools  /  M: Mine  /  G: Select Stell  /  Q/E/R: Rot  /  F: Follow  /  Esc: Core[/color]", .52),
        ]),
    ]
    return dict(root=panel("root", (0, 0, 1280, 720), [0, 0, 0, 0], ui),
                theme=THEME, focused_id="b_fol", strict_textures=True,
                skin=dict(modals=[]))


def _inject_unit_pages(project: Path, sprites_dir: Path, prefix: str, ts_name: str):
    """Ensure all UNIT_REGIONS pages are present in project/ and listed in tileset JSON."""
    atlas = load_atlas(sprites_dir / "sprites.aatls")
    ts_path = project / ts_name
    ts_doc = json.loads(ts_path.read_bytes())
    existing_ids = {a["id"] for a in ts_doc["atlases"]}
    regs: dict[str, dict] = {}
    for rname in UNIT_REGIONS:
        reg = atlas.by_name.get(rname)
        if reg is None:
            raise ValueError(f"missing unit region {rname!r} in {sprites_dir / 'sprites.aatls'}")
        page = atlas.pages[reg.page]
        dst_name = f"{prefix}_{page.name}"
        atlas_id = f"{prefix}_{Path(page.name).stem}"
        if atlas_id not in existing_ids:
            src_png = sprites_dir / page.name
            dst_png = project / dst_name
            shutil.copy2(src_png, dst_png)
            digest = sha256(dst_png.read_bytes()).hexdigest()
            if digest != page.sha256:
                raise ValueError(f"sha mismatch for {dst_name}")
            ts_doc["atlases"].append(dict(
                id=atlas_id, path=dst_name, width=page.width, height=page.height, sha256=digest,
            ))
            existing_ids.add(atlas_id)
        regs[rname] = dict(
            atlas=atlas_id,
            page_file=dst_name,
            rect=list(reg.rect),
            offset=list(reg.offset) if reg.offset else None,
        )
    write(ts_path, ts_doc)
    return regs


def _rect_fn(name: str, main_reg: dict, fb_reg: dict) -> str:
    ma, mr = main_reg["atlas"], main_reg["rect"]
    fa, fr = fb_reg["atlas"], fb_reg["rect"]
    return (
        f'fn {name}(pack str) str {{\n'
        f'    if pack == "main" {{ return "{ma}|{mr[0]}|{mr[1]}|{mr[2]}|{mr[3]}" }}\n'
        f'    return "{fa}|{fr[0]}|{fr[1]}|{fr[2]}|{fr[3]}"\n'
        f'}}\n'
    )


def _compress_spans(cells_by_y: dict[int, list[int]]) -> list[tuple[int, int, int]]:
    spans: list[tuple[int, int, int]] = []
    for ty in sorted(cells_by_y):
        xs = sorted(cells_by_y[ty])
        lo = hi = xs[0]
        for x in xs[1:]:
            if x == hi + 1:
                hi = x
            else:
                spans.append((ty, lo, hi))
                lo = hi = x
        spans.append((ty, lo, hi))
    return spans


def _greedy_rects(cells: set[tuple[int, int]]) -> list[tuple[int, int, int, int]]:
    rem = set(cells)
    rects: list[tuple[int, int, int, int]] = []
    while rem:
        ax, ay = min(rem, key=lambda p: (p[1], p[0]))
        x1 = ax
        while (x1 + 1, ay) in rem:
            x1 += 1
        y1 = ay
        while all((x, y1 + 1) in rem for x in range(ax, x1 + 1)):
            y1 += 1
        for y in range(ay, y1 + 1):
            for x in range(ax, x1 + 1):
                rem.remove((x, y))
        rects.append((ax, x1, ay, y1))
    return rects


def _emit_rect_if(x0: int, x1: int, y0: int, y1: int, code: int) -> str:
    conds = []
    if x0 == x1:
        conds.append(f"tx == {x0}")
    else:
        conds.append(f"tx >= {x0} && tx <= {x1}")
    if y0 == y1:
        conds.append(f"ty == {y0}")
    else:
        conds.append(f"ty >= {y0} && ty <= {y1}")
    return f"    if {' && '.join(conds)} {{ return {code} }}"


def _build_map_tile_kind(msav_path: Path):
    """Generate Auto is_core_tile and map_tile_kind(tx, ty) directly from onset.msav.

    Return codes: 0=floor, 1=vent, 2=wall/block, 3=ore-wall-beryllium, 4=core-bastion, 5=graphitic-wall.
    """
    grid = load_grid(msav_path)
    w, h = grid.width, grid.height
    names = grid.names
    x_lo, x_hi, y_lo, y_hi = BASIN_BOUNDS

    core_cells: list[tuple[int, int]] = []
    ore_cells: set[tuple[int, int]] = set()
    graph_cells: set[tuple[int, int]] = set()
    vent_cells: set[tuple[int, int]] = set()
    wall_cells: set[tuple[int, int]] = set()

    for ay in range(y_lo, y_hi + 1):
        fy = h - 1 - ay
        for ax in range(x_lo, x_hi + 1):
            fi = fy * w + ax
            blk = names[grid.block[fi]]
            ov = names[grid.overlay[fi]]
            fl = names[grid.floor[fi]]
            if blk == "core-bastion":
                core_cells.append((ax, ay))
            elif ov == "ore-wall-beryllium":
                ore_cells.add((ax, ay))
            elif blk == "graphitic-wall":
                graph_cells.add((ax, ay))
            elif blk != "air":
                wall_cells.add((ax, ay))
            elif "vent" in fl:
                vent_cells.add((ax, ay))

    lines = [
        "// Auto-generated from onset.msav by examples/onset_play/build.py.",
        "// Codes: 0=floor, 1=vent, 2=wall/block, 3=ore-wall-beryllium, 4=core-bastion, 5=graphitic-wall.",
        "fn is_core_tile(tx int, ty int) bool {",
    ]
    if core_cells:
        cxs = [c[0] for c in core_cells]
        cys = [c[1] for c in core_cells]
        if len(core_cells) == (max(cxs) - min(cxs) + 1) * (max(cys) - min(cys) + 1):
            lines.append(
                f"    return tx >= {min(cxs)} && tx <= {max(cxs)} && ty >= {min(cys)} && ty <= {max(cys)}"
            )
        else:
            for cx, cy in core_cells:
                lines.append(f"    if tx == {cx} && ty == {cy} {{ return true }}")
            lines.append("    return false")
    else:
        lines.append("    return false")
    lines.append("}")
    lines.append("fn map_tile_kind(tx int, ty int) int {")
    lines.append(f"    if tx < {x_lo} || tx > {x_hi} || ty < {y_lo} || ty > {y_hi} {{ return 2 }}")
    lines.append("    if is_core_tile(tx, ty) { return 4 }")
    for r in _greedy_rects(ore_cells):
        lines.append(_emit_rect_if(*r, 3))
    for r in _greedy_rects(graph_cells):
        lines.append(_emit_rect_if(*r, 5))
    for r in _greedy_rects(vent_cells):
        lines.append(_emit_rect_if(*r, 1))
    wall_rects = _greedy_rects(wall_cells)
    for r in wall_rects:
        lines.append(_emit_rect_if(*r, 2))
    lines.append("    return 0")
    lines.append("}")

    meta = dict(
        economy_basin=list(BASIN_BOUNDS),
        core_tiles=len(core_cells),
        ore_wall_beryllium_basin=[list(c) for c in sorted(ore_cells)],
        graphitic_wall_basin=[list(c) for c in sorted(graph_cells)],
        vent_basin_tiles=len(vent_cells),
        wall_spans=len(wall_rects),
    )
    return "\n".join(lines) + "\n", meta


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
    main_regs = _inject_unit_pages(project, assets_root / "sprites", "main", ts4096)
    fb_regs = _inject_unit_pages(project, assets_root / "sprites/fallback", "fallback", ts2048)

    # Register a transparent "__empty" tile in both tilesets so TileMapV2::set_tile can erase destroyed buildings.
    empty_ids = []
    for ts_name in (ts4096, ts2048):
        ts_p = project / ts_name
        ts_d = json.loads(ts_p.read_bytes())
        eid = max(t["id"] for t in ts_d["tiles"]) + 1
        ts_d["tiles"].append(dict(id=eid, name="__empty", atlas="blank", rect=[0, 0, 4, 4], solid=False))
        write(ts_p, ts_d)
        empty_ids.append(eid)
    if empty_ids[0] != empty_ids[1]:
        raise ValueError(f"__empty tile_id mismatch: {empty_ids}")
    empty_tile_id = empty_ids[0]

    build_tilemap(project, "map_4096.tilemap.json", ts4096, data, ids4096)
    build_tilemap(project, "map_2048.tilemap.json", ts2048, data, ids2048)

    tm4_layers = [ly["name"] for ly in json.loads((project / "map_4096.tilemap.json").read_bytes())["layers"]]
    tm2_layers = [ly["name"] for ly in json.loads((project / "map_2048.tilemap.json").read_bytes())["layers"]]
    if tm4_layers != tm2_layers:
        raise ValueError(f"tilemap layer mismatch: {tm4_layers} vs {tm2_layers}")
    bldg_layers = dict(
        base=tm4_layers.index("bldg_base"),
        top=tm4_layers.index("bldg_top"),
        team=tm4_layers.index("bldg_team"),
    )

    grid_all = load_grid(msav)
    gw, gh = grid_all.width, grid_all.height
    t1_cnt = 0
    t3_cnt = 0
    tactical_malis: list[dict] = []
    for fidx, (rot, team) in sorted(grid_all.building_meta.items()):
        fx, fy = fidx % gw, fidx // gw
        ay = gh - 1 - fy
        bname = grid_all.names[grid_all.block[fidx]]
        if team == 1:
            t1_cnt += 1
        elif team == 3:
            t3_cnt += 1
            if bname in ("core-bastion", "breach", "tank-fabricator", "beryllium-wall-large"):
                tactical_malis.append(dict(block=bname, x=fx, y=ay, rot=rot & 3))
    preset_buildings = dict(
        total=len(grid_all.building_meta),
        team1=t1_cnt,
        team3=t3_cnt,
        bldg_layers=bldg_layers,
        tactical_malis=tactical_malis,
    )

    sound_map: dict[str, str] = {}
    audio_sha: dict[str, str] = {}
    for skey, rel in SOUND_ASSETS.items():
        src_aud = assets_root / rel
        if not src_aud.exists():
            raise FileNotFoundError(f"missing audio asset {src_aud}")
        dst_aud = project / "audio" / rel
        dst_aud.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src_aud, dst_aud)
        sound_map[skey] = f"audio/{rel}"
        audio_sha[skey] = sha256(dst_aud.read_bytes()).hexdigest()

    player_core = next(c for c in data.cores if c["team"] == 1)
    eye = [float(player_core["age"][0]), float(player_core["age"][1])]
    circ_reg = main_regs["circle"]
    particles_doc = [
        dict(id="fx_dust", preset="soil_burst", atlas=circ_reg["atlas"],
             rect=circ_reg["rect"], origin=eye,
             box_extents=[0.35, 0.35], rate=0.0, seed=2801),
        dict(id="fx_spark", preset="water_splash", atlas=circ_reg["atlas"],
             rect=circ_reg["rect"], origin=eye,
             box_extents=[0.25, 0.25], rate=0.0, seed=2802),
        dict(id="fx_explode", preset="fireflies", atlas=circ_reg["atlas"],
             rect=circ_reg["rect"], origin=eye,
             box_extents=[1.3, 1.3], rate=0.0, seed=2803),
    ]

    tile_kind_fn, basin_meta = _build_map_tile_kind(msav)

    helpers = [
        f"fn device_limit() int {{ return {limit} }}\n",
        f'fn layer_bldg_base() str {{ return "{bldg_layers["base"]}" }}\n',
        f'fn layer_bldg_top() str {{ return "{bldg_layers["top"]}" }}\n',
        f'fn layer_bldg_team() str {{ return "{bldg_layers["team"]}" }}\n',
        f"fn preset_bldg_count() int {{ return {preset_buildings['total']} }}\n",
        f'fn tile_empty_id() str {{ return "{empty_tile_id}" }}\n',
        _rect_fn("reg_evoke", main_regs["evoke"], fb_regs["evoke"]),
        _rect_fn("reg_evoke_cell", main_regs["evoke-cell"], fb_regs["evoke-cell"]),
        _rect_fn("reg_shadow", main_regs["circle-shadow"], fb_regs["circle-shadow"]),
        _rect_fn("reg_bullet", main_regs["bullet"], fb_regs["bullet"]),
        _rect_fn("reg_duct_top", main_regs["duct-top-0"], fb_regs["duct-top-0"]),
        _rect_fn("reg_bore", main_regs["plasma-bore"], fb_regs["plasma-bore"]),
        _rect_fn("reg_bore_top", main_regs["plasma-bore-top"], fb_regs["plasma-bore-top"]),
        _rect_fn("reg_laser", main_regs["minelaser"], fb_regs["minelaser"]),
        _rect_fn("reg_turb", main_regs["turbine-condenser"], fb_regs["turbine-condenser"]),
        _rect_fn("reg_turb_rot", main_regs["turbine-condenser-rotator"], fb_regs["turbine-condenser-rotator"]),
        _rect_fn("reg_wall", main_regs["beryllium-wall"], fb_regs["beryllium-wall"]),
        _rect_fn("reg_item_be", main_regs["item-beryllium"], fb_regs["item-beryllium"]),
        _rect_fn("reg_item_gr", main_regs["item-graphite"], fb_regs["item-graphite"]),
        _rect_fn("reg_item_sa", main_regs["item-sand"], fb_regs["item-sand"]),
        _rect_fn("reg_item_si", main_regs["item-silicon"], fb_regs["item-silicon"]),
        _rect_fn("reg_node", main_regs["beam-node"], fb_regs["beam-node"]),
        _rect_fn("reg_power_beam", main_regs["laser"], fb_regs["laser"]),
        _rect_fn("reg_router", main_regs["duct-router"], fb_regs["duct-router"]),
        _rect_fn("reg_router_top", main_regs["duct-router-top"], fb_regs["duct-router-top"]),
        _rect_fn("reg_bridge", main_regs["duct-bridge"], fb_regs["duct-bridge"]),
        _rect_fn("reg_bridge_span", main_regs["duct-bridge-bridge"], fb_regs["duct-bridge-bridge"]),
        _rect_fn("reg_crusher", main_regs["cliff-crusher"], fb_regs["cliff-crusher"]),
        _rect_fn("reg_crusher_rot", main_regs["cliff-crusher-rotator"], fb_regs["cliff-crusher-rotator"]),
        _rect_fn("reg_crusher_top", main_regs["cliff-crusher-top"], fb_regs["cliff-crusher-top"]),
        _rect_fn("reg_furnace", main_regs["silicon-arc-furnace"], fb_regs["silicon-arc-furnace"]),
        _rect_fn("reg_furnace_bot", main_regs["silicon-arc-furnace-bottom"], fb_regs["silicon-arc-furnace-bottom"]),
        _rect_fn("reg_fab", main_regs["tank-fabricator"], fb_regs["tank-fabricator"]),
        _rect_fn("reg_fab_top", main_regs["tank-fabricator-top"], fb_regs["tank-fabricator-top"]),
        _rect_fn("reg_stell", main_regs["stell"], fb_regs["stell"]),
        _rect_fn("reg_stell_treads", main_regs["stell-treads"], fb_regs["stell-treads"]),
        _rect_fn("reg_stell_weapon", main_regs["stell-weapon"], fb_regs["stell-weapon"]),
        _rect_fn("reg_breach_base", main_regs["reinforced-block-3"], fb_regs["reinforced-block-3"]),
        _rect_fn("reg_breach", main_regs["breach"], fb_regs["breach"]),
        _rect_fn("reg_breach_heat", main_regs["breach-heat"], fb_regs["breach-heat"]),
        _rect_fn("reg_shell", main_regs["shell"], fb_regs["shell"]),
        _rect_fn("reg_missile", main_regs["missile"], fb_regs["missile"]),
        _rect_fn("reg_rubble4", main_regs["rubble-4-0"], fb_regs["rubble-4-0"]),
        _rect_fn("reg_scorch", main_regs["scorch-1-0"], fb_regs["scorch-1-0"]),
        _rect_fn("reg_select", main_regs["circle"], fb_regs["circle"]),
        tile_kind_fn,
    ]
    script_text = (HERE / "onset_play.at").read_text(encoding="utf8") + "\n" + "\n".join(helpers)
    (project / "onset_play.at").write_bytes(script_text.encode("utf8"))

    initial_zone = "onset_4096" if limit >= 4096 else "onset_2048"
    initial_map = "map_4096.tilemap.json" if limit >= 4096 else "map_2048.tilemap.json"

    write(project / "project.json", dict(
        schema="age.game2d/2",
        title="Autustry · The Onset Playable (Stage B+C+D+E+F+G · Weapons & 743 Buildings)",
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
        player=dict(spawn=eye, atlas="blank", rect=[0, 0, 1, 1],
                    size=[1.0, 1.0], radius=0.4, speed=9.0, jump_impulse=0.0),
        sound_assets=sound_map,
        layered_bgm=[
            dict(name="ambient", sound_key="bgm_ambient", initial_weight=1.0),
            dict(name="combat", sound_key="bgm_combat", initial_weight=0.0),
        ],
        particles=particles_doc,
        ui_tree=interface(),
        sandbox_scripts=True,
        auto_scripts=dict(node_scripts=[dict(
            node_name="OnsetPlayCtrl",
            script="onset_play.at",
            typed_ffi=True,
            on_ready="dispatch",
            on_update="dispatch",
            on_tile_click="dispatch",
            on_ui_action="dispatch",
            on_signal="dispatch",
            on_interact="dispatch",
        )]),
    ))

    metrics = dict(
        stage="G",
        source_sha256=data.source_sha256,
        injected_limit=limit,
        initial_zone=initial_zone,
        size=[data.width, data.height],
        spawn=eye,
        cores=data.cores,
        preset_buildings=preset_buildings,
        unit_regions=dict(main=main_regs, fallback=fb_regs),
        sound_assets=sound_map,
        sound_sha256=audio_sha,
        layered_bgm=["ambient", "combat"],
        particles=[p["id"] for p in particles_doc],
        pack_meta=dict(main=meta4, fallback=meta2),
        **basin_meta,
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
