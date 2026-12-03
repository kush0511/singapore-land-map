"""Draw traced future reclamation shapes on the 2.5D plates.

Reads mockups/design-kit/future_shapes.geojson and mockups/design-kit/iso/projection.json and writes:
  iso/iso_future_ghosts.svg   transparent overlay: ghost hex blocks for each future shape (same viewBox as iso plates)
  iso/iso_future_slabs.svg    transparent overlay: ghost slabs for each future shape
  iso/future_labels.csv       label anchor per shape in iso px
Usage: uv run --python 3.12 --with geopandas --with pyogrio scripts/build_iso_future.py <root>
"""
import csv
import json
import math
import sys
from pathlib import Path

import geopandas as gpd
from shapely.affinity import affine_transform
from shapely.geometry import MultiPoint, Polygon

ROOT = Path(sys.argv[1])
KIT = ROOT / "mockups" / "design-kit"
ISO = KIT / "iso"
PRJ = json.loads((ISO / "projection.json").read_text())
W, H = PRJ["viewBox"][2], PRJ["viewBox"][3]
OX, OY = PRJ["OX"], PRJ["OY"]
LON0, LAT0, K = 103.59, 1.48, 2352.94
THETA, SQUASH, R = math.radians(-14), 0.56, 500
c, s = math.cos(THETA), math.sin(THETA)
STATUS_COL = {"completed": "#E07A2E", "committed": "#F0A35E", "proposed": "#F6C89A", "study": "#F9DEC1"}


def to_iso(g, dy=0.0):
    a, b = K * c, K * s
    d, e = K * s * SQUASH, -K * c * SQUASH
    xoff = -K * c * LON0 - K * s * LAT0 + OX
    yoff = (-K * s * LON0 + K * c * LAT0) * SQUASH + OY + dy
    return affine_transform(g, [a, b, d, e, xoff, yoff])


def d_of(geom):
    polys = geom.geoms if geom.geom_type == "MultiPolygon" else [geom]
    return "".join("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in ring.coords) + "Z"
                   for p in polys for ring in [p.exterior, *p.interiors])


def svg(body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<title>{title}</title>{body}</svg>')


shapes = gpd.read_file(KIT / "future_shapes.geojson").to_crs(3414)
xmin, ymin, xmax, ymax = shapes.total_bounds
w, h = math.sqrt(3) * R, 1.5 * R
cells, row, y = [], 0, ymin - R
while y < ymax + R:
    x = xmin - w + (w / 2 if row % 2 else 0)
    while x < xmax + w:
        cells.append(Polygon([(x + R * math.cos(math.radians(60 * k + 30)), y + R * math.sin(math.radians(60 * k + 30)))
                              for k in range(6)]))
        x += w
    y += h
    row += 1
grid = gpd.GeoDataFrame(geometry=cells, crs=3414)

blocks, slabs, labels = [], [], []
for sh in shapes.itertuples():
    col = STATUS_COL.get(sh.status, "#F6C89A")
    water = sh.id == "LI_RES"
    if water:
        col = "#7FB6D6"
    g4326 = gpd.GeoSeries([sh.geometry], crs=3414).to_crs(4326).iloc[0]
    cen = to_iso(g4326).centroid
    labels.append([sh.id, sh.name, sh.status, sh.year_label, sh.area_ha_published, round(cen.x, 1), round(cen.y, 1)])
    if sh.id.startswith("LI_PW"):
        continue   # preparatory phases overlap the landmasses; label only
    if water:
        slabs.append(f'<path d="{d_of(to_iso(g4326, 4))}" fill="{col}" fill-opacity="0.7" stroke="#3F7FA6" stroke-width="1" stroke-dasharray="4 3"/>')
        continue
    hit = grid[grid.geometry.intersection(sh.geometry).area / grid.geometry.area > 0.4].to_crs(4326)
    for cell in hit.geometry:
        top, base = to_iso(cell, -14), to_iso(cell, 6)
        hull = MultiPoint(list(top.exterior.coords) + list(base.exterior.coords)).convex_hull
        blocks.append((top.centroid.y, f'<path d="{d_of(hull)}" fill="{col}" fill-opacity="0.45"/>'
                       f'<path d="{d_of(top)}" fill="{col}" fill-opacity="0.75" stroke="#B85C1E" stroke-width="0.8" stroke-dasharray="3 2"/>'))
    slabs.append(f'<path d="{d_of(to_iso(g4326, 22))}" fill="{col}" fill-opacity="0.35"/>'
                 f'<path d="{d_of(to_iso(g4326))}" fill="{col}" fill-opacity="0.6" stroke="#B85C1E" stroke-width="1.2" stroke-dasharray="5 3"/>')

blocks.sort(key=lambda t: t[0])
water = "".join(x for x in slabs if "#7FB6D6" in x)
(ISO / "iso_future_ghosts.svg").write_text(svg(water + "".join(b for _, b in blocks), "Future reclamation, ghost blocks"))
(ISO / "iso_future_slabs.svg").write_text(svg("".join(slabs), "Future reclamation, ghost slabs"))
with open(ISO / "future_labels.csv", "w", newline="") as fh:
    wr = csv.writer(fh)
    wr.writerow(["id", "name", "status", "year_label", "area_ha_published", "iso_x", "iso_y"])
    wr.writerows(labels)
print(len(blocks), "ghost blocks;", len(labels), "shapes")
