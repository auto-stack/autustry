"""Inventory the complete cells around the survey's selected player core."""
from dataclasses import asdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from PIL import Image

from tools.aatls import load_atlas
from tools.msav_inspect import load_grid
from examples.survey.chart import focus

# Explicit diagnostic scope. Do not infer the variant count from filename suffixes.
SPECS = {
    "core-bastion": ("block", 0, None),
    "ore-wall-beryllium": ("overlay", 3, None),
    "rhyolite": ("floor", 3, "rhyolite"),
    "yellow-stone": ("floor", 3, "yellow-stone"),
    "rough-rhyolite": ("floor", 3, "rough-rhyolite"),
    "rhyolite-crater": ("floor", 3, "rhyolite"),
    "yellow-stone-vent": ("floor", 2, "yellow-stone"),
    "yellow-stone-wall": ("block", 2, None),
    "rhyolite-wall": ("block", 2, None),
}


def fields(name):
    """Requested fields in the inspector. The Auto controller resolves them again at runtime."""
    layer, count, group = SPECS[name]
    if name == "core-bastion":
        return {"base": [name], "team": [name+"-team-sharded", name+"-team"],
                "thruster1": [name+"-thruster1", "clear-effect"],
                "thruster2": [name+"-thruster2", "clear-effect"]}
    entries = {"variant"+str(i): [name+str(i)] for i in range(1, count+1)}
    if group:
        entries["edge"] = [group+"-edge"]
    if layer == "block":
        entries["large"] = [name+"-large"]
    return entries


def sample(path):
    grid = load_grid(path)
    eye, anchor = focus(grid, 1)
    if not anchor or grid.name != "The Onset":
        raise ValueError("expected The Onset with a team 1 core")
    x, y = anchor
    bounds = [x-17, y-10, x+18, y+11]
    if x < 17 or y < 10 or x+18 >= grid.width or y+11 >= grid.height:
        raise ValueError("incomplete sample window")
    items, air = {}, {}
    for layer in ("floor", "overlay", "block"):
        values = getattr(grid, layer)
        air[layer] = 0
        for v in range(y-10, y+12):
            for u in range(x-17, x+19):
                key = grid.names[values[v*grid.width+u]]
                if key == "air":
                    air[layer] += 1
                    continue
                if key not in SPECS or layer != SPECS[key][0]:
                    raise ValueError(f"unmapped {layer} at {(u, v)}")
                item = items.setdefault(key, dict(layer=layer, cells=0, sample=[u, v]))
                item["cells"] += 1
    if items.keys() != SPECS.keys():
        raise ValueError("player sample does not cover the nine expected content names")
    items["core-bastion"]["sample"] = anchor
    return dict(sha256=grid.source_sha256, bounds=bounds, core=anchor, eye=eye,
                air=air, content=items)


def raw_index(directory):
    names = {}
    for path in directory.rglob("*.png"):
        names.setdefault(path.stem, []).append(path)
    return names


def audit_pack(path, raw):
    atlas = load_atlas(path)
    wanted = {key for name in SPECS for choices in fields(name).values() for key in choices}
    pages, records = [], {}
    for page_id, page in enumerate(atlas.pages):
        pages.append(dict(file=page.name, size=[page.width, page.height], sha256=page.sha256))
        selected = [r for key, r in atlas.by_name.items() if key in wanted and r.page == page_id]
        if not selected:
            continue
        # Hash decoded texels at their actual coordinates, even when a page is
        # repacked. No original pixels enter the generated project.
        with (path.parent/page.name).open("rb") as stream:
            data = stream.read(16*1024*1024+1)
        if sha256(data).hexdigest() != page.sha256:
            raise ValueError("page changed during inspection")
        with Image.open(BytesIO(data)) as png:
            png.load()
            for r in selected:
                x, y, w, h = r.rect
                if max(w, h) > 512:
                    raise ValueError(f"oversized sample {r.name}")
                pixels = png.crop((x, y, x+w, y+h)).convert("RGBA").tobytes()
                visible = bytearray(pixels)
                for i in range(0, len(visible), 4):
                    if visible[i+3] == 0:
                        visible[i:i+3] = b"\0\0\0"
                paths = raw.get(r.name, [])
                records[r.name] = dict(**asdict(r), occurrences=atlas.duplicates.get(r.name, 1),
                                       visible_sha256=sha256(visible).hexdigest(),
                                       pixel_sha256=sha256(pixels).hexdigest(),
                                       raw_matches=len(paths),
                                       raw_sha256=sha256(paths[0].read_bytes()).hexdigest()
                                       if len(paths) == 1 else None)

    bindings = {}
    for name in SPECS:
        bound = {}
        for role, choices in fields(name).items():
            key = next((k for k in choices if k in records), None)
            if key is None:
                route = "missing"
            elif key != choices[0]:
                route = "fallback"
            else:
                route = "direct"
            bound[role] = dict(candidates=choices, key=key, route=route)
        bindings[name] = bound
    return atlas, dict(sha256=atlas.sha256, pages=pages,
                       total=len(atlas.regions), unique=len(atlas.by_name),
                       duplicate_names=atlas.duplicates,
                       records=records, bindings=bindings)


def measure(repo: Path, compiled: Path):
    source = repo/"core/assets/maps/erekir/onset.msav"
    area = sample(source)
    if sha256((compiled/"core/assets/maps/erekir/onset.msav").read_bytes()).hexdigest() != area["sha256"]:
        raise ValueError("source and compiled checkout have different map inputs")
    raw = raw_index(repo/"core/assets-raw/sprites")
    if not raw:
        raise ValueError("missing raw sprite directory")
    root = compiled/"core/assets/sprites"
    tables, packs = {}, {}
    for pack, base in (("main", root), ("fallback", root/"fallback")):
        tables[pack], packs[pack] = audit_pack(base/"sprites.aatls", raw)
    primary, secondary = (packs[k]["records"] for k in ("main", "fallback"))
    keys = primary.keys() | secondary.keys()
    differences = sorted(k for k in keys if primary.get(k, {}).get("pixel_sha256") !=
                         secondary.get(k, {}).get("pixel_sha256"))
    visible = sorted(k for k in differences if primary.get(k, {}).get("visible_sha256") !=
                     secondary.get(k, {}).get("visible_sha256"))
    return tables, dict(area=area, raw_files=sum(map(len, raw.values())), packs=packs,
                        different_pixels=differences, different_visible=visible)
