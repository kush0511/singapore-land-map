"""Stylised ("playfully realistic") layers for the 3D render page.

Real geography, simplified: WorldCover classes smoothed into soft biome patches, the island as a raised slab,
buildings aggregated into chunky 120 m city blocks (real heights), with real >=100 m towers kept as landmarks.

Writes to mockups/render3d/layers/toy/:
  slab_{then,today,next}.geojson     island top (inland water cut out); 'then' drops land zoned after 2003, 'next' adds planned land
  biomes_{then,today,next}.geojson   class = forest | mangrove | green | sand | planned
  blocks.geojson                     h (m), kind = block | tower, mv = origin | destination | '', new = 1 if on post-2003 land
  shore_{then,today,next}.geojson    shallow-water halo around the land
Usage: uv run --python 3.12 --with rasterio --with geopandas --with pyogrio --with scipy --with pyarrow scripts/prep_toy_layers.py <root>
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1])
L = ROOT / "mockups" / "render3d" / "layers"
OUT = L / "toy"
OUT.mkdir(parents=True, exist_ok=True)
CRS = 3414
RES = 30          # biome grid (m)
CELL = 120        # city block grid (m)

import geopandas as gpd
import pandas as pd
from shapely.geometry import box, shape
from shapely.ops import unary_union


def save(gdf, name):
    gdf = gdf[~gdf.geometry.is_empty & gdf.geometry.notna()]
    gdf.to_crs(4326).to_file(OUT / name, driver="GeoJSON", engine="pyogrio", layer_options={"COORDINATE_PRECISION": 6})
    print(f"{name}: {len(gdf)} features, {(OUT / name).stat().st_size / 1e6:.1f} MB")


def read(p):
    return gpd.read_file(p).to_crs(CRS)


# ---------- footprints ----------
f25 = read(ROOT / "mockups" / "shared-data" / "footprint_2025.json").geometry.union_all()
f25 = f25.intersection(box(*gpd.GeoSeries([box(103.59, 1.15, 104.10, 1.48)], crs=4326).to_crs(CRS).total_bounds))
added = read(L / "then_mask.geojson").geometry.union_all()
fut = read(L / "future.geojson")
fut_land = fut[(fut["id"] != "LI_RES") & ~fut["id"].str.startswith("LI_PW") & (fut["id"] != "TK_POLDER")]
planned = unary_union(list(fut_land.geometry)).difference(f25)

# ---------- biomes: reclass, resample to 30 m (mode), majority-smooth, vectorise ----------
import rasterio
from rasterio.features import shapes, rasterize
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from scipy.ndimage import uniform_filter

CLS = {10: 1, 95: 2, 20: 3, 30: 3, 40: 3, 90: 3, 50: 4, 60: 5, 80: 6}
NAMES = {1: "forest", 2: "mangrove", 3: "green", 4: "built", 5: "sand", 6: "water"}
with rasterio.open(ROOT / "data" / "worldcover" / "worldcover_2021_sg.tif") as src:
    a = src.read(1)
    lut = np.zeros(256, np.uint8)
    for k, v in CLS.items():
        lut[k] = v
    a = lut[a]
    x0, y0, x1, y1 = f25.bounds
    W, H = int((x1 - x0) / RES) + 1, int((y1 - y0) / RES) + 1
    tr = from_origin(x0, y1, RES, RES)
    g = np.zeros((H, W), np.uint8)
    reproject(a, g, src_transform=src.transform, src_crs=src.crs, dst_transform=tr, dst_crs=f"EPSG:{CRS}",
              resampling=Resampling.mode)
inside = rasterize([(f25, 1)], out_shape=g.shape, transform=tr, fill=0).astype(bool)
g[~inside] = 0
g[inside & (g == 0)] = 4
# majority filter over a 7x7 window (~210 m): soft, readable patches
score = np.stack([uniform_filter((g == c).astype(np.float32), size=7) for c in range(1, 7)])
sm = (np.argmax(score, axis=0) + 1).astype(np.uint8)
sm[~inside] = 0
polys = []
for geom, val in shapes(sm, mask=sm > 0, transform=tr):
    polys.append({"cls": int(val), "geometry": shape(geom)})
bio = gpd.GeoDataFrame(polys, crs=CRS)
bio["geometry"] = bio.geometry.buffer(25, join_style=1).buffer(-25, join_style=1).simplify(12)
bio = bio[bio.geometry.area >= 15000]       # drop patches under 1.5 ha
water = bio[bio["cls"] == 6].geometry.union_all()
bio = bio[bio["cls"].isin([1, 2, 3, 5])].copy()
bio["class"] = bio["cls"].map(NAMES)
print("biome patches", bio["class"].value_counts().to_dict())


def scene(name, land):
    land = land.buffer(0)
    slab = land.difference(water).buffer(-5).buffer(5)
    save(gpd.GeoDataFrame({"k": ["slab"]}, geometry=[slab], crs=CRS), f"slab_{name}.geojson")
    b = bio.copy()
    b["geometry"] = b.geometry.intersection(slab)
    b = b[~b.geometry.is_empty]
    parts = [b[["class", "geometry"]]]
    if name == "next" and not planned.is_empty:
        parts.append(gpd.GeoDataFrame({"class": ["planned"]}, geometry=[planned], crs=CRS))
    save(pd.concat(parts, ignore_index=True).pipe(gpd.GeoDataFrame, crs=CRS), f"biomes_{name}.geojson")
    shore = land.buffer(450, join_style=1).difference(land.buffer(-1)).simplify(30)
    save(gpd.GeoDataFrame({"k": ["shore"]}, geometry=[shore], crs=CRS), f"shore_{name}.geojson")


scene("today", f25)
scene("then", f25.difference(added))
scene("next", f25.union(planned))

# ---------- city blocks ----------
bd = gpd.read_parquet(ROOT / "data" / "overture" / "buildings_sg.parquet").set_crs(4326, allow_override=True).to_crs(CRS)
pt = bd.geometry.representative_point()
bd = bd[pt.within(f25)].copy()
bd["area"] = bd.geometry.area
bd = bd[bd["area"] >= 40]
h = bd["height"].astype(float).fillna(bd["num_floors"].astype(float) * 3.2)
bd["h"] = h.fillna(9.0).clip(4, 320)
c = bd.geometry.representative_point()
bd["cx"] = ((c.x - x0) // CELL).astype(int)
bd["cy"] = ((c.y - y0) // CELL).astype(int)
bd["ah"] = bd["area"] * bd["h"]
agg = bd.groupby(["cx", "cy"]).agg(area=("area", "sum"), ah=("ah", "sum"), hmax=("h", "max"), n=("h", "size")).reset_index()
agg["cover"] = agg["area"] / CELL ** 2
agg = agg[(agg["cover"] >= 0.08) & (agg["n"] >= 2) | (agg["cover"] >= 0.2)].copy()
agg["h"] = (agg["ah"] / agg["area"]).clip(6, 160).round(0)
side = CELL * np.clip(np.sqrt(agg["cover"]) * 1.15, 0.42, 0.86)
cxm = x0 + (agg["cx"] + 0.5) * CELL
cym = y0 + (agg["cy"] + 0.5) * CELL
geoms = [box(x - s / 2, y - s / 2, x + s / 2, y + s / 2) for x, y, s in zip(cxm, cym, side)]
blocks = gpd.GeoDataFrame({"h": agg["h"].values, "kind": "block"}, geometry=geoms, crs=CRS)
towers = bd[bd["h"] >= 100][["h", "geometry"]].copy()
towers["geometry"] = towers.geometry.simplify(3)
towers["kind"] = "tower"
allb = pd.concat([blocks, towers], ignore_index=True).pipe(gpd.GeoDataFrame, crs=CRS)
# keep blocks off inland water and tag ones on post-2003 land
cen = allb.geometry.centroid
allb = allb[~cen.within(water)].copy()
allb["new"] = allb.geometry.centroid.within(added).astype(int)
# tag movers (origin = moving out, destination = moving in)
mv = read(L / "movers.geojson")
allb["mv"] = ""
for role in ("destination", "origin"):
    u = mv[mv["role"] == role].geometry.union_all()
    allb.loc[allb.geometry.centroid.within(u), "mv"] = role
print("blocks", int((allb.kind == "block").sum()), "towers", int((allb.kind == "tower").sum()),
      "movers", allb["mv"].value_counts().to_dict())
save(allb[["h", "kind", "new", "mv", "geometry"]], "blocks.geojson")
save(mv[["role", "label", "geometry"]], "movers.geojson")


# =====================================================================================
# Personality pass: land-use colours (ground + blocks), studded forests, ships
# =====================================================================================
rng = np.random.default_rng(7)
LU = {"Residential": "res", "Commercial & mixed-use": "com", "Industrial & business": "ind", "Port & airport": "port",
      "Institutional": "civic", "Defence (Special Use)": "def", "Reserve site (use undetermined)": "reserve",
      "Transport (roads, rail, depots)": "road", "Utility": "misc", "Parks & open space": "park",
      "Sports & recreation (incl. golf)": "park", "Agriculture": "farm", "Cemetery": "park", "Waterbody": "water"}
D = ROOT / "data" / "derived"


def landuse(year):
    g = read(D / f"landuse_{year}_grouped.geojson")
    g["lu"] = g["group"].map(LU)
    g = g[g["lu"] != "water"].explode(index_parts=False)
    return g[["lu", "geometry"]]


lu25, lu03 = landuse(2025), landuse(2003)
for name, g, slabgeom in (("today", lu25, f25), ("then", lu03, f25.difference(added)), ("next", lu25, f25)):
    gg = g.copy()
    gg["geometry"] = gg.geometry.simplify(8).intersection(slabgeom.difference(water))
    gg = gg[gg.geometry.area > 400]
    save(gg, f"landuse_{name}.geojson")

# blocks: land use now and in 2003
cen = gpd.GeoDataFrame(geometry=allb.geometry.centroid, crs=CRS)
for col, g in (("lu", lu25), ("lu03", lu03)):
    j = gpd.sjoin(cen, g, how="left", predicate="within")
    j = j[~j.index.duplicated()]
    allb[col] = j["lu"].fillna("misc").values
allb.loc[allb["lu"].isin(["road", "park", "farm"]), "lu"] = "misc"
allb.loc[allb["lu03"].isin(["road", "park", "farm"]), "lu03"] = "misc"
print("blocks by land use", allb["lu"].value_counts().to_dict())
save(allb[["h", "kind", "new", "mv", "lu", "lu03", "geometry"]], "blocks.geojson")

# trees: jittered hex grid inside forest / mangrove patches, octagonal canopies in mixed greens
def octagon(x, y, r):
    a = np.linspace(0, 2 * np.pi, 9)[:-1] + np.pi / 8
    from shapely.geometry import Polygon
    return Polygon(np.c_[x + r * np.cos(a), y + r * np.sin(a)])


trees = []
for cls, sp, rr, hh in (("forest", 125, (30, 50), (16, 34)), ("mangrove", 110, (22, 32), (8, 16))):
    u = bio[bio["class"] == cls].geometry.union_all()
    if u.is_empty:
        continue
    bx0, by0, bx1, by1 = u.bounds
    ys = np.arange(by0, by1, sp * 0.866)
    pts = []
    for k, y in enumerate(ys):
        xs = np.arange(bx0 + (sp / 2 if k % 2 else 0), bx1, sp)
        pts.append(np.c_[xs, np.full(len(xs), y)])
    pts = np.vstack(pts) + rng.uniform(-sp * 0.3, sp * 0.3, (sum(len(p) for p in pts), 2))
    ps = gpd.GeoSeries(gpd.points_from_xy(pts[:, 0], pts[:, 1]), crs=CRS)
    ps = ps[ps.within(u.buffer(-15))]
    for p in ps:
        r = rng.uniform(*rr)
        tone = rng.choice(["t1", "t2", "t3", "bloom"], p=[0.42, 0.33, 0.22, 0.03]) if cls == "forest" else "mg"
        trees.append({"h": round(float(rng.uniform(*hh)), 1), "tone": tone, "geometry": octagon(p.x, p.y, r)})
trees = gpd.GeoDataFrame(trees, crs=CRS)
print("trees", len(trees), trees["tone"].value_counts().to_dict())
save(trees, "trees.geojson")

# ships in the Singapore Strait: hull, a stack of containers, a white bridge
from shapely.affinity import rotate, translate
from shapely.geometry import Polygon
sea = box(*gpd.GeoSeries([box(103.63, 1.15, 104.08, 1.252)], crs=4326).to_crs(CRS).total_bounds)
sea = sea.difference(f25.union(planned).buffer(650))
ships, placed = [], []
sx0, sy0, sx1, sy1 = sea.bounds
while len(placed) < 70:
    x, y = rng.uniform(sx0, sx1), rng.uniform(sy0, sy1)
    from shapely.geometry import Point
    if not sea.contains(Point(x, y).buffer(200)) or any(np.hypot(x - a, y - b) < 900 for a, b in placed):
        continue
    placed.append((x, y))
    L = rng.uniform(170, 300); Wd = L * 0.2
    ang = rng.uniform(-18, 18) + rng.choice([0, 180])
    hull = Polygon([(-L/2, -Wd/2), (L*0.32, -Wd/2), (L/2, 0), (L*0.32, Wd/2), (-L/2, Wd/2)])
    deck = box(-L*0.28, -Wd*0.36, L*0.26, Wd*0.36)
    bridge = box(-L*0.46, -Wd*0.4, -L*0.32, Wd*0.4)
    col = rng.choice(["red", "navy", "orange", "teal", "black"])
    cargo = rng.choice(["boxes", "boxes", "tanker"])
    for part, geom, base, top in (("hull", hull, 0, 34), ("deck", deck, 34, 34 + (46 if cargo == "boxes" else 10)),
                                  ("bridge", bridge, 34, 96)):
        g = translate(rotate(geom, ang, origin=(0, 0)), x, y)
        ships.append({"part": part, "col": col if part == "hull" else (rng.choice(["c1", "c2", "c3", "c4"]) if cargo == "boxes" and part == "deck" else ("tank" if part == "deck" else "white")),
                      "base": base, "top": top, "geometry": g})
save(gpd.GeoDataFrame(ships, crs=CRS), "ships.geojson")
