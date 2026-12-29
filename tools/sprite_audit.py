"""Compare aggregate MSAV content names against raw sprite metadata.

No image pixels, scene arrangement or output atlas data are read here. A match
is a candidate for source inspection only. See docs/reports/java-sprite-binding.md.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import struct
import zlib


LAYERS = ("floor", "overlay", "block")
KINDS = ("exact", "variant", "partial", "missing", "ambiguous", "excluded")
# A small, explicit vocabulary avoids treating e.g. a different block 'duct-router'
# as a component of 'duct'. No claim that these are all the possible Java suffixes.
COMPONENT = re.compile(r"(.+)-(?:top|bottom|cap|edge|base|team|tile|autotile|mid)(?:-?[0-9]+)?")


def _names(counts):
    if not isinstance(counts, dict) or set(counts) != set(LAYERS):
        raise ValueError("expected floor, overlay and block counts")
    names = set()
    for layer in LAYERS:
        values = counts[layer]
        if not isinstance(values, dict):
            raise ValueError(f"invalid {layer} counts")
        for name, count in values.items():
            if not isinstance(name, str) or not name or any(c in name for c in "\0/\\"):
                raise ValueError(f"invalid {layer} name")
            if type(count) is not int or count <= 0:
                raise ValueError(f"invalid {layer} count for {name!r}")
            names.add(name)
    return names


def _dimensions(path):
    # PNG signature and first chunk only. Do not decompress image data.
    with path.open("rb") as stream:
        header = stream.read(33)
    if (len(header) != 33 or header[:16] != b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"
            or zlib.crc32(header[12:29]) != int.from_bytes(header[29:33], "big")):
        raise ValueError(f"invalid PNG header: {path.name}")
    size = struct.unpack(">II", header[16:24])
    if not all(0 < side < 2**31 for side in size):
        raise ValueError(f"invalid PNG dimensions: {path.name}")
    return size


def _index(folder):
    # Flattening during packing makes duplicate stems across folders significant.
    # Never silently select whichever matching file happened to be walked last.
    by_stem = defaultdict(list)

    def fail(error):
        raise error

    for parent, dirs, files in folder.walk(on_error=fail):
        for name in dirs:
            path = parent / name
            if path.is_junction() or path.is_symlink():
                raise ValueError(f"linked sprite directory: {name}")
        for name in files:
            if name.endswith(".png"):
                path = parent / name
                if path.is_symlink() or not path.is_file():
                    raise ValueError(f"invalid sprite file: {name}")
                by_stem[path.stem].append(path)
    if not by_stem:
        raise ValueError("raw sprite index is empty")
    return by_stem


# Narrow, manually verified metadata probes (Duct.java:30–32, Conduit.java:34–36).
# Tally occupied names only. No drawing, orientation or atlas coordinates.
_BOTTOM_DEFAULT = {"duct": "duct", "reinforced-conduit": "conduit"}


def _parts_check(index, name):
    def status(stem, alternative=None):
        found = index.get(stem)
        source = "direct"
        if not found and alternative:
            found = index.get(alternative)
            source = "fallback"
        if not found:
            return "absent"
        if len(found) > 1:
            return "ambiguous"
        _dimensions(found[0])
        return source

    result = {"cap": status(name + "-cap")}
    for layer in ("top", "bottom"):
        slots = dict.fromkeys(("direct", "fallback", "absent", "ambiguous"), 0)
        for i in range(5):
            suffix = f"-{layer}-{i}"
            other = _BOTTOM_DEFAULT[name] + suffix if layer == "bottom" else None
            slots[status(name + suffix, other)] += 1
        result[layer] = slots
    return result


def audit_sprites(repo: Path, counts: dict) -> dict:
    """Summarize filename candidates by unique content name across three planes."""
    names = _names(counts)
    core = Path(repo) / "core"
    folder = core / "assets-raw" / "sprites"
    if any(path.is_symlink() or path.is_junction() for path in (core, folder.parent, folder)):
        raise ValueError("linked sprite root")
    index = _index(folder)
    versions = defaultdict(dict)
    parts = defaultdict(list)
    for stem in index:
        # Allow names ending in digits. Numbering next to the base starts at 1.
        for i in range(len(stem) - 1, 0, -1):
            if stem[i] not in "0123456789":
                break
            if stem[i] != "0" and stem[:i] in names:
                versions[stem[:i]][int(stem[i:])] = stem
        component = COMPONENT.fullmatch(stem)
        if component and component[1] in names:
            parts[component[1]].append(stem)

    summary = dict.fromkeys(KINDS, 0)
    summary["names"] = len(names)
    items = {}
    for name in sorted(names):
        numbers = versions[name]
        direct = name in index
        stems = ([name] if direct else []) + list(numbers.values()) + parts[name]
        if name == "air":
            kind = "excluded"
            stems = []
        elif any(len(index[stem]) > 1 for stem in stems):
            kind = "ambiguous"
        elif direct:
            kind = "exact"
        elif numbers and max(numbers) == len(numbers):
            kind = "variant"
        elif stems:
            kind = "partial"
        else:
            kind = "missing"
        summary[kind] += 1
        sizes = {_dimensions(path) for stem in stems for path in index[stem]}
        items[name] = {
            "kind": kind,
            "layers": [layer for layer in LAYERS if name in counts[layer]],
            "numbered": len(numbers),
            "components": len(parts[name]),
            "sizes": [list(pair) for pair in sorted(sizes)],
        }
    live = core / "assets" / "sprites"
    return {
        "summary": summary,
        "png_count": sum(map(len, index.values())),
        "atlas_present": (live / "sprites.aatls").is_file(),
        "fallback_present": (live / "fallback" / "sprites.aatls").is_file(),
        "items": items,
        "component_checks": {key: _parts_check(index, key) for key in _BOTTOM_DEFAULT if key in names},
    }


if __name__ == "__main__":
    from msav_inspect import inspect_map

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True, help="Mindustry source tree")
    parser.add_argument("--map", type=Path, required=True, help="MSAV input")
    args = parser.parse_args()
    try:
        stats = inspect_map(args.map)
        print(json.dumps(audit_sprites(args.repo, stats["counts"]), sort_keys=True))
    except (ValueError, OSError) as error:
        parser.error(str(error))
