"""Run one MSAV inspection case. The two reference cases require --maps."""
from time import perf_counter

START = perf_counter()

import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import zlib

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.msav_inspect import inspect_map, MSAVError

# Frozen, independent summaries. No input files, cell order or building payload.
REFERENCE = {
    "onset": (
        "9a24aece5659ca6a1bd1c537b2897e9204803ad9145ab553362e4725e3a2d3d7",
        "The Onset", 512, 47020, 180340, [8587, 9828, 1, 161856, 26, 2, 4],
        1044, 743, [15, 3, 28], "63b457b2f2829bc6f0119af6bcd3c0cdafcbfcc4400ce0eb20d125d7d07e9fbb",
    ),
    "aegis": (
        "6d22c625c5d5768e2dc221ecde75349799e293ce686940b345d65a9ae08ec623",
        "Aegis", 400, 43467, 172363, [6506, 9828, 1, 153218, 26, 2, 2746],
        879, 576, [14, 3, 25], "a838ed1cdb216e6c793647fe9edbcf83e6c6d9cbb6817b9bc6c336de37ae9b25",
    ),
}
REGIONS = ("meta", "content", "patches", "map", "entities", "markers", "custom")
FIELDS = {"version", "name", "width", "height", "cells", "building_cells", "building_centers",
          "compressed_bytes", "inflated_bytes", "regions", "content_count", "patch_count", "counts"}


def check(value, expected):
    if value != expected:
        raise AssertionError((value, expected))


def cli(path):
    return subprocess.run([sys.executable, "-B", ROOT / "tools/msav_inspect.py", path],
                          capture_output=True, timeout=7)


def official(path, key):
    digest, title, side, packed, inflated, lengths, occupied, centers, kinds, signature = REFERENCE[key]
    check(sha256(path.read_bytes()).hexdigest(), digest)
    proc = cli(path)
    check((proc.returncode, proc.stderr), (0, b""))
    summary = json.loads(proc.stdout)
    check(set(summary), FIELDS)
    check(summary["regions"], dict(zip(REGIONS, lengths)))
    check(8 + 4 * len(REGIONS) + sum(lengths), inflated)
    check(summary["inflated_bytes"], inflated)
    check(summary["compressed_bytes"], packed)
    check((summary["version"], summary["name"]), (11, title))
    check((summary["width"], summary["height"], summary["cells"]), (side, side, side**2))
    check((summary["content_count"], summary["patch_count"]), (446, 0))
    check((summary["building_cells"], summary["building_centers"]), (occupied, centers))
    counts = summary["counts"]
    check(set(counts), {"floor", "overlay", "block"})
    for layer, expected in zip(("floor", "overlay", "block"), kinds):
        check(len(counts[layer]), expected)
        check(sum(counts[layer].values()), side**2)
        check(list(counts[layer]), sorted(counts[layer]))
    check(sha256(json.dumps(counts, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
          signature)


def chunk(data):
    return struct.pack(">I", len(data)) + data


def utf(data):
    return struct.pack(">H", len(data)) + data


def metadata(width=b"2", height=b"1", title=b"Sample"):
    return (b"\0\3" + utf(b"name") + utf(title) + utf(b"height") + utf(height)
            + utf(b"width") + utf(width))


def table(*names):
    return b"\1\1" + struct.pack(">H", len(names)) + b"".join(utf(n) for n in names)


def fixture(meta=None, content=None, patches=b"\0", dims=(2, 1), floor=b"\0\1\0\0\1",
            block=b"\0\2\0\1", version=11):
    parts = (metadata() if meta is None else meta,
             table(b"empty", b"bed", b"ore") if content is None else content,
             patches, struct.pack(">HH", *dims) + floor + block, b"", b"", b"")
    return b"MSAV" + struct.pack(">I", version) + b"".join(map(chunk, parts))


def damaged(name):
    """One malformed value at a time, measured in a separate process."""
    data = zlib.compress(fixture())
    return {
        "bad-zlib": lambda: data[:-1] + bytes([data[-1] ^ 1]),
        "cut-zlib": lambda: data[:-1],
        "concatenated": lambda: data + data,
        "input-budget": lambda: b"!" * (2 * 1024 * 1024 + 1),
        "inflate-budget": lambda: zlib.compress(b"!" * (8 * 1024 * 1024 + 1)),
        "bad-header": lambda: zlib.compress(b"WRNG" + fixture()[4:]),
        "version": lambda: zlib.compress(fixture(version=12)),
        "short-region": lambda: zlib.compress(fixture()[:-2]),
        "negative-length": lambda: zlib.compress(fixture()[:8] + b"\xff" * 4),
        "extra-file": lambda: zlib.compress(fixture() + b"!"),
        "mismatch": lambda: zlib.compress(fixture(meta=metadata(width=b"3"))),
        "empty": lambda: zlib.compress(fixture(dims=(0, 1))),
        "cell-budget": lambda: zlib.compress(fixture(dims=(1024, 1025))),
        "axis-budget": lambda: zlib.compress(fixture(dims=(8193, 1))),
        "bad-string": lambda: zlib.compress(fixture(meta=metadata(title=b"\xed\xa0\x80"))),
        "type-id": lambda: zlib.compress(fixture(content=b"\1\xff\0\0")),
        "duplicate": lambda: zlib.compress(fixture(content=table(b"dup", b"dup"))),
        "wrong-order": lambda: zlib.compress(fixture(content=b"\0", patches=table(b"item"))),
        "bad-patch": lambda: zlib.compress(fixture(patches=b"\1\0\0\0\1")),
        "floor-ref": lambda: zlib.compress(fixture(floor=b"\xff\xff\0\0\1")),
        "overlay-ref": lambda: zlib.compress(fixture(floor=b"\0\1\0\3\1")),
        "block-ref": lambda: zlib.compress(fixture(block=b"\0\3\0\1")),
        "floor-run": lambda: zlib.compress(fixture(floor=b"\0\1\0\0\2")),
        "block-run": lambda: zlib.compress(fixture(block=b"\0\1\0\2")),
        "trailing-map": lambda: zlib.compress(fixture(block=b"\0\1\0\1!")),
        "flags": lambda: zlib.compress(fixture(block=b"\0\1\x02")),
        "center": lambda: zlib.compress(fixture(block=b"\0\1\1\2")),
        "empty-chunk": lambda: zlib.compress(fixture(block=b"\0\1\1\1" + chunk(b""))),
        "cut-chunk": lambda: zlib.compress(fixture(block=b"\0\1\1\1" + chunk(b"x")[:-1])),
    }[name]()


BAD = {
    "bad-zlib": "invalid zlib", "cut-zlib": "truncated stream",
    "concatenated": "trailing compressed", "input-budget": "compressed input exceeds",
    "inflate-budget": "inflated input exceeds", "bad-header": "invalid MSAV header",
    "version": "unsupported MSAV version 12", "short-region": "file: invalid length",
    "negative-length": "file: invalid length", "extra-file": "file: unconsumed",
    "mismatch": "dimensions disagree", "empty": "outside inspection budget",
    "cell-budget": "outside inspection budget", "axis-budget": "outside inspection budget",
    "bad-string": "invalid modified UTF-8", "duplicate": "ambiguous block registry",
    "type-id": "unsupported or duplicate content type",
    "wrong-order": "missing or ambiguous block registry", "bad-patch": "patches: invalid length",
    "floor-ref": "invalid floor", "overlay-ref": "overlay reference", "block-ref": "block reference",
    "floor-run": "floor run exceeds", "block-run": "block run exceeds",
    "trailing-map": "map: unconsumed", "flags": "unsupported block flags",
    "center": "invalid building marker", "empty-chunk": "missing building revision",
    "cut-chunk": "map: invalid length",
}
CASES = [*REFERENCE, *BAD, "plain", "reorder", "long-run", "opaque", "data-only",
         "unicode", "cli-failure"]


def positive(path, name):
    args = {}
    if name == "opaque":
        # Both flags together; then a non-center. Sentinels must not be exported.
        args = dict(patches=b"\1" + chunk(b"patch-marker"),
                    block=b"\0\1\5\1\2\3\4\5\6\7\1" + chunk(b"\1payload-marker") + b"\0\1\1\0")
    if name == "data-only":
        args = dict(block=b"\0\2\4\0\0\0\0\0\0\0" + b"\0\2\0\0")
    if name == "unicode":
        args = dict(meta=metadata(title=b"\xed\xa0\xbd\xed\xb8\x80"))
    if name == "long-run":
        args = dict(meta=metadata(width=b"256"), dims=(256, 1), floor=b"\0\1\0\0\xff",
                    block=b"\0\2\0\xff")
    if name == "reorder":
        args = dict(content=table(b"ore", b"empty", b"bed"), floor=b"\0\2\0\1\1",
                    block=b"\0\0\0\1")
    path.write_bytes(zlib.compress(fixture(**args)))
    result = inspect_map(path)
    check(set(result), FIELDS)
    n = 256 if name == "long-run" else 2
    check(result["counts"], {"floor": {"bed": n}, "overlay": {"empty": n},
                             "block": {"bed" if name == "opaque" else "ore": n}})
    check(result["name"], "\U0001F600" if name == "unicode" else "Sample")
    check((result["building_cells"], result["building_centers"], result["patch_count"]),
          (2, 1, 1) if name == "opaque" else (0, 0, 0))
    check("-marker" in json.dumps(result), False)


def run(case, maps, path):
    if case in REFERENCE:
        if not maps:
            raise ValueError("--maps must name the local Erekir map directory")
        official(maps / (case + ".msav"), case)
    elif case == "cli-failure":
        path.write_bytes(damaged("version"))
        p = cli(path)
        check((p.returncode, p.stdout, b"unsupported MSAV version" in p.stderr), (2, b"", True))
    elif case in BAD:
        path.write_bytes(damaged(case))
        try:
            inspect_map(path)
        except MSAVError as error:
            check(BAD[case] in str(error), True)
        else:
            raise AssertionError(f"{case} accepted")
    else:
        positive(path, case)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES, required=True)
    parser.add_argument("--maps", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory(prefix="msav-test-") as root:
        prepared = perf_counter()
        run(args.case, args.maps, Path(root) / "test.msav")
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case=args.case, prep=prepared-START, checks=checked-prepared,
                          cleanup=end-checked, seconds=end-START)))
    if end - START > 10:
        raise TimeoutError(args.case)
