"""Map definitions feed the AGE tile grid, object layers and Auto pick table."""
from dataclasses import dataclass
from math import hypot, sin, cos
from random import Random
import re
from PIL import Image

from client.landscape import corners, ground, installation

COLS, ROWS = 64, 40
CELL = .5
CENTER = (32, 20)


@dataclass(frozen=True)
class Site:
    x: int
    y: int
    art: str
    name: str
    info: str

    @property
    def center(self):
        return [(self.x+.5)*CELL, (self.y+.5)*CELL]

    def footprint(self):
        return [(x, y) for y in range(self.y-1, self.y+2) for x in range(self.x-1, self.x+2)]


SITES = {
    "mesa": [
        Site(32,20,"hub","Mesa Station","Survey base"),
        Site(25,17,"array","Sun Field","Solar collector"),
        Site(40,16,"relay","Ridge Relay","Radio telescope"),
        Site(41,24,"tank","East Reservoir","Water storage"),
        Site(26,25,"ore","Copper Vein","Exposed mineral"),
        Site(11,10,"relay","North Lookout","Radio telescope"),
        Site(52,29,"cargo","Dry Depot","Freight terminal"),
        Site(13,30,"ore","Amber Gorge","Exposed mineral"),
    ],
    "delta": [
        Site(32,20,"hub","Tidal Station","Coastal base"),
        Site(24,16,"tank","Salt Works","Brine storage"),
        Site(39,17,"cargo","Wharf Depot","Freight terminal"),
        Site(27,25,"relay","Beacon Nine","Navigation relay"),
        Site(36,24,"ore","Glass Reef","Silica deposit"),
        Site(11,28,"array","West Field","Solar collector"),
        Site(48,10,"relay","Sea Beacon","Navigation relay"),
        Site(21,8,"ore","Upper Reef","Silica deposit"),
    ],
}


def validate(sites):
    covered = set()
    for site in sites:
        for value in (site.name,site.info):
            if not re.fullmatch("[A-Za-z0-9 ]{1,24}", value):
                raise ValueError(f"invalid map label: {value}")
        for x,y in site.footprint():
            if not (0 <= x < COLS and 0 <= y < ROWS):
                raise ValueError(f"site outside map: {site.name}")
            if (x,y) in covered:
                raise ValueError(f"overlapping sites: {x} {y}")
            covered.add((x,y))


def accessors():
    # Only scalar data and the cell-to-site index cross into the node script.
    # The Auto verifier budgets memory per function. Bound each lookup by
    # the size of a single footprint, independent of the map area.
    out, lookup = [], ["fn survey_hit(ctx str) Str {"]
    for key,sites in SITES.items():
        validate(sites)
        lookup.append(f'    if ctx.contains(";zone={key};") {{')
        for i,s in enumerate(sites):
            px,py = s.center
            fn = f"over_{key}_{i}"
            out.append(f"fn {fn}(ctx str) bool {{")
            for x,y in s.footprint():
                out.append(f'    if ctx.contains("event=tile_click:{x},{y};") {{ return true }}')
            out.extend(["    return false", "}"])
            lookup.append(f'        if {fn}(ctx) {{ return describe("{s.name}", "{s.info}", '
                          f'"{s.x}, {s.y}", "{px}|{py}") }}')
        lookup.append('    }')
    lookup.extend(['    return clear_selection()', '}', ''])
    return "\n".join(out+lookup)


def terrain_grid(key, sites):
    coast = key == "delta"
    grid = {}
    for y in range(ROWS):
        for x in range(COLS):
            n = sin(x*.47+y*.23)+cos(y*.81+.4*sin(x))+.58*sin((x-y)*1.3)
            if coast:
                edge = x-41+sin(y*.65)*2.3+sin(x*.25+y*.38)*1.5+(y-21)*.58
                kind = (0 if edge>4 else 1 if edge>0 else 2 if edge>-3 else
                        4 if n>1.4 or x<18+4*sin(y*.64) else 3)
            else:
                wall = max(14+2.4*cos(.44*x)-y, y-27+2*sin(x*.76),
                           19+2*cos(y*.91)-x, x-46+3*sin(y*.7))
                kind = (4 if (wall+.8*n>0 and n>-.9) or n>2 else
                        3 if n<-.8 else 2 if n>.5 else 1)
            grid[x,y] = kind
    for s in sites:
        for x,y in list(grid):
            if hypot(s.x-x,s.y-y) < 2.9:
                grid[x,y] = (2 if coast and s.x>34 else 3 if coast else 1)
    # Service tracks are static terrain, separate from the selectable props.
    for s in sites[1:]:
        if s.art == "ore":
            continue
        x,y = CENTER
        for end,axis in [(s.x,0),(s.y,1)]:
            while (x,y)[axis] != end:
                grid[x,y] = 5
                direction = 1 if (x,y)[axis] < end else -1
                x += direction if not axis else 0
                y += direction if axis else 0
    return grid


def compile_worlds():
    """Deduplicate tiles by theme, surface, exposed edges and decoration."""
    pages = {"ground": Image.new("RGB", (512, 512)),
             "facilities": Image.new("RGBA", (288, 96)),
             "bracket": corners(), "invisible": Image.new("RGBA", (16,16))}
    tiles, maps, zones, index = [], {}, {}, {}
    shapes = ["hub", "array", "relay", "tank", "ore", "cargo"]
    for row,(key,sites) in enumerate(SITES.items()):
        validate(sites)
        for col,shape in enumerate(shapes):
            pages["facilities"].paste(installation(shape, bool(row)), (48*col,48*row))
        props = [dict(id=f"{key}_{s.x}_{s.y}", atlas="facilities",
                      rect=[48*shapes.index(s.art),48*row,48,48], world_pos=s.center,
                      size=[3*CELL,3*CELL], foot_y=s.center[1]+1.5*CELL) for s in sites]
        zones[key] = dict(tilemap=key+".tilemap.json", optional=True, browse_camera=True,
                          spawn=sites[0].center, camera_bounds=[0,0,COLS*CELL,ROWS*CELL], props=props)
        grid = terrain_grid(key,sites)
        rng = Random(801+row)
        cells = []
        for (x,y),kind in grid.items():
            sides = [(x,y-1),(x+1,y),(x,y+1),(x-1,y)]
            if kind >= 4:
                mask = sum(1<<i for i,pos in enumerate(sides) if grid.get(pos)!=kind)
            else:
                mask = sum(1<<i for i,pos in enumerate(sides) if kind < grid.get(pos,kind) < 5)
            code = (bool(row), kind, mask, rng.randrange(6))
            if code not in index:
                i = len(index)
                if i >= 1024:
                    raise ValueError("terrain atlas exhausted")
                u,v = i%32*16,i//32*16
                pages["ground"].paste(ground(*code), (u,v))
                index[code] = i+2
                tiles.append(dict(id=i+2,name=f"terrain_{i}",atlas="ground",
                                  rect=[u,v,16,16],solid=False))
            cells.append(dict(x=x,y=y,tile_id=index[code]))
        maps[key] = dict(schema="age.tilemap/2",tileset="tileset.json",
                         projection=dict(layout="square",tile_w=CELL,tile_h=CELL),
                         layers=[{"name":"land","pass":"ground","order":0,"cells":cells}])
    return pages, tiles, maps, zones
