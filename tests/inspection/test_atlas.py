"""One check per invocation. Prepare all three local inspector projects first."""
from time import perf_counter
START = perf_counter()

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops
from test_msav import REFERENCE, ROOT, check
from test_aatls import REFERENCE as PACKS

sys.path.insert(0, str(ROOT/"tests"/"client"))
from menu_probe import click, shot, read_capture, ESC

# Independent declarations from the nine Java definitions in java-atlas-loading.md.
CORE = "core-bastion"
ORE = "ore-wall-beryllium"
COUNTS = {CORE: 16, ORE: 6, "rhyolite": 411, "yellow-stone": 367, "rough-rhyolite": 4,
          "rhyolite-crater": 1, "yellow-stone-vent": 9, "yellow-stone-wall": 64, "rhyolite-wall": 1}
REGIONS = {
    CORE: dict(base=CORE, team=CORE+"-team-sharded", thruster1=CORE+"-thruster1",
               thruster2=CORE+"-thruster2"),
    ORE: {f"variant{n}": ORE+str(n) for n in (1, 2, 3)},
}
for name in list(COUNTS)[2:]:
    group = {"yellow-stone-vent": "yellow-stone", "rhyolite-crater": "rhyolite"}.get(name, name)
    wall = name.endswith("-wall")
    count = 2 if wall or name.endswith("-vent") else 3
    REGIONS[name] = {f"variant{n}": name+str(n) for n in range(1, count+1)}
    REGIONS[name]["large" if wall else "edge"] = name+"-large" if wall else group+"-edge"
ADVANCE, SMALL, MAIN = click(1000, 590), click(1120, 45), click(950, 45)
MISSING, BACKUP = click(1140, 675), click(920, 675)


def read(path):
    return json.loads(path.read_bytes())


def manifest(root):
    metrics = read(root/"default/metrics.json")
    area = metrics["area"]
    check(area["sha256"], REFERENCE["onset"][0])
    check((area["core"], area["eye"], area["bounds"]), ([276, 107], [277, 404], [259, 97, 294, 118]))
    check(area["air"], dict(floor=0, overlay=786, block=711))
    check({n: r["cells"] for n, r in area["content"].items()}, COUNTS)
    for layer, air in area["air"].items():
        check(air+sum(r["cells"] for r in area["content"].values() if r["layer"] == layer), 792)
    check(metrics["raw_files"], 2208)
    check(metrics["different_visible"], [])
    check(metrics["different_pixels"], ["clear-effect", CORE, CORE+"-team", CORE+"-team-sharded",
                                        CORE+"-thruster1"])
    check(read(root/"compact/metrics.json")["packs"], metrics["packs"])
    calibrate = read(root/"calibration/metrics.json")
    for pack, table in metrics["packs"].items():
        check(table["sha256"], PACKS[pack][0])
        check((table["total"], table["unique"], len(table["duplicate_names"])), (5200, 5161, 39))
        check(len(table["records"]), 32)
        check("rough-rhyolite4" in table["records"], False)
        check({k for k, r in table["records"].items() if not r["raw_matches"]},
              {CORE+"-team-sharded", "rough-rhyolite-edge", "rhyolite-edge", "yellow-stone-edge"})
        records = table["records"]
        check(records[CORE]["rect"], [637, 1443, 128, 128] if pack == "main" else [521, 1919, 128, 128])
        check(records[CORE]["page"], 0 if pack == "main" else 2)
        check(records[CORE+"-thruster1"]["offset"], [6, 8, 200, 106])
        check(records["rhyolite-edge"]["rect"][2:], [96, 96])
        check(records[CORE]["visible_sha256"], "bc313a40178fee5efcb09d4c59ea486007cda0583fc9ac0d1d0489b700178fb3")
        for name, roles in REGIONS.items():
            actual = table["bindings"][name]
            check({k: b["key"] for k, b in actual.items()}, roles)
            check({b["route"] for b in actual.values()}, {"direct"})
        for key, r in records.items():
            target = calibrate["packs"][pack]["records"][key]
            ox, oy = target["window"]
            _, x, y, w, h = target["chart"]
            check([x+ox, y+oy, w, h], r["rect"])
    for folder in ("default", "compact", "calibration"):
        project = root/folder/"project"
        pages = read(project/"tileset.json")["atlases"]
        forbidden = {p["sha256"] for t in metrics["packs"].values() for p in t["pages"]}
        for p in pages:
            digest = sha256((project/p["path"]).read_bytes()).hexdigest()
            check(p["sha256"], digest)
            check(digest in forbidden, False)
        check(list(project.rglob("*.msav")), [])


def controls(case):
    if case in ("main", "fallback"):
        actions = [shot("base")]
        for i, roles in enumerate(REGIONS.values()):
            actions += [click(128, 186+i*52)] + [ADVANCE]*(len(roles)-1)
        return [*actions, shot("wall")]
    if case == "missing":
        return [MISSING, shot("empty")]
    if case == "recover":
        return [MISSING, shot("empty"), ESC, shot("base"), BACKUP, shot("generic")]
    if case == "switch":
        return [ADVANCE, shot("team"), SMALL, shot("alternate"), MAIN, shot("again")]
    return [shot("core"), SMALL, shot("small"), click(125, 238), shot("ore")]


def exercise(case, root, player, temp):
    folder = {"fallback": "compact", "uv": "calibration"}.get(case, "default")
    project = root/folder/"project"
    packs = read(project.parent/"metrics.json")["packs"]
    actions = controls(case)
    script, report = temp/"steps.json", temp/"report.json"
    script.write_text(json.dumps(actions), encoding="utf8")
    prepared = perf_counter()
    p = subprocess.run([player, "--project", project, "--script", script,
                        "--report", report, "--out-dir", temp], cwd=temp,
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.PIPE, timeout=max(.01, 9.35-(prepared-START)))
    if p.returncode:
        raise RuntimeError((p.returncode, p.stderr[-600:]))
    d = read(report)
    check((d["script_error_count"], d["last_script_error"], d["fixed_ticks"]), (0, None, 0))
    check([r["label"] for r in d["captures"]], [a["label"] for a in actions if a["op"] == "capture"])
    kv = d["script_kv"]
    frames = {r["label"]: read_capture(temp, r).crop((385, 176, 769, 560)) for r in d["captures"]}

    def chart(label, pack, key):
        page, x, y, w, h = packs[pack]["records"][key]["chart"]
        with Image.open(project/(page+".png")) as png:
            expected = png.convert("RGB").crop((x, y, x+w, y+h))
            check(sha256(frames[label].tobytes()).digest(), sha256(expected.tobytes()).digest())

    if case in ("main", "fallback"):
        check(kv["pack"], case)
        expected = {f"bound_{case}_{name}_{field}": key
                    for name, roles in REGIONS.items() for field, key in roles.items()}
        check(len(expected), 32)
        check({k: v for k, v in kv.items() if k.startswith("bound_")}, expected)
        chart("base", case, CORE)
        chart("wall", case, "rhyolite-wall-large")
    if case in ("missing", "recover"):
        # Text antialiasing uses hundreds of tones. Check the exact ink bounds
        # and all pixels outside them, including the previous crosshair.
        empty = frames["empty"]
        ink = ImageChops.difference(empty, Image.new("RGB", empty.size, (25, 38, 51)))
        check(ink.getbbox(), (75, 163, 310, 188))
        check(empty.crop((75, 163, 310, 188)).getextrema()[0][1] >= 225, True)
        check(frames["empty"].getpixel((65, 141)) != (255, 195, 106), True)
        if case == "missing":
            check(kv["bound_main_core-bastion_base"], "unbound")
            check([kv[k] for k in ("route", "region", "page", "rect", "hash")],
                  ["missing", "unbound", "none", "none", "none"])
        else:
            check((kv["route"], kv["region"]), ("fallback", CORE+"-team"))
            chart("base", "main", CORE)
            chart("generic", "main", CORE+"-team")
    if case == "switch":
        check((kv["region"], kv["page"], kv["rect"]),
              (CORE+"-team-sharded", "1   /   4096 x 4096", "620   1183   128   128"))
        for label, pack in (("team", "main"), ("alternate", "fallback"), ("again", "main")):
            chart(label, pack, CORE+"-team-sharded")
    if case == "uv":
        check((kv["pack"], kv["region"], kv["rect"]), ("fallback", ORE+"1", "1879   933   32   32"))
        for label, x, y, page in (("core", 637, 1443, 0), ("small", 521, 1919, 2), ("ore", 1879, 933, 4)):
            img = frames[label]
            check(img.getpixel((192, 192)), (x%256, y%256, 50+page*20))
            check([img.getpixel(p) for p in [(0, 0), (383, 0), (0, 383), (383, 383)]],
                  [(255, 195, 106), (72, 201, 222), (170, 137, 239), (121, 236, 166)])
    return prepared


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--player", type=Path, required=True)
    parser.add_argument("--case", required=True,
                        choices=["manifest", "main", "fallback", "switch", "missing", "recover", "uv"])
    args = parser.parse_args()
    with TemporaryDirectory(prefix="atlas-inspection-") as temp:
        prepared = perf_counter()
        if args.case == "manifest":
            manifest(args.root)
        else:
            prepared = exercise(args.case, args.root.resolve(), args.player.resolve(), Path(temp))
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case=args.case, prep=prepared-START, checks=checked-prepared,
                          cleanup=end-checked, seconds=end-START)))
    if end-START > 10:
        raise TimeoutError(args.case)
