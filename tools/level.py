"""Bake static AGE tile data and the 1280 x 720 logical HUD. No runtime dependencies."""
import json
from pathlib import Path
from random import Random

GAME = Path(__file__).resolve().parents[1] / "game"


def save(name, data):
    (GAME / name).write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf8"))


def terrain():
    # Tile IDs are one-based. Sprite index 18 is reserved for the invisible player.
    names = ("deep ripple current foam reef shoal atoll rock deck east south west north "
             "rig dock gun cargo drone clear burst target deposit gold_e gold_s gold_w gold_n").split()
    save("tileset.json", {
        "schema": "age.tileset/2", "tile_px": 32,
        "atlases": [{"id": "reef", "path": "art/reef.png", "width": 832, "height": 32}],
        "tiles": [dict(id=i+1, name=s, atlas="reef", rect=[i*32, 0, 32, 32], solid=False)
                  for i, s in enumerate(names)],
    })
    sea, rig = [], []
    rng = Random(2711)
    reefs = {(0, 2), (0, 3), (1, 3), (1, 4), (0, 7), (1, 8), (2, 8),
             (5, 1), (6, 1), (5, 2), (4, 9), (9, 9), (10, 9), (10, 8),
             (14, 6), (13, 7), (14, 7), (14, 8), (13, 3)}
    for y in range(12):
        for x in range(20):
            t = rng.randrange(4) + (5 if (x, y) in reefs else 1)
            sea.append(dict(x=x, y=y, tile_id=t))
            if 3 <= x <= 11 and 3 <= y <= 7:
                rig.append(dict(x=x, y=y, tile_id=9))
    for x, y, tile in [(2, 5, 14), (12, 5, 15), (9, 2, 16)]:
        rig.append(dict(x=x, y=y, tile_id=tile))
    save("reef.tilemap.json", {
        "schema": "age.tilemap/2",
        "projection": {"layout": "square", "tile_w": 1, "tile_h": 1},
        "tileset": "tileset.json",
        "layers": [{"name": name, "pass": "ground", "order": n, "cells": cells}
                   for n, (name, cells) in enumerate([("sea", sea), ("plant", rig)])],
    })


def rgb(s):
    return [round((int(s[i:i+2], 16) / 255) ** 2, 5) for i in (0, 2, 4)] + [1]


def box(fill, edge="000000", weight=0):
    return dict(bg_color=rgb(fill), border_color=rgb(edge), border_width=weight,
                padding=[0, 0, 0, 0])


def hud():
    nodes, buttons = [], {}
    ink, light, mint, gold, muted = "081923", "EFF8F6", "66F4D0", "FFD071", "92B7C3"

    def add(name, x, y, w, h, kind, **props):
        nodes.append(dict(id=name, anchor="top_left", offset=[x, y, x+w, y+h], kind=kind, **props))

    def panel(name, x, y, w, h, fill):
        add(name, x, y, w, h, dict(type="panel", style=box(fill)))

    def text(name, x, y, w, s, size=1, color=light, align="left"):
        add(name, x, y, w, 34, dict(type="label", text=f"[color=#{color}]{s}[/color]",
                                    align=align), font_scale=size)

    def button(n, y, label, fill, border):
        uid = "cmd" + str(n)
        buttons[uid] = box(fill, border, 1)
        add(uid, 988, y, 264, 47, dict(type="button", label=label, action_id=f"key_{n}"),
            font_scale=0.94, focus_mode="all")

    def icon(uid, x, y, idx, size=36):
        add(uid, x, y, size, size, dict(type="texture_rect", atlas="reef", rect=[32*idx, 0, 32, 32]))

    panel("header", 0, 0, 1280, 76, ink)
    panel("stripe", 0, 74, 1280, 2, "225062")
    panel("logo", 28, 24, 6, 28, mint)
    text("brand", 44, 16, 205, "AUTUSTRY", 1.48, light)
    text("sector", 239, 25, 213, "01   /   潮汐矿站", 0.94, muted)
    for x, ident, idx, title, value, color in [
            (465, "shipped", 14, "已装船", "{kv.shipped} / 12", gold),
            (668, "ammo", 15, "炮弹", "{kv.ammo} / 3", mint),
            (845, "waves", 17, "已过波次", "{kv.waves} / 3", "FF9985")]:
        icon("ico_"+ident, x, 20, idx)
        text("cap_"+ident, x+44, 8, 128, title, 0.76, muted)
        text(ident, x+44, 31, 130, value, 1.04, color)
    text("hull", 1050, 23, 211, "站体耐久    {kv.hull} / 2", 1.02, light, "right")
    panel("right", 960, 76, 320, 644, "0D2430")
    panel("divider", 960, 76, 2, 644, "27505B")
    text("taskLabel", 984, 98, 270, "任务   /   港口保卫战", 1.12, mint)
    text("taskA", 984, 143, 275, "装船 12 箱并守住 3 波进攻", 0.9)
    text("taskB", 984, 177, 275, "拦截耗弹 1 箱，漏防两次失败", 0.9, muted)
    panel("rule1", 988, 226, 264, 2, "244452")
    text("ops", 984, 247, 276, "调度台", 1.06, light)
    text("step", 1095, 251, 160, "T + {kv.tick}", 0.84, muted, "right")
    button(1, 289, "1    {kv.toggle}", "106454", "43D9AD")
    button(2, 348, "2    分流至{kv.next}", "684B26", "CBA358")
    button(3, 407, "3    修复主线中段", "143746", "35596A")
    button(4, 466, "4    重新部署", "143746", "35596A")
    panel("rule2", 988, 539, 264, 2, "244452")
    text("prod", 984, 560, 282, "已开采  {kv.mined}      在途  {kv.transit}", 0.93, light)
    text("fire", 984, 603, 282, "已拦截  {kv.kills}      漏防  {kv.leaks}", 0.93, light)
    text("status", 984, 651, 279, "{kv.alert}", 0.94, gold)
    panel("foot", 0, 618, 960, 102, ink)
    panel("footline", 0, 618, 960, 2, "285965")
    text("state", 26, 637, 158, "{kv.phase}", 1.03, mint)
    text("log", 174, 637, 760, "{kv.tip}", 0.96)
    text("how", 26, 678, 912, "点击钢板铺带，重复点击转向或拆除。金框是分流器，点击切换码头与炮塔。", 0.85, muted)
    text("mineTag", 69, 397, 120, "采矿机", 0.83, gold, "right")
    text("dockTag", 770, 397, 128, "装船码头", 0.83, gold)
    text("towerTag", 531, 92, 156, "防御炮塔", 0.82, mint, "center")
    save("hud.json", {
        "theme": dict(panel=box(ink), button_normal=box("143746"), button_focused=box("14536B"),
                      button_disabled=box("233843"), progress_bg=box(ink), progress_fill=rgb(mint),
                      text_color=rgb(light), accent_color=rgb(mint)),
        "skin": {"buttons": buttons},
        "root": dict(id="root", anchor="full_rect", kind=dict(type="panel",
                     style=dict(bg_color=[0]*4, border_color=[0]*4, border_width=0)), children=nodes),
    })


if __name__ == "__main__":
    terrain()
    hud()
