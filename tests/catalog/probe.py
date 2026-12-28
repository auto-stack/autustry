"""Exercise a real Auto selection, signal, UI, sprite and tile draw in directory and PCK."""
from time import perf_counter

START = perf_counter()

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from examples.catalog.build import build, write


CASES = ("normal", "reordered", "repacked", "vertical", "flip-x", "flip-y",
         "alias", "available",
         "no-signal", "ui-missing", "ui-outside")
ORE = [(24, 130, 210), (25, 206, 212)]
FLUX = [(255, 160, 60), (232, 65, 94)]
SENTINEL = (148, 48, 184)


def expect(actual, expected, field):
    if actual != expected:
        raise AssertionError(f"{field}: got {actual!r}, expected {expected!r}")


def scenario(root, case):
    layout = {"flip-x": "normal", "flip-y": "vertical"}.get(case, case)
    src = build(root/"input", layout)
    if case in ("flip-x", "flip-y"):
        # Flip only the right map cell. Other consumers of this region must
        # retain their own untransformed coordinates.
        level = json.loads((src/"map.tilemap.json").read_bytes())
        cell = level["layers"][0]["cells"][1]
        if case == "flip-x":
            cell["flip_x"] = True
        else:
            tiles = json.loads((src/"tileset.json").read_bytes())
            tiles["tiles"][1]["alternatives"] = [dict(id=1, flip_v=True)]
            cell["alternative_id"] = 1
            write(src/"tileset.json", tiles)
        write(src/"map.tilemap.json", level)
    doc = json.loads((src/"project.json").read_bytes())
    controls = doc["ui_tree"]["root"]["children"]
    # A constant reference is rendered by the same font, scale and device.
    controls[2]["kind"]["text"] = "item.bonus" if case == "available" else "item.flux"
    actions = [{"op":"capture", "label":"ready"}]
    end = "flux"
    if case in ("no-signal", "ui-missing", "ui-outside"):
        del doc["auto_scripts"]["node_scripts"][0]["on_signal"]
        if case == "ui-missing":
            controls[0]["kind"]["atlas"] = "missing"
        if case == "ui-outside":
            controls[0]["kind"]["rect"] = [4, 0, 1, 1]
    elif case in ("alias", "available"):
        end = case
    else:
        actions.extend([{"op":"ui_click", "px":[552, 216]}, {"op":"capture", "label":"flux"}])
        end = "fallback"
    button = {"alias":[402,272], "flux":[552,216]}.get(end, [552,272])
    actions.extend([{"op":"ui_click", "px":button}, {"op":"capture", "label":end}])
    write(src/"project.json", doc)
    write(root/"input.json", actions)
    return src, doc["title"], end


def inspect_frame(path, label, case, digest):
    expect(sha256(path.read_bytes()).hexdigest(), digest, label+" capture")
    with Image.open(path) as im:
        frame = im.convert("RGB")
    expect(frame.size, (640,320), "viewport")
    def sample(x, y, dx, dy):
        if case in ("vertical", "flip-y"):
            return [frame.getpixel((x,y-dy)), frame.getpixel((x,y+dy))]
        return [frame.getpixel((x-dx,y)), frame.getpixel((x+dx,y))]
    expect(sample(80,80,40,40), ORE, "left map tile")
    right = FLUX[::-1] if case in ("flip-x", "flip-y") else FLUX
    expect(sample(240,80,40,40), right, "right map tile")
    # A 160x80 TextureRect has a 76x76 centered image. Its side margins
    # must be panel background, even when the source aspect ratio is 2:1.
    bg = frame.getpixel((390,56))
    expect(frame.getpixel((420,56)), bg, "UI margin")
    icon = sample(480,56,18,18)
    sprite = sample(160,260,60,30)
    if case in ("no-signal","ui-missing","ui-outside"):
        expect(sprite, [(0,0,0)]*2, "no sprite without signal handler")
        expected = SENTINEL if case == "no-signal" else bg
        expect(icon, [expected]*2, "initial UI texture or skipped invalid binding")
    else:
        expected = ORE if label in ("ready","fallback") else FLUX
        expect(icon, expected, "UI icon")
        expect(sprite, expected, "scene sprite")
    live, reference = [frame.crop((340,y,620,y+32)) for y in (100,140)]
    if any(x.getcolors(1) is not None for x in (live,reference)):
        raise AssertionError("blank label")
    same = live.tobytes() == reference.tobytes()
    expect(same, label in ("flux","alias","available") and case not in
           ("no-signal","ui-missing","ui-outside"), "label vs literal")
    return sha256(live.tobytes()).hexdigest()


def invoke(tool, args, cwd):
    run = subprocess.run([tool, *args], cwd=cwd, capture_output=True, encoding="utf8",
                         errors="replace", timeout=max(.01, START+9.6-perf_counter()))
    if run.returncode:
        raise RuntimeError(f"{tool.name} exited {run.returncode}: {run.stderr[-650:]}")


def exercise(root, args, flag, source, end):
    out = root/flag.removeprefix("--")
    out.mkdir()
    report = out/"report.json"
    invoke(args.player, [flag, source, "--script", root/"input.json", "--out-dir", out,
                         "--report", report], out)
    data = json.loads(report.read_bytes())
    expect(data["script_error_count"], 0, "script errors")
    case = args.case
    request, selected, route = {
        "alias": ("quick","item.flux","alias"),
        "available": ("item.bonus","item.bonus","direct"),
        "fallback": ("item.bonus","item.ore","fallback"),
        "flux": ("item.flux","item.flux","direct"),
    }[end]
    active = case not in ("no-signal","ui-missing","ui-outside")
    values = dict(request=request, selected=selected, route=route, shown=selected if active else "none")
    expect(data["script_kv"], values, "Auto controller state")
    clicks = (["select.item.flux"] if end == "fallback" else []) + ["select."+request]
    expect(data["ui_actions_triggered"], clicks, "button actions")
    frames = data["captures"]
    expect([f["label"] for f in frames], ["ready"]+(["flux"] if end=="fallback" else [])+[end],
           "capture order")
    expect([s["signal"] for s in data["signals_dispatched"]], ["refresh"]*len(frames), "signals")
    expect(data["node_script_commands_executed"], (7 if active else 4)*len(frames), "commands")
    labels = {}
    for capture in frames:
        key = capture["label"]
        labels[key] = inspect_frame(out/(key+".png"), key, case, capture["sha256"])
    expect(labels["ready"] == labels[end], not active or end == "fallback", "label transition")
    hashes = [f["sha256"] for f in frames]
    print(flag, values, hashes)
    return data["script_kv"], hashes


def probe(root, args):
    src, title, end = scenario(root, args.case)
    prepared = perf_counter()
    direct = exercise(root, args, "--project", src, end)
    played = perf_counter()
    pack = root/"sample.pck"
    write(root/"export.json", [dict(op="export_pck", title=title, entry_point="project.json",
          platform="desktop_win64", out_pck=pack.name, out_manifest="manifest.json")])
    invoke(args.studio, ["--work-dir", src, "--script", root/"export.json", "--out-dir", root,
                         "--report", root/"exported.json"], root)
    manifest = json.loads((root/"manifest.json").read_bytes())
    files = sorted(e["path"] if isinstance(e,dict) else e for e in manifest["entries"])
    expect(files, ["first.png","map.tilemap.json","project.json","second.png",
                   "selection.at","tileset.json"], "runtime file set")
    (root/"input").rename(root/"detached")
    packed = perf_counter()
    expect(exercise(root, args, "--pck", pack, end), direct, "directory vs independent PCK")
    print(f"prep {prepared-START:.7f} directory {played-prepared:.7f} "
          f"export {packed-played:.7f} packed {perf_counter()-packed:.7f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--studio", type=Path, required=True)
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    args.player = args.player.resolve(strict=True)
    args.studio = args.studio.resolve(strict=True)
    try:
        with tempfile.TemporaryDirectory(prefix="age-catalog-") as tmp:
            probe(Path(tmp).resolve(), args)
            finished = perf_counter()
        print(f"cleanup {perf_counter()-finished:.7f}")
    finally:
        elapsed = perf_counter()-START
        print(f"{args.case} including cleanup {elapsed:.7f}s")
    if elapsed > 10:
        raise TimeoutError(args.case)
