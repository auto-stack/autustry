"""Build the Stage B+C playable The Onset (512x512 + Evoke ship + Build/Economy) project."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
import zlib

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
    "shell", "missile", "rubble-4-0", "scorch-1-0", "block-select", "circle", "white",
    "core-bastion", "core-bastion-team-sharded", "core-bastion-thruster1", "core-bastion-thruster2",
    "launchpod", "laser-white",
]

HUD_ICON_SPECS = [
    ("duct", "block-duct-full"),
    ("router", "block-duct-router-full"),
    ("bridge", "block-duct-bridge-full"),
    ("bore", "block-plasma-bore-full"),
    ("crusher", "block-cliff-crusher-full"),
    ("turbine", "block-turbine-condenser-full"),
    ("node", "beam-node"),
    ("wall", "beryllium-wall"),
    ("furnace", "block-silicon-arc-furnace-full"),
    ("fab", "block-tank-fabricator-full"),
    ("breach", "block-breach-full"),
]

# Category cards shown in PlacementFragment-style Stage K build palette modal.
CAT_TABS = [
    (0, "Distrib", [
        (0, "Duct", "1x1 · 1 Be", "Transports items", "tool_duct"),
        (1, "Router", "1x1 · 3 Be", "Round-robin split", "tool_router"),
        (2, "Bridge", "1x1 · 5 Be", "2-4 tile overpass", "tool_bridge"),
    ]),
    (1, "Prod", [
        (3, "Plasma Bore", "2x2 · 40 Be", "Mines wall ores", "tool_bore"),
        (4, "Cliff Crusher", "2x2 · 10 Be", "Crushes sand", "tool_crusher"),
    ]),
    (2, "Power", [
        (5, "Turbine", "3x3 · 60 Be", "+60 Pwr on vent", "tool_turbine"),
        (6, "Beam Node", "1x1 · 8 Be", "10-tile power beam", "tool_node"),
    ]),
    (3, "Defense", [
        (7, "Be Wall", "1x1 · 6 Be", "Blocks fire", "tool_wall"),
    ]),
    (4, "Craft", [
        (8, "Arc Furnace", "3x3 · 20 Be", "Gr+Sa -> Silicon", "tool_furnace"),
    ]),
    (5, "Units", [
        (9, "Tank Fab", "3x3 · 30 Be", "10Be+10Si -> Stell", "tool_fab"),
    ]),
    (6, "Turret", [
        (10, "Breach", "3x3 · 25 Be", "85dmg · 15t · 2Be", "tool_breach"),
    ]),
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
    "sfx_core_land": "sounds/coreLand.ogg",
    "sfx_loop_drill": "sounds/loopDrill.ogg",
    "sfx_loop_smelter": "sounds/loopSmelter.ogg",
    "sfx_loop_hum": "sounds/loopHum.ogg",
    "sfx_loop_steam": "sounds/loopSteam.ogg",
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
            dict(button("b_pause", (12, 583, 73, 21), "Pause [P]", "tog_pause"), font_scale=.52, min_size=[73, 21]),
            dict(button("b_menu", (91, 583, 73, 21), "Menu", "open_pause_menu"), font_scale=.54, min_size=[73, 21]),
        ]),
        # Top-center Core Resource Bar (Stage C+D + Stage I Save/Load).
        panel("res_bar", (240, 12, 800, 38), CARD, [
            text("r_line", 14, 9, 626,
                 "[color=#6ef0a4]Be: {kv.beryllium}[/color]  "
                 "[color=#9ec5ff]Gr: {kv.graphite}[/color]  "
                 "[color=#e5e9f0]Si: {kv.silicon}[/color]  "
                 "[color=#ffd37f]Pwr: +{kv.power} (L:{kv.powerLinks})[/color]  "
                 "Mined: {kv.mined}  Smelt: {kv.smelted}", .60),
            dict(button("b_save", (648, 6, 68, 26), "Save", "save_game"), font_scale=.62, min_size=[68, 26]),
            dict(button("b_load", (722, 6, 68, 26), "Load", "load_game"), font_scale=.62, min_size=[68, 26]),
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
            text("b_hdr", 12, 8, 160, "[color=#ffbd68]BUILD · STAGE M[/color]", .70),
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
            dict(button("b_mm", (12, 553, 77, 23), "  Map", "tog_minimap"), font_scale=.58, min_size=[77, 23]),
            panel("dot_mm", (17, 561, 7, 7), GOOD, visible=True),
            dict(button("b_fog", (95, 553, 73, 23), "  Fog", "tog_fog"), font_scale=.58, min_size=[73, 23]),
            panel("dot_fog", (100, 561, 7, 7), GOOD, visible=True),
            dict(button("b_box", (12, 581, 160, 23), "   Box Sel [B]", "cmd_box"), font_scale=.60, min_size=[160, 23]),
            panel("dot_t15", (20, 589, 7, 7), GOOD, visible=False),
        ]),
        # Translucent onset.msav terrain overlay aligned inside AGE Minimap2dConfig [196,112,148,148] (4px inner offset: 2px margin + 2px TextureRect inset).
        control("mm_overlay", (200, 116, 140, 140),
                dict(type="texture_rect", atlas="minimap_onset", rect=[0, 0, 128, 128], fit="stretch"),
                visible=True),
        panel("status", (200, 628, 980, 80), CARD, [
            text("st_top", 14, 8, 952,
                 "[color=#ffbd68]{kv.packLabel}[/color]  /  Be:{kv.beryllium} Gr:{kv.graphite} Si:{kv.silicon}  /  Stell:{kv.tanks}  /  Malis:{kv.enemyCores}/2  /  Fog:{kv.fogRevealed}  /  CTE:{kv.cteLive}  /  BGM:{kv.bgm}", .56),
            text("st_hint", 14, 42, 952,
                 "[color=#6ef0a4]Obj {kv.mlogStep}/5: {kv.mlogObj}[/color]  /  [color=#93aec5]P:Pause  Esc:Menu  O:Settings  J:Obj  N:Map  H:Fab  T:Breach  V:Core  F5/F9:S/L[/color]", .52),
        ]),
        # Lightweight non-blocking top banner shown when paused via [P] without modal.
        panel("paused_banner", (470, 112, 340, 34), [.020, .032, .052, .94], [
            panel("pb_acc", (0, 0, 340, 3), ACCENT),
            text("pb_txt", 12, 8, 316, "[color=#ffbd68]PAUSED · [P] RESUME · [ESC] MENU[/color]", .56, True),
        ], visible=False),
        # Stage J: PausedDialog (mirrors mindustry.ui.dialogs.PausedDialog).
        panel("pause_modal", (360, 116, 560, 488), [.012, .020, .036, .97], [
            panel("pm_acc", (0, 0, 560, 4), ACCENT),
            text("pm_hdr", 24, 14, 512, "[color=#ffbd68]PAUSED · THE ONSET  ({kv.gameState})[/color]", .80, True),
            dict(button("pm_resume", (32, 56, 240, 34), "Resume [Esc]", "resume_game"), font_scale=.68, min_size=[240, 34]),
            dict(button("pm_obj", (288, 56, 240, 34), "Sector Objective [J]", "open_objective"), font_scale=.68, min_size=[240, 34]),
            dict(button("pm_set", (32, 100, 240, 34), "Settings [O]", "open_settings"), font_scale=.68, min_size=[240, 34]),
            dict(button("pm_rst", (288, 100, 240, 34), "Restart Sector", "restart_sector"), font_scale=.68, min_size=[240, 34]),
            panel("pm_sep", (32, 146, 496, 1), LINE),
            text("pm_shdr", 32, 152, 496, "[color=#93aec5]SAVE SLOTS  /  Active Slot: {kv.activeSlot}  /  F5 Quick Save  ·  F9 Quick Load[/color]", .54),
            dict(button("pm_s1", (32, 176, 156, 32), "Save Slot 1", "save_slot_1"), font_scale=.62, min_size=[156, 32]),
            dict(button("pm_s2", (202, 176, 156, 32), "Save Slot 2", "save_slot_2"), font_scale=.62, min_size=[156, 32]),
            dict(button("pm_s3", (372, 176, 156, 32), "Save Slot 3", "save_slot_3"), font_scale=.62, min_size=[156, 32]),
            dict(button("pm_l1", (32, 218, 156, 32), "Load Slot 1", "load_slot_1"), font_scale=.62, min_size=[156, 32]),
            dict(button("pm_l2", (202, 218, 156, 32), "Load Slot 2", "load_slot_2"), font_scale=.62, min_size=[156, 32]),
            dict(button("pm_l3", (372, 218, 156, 32), "Load Slot 3", "load_slot_3"), font_scale=.62, min_size=[156, 32]),
            panel("pm_sep2", (32, 266, 496, 1), LINE),
            text("pm_stat", 32, 282, 496,
                 "[color=#6ef0a4]Be:{kv.beryllium}[/color]  [color=#9ec5ff]Gr:{kv.graphite}[/color]  "
                 "[color=#e5e9f0]Si:{kv.silicon}[/color]  /  Pwr:+{kv.power}  /  Stell:{kv.tanks}", .60, True),
            text("pm_objt", 32, 318, 496, "Obj {kv.mlogStep}/5: {kv.mlogObj}   /   Malis Cores: {kv.enemyCores}/2", .58, True),
            text("pm_msg", 32, 356, 496, "[color=#93aec5]{kv.buildMsg}[/color]", .58, True),
            dict(button("pm_quit", (140, 424, 280, 36), "Quit to Main Menu", "quit_to_menu"), font_scale=.68, min_size=[280, 36]),
        ], visible=False),
        # Stage J: SettingsMenuDialog (kept at exact Stage J coords; minimap hides while open to resolve N-02).
        panel("settings_modal", (310, 116, 660, 488), [.012, .020, .036, .97], [
            panel("st_acc", (0, 0, 660, 4), ACCENT),
            text("st_hdr", 24, 14, 612, "[color=#ffbd68]SETTINGS · AUDIO / GRAPHICS / CONTROLS[/color]", .76, True),
            text("st_mv", 32, 66, 310, "Master Volume:  {kv.volMaster}%", .64),
            dict(button("st_mdn", (360, 62, 64, 28), "-25%", "vol_master_dn"), font_scale=.58, min_size=[64, 28]),
            dict(button("st_mup", (434, 62, 64, 28), "+25%", "vol_master_up"), font_scale=.58, min_size=[64, 28]),
            text("st_bv", 32, 102, 310, "Music Volume:   {kv.volMusic}%", .64),
            dict(button("st_bdn", (360, 98, 64, 28), "-25%", "vol_music_dn"), font_scale=.58, min_size=[64, 28]),
            dict(button("st_bup", (434, 98, 64, 28), "+25%", "vol_music_up"), font_scale=.58, min_size=[64, 28]),
            text("st_sv", 32, 138, 310, "SFX Volume:     {kv.volSfx}%", .64),
            dict(button("st_sdn", (360, 134, 64, 28), "-25%", "vol_sfx_dn"), font_scale=.58, min_size=[64, 28]),
            dict(button("st_sup", (434, 134, 64, 28), "+25%", "vol_sfx_up"), font_scale=.58, min_size=[64, 28]),
            panel("st_sep1", (24, 178, 612, 1), LINE),
            text("st_ghdr", 24, 184, 612, "[color=#ffbd68]GRAPHICS & ATLAS PACK[/color]", .58),
            dict(button("st_fog", (24, 204, 144, 30), "Fog: {kv.l_fog}", "tog_fog"), font_scale=.58, min_size=[144, 30]),
            dict(button("st_dk", (178, 204, 144, 30), "Dark: {kv.l_dark}", "tog_dark"), font_scale=.58, min_size=[144, 30]),
            dict(button("st_mm", (332, 204, 144, 30), "Map: {kv.minimap}", "tog_minimap"), font_scale=.58, min_size=[144, 30]),
            dict(button("st_p4", (486, 204, 72, 30), "4096", "pack_4096"), font_scale=.58, min_size=[72, 30]),
            dict(button("st_p2", (566, 204, 72, 30), "2048", "pack_2048"), font_scale=.58, min_size=[72, 30]),
            panel("st_sep2", (24, 248, 612, 1), LINE),
            text("st_chdr", 24, 256, 612, "[color=#ffbd68]CONTROLS (Binding.java -> AGE 2D)[/color]", .58),
            text("st_c1", 24, 286, 612, "[color=#93aec5]WASD: Fly  /  LMB: Fire, Build, Move  /  RMB or U: Decon/Cancel  /  Q/E/R: Rotate[/color]", .52),
            text("st_c2", 24, 314, 612, "[color=#93aec5]1-9: Build  /  H: TankFab  /  T: Breach  /  M: Mine  /  G: Select All  /  B: Box Select[/color]", .52),
            text("st_c3", 24, 342, 612, "[color=#93aec5]P: Pause  /  Esc: Menu/Back  /  O: Settings  /  J: Objective  /  N: Minimap  /  V: Core  /  F5/F9: S/L[/color]", .52),
            text("st_c4", 24, 376, 612, "[color=#6ef0a4]Note: Space shares interact with [E] in prebuilt AGE 2D; use [P] or [Esc] for pause.[/color]", .50),
            dict(button("st_back", (220, 430, 220, 34), "Back [Esc]", "close_submodal"), font_scale=.66, min_size=[220, 34]),
        ], visible=False),
        # Stage J: Sector Objective Modal (kept at exact Stage J coords; minimap hides while open to resolve N-02).
        panel("objective_modal", (330, 150, 620, 400), [.012, .020, .036, .97], [
            panel("ob_acc", (0, 0, 620, 4), GOOD),
            text("ob_hdr", 24, 16, 572, "[color=#6ef0a4]SECTOR 10 · THE ONSET (EREKIR)[/color]", .78, True),
            text("ob_desc", 24, 62, 572, "Commence the conquest of Erekir. Gather resources, produce units, and begin researching technology.", .56),
            panel("ob_sep", (24, 114, 572, 1), LINE),
            text("ob_cur", 24, 128, 572, "[color=#ffbd68]Current: Obj {kv.mlogStep}/5 — {kv.mlogObj}[/color]", .62),
            text("ob_flg", 24, 164, 572, "MLog Flags: {kv.mlogFlags}   /   Raiders: {kv.mlogRaiders}   /   Cores: {kv.enemyCores}/2", .56),
            text("ob_g1", 24, 210, 572, "[color=#93aec5]1. Build Turbine Condenser on 3x3 vent (+60 Pwr).[/color]", .54),
            text("ob_g2", 24, 238, 572, "[color=#93aec5]2. Connect Beam Nodes, build Plasma Bore & Ducts for Be/Gr.[/color]", .54),
            text("ob_g3", 24, 266, 572, "[color=#93aec5]3. Place Breach turret (ammo=Be) & TankFab (Be+Si -> Stell).[/color]", .54),
            text("ob_g4", 24, 294, 572, "[color=#93aec5]4. Use [G]/[B] RTS orders to destroy both Malis Cores.[/color]", .54),
            dict(button("ob_back", (200, 340, 220, 34), "Close [Esc]", "close_submodal"), font_scale=.66, min_size=[220, 34]),
        ], visible=False),
        # Stage J: Full-screen MenuFragment overlay (GameState.State.menu).
        panel("menu_modal", (0, 0, 1280, 720), [.010, .016, .028, .97], [
            panel("mm_rail", (64, 140, 300, 440), [.016, .026, .044, .98], [
                panel("mm_acc", (0, 0, 4, 440), ACCENT),
                text("mm_title", 24, 18, 252, "[color=#ffbd68]AUTUSTRY[/color]", 1.15),
                text("mm_sub", 24, 62, 252, "[color=#93aec5]Mindustry 40da0047a1 · Erekir[/color]", .56),
                dict(button("mm_play", (24, 96, 252, 42), "Continue · The Onset", "menu_play"), font_scale=.68, min_size=[252, 42]),
                dict(button("mm_new", (24, 150, 252, 38), "New Sector (Reset)", "restart_sector"), font_scale=.64, min_size=[252, 38]),
                dict(button("mm_l1", (24, 200, 252, 34), "Load Slot 1", "load_slot_1"), font_scale=.60, min_size=[252, 34]),
                dict(button("mm_l2", (24, 242, 252, 34), "Load Slot 2", "load_slot_2"), font_scale=.60, min_size=[252, 34]),
                dict(button("mm_l3", (24, 284, 252, 34), "Load Slot 3", "load_slot_3"), font_scale=.60, min_size=[252, 34]),
                dict(button("mm_set", (24, 336, 252, 38), "Settings [O]", "open_settings_from_menu"), font_scale=.64, min_size=[252, 38]),
                dict(button("mm_intro", (24, 382, 252, 28), "Replay Intro", "intro_play"), font_scale=.56, min_size=[252, 28]),
                text("mm_msg", 24, 416, 252, "[color=#6ef0a4]{kv.buildMsg}[/color]", .50),
            ]),
            panel("mm_card", (420, 140, 780, 440), [.016, .026, .044, .98], [
                panel("mmc_acc", (0, 0, 780, 4), GOOD),
                text("mmc_hdr", 28, 22, 720, "[color=#6ef0a4]EREKIR CAMPAIGN · SECTOR 10: THE ONSET[/color]", .80),
                text("mmc_desc", 28, 68, 490, "Commence the conquest of Erekir. Gather resources, produce units, and begin researching technology.", .58),
                text("mmc_s1", 28, 152, 490, "Atlas Pack:  {kv.packLabel}", .60),
                text("mmc_s2", 28, 186, 490, "Resources:   Be {kv.beryllium}  /  Gr {kv.graphite}  /  Si {kv.silicon}", .60),
                text("mmc_s3", 28, 220, 490, "Progress:    Obj {kv.mlogStep}/5 — {kv.mlogObj}", .58),
                text("mmc_s4", 28, 254, 490, "Active Slot: {kv.activeSlot}   /   Malis Cores: {kv.enemyCores}/2", .58),
                text("mmc_s5", 28, 326, 490, "[color=#93aec5]Press Continue or [Esc] to return to the battlefield.[/color]", .54),
                panel("mm_prev_bg", (532, 112, 220, 220), [.008, .012, .020, 1.0], [
                    panel("mm_prev_top", (0, 0, 220, 2), GOOD),
                    control("mm_preview", (8, 8, 204, 204),
                            dict(type="texture_rect", atlas="minimap_onset", rect=[0, 0, 128, 128], fit="contain"),
                            visible=True),
                ]),
            ]),
        ], visible=False),
        # Stage K/L: Bottom-left Build HUD dock (open space under left rail, left of status bar).
        panel("hud_dock", (12, 628, 176, 80), CARD, [
            panel("hd_acc", (0, 0, 4, 80), GOOD),
            dict(button("b_hud", (12, 10, 152, 30), "Build HUD [Z]", "tog_palette"), font_scale=.62, min_size=[152, 30]),
            dict(button("b_guide", (12, 46, 84, 24), "Guide [L]", "tog_guide"), font_scale=.52, min_size=[84, 24]),
            dict(button("b_intro", (102, 46, 62, 24), "Intro", "intro_play"), font_scale=.52, min_size=[62, 24]),
        ]),
        # Stage K/L: Selected-block Cost & Stats Card (bottom-right clear of core & existing bars).
        panel("cost_card", (806, 486, 266, 132), [.014, .024, .040, .96], [
            panel("cc_acc", (0, 0, 266, 3), ACCENT),
            text("cc_hdr", 12, 10, 242, "[color=#ffbd68]{kv.costTitle}[/color]", .64),
            text("cc_sz", 12, 34, 242, "[color=#93aec5]{kv.costMeta}[/color]", .50),
            text("cc_cost", 12, 56, 242, "{kv.costItems}", .52),
            text("cc_stat", 12, 78, 242, "[color=#e5e9f0]{kv.costStat}[/color]", .48),
            text("cc_ok", 12, 102, 242, "{kv.costOk}", .48),
        ], visible=False),
        # Stage K: Building Inspect / Configuration Popup (Block.buildConfiguration).
        panel("inspect_panel", (356, 466, 442, 152), [.014, .024, .040, .97], [
            panel("ip_acc", (0, 0, 442, 3), GOOD),
            text("ip_hdr", 16, 10, 410, "[color=#ffbd68]{kv.inspTitle}[/color]", .68),
            text("ip_s1", 16, 38, 410, "{kv.inspStat1}", .54),
            text("ip_s2", 16, 60, 410, "{kv.inspStat2}", .54),
            text("ip_s3", 16, 82, 410, "[color=#93aec5]{kv.inspStat3}[/color]", .50),
            dict(button("ip_rot", (16, 108, 104, 28), "Rotate [R]", "insp_rotate"), font_scale=.56, min_size=[104, 28]),
            dict(button("ip_tog", (128, 108, 122, 28), "{kv.inspTogLbl}", "insp_toggle"), font_scale=.54, min_size=[122, 28]),
            dict(button("ip_del", (258, 108, 86, 28), "Decon", "insp_decon"), font_scale=.56, min_size=[86, 28]),
            dict(button("ip_cls", (352, 108, 74, 28), "Close", "insp_close"), font_scale=.56, min_size=[74, 28]),
        ], visible=False),
        # Stage K: Categorized Icon Build Palette (PlacementFragment.java).
        panel("cat_palette_modal", (356, 124, 712, 336), [.012, .020, .036, .97], [
            panel("cp_acc", (0, 0, 712, 4), ACCENT),
            text("cp_hdr", 20, 14, 520, "[color=#ffbd68]BUILD PALETTE · {kv.palCatName}[/color]", .72),
            dict(button("cp_close", (596, 12, 96, 28), "Close [Z]", "close_palette"), font_scale=.58, min_size=[96, 28]),
            *[
                dict(button(f"cp_tab_{cid}", (20 + cid * 96, 52, 92, 28), cname, f"pal_cat_{cid}"),
                     font_scale=.56, min_size=[92, 28])
                for cid, cname, _items in CAT_TABS
            ],
            panel("cp_sep", (20, 88, 672, 1), LINE),
            *[
                panel(f"cp_cat_{cid}", (20, 102, 672, 186), [.016, .026, .044, .95], [
                    ch
                    for idx, (icon_i, bname, bcost, bdesc, bact) in enumerate(items)
                    for ch in (
                        panel(f"cp_card_{cid}_{idx}", (12 + idx * 218, 12, 208, 162), [.022, .036, .058, .98], [
                            panel(f"cp_iconbg_{cid}_{idx}", (12, 14, 68, 68), [.008, .012, .020, 1.0], [
                                control(f"cp_icon_{cid}_{idx}", (4, 4, 60, 60),
                                        dict(type="texture_rect", atlas="icons_hud",
                                             rect=[icon_i * 64, 0, 64, 64], fit="contain"),
                                        visible=True),
                            ]),
                            text(f"cp_nm_{cid}_{idx}", 88, 16, 110, f"[color=#ffbd68]{bname}[/color]", .58),
                            text(f"cp_cs_{cid}_{idx}", 88, 42, 110, f"[color=#6ef0a4]{bcost}[/color]", .50),
                            text(f"cp_ds_{cid}_{idx}", 12, 92, 184, f"[color=#93aec5]{bdesc}[/color]", .49),
                            dict(button(f"cp_sel_{cid}_{idx}", (12, 120, 184, 30), f"Select {bname}", bact),
                                 font_scale=.56, min_size=[184, 30]),
                        ]),
                    )
                ], visible=(cid == 0))
                for cid, _cname, items in CAT_TABS
            ],
            text("cp_foot", 20, 298, 672, "[color=#93aec5]Pick a category and block -> live Cost Card & Ghost placement. Stage B-J right rail stays active.[/color]", .50),
        ], visible=False),
        # Stage L: Core Orbital Drop Intro Skip Bar (hidden unless intro_playing == 1).
        panel("intro_skip_bar", (440, 520, 400, 54), [.012, .020, .036, .95], [
            panel("isb_acc", (0, 0, 400, 3), ACCENT),
            text("isb_txt", 16, 15, 256, "[color=#ffbd68]ORBITAL DROP · CORE BASTION[/color]", .58),
            dict(button("isb_skip", (280, 12, 106, 30), "Skip Intro", "intro_skip"), font_scale=.56, min_size=[106, 30]),
        ], visible=False),
        # Stage L: Live Contextual Guide Toast (auto-shown on milestone advance).
        panel("guide_toast", (356, 110, 568, 44), [.012, .022, .038, .94], [
            panel("gt_acc", (0, 0, 4, 44), GOOD),
            text("gt_txt", 14, 12, 430, "[color=#6ef0a4]Guide {kv.guideIdx}/24 ({kv.guideKey}):[/color] {kv.guideShort}", .48),
            dict(button("gt_open", (452, 9, 72, 26), "Open [L]", "tog_guide"), font_scale=.50, min_size=[72, 26]),
            dict(button("gt_cls", (530, 9, 28, 26), "X", "guide_toast_close"), font_scale=.52, min_size=[28, 26]),
        ], visible=False),
        # Stage L: Verbatim 24-entry Onset Field Guide Modal (bundle.properties:2439-2462).
        panel("guide_modal", (356, 128, 668, 376), [.012, .020, .036, .97], [
            panel("gm_acc", (0, 0, 668, 4), GOOD),
            text("gm_hdr", 22, 14, 624, "[color=#6ef0a4]ONSET FIELD GUIDE · {kv.guideIdx}/24  ({kv.guideKey})[/color]", .70),
            panel("gm_sep", (22, 48, 624, 1), LINE),
            text("gm_b1", 22, 66, 624, "{kv.guideL1}", .56),
            text("gm_b2", 22, 102, 624, "{kv.guideL2}", .56),
            text("gm_b3", 22, 138, 624, "{kv.guideL3}", .56),
            text("gm_b4", 22, 174, 624, "{kv.guideL4}", .56),
            panel("gm_sep2", (22, 240, 624, 1), LINE),
            text("gm_map", 22, 256, 624, "[color=#ffbd68]Sector Map Area Stage {kv.mapAreaStage}/3[/color]  ·  Bounds: {kv.mapAreaRect}", .52),
            text("gm_note", 22, 284, 624, "[color=#93aec5]Verbatim Mindustry 40da0047a1 bundle.properties:2439-2462 (Erekir Sector 10).[/color]", .48),
            dict(button("gm_prev", (22, 324, 104, 32), "< Prev", "guide_prev"), font_scale=.58, min_size=[104, 32]),
            dict(button("gm_next", (136, 324, 104, 32), "Next >", "guide_next"), font_scale=.58, min_size=[104, 32]),
            dict(button("gm_auto", (250, 324, 132, 32), "Current Step", "guide_auto"), font_scale=.56, min_size=[132, 32]),
            dict(button("gm_cls", (526, 324, 120, 32), "Close [L]", "guide_close"), font_scale=.58, min_size=[120, 32]),
        ], visible=False),
        # Stage M: Bottom-right symmetric Tech & Forward Core dock (fills empty corner right of status bar).
        panel("tech_dock", (1186, 628, 82, 80), CARD, [
            panel("td_acc", (78, 0, 4, 80), ACCENT),
            dict(button("b_tech", (6, 10, 68, 28), "Tech", "tog_tech"), font_scale=.54, min_size=[68, 28]),
            dict(button("b_fcore", (6, 44, 68, 28), "Core", "tool_core"), font_scale=.54, min_size=[68, 28]),
        ]),
        # Stage M: Erekir 12-node Tech Tree Modal (mirrors ErekirTechTree.java / ResearchDialog.java).
        panel("tech_modal", (356, 116, 712, 496), [.012, .020, .036, .97], [
            panel("tm_acc", (0, 0, 712, 4), ACCENT),
            text("tm_hdr", 18, 14, 440, "[color=#ffbd68]EREKIR TECH TREE · {kv.techUnlocked}/12 UNLOCKED[/color]", .66),
            dict(button("tm_lock", (468, 12, 138, 28), "Lock: {kv.techLock}", "tog_tech_lock"), font_scale=.52, min_size=[138, 28]),
            dict(button("tm_cls", (614, 12, 80, 28), "Close", "close_tech"), font_scale=.54, min_size=[80, 28]),
            panel("tm_sep", (16, 48, 680, 1), LINE),
            *[
                panel(f"tn_card_{nid}", (16 + col * 231, 64 + row * 96, 218, 88), [.020, .032, .052, .98], [
                    text(f"tn_nm_{nid}", 10, 8, 198, f"[color=#ffbd68]{nlabel}[/color]", .54),
                    text(f"tn_st_{nid}", 10, 28, 198, f"{{kv.tn_{nkey}}}", .45),
                    dict(button(f"tn_bt_{nid}", (10, 50, 198, 28), nbtn, f"res_{nkey}"),
                         font_scale=.50, min_size=[198, 28]),
                ])
                for col, row, nid, nkey, nlabel, nbtn in [
                    (0, 0, 0, "duct", "Duct (Distrib)", "Starter Ready"),
                    (0, 1, 1, "router", "Router (15 Be)", "Research Router"),
                    (0, 2, 2, "bridge", "Bridge (20 Be)", "Research Bridge"),
                    (0, 3, 3, "bore", "Plasma Bore (25 Be)", "Research Bore"),
                    (1, 0, 4, "turbine", "Turbine (20 Be)", "Research Turbine"),
                    (1, 1, 5, "node", "Beam Node (15 Be)", "Research Node"),
                    (1, 2, 6, "crusher", "Crusher (20 Be)", "Research Crusher"),
                    (1, 3, 7, "furnace", "Arc Furnace (25Be/10Gr)", "Research Furnace"),
                    (2, 0, 8, "fab", "Tank Fab (30Be/10Si)", "Research TankFab"),
                    (2, 1, 9, "breach", "Breach (30 Be)", "Research Breach"),
                    (2, 2, 10, "wall", "Be Wall (15 Be)", "Research Wall"),
                    (2, 3, 11, "aegis", "Sector 88 · Aegis", "Check Unlock"),
                ]
            ],
            panel("tm_sep2", (16, 446, 680, 1), LINE),
            text("tm_foot", 18, 460, 676,
                 "[color=#6ef0a4]Be:{kv.beryllium} Gr:{kv.graphite} Si:{kv.silicon}[/color]  /  Cores:{kv.playerCores}  /  [color=#9ec5ff]Aegis: {kv.aegisStatus}[/color]", .52),
        ], visible=False),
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


# Static terrain wall blocks impassable to ground units along The Onset canyon.
NAV_WALL_BLOCKS = {
    "rhyolite-wall", "yellow-stone-wall", "carbon-wall",
    "beryllic-stone-wall", "regolith-wall", "ferric-stone-wall",
    "graphitic-wall", "red-stone-wall", "crystalline-stone-wall",
}
NAV_CORRIDOR = (238, 340, 170, 432)  # (x_lo, x_hi, y_lo, y_hi) inclusive in AGE coords.
FOG_CELL = 4
FOG_GRID_X = (50, 108)   # x = 200..432
FOG_GRID_Y = (32, 117)   # y = 128..468
FOG_START_RADIUS = 24.0


def _emit_bool_rect_if(x0: int, x1: int, y0: int, y1: int) -> str:
    conds = []
    if x0 == x1:
        conds.append(f"tx == {x0}")
    else:
        conds.append(f"tx >= {x0} && tx <= {x1}")
    if y0 == y1:
        conds.append(f"ty == {y0}")
    else:
        conds.append(f"ty >= {y0} && ty <= {y1}")
    return f"    if {' && '.join(conds)} {{ return true }}"


def _build_nav_passable(msav_path: Path):
    """Generate 3 Y-banded corridor passability helpers directly from onset.msav."""
    grid = load_grid(msav_path)
    w, h = grid.width, grid.height
    names = grid.names
    x0, x1, y0, y1 = NAV_CORRIDOR
    bands = [
        ("is_nav_north", y0, 279, set()),
        ("is_nav_mid", 280, 369, set()),
        ("is_nav_south", 370, y1, set()),
    ]
    for _fn, by0, by1, cell_set in bands:
        for ay in range(by0, by1 + 1):
            fy = h - 1 - ay
            for ax in range(x0, x1 + 1):
                blk = names[grid.block[fy * w + ax]]
                if blk not in NAV_WALL_BLOCKS:
                    cell_set.add((ax, ay))

    lines = [
        "// Auto-generated full-corridor ground passability from onset.msav (Stage H).",
    ]
    total_rects = 0
    for fn_name, _by0, _by1, cell_set in bands:
        rects = _greedy_rects(cell_set)
        total_rects += len(rects)
        lines.append(f"fn {fn_name}(tx int, ty int) bool {{")
        for r in rects:
            lines.append(_emit_bool_rect_if(*r))
        lines.append("    return false")
        lines.append("}")
    lines.extend([
        "fn is_nav_passable(tx int, ty int) bool {",
        f"    if tx < {x0} || tx > {x1} || ty < {y0} || ty > {y1} {{ return false }}",
        "    if ty >= 370 { return is_nav_south(tx, ty) }",
        "    if ty >= 280 { return is_nav_mid(tx, ty) }",
        "    return is_nav_north(tx, ty)",
        "}",
    ])
    return "\n".join(lines) + "\n", dict(bounds=list(NAV_CORRIDOR), rects=total_rects)


def _save_minimap_png(path: Path, msav_path: Path, cores: list[dict]) -> dict:
    """Bake a 128x128 translucent Onset overview PNG (walls transparent so AGE live dots shine through)."""
    grid = load_grid(msav_path)
    w, h = grid.width, grid.height
    names = grid.names
    side = 128
    scale = w // side
    img = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    px = img.load()
    for my in range(side):
        for mx in range(side):
            open_cnt = 0
            ore_cnt = 0
            for dy in range(scale):
                ay = my * scale + dy
                fy = h - 1 - ay
                row = fy * w
                for dx in range(scale):
                    ax = mx * scale + dx
                    fi = row + ax
                    blk = names[grid.block[fi]]
                    if blk not in NAV_WALL_BLOCKS:
                        open_cnt += 1
                    ov = names[grid.overlay[fi]]
                    fl = names[grid.floor[fi]]
                    if "ore-" in ov or "vent" in fl:
                        ore_cnt += 1
            if ore_cnt >= 2:
                px[mx, my] = (105, 225, 165, 140)
            elif open_cnt >= 4:
                px[mx, my] = (158, 140, 112, 95)
    for c in cores:
        cx = int(c["age"][0]) // scale
        cy = int(c["age"][1]) // scale
        col = (255, 211, 127, 210) if c["team"] == 1 else (235, 90, 165, 210)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                xx, yy = cx + dx, cy + dy
                if 0 <= xx < side and 0 <= yy < side:
                    px[xx, yy] = col
    img.save(path, format="PNG")
    return dict(
        id="minimap_onset",
        path=path.name,
        width=side,
        height=side,
        sha256=sha256(path.read_bytes()).hexdigest(),
    )


def _save_hud_icons_png(path: Path, sprites_dir: Path) -> dict:
    """Bake a single 11x64x64 RGBA8 sprite strip of real Mindustry block icons for Stage K UI."""
    atlas = load_atlas(sprites_dir / "sprites.aatls")
    strip = Image.new("RGBA", (64 * len(HUD_ICON_SPECS), 64), (0, 0, 0, 0))
    page_cache: dict[str, Image.Image] = {}
    for idx, (_key, rname) in enumerate(HUD_ICON_SPECS):
        reg = atlas.by_name.get(rname)
        if reg is None:
            raise ValueError(f"missing HUD icon region {rname!r}")
        page = atlas.pages[reg.page]
        if page.name not in page_cache:
            page_cache[page.name] = Image.open(sprites_dir / page.name).convert("RGBA")
        x, y, rw, rh = reg.rect
        crop = page_cache[page.name].crop((x, y, x + rw, y + rh))
        if (rw, rh) != (64, 64):
            crop = crop.resize((56, 56), Image.Resampling.NEAREST)
            cell = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            cell.paste(crop, (4, 4))
            crop = cell
        strip.paste(crop, (idx * 64, 0))
    strip.save(path, format="PNG")
    return dict(
        id="icons_hud",
        path=path.name,
        width=strip.width,
        height=strip.height,
        sha256=sha256(path.read_bytes()).hexdigest(),
    )


def _build_core_zones(msav_path: Path):
    """Export all 4x4 core-zone clusters from onset.msav into Auto helper is_core_zone(tx, ty)."""
    grid = load_grid(msav_path)
    w, h = grid.width, grid.height
    cells = []
    for fy in range(h):
        for fx in range(w):
            if grid.names[grid.floor[fy * w + fx]] == "core-zone":
                cells.append((fx, h - 1 - fy))
    clusters = []
    for x, y in cells:
        placed = False
        for cl in clusters:
            if any(abs(x - cx) <= 4 and abs(y - cy) <= 4 for cx, cy in cl):
                cl.append((x, y))
                placed = True
                break
        if not placed:
            clusters.append([(x, y)])
    lines = ["// Auto-generated core-zone clusters from onset.msav (Stage M)."]
    lines.append("fn core_zone_cluster(tx int, ty int) int {")
    meta_clusters = []
    for idx, cl in enumerate(sorted(clusters, key=lambda c: (-max(p[1] for p in c), min(p[0] for p in c)))):
        x0, x1 = min(p[0] for p in cl), max(p[0] for p in cl)
        y0, y1 = min(p[1] for p in cl), max(p[1] for p in cl)
        lines.append(f"    if tx >= {x0} && tx <= {x1} && ty >= {y0} && ty <= {y1} {{ return {idx} }}")
        meta_clusters.append(dict(id=idx, x0=x0, x1=x1, y0=y0, y1=y1, cx=(x0 + x1 + 1) // 2, cy=(y0 + y1 + 1) // 2, tiles=len(cl)))
    lines.append("    return -1")
    lines.append("}")
    lines.append("fn is_core_zone(tx int, ty int) bool { return core_zone_cluster(tx, ty) >= 0 }")
    return "\n".join(lines) + "\n", meta_clusters


def _extract_mlog_processors(msav_path: Path) -> dict:
    """Extract verbatim embedded zlib MLog scripts from onset.msav world-processor blocks."""
    raw = zlib.decompress(msav_path.read_bytes())
    target_flags = ("breachAmmo", "defStart", "defDone", "openMap")
    scripts = []
    pos = 0
    while True:
        idx = raw.find(b"\x78\x9c", pos)
        if idx < 0:
            break
        try:
            dec = zlib.decompress(raw[idx:])
            if len(dec) > 15:
                txt = dec.decode("utf-8", errors="ignore")
                matched = [f for f in target_flags if f'"{f}"' in txt]
                if matched and any(k in txt for k in ("jump ", "spawn ", "setflag ", "setrule ")):
                    scripts.append(dict(
                        offset=idx,
                        flags=matched,
                        sha256=sha256(dec).hexdigest(),
                        bytes=len(dec),
                    ))
        except zlib.error:
            pass
        pos = idx + 2
    found_flags = []
    for s in scripts:
        for f in s["flags"]:
            if f not in found_flags:
                found_flags.append(f)
    if len(scripts) != 4 or set(found_flags) != set(target_flags):
        raise ValueError(f"unexpected onset.msav MLog scripts: count={len(scripts)} flags={found_flags}")
    return dict(count=len(scripts), flags=list(target_flags), scripts=scripts)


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

    # Register transparent "__empty", fog shroud "__fog_unseen", and minimap_onset atlas identically in both tilesets.
    fog_img = Image.new("RGBA", (4, 4), (8, 10, 16, 226))
    fog_path = project / "fog_shroud.png"
    fog_img.save(fog_path, format="PNG")
    fog_doc = dict(id="fog_shroud", path=fog_path.name, width=4, height=4,
                   sha256=sha256(fog_path.read_bytes()).hexdigest())
    minimap_doc = _save_minimap_png(project / "minimap_onset.png", msav, data.cores)
    icons_doc = _save_hud_icons_png(project / "icons_hud.png", assets_root / "sprites")

    empty_ids = []
    fog_ids = []
    for ts_name in (ts4096, ts2048):
        ts_p = project / ts_name
        ts_d = json.loads(ts_p.read_bytes())
        ts_d["atlases"].extend([fog_doc, minimap_doc, icons_doc])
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
    if empty_ids[0] != empty_ids[1]:
        raise ValueError(f"__empty tile_id mismatch: {empty_ids}")
    if fog_ids[0] != fog_ids[1]:
        raise ValueError(f"__fog_unseen tile_id mismatch: {fog_ids}")
    empty_tile_id = empty_ids[0]
    fog_tile_id = fog_ids[0]

    build_tilemap(project, "map_4096.tilemap.json", ts4096, data, ids4096)
    build_tilemap(project, "map_2048.tilemap.json", ts2048, data, ids2048)

    # Append 4x4 Fog of War canopy layer covering playable corridor & Malis bases; Player Core starts clear.
    fog_cells = []
    initial_cleared = 0
    for gy in range(FOG_GRID_Y[0], FOG_GRID_Y[1] + 1):
        cy = gy * FOG_CELL + FOG_CELL * 0.5
        for gx in range(FOG_GRID_X[0], FOG_GRID_X[1] + 1):
            cx = gx * FOG_CELL + FOG_CELL * 0.5
            if (cx - 277.0) ** 2 + (cy - 404.0) ** 2 <= FOG_START_RADIUS ** 2:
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
    tm2_layers = [ly["name"] for ly in json.loads((project / "map_2048.tilemap.json").read_bytes())["layers"]]
    if tm4_layers != tm2_layers:
        raise ValueError(f"tilemap layer mismatch: {tm4_layers} vs {tm2_layers}")
    fog_layer_idx = tm4_layers.index("fog")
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
    nav_passable_fn, nav_meta = _build_nav_passable(msav)
    core_zone_fn, core_zone_clusters = _build_core_zones(msav)
    mlog_meta = _extract_mlog_processors(msav)

    helpers = [
        f"fn device_limit() int {{ return {limit} }}\n",
        f'fn layer_bldg_base() str {{ return "{bldg_layers["base"]}" }}\n',
        f'fn layer_bldg_top() str {{ return "{bldg_layers["top"]}" }}\n',
        f'fn layer_bldg_team() str {{ return "{bldg_layers["team"]}" }}\n',
        f'fn layer_fog() str {{ return "{fog_layer_idx}" }}\n',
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
        _rect_fn("reg_white", main_regs["white"], fb_regs["white"]),
        _rect_fn("reg_core_base", main_regs["core-bastion"], fb_regs["core-bastion"]),
        _rect_fn("reg_core_team", main_regs["core-bastion-team-sharded"], fb_regs["core-bastion-team-sharded"]),
        _rect_fn("reg_thr1", main_regs["core-bastion-thruster1"], fb_regs["core-bastion-thruster1"]),
        _rect_fn("reg_thr2", main_regs["core-bastion-thruster2"], fb_regs["core-bastion-thruster2"]),
        _rect_fn("reg_pod", main_regs["launchpod"], fb_regs["launchpod"]),
        _rect_fn("reg_laser_w", main_regs["laser-white"], fb_regs["laser-white"]),
        tile_kind_fn,
        nav_passable_fn,
        core_zone_fn,
    ]
    script_text = (HERE / "onset_play.at").read_text(encoding="utf8") + "\n" + "\n".join(helpers)
    (project / "onset_play.at").write_bytes(script_text.encode("utf8"))

    initial_zone = "onset_4096" if limit >= 4096 else "onset_2048"
    initial_map = "map_4096.tilemap.json" if limit >= 4096 else "map_2048.tilemap.json"

    write(project / "project.json", dict(
        schema="age.game2d/2",
        title="Autustry · The Onset Playable (Stage B-I · CTE, MLog, Build Beam & Save/Load)",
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
        save_dir="saves",
        minimap=dict(
            enabled=True,
            illustrated=False,
            anchor_px=[196.0, 112.0, 148.0, 148.0],
            show_enemies=True,
            show_npcs=True,
            show_plots=False,
            show_nodes=True,
        ),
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
        stage="M",
        java_source_ref="40da0047a1",
        save_slots=3,
        tech_nodes=12,
        core_zone_clusters=core_zone_clusters,
        next_sector="aegis",
        onset_guide_entries=24,
        map_area_stages=3,
        intro_assets=["core-bastion", "core-bastion-team-sharded", "core-bastion-thruster1", "core-bastion-thruster2", "launchpod", "coreLand.ogg"],
        ambient_sounds=["loopDrill.ogg", "loopSmelter.ogg", "loopHum.ogg", "loopSteam.ogg"],
        categories=["distrib", "prod", "power", "defense", "craft", "units", "turret"],
        inspectable_blocks=[
            "breach", "tank-fabricator", "silicon-arc-furnace", "turbine-condenser",
            "plasma-bore", "cliff-crusher", "duct-router", "duct-bridge", "beam-node",
        ],
        hp_bars_max=14,
        range_ring_enabled=True,
        icons_hud=dict(atlas="icons_hud", count=len(HUD_ICON_SPECS), sha256=icons_doc["sha256"]),
        dialogs=["pause_modal", "settings_modal", "objective_modal", "menu_modal", "cat_palette_modal", "inspect_panel", "guide_modal", "tech_modal"],
        hotkeys=[
            "WASD", "1-9", "Q", "E", "R", "M", "G", "B", "Z", "L",
            "H", "T", "V", "N", "P", "O", "J", "F", "X", "C", "U", "F5", "F9", "Esc",
        ],
        source_sha256=data.source_sha256,
        injected_limit=limit,
        initial_zone=initial_zone,
        size=[data.width, data.height],
        spawn=eye,
        cores=data.cores,
        preset_buildings=preset_buildings,
        fog=dict(
            layer_index=fog_layer_idx,
            cell_size=FOG_CELL,
            shrouded=len(fog_cells),
            initial_revealed=initial_cleared,
            tile_id=fog_tile_id,
        ),
        minimap=dict(
            atlas="minimap_onset",
            anchor_px=[196, 112, 148, 148],
            sha256=minimap_doc["sha256"],
        ),
        nav_corridor=nav_meta,
        mlog_processors=mlog_meta,
        cte_model=dict(
            registry_capacity=128,
            groups=["economy", "combat", "mlog_world", "fx"],
            entity_types=[
                "duct", "bore", "turbine", "wall", "router",
                "bridge", "node", "crusher", "furnace", "fab", "breach", "stell",
            ],
        ),
        save_dir="saves",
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
