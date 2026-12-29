"""Deterministic terrain rule evaluation matching Mindustry 40da0047 / Arc 2f367c89."""
from dataclasses import dataclass
from pathlib import Path
from hashlib import sha256
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from tools.msav_inspect import load_grid
from examples.survey.chart import focus

MASK64 = (1 << 64) - 1
LONG_MIN_U64 = 1 << 63
MURMUR_A = 0xFF51AFD7ED558CCD
MURMUR_B = 0xC4CEB9FE1A85EC53

# Blocks.java registration order determines blendId priority for the 5 floor types.
BLEND_GROUP = {
    "rhyolite": ("rhyolite", 0),
    "rhyolite-crater": ("rhyolite", 0),
    "rough-rhyolite": ("rough-rhyolite", 1),
    "yellow-stone": ("yellow-stone", 2),
    "yellow-stone-vent": ("yellow-stone", 2),
}

FLOOR_VARIANTS = {
    "rhyolite": 3,
    "rhyolite-crater": 3,
    "rough-rhyolite": 3,
    "yellow-stone": 3,
    "yellow-stone-vent": 2,
}

WALL_VARIANTS = {
    "yellow-stone-wall": 2,
    "rhyolite-wall": 2,
}

ORE_VARIANTS = {
    "ore-wall-beryllium": 3,
}

# Arc Geometry.d8 order in file Y-up coordinates.
D8 = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
VENT_OFFSETS = [(-1, -1), (0, -1), (0, 0), (-1, 0), (-2, 0), (-2, -1), (-2, -2), (-1, -2), (0, -2)]


def _u64(x: int) -> int:
    return x & MASK64


def _i32(x: int) -> int:
    x &= 0xFFFFFFFF
    return x - 0x100000000 if x & 0x80000000 else x


def _i16(x: int) -> int:
    x &= 0xFFFF
    return x - 0x10000 if x & 0x8000 else x


def point2_pack(x: int, y: int) -> int:
    """Arc Point2.pack(int x, int y)."""
    return _i32(((_i16(x) << 16) & 0xFFFFFFFF) | (_i16(y) & 0xFFFF))


def _murmur_hash3(x: int) -> int:
    x = _u64(x)
    x = _u64(x ^ (x >> 33))
    x = _u64(x * MURMUR_A)
    x = _u64(x ^ (x >> 33))
    x = _u64(x * MURMUR_B)
    x = _u64(x ^ (x >> 33))
    return x


class ArcRand:
    """Bit-exact port of arc.math.Rand (Xorshift128+ with murmurHash3 seeding)."""

    def __init__(self, seed: int = 0):
        self.s0 = 0
        self.s1 = 0
        self.set_seed(seed)

    def set_seed(self, seed: int) -> None:
        s = _u64(seed)
        if s == 0:
            s = LONG_MIN_U64
        s0 = _murmur_hash3(s)
        s1 = _murmur_hash3(s0)
        self.s0 = s0
        self.s1 = s1

    def next_long_u64(self) -> int:
        s1 = self.s0
        s0 = self.s1
        self.s0 = s0
        s1 = _u64(s1 ^ (s1 << 23))
        new_s1 = _u64(s1 ^ s0 ^ (s1 >> 17) ^ (s0 >> 26))
        self.s1 = new_s1
        return _u64(new_s1 + s0)

    def next_int(self, n: int) -> int:
        if n <= 0:
            raise ValueError("n must be positive")
        while True:
            bits = self.next_long_u64() >> 1
            value = bits % n
            if bits - value + (n - 1) < (1 << 63):
                return value

    def next_float(self) -> float:
        # Exact IEEE-754 double -> float32 rounding matches Arc's nextFloat().
        import struct
        d = (self.next_long_u64() >> 40) * 5.9604644775390625e-8
        return struct.unpack("<f", struct.pack("<f", d))[0]


def _is_power_of_two(x: int) -> bool:
    return x != 0 and (x & (x - 1)) == 0


def random_seed_int(seed: int, lo: int, hi: int) -> int:
    """Bit-exact Arc Mathf.randomSeed(long seed, int min, int max)."""
    r = ArcRand(seed)
    if _is_power_of_two(hi):
        r.next_long_u64()  # seedr.nextInt() discarded when max is a power of two
    return r.next_int(hi - lo + 1) + lo


def random_seed_float(seed: int) -> float:
    """Bit-exact Arc Mathf.randomSeed(long seed)."""
    r = ArcRand(_u64(seed * 99999))
    return r.next_float()


def oracle_digest(x0: int = 259, y0: int = 97, x1: int = 294, y1: int = 118) -> str:
    """Matches tests/inspection/TerrainOracle.java byte-for-byte."""
    import struct
    h = sha256()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            packed = point2_pack(x, y)
            v2 = random_seed_int(packed, 0, 1)
            v3 = random_seed_int(packed, 0, 2)
            rx = (x // 2) * 2
            ry = (y // 2) * 2
            rpacked = point2_pack(rx, ry)
            lf = random_seed_float(rpacked)
            large = 1 if lf < 0.5 else 0
            bits = struct.unpack("<I", struct.pack("<f", lf))[0]
            row = f"{x},{y}|{packed}|{v2}|{v3}|{rx},{ry}|{large}|{bits:x}\n"
            h.update(row.encode("utf-8"))
    return h.hexdigest()


@dataclass
class TerrainSample:
    source_sha256: str
    map_width: int
    map_height: int
    bounds: tuple[int, int, int, int]  # x0, y0, x1, y1 inclusive (file coords)
    core_file: tuple[int, int]
    eye_age: tuple[int, int]
    cells: dict[tuple[int, int], dict]
    layers: dict[str, list[dict]]
    counts: dict[str, int]
    oracle_sha256: str


def extract_terrain(msav_path: Path) -> TerrainSample:
    grid = load_grid(msav_path)
    eye, anchor = focus(grid, 1)
    if not anchor or grid.name != "The Onset":
        raise ValueError("expected The Onset with team 1 core")
    cx, cy = anchor
    x0, y0, x1, y1 = cx - 17, cy - 10, cx + 18, cy + 11
    h = grid.height
    w = grid.width

    def at(x: int, y: int) -> tuple[str, str, str, int]:
        if not (0 <= x < w and 0 <= y < h):
            return ("air", "air", "air", 0)
        i = y * w + x
        return (
            grid.names[grid.floor[i]],
            grid.names[grid.overlay[i]],
            grid.names[grid.block[i]],
            grid.building[i],
        )

    def age_xy(x: int, y: int) -> tuple[int, int]:
        return (x, h - 1 - y)

    layers: dict[str, list[dict]] = {
        "floor": [],
        "edge_0": [],
        "edge_1": [],
        "edge_2": [],
        "vents": [],
        "shadows": [],
        "walls": [],
        "overlays": [],
        "bldg_base": [],
        "bldg_team": [],
        "bldg_thruster1": [],
        "bldg_thruster2": [],
    }
    cells: dict[tuple[int, int], dict] = {}
    counts = {
        "cells": 0,
        "floor_variants": 0,
        "edge_placements": 0,
        "vents": 0,
        "shadows": 0,
        "walls": 0,
        "large_wall_cells": 0,
        "overlays": 0,
        "buildings": 0,
    }

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            fl, ov, bl, bd = at(x, y)
            if fl not in BLEND_GROUP:
                raise ValueError(f"unexpected floor {fl!r} at {(x, y)}")
            ax, ay = age_xy(x, y)
            packed = point2_pack(x, y)
            counts["cells"] += 1

            # 1. Ground floor (vents render parent yellow-stone underneath).
            base_floor = "yellow-stone" if fl == "yellow-stone-vent" else fl
            f_var = random_seed_int(packed, 0, FLOOR_VARIANTS[base_floor] - 1) + 1
            f_tile = f"{base_floor}{f_var}"
            layers["floor"].append({"x": ax, "y": ay, "tile": f_tile})
            counts["floor_variants"] += 1

            # 2. Adjacent edges (ordered by blendId: edge_0 < edge_1 < edge_2).
            _, my_bid = BLEND_GROUP[fl]
            edges_here = []
            seen_edges = set()
            for dx, dy in D8:
                nfl, _, _, _ = at(x + dx, y + dy)
                if nfl not in BLEND_GROUP:
                    continue
                ngroup, nbid = BLEND_GROUP[nfl]
                if nbid > my_bid:
                    # Only emit one edge stencil per (group, facing direction).
                    # Cardinal and diagonal offsets stay distinct so corners match neighbors.
                    # Skip diagonal if both adjacent cardinals already belong to the same group
                    # (Wait: follow Java Floor.drawEdges directly so corners stay exact.)
                    key = (nbid, ngroup, dx, dy)
                    if key not in seen_edges:
                        seen_edges.add(key)
                        col = 1 - dx
                        row = 1 + dy  # Java edges[1-dx][2-(1-dy)] = [1-dx][1+dy]
                        e_tile = f"{ngroup}-edge-{col}-{row}"
                        layers[f"edge_{nbid}"].append({"x": ax, "y": ay, "tile": e_tile})
                        edges_here.append(e_tile)
                        counts["edge_placements"] += 1

            # 3. Steam vent (only top-right tile of a 3x3 vent triggers SteamVent.drawMain).
            vent_here = False
            if fl == "yellow-stone-vent":
                if all(at(x + ox, y + oy)[0] == "yellow-stone-vent" for ox, oy in VENT_OFFSETS):
                    v_var = random_seed_int(packed, 0, FLOOR_VARIANTS["yellow-stone-vent"] - 1) + 1
                    # Draw at center of 3x3 patch: (x - 1, y - 1).
                    vx, vy = age_xy(x - 1, y - 1)
                    layers["vents"].append({"x": vx, "y": vy, "tile": f"yellow-stone-vent{v_var}"})
                    counts["vents"] += 1
                    vent_here = True

            # 4. Shadow (walls + core footprint cast shadow onto floor/edges).
            has_shadow = bl in WALL_VARIANTS or bl == "core-bastion"
            if has_shadow:
                layers["shadows"].append({"x": ax, "y": ay, "tile": "shadow-tile"})
                counts["shadows"] += 1

            # 5. Static walls with 2x2 large-wall check.
            wall_tile = None
            is_large = False
            if bl in WALL_VARIANTS:
                rx, ry = (x // 2) * 2, (y // 2) * 2
                eq = (
                    at(rx, ry)[2] == bl
                    and at(rx + 1, ry)[2] == bl
                    and at(rx, ry + 1)[2] == bl
                    and at(rx + 1, ry + 1)[2] == bl
                )
                if eq and random_seed_float(point2_pack(rx, ry)) < 0.5:
                    qx = x % 2
                    qy = 1 - (y % 2)
                    wall_tile = f"{bl}-large-{qx}-{qy}"
                    is_large = True
                    counts["large_wall_cells"] += 1
                else:
                    wv = random_seed_int(packed, 0, WALL_VARIANTS[bl] - 1) + 1
                    wall_tile = f"{bl}{wv}"
                layers["walls"].append({"x": ax, "y": ay, "tile": wall_tile})
                counts["walls"] += 1

            # 6. Wall ore overlay (drawn after StaticWall).
            ov_tile = None
            if ov in ORE_VARIANTS:
                ov_v = random_seed_int(packed, 0, ORE_VARIANTS[ov] - 1) + 1
                ov_tile = f"{ov}{ov_v}"
                layers["overlays"].append({"x": ax, "y": ay, "tile": ov_tile})
                counts["overlays"] += 1

            # 7. Core building (emitted once at the reference center).
            if bl == "core-bastion" and bd == 2:
                # 4x4 footprint center in integer cell coords matches eye_age = (cx+1, h-cy-1).
                # TileMapV2 cell (ax, ay) has center (ax + 0.5, ay + 0.5); anchor [0.375, 0.625]
                # shifts a 4x4 sprite by +0.5 in X and -0.5 in Y so its center lands at (ax+1, ay)!
                layers["bldg_base"].append({"x": ax, "y": ay, "tile": "core-bastion"})
                layers["bldg_team"].append({"x": ax, "y": ay, "tile": "core-bastion-team-sharded"})
                layers["bldg_thruster1"].append({"x": ax, "y": ay, "tile": "core-bastion-thruster1"})
                layers["bldg_thruster2"].append({"x": ax, "y": ay, "tile": "core-bastion-thruster2"})
                counts["buildings"] += 1

            cells[(x, y)] = {
                "file": [x, y],
                "age": [ax, ay],
                "floor": fl,
                "floor_tile": f_tile,
                "edges": edges_here,
                "vent_center": vent_here,
                "shadow": has_shadow,
                "wall": wall_tile,
                "large_wall": is_large,
                "overlay": ov_tile,
                "block": bl,
                "building": bd,
            }

    return TerrainSample(
        source_sha256=grid.source_sha256,
        map_width=w,
        map_height=h,
        bounds=(x0, y0, x1, y1),
        core_file=(cx, cy),
        eye_age=(int(eye[0]), int(eye[1])),
        cells=cells,
        layers=layers,
        counts=counts,
        oracle_sha256=oracle_digest(x0, y0, x1, y1),
    )
