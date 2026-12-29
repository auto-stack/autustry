"""Inspect MSAV v11 statistics, optionally retaining cells for local analysis."""
import argparse
from array import array
from collections import Counter
from dataclasses import dataclass, field
import json
from hashlib import sha256
from pathlib import Path
import struct
import zlib

# Inspection policy for small local fixtures, independent of AGE runtime limits.
MAX_INPUT = 2 * 1024 * 1024
MAX_INFLATED = 8 * 1024 * 1024
MAX_CELLS = 1024 * 1024
MAX_AXIS = 8192
BLOCK_TYPE = 1
V11_REGIONS = ("meta", "content", "patches", "map", "entities", "markers", "custom")
SHORT = struct.Struct(">H")
INT = struct.Struct(">i")
GROUND = struct.Struct(">HHB")
OBJECT = struct.Struct(">HB")


class MSAVError(ValueError):
    """The input cannot be safely interpreted by this inspection profile."""


@dataclass
class Grid:
    """Stored cells at y * width + x, with no axis flip or runtime changes.

    Each layer holds indices into names. Building markers are 0 for absent,
    1 for an occupied non-center cell and 2 for a center (also occupied).
    """

    width: int
    height: int
    name: str
    names: tuple
    floor: array
    overlay: array
    block: array
    building: bytearray
    summary: dict
    source_sha256: str
    # File index -> team for core centers with a complete base header.
    core_teams: dict[int, int] = field(default_factory=dict)
    # File index -> (rotation, team) for all building centers with a complete base header.
    building_meta: dict[int, tuple[int, int]] = field(default_factory=dict)


class _Region:
    """Bound each read by the region, even when a nested length is wrong."""

    def __init__(self, data, label):
        self.data = data
        self.label = label
        self.pos = 0

    def take(self, size):
        if size < 0 or size > len(self.data) - self.pos:
            raise MSAVError(f"{self.label}: invalid length or truncated input")
        self.pos += size
        return self.data[self.pos - size:self.pos]

    def byte(self):
        return self.take(1)[0]

    def short(self):
        return SHORT.unpack(self.take(2))[0]

    def count(self):
        size = self.short()
        if size > 32767:
            raise MSAVError(f"{self.label}: negative entry count")
        return size

    def integer(self):
        return INT.unpack(self.take(4))[0]

    def string(self):
        # Java's modified UTF-8 represents NUL specially and encodes non-BMP
        # characters as two UTF-16 surrogates. Reject malformed pairs.
        raw = bytes(self.take(self.short()))
        try:
            if b"\0" in raw or any(byte >= 0xF0 for byte in raw):
                raise MSAVError(f"{self.label}: invalid modified UTF-8")
            text = raw.replace(b"\xc0\x80", b"\0").decode("utf-8", "surrogatepass")
            return text.encode("utf-16-be", "surrogatepass").decode("utf-16-be")
        except UnicodeError as error:
            raise MSAVError(f"{self.label}: invalid modified UTF-8") from error

    def finish(self):
        if self.pos != len(self.data):
            raise MSAVError(f"{self.label}: unconsumed bytes")


def _inflate(path):
    with path.open("rb") as stream:
        packed = stream.read(MAX_INPUT + 1)
    if len(packed) > MAX_INPUT:
        raise MSAVError("compressed input exceeds budget")
    decoder = zlib.decompressobj()
    try:
        data = decoder.decompress(packed, MAX_INFLATED + 1)
    except zlib.error as error:
        raise MSAVError("invalid zlib stream") from error
    if len(data) > MAX_INFLATED:
        raise MSAVError("inflated input exceeds budget")
    if not decoder.eof or decoder.unused_data:
        raise MSAVError("truncated stream or trailing compressed data")
    return packed, memoryview(data)


def _metadata(src):
    fields = {}
    for _ in range(src.count()):
        key = src.string()
        if key in fields:
            raise MSAVError("meta: duplicate key")
        if key in ("name", "width", "height"):
            fields[key] = src.string()
        else:
            # Do not deserialize embedded JSON rules, player state or scripts.
            src.take(src.short())
            fields[key] = None
    src.finish()
    if not fields.get("name") or len(fields["name"]) > 256:
        raise MSAVError("meta: missing or oversized name")
    if not fields.get("width") or not fields.get("height"):
        raise MSAVError("meta: missing dimensions")
    return fields


def _block_names(src):
    # The code in ContentType assigns ordinal 1 to the block registry. File
    # indices refer to a registry within this save, not native runtime IDs.
    seen = set()
    blocks = []
    for _ in range(src.byte()):
        ordinal = src.byte()
        if ordinal >= 18 or ordinal in seen:
            raise MSAVError("content: unsupported or duplicate content type")
        seen.add(ordinal)
        for _ in range(src.count()):
            name = src.string()
            if ordinal == BLOCK_TYPE:
                if not name or len(name) > 256 or any(c in name for c in ("/", "\\", "\0")):
                    raise MSAVError("content: invalid block name")
                blocks.append(name)
    src.finish()
    if not blocks or len(blocks) != len(set(blocks)):
        raise MSAVError("content: missing or ambiguous block registry")
    return blocks


def _patches(src):
    n = src.byte()
    for _ in range(n):
        src.take(src.integer())
    src.finish()
    return n


def _histograms(src, names, cells, grid):
    # Count an entire run at once. Expand only for load_grid, in file order.
    floors, overlays, blocks = Counter(), Counter(), Counter()
    left = cells
    while left:
        floor, overlay, repeats = GROUND.unpack(src.take(GROUND.size))
        if max(floor, overlay) >= len(names):
            raise MSAVError("map: invalid floor or overlay reference")
        run = repeats + 1
        if run > left:
            raise MSAVError("map: floor run exceeds area")
        floors[names[floor]] += run
        overlays[names[overlay]] += run
        if grid is not None:
            grid.floor.extend(array("H", [floor]) * run)
            grid.overlay.extend(array("H", [overlay]) * run)
        left -= run

    left = cells
    centers = occupied = 0
    while left:
        block, flags = OBJECT.unpack(src.take(OBJECT.size))
        if block >= len(names):
            raise MSAVError("map: invalid block reference")
        if flags & ~5:
            raise MSAVError("map: unsupported block flags")
        run = 1
        if flags & 4:
            src.take(7)
        if flags & 1:
            occupied += 1
            center = src.byte()
            if center not in (0, 1):
                raise MSAVError("map: invalid building marker")
            if grid is not None:
                grid.building[cells - left] = 1 + center
            if center:
                size = src.integer()
                if size < 1:
                    raise MSAVError("map: missing building revision")
                payload = src.take(size)
                # Only the v11 center header is needed by the map inspector.
                # Revision (1), health (4), rotation (1), team (1). A short
                # opaque payload has no usable team. Never read past the chunk.
                if grid is not None and size >= 7:
                    rot = payload[5] & 0x7F
                    team = payload[6]
                    grid.building_meta[cells - left] = (rot, team)
                    if names[block].startswith("core-"):
                        grid.core_teams[cells - left] = team
                centers += 1
        elif not flags:
            run += src.byte()
        if run > left:
            raise MSAVError("map: block run exceeds area")
        blocks[names[block]] += run
        if grid is not None:
            grid.block.extend(array("H", [block]) * run)
        left -= run
    src.finish()
    # Omit even the traversal order of first occurrences.
    counts = {"floor": floors, "overlay": overlays, "block": blocks}
    return {key: dict(sorted(row.items())) for key, row in counts.items()}, occupied, centers


def _read(path, *, keep_grid):
    packed, data = _inflate(Path(path))
    stream = _Region(data, "file")
    if stream.take(4) != b"MSAV":
        raise MSAVError("invalid MSAV header")
    version = stream.integer()
    if version != 11:
        raise MSAVError(f"unsupported MSAV version {version}, expected 11")

    regions = {}
    parts = {}
    for label in V11_REGIONS:
        regions[label] = stream.integer()
        body = stream.take(regions[label])
        if label in ("meta", "content", "patches", "map"):
            parts[label] = _Region(body, label)
    stream.finish()

    meta = _metadata(parts["meta"])
    names = _block_names(parts["content"])
    patches = _patches(parts["patches"])
    src = parts["map"]
    width, height = src.short(), src.short()
    cells = width * height
    if not cells or max(width, height) > MAX_AXIS or cells > MAX_CELLS:
        raise MSAVError("map: dimensions outside inspection budget")
    if (str(width), str(height)) != (meta["width"], meta["height"]):
        raise MSAVError("map: dimensions disagree with metadata")
    summary = dict(name=meta["name"], version=version, width=width, height=height, cells=cells,
                   compressed_bytes=len(packed), inflated_bytes=len(data), regions=regions,
                   content_count=len(names), patch_count=patches)
    grid = None
    if keep_grid:
        grid = Grid(width, height, meta["name"], tuple(names), array("H"), array("H"),
                    array("H"), bytearray(cells), summary, sha256(packed).hexdigest())
    counts, occupied, centers = _histograms(src, names, cells, grid)
    summary.update(counts=counts, building_cells=occupied, building_centers=centers)
    return grid if keep_grid else summary


def inspect_map(path: Path) -> dict:
    """Return JSON-safe statistics without allocating the cell layers."""
    return _read(path, keep_grid=False)


def load_grid(path: Path) -> Grid:
    """Read the validated v11 layers and the same summary as inspect_map."""
    return _read(path, keep_grid=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        result = inspect_map(args.file)
    except (OSError, MSAVError) as error:
        parser.exit(2, f"MSAV inspection failed: {error}\n")
    print(json.dumps(result, ensure_ascii=True))
