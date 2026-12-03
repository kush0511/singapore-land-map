"""Extra data for v7 era renders (adds to mockups/v6/cache):
  zoning for MP2008 / MP2014 / MP2019 (data/derived/landuse_<Y>_grouped.geojson, same 14 groups as v6)
  land per era year:  2003 land (v6 'then')  +  land made since 2003 that (a) the URA footprint of that MP edition
  covers and (b) is not inside a reclamation finished later (timeline completion events, 3 km discs).
Writes mockups/v7/cache/era.pkl and era_grid.npz.
"""
import pickle
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import from_origin
from shapely.geometry import Point
from shapely.ops import unary_union

ROOT = Path(sys.argv[1])
V6C = ROOT / "mockups" / "v6" / "cache"
OUT = ROOT / "mockups" / "v7" / "cache"
geo = pickle.load(open(V6C / "geo.pkl", "rb"))
CODES = geo["codes"]
C = {k: i for i, k in enumerate(CODES)}
RES = geo["res"]
minx, miny, maxx, maxy = geo["bounds"]
W, H = int(round((maxx - minx) / RES)), int(round((maxy - miny) / RES))
tr = from_origin(minx, maxy, RES, RES)
T = Transformer.from_crs(4326, 3414, always_xy=True)
GROUP = {"Residential": "res", "Commercial & mixed-use": "com", "Industrial & business": "ind", "Port & airport": "port",
         "Institutional": "civic", "Defence (Special Use)": "def", "Reserve site (use undetermined)": "reserve",
         "Transport (roads, rail, depots)": "road", "Utility": "util", "Parks & open space": "park",
         "Sports & recreation (incl. golf)": "sports", "Agriculture": "farm", "Cemetery": "cemetery", "Waterbody": "water"}
seletar = Point(*T.transform(103.868, 1.417))
lon_cut = T.transform(103.95, 1.3)[0]


def zoning(year):
    g = gpd.read_file(ROOT / "data" / "derived" / f"landuse_{year}_grouped.geojson").to_crs(3414).explode(index_parts=False)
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
            sh += [(gm, C[k]) for gm in getattr(zd[k], "geoms", [zd[k]])]
    return rasterize(sh, out_shape=(H, W), transform=tr, fill=0, dtype="uint8")


# reclamation completions from data/catalog/timeline_v2.csv
LATE = [(2004, 104.01, 1.34), (2008, 103.615, 1.31), (2009, 103.70, 1.265), (2021, 103.6301, 1.2498), (2025, 104.02, 1.415)]

polder = geo["fut"]["TK_POLDER"]                      # finished 2025
then, today = geo["then"].difference(polder.buffer(20)), geo["today"]
new = today.difference(then)
zones, grids, land = {2003: geo["z03"], 2025: geo["z25"]}, {}, {2003: then, 2025: today}
for Y in (2008, 2014, 2019):
    zones[Y] = zoning(Y)
    grids[f"r{Y}"] = raster(zones[Y])
    fp = gpd.read_file(ROOT / "data" / "derived" / f"footprint_{Y}.geojson").to_crs(3414).union_all().buffer(60)
    late = unary_union([Point(*T.transform(lo, la)).buffer(3000) for yr, lo, la in LATE if yr > Y])
    add = new.intersection(fp).difference(late)
    add = unary_union([p for p in getattr(add, "geoms", [add]) if p.area > 40000])
    land[Y] = unary_union([then, add]).difference(polder.buffer(20)).buffer(0)
    print(Y, "land km2", round(land[Y].area / 1e6, 1), "zones", len(zones[Y]))
print(2003, round(then.area / 1e6, 1), 2025, round(today.area / 1e6, 1))
pickle.dump({"zones": zones, "land": land}, open(OUT / "era.pkl", "wb"))
np.savez_compressed(OUT / "era_grid.npz", **grids)
