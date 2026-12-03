"""Data for the v6 'picture-map' renderer (mockups/v6/render_v6.py).

Everything comes from files already in the project:
  zoning     data/derived/landuse_{2003,2025}_grouped.geojson  (URA Master Plan, 14 groups)
  land       MP2025 footprint clipped to where WorldCover 2021 sees land, plus the finished Tekong polder;
             'then' removes layers/then_mask (land made after 2003). Zoned-but-unbuilt sea is kept as 'zoned_sea'.
  future     mockups/render3d/layers/future.geojson (traced plans), movers.geojson (origins / destinations)
  trees      ESA WorldCover 2021 (tree cover + mangrove)
  buildings  Overture (height, else floors x 3.2 m) + footprint area
Writes mockups/v6/cache/{geo.pkl, grid.npz, bld.npz}. Local frame: EPSG:3414 metres.
"""
import pickle
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import rasterize, shapes
from rasterio.transform import from_origin
from rasterio.warp import reproject, Resampling
from shapely.geometry import box, Point, shape
from shapely.ops import unary_union

ROOT = Path(sys.argv[1])
OUT = ROOT / "mockups" / "v6" / "cache"
OUT.mkdir(parents=True, exist_ok=True)
CRS, RES = 3414, 10
L = ROOT / "mockups" / "render3d" / "layers"


def read(p):
    return gpd.read_file(p).to_crs(CRS)


GROUP = {"Residential": "res", "Commercial & mixed-use": "com", "Industrial & business": "ind", "Port & airport": "port",
         "Institutional": "civic", "Defence (Special Use)": "def", "Reserve site (use undetermined)": "reserve",
         "Transport (roads, rail, depots)": "road", "Utility": "util", "Parks & open space": "park",
         "Sports & recreation (incl. golf)": "sports", "Agriculture": "farm", "Cemetery": "cemetery", "Waterbody": "water"}
CODES = ["none", "res", "com", "ind", "port", "airport", "civic", "def", "reserve", "road", "util", "park", "sports",
         "farm", "cemetery", "water"]
C = {k: i for i, k in enumerate(CODES)}

clip = gpd.GeoSeries([box(103.585, 1.15, 104.11, 1.48)], crs=4326).to_crs(CRS).iloc[0]
minx, miny, maxx, maxy = clip.bounds
W, H = int((maxx - minx) / RES), int((maxy - miny) / RES)
tr = from_origin(minx, maxy, RES, RES)
pt = lambda lon, lat: gpd.GeoSeries([Point(lon, lat)], crs=4326).to_crs(CRS).iloc[0]
seletar, lon_cut = pt(103.868, 1.417), pt(103.95, 1.3).x


def zoning(year):
    g = read(ROOT / "data" / "derived" / f"landuse_{year}_grouped.geojson").explode(index_parts=False)
    g["code"] = g["group"].map(GROUP)
    c = g.geometry.centroid
    air = (g["code"] == "port") & ((c.x > lon_cut) | (c.distance(seletar) < 2500))
    g.loc[air, "code"] = "airport"
    return {k: unary_union(list(g[g["code"] == k].geometry)).buffer(0) for k in CODES[1:] if (g["code"] == k).any()}


def raster(zd):
    order = ["water", "park", "sports", "farm", "cemetery", "util", "civic", "def", "reserve", "ind", "port", "airport",
             "com", "res", "road"]
    sh = []
    for k in order:
        if k in zd:
            geoms = getattr(zd[k], "geoms", [zd[k]])
            sh += [(gm, C[k]) for gm in geoms]
    return rasterize(sh, out_shape=(H, W), transform=tr, fill=0, dtype="uint8")


z25, z03 = zoning(2025), zoning(2003)
r25, r03 = raster(z25), raster(z03)
print("zoning ok", W, H)

# ---- WorldCover on the 10 m grid ----
wc = np.zeros((H, W), np.uint8)
with rasterio.open(ROOT / "data" / "worldcover" / "worldcover_2021_sg.tif") as src:
    reproject(rasterio.band(src, 1), wc, dst_transform=tr, dst_crs=f"EPSG:{CRS}", resampling=Resampling.nearest)
tree = np.isin(wc, [10, 95])
wc_land = (wc != 80) & (wc != 0)

# ---- land per era ----
f25 = read(ROOT / "mockups" / "shared-data" / "footprint_2025.json").geometry.union_all().intersection(clip)
fut = read(L / "future.geojson").set_index("id")
polder = fut.loc["TK_POLDER"].geometry
land_px = rasterize([(f25, 1)], out_shape=(H, W), transform=tr, fill=0, dtype="uint8").astype(bool) & wc_land
from scipy import ndimage
land_px = ndimage.binary_closing(land_px, iterations=4)
land_px = ndimage.binary_opening(land_px, iterations=2)
polys = [shape(s) for s, v in shapes(land_px.astype(np.uint8), mask=land_px, transform=tr) if v == 1]
from shapely.geometry import Polygon
polys = [Polygon(p.exterior) for p in polys]          # fill holes: reservoirs are painted by zoning, not cut out
today = unary_union(polys).buffer(0).union(polder).simplify(5)
today = unary_union([p for p in getattr(today, "geoms", [today]) if p.area > 20000])
added = read(L / "then_mask.geojson").geometry.union_all()
f03 = read(ROOT / "mockups" / "shared-data" / "footprint_2003.json").geometry.union_all()
then = today.difference(added.buffer(15)).difference(today.difference(f03.buffer(30))).buffer(-10).buffer(10)
zoned_sea = f25.difference(today.buffer(40)).difference(z25["water"].buffer(60))
zoned_sea = zoned_sea.buffer(-150).buffer(150)          # drop river and reservoir slivers
zoned_sea = unary_union([p for p in getattr(zoned_sea, "geoms", [zoned_sea]) if p.area > 300000])
print("land km2  today %.1f  then %.1f  zoned sea %.1f" % (today.area / 1e6, then.area / 1e6, zoned_sea.area / 1e6))

mv = read(L / "movers.geojson")
geo = {
    "codes": CODES, "z25": z25, "z03": z03, "today": today, "then": then, "zoned_sea": zoned_sea,
    "fut": {k: fut.loc[k].geometry for k in fut.index},
    "fut_meta": fut.drop(columns="geometry").to_dict("index"),
    "plab": mv[mv.label == "Paya Lebar Air Base"].geometry.union_all(),
    "kranji": mv[mv.label == "Kranji racecourse"].geometry.union_all(),
    "tuas_dest": mv[mv.label == "Tuas mega port"].geometry.union_all(),
    "bounds": (minx, miny, maxx, maxy), "res": RES,
}
with open(OUT / "geo.pkl", "wb") as f:
    pickle.dump(geo, f)
np.savez_compressed(OUT / "grid.npz", r25=r25, r03=r03, tree=tree, wc=wc)

bd = gpd.read_parquet(ROOT / "data" / "overture" / "buildings_sg.parquet").set_crs(4326, allow_override=True).to_crs(CRS)
c = bd.geometry.representative_point()
h = bd["height"].astype(float).fillna(bd["num_floors"].astype(float) * 3.2)
np.savez_compressed(OUT / "bld.npz", x=c.x.values, y=c.y.values, h=h.values, a=bd.geometry.area.values)
print("buildings", len(bd), "with height", int(np.isfinite(h).sum()))

if len(sys.argv) > 2:   # debug plot of land masks
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(16, 9))
    gpd.GeoSeries([today]).plot(ax=ax, color="#ddd")
    gpd.GeoSeries([today.difference(then)]).plot(ax=ax, color="red")
    gpd.GeoSeries([zoned_sea]).plot(ax=ax, color="orange", alpha=.6)
    gpd.GeoSeries([fut.loc[k].geometry for k in fut.index]).boundary.plot(ax=ax, color="blue", lw=.6)
    fig.savefig(sys.argv[2], dpi=110, bbox_inches="tight")
