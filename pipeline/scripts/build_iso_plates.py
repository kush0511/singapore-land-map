"""Render 2.5D (tilted, extruded) plates of Singapore for the playful mockups.

Plates (transparent background, shared iso projection, written to mockups/design-kit/iso/):
  iso_slab_2003.svg / iso_slab_2025.svg   land-use map on a thick slab
  iso_hex_2003.svg / iso_hex_2025.svg     ~0.65 km² hex blocks, height by dominant land use
  iso_hex_newland.svg                     neutral blocks; land zoned since 2003 raised in orange
  sites_iso.csv                           site positions on the slab top in plate pixels
Usage: uv run --python 3.12 --with geopandas --with pyogrio scripts/build_iso_plates.py <root>
"""
import csv
import json
import math
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
from shapely.affinity import affine_transform
from shapely.geometry import MultiPoint, Polygon, box

ROOT = Path(sys.argv[1])
SD = ROOT / "mockups" / "shared-data"
KIT = ROOT / "mockups" / "design-kit"
OUT = KIT / "iso"
OUT.mkdir(parents=True, exist_ok=True)
PAL = json.loads((KIT / "palette.json").read_text())["groups"]

# plate px -> iso px: rotate by THETA, squash vertically by SQUASH, then translate
LON0, LAT0, K = 103.59, 1.48, 2352.94
THETA, SQUASH = math.radians(-14), 0.56
SLAB = 22          # slab thickness in px
c, s = math.cos(THETA), math.sin(THETA)
# shapely affine: x' = a x + b y + xoff ; y' = d x + e y + yoff (in lon/lat -> plate -> iso)
A = [K * c, K * s, K * s * SQUASH, -K * c * SQUASH]   # composed below with offsets


def to_iso(geom, dx=0.0, dy=0.0):
    # plate: px = (lon-LON0)K, py = (LAT0-lat)K
    # iso:   X = px c - py s ; Y = (px s + py c) SQUASH
    a, b = K * c, K * s          # X = K c lon + K s lat + const
    d, e = K * s * SQUASH, -K * c * SQUASH
    xoff = -K * c * LON0 - K * s * LAT0 + dx
    yoff = (-K * s * LON0 + K * c * LAT0) * SQUASH + dy
    return affine_transform(geom, [a, b, d, e, xoff, yoff])


def iso_pt(lon, lat):
    px, py = (lon - LON0) * K, (LAT0 - lat) * K
    return px * c - py * s, (px * s + py * c) * SQUASH


CLIP = gpd.GeoSeries([box(103.59, 1.15, 104.10, 1.48)], crs=4326).to_crs(3414).iloc[0]


def load(name, tol):
    g = gpd.read_file(SD / name).to_crs(3414)
    g["geometry"] = g.geometry.simplify(tol).buffer(0).intersection(CLIP)
    return g[~g.geometry.is_empty]


foot25 = load("footprint_2025.json", 30).to_crs(4326).geometry.iloc[0]
b = to_iso(foot25).bounds
PAD = 40
OX, OY = -b[0] + PAD, -b[1] + PAD + 70     # room above for tall blocks
W, H = int(b[2] - b[0] + 2 * PAD), int(b[3] - b[1] + 2 * PAD + 70 + SLAB)


def d_of(geom):
    polys = geom.geoms if geom.geom_type == "MultiPolygon" else [geom]
    out = []
    for p in polys:
        for ring in [p.exterior, *p.interiors]:
            out.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in ring.coords) + "Z")
    return "".join(out)


def svg(body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<title>{title}</title>{body}</svg>')


def shade(hexcol, f):
    r, g, b_ = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v * f))) for v in (r, g, b_))


def slab(year):
    foot = load(f"footprint_{year}.json", 30).to_crs(4326).geometry.iloc[0]
    lu = load(f"landuse_{year}.json", 45).to_crs(4326)
    parts = []
    for i, t in enumerate(range(SLAB, 0, -3)):
        col = "#8C7F6B" if i == 0 else "#A3967F"
        parts.append(f'<path d="{d_of(to_iso(foot, OX, OY + t))}" fill="{col}" fill-rule="evenodd"/>')
    parts.append(f'<path d="{d_of(to_iso(foot, OX, OY))}" fill="#EEEBE4" fill-rule="evenodd"/>')
    order = list(PAL)
    lu["o"] = lu["group"].map(order.index)
    for r in lu.sort_values("o").itertuples():
        if not r.geometry.is_empty:
            parts.append(f'<path d="{d_of(to_iso(r.geometry, OX, OY))}" fill="{PAL[r.group]}" fill-rule="evenodd"/>')
    return svg("".join(parts), f"Singapore {year} land use, tilted slab")


HEIGHT = {  # block height in px by dominant use
    "Residential": 26, "Commercial & mixed-use": 44, "Industrial & business": 16, "Port & airport": 10,
    "Defence (Special Use)": 8, "Institutional": 14, "Parks & open space": 6, "Sports & recreation (incl. golf)": 5,
    "Agriculture": 4, "Cemetery": 4, "Utility": 12, "Waterbody": 2, "Reserve site (use undetermined)": 4,
    "Transport (roads, rail, depots)": 6,
}
R = 500  # hex circumradius in metres (~0.65 km² per block)


def hex_grid(bounds):
    xmin, ymin, xmax, ymax = bounds
    w, h = math.sqrt(3) * R, 1.5 * R
    cells, row, y = [], 0, ymin
    while y < ymax + R:
        x = xmin + (w / 2 if row % 2 else 0)
        while x < xmax + w:
            cells.append(Polygon([(x + R * math.cos(math.radians(60 * k + 30)),
                                   y + R * math.sin(math.radians(60 * k + 30))) for k in range(6)]))
            x += w
        y += h
        row += 1
    return gpd.GeoDataFrame(geometry=cells, crs=3414)


f25m = load("footprint_2025.json", 30).geometry.iloc[0]
f03m = load("footprint_2003.json", 30).geometry.iloc[0]
grid = hex_grid(f25m.bounds)
grid["cov25"] = grid.geometry.intersection(f25m).area / grid.geometry.area
grid["cov03"] = grid.geometry.intersection(f03m).area / grid.geometry.area


def dominant(year):
    lu = load(f"landuse_{year}.json", 20)
    inter = gpd.overlay(grid.reset_index()[["index", "geometry"]], lu[["group", "geometry"]], how="intersection")
    inter["a"] = inter.geometry.area
    road = inter["group"].str.startswith("Transport")
    inter.loc[road, "a"] *= 0.35          # roads cover everything; let them win only when nothing else does
    return inter.sort_values("a").groupby("index").tail(1).set_index("index")["group"]


def blocks(year, mode="landuse"):
    cov = grid["cov25" if year == "2025" else "cov03"]
    keep = grid[cov > 0.35].copy()
    if mode == "landuse":
        keep["group"] = dominant(year).reindex(keep.index)
        keep = keep[keep["group"].notna()]
    keep = keep.to_crs(4326)
    items = []
    for idx, r in keep.iterrows():
        if mode == "landuse":
            col, hgt = PAL[r.group], HEIGHT[r.group]
        else:
            new = grid.at[idx, "cov03"] < 0.35
            col, hgt = ("#E07A2E", 30) if new else ("#E4DED2", 8)
        top = to_iso(r.geometry, OX, OY - hgt)
        base = to_iso(r.geometry, OX, OY + 6)
        hull = MultiPoint(list(top.exterior.coords) + list(base.exterior.coords)).convex_hull
        items.append((top.centroid.y + hgt, col, hgt, top, hull))
    items.sort(key=lambda t: t[0])
    parts = []
    for _, col, hgt, top, hull in items:
        parts.append(f'<path d="{d_of(hull)}" fill="{shade(col, 0.72)}"/>'
                     f'<path d="{d_of(top)}" fill="{col}" stroke="{shade(col, 0.85)}" stroke-width="0.6"/>')
    return "".join(parts), len(items)


def write(name, content):
    (OUT / name).write_text(content)
    print(name, f"{(OUT / name).stat().st_size / 1e3:.0f} KB")


for y in ["2003", "2025"]:
    write(f"iso_slab_{y}.svg", slab(y))
    body, n = blocks(y)
    write(f"iso_hex_{y}.svg", svg(body, f"Singapore {y} as land-use blocks"))
    print("  blocks", n)
body, n = blocks("2025", mode="newland")
write("iso_hex_newland.svg", svg(body, "Land zoned since 2003, raised"))

sites = json.loads((SD / "sites.json").read_text())["features"]
with open(OUT / "sites_iso.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "name", "category", "status", "year_announced", "year_start", "year_complete_planned",
                "year_complete_actual", "area_ha", "homes_planned", "iso_x", "iso_y", "key_fact"])
    for f in sites:
        p = f["properties"]
        X, Y = iso_pt(*f["geometry"]["coordinates"])
        w.writerow([p["id"], p["name"], p["category"], p["status"], p["year_announced"], p["year_start"],
                    p["year_complete_planned"], p["year_complete_actual"], p["area_ha"], p["homes_planned"],
                    round(X + OX, 1), round(Y + OY, 1), p["key_fact"]])
(OUT / "projection.json").write_text(json.dumps({
    "viewBox": [0, 0, W, H], "slab_thickness_px": SLAB, "hex_heights_px": HEIGHT,
    "formula": "plate px=(lon-103.59)*2352.94, py=(1.48-lat)*2352.94; iso X=px*cos(-14deg)-py*sin(-14deg)+OX, "
               "Y=(px*sin(-14deg)+py*cos(-14deg))*0.56+OY",
    "OX": round(OX, 2), "OY": round(OY, 2)}, indent=1))
print("viewBox", W, H)
