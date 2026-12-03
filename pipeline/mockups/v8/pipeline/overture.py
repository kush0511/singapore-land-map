"""Overture buildings (data/overture/buildings_sg.parquet): footprints + height/num_floors for the whole island.
Used to fill areas where the OSM fetch (data/osm/buildings_sg.parquet) has no coverage, and for building cover."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import shapely

V8 = Path(__file__).resolve().parents[1]
ROOT = V8.parents[1]
CACHE = V8 / "build" / "cache" / "overture_3414.npz"
_DB = None


class Overture:
    def __init__(self):
        import geopandas as gpd
        cache = CACHE.with_suffix(".parquet")
        if cache.exists():
            g = gpd.read_parquet(cache)
        else:
            g = gpd.read_parquet(ROOT / "data" / "overture" / "buildings_sg.parquet",
                                 columns=["height", "num_floors", "geometry"])
            g = g[g.geometry.notna()].to_crs(3414)
            h = g["height"].to_numpy(float)
            fl = g["num_floors"].to_numpy(float)
            g["h"] = np.where(np.isnan(h) & ~np.isnan(fl), fl * 3.2, h).astype(np.float32)
            bad = ~g.geometry.is_valid
            g.loc[bad, "geometry"] = g.geometry[bad].buffer(0)
            g = g[["h", "geometry"]].reset_index(drop=True)
            cache.parent.mkdir(parents=True, exist_ok=True)
            g.to_parquet(cache)
        self.geoms = g.geometry.values
        self.h = g["h"].to_numpy(np.float32)
        self.tree = shapely.STRtree(self.geoms)
        self.area = shapely.area(self.geoms)

    @classmethod
    def get(cls):
        global _DB
        if _DB is None:
            _DB = cls()
        return _DB

    def query(self, area):
        return self.tree.query(area, predicate="intersects")
