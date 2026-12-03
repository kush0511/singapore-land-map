"""Lookup into data/osm/buildings_sg.parquet (EPSG:3414) for the kit and the scene builder."""
from __future__ import annotations

import math
from pathlib import Path

import geopandas as gpd
import numpy as np
from shapely.strtree import STRtree

ROOT = Path(__file__).resolve().parents[3]
PATH = ROOT / "data" / "osm" / "buildings_sg.parquet"

# OSM building:material / colour words -> kit materials
MAT_WORDS = {"glass": "glass", "mirror": "glass", "steel": "metal", "metal": "metal", "concrete": "concrete",
             "brick": "brick", "stone": "stone", "plaster": "stone", "wood": "deck", "timber": "deck",
             "tiles": "terracotta", "roof_tiles": "terracotta", "grass": "green_roof", "plants": "green_roof"}
COLOUR_WORDS = {"white": "#F4F2EC", "grey": "#AEB4BA", "gray": "#AEB4BA", "silver": "#C4CBD3", "blue": "#7FAEDB",
                "lightblue": "#A9CFEA", "darkblue": "#4F78A8", "red": "#C9554A", "brown": "#A0715A",
                "beige": "#E8D7B0", "yellow": "#F0D27A", "orange": "#E99A4A", "green": "#7CC266", "black": "#3B4552",
                "cream": "#F3E6C4", "pink": "#EFB0B8", "maroon": "#8C3A3A", "gold": "#DDAF3E"}


def colour_mat(c):
    if not isinstance(c, str) or not c:
        return None
    c = c.strip().lower()
    if c.startswith("#") and len(c) in (4, 7):
        if len(c) == 4:
            c = "#" + "".join(ch * 2 for ch in c[1:])
        return c.upper()
    return COLOUR_WORDS.get(c.replace(" ", "").replace("_", ""))


def resolve_height(r):
    """(min_h, h_total, roof_h) for an OSM row (dict). h_total may be nan if nothing is tagged."""
    h = r.get("height")
    lv = r.get("levels")
    rl = r.get("roof_levels")
    if not _ok(h) and _ok(lv):
        h = lv * 3.2 + (rl * 2.5 if _ok(rl) else 0.0)
    mh = r.get("min_height")
    if not _ok(mh):
        ml = r.get("min_level")
        mh = ml * 3.2 if _ok(ml) else 0.0
    rh = r.get("roof_height")
    if not _ok(rh):
        rh = (rl * 2.5) if _ok(rl) else 0.0
    shape = _str(r.get("roof_shape")) or "flat"      # NaN (untagged) is flat, never pitched
    if shape != "flat" and rh == 0.0 and _ok(h):
        rh = min(6.0, 0.25 * max(h - mh, 0.0)) if shape not in ("dome", "onion") else min(12.0, 0.4 * (h - mh))
    return float(mh), (float(h) if _ok(h) else math.nan), float(rh)


def _ok(v):
    return v is not None and not (isinstance(v, float) and math.isnan(v))


def _str(v):
    """a real tag string, or None for None / NaN / '' / 'nan' (pandas fills missing tags with NaN, which is truthy)"""
    return v if isinstance(v, str) and v.strip() and v.strip().lower() != "nan" else None


STR_TAGS = ("roof_shape", "colour", "roof_colour", "material", "roof_material", "building", "name")


class OSM:
    _inst = None

    @classmethod
    def get(cls):
        if cls._inst is None:
            cls._inst = cls(PATH)
        return cls._inst

    def __init__(self, path=PATH):
        self.df = gpd.read_parquet(path)
        self.df["id"] = self.df["id"].astype(str)
        self.by_id = {k: i for i, k in enumerate(self.df["id"])}
        self.tree = STRtree(self.df.geometry.values)

    def geometry(self, ref):
        ref = str(ref)
        if ref.startswith("way/"):
            ref = "w" + ref[4:]
        if ref.startswith("relation/"):
            ref = "r" + ref[9:]
        if ref.isdigit():
            ref = "w" + ref
        i = self.by_id.get(ref)
        return None if i is None else self.df.geometry.values[i]

    def row(self, ref):
        i = self.by_id.get(str(ref))
        return None if i is None else self.df.iloc[i].to_dict()

    def query(self, area, parts=False, within=False):
        idx = self.tree.query(area, predicate="intersects")
        out = []
        for i in idx:
            r = self.df.iloc[int(i)].to_dict()
            if within:
                rp = r["geometry"].representative_point()
                if not area.contains(rp):
                    continue
            if not parts and r["kind"] == "part":
                continue
            for t in STR_TAGS:
                if t in r:
                    r[t] = _str(r[t])
            mh, h, rh = resolve_height(r)
            r["min_h"], r["h"], r["roof_h"] = mh, (h if not math.isnan(h) else None), rh
            m = MAT_WORDS.get(str(r.get("material") or "").lower()) or colour_mat(r.get("colour"))
            r["mat"] = m
            out.append(r)
        return out


class Named:
    """non-building OSM features (paths, bridges, park outlines, nodes) saved by osm_fetch.py --named
    into data/osm/raw/named/*.json; looked up by way/node id or by name"""
    _inst = None

    @classmethod
    def get(cls):
        if cls._inst is None:
            cls._inst = cls()
        return cls._inst

    def __init__(self):
        import json
        from pyproj import Transformer
        T = Transformer.from_crs(4326, 3414, always_xy=True)
        ways, nodes, self.tags = {}, {}, {}
        for f in sorted((ROOT / "data" / "osm" / "raw" / "named").glob("*.json")):
            for e in json.loads(f.read_text()).get("elements", []):
                key = e["type"][0] + str(e["id"])
                self.tags[key] = e.get("tags", {})
                if e["type"] == "way" and e.get("geometry"):
                    xy = np.array([T.transform(p["lon"], p["lat"]) for p in e["geometry"] if p])
                    ways[key] = xy
                elif e["type"] == "node":
                    nodes[key] = np.array(T.transform(e["lon"], e["lat"]))

        # island-wide named / structural features from the PBF (pipeline/osm_process.py -> data/osm/named_sg.parquet)
        self._sg = None
        pq = ROOT / "data" / "osm" / "named_sg.parquet"
        if pq.exists():
            import geopandas as gpd
            self._sg = gpd.read_parquet(pq)
            self._sg_idx = {k: i for i, k in enumerate(self._sg["key"])}
        self.ways = _Lazy(self, "w")
        self.nodes = _Lazy(self, "n")
        self.rels = _Lazy(self, "r")
        self.ways.update(ways)
        self.nodes.update(nodes)

    def geometry(self, key):
        """shapely geometry (EPSG:3414) of a named-table feature, or None"""
        if self._sg is not None and key in self._sg_idx:
            return self._sg.geometry.values[self._sg_idx[key]]
        return None

    def find(self, name, kind=None):
        """keys of OSM features whose name contains `name` (case-insensitive); kind filters e.g. 'footway', 'bridge'"""
        out = [k for k, t in self.tags.items() if name.lower() in str(t.get("name", "")).lower()]
        if self._sg is not None:
            m = self._sg["name"].fillna("").str.lower().str.contains(name.lower(), regex=False)
            if kind:
                m &= (self._sg["kind"] == kind) | (self._sg["bridge"].notna() if kind == "bridge" else False)
            out += [k for k in self._sg.loc[m, "key"] if k not in out]
        return out


class _Lazy(dict):
    """dict of key -> coordinates (ways: (n,2) array of the line / outer ring, nodes: (2,) array) backed by the
    Overpass 'named' files (eager) and named_sg.parquet (looked up on demand)"""

    def __init__(self, owner, prefix):
        super().__init__()
        self.owner, self.prefix = owner, prefix

    def _sg(self, key):
        g = self.owner.geometry(key) if str(key).startswith(self.prefix) else None
        if g is None:
            return None
        if g.geom_type == "Point":
            return np.array([g.x, g.y])
        if g.geom_type in ("Polygon", "MultiPolygon"):
            g = g if g.geom_type == "Polygon" else max(g.geoms, key=lambda q: q.area)
            return np.asarray(g.exterior.coords)[:, :2]
        if g.geom_type == "MultiLineString":
            g = max(g.geoms, key=lambda q: q.length)
        return np.asarray(g.coords)[:, :2]

    def __contains__(self, key):
        return dict.__contains__(self, key) or self._sg(key) is not None

    def __getitem__(self, key):
        if dict.__contains__(self, key):
            return dict.__getitem__(self, key)
        v = self._sg(key)
        if v is None:
            raise KeyError(key)
        return v
