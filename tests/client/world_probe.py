"""Exercise one G3 interaction with a prebuilt AGE player. See README.md."""
from time import perf_counter

START = perf_counter()

import argparse
import json
from math import isclose
from pathlib import Path
import shutil
import subprocess
import tempfile

from menu_probe import (CYCLE, DELTA, ENTER, ESC, MESA, OPEN, PREFS, TAB, click,
                        dispatch, expect, read_capture, shot)


def pointer(kind, **params):
    return dict(op="world_pointer", event=dict(kind=kind, **params))


def move(x, y):
    return pointer("move", position=[x, y])


def zoom(x, y, lines=2):
    return [move(x, y), pointer("wheel", lines=lines)]


def pan(start, end):
    return [move(*start), pointer("middle_down"), move(*end), pointer("middle_up")]


EXPLORE = click(620, 450)
WEST = [OPEN, MESA, EXPLORE]
EAST = [OPEN, DELTA, EXPLORE]
PICK = click(480, 270)
BACK = click(860, 38)
START_CAM = [8.25, 5.75, 16., 9.]
STATION = "Mesa Station"
GOLD = (255, 246, 154)
# Each record specifies the complete input, final map, selected site and camera.
CASES = {
    "mesa": ([*WEST, shot("mesa"), PICK, shot("hub")], "mesa", STATION, START_CAM),
    "delta": ([*EAST, shot("delta"), PICK, shot("tide")], "delta", "Tidal Station", START_CAM),
    "anchor": ([*WEST, *zoom(720,150), click(720,150), shot("relay")],
               "mesa", "Ridge Relay", [12.57, 6.65, 10.24, 5.76]),
    "pan": ([*WEST, *pan((480,270), (610,240)), click(610,240), shot("dragged")],
            "mesa", STATION, [8.25-130/60, 6.25, 16., 9.]),
    "edge": ([*WEST, *pan((130,77), (922,453)), click(345,315), shot("corner")],
             "mesa", "North Lookout", [0., 0., 16., 9.]),
    "blocked": ([dispatch("explore"), *WEST, PICK, *zoom(100,35),
                 *pan((100,35), (450,240)), click(80,35), click(625,473),
                 move(140,110),pointer("middle_down"),pointer("leave"),move(640,270),
                 shot("blocked")], "mesa", STATION, START_CAM),
    "keyboard": ([OPEN,MESA,TAB,ENTER,PICK,shot("hub")],
                 "mesa", STATION, START_CAM),
    "stretch": ([*WEST,dict(op="set_viewport",width=800,height=600),move(400,300),
                 pointer("middle_down"),dict(op="set_stretch_mode",mode="canvas_items",aspect="ignore"),
                 move(640,210),pointer("middle_up"),*zoom(400,35,1),click(400,366),shot("stretch")],
                "mesa", STATION, [9.85,4.39,12.8,9.6]),
    "scaled": ([*WEST,move(480,270),pointer("middle_down"),dict(op="set_viewport", width=800, height=600),
                move(440,245),pointer("middle_up"),*zoom(250,32), click(350,45),click(400,300),shot("scaled")],
               "mesa", STATION, [8.25,4.25,16.,12.]),
    "clear": ([*WEST, shot("clean"), click(451,242), shot("multi"), click(869,456),
               shot("cleared"), click(720,150),click(347,217),shot("empty")],
              "mesa", "none", START_CAM),
    "reenter": ([PREFS,CYCLE,ESC,*WEST,shot("first"),PICK,*zoom(710,230),
                 move(540,245),pointer("middle_down"),ESC,*WEST,move(140,245),shot("again")],
                "mesa", "none", START_CAM),
    "switch": ([*WEST,PICK,shot("hub"),BACK,*EAST,PICK,shot("tide")],
               "delta", "Tidal Station", START_CAM),
    "leave": ([*WEST,PICK,*zoom(720,150),BACK,shot("left")],
              "main","none",[12.,13.5,16.,9.]),
    "broken": ([*WEST[:2],shot("preview"),EXPLORE,shot("failure")],
               "main",None,[0.,0.,16.,9.]),
    "recover": ([*WEST,ESC,DELTA,EXPLORE,PICK,shot("tide")],
                "delta", "Tidal Station", START_CAM),
}


# Check the whole field at minimum zoom. The independent fixture uses grid
# addresses, not the generated hit table or the engine's projection helpers.
SITES = {
    "mesa": [(32, 20), (25, 17), (40, 16), (41, 24), (26, 25), (11, 10), (52, 29), (13, 30)],
    "delta": [(32, 20), (24, 16), (39, 17), (27, 25), (36, 24), (11, 28), (48, 10), (21, 8)],
}
CORNERS = {}
for region, steps, last in (("mesa", WEST, "Amber Gorge"), ("delta", EAST, "Upper Reef")):
    path = [*steps, *zoom(480, 270, -8)]
    for index, (i, j) in enumerate(SITES[region]):
        label = f"site_{region}_{index}"
        u, v = 15 * i + 7.5, 15 * j - 30
        CORNERS[label] = round(u - 25), round(v - 25)
        path.extend([click(round(u), v), shot(label)])
    CASES["sites-" + region] = (path, region, last, [0., 1.25, 32., 18.])


def light_pixels(image, rect, threshold):
    left, top, right, bottom = rect
    data = image.load()
    return sum(min(data[x, y]) > threshold for y in range(top, bottom) for x in range(left, right))


def exercise(args, root):
    actions, zone, selected, camera = CASES[args.case]
    bad = args.case in ("broken","recover")
    if bad and args.project:
        fixture = root/"broken"
        shutil.copytree(args.project, fixture)
        path = fixture/"mesa.tilemap.json"
        data = json.loads(path.read_bytes())
        data["layers"][0]["cells"][0]["tile_id"] = 999999
        path.write_text(json.dumps(data), encoding="utf8")
        source = ["--project", fixture]
    else:
        source = ["--project", args.project] if args.project else ["--pck", args.pck]

    script, report = root/"actions.json", root/"report.json"
    script.write_text(json.dumps(actions), encoding="utf8")
    prepared = perf_counter()
    proc = subprocess.run([args.player, *source, "--script", script, "--out-dir", root,
                           "--report", report], cwd=root, stdin=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                          timeout=max(.01, 9.4-(prepared-START)))
    played = perf_counter()
    if proc.returncode:
        raise RuntimeError((proc.returncode, proc.stderr[-800:]))
    data = json.loads(report.read_bytes())
    kv = dict(page="world",candidate=zone,selected=selected,
              lighting="Night" if args.case=="reenter" else "Dawn")
    if args.case=="broken":
        kv = dict(page="detail", candidate="mesa", lighting="Dawn")
    if args.case=="leave":
        kv.update(page="home",candidate="none")
    for key,expected in dict(script_kv=kv, current_map=zone, script_error_count=0,
                             last_script_error=None, economy_sim_days_run=0, fixed_ticks=0,
                             inventory_counts={}, shop_transactions=0,
                             vfs_source_kind="pck" if args.pck else "dir").items():
        expect(data[key],expected,key)
    actual = data["camera_rect"]
    if len(actual)!=4 or any(not isclose(x,y,abs_tol=0.00002) for x,y in zip(actual,camera)):
        raise AssertionError((actual,camera))
    visited = {"main",zone}
    if args.case in ("switch","leave"):
        visited.add("mesa")
    expect(set(data["visited_zones"]),visited,"published zones")
    expect(data["ui_actions_triggered"].count("explore"),
           sum(a in (EXPLORE, ENTER, dispatch("explore")) for a in actions), "explicit entry")
    expect([row["label"] for row in data["captures"]],
           [step["label"] for step in actions if step["op"]=="capture"],"frame order")
    frames, hashes = {}, {}
    for row in data["captures"]:
        key = row["label"]
        im = frames[key] = read_capture(root, row)
        hashes[key] = row["sha256"]
        expect(im.size, (800,600) if key in ("scaled", "stretch") else (960,540), key)
        if key in ("mesa","hub","delta","tide","multi","clean"):
            coastal = key in ("delta","tide")
            expect(im.getpixel((480,270)),(179,255,240) if coastal else (255,210,118),"station")
            expect(im.getpixel((510,121)),(103,135,108) if coastal else (213,153,102),"terrain")
        if key in ("hub","tide","multi","blocked"):
            expect(im.getpixel((430,219)),GOLD,"selection corner")
            if light_pixels(im, (565, 445, 808, 480), 197) < 100:
                raise AssertionError("missing site name")
        if key in ("mesa","delta","clean","first","again"):
            if im.getpixel((430,219)) == GOLD:
                raise AssertionError("orphan selection marker")
        if key in ("dragged","corner","scaled","relay","stretch"):
            center = {"dragged": (610,240), "corner": (345,315),
                      "scaled": (400,300), "relay": (720,150), "stretch": (400,366)}[key]
            r = .875*im.width/actual[2]
            x,y = [round(c-r+2) for c in center]
            expect(im.getpixel((x,y)),GOLD, key+" projected marker")
        if key in CORNERS:
            expect(im.getpixel(CORNERS[key]), GOLD, key + " marker at known site")
            if light_pixels(im, (565, 445, 808, 480), 197) < 100:
                raise AssertionError("missing site name on " + key)
        if key=="left":
            expect(im.getpixel((69,158)),(255,242,209),"home title")
    if args.case.startswith("sites-"):
        titles = {im.crop((566, 445, 808, 480)).tobytes() for im in frames.values()}
        expect(len(titles), 8, "eight distinct titles")
    if args.case=="clear":
        for key in ("cleared","empty"):
            expect(hashes[key],hashes["clean"],"no panel or marker after clear")
    if args.case=="reenter":
        expect(hashes["first"],hashes["again"],"camera and world restored")
    if args.case=="broken":
        band = (235,99,720,138)
        if frames["preview"].crop(band).tobytes()==frames["failure"].crop(band).tobytes():
            raise AssertionError("failure text did not change")
        if light_pixels(frames["failure"], (438, 99, 715, 137), 200) < 50:
            raise AssertionError("failure explanation missing")
    return dict(case=args.case,state=kv,camera=actual,frames=hashes,
                preparation=prepared-START, player=played-prepared, checks=perf_counter()-played)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player",type=Path,required=True)
    parser.add_argument("--case",choices=CASES,required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--project", type=Path)
    group.add_argument("--pck",type=Path)
    args = parser.parse_args()
    for name in ("player","project","pck"):
        if path:=getattr(args,name):
            setattr(args,name,path.resolve(strict=True))
    with tempfile.TemporaryDirectory(prefix="autustry-world-") as temp:
        result = exercise(args, Path(temp))
        checked = perf_counter()
    finish = perf_counter()
    result.update(cleanup=finish-checked,total=finish-START)
    print(json.dumps(result))
    if result["total"]>10:
        raise TimeoutError(result)
