"""Check one viewer contract. Generate --out explicitly with examples/inspection/build.py first."""
from time import perf_counter

START = perf_counter()

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from examples.inspection import build as viewer
from test_msav import REFERENCE
from tools.msav_inspect import inspect_map


def expect(value, expected):
    if value != expected:
        raise AssertionError((value, expected))


def read(path):
    return json.loads(path.read_bytes())


def project(folder):
    # The manifest is closed. Even an extra directory or link is an error.
    expect({entry.name for entry in folder.parent.iterdir()}, {"project", "metrics.json"})
    expect(folder.is_symlink() or (folder.parent / "metrics.json").is_symlink(), False)
    files = {"blank.png", "tileset.json", "map.tilemap.json", "viewer.at", "project.json"}
    expect({entry.name for entry in folder.iterdir()}, files)
    for name in files:
        path = folder / name
        expect(path.is_file() and not path.is_symlink(), True)
    png = folder / "blank.png"
    with Image.open(png) as image:
        expect((image.format, image.mode, image.size), ("PNG", "RGBA", (1, 1)))
        expect(image.getpixel((0, 0)), (0, 0, 0, 0))
        expect(image.info, {})
    # The complete byte stream must be the empty image, without a trailing payload.
    blank = BytesIO()
    Image.new("RGBA", (1, 1)).save(blank, format="PNG")
    expect(png.read_bytes(), blank.getvalue())
    page = dict(id="blank", path="blank.png", width=1, height=1, sha256=sha256(png.read_bytes()).hexdigest())
    expect(read(folder / "tileset.json"),
           dict(schema="age.tileset/2", tile_px=1, atlases=[page],
                tiles=[dict(id=1, name="empty", atlas="blank", rect=[0, 0, 1, 1], solid=False)]))
    expect(read(folder / "map.tilemap.json"),
           dict(schema="age.tilemap/2", tileset="tileset.json",
                projection=dict(layout="square", tile_w=1, tile_h=1),
                layers=[{"name": "backdrop", "pass": "ground", "order": 0,
                         "cells": [dict(x=0, y=0, tile_id=1)]}]))
    doc = read(folder / "project.json")
    expect(set(doc), {"schema", "title", "viewport", "base_viewport", "stretch_mode", "stretch_aspect",
                      "tilemap", "camera", "player", "ui_tree", "sandbox_scripts", "auto_scripts"})
    expect(doc["schema"], "age.game2d/2")
    expect(doc["tilemap"], "map.tilemap.json")
    expect(doc["player"]["atlas"], "blank")
    expect(doc["sandbox_scripts"], True)
    expect(doc["auto_scripts"], dict(node_scripts=[dict(node_name="Inspector", script="viewer.at",
                                                       on_ready="ready", on_ui_action="navigate")]))
    expect(doc["ui_tree"]["strict_textures"], True)
    expect(doc["ui_tree"]["focused_id"], "onset")
    lines = ["fn summary_values(sample str) Str {"]
    for key, names in (("onset", 45), ("aegis", 41)):
        _, title, side, packed, *_ = REFERENCE[key]
        commands = (f'kv_set|title|{title};kv_set|size|{side} x {side};'
                    f'kv_set|cells|{side**2:,};kv_set|used|{names};kv_set|packed|{packed:,} B')
        lines.append(f'    if sample == "{key}" {{ return "{commands}" }}')
    lines.extend(['    return ""', '}', ''])
    template = (ROOT / "examples/inspection/viewer.at").read_text(encoding="utf8")
    expect((folder / "viewer.at").read_text(encoding="utf8"), template + "\n" + "\n".join(lines))
    for name in ("project.json", "viewer.at"):
        data = (folder / name).read_bytes().lower()
        for forbidden in (b".msav", b".aatls", b"assets-raw", b"data:image", b"metrics.json"):
            expect(forbidden in data, False)


def nodes(tree):
    yield tree
    for child in tree.get("children", ()):
        yield from nodes(child)


def binding(repo, root, key):
    path = repo / "core/assets/maps/erekir" / (key + ".msav")
    frozen = REFERENCE[key]
    expect(sha256(path.read_bytes()).hexdigest(), frozen[0])
    sample = inspect_map(path)
    layers = sample.pop("counts")
    # Use the pinned sprite audit as a second oracle, independent of measure().
    names, variants = (45, 24) if key == "onset" else (41, 20)
    atlas = repo / "core/assets/sprites"
    sample.update(
        names=dict(exact=18, variant=variants, partial=2, missing=0, ambiguous=0, excluded=1, names=names),
        pngs=2208, atlas=(atlas / "sprites.aatls").is_file(),
        fallback=(atlas / "fallback/sprites.aatls").is_file(),
        floors=[list(row) for row in sorted(layers["floor"].items(), key=lambda row: (-row[1], row[0]))[:5]],
        distinct={k: len(row) for k, row in layers.items()},
        nonempty={k: sum(v for n, v in row.items() if n != "air") for k, row in layers.items()})
    metrics = read(root / "metrics.json")
    expect(set(metrics), {"onset", "aegis"})
    expect(metrics[key], sample)
    folder = root / "project"
    controls = list(nodes(read(folder / "project.json")["ui_tree"]["root"]))
    index = {node["id"]: node for node in controls}
    expect(len(index), len(controls))
    expect({node["kind"]["type"] for node in controls}, {"panel", "button", "label"})
    expect(index[key]["kind"]["action_id"], "sample_" + key)
    charts = dict(layers=sample["floors"], file=list(sample["regions"].items()),
                  art=[("Exact stem", 18), ("Numbered variants", variants), ("Partial series", 2),
                       ("No candidate", 0), ("Ambiguous", 0), ("Excluded", 1)])
    for tab, pairs in charts.items():
        prefix = key + "_" + tab
        expect(index[tab]["kind"]["action_id"], "tab_" + tab)
        expect(index[prefix]["visible"], False)
        maximum = max(value for _, value in pairs)
        for i, (label, value) in enumerate(pairs):
            bar = prefix + "Bar" + str(i)
            expect(index[bar + "Key"]["kind"]["text"], label)
            expect(index[bar + "Value"]["kind"]["text"], f"{value:,}")
            expect(bar in index, value > 0)
            if value:
                x, _, end, _ = index[bar]["offset"]
                expect(end - x, max(1, round(214 * value / maximum)))
    details = dict(
        layers=[len(layers["floor"]), sample["nonempty"]["overlay"], sample["nonempty"]["block"],
                frozen[6], frozen[7]],
        file=[11, frozen[4], sample["content_count"], sample["patch_count"], frozen[4] - sum(frozen[5])],
        art=[2208, names, "Present" if sample["atlas"] else "Absent",
             "Present" if sample["fallback"] else "Absent", "Unverified"])
    for tab, values in details.items():
        for i, value in enumerate(values):
            expect(index[f"{key}_{tab}Stat{i}Value"]["kind"]["text"],
                   f"{value:,}" if isinstance(value, int) else value)


ERRORS = {
    "wrong-title": "unexpected metadata name",
    "layer-total": "layer totals disagree",
    "sprite-total": "sprite classification totals disagree",
    "unsafe-floor": "unsafe or oversized floor label",
    "unknown-key": "unrecognized sample",
    "unsafe-summary": "invalid summary string",
}


def reject(case):
    # Synthetic producer faults exercise the real pre-export checks. Never call
    # the build entrypoint or create another project from within a test.
    if case == "unknown-key":
        viewer.accessors({"other": {}})
        return
    if case == "unsafe-summary":
        viewer.accessors({"onset": dict(width="1;break", height=2, cells=2,
                                        names={"names": 1}, compressed_bytes=1)})
        return
    counts = dict(floor={"safe": 2}, overlay={"air": 2}, block={"air": 2})
    stats = dict(name="Aegis" if case == "wrong-title" else "The Onset", cells=2, counts=counts)
    if case == "layer-total":
        counts["overlay"]["air"] = 1
    if case == "unsafe-floor":
        counts["floor"] = {"x;kv_set|other": 2}
    summary = dict(exact=1, variant=0, partial=0, missing=0, ambiguous=0, excluded=1,
                   names=9 if case == "sprite-total" else 2)
    with patch.object(viewer, "inspect_map", return_value=stats), \
         patch.object(viewer, "audit_sprites", return_value=dict(summary=summary)):
        viewer.measure(Path("."), "onset")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True, choices=["project", "onset", "aegis", *ERRORS])
    parser.add_argument("--out", type=Path)
    parser.add_argument("--repo", type=Path)
    args = parser.parse_args()
    prepared = perf_counter()
    if args.case in ERRORS:
        try:
            reject(args.case)
        except ValueError as exc:
            expect(ERRORS[args.case] in str(exc), True)
        else:
            raise AssertionError(f"{args.case} accepted")
    elif not args.out or not (args.out / "project").is_dir():
        parser.error("--out must contain the previously prepared viewer project")
    elif args.case == "project":
        project(args.out / "project")
    elif not args.repo:
        parser.error("--repo must name the local reference checkout")
    else:
        binding(args.repo, args.out, args.case)
    finished = perf_counter()
    print(json.dumps(dict(case=args.case, prep=prepared-START, checks=finished-prepared,
                          seconds=finished-START)))
    if finished - START > 10:
        raise TimeoutError(args.case)
