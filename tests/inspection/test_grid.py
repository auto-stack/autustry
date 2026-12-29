"""Check stored MSAV v11 cell order and parity with the statistics-only reader."""
from time import perf_counter

START = perf_counter()

import argparse
from array import array
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from unittest.mock import patch
import zlib

from test_msav import BAD, REFERENCE, check, chunk, damaged, fixture, metadata, table
from tools.msav_inspect import Grid, MSAVError, inspect_map, load_grid


def checked_grid(path):
    grid = load_grid(path)
    check(isinstance(grid, Grid), True)
    check(grid.source_sha256, sha256(path.read_bytes()).hexdigest())
    with patch("tools.msav_inspect.array", side_effect=AssertionError("allocated a layer")):
        summary = inspect_map(path)
    check(grid.summary, summary)
    check("core_teams" in summary, False)
    check(isinstance(grid.core_teams, dict), True)
    check((grid.name, grid.width, grid.height),
          (summary["name"], summary["width"], summary["height"]))
    check(len(grid.names), summary["content_count"])
    for layer in ("floor", "overlay", "block"):
        values = getattr(grid, layer)
        check(isinstance(values, array), True)
        check((values.typecode, len(values)), ("H", summary["cells"]))
        counts = Counter(grid.names[i] for i in values)
        check(dict(counts), summary["counts"][layer])
    check(isinstance(grid.building, (bytes, bytearray)), True)
    check(len(grid.building), summary["cells"])
    check(set(grid.building) <= {0, 1, 2}, True)
    check(len(grid.building) - grid.building.count(0), summary["building_cells"])
    check(grid.building.count(2), summary["building_centers"])
    return grid


def across_rows(path):
    # Independent run boundaries in each pass. Both passes cross x=2 -> x=0.
    floor = b"".join(struct.pack(">HHB", *run) for run in ((1, 0, 1), (2, 3, 2), (3, 0, 0)))
    block = (b"\0\4\5" + b"d" * 7 + b"\1" + chunk(b"\1opaque")
             + b"\0\0\0\2" + b"\0\3\4" + b"d" * 7 + b"\0\4\1\0")
    names = ("empty", "stone", "sand", "ore", "tower")
    data = fixture(meta=metadata(b"3", b"2"), dims=(3, 2), floor=floor, block=block,
                   content=table(*(name.encode() for name in names)))
    path.write_bytes(zlib.compress(data))
    grid = checked_grid(path)
    check((grid.name, grid.width, grid.height), ("Sample", 3, 2))
    check(tuple(grid.names), names)
    check(list(grid.floor),   [1, 1, 2,  2, 2, 3])
    check(list(grid.overlay), [0, 0, 3,  3, 3, 0])
    check(list(grid.block),   [4, 0, 0,  0, 3, 4])
    check(list(grid.building), [2, 0, 0,  0, 0, 1])
    check(grid.core_teams, {})


def core_centers(path):
    names = table(b"air", b"stone", b"core-test", b"coreless", b"fake-core-test")
    header = b"\1abcde"
    # A six-byte chunk ends the first row. The next cell has its own tile
    # data before the center marker, and trailing bytes after the team.
    block = (b"\0\0\0\1"
             + b"\0\2\1\1" + chunk(header + b"\xff")
             + b"\0\2\1\1" + chunk(header)
             + b"\0\2\5" + b"d" * 7 + b"\1" + chunk(header + b"\0tail")
             + b"\0\2\1\0"
             + b"\0\3\1\1" + chunk(header + b"\1")
             + b"\0\4\1\1" + chunk(header + b"\3"))
    data = fixture(meta=metadata(b"4", b"2"), dims=(4, 2), content=names,
                   floor=b"\0\1\0\0\7", block=block)
    path.write_bytes(zlib.compress(data))
    grid = checked_grid(path)
    check(list(grid.block), [0, 0, 2, 2,  2, 2, 3, 4])
    check(list(grid.building), [0, 0, 2, 2,  2, 1, 2, 2])
    check(list(grid.core_teams.items()), [(2, 255), (4, 0)])


def run_boundary(path):
    # A maximum run and one distinct final cell. Index 256 needs both bytes.
    data = fixture(meta=metadata(b"257"), dims=(257, 1),
                   content=table(*(str(i).encode() for i in range(257))),
                   floor=b"\1\0\0\0\xff" + b"\0\1\1\0\0",
                   block=b"\0\1\0\xff" + b"\1\0\0\0")
    path.write_bytes(zlib.compress(data))
    grid = checked_grid(path)
    check(grid.names[256], "256")
    check(list(grid.floor), [256] * 256 + [1])
    check(list(grid.overlay), [0] * 256 + [256])
    check(list(grid.block), [1] * 256 + [256])
    check(grid.building, bytes(257))


def malformed(path):
    for case, message in BAD.items():
        path.write_bytes(damaged(case))
        try:
            load_grid(path)
        except MSAVError as error:
            check(message in str(error), True)
        else:
            raise AssertionError(f"{case} accepted")


def reference(maps, key, non_air, core_teams):
    path = maps / (key + ".msav")
    digest, title, side, _, _, _, occupied, centers, _, _ = REFERENCE[key]
    check(sha256(path.read_bytes()).hexdigest(), digest)
    grid = checked_grid(path)
    check((grid.name, grid.width, grid.height), (title, side, side))
    check((grid.building.count(1), grid.building.count(2)), (occupied - centers, centers))
    check(len(grid.overlay) - grid.overlay.count(grid.names.index("air")), non_air)
    check(grid.core_teams, core_teams)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--maps", type=Path, required=True)
    args = parser.parse_args()
    with TemporaryDirectory(prefix="msav-grid-") as root:
        prepared = perf_counter()
        sample = Path(root) / "test.msav"
        across_rows(sample)
        core_centers(sample)
        run_boundary(sample)
        malformed(sample)
        reference(args.maps, "onset", 674,
                  {107 * 512 + 276: 1, 197 * 512 + 287: 3, 288 * 512 + 293: 3})
        reference(args.maps, "aegis", 229, {108 * 400 + 176: 1, 237 * 400 + 103: 3})
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case="grid", malformed=len(BAD), prep=prepared-START,
                          checks=checked-prepared, cleanup=end-checked, seconds=end-START)))
    if end - START > 10:
        raise TimeoutError("grid")
