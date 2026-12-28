"""Validate an Autustry catalog and publish a deterministic JSON document.

The source has pages, regions, items and aliases arrays. Optional page_files
list additional {"pages": [...]} documents under the source directory. A
page path is relative to its declaring file. Exported paths use the source
directory as their common root. References remain symbolic for Auto.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import tempfile
import zlib

from PIL import Image


class CatalogError(ValueError):
    """A catalog or one of its referenced files is invalid."""


_NAME = re.compile(r"[a-zA-Z0-9_][a-zA-Z0-9_-]*(?:\.[a-zA-Z0-9_][a-zA-Z0-9_-]*)*")
_DEVICE = re.compile(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)", re.IGNORECASE)
_FIELDS = {
    "pages": ({"id", "path", "width", "height", "sha256"}, set()),
    "regions": ({"id", "page", "rect"}, set()),
    "items": ({"id", "icon", "required"}, {"fallback"}),
    "aliases": ({"id", "target"}, set()),
}


def _name(value, where):
    if not isinstance(value, str) or not _NAME.fullmatch(value):
        raise CatalogError(f"{where}: invalid identifier {value!r}")
    return value


def _fields(record, where, required, optional):
    if not isinstance(record, dict):
        raise CatalogError(f"{where}: expected object")
    missing = required - record.keys()
    unknown = record.keys() - required - optional
    if missing or unknown:
        raise CatalogError(f"{where}: missing {sorted(missing)}, unknown {sorted(unknown)}")


def _read(path):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise CatalogError(f"{path}: duplicate JSON key {key!r}")
            obj[key] = value
        return obj

    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise CatalogError(f"{path}: {exc}") from exc


def _relative(root, parent, value, where):
    if not isinstance(value, str) or not all(
        _NAME.fullmatch(part) and not _DEVICE.match(part)
        for part in value.split("/")
    ):
        raise CatalogError(f"{where}: unsafe relative path {value!r}")
    path = parent / value
    if not path.resolve().is_relative_to(root):
        raise CatalogError(f"{where}: path escapes catalog directory {value!r}")
    return path


def _verify_png(data, page, where, path):
    """Check the static RGB8/RGBA8 subset before Pillow decodes the pixels."""
    def invalid(reason):
        raise CatalogError(f"{where}: PNG {reason} at {path}")

    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        invalid("signature mismatch")
    view = memoryview(data)
    offset = 8
    palette = False
    parts = []
    previous = None
    for _ in range(4097):
        size = int.from_bytes(data[offset:offset+4], "big")
        chunk = data[offset+4:offset+8]
        end = offset + 8 + size
        if end + 4 > len(data) or size > 0x7fffffff:
            invalid("truncated or oversized chunk")
        if not chunk.isalpha() or not chunk[2:3].isupper():
            invalid(f"invalid chunk type {chunk!r}")
        if zlib.crc32(view[offset+4:end]) != int.from_bytes(data[end:end+4], "big"):
            invalid(f"CRC mismatch in {chunk!r}")

        if previous is None:
            if chunk != b"IHDR" or size != 13:
                invalid("expected 13-byte IHDR first")
            if data[24:29] not in (b"\x08\x02\0\0\0", b"\x08\x06\0\0\0"):
                invalid("expected non-interlaced RGB8 or RGBA8")
            if (int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")) != (
                    page["width"], page["height"]):
                invalid("dimensions mismatch")
        elif chunk == b"IHDR":
            invalid("duplicate IHDR")
        elif chunk == b"PLTE":
            if palette or parts or not 0 < size <= 768 or size % 3:
                invalid("invalid or misplaced PLTE")
            palette = True
        elif chunk == b"IDAT":
            if parts and previous != b"IDAT":
                invalid("non-contiguous IDAT")
            parts.append(view[offset+8:end])
        elif chunk == b"IEND":
            if not parts:
                invalid("missing IDAT")
            if size or end + 4 != len(data):
                invalid("nonempty IEND or trailing bytes")
            break
        elif chunk in (b"acTL", b"fcTL", b"fdAT"):
            invalid("animation unsupported")
        elif chunk[:1].isupper():
            invalid(f"unknown critical chunk {chunk!r}")
        previous = chunk
        offset = end + 4
    else:
        invalid("chunk limit exceeded")

    # Pillow can stop after decoding the final row even if the zlib trailer
    # is missing. Each non-interlaced row has exactly one filter byte.
    channels = 3 if data[25] == 2 else 4
    expected = (1 + channels * page["width"]) * page["height"]
    decoder = zlib.decompressobj()
    try:
        actual = len(decoder.decompress(b"".join(parts), expected + 1))
    except zlib.error as exc:
        invalid(f"invalid IDAT stream ({exc})")
    if actual != expected or not decoder.eof or decoder.unused_data:
        invalid("incomplete or oversized IDAT stream")


def _verify_image(path, page, where):
    try:
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != page["sha256"]:
            raise CatalogError(f"{where}: SHA-256 mismatch for {path}")
        _verify_png(data, page, where, path)
        with Image.open(io.BytesIO(data), formats=["PNG"]) as image:
            image.verify()
        with Image.open(io.BytesIO(data), formats=["PNG"]) as image:
            image.load()
    except CatalogError:
        raise
    except (OSError, SyntaxError, ValueError, zlib.error, Image.DecompressionBombError) as exc:
        raise CatalogError(f"{where}: cannot load {path}: {exc}") from exc


def _check_graph(records, locations, field, targets):
    """Check every edge, even a fallback that currently has a usable icon."""
    done = set()
    for start in records:
        trail = {}
        key = start
        while key in records and key not in done:
            if key in trail:
                cycle = list(trail)[trail[key]:] + [key]
                raise CatalogError(f"{locations[key]}: {field} cycle {' -> '.join(cycle)}")
            trail[key] = len(trail)
            if field not in records[key]:
                break
            ref = _name(records[key][field], f"{locations[key]}.{field}")
            if ref not in targets:
                raise CatalogError(f"{locations[key]}: missing {field} {ref!r}")
            key = ref
        done.update(trail)


def _records(file, doc):
    for kind, fields in _FIELDS.items():
        if kind not in doc:
            continue
        if not isinstance(doc[kind], list):
            raise CatalogError(f"{file}.{kind}: expected list")
        for index, record in enumerate(doc[kind]):
            where = f"{file}.{kind}[{index}]"
            _fields(record, where, *fields)
            yield kind, _name(record["id"], where + ".id"), record, where


def _validate(source, output):
    root = source.parent
    document = _read(source)
    _fields(document, str(source), set(_FIELDS), {"page_files"})
    files = document.get("page_files", [])
    if not isinstance(files, list):
        raise CatalogError(f"{source}.page_files: expected list")

    inputs = {source}
    documents = [(source, document)]
    for index, value in enumerate(files):
        file = _relative(root, root, value, f"{source}.page_files[{index}]")
        extra = _read(file)
        _fields(extra, str(file), {"pages"}, set())
        documents.append((file, extra))
        inputs.add(file.resolve())

    tables = {kind: {} for kind in _FIELDS}
    positions = {kind: {} for kind in _FIELDS}
    for file, doc in documents:
        for kind, key, record, where in _records(file, doc):
            if kind == "pages":
                path = _relative(root, file.parent, record["path"], where)
                record["path"] = path.relative_to(root).as_posix()
                if not all(type(n) is int and 1 <= n <= 2048 for n in (record["width"], record["height"])):
                    raise CatalogError(f"{where}: page dimensions must be integers in 1..2048")
                digest = record["sha256"]
                if not isinstance(digest, str) or not re.fullmatch("[0-9a-fA-F]{64}", digest):
                    raise CatalogError(f"{where}: invalid SHA-256")
                record["sha256"] = digest.lower()
                inputs.add(path.resolve())
            if key in tables[kind]:
                if kind == "pages" and record == tables[kind][key]:
                    continue
                raise CatalogError(f"{where}: duplicate {key!r}, first at {positions[kind][key]}")
            tables[kind][key] = record
            positions[kind][key] = where

    if output.resolve() in inputs:
        raise CatalogError(f"{output}: cannot overwrite a catalog input")
    pages, regions = tables["pages"], tables["regions"]
    items, aliases = tables["items"], tables["aliases"]
    for key, page in pages.items():
        _verify_image(root / page["path"], page, positions["pages"][key])
    for key, region in regions.items():
        where = positions["regions"][key]
        ref = _name(region["page"], where + ".page")
        if ref not in pages:
            raise CatalogError(f"{where}: missing page {ref!r}")
        rect = region["rect"]
        if not isinstance(rect, list) or len(rect) != 4 or not all(type(v) is int for v in rect):
            raise CatalogError(f"{where}: expected integer rect [x,y,width,height]")
        x, y, w, h = rect
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x+w > pages[ref]["width"] or y+h > pages[ref]["height"]:
            raise CatalogError(f"{where}: rect {rect} outside page {ref!r} or empty")
    for key, item in items.items():
        where = positions["items"][key]
        icon = _name(item["icon"], where + ".icon")
        if type(item["required"]) is not bool:
            raise CatalogError(f"{where}: required must be boolean")
        if icon not in regions and (item["required"] or "fallback" not in item):
            raise CatalogError(f"{where}: missing icon {icon!r} for {key!r}")
    for key in aliases.keys() & items.keys():
        raise CatalogError(f"{positions['aliases'][key]}: {key!r} already defined at {positions['items'][key]}")
    _check_graph(items, positions["items"], "fallback", items.keys())
    _check_graph(aliases, positions["aliases"], "target", items.keys() | aliases.keys())
    return {kind: [rows[key] for key in sorted(rows)] for kind, rows in tables.items()}


def export_catalog(source: Path, output: Path) -> dict:
    """Validate all inputs, then publish the JSON in one same-directory rename."""
    catalog = _validate(source.resolve(), output)
    content = json.dumps(catalog, indent=2, sort_keys=True) + "\n"
    output.parent.mkdir(parents=True, exist_ok=True)
    tmp = tempfile.NamedTemporaryFile(dir=output.parent, delete=False)
    try:
        with tmp:
            tmp.write(content.encode())
        os.replace(tmp.name, output)
    finally:
        Path(tmp.name).unlink(missing_ok=True)
    return catalog


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        export_catalog(args.source, args.output)
    except (CatalogError, OSError) as exc:
        parser.error(str(exc))
