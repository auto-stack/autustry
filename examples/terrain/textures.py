"""100% original procedural RGBA8 test textures packed into 4096 and 2048 atlas pages.

No original game art is ever read, copied, or derived here.
"""
from hashlib import sha256
from pathlib import Path
from PIL import Image, ImageDraw


def _hex(s: str, a: int = 255) -> tuple[int, int, int, int]:
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), a)


def _mix(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(c1[i] * (1.0 - t) + c2[i] * t) for i in range(3))


def _floor_tile(size: int, base_hex: str, accent_hex: str, dark_hex: str, variant: int, crater: bool = False) -> Image.Image:
    im = Image.new("RGBA", (size, size), _hex(base_hex))
    d = ImageDraw.Draw(im)
    u = max(1, size // 16)
    # Subtle beveled grid & mineral speckle distinct per variant.
    d.rectangle((0, 0, size - 1, size - 1), outline=_hex(dark_hex, 80), width=max(1, u // 2))
    # Variant-specific geometric marks so each variant is unmistakably identifiable.
    seed = (variant * 37 + (11 if crater else 0)) % 97
    for k in range(5):
        px = ((seed * (k + 3) + k * 29) % 12 + 2) * u
        py = ((seed * (k + 5) + k * 19) % 12 + 2) * u
        rw = (1 + (k + variant) % 3) * u
        rh = (1 + (k * 2 + variant) % 2) * u
        col = accent_hex if (k + variant) % 2 == 0 else dark_hex
        d.rectangle((px, py, px + rw, py + rh), fill=_hex(col, 150))
    # Small variant pip pattern in upper-left inner area for easy visual QA.
    for v in range(variant):
        x0 = 2 * u + v * (2 * u)
        d.rectangle((x0, 2 * u, x0 + u, 3 * u), fill=_hex(accent_hex, 230))
    if crater:
        d.ellipse((3 * u, 3 * u, 13 * u, 13 * u), fill=_hex(dark_hex, 210), outline=_hex(accent_hex, 190), width=u)
        d.ellipse((5 * u, 5 * u, 11 * u, 11 * u), fill=_hex("#3e1e1c", 220))
    return im


def _edge_tile(size: int, color_hex: str, dx: int, dy: int) -> Image.Image:
    """Feathered semi-transparent edge creeping from neighbor (dx, dy in file Y-up)."""
    # In screen coords (+Y down), neighbor East is dx=+1, North is dy=+1 (top edge), South is dy=-1 (bottom edge).
    sx, sy = dx, -dy
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    r, g, b, _ = _hex(color_hex)
    px = im.load()
    margin = max(2, size // 64)  # 2px transparent gutter on non-touching edges
    reach = size * 0.42
    for y in range(size):
        for x in range(size):
            # Distance from the touching edge or corner toward center.
            tx = 0.0
            if sx > 0:
                tx = max(0.0, (x - (size - 1 - reach)) / reach)
            elif sx < 0:
                tx = max(0.0, (reach - x) / reach)
            ty = 0.0
            if sy > 0:
                ty = max(0.0, (y - (size - 1 - reach)) / reach)
            elif sy < 0:
                ty = max(0.0, (reach - y) / reach)
            if sx != 0 and sy != 0:
                # Diagonal corner wedge
                strength = min(tx, ty)
            else:
                # Cardinal band with slight organic wave
                strength = max(tx, ty)
                if sx == 0 and (x < margin or x >= size - margin):
                    strength = 0.0
                if sy == 0 and (y < margin or y >= size - margin):
                    strength = 0.0
            if strength <= 0.0:
                continue
            alpha = int(min(1.0, strength) * 215)
            if alpha > 0:
                px[x, y] = (r, g, b, alpha)
    return im


def _vent_tile(size: int, variant: int) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size // 2
    d.ellipse((size // 10, size // 10, size - size // 10, size - size // 10),
              fill=_hex("#5b3a24", 190), outline=_hex("#f2bd6b", 220), width=max(2, size // 48))
    d.ellipse((size // 4, size // 4, size - size // 4, size - size // 4),
              fill=_hex("#231917", 230), outline=_hex("#d88642", 220), width=max(2, size // 64))
    # Steam cracks distinct per variant.
    ang_off = size // 12 if variant == 1 else -size // 12
    d.line((c - size // 6, c + ang_off, c + size // 6, c - ang_off), fill=_hex("#ffdfb0", 230), width=max(2, size // 40))
    d.ellipse((c - size // 16, c - size // 16, c + size // 16, c + size // 16), fill=_hex("#ff9b42", 220))
    return im


def _shadow_tile(size: int) -> Image.Image:
    # Alpha 181 ≈ 0.71 matches Mindustry BlockRenderer.shadowColor.
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    off = max(2, size // 6)
    d.rectangle((off, off, size - 1, size - 1), fill=(0, 0, 0, 181))
    return im


def _wall_tile(size: int, body_hex: str, hi_hex: str, lo_hex: str, variant: int, qx: int = -1, qy: int = -1) -> Image.Image:
    im = Image.new("RGBA", (size, size), _hex(body_hex))
    d = ImageDraw.Draw(im)
    u = max(1, size // 16)
    d.rectangle((0, 0, size - 1, size - 1), outline=_hex(lo_hex), width=u)
    if qx >= 0:
        # 2x2 large wall quadrant with continuous inner ridge.
        x0 = 2 * u if qx == 0 else 0
        x1 = size - 1 if qx == 0 else size - 1 - 2 * u
        y0 = 2 * u if qy == 0 else 0
        y1 = size - 1 if qy == 0 else size - 1 - 2 * u
        d.rectangle((x0, y0, x1, y1), fill=_hex(hi_hex, 70), outline=_hex(hi_hex, 210), width=u)
        d.rectangle((x0 + 2 * u, y0 + 2 * u, x1 - 2 * u, y1 - 2 * u), fill=_hex(body_hex), outline=_hex(lo_hex, 190), width=u)
    else:
        # Single-cell beveled rock block.
        d.rectangle((u, u, size - 1 - u, 3 * u), fill=_hex(hi_hex, 190))
        d.rectangle((u, size - 1 - 3 * u, size - 1 - u, size - 1 - u), fill=_hex(lo_hex, 220))
        d.rectangle((4 * u, 5 * u, 8 * u if variant == 1 else 11 * u, 10 * u), fill=_hex(hi_hex, 90))
    return im


def _ore_tile(size: int, variant: int) -> Image.Image:
    """Transparent-backed beryllium crystal cluster with guaranteed 2px clear border."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = max(1, size // 16)
    clusters = {
        1: [(5, 5, 3), (9, 8, 3), (6, 10, 2)],
        2: [(4, 8, 3), (8, 4, 3), (10, 9, 2)],
        3: [(5, 6, 3), (10, 5, 2), (8, 10, 3)],
    }[variant]
    for cx, cy, r in clusters:
        px, py, pr = cx * u, cy * u, r * u
        d.polygon([(px, py - pr), (px + pr, py), (px, py + pr), (px - pr, py)],
                  fill=_hex("#5fd98a", 255), outline=_hex("#1b4d38", 255))
        d.polygon([(px, py - max(1, pr // 2)), (px + max(1, pr // 2), py), (px, py + 1), (px - max(1, pr // 2), py)],
                  fill=_hex("#c8ffd9", 255))
    return im


def _core_base(size: int) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = max(1, size // 32)
    # 2px transparent border to test alpha edge hygiene.
    m = max(2, u)
    # Octagonal armored frame.
    c = 5 * u
    pts = [(m + c, m), (size - m - c, m), (size - m, m + c), (size - m, size - m - c),
           (size - m - c, size - m), (m + c, size - m), (m, size - m - c), (m, m + c)]
    d.polygon(pts, fill=_hex("#344454", 255), outline=_hex("#121a24", 255))
    # Inner bright steel deck.
    d.rectangle((5 * u, 5 * u, size - 5 * u, size - 5 * u), fill=_hex("#4e6274", 255), outline=_hex("#86a0b6", 255), width=max(1, u))
    # Corner anchor bolts.
    for bx, by in [(6, 6), (23, 6), (6, 23), (23, 23)]:
        d.rectangle((bx * u, by * u, (bx + 3) * u, (by + 3) * u), fill=_hex("#25313e", 255))
    # Center reactor bay.
    d.ellipse((10 * u, 10 * u, 22 * u, 22 * u), fill=_hex("#1e2d3b", 255), outline=_hex("#a9c4da", 255), width=max(1, u))
    return im


def _core_team(size: int) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = max(1, size // 32)
    # Sharded team gold-amber chevron emblem on center & cardinal fins.
    d.ellipse((12 * u, 12 * u, 20 * u, 20 * u), fill=_hex("#ffb347", 255), outline=_hex("#fff0b8", 255), width=max(1, u))
    for rx0, ry0, rx1, ry1 in [(14, 4, 18, 8), (14, 24, 18, 28), (4, 14, 8, 18), (24, 14, 28, 18)]:
        d.rectangle((rx0 * u, ry0 * u, rx1 * u, ry1 * u), fill=_hex("#ff9e32", 255))
    return im


def _core_thruster(size: int, top_right: bool) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = max(1, size // 32)
    if top_right:
        d.polygon([(22 * u, 2 * u), (30 * u, 10 * u), (24 * u, 14 * u), (18 * u, 8 * u)],
                  fill=_hex("#5ee4ff", 220), outline=_hex("#e0fbff", 255))
    else:
        d.polygon([(2 * u, 22 * u), (10 * u, 30 * u), (14 * u, 24 * u), (8 * u, 18 * u)],
                  fill=_hex("#5ee4ff", 220), outline=_hex("#e0fbff", 255))
    return im


def _build_sprites(tile_px: int) -> dict[str, tuple[str, Image.Image]]:
    """Return mapping tile_name -> (page_slot 'p0' or 'p1', RGBA image)."""
    sprites: dict[str, tuple[str, Image.Image]] = {}
    # p0: floors, vent, shadow (origin (0,0) holds rhyolite1).
    for v in (1, 2, 3):
        sprites[f"rhyolite{v}"] = ("p0", _floor_tile(tile_px, "#8c4d3b", "#c97d5e", "#542a22", v))
        sprites[f"rough-rhyolite{v}"] = ("p0", _floor_tile(tile_px, "#743b30", "#b2674e", "#3d1d18", v))
        sprites[f"rhyolite-crater{v}"] = ("p0", _floor_tile(tile_px, "#824536", "#d28362", "#47201a", v, crater=True))
        sprites[f"yellow-stone{v}"] = ("p0", _floor_tile(tile_px, "#c48d46", "#f0c97e", "#7a5125", v))
    for v in (1, 2):
        sprites[f"yellow-stone-vent{v}"] = ("p0", _vent_tile(tile_px * 3, v))
    sprites["shadow-tile"] = ("p0", _shadow_tile(tile_px))

    # p1: edges, walls, ore overlays, core building (far corner holds ore-wall-beryllium1 or wall).
    edge_colors = {
        "rhyolite": "#9e5742",
        "rough-rhyolite": "#824437",
        "yellow-stone": "#d19b50",
    }
    for group, col in edge_colors.items():
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                c, r = 1 - dx, 1 + dy
                sprites[f"{group}-edge-{c}-{r}"] = ("p1", _edge_tile(tile_px, col, dx, dy))
    for v in (1, 2):
        sprites[f"yellow-stone-wall{v}"] = ("p1", _wall_tile(tile_px, "#5a402c", "#98714a", "#2b1d14", v))
        sprites[f"rhyolite-wall{v}"] = ("p1", _wall_tile(tile_px, "#4a2c2b", "#86524d", "#221213", v))
    for qx in (0, 1):
        for qy in (0, 1):
            sprites[f"yellow-stone-wall-large-{qx}-{qy}"] = (
                "p1", _wall_tile(tile_px, "#5a402c", "#a37a52", "#261810", 0, qx, qy))
            sprites[f"rhyolite-wall-large-{qx}-{qy}"] = (
                "p1", _wall_tile(tile_px, "#4a2c2b", "#8c5750", "#201012", 0, qx, qy))
    for v in (1, 2, 3):
        sprites[f"ore-wall-beryllium{v}"] = ("p1", _ore_tile(tile_px, v))
    core_px = tile_px * 2 if tile_px >= 64 else tile_px
    sprites["core-bastion"] = ("p1", _core_base(core_px))
    sprites["core-bastion-team-sharded"] = ("p1", _core_team(core_px))
    sprites["core-bastion-thruster1"] = ("p1", _core_thruster(core_px, True))
    sprites["core-bastion-thruster2"] = ("p1", _core_thruster(core_px, False))
    return sprites


def pack_atlas_set(project: Path, prefix: str, page_edge: int, tile_px: int) -> tuple[list[dict], dict[str, tuple[str, list[int]]]]:
    """Pack original procedural textures onto two full-size RGBA8 pages (page_edge x page_edge)."""
    sprites = _build_sprites(tile_px)
    pages = {
        "p0": Image.new("RGBA", (page_edge, page_edge), (0, 0, 0, 0)),
        "p1": Image.new("RGBA", (page_edge, page_edge), (0, 0, 0, 0)),
    }
    # Force explicit origin & far-corner active tile placements for boundary verification.
    forced_origin = "rhyolite1"
    forced_corner = "yellow-stone-wall1"
    rects: dict[str, tuple[str, list[int]]] = {}

    pad = 4  # clear transparent gutter between packed sprites
    cursors = {"p0": [0, 0, 0], "p1": [0, 0, 0]}  # x, y, row_h

    def place_at(slot: str, name: str, img: Image.Image, x: int, y: int) -> None:
        pages[slot].paste(img, (x, y))
        rects[name] = (f"{prefix}_{slot}", [x, y, img.width, img.height])

    # Place origin at exact (0, 0) on p0 and far-corner at exact (edge - tile_px, edge - tile_px) on p1.
    place_at("p0", forced_origin, sprites[forced_origin][1], 0, 0)
    cursors["p0"] = [sprites[forced_origin][1].width + pad, 0, sprites[forced_origin][1].height]
    corner_img = sprites[forced_corner][1]
    place_at("p1", forced_corner, corner_img, page_edge - corner_img.width, page_edge - corner_img.height)

    # Pack remaining sprites with clean transparent gutters.
    for name, (slot, img) in sprites.items():
        if name in rects:
            continue
        x, y, rh = cursors[slot]
        if x + img.width > page_edge:
            x = 0
            y += rh + pad
            rh = 0
        if y + img.height > page_edge:
            raise ValueError(f"{prefix}_{slot} ({page_edge}px) overflowed placing {name}")
        # Avoid overlapping far-corner tile on p1.
        if slot == "p1" and y + img.height > page_edge - corner_img.height and x + img.width > page_edge - corner_img.width:
            raise ValueError(f"{prefix}_p1 overlapped far-corner tile placing {name}")
        place_at(slot, name, img, x, y)
        cursors[slot] = [x + img.width + pad, y, max(rh, img.height)]

    atlas_docs = []
    for slot in ("p0", "p1"):
        aid = f"{prefix}_{slot}"
        path = project / f"{aid}.png"
        pages[slot].save(path, format="PNG", compress_level=1)
        data = path.read_bytes()
        atlas_docs.append({
            "id": aid,
            "path": path.name,
            "width": page_edge,
            "height": page_edge,
            "sha256": sha256(data).hexdigest(),
        })
    return atlas_docs, rects
