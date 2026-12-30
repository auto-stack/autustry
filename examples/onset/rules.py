"""Full 512x512 deterministic terrain & building extraction for Mindustry Stage 1 (The Onset)."""
from array import array
from collections import Counter, deque
from dataclasses import dataclass
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
sys.path.insert(0, str(REPO_ROOT))
from examples.terrain.rules import (
    D8,
    VENT_OFFSETS,
    point2_pack,
    random_seed_float,
    random_seed_int,
)
from tools.msav_inspect import load_grid

# Exact Blocks.java registration order determines blendId priority for all 15 floors in onset.msav.
BLEND_GROUP: dict[str, tuple[str, int]] = {
    "molten-slag": ("molten-slag", 0),
    "rhyolite": ("rhyolite", 1),
    "rhyolite-crater": ("rhyolite", 1),
    "rhyolite-vent": ("rhyolite", 1),
    "rough-rhyolite": ("rough-rhyolite", 2),
    "regolith": ("regolith", 3),
    "yellow-stone": ("yellow-stone", 4),
    "yellow-stone-vent": ("yellow-stone", 4),
    "carbon-stone": ("carbon-stone", 5),
    "carbon-vent": ("carbon-stone", 5),
    "beryllic-stone": ("beryllic-stone", 6),
    "yellow-stone-plates": ("yellow-stone-plates", 7),
    "arkycite-floor": ("arkycite-floor", 8),
    "arkyic-stone": ("arkyic-stone", 9),
    "core-zone": ("core-zone", 10),
}

# Variant counts from Blocks.java (0 means single unnumbered region).
FLOOR_VARIANTS: dict[str, int] = {
    "molten-slag": 0,
    "rhyolite": 3,
    "rhyolite-crater": 3,
    "rough-rhyolite": 3,
    "regolith": 3,
    "yellow-stone": 3,
    "carbon-stone": 4,
    "beryllic-stone": 4,
    "yellow-stone-plates": 3,
    "arkycite-floor": 0,
    "arkyic-stone": 3,
    "core-zone": 0,
}

# Vent parent floor rendered underneath the 3x3 vent sprite.
VENT_PARENT: dict[str, str] = {
    "rhyolite-vent": "rhyolite",
    "carbon-vent": "carbon-stone",
    "yellow-stone-vent": "yellow-stone",
}

WALL_VARIANTS: dict[str, int] = {
    "regolith-wall": 2,
    "yellow-stone-wall": 2,
    "rhyolite-wall": 2,
    "carbon-wall": 2,
    "beryllic-stone-wall": 2,
    "arkyic-wall": 3,
    "red-stone-wall": 3,
    "graphitic-wall": 3,
}

TALL_VARIANTS: dict[str, int] = {
    "crystal-blocks": 3,
    "crystal-orbs": 3,
}

FLOOR_ORE_VARIANTS: dict[str, int] = {
    "ore-tungsten": 3,
}

WALL_ORE_VARIANTS: dict[str, int] = {
    "ore-wall-beryllium": 3,
}

BUILDING_SIZES: dict[str, int] = {
    "beam-node": 1,
    "beryllium-wall": 1,
    "beryllium-wall-large": 2,
    "breach": 3,
    "cliff-crusher": 2,
    "core-bastion": 4,
    "duct": 1,
    "duct-bridge": 1,
    "duct-router": 1,
    "overflow-duct": 1,
    "plasma-bore": 2,
    "reinforced-bridge-conduit": 1,
    "reinforced-conduit": 1,
    "reinforced-liquid-tank": 3,
    "reinforced-payload-conveyor": 3,
    "silicon-arc-furnace": 3,
    "tank-fabricator": 3,
    "turbine-condenser": 3,
    "world-processor": 1,
}

EDGE_GROUPS = sorted({grp for grp, _ in BLEND_GROUP.values()})
DARK_RADIUS = 4


@dataclass
class OnsetFullMap:
    source_sha256: str
    width: int
    height: int
    floor_grid: list[str]  # row-major in AGE coordinates (y_age=0 is north)
    edge_layers: dict[int, list[tuple[int, int, str]]]  # bid -> [(ax, ay, tile_name)]
    vents: list[tuple[int, int, str]]
    floor_overlays: list[tuple[int, int, str]]
    walls: list[tuple[int, int, str]]
    wall_overlays: list[tuple[int, int, str]]
    tall_shadows: list[tuple[int, int, str]]
    tall_blocks: list[tuple[int, int, str]]
    bldg_base: list[tuple[int, int, str, int]]  # (ax, ay, tile_name, rot90)
    bldg_top: list[tuple[int, int, str, int]]
    bldg_team: list[tuple[int, int, str, int]]
    shadow_mask: bytearray  # AGE row-major 0 or 181
    dark_alpha: bytearray   # AGE row-major 0..255
    cores: list[dict]
    counts: dict


def _tiling_variant(base: str, x: int, y: int, width: int, height: int,
                    at_name, rot: int) -> int:
    """Simplified neighbor mask (0..4) for duct / reinforced-conduit top visuals."""
    # Map file-space cardinal directions relative to rotation (0=E,1=N,2=W,3=S).
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    # Check inputs from left, back, right relative to facing `rot`.
    left = dirs[(rot + 1) & 3]
    back = dirs[(rot + 2) & 3]
    right = dirs[(rot + 3) & 3]

    def connects(dx: int, dy: int) -> bool:
        nx, ny = x + dx, y + dy
        if not (0 <= nx < width and 0 <= ny < height):
            return False
        nb = at_name(nx, ny)
        if base == "duct":
            return nb in ("duct", "duct-bridge", "duct-router", "overflow-duct",
                          "silicon-arc-furnace", "tank-fabricator", "cliff-crusher",
                          "plasma-bore", "core-bastion", "breach")
        return nb in ("reinforced-conduit", "reinforced-liquid-tank",
                      "tank-fabricator", "turbine-condenser", "core-bastion")

    l = connects(*left)
    b = connects(*back)
    r = connects(*right)
    if l and r and b:
        return 3  # 3-way junction
    if b and l:
        return 1
    if b and r:
        return 1
    if l and r:
        return 2
    if l or r:
        return 1
    return 0


def _compute_darkness(width: int, height: int, is_wall: bytearray) -> bytearray:
    """Fast BFS matching Mindustry World.getWallDarkness (darkRadius = 4) in AGE row-major order."""
    total = width * height
    dist = bytearray([255]) * total
    q = deque()
    for i in range(total):
        if not is_wall[i]:
            dist[i] = 0
            q.append(i)
    while q:
        idx = q.popleft()
        d = dist[idx]
        if d >= DARK_RADIUS:
            continue
        nd = d + 1
        x = idx % width
        y = idx // width
        if x > 0 and dist[idx - 1] > nd:
            dist[idx - 1] = nd
            q.append(idx - 1)
        if x + 1 < width and dist[idx + 1] > nd:
            dist[idx + 1] = nd
            q.append(idx + 1)
        if y > 0 and dist[idx - width] > nd:
            dist[idx - width] = nd
            q.append(idx - width)
        if y + 1 < height and dist[idx + width] > nd:
            dist[idx + width] = nd
            q.append(idx + width)

    out = bytearray(total)
    for i in range(total):
        if is_wall[i] and dist[i] > 1:
            darkness = min(dist[i] - 1, DARK_RADIUS)
            out[i] = min(255, round(min((darkness + 0.5) / 4.0, 1.0) * 255))
    return out


def extract_erekir_map(msav_path: Path, expected_name: str | None = None) -> OnsetFullMap:
    grid = load_grid(msav_path)
    if expected_name is not None and grid.name != expected_name:
        raise ValueError(f"expected {expected_name!r}, got {grid.name!r} {grid.width}x{grid.height}")
    w, h = grid.width, grid.height
    total = w * h
    names = grid.names
    floor_arr = grid.floor
    overlay_arr = grid.overlay
    block_arr = grid.block
    bldg_arr = grid.building

    def block_name(fx: int, fy: int) -> str:
        return names[block_arr[fy * w + fx]]

    floor_grid = [""] * total
    edge_layers: dict[int, list[tuple[int, int, str]]] = {i: [] for i in range(11)}
    vents: list[tuple[int, int, str]] = []
    floor_overlays: list[tuple[int, int, str]] = []
    walls: list[tuple[int, int, str]] = []
    wall_overlays: list[tuple[int, int, str]] = []
    tall_shadows: list[tuple[int, int, str]] = []
    tall_blocks: list[tuple[int, int, str]] = []
    bldg_base: list[tuple[int, int, str, int]] = []
    bldg_top: list[tuple[int, int, str, int]] = []
    bldg_team: list[tuple[int, int, str, int]] = []

    shadow_mask = bytearray(total)
    is_static_wall = bytearray(total)
    shadow_alpha = round(0.71 * 255)
    large_wall_cells = 0

    for fy in range(h):
        ay = h - 1 - fy
        age_row = ay * w
        file_row = fy * w
        for fx in range(w):
            fi = file_row + fx
            ai = age_row + fx
            fl = names[floor_arr[fi]]
            ov = names[overlay_arr[fi]]
            bl = names[block_arr[fi]]
            packed = point2_pack(fx, fy)

            # 1. Floor (vents draw parent underneath).
            base_fl = VENT_PARENT.get(fl, fl)
            fvar = FLOOR_VARIANTS[base_fl]
            if fvar > 0:
                ftile = f"{base_fl}{random_seed_int(packed, 0, fvar - 1) + 1}"
            else:
                ftile = base_fl
            floor_grid[ai] = ftile

            # 2. Adjacent edges ordered by blendId.
            _, my_bid = BLEND_GROUP[fl]
            seen_edges = None
            for dx, dy in D8:
                nx, ny = fx + dx, fy + dy
                if not (0 <= nx < w and 0 <= ny < h):
                    continue
                nfl = names[floor_arr[ny * w + nx]]
                ngroup, nbid = BLEND_GROUP[nfl]
                if nbid > my_bid:
                    if seen_edges is None:
                        seen_edges = set()
                    key = (nbid, dx, dy)
                    if key not in seen_edges:
                        seen_edges.add(key)
                        col = 1 - dx
                        row = 1 + dy
                        edge_layers[nbid].append((fx, ay, f"{ngroup}-edge-{col}-{row}"))

            # 3. 3x3 steam vent trigger (top-right cell in file Y-up coords).
            if fl in VENT_PARENT:
                ok = True
                for ox, oy in VENT_OFFSETS:
                    nx, ny = fx + ox, fy + oy
                    if not (0 <= nx < w and 0 <= ny < h) or names[floor_arr[ny * w + nx]] != fl:
                        ok = False
                        break
                if ok:
                    v_idx = random_seed_int(packed, 0, 1) + 1
                    vents.append((fx - 1, h - 1 - (fy - 1), f"{fl}{v_idx}"))

            # 4. Floor ore overlay.
            if ov in FLOOR_ORE_VARIANTS:
                ov_idx = random_seed_int(packed, 0, FLOOR_ORE_VARIANTS[ov] - 1) + 1
                floor_overlays.append((fx, ay, f"{ov}{ov_idx}"))

            # 5. Shadow mask (static walls + occupied building cells).
            if bl in WALL_VARIANTS:
                shadow_mask[ai] = shadow_alpha
                is_static_wall[ai] = 1
                rx, ry = (fx // 2) * 2, (fy // 2) * 2
                eq = (
                    0 <= rx + 1 < w
                    and 0 <= ry + 1 < h
                    and block_arr[ry * w + rx] == block_arr[fi]
                    and block_arr[ry * w + rx + 1] == block_arr[fi]
                    and block_arr[(ry + 1) * w + rx] == block_arr[fi]
                    and block_arr[(ry + 1) * w + rx + 1] == block_arr[fi]
                )
                if eq and random_seed_float(point2_pack(rx, ry)) < 0.5:
                    qx = fx % 2
                    qy = 1 - (fy % 2)
                    walls.append((fx, ay, f"{bl}-large-{qx}-{qy}"))
                    large_wall_cells += 1
                else:
                    wv = random_seed_int(packed, 0, WALL_VARIANTS[bl] - 1) + 1
                    walls.append((fx, ay, f"{bl}{wv}"))
            elif bl in TALL_VARIANTS:
                tv = random_seed_int(packed, 0, TALL_VARIANTS[bl] - 1) + 1
                tall_shadows.append((fx, ay, f"{bl}-shadow{tv}"))
                tall_blocks.append((fx, ay, f"{bl}{tv}"))
            elif bldg_arr[fi] > 0:
                shadow_mask[ai] = shadow_alpha

            # 6. Wall ore overlay.
            if ov in WALL_ORE_VARIANTS:
                ov_idx = random_seed_int(packed, 0, WALL_ORE_VARIANTS[ov] - 1) + 1
                wall_overlays.append((fx, ay, f"{ov}{ov_idx}"))

    # 7. Buildings (all centers with rotation & team from msav_inspect.Grid.building_meta).
    cores: list[dict] = []
    bldg_counts = Counter()
    for fi, (rot, team) in sorted(grid.building_meta.items()):
        fx = fi % w
        fy = fi // w
        ay = h - 1 - fy
        bl = names[block_arr[fi]]
        r90 = rot & 3
        bldg_counts[bl] += 1

        if bl == "core-bastion":
            team_tile = (
                "core-bastion-team-sharded"
                if team == 1
                else ("core-bastion-team-malis" if team == 3 else "core-bastion-team")
            )
            bldg_base.append((fx, ay, "core-bastion", 0))
            bldg_team.append((fx, ay, team_tile, 0))
            cores.append(dict(file=[fx, fy], age=[fx + 1, ay], team=team, rot=r90))
        elif bl == "duct":
            tv = _tiling_variant("duct", fx, fy, w, h, block_name, r90)
            bldg_base.append((fx, ay, "duct-bottom", r90))
            bldg_top.append((fx, ay, f"duct-top-{tv}", r90))
        elif bl == "reinforced-conduit":
            tv = _tiling_variant("reinforced-conduit", fx, fy, w, h, block_name, r90)
            bldg_top.append((fx, ay, f"reinforced-conduit-top-{tv}", r90))
        elif bl == "duct-bridge":
            bldg_base.append((fx, ay, "duct-bridge", 0))
            bldg_top.append((fx, ay, "duct-bridge-dir", r90))
        elif bl == "reinforced-bridge-conduit":
            bldg_base.append((fx, ay, "reinforced-bridge-conduit", 0))
            bldg_top.append((fx, ay, "duct-bridge-dir", r90))
        elif bl == "reinforced-payload-conveyor":
            bldg_base.append((fx, ay, "reinforced-payload-conveyor", r90))
        elif bl == "duct-router":
            bldg_base.append((fx, ay, "duct-router", 0))
            bldg_top.append((fx, ay, "duct-router-top", r90))
        elif bl == "overflow-duct":
            bldg_base.append((fx, ay, "overflow-duct", 0))
            bldg_top.append((fx, ay, "overflow-duct-top", 0))
        elif bl == "reinforced-liquid-tank":
            bldg_base.append((fx, ay, "reinforced-liquid-tank-bottom", 0))
            bldg_top.append((fx, ay, "reinforced-liquid-tank", 0))
        elif bl == "turbine-condenser":
            bldg_base.append((fx, ay, "turbine-condenser", 0))
            bldg_top.append((fx, ay, "turbine-condenser-rotator", 0))
        elif bl == "plasma-bore":
            bldg_base.append((fx, ay, "plasma-bore", 0))
            bldg_top.append((fx, ay, "plasma-bore-top", r90))
        elif bl == "cliff-crusher":
            bldg_base.append((fx, ay, "cliff-crusher", 0))
            bldg_top.append((fx, ay, "cliff-crusher-top", r90))
        elif bl == "tank-fabricator":
            bldg_base.append((fx, ay, "tank-fabricator", r90))
            bldg_top.append((fx, ay, "tank-fabricator-top", r90))
        elif bl == "breach":
            bldg_base.append((fx, ay, "reinforced-block-3", 0))
            bldg_top.append((fx, ay, "breach", r90))
        elif bl in ("beryllium-wall", "beryllium-wall-large", "beam-node",
                    "silicon-arc-furnace", "world-processor"):
            bldg_base.append((fx, ay, bl, 0))
        else:
            raise ValueError(f"unhandled building {bl!r} at {(fx, fy)}")

    dark_alpha = _compute_darkness(w, h, is_static_wall)

    counts = dict(
        cells=total,
        floors=len({names[i] for i in floor_arr}),
        overlays=len({names[i] for i in overlay_arr} - {"air"}),
        blocks=len({names[i] for i in block_arr} - {"air"}),
        edge_placements=sum(len(v) for v in edge_layers.values()),
        vents=len(vents),
        floor_overlays=len(floor_overlays),
        walls=len(walls),
        large_wall_cells=large_wall_cells,
        wall_overlays=len(wall_overlays),
        tall_blocks=len(tall_blocks),
        building_centers=len(grid.building_meta),
        cores=len(cores),
        buildings_by_type=dict(sorted(bldg_counts.items())),
    )
    cores.sort(key=lambda c: (c["team"], c["file"][1], c["file"][0]))
    return OnsetFullMap(
        source_sha256=grid.source_sha256,
        width=w,
        height=h,
        floor_grid=floor_grid,
        edge_layers=edge_layers,
        vents=vents,
        floor_overlays=floor_overlays,
        walls=walls,
        wall_overlays=wall_overlays,
        tall_shadows=tall_shadows,
        tall_blocks=tall_blocks,
        bldg_base=bldg_base,
        bldg_top=bldg_top,
        bldg_team=bldg_team,
        shadow_mask=shadow_mask,
        dark_alpha=dark_alpha,
        cores=cores,
        counts=counts,
    )


def extract_onset(msav_path: Path) -> OnsetFullMap:
    grid = extract_erekir_map(msav_path, "The Onset")
    if grid.width != 512 or grid.height != 512:
        raise ValueError(f"expected The Onset 512x512, got {grid.width}x{grid.height}")
    return grid
