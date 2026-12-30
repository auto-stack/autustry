"""Build the Stage N playable Sector 88: Aegis (400x400 + Water/Tungsten/Radar/Combat/Lake Unlock) project."""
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
from examples.onset.rules import extract_erekir_map
from tools.aatls import load_atlas
from tools.msav_inspect import load_grid

BG = [.008, .012, .020, 1]
CARD = [.012, .020, .034, .92]
LINE = [.06, .09, .14, 1]
ACCENT = [1, .56, .20, 1]
GOOD = [.38, .90, .58, 1]
WATER = [.35, .74, 1.0, 1]
THEME = dict(panel=style(CARD), button_normal=style([.024, .042, .070, 1]),
             button_focused=style([.055, .105, .160, 1]), button_disabled=style(CARD),
             progress_bg=style(LINE), progress_fill=ACCENT, accent_color=ACCENT,
             text_color=[.93, .95, .99, 1])

# All bundled Mindustry 40da0047 GPL-3.0 sprites used by Stage N Aegis (both 4096 and 2048 AATLS).
UNIT_REGIONS = [
    "evoke", "evoke-cell", "circle-shadow", "bullet", "bullet-back",
    "laser", "laser-white", "white", "circle", "block-select",
    "shell", "missile", "rubble-4-0", "scorch-1-0",
    "core-bastion", "core-bastion-team-sharded", "core-bastion-team-malis",
    "turbine-condenser", "turbine-condenser-rotator", "beam-node",
    "vent-condenser", "vent-condenser-bottom", "vent-condenser-rotator", "vent-condenser-mid",
    "liquid-water",
    "reinforced-conduit-top-0", "reinforced-liquid-router", "reinforced-liquid-router-bottom",
    "reinforced-bridge-conduit", "reinforced-bridge-conduit-bridge",
    "impact-drill", "impact-drill-top", "item-tungsten",
    "radar", "radar-base",
    "tungsten-wall", "tungsten-wall-large",
    "tank-fabricator", "tank-fabricator-top",
    "stell", "stell-cell", "stell-treads", "stell-weapon",
    "breach", "breach-heat", "reinforced-block-3",
]

# Reuse existing 22 Mindustry GPL-3.0 OGG files already in assets/.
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
    "sfx_ui": "sounds/uiButton.ogg",
    "sfx_victory": "sounds/uiUnlock.ogg",
    "sfx_core_land": "sounds/coreLand.ogg",
    "sfx_loop_drill": "sounds/loopDrill.ogg",
    "sfx_loop_hum": "sounds/loopHum.ogg",
    "sfx_loop_steam": "sounds/loopSteam.ogg",
}

FOG_CELL = 4
FOG_GRID_X = (20, 59)   # x = 80..236
FOG_GRID_Y = (30, 86)   # y = 120..344
FOG_START_RADIUS = 24.0
# Playable tactical sub-regions in AGE coords where buildings/ores/vents are actively queried.
QUERY_BOXES = [
    (112, 140, 248, 290),   # Tungsten field + free rhyolite-vent (127,254) + prebuilt turbine (135,284)
    (148, 200, 264, 320),   # Player core basin + yellow-stone-vent (169,270) + carbon-vent (191,272)
    (90, 128, 156, 202),    # Malis base + breaches + tank-fabricators
    (200, 212, 136, 148),   # Open NE core-zone forward site
]


def panel(key, bounds, color, children=(), visible=True):
    return control(key, bounds, dict(type="panel", style=style(color)),
                   children=list(children), visible=visible)


def btn(key, xywh, caption, action, scale=0.60):
    x, y, w, h = xywh
    return dict(button(key, (x, y, w, h), caption, action), font_scale=scale, min_size=[w, h])


def interface():
    ui = [
        # Left Rail (12, 12, 156, 608): Camera bookmarks, Fog/Map, Atlas Pack, Pause/Save/Load.
        panel("rail", (12, 12, 156, 608), CARD, [
            panel("accent", (0, 0, 4, 608), ACCENT),
            text("u_hdr", 12, 8, 134, "[color=#ffbd68]AEGIS · S88[/color]", .70),
            text("u_pos", 12, 30, 134, "Mode: {kv.camMode}", .56),
            text("u_hdg", 12, 48, 134, "State: {kv.gameState}", .56),
            panel("sep0", (12, 72, 132, 1), LINE),
            text("c_hdr", 12, 78, 134, "[color=#ffbd68]CAMERA[/color]", .62),
            btn("b_fol", (12, 100, 132, 26), "   Follow [F]", "tog_follow", .56),
            panel("dot_follow", (19, 109, 8, 8), GOOD, visible=True),
            btn("g_core", (12, 132, 132, 26), "Player Core", "go_core", .56),
            btn("g_tung", (12, 164, 132, 26), "Tungsten Field", "go_tungsten", .54),
            btn("g_malis", (12, 196, 132, 26), "Malis Base", "go_malis", .56),
            btn("g_fwd", (12, 228, 132, 26), "Forward Zone", "go_forward", .54),
            panel("sep1", (12, 262, 132, 1), LINE),
            text("v_hdr", 12, 268, 134, "[color=#ffbd68]LAYERS[/color]", .62),
            btn("b_fog", (12, 290, 132, 26), "   Fog", "tog_fog", .56),
            panel("dot_fog", (19, 299, 8, 8), GOOD, visible=True),
            btn("b_mm", (12, 322, 132, 26), "   Minimap", "tog_minimap", .56),
            panel("dot_mm", (19, 331, 8, 8), GOOD, visible=True),
            panel("sep2", (12, 356, 132, 1), LINE),
            text("p_hdr", 12, 362, 134, "[color=#ffbd68]ATLAS PACK[/color]", .60),
            btn("p4096", (12, 384, 132, 26), "Main 4096", "pack_4096", .56),
            btn("p2048", (12, 416, 132, 26), "Fallback 2048", "pack_2048", .54),
            panel("sep3", (12, 450, 132, 1), LINE),
            text("s_hdr", 12, 456, 134, "[color=#ffbd68]SESSION[/color]", .60),
            btn("b_save", (12, 478, 63, 26), "Save", "save_slot_1", .54),
            btn("b_load", (81, 478, 63, 26), "Load", "load_slot_1", .54),
            btn("b_pause", (12, 512, 63, 26), "Pause", "tog_pause", .52),
            btn("b_menu", (81, 512, 63, 26), "Menu", "open_pause_menu", .52),
            btn("b_rst", (12, 544, 132, 24), "Restart Sector", "restart_sector", .52),
            text("l_foot", 12, 582, 132, "[color=#6ef0a4]Lake: {kv.lakeStatus}[/color]", .48),
        ]),
        # Top Resource Bar (178, 10, 918, 38).
        panel("res_bar", (178, 10, 918, 38), CARD, [
            text("r_line", 14, 9, 890,
                 "[color=#6ef0a4]Be:{kv.beryllium}[/color]  "
                 "[color=#9ec5ff]Gr:{kv.graphite}[/color]  "
                 "[color=#e5e9f0]Si:{kv.silicon}[/color]  "
                 "[color=#ffbd68]Tu:{kv.tungsten}[/color]  "
                 "[color=#ffd37f]Pwr:+{kv.power}[/color]  "
                 "[color=#64c8ff]H2O:{kv.waterFlow}/s[/color]  "
                 "Stell:{kv.tanks}  "
                 "[color=#ff9e7d]Malis:{kv.enemyCores}/1[/color]", .56),
        ]),
        # Top Combat & Campaign Bar (240, 54, 800, 42).
        panel("combat_bar", (240, 54, 800, 42), CARD, [
            btn("b_fab", (8, 7, 128, 28), "   TankFab (30)", "tool_fab", .54),
            panel("dot_t12", (15, 17, 8, 8), GOOD, visible=False),
            btn("b_breach", (142, 7, 120, 28), "   Breach (25)", "tool_breach", .54),
            panel("dot_t13", (149, 17, 8, 8), GOOD, visible=False),
            btn("b_sel", (268, 7, 122, 28), "Select Stell [G]", "cmd_select", .52),
            btn("b_atk", (396, 7, 126, 28), "Assault Malis", "cmd_assault", .54),
            btn("b_camp", (528, 7, 130, 28), "Campaign [C]", "tog_campaign", .54),
            btn("b_guide", (664, 7, 124, 28), "Guide [L]", "tog_guide", .54),
        ]),
        # Right Aegis Build Palette (1106, 10, 162, 698).
        panel("build_bar", (1106, 10, 162, 698), CARD, [
            panel("b_acc", (158, 0, 4, 698), ACCENT),
            text("b_hdr", 10, 8, 142, "[color=#ffbd68]AEGIS BUILD · N[/color]", .64),
            text("b_tool", 10, 28, 142, "{kv.toolName}", .54),
            text("b_dir", 10, 46, 142, "Dir: {kv.dirName}", .52),
            text("b_msg", 10, 64, 142, "[color=#93aec5]{kv.buildMsg}[/color]", .48),
            panel("b_sep0", (10, 86, 142, 1), LINE),
            btn("b_t0", (10, 96, 142, 27), "   [1] Fly / Fire", "tool_fire", .54),
            panel("dot_t0", (17, 105, 8, 8), GOOD, visible=True),
            btn("b_t1", (10, 128, 142, 27), "   [2] Turbine (60)", "tool_turbine", .52),
            panel("dot_t1", (17, 137, 8, 8), GOOD, visible=False),
            btn("b_t2", (10, 159, 142, 27), "   [3] BeamNode (8)", "tool_node", .52),
            panel("dot_t2", (17, 168, 8, 8), GOOD, visible=False),
            btn("b_t3", (10, 190, 142, 27), "   [4] VentCond (60B)", "tool_vent", .50),
            panel("dot_t3", (17, 199, 8, 8), WATER, visible=False),
            btn("b_t4", (10, 221, 142, 27), "   [5] Conduit (2)", "tool_conduit", .52),
            panel("dot_t4", (17, 230, 8, 8), WATER, visible=False),
            btn("b_t5", (10, 252, 142, 27), "   [6] LiqRouter (6)", "tool_lrouter", .52),
            panel("dot_t5", (17, 261, 8, 8), WATER, visible=False),
            btn("b_t6", (10, 283, 142, 27), "   [7] LiqBridge (10)", "tool_lbridge", .52),
            panel("dot_t6", (17, 292, 8, 8), WATER, visible=False),
            btn("b_t7", (10, 314, 142, 27), "   [8] ImpactDrill", "tool_impact", .52),
            panel("dot_t7", (17, 323, 8, 8), ACCENT, visible=False),
            btn("b_t8", (10, 345, 142, 27), "   [9] Radar (60Si)", "tool_radar", .52),
            panel("dot_t8", (17, 354, 8, 8), GOOD, visible=False),
            btn("b_t9", (10, 376, 142, 27), "   [0] Tu Wall (6Tu)", "tool_tuwall", .52),
            panel("dot_t9", (17, 385, 8, 8), ACCENT, visible=False),
            btn("b_t10", (10, 407, 142, 27), "   Fwd Core (100)", "tool_core", .52),
            panel("dot_t10", (17, 416, 8, 8), GOOD, visible=False),
            btn("b_t11", (10, 438, 142, 27), "   Deconstruct", "tool_decon", .52),
            panel("dot_t11", (17, 447, 8, 8), GOOD, visible=False),
            panel("b_sep1", (10, 474, 142, 1), LINE),
            btn("b_rot", (10, 484, 142, 28), "Rotate [Q/E/R]", "tool_rot", .54),
            panel("b_sep2", (10, 520, 142, 1), LINE),
            text("b_d1", 10, 528, 142, "[color=#64c8ff]Vents: {kv.ventConds}[/color]  Liq: {kv.liquidNodes}", .48),
            text("b_d2", 10, 550, 142, "[color=#ffbd68]Drills: {kv.impactDrills}[/color]  Tu: {kv.tungstenMined}", .48),
            text("b_d3", 10, 572, 142, "[color=#6ef0a4]Radar: {kv.radarActive}[/color]  Rad: {kv.fogRadius}", .48),
            text("b_d4", 10, 594, 142, "Cores: {kv.playerCores}  TuW: {kv.tungstenWalls}", .48),
            text("b_d5", 10, 616, 142, "[color=#93aec5]Impact: 90B/60G/70S[/color]", .44),
            text("b_d6", 10, 636, 142, "[color=#93aec5]Vent: 60B/20G (3x3)[/color]", .44),
            text("b_d7", 10, 656, 142, "[color=#93aec5]Radar: 10B/50G/60S[/color]", .44),
        ]),
        # Baked translucent aegis.msav minimap aligned inside AGE Minimap2dConfig [180,108,148,148].
        control("mm_overlay", (184, 112, 140, 140),
                dict(type="texture_rect", atlas="minimap_aegis", rect=[0, 0, 128, 128], fit="stretch"),
                visible=True),
        # Bottom Status Bar (12, 628, 1084, 80).
        panel("status", (12, 628, 1084, 80), CARD, [
            panel("st_acc", (0, 0, 4, 80), WATER),
            text("st_top", 14, 8, 1056,
                 "[color=#ffbd68]{kv.packLabel}[/color]  /  H2O:{kv.waterFlow}/s  /  Tu:{kv.tungsten} (mined:{kv.tungstenMined})  /  TuWalls:{kv.tungstenWalls}  /  Radar:{kv.radarActive}  /  Fog:{kv.fogRevealed}  /  BGM:{kv.bgm}", .54),
            text("st_hint", 14, 42, 1056,
                 "[color=#64c8ff]aegis.tungsten:[/color] [color=#93aec5]Tungsten can be mined using an impact drill. This structure requires water and power.  /  P:Pause  Esc:Menu  C:Campaign  L:Guide[/color]", .48),
        ]),
        # Verbatim aegis.tungsten Guide Toast (bundle.properties:2463).
        panel("guide_toast", (356, 104, 620, 48), [.012, .022, .038, .95], [
            panel("gt_acc", (0, 0, 4, 48), WATER),
            text("gt_txt", 14, 6, 560,
                 "[color=#64c8ff]aegis.tungsten:[/color] Tungsten can be mined using an [color=#ffbd68]impact drill[/color].\nThis structure requires [color=#64c8ff]water[/color] and [color=#ffd37f]power[/color].", .47),
            btn("gt_cls", (582, 10, 28, 28), "X", "guide_close", .50),
        ], visible=False),
        # Victory Banner (lower-center, hidden until Malis core destroyed).
        panel("victory_bar", (320, 480, 640, 92), [.012, .024, .036, .97], [
            panel("v_acc", (0, 0, 640, 4), GOOD),
            text("v_title", 16, 12, 608,
                 "[color=#6ef0a4]VICTORY — SECTOR 88 AEGIS CAPTURED![/color]", .88),
            text("v_sub", 16, 50, 608,
                 "Malis Core Destroyed  /  Sector 41: Lake UNLOCKED!  /  Tu Mined: {kv.tungstenMined}  /  Stell: {kv.tanks}", .54),
        ], visible=False),
        # Campaign Modal (Sector 10 Onset -> Sector 88 Aegis -> Sector 41 Lake).
        panel("sector_modal", (330, 118, 660, 464), [.012, .020, .036, .97], [
            panel("cm_acc", (0, 0, 660, 4), ACCENT),
            text("cm_hdr", 22, 14, 520, "[color=#ffbd68]EREKIR CAMPAIGN · SECTOR TREE[/color]", .74),
            btn("cm_cls", (554, 12, 86, 28), "Close", "close_modal", .54),
            panel("cm_sep", (20, 50, 620, 1), LINE),
            panel("cm_s10", (20, 68, 196, 148), [.020, .034, .052, .98], [
                panel("cm_s10_a", (0, 0, 196, 3), GOOD),
                text("cm_s10_t", 12, 14, 172, "[color=#6ef0a4]SECTOR 10[/color]", .58),
                text("cm_s10_n", 12, 38, 172, "The Onset", .66),
                text("cm_s10_s", 12, 72, 172, "[color=#6ef0a4]CAPTURED[/color]", .54),
                text("cm_s10_d", 12, 102, 172, "[color=#93aec5]512x512 · Beryllium\nDuct / Breach / Stell[/color]", .44),
            ]),
            panel("cm_s88", (232, 68, 196, 148), [.020, .034, .052, .98], [
                panel("cm_s88_a", (0, 0, 196, 3), ACCENT),
                text("cm_s88_t", 12, 14, 172, "[color=#ffbd68]SECTOR 88[/color]", .58),
                text("cm_s88_n", 12, 38, 172, "Aegis (Active)", .66),
                text("cm_s88_s", 12, 72, 172, "[color=#ffbd68]Malis Core: {kv.enemyCores}/1[/color]", .52),
                text("cm_s88_d", 12, 102, 172, "[color=#93aec5]400x400 · Water\nImpact Drill · Tungsten[/color]", .44),
            ]),
            panel("cm_s41", (444, 68, 196, 148), [.020, .034, .052, .98], [
                panel("cm_s41_a", (0, 0, 196, 3), WATER),
                text("cm_s41_t", 12, 14, 172, "[color=#64c8ff]SECTOR 41[/color]", .58),
                text("cm_s41_n", 12, 38, 172, "Lake", .66),
                text("cm_s41_s", 12, 72, 172, "[color=#6ef0a4]{kv.lakeStatus}[/color]", .54),
                text("cm_s41_d", 12, 102, 172, "[color=#93aec5]Req: Capture Aegis\nUnlocks Ship Fab[/color]", .44),
            ]),
            panel("cm_sep2", (20, 232, 620, 1), LINE),
            text("cm_chk", 22, 244, 616, "[color=#64c8ff]AEGIS NEW TECH CHECKLIST[/color]", .58),
            text("cm_c1", 22, 274, 616, "Vent Condenser (3x3 vent + power -> 30 water/s):  {kv.ventConds}", .52),
            text("cm_c2", 22, 302, 616, "Liquid Conduit / Router / Bridge (BFS network):   {kv.liquidNodes}", .52),
            text("cm_c3", 22, 330, 616, "Impact Drill (4x4 ore + power + water -> Tu):     {kv.impactDrills}  (Tu: {kv.tungstenMined})", .52),
            text("cm_c4", 22, 358, 616, "Radar (34-tile fog reveal) & Tungsten Wall (6Tu): {kv.radarActive}  /  {kv.tungstenWalls}", .52),
            text("cm_c5", 22, 392, 616, "[color=#93aec5]MLog: beginBuild={kv.mlogBeginBuild}  ·  Malis TankFabs gate attacks until player approaches or timer expires.[/color]", .46),
            btn("cm_ok", (220, 422, 220, 30), "Back to Aegis [C]", "close_modal", .56),
        ], visible=False),
        # Paused Modal (True Pause + 3-slot Save/Load + Audio Bus Vol).
        panel("pause_modal", (360, 126, 560, 468), [.012, .020, .036, .97], [
            panel("pm_acc", (0, 0, 560, 4), ACCENT),
            text("pm_hdr", 24, 14, 512, "[color=#ffbd68]PAUSED · SECTOR 88 AEGIS ({kv.gameState})[/color]", .74),
            btn("pm_res", (32, 56, 240, 34), "Resume [Esc/P]", "resume_game", .62),
            btn("pm_rst", (288, 56, 240, 34), "Restart Sector", "restart_sector", .62),
            panel("pm_sep", (32, 104, 496, 1), LINE),
            text("pm_shdr", 32, 114, 496, "[color=#93aec5]SAVE SLOTS  /  Active Slot: {kv.activeSlot}  (persists Be/Gr/Si/Tu/Water/Radar/Lake)[/color]", .50),
            btn("pm_s1", (32, 142, 156, 32), "Save Slot 1", "save_slot_1", .58),
            btn("pm_s2", (202, 142, 156, 32), "Save Slot 2", "save_slot_2", .58),
            btn("pm_s3", (372, 142, 156, 32), "Save Slot 3", "save_slot_3", .58),
            btn("pm_l1", (32, 184, 156, 32), "Load Slot 1", "load_slot_1", .58),
            btn("pm_l2", (202, 184, 156, 32), "Load Slot 2", "load_slot_2", .58),
            btn("pm_l3", (372, 184, 156, 32), "Load Slot 3", "load_slot_3", .58),
            panel("pm_sep2", (32, 232, 496, 1), LINE),
            text("pm_mv", 32, 248, 280, "Music Volume:  {kv.volMusic}%", .58),
            btn("pm_bdn", (330, 244, 68, 28), "-25%", "vol_music_dn", .54),
            btn("pm_bup", (408, 244, 68, 28), "+25%", "vol_music_up", .54),
            text("pm_sv", 32, 288, 280, "SFX Volume:    {kv.volSfx}%", .58),
            btn("pm_sdn", (330, 284, 68, 28), "-25%", "vol_sfx_dn", .54),
            btn("pm_sup", (408, 284, 68, 28), "+25%", "vol_sfx_up", .54),
            text("pm_stat", 32, 344, 496,
                 "[color=#6ef0a4]Be:{kv.beryllium} Gr:{kv.graphite} Si:{kv.silicon} Tu:{kv.tungsten}[/color]  /  H2O:{kv.waterFlow}/s  /  Lake:{kv.lakeStatus}", .52),
            text("pm_msg", 32, 378, 496, "[color=#93aec5]{kv.buildMsg}[/color]", .52),
            btn("pm_cls", (180, 416, 200, 32), "Close [Esc]", "resume_game", .60),
        ], visible=False),
    ]
    return dict(root=panel("root", (0, 0, 1280, 720), [0, 0, 0, 0], ui),
                theme=THEME, focused_id="b_fol", strict_textures=True,
                skin=dict(modals=[]))


def _inject_unit_pages(project: Path, sprites_dir: Path, prefix: str, ts_name: str):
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
    conds = [f"tx == {x0}" if x0 == x1 else f"tx >= {x0} && tx <= {x1}",
             f"ty == {y0}" if y0 == y1 else f"ty >= {y0} && ty <= {y1}"]
    return f"    if {' && '.join(conds)} {{ return {code} }}"


def _build_aegis_helpers(msav_path: Path):
    """Export core-zone clusters and region-split aegis_tile_kind(tx, ty) from aegis.msav.

    Return codes: 0=wall/blocked, 1=open floor, 2=vent tile, 3=ore-tungsten,
                  4=ore-wall-beryllium, 5=graphitic-wall, 6=prebuilt building.
    """
    grid = load_grid(msav_path)
    w, h = grid.width, grid.height
    names = grid.names

    # 1. Core-zone clusters (exact 4x4 clusters).
    cz_cells = []
    for fy in range(h):
        for fx in range(w):
            if names[grid.floor[fy * w + fx]] == "core-zone":
                cz_cells.append((fx, h - 1 - fy))
    clusters = []
    for x, y in cz_cells:
        placed = False
        for cl in clusters:
            if any(abs(x - cx) <= 4 and abs(y - cy) <= 4 for cx, cy in cl):
                cl.append((x, y))
                placed = True
                break
        if not placed:
            clusters.append([(x, y)])
    clusters.sort(key=lambda c: (min(p[0] for p in c), min(p[1] for p in c)))
    cz_lines = ["// Auto-generated core-zone clusters from aegis.msav (Stage N)."]
    cz_lines.append("fn aegis_core_zone_cluster(tx int, ty int) int {")
    cz_meta = []
    for idx, cl in enumerate(clusters):
        x0, x1 = min(p[0] for p in cl), max(p[0] for p in cl)
        y0, y1 = min(p[1] for p in cl), max(p[1] for p in cl)
        cz_lines.append(f"    if tx >= {x0} && tx <= {x1} && ty >= {y0} && ty <= {y1} {{ return {idx} }}")
        cz_meta.append(dict(id=idx, x0=x0, x1=x1, y0=y0, y1=y1, cx=(x0 + x1 + 1) // 2, cy=(y0 + y1 + 1) // 2, tiles=len(cl)))
    cz_lines.append("    return -1")
    cz_lines.append("}")
    cz_lines.append("fn is_aegis_core_zone(tx int, ty int) bool { return aegis_core_zone_cluster(tx, ty) >= 0 }")

    # 2. Region-split tile kind functions for compact MIR & fast lookup.
    tk_lines = ["// Auto-generated playable tile map from aegis.msav (Stage N)."]
    tk_lines.append("// Codes: 0=wall/blocked, 1=open floor, 2=vent, 3=ore-tungsten, 4=ore-wall-beryllium, 5=graphitic-wall, 6=prebuilt.")
    fn_names = []
    for bidx, (x0, x1, y0, y1) in enumerate(QUERY_BOXES):
        by_code: dict[int, set[tuple[int, int]]] = {1: set(), 2: set(), 3: set(), 4: set(), 5: set(), 6: set()}
        for ay in range(y0, y1 + 1):
            fy = h - 1 - ay
            for ax in range(x0, x1 + 1):
                fi = fy * w + ax
                blk = names[grid.block[fi]]
                ov = names[grid.overlay[fi]]
                fl = names[grid.floor[fi]]
                if ov == "ore-tungsten" and blk == "air":
                    by_code[3].add((ax, ay))
                elif ov == "ore-wall-beryllium":
                    by_code[4].add((ax, ay))
                elif blk == "graphitic-wall":
                    by_code[5].add((ax, ay))
                elif blk != "air":
                    if grid.building[fi] > 0:
                        by_code[6].add((ax, ay))
                elif "vent" in fl:
                    by_code[2].add((ax, ay))
                else:
                    by_code[1].add((ax, ay))
        fname = f"aegis_tk_box_{bidx}"
        fn_names.append((fname, x0, x1, y0, y1))
        tk_lines.append(f"fn {fname}(tx int, ty int) int {{")
        for code in (3, 4, 5, 2, 6, 1):
            for r in _greedy_rects(by_code[code]):
                tk_lines.append(_emit_rect_if(*r, code))
        tk_lines.append("    return 0")
        tk_lines.append("}")
    tk_lines.append("fn aegis_tile_kind(tx int, ty int) int {")
    for fname, x0, x1, y0, y1 in fn_names:
        tk_lines.append(f"    if tx >= {x0} && tx <= {x1} && ty >= {y0} && ty <= {y1} {{ return {fname}(tx, ty) }}")
    tk_lines.append("    return 1")
    tk_lines.append("}")

    return "\n".join(cz_lines) + "\n\n" + "\n".join(tk_lines) + "\n", cz_meta


def _save_minimap_png(path: Path, msav_path: Path, cores: list[dict]) -> dict:
    grid = load_grid(msav_path)
    w, h = grid.width, grid.height
    names = grid.names
    side = 128
    img = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    px = img.load()
    for my in range(side):
        ay = int((my + 0.5) * h / side)
        fy = h - 1 - min(h - 1, ay)
        for mx in range(side):
            ax = int((mx + 0.5) * w / side)
            fi = fy * w + min(w - 1, ax)
            blk = names[grid.block[fi]]
            ov = names[grid.overlay[fi]]
            fl = names[grid.floor[fi]]
            if ov == "ore-tungsten":
                px[mx, my] = (255, 195, 100, 210)
            elif "vent" in fl:
                px[mx, my] = (100, 200, 255, 180)
            elif fl == "molten-slag":
                px[mx, my] = (255, 120, 48, 165)
            elif blk == "air" or grid.building[fi] > 0:
                px[mx, my] = (158, 140, 112, 100)
    for c in cores:
        cx = int(c["age"][0] * side / w)
        cy = int(c["age"][1] * side / h)
        col = (255, 211, 127, 235) if c["team"] == 1 else (235, 90, 165, 235)
        for dy in (-2, -1, 0, 1, 2):
            for dx in (-2, -1, 0, 1, 2):
                xx, yy = cx + dx, cy + dy
                if 0 <= xx < side and 0 <= yy < side:
                    px[xx, yy] = col
    img.save(path, format="PNG")
    return dict(
        id="minimap_aegis",
        path=path.name,
        width=side,
        height=side,
        sha256=sha256(path.read_bytes()).hexdigest(),
    )


def build(assets_root: Path, out: Path, limit: int = 4096) -> Path:
    if out.exists():
        raise FileExistsError(out)
    msav = assets_root / "maps/erekir/aegis.msav"
    data = extract_erekir_map(msav, "Aegis")
    project = out / "project"
    project.mkdir(parents=True, exist_ok=False)

    blank_img = Image.new("RGBA", (4, 4), (0, 0, 0, 0))
    blank_path = project / "blank.png"
    blank_img.save(blank_path, format="PNG")
    blank_doc = dict(id="blank", path=blank_path.name, width=4, height=4,
                     sha256=sha256(blank_path.read_bytes()).hexdigest())

    shadow_doc = _save_alpha_map(project / "shadow_map.png", data.width, data.height, data.shadow_mask, 2048)
    dark_doc = _save_alpha_map(project / "dark_map.png", data.width, data.height, data.dark_alpha, 2048)

    ts4096, _atl4096, ids4096, meta4 = build_tileset(
        project, assets_root / "sprites", "main", 4096,
        shadow_doc, dark_doc, blank_doc, data.width, data.height, max_edge_opt=True,
    )
    ts2048, _atl2048, ids2048, meta2 = build_tileset(
        project, assets_root / "sprites/fallback", "fallback", 2048,
        shadow_doc, dark_doc, blank_doc, data.width, data.height, max_edge_opt=False,
    )
    main_regs = _inject_unit_pages(project, assets_root / "sprites", "main", ts4096)
    fb_regs = _inject_unit_pages(project, assets_root / "sprites/fallback", "fallback", ts2048)

    fog_img = Image.new("RGBA", (4, 4), (8, 10, 16, 224))
    fog_path = project / "fog_shroud.png"
    fog_img.save(fog_path, format="PNG")
    fog_doc = dict(id="fog_shroud", path=fog_path.name, width=4, height=4,
                   sha256=sha256(fog_path.read_bytes()).hexdigest())
    minimap_doc = _save_minimap_png(project / "minimap_aegis.png", msav, data.cores)

    empty_ids, fog_ids = [], []
    for ts_name in (ts4096, ts2048):
        ts_p = project / ts_name
        ts_d = json.loads(ts_p.read_bytes())
        ts_d["atlases"].extend([fog_doc, minimap_doc])
        eid = max(t["id"] for t in ts_d["tiles"]) + 1
        ts_d["tiles"].append(dict(id=eid, name="__empty", atlas="blank", rect=[0, 0, 4, 4], solid=False))
        fid = eid + 1
        ts_d["tiles"].append(dict(
            id=fid, name="__fog_unseen", atlas="fog_shroud", rect=[0, 0, 4, 4],
            solid=False, size_world=[float(FOG_CELL), float(FOG_CELL)],
            anchor=[0.5 / FOG_CELL, 0.5 / FOG_CELL],
        ))
        write(ts_p, ts_d)
        empty_ids.append(eid)
        fog_ids.append(fid)
    empty_tile_id = empty_ids[0]
    fog_tile_id = fog_ids[0]

    build_tilemap(project, "map_4096.tilemap.json", ts4096, data, ids4096)
    build_tilemap(project, "map_2048.tilemap.json", ts2048, data, ids2048)

    player_core = next(c for c in data.cores if c["team"] == 1)
    eye = [float(player_core["age"][0]), float(player_core["age"][1])]

    fog_cells = []
    initial_cleared = 0
    for gy in range(FOG_GRID_Y[0], FOG_GRID_Y[1] + 1):
        cy = gy * FOG_CELL + FOG_CELL * 0.5
        for gx in range(FOG_GRID_X[0], FOG_GRID_X[1] + 1):
            cx = gx * FOG_CELL + FOG_CELL * 0.5
            if (cx - eye[0]) ** 2 + (cy - eye[1]) ** 2 <= FOG_START_RADIUS ** 2:
                initial_cleared += 1
            else:
                fog_cells.append(dict(x=gx * FOG_CELL, y=gy * FOG_CELL, tile_id=fog_tile_id))
    fog_layer_doc = {"name": "fog", "pass": "canopy", "order": 95, "visible": True, "cells": fog_cells}
    for tm_name in ("map_4096.tilemap.json", "map_2048.tilemap.json"):
        tm_p = project / tm_name
        tm_d = json.loads(tm_p.read_bytes())
        tm_d["layers"].append(fog_layer_doc)
        tm_p.write_bytes(json.dumps(tm_d, separators=(",", ":")).encode("utf8"))

    tm4_layers = [ly["name"] for ly in json.loads((project / "map_4096.tilemap.json").read_bytes())["layers"]]
    fog_layer_idx = tm4_layers.index("fog")
    bldg_layers = dict(
        base=tm4_layers.index("bldg_base"),
        top=tm4_layers.index("bldg_top"),
        team=tm4_layers.index("bldg_team"),
    )

    # Copy audio assets.
    sound_map: dict[str, str] = {}
    audio_sha: dict[str, str] = {}
    for skey, rel in SOUND_ASSETS.items():
        src_aud = assets_root / rel
        dst_aud = project / "audio" / rel
        dst_aud.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src_aud, dst_aud)
        sound_map[skey] = f"audio/{rel}"
        audio_sha[skey] = sha256(dst_aud.read_bytes()).hexdigest()

    circ_reg = main_regs["circle"]
    particles_doc = [
        dict(id="fx_dust", preset="soil_burst", atlas=circ_reg["atlas"],
             rect=circ_reg["rect"], origin=eye, box_extents=[0.35, 0.35], rate=0.0, seed=3601),
        dict(id="fx_spark", preset="water_splash", atlas=circ_reg["atlas"],
             rect=circ_reg["rect"], origin=eye, box_extents=[0.25, 0.25], rate=0.0, seed=3602),
        dict(id="fx_explode", preset="fireflies", atlas=circ_reg["atlas"],
             rect=circ_reg["rect"], origin=eye, box_extents=[1.3, 1.3], rate=0.0, seed=3603),
    ]

    aegis_helpers, core_zone_clusters = _build_aegis_helpers(msav)
    helpers = [
        f"fn device_limit() int {{ return {limit} }}\n",
        f'fn layer_bldg_base() str {{ return "{bldg_layers["base"]}" }}\n',
        f'fn layer_bldg_top() str {{ return "{bldg_layers["top"]}" }}\n',
        f'fn layer_bldg_team() str {{ return "{bldg_layers["team"]}" }}\n',
        f'fn layer_fog() str {{ return "{fog_layer_idx}" }}\n',
        f'fn tile_empty_id() str {{ return "{empty_tile_id}" }}\n',
        _rect_fn("reg_evoke", main_regs["evoke"], fb_regs["evoke"]),
        _rect_fn("reg_evoke_cell", main_regs["evoke-cell"], fb_regs["evoke-cell"]),
        _rect_fn("reg_shadow", main_regs["circle-shadow"], fb_regs["circle-shadow"]),
        _rect_fn("reg_bullet", main_regs["bullet"], fb_regs["bullet"]),
        _rect_fn("reg_laser", main_regs["laser"], fb_regs["laser"]),
        _rect_fn("reg_laser_w", main_regs["laser-white"], fb_regs["laser-white"]),
        _rect_fn("reg_white", main_regs["white"], fb_regs["white"]),
        _rect_fn("reg_circle", main_regs["circle"], fb_regs["circle"]),
        _rect_fn("reg_shell", main_regs["shell"], fb_regs["shell"]),
        _rect_fn("reg_missile", main_regs["missile"], fb_regs["missile"]),
        _rect_fn("reg_rubble4", main_regs["rubble-4-0"], fb_regs["rubble-4-0"]),
        _rect_fn("reg_scorch", main_regs["scorch-1-0"], fb_regs["scorch-1-0"]),
        _rect_fn("reg_core_base", main_regs["core-bastion"], fb_regs["core-bastion"]),
        _rect_fn("reg_core_team", main_regs["core-bastion-team-sharded"], fb_regs["core-bastion-team-sharded"]),
        _rect_fn("reg_turb", main_regs["turbine-condenser"], fb_regs["turbine-condenser"]),
        _rect_fn("reg_turb_rot", main_regs["turbine-condenser-rotator"], fb_regs["turbine-condenser-rotator"]),
        _rect_fn("reg_node", main_regs["beam-node"], fb_regs["beam-node"]),
        _rect_fn("reg_vent_bot", main_regs["vent-condenser-bottom"], fb_regs["vent-condenser-bottom"]),
        _rect_fn("reg_vent_rot", main_regs["vent-condenser-rotator"], fb_regs["vent-condenser-rotator"]),
        _rect_fn("reg_vent_top", main_regs["vent-condenser"], fb_regs["vent-condenser"]),
        _rect_fn("reg_water", main_regs["liquid-water"], fb_regs["liquid-water"]),
        _rect_fn("reg_conduit", main_regs["reinforced-conduit-top-0"], fb_regs["reinforced-conduit-top-0"]),
        _rect_fn("reg_lrouter_bot", main_regs["reinforced-liquid-router-bottom"], fb_regs["reinforced-liquid-router-bottom"]),
        _rect_fn("reg_lrouter", main_regs["reinforced-liquid-router"], fb_regs["reinforced-liquid-router"]),
        _rect_fn("reg_lbridge", main_regs["reinforced-bridge-conduit"], fb_regs["reinforced-bridge-conduit"]),
        _rect_fn("reg_lbridge_span", main_regs["reinforced-bridge-conduit-bridge"], fb_regs["reinforced-bridge-conduit-bridge"]),
        _rect_fn("reg_impact", main_regs["impact-drill"], fb_regs["impact-drill"]),
        _rect_fn("reg_impact_top", main_regs["impact-drill-top"], fb_regs["impact-drill-top"]),
        _rect_fn("reg_item_tu", main_regs["item-tungsten"], fb_regs["item-tungsten"]),
        _rect_fn("reg_radar_base", main_regs["radar-base"], fb_regs["radar-base"]),
        _rect_fn("reg_radar", main_regs["radar"], fb_regs["radar"]),
        _rect_fn("reg_tuwall", main_regs["tungsten-wall"], fb_regs["tungsten-wall"]),
        _rect_fn("reg_fab", main_regs["tank-fabricator"], fb_regs["tank-fabricator"]),
        _rect_fn("reg_fab_top", main_regs["tank-fabricator-top"], fb_regs["tank-fabricator-top"]),
        _rect_fn("reg_stell", main_regs["stell"], fb_regs["stell"]),
        _rect_fn("reg_stell_treads", main_regs["stell-treads"], fb_regs["stell-treads"]),
        _rect_fn("reg_stell_weapon", main_regs["stell-weapon"], fb_regs["stell-weapon"]),
        _rect_fn("reg_breach_base", main_regs["reinforced-block-3"], fb_regs["reinforced-block-3"]),
        _rect_fn("reg_breach", main_regs["breach"], fb_regs["breach"]),
        _rect_fn("reg_breach_heat", main_regs["breach-heat"], fb_regs["breach-heat"]),
        aegis_helpers,
    ]
    script_text = (HERE / "aegis_play.at").read_text(encoding="utf8") + "\n" + "\n".join(helpers)
    (project / "aegis_play.at").write_bytes(script_text.encode("utf8"))

    initial_zone = "aegis_4096" if limit >= 4096 else "aegis_2048"
    initial_map = "map_4096.tilemap.json" if limit >= 4096 else "map_2048.tilemap.json"

    write(project / "project.json", dict(
        schema="age.game2d/2",
        title="Autustry · Sector 88: Aegis (Stage N · Water / Impact Drill / Tungsten / Radar)",
        viewport=[1280, 720],
        base_viewport=[1280, 720],
        stretch_mode="canvas_items",
        stretch_aspect="keep",
        tilemap=initial_map,
        initial_map=initial_zone,
        zones=dict(
            aegis_4096=dict(
                tilemap="map_4096.tilemap.json",
                browse_camera=True,
                camera_bounds=[0, 0, data.width, data.height],
                spawn=eye,
            ),
            aegis_2048=dict(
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
        save_dir="saves",
        minimap=dict(
            enabled=True,
            illustrated=False,
            anchor_px=[180.0, 108.0, 148.0, 148.0],
            show_enemies=True,
            show_npcs=True,
            show_plots=False,
            show_nodes=True,
        ),
        ui_tree=interface(),
        sandbox_scripts=True,
        auto_scripts=dict(node_scripts=[dict(
            node_name="AegisPlayCtrl",
            script="aegis_play.at",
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
        stage="N",
        sector="aegis",
        sector_id=88,
        map_size=[data.width, data.height],
        source_sha256=data.source_sha256,
        floors=data.counts["floors"],
        overlays=data.counts["overlays"],
        building_centers=data.counts["building_centers"],
        cores=data.cores,
        core_zone_clusters=core_zone_clusters,
        next_sector="lake",
        java_source_ref="40da0047a1",
        dialogs=["sector_modal", "pause_modal"],
        injected_limit=limit,
        initial_zone=initial_zone,
        spawn=eye,
        fog=dict(layer_index=fog_layer_idx, cell_size=FOG_CELL, shrouded=len(fog_cells), initial_revealed=initial_cleared, tile_id=fog_tile_id),
        minimap=dict(atlas="minimap_aegis", anchor_px=[180, 108, 148, 148], sha256=minimap_doc["sha256"]),
        sound_assets=sound_map,
        sound_sha256=audio_sha,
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
