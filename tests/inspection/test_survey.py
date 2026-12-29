"""Exercise one local survey case in isolation. Use a prebuilt AGE player."""
from time import perf_counter

START = perf_counter()

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image
from test_msav import REFERENCE, ROOT, check, damaged
from examples.survey.build import build
from tools.msav_inspect import load_grid, MSAVError

sys.path.insert(0, str(ROOT/"tests"/"client"))
from menu_probe import click, shot, read_capture
from world_probe import pan, zoom

CORES = [(276, 107), (287, 197), (293, 288)]
PAPER = (255, 241, 207)


def read(path):
    return json.loads(path.read_bytes())


def verify_map(maps, root):
    broken = root/"broken.msav"
    broken.write_bytes(damaged("version"))
    try:
        build(broken, root/"invalid")
    except MSAVError:
        check((root/"invalid").exists(), False)
    else:
        raise AssertionError("accepted damaged map")

    for key, side, count, overlays in [("onset", 512, 743, 674), ("aegis", 400, 576, 229)]:
        path = maps/(key+".msav")
        out = root/key
        project = build(path, out)
        metrics = read(out/"metrics.json")
        check(sha256(path.read_bytes()).hexdigest(), REFERENCE[key][0])
        check(metrics["sha256"], REFERENCE[key][0])
        check((metrics["width"], metrics["height"]), (side, side))
        rows = metrics["sectors"]
        check(sum(r["centers"] for r in rows), count)
        check(sum(r["overlays"] for r in rows), overlays)
        check(rows[-1]["y"][0], 0)
        check(rows[-1]["x"][1], side-1)
        cells = read(project/"map.tilemap.json")["layers"][0]["cells"]
        tiles = read(project/"tileset.json")["tiles"]
        extent = range((side+63)//64)
        check(sorted((c["x"], c["y"]) for c in cells), [(x, y) for x in extent for y in extent])
        check(sorted(c["tile_id"] for c in cells), list(range(1, len(cells)+1)))
        index = {t["id"]: t for t in tiles}
        check(len(index), len(cells))
        for cell in cells:
            x, y = cell["x"], cell["y"]
            tile = index[cell["tile_id"]]
            check(tile["atlas"], f"page{x//4}_{y//4}")
            check(tile["rect"], [x%4*512, y%4*512, 512, 512])
        if key == "onset":
            check(metrics["eye"], [293.5, 223.5])
            grid = load_grid(path)
            check([(i%512, i//512) for i, mark in enumerate(grid.building)
                   if mark == 2 and grid.names[grid.block[i]] == "core-bastion"], CORES)
            for row in rows:
                xs, ys = row["x"], row["y"]
                indices = [512*y+x for y in range(ys[0], ys[1]+1) for x in range(xs[0], xs[1]+1)]
                check(sum(grid.building[i] == 2 for i in indices), row["centers"])
                check(sum(grid.names[grid.overlay[i]] != "air" for i in indices), row["overlays"])
            check(rows[28], dict(label="E4", x=[256, 319], y=[256, 319], centers=294, overlays=4))
            with Image.open(project/"overview_image.png") as thumb:
                for x, y in CORES:
                    check(thumb.getpixel((x, 511-y)), PAPER)
        try:
            build(path, out)
        except FileExistsError:
            pass
        else:
            raise AssertionError("existing output not protected")


def exercise(args, root):
    path = root/"actions.json"
    report = root/"report.json"
    if args.case == "view":
        actions = [shot("focus"), click(640, 360), shot("picked"), click(1170, 40),
                   *zoom(640, 360), click(640, 360), shot("overview"), click(907, 586), shot("back")]
        camera = [213.5, 178.5, 160, 90]
    else:
        actions = [*zoom(960, 300, 1), *pan((640, 360), (760, 280)), click(680, 295), shot("moved")]
        camera = [225.5, 194, 128, 72]
    path.write_text(json.dumps(actions), encoding="utf8")
    prepared = perf_counter()
    proc = subprocess.run([args.player, "--project", args.project, "--script", path,
                           "--out-dir", root, "--report", report], cwd=root,
                          stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                          timeout=max(.01, 9.4-(prepared-START)))
    if proc.returncode:
        raise RuntimeError((proc.returncode, proc.stderr[-800:]))
    data = read(report)
    for k, v in dict(current_map="survey", script_kv=dict(page="map", sector="E4"),
                     script_error_count=0, last_script_error=None, fixed_ticks=0,
                     economy_sim_days_run=0).items():
        check(data[k], v)
    check([round(v, 4) for v in data["camera_rect"]], camera)
    frames = {row["label"]: read_capture(root, row) for row in data["captures"]}
    for image in frames.values():
        check(image.size, (1280, 720))
    if args.case == "view":
        check(data["ui_actions_triggered"], ["overview", "close"])
        focus = frames["focus"]
        check(focus.getpixel((640, 360)), PAPER)
        check(focus.getpixel((752, 367)), (64, 228, 214))
        # Full-resolution primary view straddles both atlas and sector seams.
        # View origin is (1708,1428) in chart pixels. Exclude the HUD.
        for i, (x0, x1) in enumerate(((0, 340), (340, 1280))):
            for j, (y0, y1) in enumerate(((108, 620), (620, 650))):
                dx, dy = 1708-2048*i, 1428-2048*j
                with Image.open(args.project/f"page{i}_{j}.png") as page:
                    actual = focus.crop((x0, y0, x1, y1))
                    expected = page.crop((x0+dx, y0+dy, x1+dx, y1+dy))
                    check(sha256(actual.tobytes()).digest(), sha256(expected.tobytes()).digest())
        check(focus.getpixel((340, 348)), (75, 52, 56))
        for key in ("picked", "back"):
            check(frames[key].getpixel((340, 348)), (241, 195, 101))
        for x, y in CORES:
            check(frames["overview"].getpixel((214+x, 104+511-y)), PAPER)
    else:
        check(frames["moved"].getpixel((680, 295)), PAPER)
    return prepared


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=["build", "view", "camera"], required=True)
    parser.add_argument("--maps", type=Path)
    parser.add_argument("--project", type=Path)
    parser.add_argument("--player", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory(prefix="msav-survey-") as temp:
        if args.case == "build":
            if not args.maps:
                parser.error("build requires --maps")
            prepared = perf_counter()
            verify_map(args.maps, Path(temp))
        else:
            if not (args.project and args.player):
                parser.error("view and camera require --project and --player")
            args.project, args.player = args.project.resolve(), args.player.resolve()
            prepared = exercise(args, Path(temp))
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case=args.case, prep=prepared-START, checks=checked-prepared,
                          cleanup=end-checked, seconds=end-START)))
    if end-START > 10:
        raise TimeoutError(args.case)
