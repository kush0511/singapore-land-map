"""Make a lightweight data bundle for the web map mockups.

Reads data/derived/*.geojson and data/sites_inventory.geojson and writes
mockups/shared-data/ with simplified, rounded GeoJSON small enough to fetch in a browser.
Usage: uv run --python 3.12 --with geopandas --with pyogrio scripts/build_mockup_data.py <root>
"""
import json
import shutil
import sys
from pathlib import Path

import geopandas as gpd
from shapely.geometry import mapping

ROOT = Path(sys.argv[1])
SRC = ROOT / "data" / "derived"
OUT = ROOT / "mockups" / "shared-data"
OUT.mkdir(parents=True, exist_ok=True)
YEARS = ["2003", "2008", "2014", "2019", "2025"]


def rnd(obj, nd=5):
    if isinstance(obj, (list, tuple)):
        if obj and isinstance(obj[0], (int, float)):
            return [round(obj[0], nd), round(obj[1], nd)]
        return [rnd(o, nd) for o in obj]
    return obj


def write(gdf, path, props):
    feats = []
    for _, r in gdf.iterrows():
        if r.geometry is None or r.geometry.is_empty:
            continue
        g = mapping(r.geometry)
        feats.append({"type": "Feature", "properties": {k: r[k] for k in props},
                      "geometry": {"type": g["type"], "coordinates": rnd(g["coordinates"])}})
    path.write_text(json.dumps({"type": "FeatureCollection", "features": feats}, separators=(",", ":")))
    print(path.name, len(feats), f"{path.stat().st_size/1e6:.2f} MB")


def drop_small(geom, min_m2):
    if geom.geom_type == "MultiPolygon":
        parts = [p for p in geom.geoms if p.area >= min_m2]
        return gpd.GeoSeries(parts).union_all() if parts else None
    return geom if geom.area >= min_m2 else None


for y in YEARS:
    g = gpd.read_file(SRC / f"landuse_{y}_grouped.geojson").to_crs(3414)
    g["geometry"] = g.geometry.simplify(30).buffer(0).apply(lambda x: drop_small(x, 20000))
    g = g[g.geometry.notna()]
    g["area_ha"] = (g.geometry.area / 1e4).round(0)
    write(g.to_crs(4326), OUT / f"landuse_{y}.json", ["group", "area_ha"])

    f = gpd.read_file(SRC / f"footprint_{y}.geojson").to_crs(3414)
    f["geometry"] = f.geometry.simplify(20).apply(lambda x: drop_small(x, 5000))
    write(f.to_crs(4326), OUT / f"footprint_{y}.json", ["edition", "area_ha"])

for a, b, min_ha in [("2003", "2008", 5), ("2008", "2014", 5), ("2014", "2019", 5),
                     ("2019", "2025", 3), ("2003", "2025", 5)]:
    c = gpd.read_file(SRC / f"change_{a}_{b}.geojson")
    c = c[c.area_ha >= min_ha].to_crs(3414)
    c["geometry"] = c.geometry.simplify(15)
    write(c.to_crs(4326), OUT / f"change_{a}_{b}.json", ["from_group", "to_group", "change_type", "area_ha"])

shutil.copy(ROOT / "data" / "sites_inventory.geojson", OUT / "sites.json")
shutil.copy(ROOT / "data" / "land_area_timeseries.csv", OUT / "land_area.csv")
shutil.copy(SRC / "area_by_group.csv", OUT / "area_by_group.csv")
for a, b in [("2003", "2025"), ("2019", "2025")]:
    shutil.copy(SRC / f"transition_{a}_{b}.csv", OUT / f"transition_{a}_{b}.csv")
print("done")
