"""Recreate the static coastline artwork and label positions from Natural Earth.
Optional authoring utility. The site build only uses the exported files.
Run with the four Natural Earth zip files in the directory passed as argv[1].
Requires shapely 2 and pyshp 3. Plate carrée with a local standard parallel.
"""

import json
import sys
from math import acos, cos, radians, sin
from pathlib import Path

import shapefile
from shapely import get_parts
from shapely.geometry import box, shape

DATA = Path(sys.argv[1])
ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "assets" / "maps"
TARGET.mkdir(parents=True, exist_ok=True)
# center lon, lat, latitude extent. All maps show physical geography only.
VIEWS = {"u": (30.9, 50, 17.3), "t": (119.0, 30.7, 23.7), "i": (51, 32.2, 17.5), "c": (-79.7, 23.6, 9.9)}
W, H = 680, 442
# City labels and leader offsets for a second, small-scale map. Use named
# places to give geographic context without implying a political boundary.
WASHINGTON = "Washington,  D.C."
WORLD = {
    "u": [("モスクワ", "Moscow", 46, -19), ("キーウ", "Kyiv", -45, 54)],
    "t": [("北京", "Beijing", -53, -33), ("台北", "Taipei", 37, 39)],
    "i": [("ワシントン", WASHINGTON, -23, 52), ("テヘラン", "Tehran", 45, 38)],
    "c": [("ワシントン", WASHINGTON, 37, -31), ("ハバナ", "Havana", -42, 37)],
}
# Japanese label, Natural Earth name or reference coordinate, label x/y offset.
LABELS = {
    "u": [
        ("キーウ", "Kyiv", 13, 1),
        ("リヴィウ", "Lviv", -13, 0),
        ("モスクワ", "Moscow", 12, 1),
        ("ミンスク", "Minsk", -12, -1),
        ("ドネツク", "Donetsk", 13, 0),
        ("ブダペスト", "Budapest", -2, 26),
        ("シンフェロポリ", "Simferopol", 20, 24),
    ],
    "t": [
        ("北京", "Beijing", 14, -1),
        ("南京", "Nanjing", -13, -8),
        ("上海", "Shanghai", 13, 4),
        ("台北", "Taipei", 14, 1),
        ("高雄", "Kaohsiung", 15, 10),
        ("厦門", "Xiamen", -19, -15),
        ("金門島", (118.33, 24.44), -26, 23),
    ],
    "i": [
        ("テヘラン", "Tehran", 14, -3),
        ("アバダン", "Abadan", 16, -1),
        ("バグダッド", "Baghdad", -13, 0),
        ("タブリーズ", "Tabriz", -13, 0),
        ("クウェート", "Kuwait City", -11, 9),
    ],
    "c": [
        ("ハバナ", "Havana", 28, -37),
        ("マイアミ", "Miami", 14, -6),
        ("サンティアゴ・デ・クーバ", "Santiago de Cuba", -1, 29),
        ("プラヤ・ヒロン", (-81.033, 22.067), -23, 41),
        ("マリエル", (-82.75389, 22.99361), -31, -25),
    ],
}
SEAS = {
    "u": [("黒 海", 29.6, 43.1)],
    "t": [("東シナ海", 126.1, 28.75), ("太平洋", 131.5, 22.3)],
    "i": [("カスピ海", 51.4, 39.3), ("ペルシャ湾", 51.4, 26.5)],
    "c": [("カリブ海", -80.55, 19.94), ("フロリダ海峡", -84.3, 24.9)],
}


def read(kind):
    with shapefile.Reader(str(DATA / (kind + ".zip"))) as reader:
        for feat in reader.iterShapeRecords():
            if not feat.shape.shapeType:
                continue
            geom = shape(feat.shape.__geo_interface__)
            if not geom.is_valid:
                geom = geom.buffer(0)
            yield geom, feat.record


layers = {k: list(read(k)) for k in ["land", "lakes", "rivers"]}
with shapefile.Reader(str(DATA / "cities.zip")) as reader:
    cities = {rec.name: (rec.longitude, rec.latitude) for rec in reader.iterRecords()}


def world_view(code, view):
    (lon_a, lat_a), (lon_b, lat_b) = [map(radians, cities[key]) for _, key, _, _ in WORLD[code]]
    angle = acos(sin(lat_a) * sin(lat_b) + cos(lat_a) * cos(lat_b) * cos(lon_a - lon_b))

    def point(lon, lat):
        return (round((lon + 180) * 2, 2), round((90 - lat) * 2, 2))

    west, south, east, north = view.bounds
    x, y = point(west, north)
    return {
        "box": [x, y, round(2 * (east - west), 2), round(2 * (north - south), 2)],
        "cities": [(name, *point(*cities[key]), dx, dy) for name, key, dx, dy in WORLD[code]],
        "kilometers": round(angle * 6371, -2),
    }


info = {}
for code, (lon, lat, extent) in VIEWS.items():
    dy = H / extent
    dx = dy * cos(radians(lat))
    view = box(lon - W / 2 / dx, lat - H / 2 / dy, lon + W / 2 / dx, lat + H / 2 / dy)

    def project(x, y):
        return (round(W / 2 + (x - lon) * dx, 1), round(H / 2 - (y - lat) * dy, 1))

    def path(coords):
        return "M" + " ".join("%g,%g" % project(*p[:2]) for p in coords)

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">',
        '<rect width="100%" height="100%" fill="#c7e1f5"/>',
    ]
    for k in layers:
        d = ""
        for geo, rec in layers[k]:
            if not geo.intersects(view):
                continue
            if k == "rivers" and rec.scalerank > 7:
                continue
            for g in get_parts(geo.intersection(view).simplify(0.28 / dy)):
                if g.geom_type == "Polygon":
                    d += path(g.exterior.coords) + "Z"
                    for hole in g.interiors:
                        d += path(hole.coords) + "Z"
                if g.geom_type == "LineString":
                    d += path(g.coords)
        fill, stroke, sw = {
            "land": ("#fbf5e8", "#698da1", 1.3),
            "lakes": ("#c7e1f5", "#94b6c4", 0.65),
            "rivers": ("none", "#91bccf", 1),
        }[k]
        svg.append(
            f'<path fill-rule="evenodd" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" d="{d}"/>'
        )
    step = 5 if code != "c" else 2
    grid = ""
    for x in range(-180, 180, step):
        a = project(x, lat)[0]
        if 0 < a < W:
            grid += f"M{a} 0V{H}"
    for y in range(-90, 90, step):
        b = project(lon, y)[1]
        if 0 < b < H:
            grid += f"M0 {b}H{W}"
    svg += [f'<path d="{grid}" stroke="#638394" opacity=".32" stroke-dasharray="3 5"/>', "</svg>"]
    (TARGET / (code + ".svg")).write_text("\n".join(svg))
    info[code] = {
        "cities": [
            (name, *project(*(cities[loc] if isinstance(loc, str) else loc)), x, y)
            for name, loc, x, y in LABELS[code]
        ],
        "seas": [(name, *project(x, y)) for name, x, y in SEAS[code]],
        "world": world_view(code, view),
    }
(ROOT / "content/geography.json").write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n")
# The world view uses an equirectangular projection. The page adds the labels.
d = ""
for geo, rec in layers["land"]:
    for g in get_parts(geo.simplify(0.58)):
        if g.geom_type == "Polygon" and g.area > 3:
            d += "M" + " ".join("%.1f,%.1f" % (x + 180, 90 - y) for x, y in g.exterior.coords) + "Z"
(TARGET / "world.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 180"><path fill="#fbf5e8" stroke="#698da1" stroke-width=".37" d="'
    + d
    + '"/></svg>'
)
