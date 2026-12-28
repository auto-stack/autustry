"""Prepare a working Breakwater line, or its empty construction site."""
import argparse
import json
from pathlib import Path

from prepare_builder import create as create_builder
from prepare_world import ROOT, pack


def authority():
    # fixed_v1 loads a single module. Keep the builder's checks, command
    # parsing and atomic footprint edits identical in both scenes.
    builder = (ROOT / "src/builder.at").read_text(encoding="utf-8")
    production = (ROOT / "src/production.at").read_text(encoding="utf-8")
    shared, hooks, _ = builder.partition("fn on_fixed_command(")
    before = "    var token = anchor + 1"
    after = '    let e = write("version", read("version") + 1)'
    if not hooks or shared.count(before) != 1 or shared.count(after) != 1:
        raise ValueError("check production integration against builder.at")
    shared = shared.replace(
        before, "    if delta > 0 && kind == 1 && !has_ore(anchor) { return 9 }\n" + before)
    shared = shared.replace(after, after + "\n    let changed = edit_site(anchor, kind, delta)")
    return shared + production


def place(initial, kind, x, y):
    anchor = pack(x, y)
    side = initial[f"size/{kind}"]
    if (x < initial["left"] or y < initial["top"]
            or x + side > initial["right"] or y + side > initial["bottom"]):
        raise ValueError(f"starting site out of bounds at {x}, {y}")
    cells = [pack(x + dx, y + dy) for dy in range(side) for dx in range(side)]
    terrain = [initial.get(f"tile/{p}", 9) for p in cells]
    if (set(terrain) - {9, 22} or (kind == 1 and 22 not in terrain)
            or any(f"owner/{p}" in initial for p in cells)):
        raise ValueError(f"invalid starting site at {x}, {y}")
    for p in cells:
        initial[f"owner/{p}"] = anchor + 1
    initial[f"site/{initial['count']}"] = anchor
    initial[f"kind/{anchor}"] = kind
    for key in ("dir", "cargo", "blocked", "rotor", "entry"):
        initial[f"{key}/{anchor}"] = 0
    initial["count"] += 1
    initial["funds"] -= initial[f"cost/{kind}"]
    initial["alloy"] -= initial[f"alloy_cost/{kind}"]
    if kind == 3:
        initial["capacity"] += initial["depot_size"]


def create(out, empty=False):
    script = authority()
    create_builder(out)
    file = out / "project.json"
    project = json.loads(file.read_text(encoding="utf-8"))
    project["title"] = "Autustry / Breakwater Production"
    sim = project["simulation"]
    sim["world_input"]["builder"]["production"] = dict(cargo_rect=[512, 0, 32, 32])
    sim["commands"].extend(["turn", "ship"])
    sim["keys"].update(key_q="turn", key_f="ship", key_p="pause", key_o="resume",
                       key_n="single_step")
    initial = sim["initial"]
    initial.update(direction=0, phase=0, cycle=0, mined=0, stored=0, transit=0,
                   shipped=0, recovered=0, capacity=0, depot_size=16)
    if not empty:
        place(initial, 1, 1, 3)
        for x in range(3, 10):
            place(initial, 2, x, 4)
        place(initial, 3, 10, 3)
    (out / "world.at").write_bytes(script.encode())
    file.write_bytes((json.dumps(project, indent=2) + "\n").encode())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True, help="new AGE project directory")
    cli.add_argument("--empty", action="store_true", help="start with no buildings")
    args = cli.parse_args()
    create(args.out, args.empty)
    print(args.out.resolve())
