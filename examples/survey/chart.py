"""Numerical MSAV layers to independent survey symbols."""
from collections import deque
from PIL import Image, ImageDraw

SCALE = 8
SPAN = 64

FLOOR = {
    "arkycite-floor": "#278a83", "arkyic-stone": "#747787",
    "beryllic-stone": "#81987c", "carbon-stone": "#585268",
    "regolith": "#c28d71", "rhyolite": "#ba6a45", "rough-rhyolite": "#a75839",
    "rhyolite-crater": "#924837", "yellow-stone": "#dfa459",
    "yellow-stone-plates": "#c78e4b", "molten-slag": "#ff6b22",
    "core-zone": "#faac4b",
}
ROCK = {
    "rhyolite-wall": "#452e32", "yellow-stone-wall": "#604336",
    "carbon-wall": "#202335", "graphitic-wall": "#161827",
    "arkyic-wall": "#32324b", "beryllic-stone-wall": "#263c40",
    "regolith-wall": "#513c47",
}
INK = "#131627"
GOLD = "#ffca58"
MINT = "#40e4d6"
PAPER = "#fff1cf"
MINERAL = "#c6abff"
GREEN = "#98f384"


def relief(rock, w, h):
    """Cartographic bands at increasing grid distance from open ground."""
    dist = bytearray(rock)
    queue = deque(i for i, solid in enumerate(rock) if not solid)
    while queue:
        i = queue.popleft()
        level = max(2, dist[i]+1)
        x, y = i % w, i // w
        for j in (i-1 if x else i, i+1 if x+1 < w else i,
                  i-w if y else i, i+w if y+1 < h else i):
            if dist[j] == 1:
                dist[j] = level
                if level < 17:
                    queue.append(j)
    return dist


def core_point(grid, index):
    """Return the visual center in AGE units, with a single Y conversion."""
    w, h = grid.width, grid.height
    y, x = divmod(index, w)
    block = grid.block[index]
    if grid.names[block] == "core-bastion" and 1 <= x < w-2 and 1 <= y < h-2:
        footprint = (index + dy*w + dx for dy in range(-1, 3) for dx in range(-1, 3))
        if all(grid.block[i] == block and grid.building[i] == (2 if i == index else 1)
               for i in footprint):
            # The stored reference is the lower left of the four middle cells.
            return [x+1, h-y-1]
    return [x+.5, h-y-.5]


def focus(grid, team):
    """Pick the first matching center in file order, or the map midpoint."""
    if not 0 <= team <= 255:
        raise ValueError("team must be a byte")
    index = min((i for i, owner in grid.core_teams.items() if owner == team), default=None)
    if index is None:
        return [grid.width/2, grid.height/2], None
    return core_point(grid, index), [index % grid.width, index // grid.width]


def render(grid):
    w, h = grid.width, grid.height
    names = grid.names
    air = names.index("air")
    rock = bytearray(block != air and not occupied
                     for block, occupied in zip(grid.block, grid.building))
    colors = [ROCK.get(n, "#39313c") for n in names]
    ground = ["#ffc16a" if n.endswith("-vent") else FLOOR.get(n, "#946451") for n in names]
    dist = relief(rock, w, h)
    chips = [bytes.fromhex(c[1:]) for c in ground]
    bands = [[bytes(max(0, v+delta) for v in bytes.fromhex(c[1:])) for c in colors]
             for delta in (-13, -8, -4, 0, 6, 10, 15, 19)]
    shades = [0, 0, 7, 6, 5, 5, 4, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1]
    base = b"".join(bands[shades[d]][b] if d else chips[f]
                    for b, d, f in zip(grid.block, dist, grid.floor))
    thumb = Image.frombytes("RGB", (w, h), base).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    image = thumb.resize((w*SCALE, h*SCALE), Image.Resampling.NEAREST)
    detail, overview = ImageDraw.Draw(image), ImageDraw.Draw(thumb)
    sectors = {}
    cores = []
    for y in range(0, h, SPAN):
        for x in range(0, w, SPAN):
            sectors[x//SPAN, y//SPAN] = dict(label=chr(65+x//SPAN)+str(1+y//SPAN),
                x=[x, min(w, x+SPAN)-1], y=[max(0, h-y-SPAN), h-y-1], centers=0, overlays=0)

    for j in range(w*h):
        row, col = divmod(j, w)
        y = h - row - 1
        x0, y0 = col*SCALE, y*SCALE
        if rock[j]:
            # Rim the exposed rock face. Fills meet on integer cell edges.
            if row and not rock[j-w]:
                detail.rectangle((x0, y0+4, x0+7, y0+7), "#281f2b")
                detail.line((x0, y0+7, x0+7, y0+7), INK)
            if row+1 < h and not rock[j+w]:
                detail.rectangle((x0, y0, x0+7, y0+1), "#e69b64")
            if col and not rock[j-1]:
                detail.line((x0, y0, x0, y0+7), "#ae6f4c")
            if col+1 < w and not rock[j+1]:
                detail.line((x0+7, y0, x0+7, y0+7), INK)
        elif names[grid.floor[j]].endswith("-vent"):
            detail.line((x0+1, y0+5, x0+5, y0+1), "#e68640", width=2)
        # Registration marks every eight source cells.
        if col % 8 == 0 and y % 8 == 0:
            tick = "#78544c" if rock[j] else "#dc9a69"
            detail.line((x0-1, y0, x0+1, y0), tick)
            detail.line((x0, y0-1, x0, y0+1), tick)
        if grid.overlay[j] != air:
            sectors[col//SPAN, y//SPAN]["overlays"] += 1
            tone = GREEN if names[grid.overlay[j]] == "ore-wall-beryllium" else MINERAL
            overview.point((col, y), tone)
            detail.polygon([(x0+4, y0), (x0+7, y0+4), (x0+4, y0+7), (x0, y0+4)], tone, INK)
        if not grid.building[j]:
            continue
        block = names[grid.block[j]]
        core = block.startswith("core-")
        line = "duct" in block or "conduit" in block
        tone = GOLD if core else MINT if line else PAPER
        overview.point((col, y), tone)
        detail.rectangle((x0, y0, x0+7, y0+7), INK)
        detail.rectangle((x0+1, y0+1, x0+6, y0+6), "#287586" if line else "#40566a")
        if line:
            detail.rectangle((x0+2, y0+2, x0+5, y0+5), tone)
            # Contiguous like cells only, with no inferred flow or rotation.
            if col and grid.block[j-1] == grid.block[j]:
                detail.rectangle((x0-2, y0+2, x0+1, y0+5), tone)
            if row and grid.block[j-w] == grid.block[j]:
                detail.rectangle((x0+2, y0+6, x0+5, y0+9), tone)
        else:
            detail.line((x0+1, y0+1, x0+6, y0+1), "#7895a6")
        if grid.building[j] == 2:
            sectors[col//SPAN, y//SPAN]["centers"] += 1
            if core:
                cores.append(j)
            elif not line:
                detail.rectangle((x0, y0, x0+7, y0+7), tone)
                detail.rectangle((x0+2, y0+2, x0+5, y0+5), INK)
            elif block not in ("duct", "reinforced-conduit"):
                detail.rectangle((x0+2, y0+2, x0+5, y0+5), INK)

    for index in cores:
        x, y = index % w, h - 1 - index // w
        overview.ellipse((x-5, y-5, x+5, y+5), INK, GOLD, width=2)
        overview.point((x, y), PAPER)
        u, v = (int(c*SCALE) for c in core_point(grid, index))
        detail.polygon([(u, v-13), (u+13, v), (u, v+13), (u-13, v)], GOLD, INK, width=2)
        detail.rectangle((u-4, v-4, u+3, v+3), INK)
        detail.rectangle((u-2, v-2, u+1, v+1), PAPER)

    return image, thumb, sectors
