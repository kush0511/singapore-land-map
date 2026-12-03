"""Data for the playful three.js Singapore (mockups/render3d/play/).

Real inputs, toy output:
  ground_{then,today,next}.png   URA zoning painted as a board-game texture (8 m/px) with white plot outlines
  land_{scene}.json              coast polygons (local metres) for the extruded island
  cells.json                     300 m cells: zoning now / 2003 / next, building cover, real heights (p75, top 3), tree cover
  world.json                     texture bounds, camera targets, anchors, ships, landmarks (local metres)
Local frame: X = east (m), Z = -north (m), origin at the texture centre.
Usage: uv run --python 3.12 --with rasterio --with geopandas --with pyogrio --with pillow --with pyarrow scripts/prep_play.py <root>
"""
import json
import sys
from pathlib import Path

import numpy as np
import geopandas as gpd
import pandas as pd
import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import reproject, Resampling
from shapely.geometry import box, Point, mapping
from shapely.ops import unary_union
from PIL import Image

ROOT = Path(sys.argv[1])
L = ROOT / "mockups" / "render3d" / "layers"
OUT = ROOT / "mockups" / "render3d" / "play"
OUT.mkdir(parents=True, exist_ok=True)
CRS, RES, CELL = 3414, 8, 300
rng = np.random.default_rng(11)


def read(p):
    return gpd.read_file(p).to_crs(CRS)


clip = gpd.GeoSeries([box(103.59, 1.15, 104.10, 1.48)], crs=4326).to_crs(CRS).iloc[0]
f25 = read(ROOT / "mockups" / "shared-data" / "footprint_2025.json").geometry.union_all().intersection(clip)
added = read(L / "then_mask.geojson").geometry.union_all()
fut = read(L / "future.geojson")
fl = fut[(fut["id"] != "LI_RES") & ~fut["id"].str.startswith("LI_PW") & (fut["id"] != "TK_POLDER")]
planned = unary_union(list(fl.geometry)).difference(f25)
li_res = fut[fut["id"] == "LI_RES"].geometry.union_all()
mv = read(L / "movers.geojson")
origin = mv[mv.role == "origin"].geometry.union_all()
dest = mv[mv.role == "destination"].geometry.union_all()

minx, miny, maxx, maxy = f25.union(planned).buffer(800).bounds
W, H = int((maxx - minx) / RES), int((maxy - miny) / RES)
tr = from_origin(minx, maxy, RES, RES)
CX, CY = (minx + maxx) / 2, (miny + maxy) / 2
loc = lambda x, y: (round(x - CX, 1), round(-(y - CY), 1))

# ---------- zoning codes ----------
CODES = ["sea", "res", "com", "ind", "port", "airport", "civic", "def", "reserve", "road", "misc", "park", "sports",
         "farm", "cemetery", "water", "forest", "planned", "origin", "dest"]
C = {k: i for i, k in enumerate(CODES)}
GROUP = {"Residential": "res", "Commercial & mixed-use": "com", "Industrial & business": "ind", "Port & airport": "port",
         "Institutional": "civic", "Defence (Special Use)": "def", "Reserve site (use undetermined)": "reserve",
         "Transport (roads, rail, depots)": "road", "Utility": "misc", "Parks & open space": "park",
         "Sports & recreation (incl. golf)": "sports", "Agriculture": "farm", "Cemetery": "cemetery", "Waterbody": "water"}
seletar = gpd.GeoSeries([Point(103.868, 1.417)], crs=4326).to_crs(CRS).iloc[0]
lon_cut = gpd.GeoSeries([Point(103.95, 1.3)], crs=4326).to_crs(CRS).iloc[0].x


def zoning(year):
    g = read(ROOT / "data" / "derived" / f"landuse_{year}_grouped.geojson").explode(index_parts=False)
    g["code"] = g["group"].map(GROUP).map(C)
    is_air = (g["code"] == C["port"]) & ((g.geometry.centroid.x > lon_cut) | (g.geometry.centroid.distance(seletar) < 2500))
    g.loc[is_air, "code"] = C["airport"]
    order = [C[k] for k in ["water", "park", "sports", "farm", "cemetery", "misc", "civic", "def", "reserve", "ind",
                            "port", "airport", "com", "res", "road"]]
    shapes = [(geom, int(c)) for c in order for geom in g[g["code"] == c].geometry]
    a = rasterize(shapes, out_shape=(H, W), transform=tr, fill=0, dtype="uint8")
    edges = rasterize([(geom.boundary, 1) for geom in g[g["code"] != C["road"]].geometry.simplify(6)],
                      out_shape=(H, W), transform=tr, fill=0, all_touched=True, dtype="uint8")
    return a, edges


z25, e25 = zoning(2025)
z03, e03 = zoning(2003)

# tree cover from WorldCover on the same grid
wc = np.zeros((H, W), np.uint8)
with rasterio.open(ROOT / "data" / "worldcover" / "worldcover_2021_sg.tif") as src:
    reproject(rasterio.band(src, 1), wc, dst_transform=tr, dst_crs=f"EPSG:{CRS}", resampling=Resampling.nearest)
tree = np.isin(wc, [10, 95])


def mask(geom):
    return rasterize([(geom, 1)], out_shape=(H, W), transform=tr, fill=0, dtype="uint8").astype(bool)


land25, land03 = mask(f25), mask(f25.difference(added))
m_planned, m_res, m_origin, m_dest = mask(planned), mask(li_res), mask(origin), mask(dest)

PAL = {"sea": "#F3E2B8", "res": "#FFE0C9", "com": "#D3DCFF", "ind": "#E8D9FA", "port": "#CFDCE6", "airport": "#D9DEE4",
       "civic": "#FFD3E1", "def": "#D9E2BC", "reserve": "#FFEE96", "road": "#F2EEE7", "misc": "#E9E2D2",
       "park": "#B9E29B", "sports": "#A6DA88", "farm": "#E9E39A", "cemetery": "#C9D9B8", "water": "#86CFE8",
       "forest": "#79C27C", "planned": "#FFC47E", "origin": "#FF9F80", "dest": "#79DCD2"}
LUT = np.array([[int(PAL[k][i:i + 2], 16) for i in (1, 3, 5)] for k in CODES], np.uint8)


def paint(name, z, e, land, extra=None):
    z = z.copy()
    z[land & (z == 0)] = C["misc"]
    z[~land] = 0
    soft = np.isin(z, [C[k] for k in ("park", "sports", "def", "reserve", "misc", "farm", "cemetery", "sea")])
    z[tree & soft & land] = C["forest"]
    if extra:
        for m, code in extra:
            z[m] = C[code]
    img = LUT[z].astype(np.float32)
    ed = (e > 0) & land & (z != C["road"])
    img[ed] = img[ed] * 0.35 + 255 * 0.65                       # white plot outlines
    if extra:
        ii, jj = np.indices(z.shape)
        stripe = (z == C["planned"]) & (((ii + jj) // 9) % 2 == 0)
        img[stripe] = img[stripe] * 0.88 + np.array([255, 150, 60]) * 0.12
    Image.fromarray(img.astype(np.uint8), "RGB").save(OUT / f"ground_{name}.png", optimize=True)
    print("ground", name, img.shape)
    return z


zt = paint("today", z25, e25, land25)
zth = paint("then", z03, e03, land03)
zn = paint("next", z25, e25, land25 | m_planned | m_res,
           [(m_planned, "planned"), (m_res, "water"), (m_origin & land25, "origin"), (m_dest & land25, "dest")])


def rings(geom, simp=20, min_area=25000):
    out = []
    g = geom.buffer(0).simplify(simp)
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area < min_area:
            continue
        out.append([loc(x, y) for x, y in list(p.exterior.coords)[:-1]])
    return out


for name, geom in (("today", f25), ("then", f25.difference(added)), ("next", f25.union(planned).union(li_res))):
    land = rings(geom)
    halo = rings(geom.buffer(380, join_style=1), 40, 200000)
    (OUT / f"land_{name}.json").write_text(json.dumps({"land": land, "halo": halo}, separators=(",", ":")))
    print("land", name, len(land), "polys", sum(len(r) for r in land), "pts")

# ---------- cells ----------
step = CELL // RES
nH, nW = H // step, W // step


def cell_mode(z):
    zz = z[: nH * step, : nW * step].reshape(nH, step, nW, step).transpose(0, 2, 1, 3).reshape(nH, nW, -1)
    out = np.zeros((nH, nW), np.uint8)
    for k in range(len(CODES)):
        pass
    counts = np.stack([(zz == k).sum(-1) for k in range(len(CODES))], -1)
    counts[..., C["road"]] //= 3                                 # roads only win if the cell is mostly road
    counts[..., 0] = np.where(counts[..., 0] > step * step * 0.6, counts[..., 0] * 9, counts[..., 0])
    return counts.argmax(-1).astype(np.uint8)


lu_t, lu_th, lu_n = cell_mode(zt), cell_mode(zth), cell_mode(zn)
treef = tree[: nH * step, : nW * step].reshape(nH, step, nW, step).mean((1, 3))
landf = land25[: nH * step, : nW * step].reshape(nH, step, nW, step).mean((1, 3))
land03f = land03[: nH * step, : nW * step].reshape(nH, step, nW, step).mean((1, 3))

bd = gpd.read_parquet(ROOT / "data" / "overture" / "buildings_sg.parquet").set_crs(4326, allow_override=True).to_crs(CRS)
c = bd.geometry.representative_point()
bd["area"] = bd.geometry.area
h = bd["height"].astype(float).fillna(bd["num_floors"].astype(float) * 3.2)
bd["h"] = h.fillna(np.nan)
bd["ci"] = ((maxy - c.y) // CELL).astype(int)
bd["cj"] = ((c.x - minx) // CELL).astype(int)
bd = bd[(bd.ci >= 0) & (bd.ci < nH) & (bd.cj >= 0) & (bd.cj < nW)]
grp = bd.groupby(["ci", "cj"])
cover = grp["area"].sum() / CELL ** 2
hk = bd.dropna(subset=["h"]).groupby(["ci", "cj"])["h"]
h75 = hk.quantile(0.75)
top3 = hk.apply(lambda s: sorted(s.nlargest(3).round(0).astype(int).tolist(), reverse=True))

cells = []
for i in range(nH):
    for j in range(nW):
        codes = (int(lu_t[i, j]), int(lu_th[i, j]), int(lu_n[i, j]))
        if codes == (0, 0, 0):
            continue
        x = minx + (j + 0.5) * CELL
        y = maxy - (i + 0.5) * CELL
        X, Z = loc(x, y)
        k = (i, j)
        cells.append([X, Z, *codes, round(float(cover.get(k, 0)), 3), round(float(h75.get(k, 0) or 0), 0),
                      top3.get(k, []), round(float(treef[i, j]), 2), int(land03f[i, j] < 0.5 and landf[i, j] >= 0.5),
                      int(hash((i // 8, j // 8)) % 6)])
print("cells", len(cells))
(OUT / "cells.json").write_text(json.dumps({"fields": ["x", "z", "lu", "lu03", "luN", "cover", "h75", "top3", "tree", "new", "town"],
                                             "codes": CODES, "cells": cells}, separators=(",", ":")))

# ---------- world: cameras, anchors, ships, landmarks ----------
def ll(lon, lat):
    p = gpd.GeoSeries([Point(lon, lat)], crs=4326).to_crs(CRS).iloc[0]
    return loc(p.x, p.y)


CAMS = {"island": ([103.835, 1.338], 11.55, 56, -8), "port": ([103.80, 1.272], 12.9, 60, -25),
        "plab": ([103.905, 1.350], 13.1, 60, -15), "tuas": ([103.635, 1.262], 12.5, 60, 10),
        "tekong": ([104.035, 1.385], 12.2, 58, -15)}
ANCH = {"tuas_port": [103.625, 1.245], "city_port": [103.840, 1.265], "pasir_panjang": [103.775, 1.275],
        "paya_lebar": [103.9115, 1.3574], "kranji": [103.7649, 1.4220], "sembawang_shipyard": [103.833, 1.462],
        "changi_airport": [103.989, 1.357], "changi_east": [104.015, 1.339], "tengah_airbase": [103.709, 1.386],
        "tekong_polder": [104.03, 1.425], "tekong_south": [104.06, 1.385], "long_island": [103.935, 1.293],
        "western_island": [103.745, 1.21], "jurong_island": [103.70, 1.265], "east_coast": [103.92, 1.30],
        "marina_bay": [103.86, 1.283], "tanjong_pagar": [103.845, 1.27]}
LANDMARKS = {"mbs": [103.8607, 1.2834], "flyer": [103.8631, 1.2893], "supertrees": [103.8645, 1.2816],
             "jewel": [103.9894, 1.3602]}
sea = box(*gpd.GeoSeries([box(103.63, 1.15, 104.08, 1.252)], crs=4326).to_crs(CRS).total_bounds)
sea = sea.difference(f25.union(planned).buffer(700))
ships, placed = [], []
sx0, sy0, sx1, sy1 = sea.bounds
while len(placed) < 60:
    x, y = rng.uniform(sx0, sx1), rng.uniform(sy0, sy1)
    if not sea.contains(Point(x, y).buffer(250)) or any(np.hypot(x - a, y - b) < 1100 for a, b in placed):
        continue
    placed.append((x, y))
    ships.append([*loc(x, y), round(float(np.radians(rng.uniform(-15, 15) + rng.choice([0, 180]))), 2),
                  int(rng.integers(0, 5)), int(rng.integers(0, 3))])
world = {
    "tex": {"w": W * RES, "h": H * RES},
    "cams": {k: {"target": ll(*v[0]), "zoom": v[1], "pitch": v[2], "bearing": v[3], "lat": v[0][1]} for k, v in CAMS.items()},
    "anchors": {k: ll(*v) for k, v in ANCH.items()},
    "landmarks": {k: ll(*v) for k, v in LANDMARKS.items()},
    "ships": ships,
}
(OUT / "world.json").write_text(json.dumps(world, separators=(",", ":")))
print("world ok", W, H)
