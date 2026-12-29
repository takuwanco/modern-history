"""Export unlabelled layers for the March 2014 map in the Ukraine course.
Optional, for map editors only. Pass the Natural Earth admin-1 ZIP file as argv[1].
Data: 1:10m States, Provinces 5.1.1. No third-party modules in the Pages build.
"""

import sys
from math import cos, radians
from pathlib import Path

import shapefile
from shapely import get_parts, union_all
from shapely.geometry import box, shape
from shapely.ops import linemerge

target = Path(__file__).resolve().parent.parent / "assets" / "maps"
width, height = 860, 515
mx, my = 34.05, 45.62
yscale = 126
xscale = yscale * cos(radians(my))
extent = box(
    mx - width / 2 / xscale, my - height / 2 / yscale, mx + width / 2 / xscale, my + height / 2 / yscale
)

with shapefile.Reader(sys.argv[1]) as data:
    regions = {}
    terrain = []
    for item in data.iterShapeRecords(bbox=(21, 42, 41, 53)):
        g = shape(item.shape.__geo_interface__)
        if not g.is_valid:
            g = g.buffer(0)
        if g.intersects(extent):
            terrain.append(g.intersection(extent))
        code = item.record.iso_3166_2
        if code and code.startswith("UA-"):
            regions[code] = g

# Use ISO subdivisions, not the dataset's parent ADM0 attribute. Show the
# internationally recognised outline in line with UNGA resolution 68/262.
assert len(regions) == 27
ukraine = union_all(list(regions.values()))
crimea = union_all([regions["UA-40"], regions["UA-43"]])
line = linemerge(regions["UA-65"].boundary.intersection(crimea.boundary))


def draw(g, inset=False):
    def ring(points):
        def point(x, y):
            if inset:
                x, y = 139 + (x - 31.1) * 11.85, 101 - (y - 48.35) * 17.79
            else:
                x, y = width / 2 + (x - mx) * xscale, height / 2 - (y - my) * yscale
            return "%g,%g" % (round(x, 1), round(y, 1))

        return "M" + " ".join(point(*p[:2]) for p in points)

    output = ""
    for part in get_parts(g.simplify(0.021 if inset else 0.003)):
        if part.geom_type == "Polygon":
            output += ring(part.exterior.coords) + "Z"
            for hole in part.interiors:
                output += ring(hole.coords) + "Z"
        elif part.geom_type == "LineString":
            output += ring(part.coords)
    return output


def save(layer, elements):
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 515">' + elements + "</svg>\n"
    (target / f"crimea-{layer}.svg").write_text(svg, encoding="utf-8")


save(
    "base",
    f"""
<rect width="860" height="515" fill="#c7e1f5"/>
<path d="{draw(union_all(terrain))}" fill="#fff6e5" stroke="#7e9aa1" stroke-width="1.4" fill-rule="evenodd"/>
<rect x="15" y="15" width="249" height="173" rx="2" fill="#fffefa" stroke="#222d3b" stroke-width="2"/>
<path d="{draw(ukraine, True)}" fill="#e4edff" stroke="#144dc5" stroke-width="3" stroke-linejoin="round"/>
<rect x="151" y="134" width="57" height="45" stroke="#222d3b" stroke-width="2" fill="none"/>
""",
)
save(
    "control",
    f"""
<defs><pattern id="hatch" patternUnits="userSpaceOnUse" width="10" height="10" patternTransform="rotate(34)">
<rect width="10" height="10" fill="#ffdfae"/><path d="M0,0V10" stroke="#b9620c" stroke-width="4.5"/></pattern></defs>
<path d="{draw(crimea)}" fill="url(#hatch)" fill-rule="evenodd" stroke="#a3590a" stroke-width="1.2"/>
""",
)
save(
    "claim",
    f"""
<path d="{draw(line)}" stroke="white" stroke-width="9" fill="none" stroke-linejoin="round"/>
<path d="{draw(line)}" stroke="#a51f2e" stroke-width="6" fill="none" stroke-dasharray="11 6" stroke-linejoin="round"/>
""",
)
