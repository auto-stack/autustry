"""Check two frozen local Arc atlases and malformed synthetic inputs."""
from time import perf_counter

START = perf_counter()

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from struct import pack
import sys
from tempfile import TemporaryDirectory
import zlib

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.aatls import load_atlas


# Descriptor SHA-256, SHA-256 of concatenated page hex hashes in file order,
# AtlasOracle.java row digest, and region counts by page.
REFERENCE = {
    "main": (
        "09203864a35df7739e210d71a73d48ff3afe5a84db39eda40757ff1d0d84adc4",
        "bcd5f9a7492cf5f1c9a1db02f9109bf0f445489825a3fb3eb17b0c350f83e949",
        "e778908b2776ea20a931889583c96ba2521e04f083b45545e4a68fe432681adc",
        [2204, 2031, 300, 665]),
    "fallback": (
        "f1b5d479f505b26130cac72b12a112a5756544a10eb5b2c40edafe8a8a7c8330",
        "f7c643e4fa7d5b96f4040deb05631f0507e7c1cadb859b71acd997c36806717d",
        "820325f1ce7da39bfe71ff9c3555fbd27e3222537ac470725b11ddd7614b483f",
        [67, 167, 366, 1604, 2031, 64, 236, 665]),
}


def check(actual, expected):
    if actual != expected:
        raise AssertionError((actual, expected))


def official(path, key):
    atlas = load_atlas(path)
    source, pages, oracle, counts = REFERENCE[key]
    check(atlas.sha256, source)
    check(sha256("".join(p.sha256 for p in atlas.pages).encode()).hexdigest(), pages)
    check(len(atlas.pages), len(counts))
    check(Counter(r.page for r in atlas.regions), dict(enumerate(counts)))
    check((len(atlas.regions), len(atlas.by_name)), (5200, 5161))
    check(Counter(atlas.duplicates.values()), {2: 39})
    check(atlas.by_name == {r.name: r for r in atlas.regions}, True)
    check(sum(r.offset is not None for r in atlas.regions), 1395)
    check(sum(r.splits is not None for r in atlas.regions), 52)
    check(sum(r.pads is not None for r in atlas.regions), 0)
    check({(p.filters, p.wraps) for p in atlas.pages}, {((0, 0), (1, 1))})
    digest = sha256()
    for r in atlas.regions:
        p = atlas.pages[r.page]
        row = (p.name, p.width, p.height, r.name, *r.rect, *(r.offset or (0, 0, 0, 0)),
               json.dumps(r.splits), json.dumps(r.pads))
        digest.update(("|".join(map(str, row)) + "\n").encode())
    check(digest.hexdigest(), oracle)
    return {k: (r.rect[2:], r.offset, r.splits, r.pads) for k, r in atlas.by_name.items()}


def utf(raw):
    return pack(">H", len(raw)) + raw


def record(name=b"sun", rect=(0, 0, 3, 2), offset=None, splits=None, pads=None):
    extra = b"".join(b"\0" if v is None else pack(">B4h", 1, *v) for v in (offset, splits, pads))
    return utf(name) + pack(">4h", *rect) + extra


def page(*rows, name=b"test.png", dims=(3, 2), settings=(0, 0, 1, 1), count=None):
    rows = rows or (record(),)
    size = len(rows) if count is None else count
    return b"\1" + utf(name) + pack(">hh4Bi", *dims, *settings, size) + b"".join(rows)


def synthetic(root):
    path = root / "test.aatls"
    image = root / "test.png"
    Image.new("RGBA", (3, 2)).save(image)
    header = b"AATLS\0"
    options = ((1, 2, 4, 5), (1, 1, 0, 1), (-1, -1, 0, 1))
    path.write_bytes(header + page(record(), record(b"Sun"), record(b"\xed\xa0\xbd\xed\xb8\x80"),
                                   record(), record(b"sun", (0, 0, 3, 2), *options)))
    atlas = load_atlas(path)
    check(atlas.duplicates, {"sun": 3})
    check(set(atlas.by_name), {"sun", "Sun", "\U0001f600"})
    last = atlas.by_name["sun"]
    check(last is atlas.regions[-1], True)
    check((last.offset, last.splits, last.pads), options)
    check(atlas.pages[0].sha256, sha256(image.read_bytes()).hexdigest())

    def reject(data, reason):
        path.write_bytes(data)
        try:
            load_atlas(path)
        except ValueError as exc:
            if reason not in str(exc) or "at byte" not in str(exc):
                raise AssertionError(str(exc)) from exc
        else:
            raise AssertionError(f"accepted {reason}")

    valid = header + page()
    reject(b"WRONG\0" + page(), "header")
    reject(b"AATLS\1" + page(), "version")
    reject(header, "no pages")
    reject(valid + b"!", "marker")
    reject(valid[:-1], "truncated")
    reject(valid + page(name=b"TEST.png"), "duplicate")
    reject(header + b"!" * (2 * 1024 * 1024), "budget")
    for name in (b"../test.png", b"a\\test.png", b"C:test.png", b"aux.png", b"test.jpg"):
        reject(header + page(name=name), "unsafe")
    reject(header + page(name=b"absent.png"), "missing")
    for count in (-1, 0, 65537):
        reject(header + page(count=count), "region count")
    reject(header + page(settings=(7, 0, 1, 1)), "filter")
    reject(header + page(settings=(0, 0, 3, 1)), "wrap")
    reject(header + page(dims=(8193, 2)), "page dimensions")
    reject(header + page(dims=(4, 2)), "PNG dimensions")
    reject(header + page(record(b"")), "name length")
    reject(header + page(record(b"\xf0\x9f\x98\x80")), "modified UTF")
    reject(header + page(record()[:-1] + b"\2"), "flag")
    for rect in ((-1, 0, 1, 1), (0, 1, 3, 2), (0, 0, 4, 1), (0, 0, 0, 1)):
        reject(header + page(record(rect=rect)), "rectangle")
    reject(header + page(record(offset=(1, 0, 3, 2))), "offset")
    reject(header + page(record(splits=(2, 2, 0, 0))), "splits")
    reject(header + page(record(pads=(-1, 0, 0, 0))), "pads")
    raw = image.read_bytes()
    image.write_bytes(raw[:-1])
    reject(valid, "PNG end")
    start = raw.index(b"IDAT")
    end = start + 4 + int.from_bytes(raw[start-4:start], "big")
    broken = raw[:start+4] + bytes(end - start - 4)
    image.write_bytes(broken + raw[end:])
    reject(valid, "invalid PNG")
    image.write_bytes(broken + pack(">I", zlib.crc32(broken[start:])) + raw[end+4:])
    reject(valid, "invalid PNG")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sprites", required=True, type=Path)
    sprites = parser.parse_args().sprites
    with TemporaryDirectory(prefix="aatls-test-") as directory:
        prepared = perf_counter()
        main = official(sprites / "sprites.aatls", "main")
        fallback = official(sprites / "fallback/sprites.aatls", "fallback")
        check(main == fallback, True)
        synthetic(Path(directory))
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case="aatls", prep=prepared-START, checks=checked-prepared,
                          cleanup=end-checked, seconds=end-START,
                          oracle={k: v[2] for k, v in REFERENCE.items()})))
    if end - START > 10:
        raise TimeoutError("aatls")
