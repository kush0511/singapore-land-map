"""Prepare layers for the 3D render page.

Writes to mockups/render3d/layers/:
  biomes.png + biomes.json        WorldCover 2021 coloured as biomes (water transparent) and its lon/lat corners
  buildings.geojson               Overture footprints with render height (m); small sheds dropped, simplified
  future.geojson                  traced future reclamation shapes
  then_mask.geojson               land zoned in MP2025 but not in MP2003 (painted as sea in the 'then' scene)
  movers.geojson                  footprints of the relocating uses (origin / destination)
Usage: uv run --python 3.12 --with rasterio --with geopandas --with pyogrio --with pillow scripts/prep_3d_layers.py <root> [biomes|buildings|vectors|all]
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1])
WHAT = sys.argv[2] if len(sys.argv) > 2 else "all"
OUT = ROOT / "mockups" / "render3d" / "layers"
OUT.mkdir(parents=True, exist_ok=True)

BIOME = {  # WorldCover class -> RGBA
    10: (63, 125, 78, 255),     # tree cover (forest)
    20: (143, 174, 107, 255),   # shrubland
    30: (185, 204, 134, 255),   # grassland
    40: (217, 207, 138, 255),   # cropland
    50: (216, 212, 204, 255),   # built-up
    60: (227, 213, 184, 255),   # bare / sparse (fresh reclaimed sand)
    80: (0, 0, 0, 0),           # water -> transparent, sea shows through
    90: (127, 181, 154, 255),   # herbaceous wetland
    95: (46, 107, 94, 255),     # mangroves
}


def biomes():
    import rasterio
    from PIL import Image
    import geopandas as gpd
    from rasterio.features import geometry_mask
    with rasterio.open(ROOT / "data" / "worldcover" / "worldcover_2021_sg.tif") as src:
        a = src.read(1)
        b = src.bounds
        sg = sg_outline(gpd)
        outside = geometry_mask([sg.__geo_interface__], out_shape=a.shape, transform=src.transform)
    a = np.where(outside, 0, a)   # drop Johor, Batam and Bintan
    rgba = np.zeros(a.shape + (4,), dtype=np.uint8)
    for k, v in BIOME.items():
        rgba[a == k] = v
    Image.fromarray(rgba, "RGBA").save(OUT / "biomes.png", optimize=True)
    corners = [[b.left, b.top], [b.right, b.top], [b.right, b.bottom], [b.left, b.bottom]]
    (OUT / "biomes.json").write_text(json.dumps({"coordinates": corners}))
    counts = {k: int((a == k).sum()) for k in BIOME}
    print("biomes.png", a.shape, {k: round(v * 1e-4, 0) for k, v in counts.items()}, "km2 per class")


def sg_outline(gpd):
    """Singapore's zoned extent (MP2025 footprint) padded 80 m, in lon/lat."""
    f = gpd.read_file(ROOT / "mockups" / "shared-data" / "footprint_2025.json").to_crs(3414)
    return f.geometry.buffer(80).to_crs(4326).iloc[0]


def buildings():
    import geopandas as gpd
    g = gpd.read_parquet(ROOT / "data" / "overture" / "buildings_sg.parquet")
    g = g.set_crs(4326, allow_override=True)
    g = g[g.geometry.representative_point().within(sg_outline(gpd))].to_crs(3414)
    g["area"] = g.geometry.area
    g = g[g["area"] >= 100].copy()
    h = g["height"].astype(float)
    h = h.fillna(g["num_floors"].astype(float) * 3.2)
    g["h"] = h.fillna(7.0).clip(3, 320).round(1)
    g["geometry"] = g.geometry.simplify(1.5)
    g = g[~g.geometry.is_empty][["h", "geometry"]].to_crs(4326)
    g.to_file(OUT / "buildings.geojson", driver="GeoJSON", engine="pyogrio",
              layer_options={"COORDINATE_PRECISION": 6})
    print("buildings", len(g), "with tall (>60 m):", int((g.h > 60).sum()),
          f"{(OUT / 'buildings.geojson').stat().st_size / 1e6:.0f} MB")


def vectors():
    import geopandas as gpd
    import pandas as pd
    kit = ROOT / "mockups" / "design-kit"
    sd = ROOT / "mockups" / "shared-data"
    fut = gpd.read_file(kit / "future_shapes.geojson")
    fut.to_file(OUT / "future.geojson", driver="GeoJSON", engine="pyogrio")
    f03 = gpd.read_file(sd / "footprint_2003.json").to_crs(3414).geometry.iloc[0]
    f25 = gpd.read_file(sd / "footprint_2025.json").to_crs(3414).geometry.iloc[0]
    added = f25.difference(f03.buffer(20)).buffer(-20).buffer(20)
    gpd.GeoDataFrame(geometry=[added], crs=3414).to_crs(4326).to_file(OUT / "then_mask.geojson", driver="GeoJSON")
    # movers: pick MP polygons / change patches by location
    lu25 = gpd.read_file(sd / "landuse_2025.json").explode(index_parts=False)
    ch = gpd.read_file(sd / "change_2019_2025.json")
    pick = []

    def near(gdf, lon, lat, cond, role, label, km=2.5):
        from shapely.geometry import Point
        p = gpd.GeoSeries([Point(lon, lat)], crs=4326).to_crs(3414).iloc[0]
        sub = gdf[cond(gdf)].to_crs(3414)
        sub = sub[sub.geometry.distance(p) < km * 1000].copy()
        sub["role"], sub["label"] = role, label
        pick.append(sub[["role", "label", "geometry"]].to_crs(4326))

    port = lambda d: d["group"] == "Port & airport"
    near(lu25, 103.835, 1.266, port, "origin", "City port terminals", 3.0)
    near(lu25, 103.62, 1.25, port, "destination", "Tuas mega port", 4.0)
    near(ch, 103.911, 1.358, lambda d: d["to_group"].str.startswith("Reserve") & d["from_group"].str.startswith("Defence"),
         "origin", "Paya Lebar Air Base", 3.0)
    near(ch, 103.7648, 1.4224, lambda d: d["to_group"] == "Residential", "origin", "Kranji racecourse", 1.5)
    m = pd.concat(pick, ignore_index=True)
    m.to_file(OUT / "movers.geojson", driver="GeoJSON")
    print("future", len(fut), "movers", m.groupby("label").size().to_dict())


if WHAT in ("biomes", "all"):
    biomes()
if WHAT in ("vectors", "all"):
    vectors()
if WHAT in ("buildings", "all"):
    buildings()
