"""Read Arc AATLS v0 metadata and verify its local PNG pages. No graphics context."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import struct
import zlib

from PIL import Image


Quad = tuple[int, int, int, int]
MIB = 1024 * 1024


@dataclass(frozen=True)
class Page:
    name: str
    width: int
    height: int
    sha256: str
    filters: tuple[int, int]
    wraps: tuple[int, int]


@dataclass(frozen=True)
class Region:
    name: str
    page: int
    rect: Quad                # left, top, width, height
    offset: Quad | None       # left, bottom, original width, original height
    splits: Quad | None       # left, right, top, bottom
    pads: Quad | None


@dataclass
class Atlas:
    pages: list[Page]
    regions: list[Region]
    by_name: dict[str, Region]
    duplicates: dict[str, int]  # total occurrences for each repeated key
    sha256: str


def _read(path, limit):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"missing or linked file {path}")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"file exceeds inspection budget {path}")
    return data


def _page(path, width, height):
    data = _read(path, 16 * MIB)
    try:
        if not data.endswith(b"\0\0\0\0IEND\xae\x42\x60\x82"):
            raise ValueError("invalid PNG end")
        with Image.open(BytesIO(data), formats=["PNG"]) as image:
            if image.size != (width, height) or image.is_animated:
                raise ValueError("wrong PNG dimensions or animated page")
            image.verify()  # chunk CRCs
        with Image.open(BytesIO(data), formats=["PNG"]) as image:
            image.load()    # also reject undecodable IDAT data with a valid CRC
    except (OSError, SyntaxError, ValueError, EOFError, struct.error, zlib.error,
            Image.DecompressionBombError) as exc:
        raise ValueError(f"invalid PNG {path.name}: {exc}") from exc
    return sha256(data).hexdigest()


class _Reader(BytesIO):
    def fields(self, fmt):
        fmt = ">" + fmt
        try:
            return struct.unpack(fmt, self.read(struct.calcsize(fmt)))
        except struct.error as exc:
            raise ValueError("truncated AATLS") from exc

    def name(self):
        size, = self.fields("H")
        if not 0 < size <= 1024:
            raise ValueError("invalid name length")
        raw = self.read(size)
        # Java readUTF uses pairs of encoded UTF-16 surrogates for non-BMP
        # characters. This profile excludes NUL and control characters in names.
        if len(raw) != size or any(byte >= 0xf0 for byte in raw):
            raise ValueError("invalid modified UTF-8")
        text = raw.decode("utf-8", "surrogatepass")
        text = text.encode("utf-16-be", "surrogatepass").decode("utf-16-be")
        if not text.isprintable() or not text.strip():
            raise ValueError("invalid name")
        return text

    def optional(self):
        flag, = self.fields("B")
        if flag > 1:
            raise ValueError("invalid optional field flag")
        return self.fields("4h") if flag else None

    def region(self, index, width, height):
        name = self.name()
        rect = self.fields("4h")
        x, y, w, h = rect
        if min(x, y) < 0 or min(w, h) <= 0 or x+w > width or y+h > height:
            raise ValueError(f"{name}: invalid rectangle {rect}")
        offset, splits, pads = self.optional(), self.optional(), self.optional()
        if offset:
            left, bottom, ow, oh = offset
            if min(left, bottom) < 0 or left+w > ow or bottom+h > oh:
                raise ValueError(f"{name}: invalid offset {offset}")
        for label, values in (("splits", splits), ("pads", pads)):
            if values:
                for pair, side in ((values[:2], w), (values[2:], h)):
                    if label == "pads" and pair == (-1, -1):  # unspecified axis
                        continue
                    if min(pair) < 0 or sum(pair) > side:
                        raise ValueError(f"{name}: invalid {label} {values}")
        return Region(name, index, rect, offset, splits, pads)


def load_atlas(path: Path) -> Atlas:
    """Apply local inspection limits and retain the last occurrence for Arc lookups."""
    path = Path(path)
    src = _Reader()
    pages, regions = [], []
    seen = set()
    pixels = 0
    try:
        if path.parent.is_symlink() or path.parent.is_junction():
            raise ValueError("linked atlas directory")
        data = _read(path, 2 * MIB)
        src = _Reader(data)
        if src.read(6) != b"AATLS\0":
            raise ValueError("invalid AATLS header or version")
        while src.tell() < len(data):
            if len(pages) >= 64 or src.read(1) != b"\1":
                raise ValueError("too many pages or invalid page marker")
            name = src.name()
            if (not re.fullmatch(r"[\w-][\w. -]*\.png", name, re.IGNORECASE)
                    or re.fullmatch(r"CON|PRN|AUX|NUL|(?:COM|LPT)[0-9¹²³]",
                                    name.partition(".")[0].rstrip().upper())
                    or name.casefold() in seen):
                raise ValueError(f"unsafe or duplicate PNG name {name!r}")
            seen.add(name.casefold())
            width, height, f1, f2, u, v, count = src.fields("hh4Bi")
            pixels += width * height
            if (min(width, height) <= 0 or max(width, height) > 8192
                    or width * height > 16 * MIB or pixels > 64 * MIB):
                raise ValueError(f"{name}: invalid page dimensions")
            if max(f1, f2) > 6 or max(u, v) > 2:
                raise ValueError(f"{name}: invalid filter or wrap")
            if count <= 0 or len(regions) + count > 65536:
                raise ValueError(f"{name}: invalid region count")
            index = len(pages)
            for _ in range(count):
                regions.append(src.region(index, width, height))
            digest = _page(path.parent / name, width, height)
            pages.append(Page(name, width, height, digest, (f1, f2), (u, v)))
        if not pages:
            raise ValueError("no pages")
    except (ValueError, OSError) as exc:
        raise ValueError(f"{path} at byte {src.tell()}: {exc}") from exc

    counts = Counter(r.name for r in regions)
    duplicates = {key: n for key, n in counts.items() if n > 1}
    return Atlas(pages, regions, {r.name: r for r in regions}, duplicates, sha256(data).hexdigest())
