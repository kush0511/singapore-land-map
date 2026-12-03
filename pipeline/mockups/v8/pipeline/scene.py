"""Assemble one view into a Blender scene package: <out>/scene.npz + ground.png + job.json + anchors.

Everything goes into ONE mesh (per-face colour / pattern / outline id / ink flag), so Blender renders the
island slab, zoning ground, water, buildings, trees and landmarks with one camera, one sun, one cel shader
and one ink pass.

Inputs that may change per era:
  land mask   data/coastline/land_<year>.geojson if present (another agent rebuilds historic coastlines),
              else the v6/v7 land (2025 = mockups/v6/cache/geo.pkl 'today', earlier = mockups/v7/cache/era.pkl)
  zoning      MP edition <= year (v6/v7 caches built from data/derived/landuse_<Y>_grouped.geojson)
  buildings   data/osm/buildings_sg.parquet (pipeline/osm_process.py)
  items       data/catalog/items.csv + mockups/v8/landmarks/*.py
"""
from __future__ import annotations

import json
import math
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import shapely
from PIL import Image
from scipy import ndimage
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

V8 = Path(__file__).resolve().parents[1]
ROOT = V8.parents[1]
sys.path.insert(0, str(V8))

from kit import TO3414, palette as PAL  # noqa: E402
from kit.mesh import Part, merge, triangulate  # noqa: E402
from kit.osmdb import OSM, resolve_height  # noqa: E402
from pipeline.catalog import AREA_CATS, _brief_dims, build_item, is_plan, load_items, visible  # noqa: E402

CODES = ['none', 'res', 'com', 'ind', 'port', 'airport', 'civic', 'def', 'reserve', 'road', 'util', 'park', 'sports',
         'farm', 'cemetery', 'water']
CI = {k: i for i, k in enumerate(CODES)}
_GEO = None


def lin(hexc):
    """sRGB hex -> linear rgb (Blender attribute colours are linear)"""
    c = np.array(PAL.rgb(hexc) if isinstance(hexc, str) else hexc, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def geo():
    global _GEO
    if _GEO is None:
        _GEO = pickle.load(open(ROOT / "mockups" / "v6" / "cache" / "geo.pkl", "rb"))
    return _GEO


def _dated(stem, year):
    """newest data/coastline/<stem>_YYYY.geojson with YYYY <= year (the QA gate resolves --land the same way)"""
    import glob
    import re
    Y = 2025 if year == "far" else int(year)
    c = []
    for f in glob.glob(str(ROOT / "data" / "coastline" / f"{stem}_*.geojson")):
        m = re.search(rf"{stem}_(\d{{4}})\.geojson$", f)
        if m and int(m.group(1)) <= Y:
            c.append((int(m.group(1)), Path(f)))
    return max(c)[1] if c else None


def _read3414(path):
    import geopandas as gpd
    g = gpd.read_file(path).to_crs(3414)
    return shapely.make_valid(unary_union(list(g.geometry))).buffer(0)


SOUTH_REF = V8 / "qa" / "ref" / "osm_land_2026.geojson"     # read only (QA agent's reference)
_FUTURE = {}     # year -> future reclamation added by land_for (drawn as white blueprint ground)


def land_for(year):
    """era land mask (input data, rebuilt by another agent): data/coastline/land_YYYY.geojson, newest <= year.
    Small offshore islands missing from the mask (Kusu, Lazarus...) are added from the OSM 2026 reference.
    -> (land polygon EPSG:3414, source string)"""
    p = _dated("land", year)
    if p is None:
        raise FileNotFoundError("data/coastline/land_YYYY.geojson missing for this year")
    land = _read3414(p)
    src = str(p.relative_to(ROOT))
    if SOUTH_REF.exists():
        ref = _read3414(SOUTH_REF)
        add = [q for q in getattr(ref, "geoms", [ref])
               if q.area > 3000 and not q.intersects(land.buffer(150))]
        if add:
            land = unary_union([land, *add]).buffer(0)
            src += f" + {len(add)} islets from qa/ref/osm_land_2026.geojson"
    fut = future_land(year, land)
    _FUTURE[str(year)] = fut
    if fut is not None and not fut.is_empty:
        land = unary_union([land, fut]).buffer(0)
        src += f" + future shapes ({fut.area / 1e4:.0f} ha not yet land in the mask)"
    return land, src


FUTURE_SHAPES = ROOT / "mockups" / "design-kit" / "future_shapes.geojson"
SLA_MAP = ROOT / "data" / "coastline" / "raw" / "sla" / "national_map_polygon.geojson"
PLINTH = "#F2E9D3"        # cream plinth under island-scale must-show landmarks
JOHOR_COL, JOHOR_SIDE = "#C0D1B5", "#C9C1B2"   # pale muted green-grey ghost ('neighbouring land', no zoning)
JOHOR_DEPTH = 4000.0      # metres from Singapore's coast: Johor is drawn up to here, fading to nothing
JOHOR_FADE0 = 900.0       # full ghost strength up to this distance (the strait shore)
JOHOR_ALPHA = 0.72        # strongest mix of the ghost colour over the sea
JOHOR_BIDS = tuple(range(20, 30))   # one outline id per fade band (no ink: ink class 2)     # muted neutral land: 'not Singapore', no zoning, no buildings
_JOHOR = None


def johor_for(land):
    """SLA's Johor (Malaysia) outline, minus anything within 60 m of the Singapore land mask (the coastline agent
    split the strait at mid-channel with the same outline). Drawn as a plain, lower, muted shore so the Causeway,
    RTS Link and Second Link land somewhere. Never counted as Singapore land (QA reads the land files)."""
    global _JOHOR
    if _JOHOR is None:
        if not SLA_MAP.exists():
            _JOHOR = Polygon()
        else:
            import geopandas as gpd
            g = gpd.read_file(SLA_MAP).to_crs(3414)
            _JOHOR = shapely.force_2d(unary_union(list(g.geometry[g["NAME"].astype(str).str.contains("JOHOR")].buffer(0))))
    if _JOHOR.is_empty:
        return _JOHOR
    # a shoreline strip only (JOHOR_DEPTH from Singapore's coast): enough for the links to land
    strip = land.buffer(JOHOR_DEPTH, quad_segs=4).simplify(200)
    return _JOHOR.intersection(strip).difference(land.buffer(60)).buffer(0)


def future_land(year, land):
    """future reclamation for views after 2025 ('far' = all of it): drawn ONLY as (future shape - current land mask),
    so land that already exists (1,499 of TK_SOUTH's 2,499 ha in 2025; TK_POLDER complete) is not drawn twice.
    A shape counts from the first year in its year_label ('2027-' -> 2027; a decade '2030s-2050s' -> 2035)."""
    import re
    if year != "far" and int(year) <= 2025:
        return None
    if not FUTURE_SHAPES.exists():
        return None
    import geopandas as gpd
    g = gpd.read_file(FUTURE_SHAPES).to_crs(3414)
    keep = []
    names = g.get("name", [""] * len(g))
    for lab, nm, geom in zip(g.get("year_label", [None] * len(g)), names, g.geometry):
        if "(water)" in str(nm):
            continue              # Long Island's new reservoir: a hole in the new land -> drawn as inland water
        m = re.search(r"(\d{4})(s?)", str(lab or ""))
        y0 = int(m.group(1)) if m else 2040
        if m and m.group(2) == "s":
            y0 += 5               # '2030s-2050s': not before the mid-2030s, so not in the 2030 view
        if year == "far" or y0 <= int(year):
            keep.append(geom.buffer(0))
    if not keep:
        return None
    return unary_union(keep).difference(land).buffer(0)


def inland_water_for(year, land, zones):
    """reservoirs, Kallang Basin, Marina Reservoir (from 2008: the land mask fills it), rivers, polder ponds:
    water ON land - drawn as a recessed pool with banks, never as sea with cliffs.
    = (MP 'water' zones + data/coastline/enclosed_water_YYYY + holes of the land mask) inside the land outline"""
    parts = []
    iw = _dated("inland_water", year)
    filled = unary_union([Polygon(q.exterior) for q in getattr(land, "geoms", [land])])
    if iw is not None:
        # coastline agent's layer: reservoirs, estuarine reservoirs, lagoons, polder ponds, wide rivers (>= 1 ha),
        # already counted as land in land_YYYY -> use it as is (+ holes of the mask)
        w = unary_union([_read3414(iw), filled.difference(land)]).intersection(filled).buffer(0)
        return w, filled
    if "water" in zones:
        parts.append(zones["water"])
    p = _dated("enclosed_water", year)
    if p is not None:
        parts.append(_read3414(p))
    holes = filled.difference(land)
    parts.append(holes)
    Y = 2055 if year == "far" else int(year)
    if Y >= 2008 and SOUTH_REF.exists() and "water" in zones:
        # reservoir arms the satellite mask leaves open (Marina Channel / Kallang Basin behind the 2008 barrage):
        # inside the OSM coastline (which closes at the barrages) and zoned water -> inland water, not sea
        ref = _read3414(SOUTH_REF)
        extra = ref.difference(filled).intersection(zones["water"].buffer(40)).buffer(0)
        extra = [q for q in getattr(extra, "geoms", [extra]) if q.geom_type == "Polygon" and q.area > 1e4
                 and q.buffer(30).intersects(filled)]
        if extra:
            filled = unary_union([filled, *extra]).buffer(0)
            parts.extend(extra)
    w = unary_union(parts).intersection(filled).buffer(0)
    return w, filled


# known MP zoning errors (QA R3): MP marks these RESERVE/RESIDENTIAL; draw what is there. (lon, lat, class, until)
ZONE_FIX = [(103.91279, 1.35892, "airport", None, "Paya Lebar Air Base"),
            (103.7627, 1.4226, "sports", 2030, "Kranji Racecourse (closed 2024, track still there)"),
            (103.8443, 1.2682, "port", 2028, "Tanjong Pagar / Keppel terminals"),
            (103.8320, 1.4630, "port", 2030, "Sembawang Shipyard")]


def zones_for(year):
    if year == "far" or year >= 2025:
        z = dict(geo()["z25"])
    else:
        era = pickle.load(open(ROOT / "mockups" / "v7" / "cache" / "era.pkl", "rb"))
        y = max(k for k in era["zones"] if k <= year)
        z = dict(era["zones"][y])
    Y = 2055 if year == "far" else year
    for lon, lat, cls, until, _ in ZONE_FIX:
        if until is not None and Y >= until:
            continue
        P = Point(*TO3414.transform(lon, lat))
        for k, g in list(z.items()):
            if k == cls or g is None or g.is_empty:
                continue
            hit = [q for q in getattr(g, "geoms", [g]) if q.contains(P)]
            if hit and k in ("reserve", "res", "none", "util", "def", "com", "ind", "park"):
                z[k] = g.difference(hit[0])
                z[cls] = unary_union([z.get(cls, Polygon()), hit[0]])
    return z


def hatch_reserve(zones, key):
    """QA R3: hatch RESERVE only where Overture building cover < 8 % (Marina South etc. are built)"""
    cache = V8 / "build" / "cache" / f"reserve_hatch_{key}.pkl"
    if cache.exists():
        return pickle.load(open(cache, "rb"))
    from pipeline.overture import Overture
    ov = Overture.get()
    keep = []
    for q in getattr(zones.get("reserve", Polygon()), "geoms", [zones.get("reserve", Polygon())]):
        if q.is_empty or q.area < 1:
            continue
        idx = ov.query(q)
        cover = float(shapely.area(shapely.intersection(ov.geoms[idx], q)).sum()) / q.area if len(idx) else 0.0
        if cover < 0.08:
            keep.append(q)
    out = unary_union(keep) if keep else Polygon()
    cache.parent.mkdir(parents=True, exist_ok=True)
    pickle.dump(out, open(cache, "wb"))
    return out


# ---------------------------------------------------------------------------------------------- camera
class Cam:
    """orthographic camera looking along azimuth `azim` (0 = north) at elevation `elev`"""

    def __init__(self, v, w=None, h=None):
        self.v = v
        self.w, self.h = w or v.get("w", 2400), h or v.get("h", 1350)
        self.cx, self.cy = TO3414.transform(v["lon"], v["lat"])
        self.Wm = float(v["width_m"])
        self.Hm = self.Wm * self.h / self.w
        self.mpp = self.Wm / self.w
        e = math.radians(v["elev"])
        self.se, self.ce = math.sin(e), math.cos(e)
        self.zx = float(v["zx"])
        self.T = float(v.get("slab_m", 20.0))           # land top (blender z)
        self.azim = float(v.get("azim", 0.0))

    def to_blender_z(self, z_model):
        return self.T + self.zx * np.asarray(z_model, float)

    def project(self, X, Y, Zb):
        """world X/Y (3414) + blender z -> (u, v) in [0,1] from the top-left of the frame"""
        a = math.radians(self.azim)
        dx, dy = np.asarray(X, float) - self.cx, np.asarray(Y, float) - self.cy
        r = dx * math.cos(a) - dy * math.sin(a)
        f = dx * math.sin(a) + dy * math.cos(a)
        sv = f * self.se + (np.asarray(Zb, float) - self.T) * self.ce
        return r / self.Wm + 0.5, 0.5 - sv / self.Hm

    def to_world(self, r, f):
        """camera-aligned ground offsets (r = right, f = forward, metres) -> world X, Y"""
        a = math.radians(self.azim)
        r, f = np.asarray(r, float), np.asarray(f, float)
        return self.cx + r * math.cos(a) + f * math.sin(a), self.cy - r * math.sin(a) + f * math.cos(a)

    def ground_bbox(self, pad=0.0, ztop=350.0):
        """ground polygon seen by the frame (rotated with the camera azimuth), padded; tall things standing just in
        front of the frame bottom are included"""
        hw = self.Wm / 2 + pad
        near = (self.Hm / 2) / self.se + pad + self.zx * ztop * self.ce / self.se
        far = (self.Hm / 2) / self.se + pad
        X, Y = self.to_world([-hw, hw, hw, -hw], [-near, -near, far, far])
        return Polygon(np.c_[X, Y])

    def oval(self, a_m, b_m, dy_m=0.0, n=180):
        t = np.linspace(0, 2 * math.pi, n, endpoint=False)
        X, Y = self.to_world(a_m * np.cos(t), dy_m + b_m * np.sin(t))
        return Polygon(np.c_[X, Y])


# ---------------------------------------------------------------------------------------------- mesh pack
class Pack:
    """accumulates faces with per-face attributes into flat arrays"""

    def __init__(self):
        self.V, self.F, self.col, self.pat, self.bid, self.ink, self.sm = [], [], [], [], [], [], []
        self.nv = 0
        self.next_id = 1000

    def new_id(self):
        self.next_id += 1
        return self.next_id

    def add(self, V, F, col, pat=0, bid=0, ink=0, smooth=False):
        V = np.asarray(V, np.float64)
        F = np.asarray(F, np.int64)
        if not len(F):
            return
        n = len(F)
        self.V.append(V)
        self.F.append(F + self.nv)
        self.nv += len(V)
        col = np.asarray(col, np.float32)
        self.col.append(np.broadcast_to(col, (n, 3)) if col.ndim == 1 else col)
        for lst, val, dt in ((self.pat, pat, np.uint8), (self.bid, bid, np.int32), (self.ink, ink, np.uint8),
                             (self.sm, smooth, bool)):
            a = np.asarray(val, dt)
            lst.append(np.broadcast_to(a, (n,)) if a.ndim == 0 else a)

    def add_part(self, p: Part, cam, origin, bid, ink=0, zmap=True):
        """a kit Part in world X/Y + model z -> blender coords"""
        V = p.V.copy()
        V[:, 0] -= origin[0]
        V[:, 1] -= origin[1]
        if zmap:
            V[:, 2] = cam.to_blender_z(V[:, 2])
        mats = p.fm
        uniq = {m: PAL.material(m) for m in set(mats.tolist())}
        col = np.array([lin(uniq[m][0]) for m in mats], np.float32)
        pat = np.array([uniq[m][1] for m in mats], np.uint8)
        inkv = np.array([PAL.INK_CLASS.get(m, ink) if isinstance(m, str) else ink for m in mats], np.uint8)
        self.add(V, p.F, col, pat, bid, inkv, p.sm)

    def save(self, path, **extra):
        np.savez(path, V=np.vstack(self.V).astype(np.float32), F=np.vstack(self.F).astype(np.int32),
                 col=np.vstack(self.col).astype(np.float32), pat=np.concatenate(self.pat).astype(np.uint8),
                 bid=np.concatenate(self.bid).astype(np.int32), ink=np.concatenate(self.ink).astype(np.uint8),
                 sm=np.concatenate(self.sm).astype(bool), **extra)
        return sum(len(f) for f in self.F)


# ---------------------------------------------------------------------------------------------- vector extrusion
def extrude_polys(polys, z0, z1):
    """many flat-roofed prisms at once. -> V (n,3), F (m,3), face->poly index, is_roof flag"""
    Vs, Fs, owner, roof = [], [], [], []
    off = 0
    for i, p in enumerate(polys):
        rings = [p.exterior, *p.interiors]
        for r in rings:
            a = np.asarray(r.coords)[:-1, :2]
            n = len(a)
            if n < 3:
                continue
            b = np.roll(a, -1, 0)
            V = np.stack([np.c_[a, np.full(n, z0[i])], np.c_[b, np.full(n, z0[i])], np.c_[b, np.full(n, z1[i])],
                          np.c_[a, np.full(n, z1[i])]], 1).reshape(-1, 3)
            k = np.arange(n) * 4
            F = np.r_[np.c_[k, k + 1, k + 2], np.c_[k, k + 2, k + 3]]
            Vs.append(V)
            Fs.append(F + off)
            off += len(V)
            owner.append(np.full(len(F), i))
            roof.append(np.zeros(len(F), bool))
        v2, f = triangulate(p)
        if len(f):
            Vs.append(np.c_[v2, np.full(len(v2), z1[i])])
            Fs.append(f + off)
            off += len(v2)
            owner.append(np.full(len(f), i))
            roof.append(np.ones(len(f), bool))
    if not Vs:
        return np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros(0, int), np.zeros(0, bool)
    return np.vstack(Vs), np.vstack(Fs), np.concatenate(owner), np.concatenate(roof)


def wall_bands(poly, zlo, zhi, split, pack, origin, bid, top_col, low_col):
    """slab sides in two bands (sand over earth), like the v6 board piece"""
    from kit.mesh import walls
    for z0, z1, c in ((zlo, split, low_col), (split, zhi, top_col)):
        w = walls(poly, z0, z1)
        V = w.V.copy()
        V[:, 0] -= origin[0]
        V[:, 1] -= origin[1]
        pack.add(V, w.F, lin(c), 0, bid)


def flat(poly, z, pack, origin, col, bid, pat=0):
    v2, f = triangulate(poly)
    if len(f):
        pack.add(np.c_[v2 - origin, np.full(len(v2), z)], f, lin(col) if isinstance(col, str) else col, pat, bid)


# ---------------------------------------------------------------------------------------------- ground texture
def ground_texture(zones, land, bounds, res, smooth_m, out_png, planned=None, hatch=None, water=None):
    """paint the URA zoning fields into an RGB texture covering bounds (minx, miny, maxx, maxy) at res m/texel"""
    from rasterio.features import rasterize
    from rasterio.transform import from_origin
    minx, miny, maxx, maxy = bounds
    W, H = int(math.ceil((maxx - minx) / res)), int(math.ceil((maxy - miny) / res))
    tr = from_origin(minx, maxy, res, res)
    order = ["water", "park", "sports", "farm", "cemetery", "util", "civic", "def", "reserve", "ind", "port", "airport",
             "com", "res", "road"]
    clipbox = box(*bounds)
    shapes = []
    zones = dict(zones)
    if water is not None:
        zones["water"] = water
    for k in order:
        if k in zones:
            g = zones[k].intersection(clipbox)
            if not g.is_empty:
                shapes.append((g, CI[k]))
    grid = rasterize(shapes, out_shape=(H, W), transform=tr, fill=0, dtype="uint8") if shapes else np.zeros((H, W), np.uint8)
    # generalise: per-class blur, argmax (rounds corners, removes slivers)
    if smooth_m > res:
        sig = smooth_m / res
        present = np.unique(grid)
        best = np.full(grid.shape, -1.0, np.float32)
        out = np.zeros_like(grid)
        for c in present:
            m = ndimage.gaussian_filter((grid == c).astype(np.float32), sig)
            if c == CI["road"]:
                m *= 0.8          # thin roads lose to fields when generalising
            upd = m > best
            out[upd] = c
            best[upd] = m[upd]
        grid = out
    lut = np.array([lin(PAL.GROUND[k]) for k in CODES], np.float32)
    img = lut[grid]
    # reserve land: white with diagonal hatch
    yy, xx = np.mgrid[0:H, 0:W]
    per = max(4, int(round(14 / max(res, 0.5) * (1 if res < 5 else 0.35)))) if res < 5 else 7
    hatch_pat = ((xx + yy) % per) < max(1, per // 5)
    hm = grid == CI["reserve"]
    if hatch is not None:
        hm &= rasterize([(hatch.intersection(clipbox), 1)], out_shape=(H, W), transform=tr, fill=0,
                        dtype="uint8").astype(bool) if not hatch.intersection(clipbox).is_empty else False
    img[hm & hatch_pat] = lin("#D9D3C4")
    # field edges: subtle darker line where the class changes
    edge = np.zeros_like(grid, bool)
    edge[:, 1:] |= grid[:, 1:] != grid[:, :-1]
    edge[1:, :] |= grid[1:, :] != grid[:-1, :]
    edge &= (grid != CI["road"])
    img[edge] *= 0.86
    # planned land (blueprint)
    if planned is not None and not planned.is_empty:
        pm = rasterize([(planned, 1)], out_shape=(H, W), transform=tr, fill=0, dtype="uint8").astype(bool)
        bp = np.broadcast_to(lin(PAL.BP_TOP), img.shape).copy()
        gp = max(3, int(120 / res))
        gridl = ((xx % gp) == 0) | ((yy % gp) == 0)
        bp[gridl] = lin(PAL.BP_GRID)
        img[pm] = bp[pm]
    srgb = np.where(img <= 0.0031308, img * 12.92, 1.055 * np.power(np.clip(img, 0, 1), 1 / 2.4) - 0.055)
    Image.fromarray((np.clip(srgb, 0, 1) * 255).astype(np.uint8)).save(out_png)
    return grid, tr


def zone_at(grid, tr, X, Y):
    inv = ~tr
    c, r = inv * (np.asarray(X), np.asarray(Y))
    r = np.clip(np.asarray(r).astype(int), 0, grid.shape[0] - 1)
    c = np.clip(np.asarray(c).astype(int), 0, grid.shape[1] - 1)
    return grid[r, c]


def generalise_island(polys, z0s, z1s, cols_r, cam, grid, gtr, cell_px=50.0, per_cell=3, min_cand=5):
    """island-scale city, v6-like: a few chunky slabs per estate, true height, zoning-coloured roof.
    Residential / commercial: in each ~50 px cell that holds at least `min_cand` blocks of 30 m+, the `per_cell`
    tallest blocks (>= 11 px apart) become slabs (>= 12.5 x 5 px) or point blocks (>= 7.5 px), turned to the real
    block's orientation, so an estate reads as a small slab cluster and sparse cells drop out (no confetti).
    Commercial towers of 120 m+ (the CBD) are kept densely (one per ~7 px) with glass walls: the CBD cluster.
    Industrial / port sheds keep their real oriented footprint when big (>= 0.9 ha, one per ~16 px).
    Low-rise is left to the zoning ground."""
    mpp = cam.mpp
    z1a = np.array(z1s)
    ar = np.array([q.area for q in polys])
    cx = np.array([q.centroid.x for q in polys])
    cy = np.array([q.centroid.y for q in polys])
    code = zone_at(grid, gtr, cx, cy)
    resid = np.isin(code, [CI["res"], CI["com"], CI["civic"], CI["none"]])
    tall = np.isin(code, [CI["com"], CI["civic"], CI["none"]]) & (z1a >= 120.0)
    keep = []
    # 1. towers: dense, tallest per small cell
    ti = np.where(tall)[0]
    if len(ti):
        c = 7.0 * mpp
        kx, ky = np.floor(cx[ti] / c), np.floor(cy[ti] / c)
        o = np.lexsort((-z1a[ti], ky, kx))
        k2 = np.c_[kx[o], ky[o]]
        first = np.r_[True, np.any(k2[1:] != k2[:-1], axis=1)]
        keep += list(ti[o][first])
    # 2. estates: per big cell, the tallest few blocks, only where the cell is an estate
    ri = np.where(resid & ~tall & (z1a >= 30.0))[0]
    if len(ri):
        c = cell_px * mpp
        kx, ky = np.floor(cx[ri] / c).astype(np.int64), np.floor(cy[ri] / c).astype(np.int64)
        groups = {}
        for j, key in enumerate(zip(kx.tolist(), ky.tolist())):
            groups.setdefault(key, []).append(ri[j])
        sep = 11.0 * mpp
        for key, mem in groups.items():
            if len(mem) < min_cand:
                continue
            mem = sorted(mem, key=lambda i: -(z1a[i] + ar[i] / 1e4))
            got = []
            for i in mem:
                if all(math.hypot(cx[i] - cx[j], cy[i] - cy[j]) >= sep for j in got):
                    got.append(i)
                    if len(got) >= per_cell:
                        break
            keep += got
    # 3. big sheds
    ii = np.where(~resid & (ar >= 9000.0))[0]
    if len(ii):
        c = 16.0 * mpp
        kx, ky = np.floor(cx[ii] / c), np.floor(cy[ii] / c)
        o = np.lexsort((-ar[ii], ky, kx))
        k2 = np.c_[kx[o], ky[o]]
        first = np.r_[True, np.any(k2[1:] != k2[:-1], axis=1)]
        keep += list(ii[o][first])
    out_p, out_z0, out_z1, cw, cr, pt, ik = [], [], [], [], [], [], []
    wall, glass = lin("#F7F3EA"), lin("#A9CBEA")
    for i in keep:
        mr = polys[i].minimum_rotated_rectangle
        c = np.asarray(mr.exterior.coords)[:4]
        e1, e2 = c[1] - c[0], c[2] - c[1]
        l1, l2 = np.linalg.norm(e1), np.linalg.norm(e2)
        if l1 < l2:
            e1, e2, l1, l2 = e2, e1, l2, l1
        u = e1 / max(l1, 1e-6)
        ang = math.degrees(math.atan2(u[1], u[0]))
        if tall[i]:
            L = max(l1, 4.6 * mpp)
            D = max(l2, 4.0 * mpp)
        elif resid[i]:
            if l1 / max(l2, 1e-6) > 1.6:
                L, D = max(l1, 12.5 * mpp), max(l2, 5.0 * mpp)
            else:
                L = D = max(l1, 7.5 * mpp)
        else:
            L, D = l1 + 1.2 * mpp, l2 + 1.2 * mpp
        q = shapely.affinity.rotate(box(-L / 2, -D / 2, L / 2, D / 2), ang, origin=(0, 0))
        q = shapely.affinity.translate(q, cx[i], cy[i])
        out_p.append(shapely.geometry.polygon.orient(q, 1.0))
        out_z0.append(0.0)
        out_z1.append(z1a[i])
        cw.append(glass if tall[i] else wall)
        cr.append(cols_r[i])
        pt.append(0)
        ik.append(3)      # soft ink: dense towers / small tokens must not merge into black (landmarks keep crisp ink)
    return out_p, out_z0, out_z1, cw, cr, pt, ik


UNBUILT = {"Agriculture", "Reserve site (use undetermined)", "Not zoned (sea / outside plan)", "Waterbody",
           "Parks & open space", "Cemetery"}
BUILT = {"Residential", "Commercial & mixed-use", "Industrial & business", "Institutional", "Port & airport",
         "Utility", "Sports & recreation (incl. golf)", "Defence (Special Use)"}


def era_exclusion(year, items):
    """where today's (2025) OSM / Overture buildings must NOT be drawn in an earlier year:
    (a) land the Master Plan of that year had as reserve / farm / park / water / sea that later became a built class
        (data/derived/change_<A>_<B>.geojson chained from the year to 2025) - new towns such as Punggol, Sengkang
        east and Tengah, Marina South, Bidadari;
    (b) the brief rectangle of every catalogue item that opens after the year (MBFC, MBS, Jewel ...).
    It is a proxy (a reserve site in the MP may already have held old buildings) and is recorded as such."""
    if year == "far" or int(year) >= 2025:
        return None
    import geopandas as gpd
    Y = int(year)
    eds = [2003, 2008, 2014, 2019, 2025]
    start = max(e for e in eds if e <= Y) if Y >= 2003 else 2003
    parts = []
    chain = [e for e in eds if e >= start]
    direct = ROOT / "data" / "derived" / f"change_{start}_2025.geojson"
    # the direct file and the edition-by-edition chain both count (land zoned built in 2008 but unbuilt in 2003
    # is only in the chain)
    files = ([direct] if direct.exists() else []) + [ROOT / "data" / "derived" / f"change_{a}_{b}.geojson"
                                                     for a, b in zip(chain[:-1], chain[1:])]
    for f in files:
        if not f.exists():
            continue
        g = gpd.read_file(f).to_crs(3414)
        m = g.from_group.isin(UNBUILT) & g.to_group.isin(BUILT)
        m |= (g.change_type == "new zoned land") & g.to_group.isin(BUILT)
        parts.extend(list(g.geometry[m].buffer(0)))
    for it in items:
        yf = it.get("year_from")
        if it.get("lon") is None or yf is None or yf <= Y:
            continue
        L, Wd, brg, _r, _t, mc = _brief_dims(it)
        # buildings and complexes only: lines (MRT), areas (parks, ports) and anything without a width or over
        # 1.2 km would wipe out whole districts
        if not L or not Wd or mc in ("line", "area", "bridge") or max(L, Wd) > 1200:
            continue
        X, Y0 = TO3414.transform(it["lon"], it["lat"])
        r = shapely.affinity.rotate(box(-(Wd or L) / 2, -L / 2, (Wd or L) / 2, L / 2), -brg, origin=(0, 0))
        parts.append(shapely.affinity.translate(r, X, Y0))
    return unary_union(parts).buffer(0) if parts else None


def must_show_ids(view_name):
    """ids from mockups/v8/qa/must_show.json (read only) whose key matches the view name, as the QA gate does"""
    p = V8 / "qa" / "must_show.json"
    if not p.exists():
        return set()
    js = json.loads(p.read_text())
    name = view_name.replace("v8_", "").replace("v7_", "")
    out = set()
    for k, spec in js.items():
        if k.startswith("_") or k not in name:
            continue
        out |= set(spec.get("all", []))
        for grp in spec.get("any", []):
            out |= set(grp)
    return out


def clip_part_convex(p, poly):
    """clip a kit Part (world X/Y) to a convex polygon (the oval board): faces fully inside are kept, faces fully
    outside dropped, straddling faces cut (Sutherland-Hodgman in plan, z interpolated). -> Part or None"""
    from kit.mesh import Part
    ring = np.asarray(shapely.geometry.polygon.orient(poly, 1.0).exterior.coords)[:-1, :2]
    V, F = p.V, p.F
    if not len(F):
        return None
    ins = shapely.contains_xy(poly, V[:, 0], V[:, 1])
    fin = ins[F].all(1)
    if fin.all():
        return p
    # half-planes of the CCW ring: inside where cross(edge, pt - a) >= 0
    A, B = ring, np.roll(ring, -1, 0)
    E = B - A

    def side(P):
        return E[:, 0][None, :] * (P[:, 1][:, None] - A[:, 1][None, :]) - E[:, 1][None, :] * (P[:, 0][:, None] - A[:, 0][None, :])
    sv = side(V[:, :2])                      # (nv, ne)
    out_all = (sv[F] < 0).all(1).any(1)      # all three verts outside one edge -> drop
    keepV, keepF, fm, sm = [V], [F[fin]], [p.fm[fin]], [p.sm[fin]]
    nv = len(V)
    for fi in np.where(~fin & ~out_all)[0]:
        poly_pts = [V[j] for j in F[fi]]
        for k in range(len(A)):
            if not poly_pts:
                break
            res = []
            for i in range(len(poly_pts)):
                P, Q = poly_pts[i], poly_pts[(i + 1) % len(poly_pts)]
                sp = E[k, 0] * (P[1] - A[k, 1]) - E[k, 1] * (P[0] - A[k, 0])
                sq = E[k, 0] * (Q[1] - A[k, 1]) - E[k, 1] * (Q[0] - A[k, 0])
                if sp >= 0:
                    res.append(P)
                if (sp >= 0) != (sq >= 0):
                    t = sp / (sp - sq)
                    res.append(P + t * (Q - P))
            poly_pts = res
        if len(poly_pts) < 3:
            continue
        pts = np.array(poly_pts)
        keepV.append(pts)
        n = len(pts)
        keepF.append(np.c_[np.full(n - 2, nv), nv + np.arange(1, n - 1), nv + np.arange(2, n)])
        fm.append(np.full(n - 2, p.fm[fi], dtype=object))
        sm.append(np.full(n - 2, p.sm[fi]))
        nv += n
    F2 = np.vstack(keepF) if keepF else np.zeros((0, 3), int)
    if not len(F2):
        return None
    return Part(np.vstack(keepV), F2, np.concatenate(fm), np.concatenate(sm), p.name)


def _world_prism(poly_world, z0, h, mat, roof):
    from kit.mesh import prism
    return prism(poly_world, h, z0, mat, roof)


# ---------------------------------------------------------------------------------------------- generic buildings
DEFAULT_H = {"res": None, "com": 24.0, "ind": 14.0, "port": 12.0, "airport": 14.0, "civic": 15.0, "def": 8.0,
             "reserve": 9.0, "util": 10.0, "park": 6.0, "sports": 10.0, "farm": 6.0, "cemetery": 5.0, "water": 6.0,
             "road": 8.0, "none": 9.0}


def _ok(v):
    return v is not None and not (isinstance(v, float) and math.isnan(v))


def generic_height(r, code, area):
    mh, h, rh = resolve_height(r)
    if math.isnan(h):
        h = r.get("h_overture")
        if h is None or (isinstance(h, float) and math.isnan(h)):
            if code == "res":
                h = 9.0 if area < 450 else 38.0 if area < 6000 else 15.0
            else:
                h = DEFAULT_H.get(code, 10.0)
                if area < 120:
                    h = min(h, 6.0)
    return mh, max(h, mh + 2.5)


# ---------------------------------------------------------------------------------------------- build
def build_scene(view, outdir, items_only=None, with_items=True, with_city=True, extra_parts=None, log=print):
    t0 = time.time()
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    cam = Cam(view)
    year = view["year"]
    detail = view.get("detail", "close")
    origin = np.array([cam.cx, cam.cy])
    T = cam.T
    island = detail == "island"
    pack = Pack()

    # ---- land & board
    land, land_src = land_for(year)
    zones = zones_for(year)
    water, land = inland_water_for(year, land, zones)      # land = outline with inland water filled in
    vb = cam.ground_bbox(pad=cam.Wm * 0.05)
    clipr = vb.buffer(2000)
    land, water = land.intersection(clipr), water.intersection(clipr)
    board = None
    if view.get("clip") == "oval":
        a_f, b_f = view.get("oval_ab", (0.37, 0.31))
        dy = view.get("clip_dy", 0.0) * cam.Wm
        board = cam.oval(cam.Wm * a_f, cam.Wm * b_f, dy)
        ocx, ocy = cam.to_world(0.0, dy)
        land = land.intersection(board).buffer(0)
        water = water.intersection(board)
        view["_oval"] = dict(cx=round(float(ocx), 1), cy=round(float(ocy), 1), a=round(cam.Wm * a_f, 1),
                             b=round(cam.Wm * b_f, 1), azim_deg=cam.azim)
    land = shapely.make_valid(land)
    land = unary_union([p for p in getattr(land, "geoms", [land]) if p.geom_type == "Polygon" and p.area > 200])
    if island:
        land = land.simplify(cam.mpp * 0.4)
    # inland water wider than ~3 px is recessed (banks + pool); narrower water stays painted on the ground
    w_open = water.buffer(-cam.mpp * 1.6).buffer(cam.mpp * 1.8).intersection(land.buffer(-cam.mpp * 0.5))
    w_open = unary_union([q for q in getattr(w_open, "geoms", [w_open])
                          if q.geom_type == "Polygon" and q.area > (6 * cam.mpp) ** 2]).simplify(cam.mpp * 0.4)

    # sea (id 1) - a big plane under everything
    big = box(cam.cx - cam.Wm * 2, cam.cy - cam.Wm * 2, cam.cx + cam.Wm * 2, cam.cy + cam.Wm * 2)
    flat(big, 0.0, pack, origin, PAL.SEA, 1)
    if board is not None:
        wt = T * 0.42
        wall_bands(board, 0.0, wt, wt * 0.55, pack, origin, 3, PAL.SIDE_SAND, PAL.SIDE_EARTH)
        flat(board.difference(land.buffer(0.5)), wt, pack, origin, lin("#74C3E3"), 3)
        wall_bands(land, wt, T, wt + (T - wt) * 0.35, pack, origin, 4, PAL.SIDE_SAND, PAL.SIDE_EARTH)
    else:
        shallow = land.buffer(cam.mpp * 20, join_style="round").difference(land).simplify(cam.mpp)
        flat(shallow, 0.02 * T, pack, origin, lin(PAL.SHALLOW), 2)
        wall_bands(land, 0.0, T, T * 0.45, pack, origin, 4, PAL.SIDE_SAND, PAL.SIDE_EARTH)
    # Johor: a flat ghost at sea level (pale green-grey, no slab, no ink) fading out with distance from the strait,
    # so the Causeway / RTS / Second Link land on something without Malaysia competing with Singapore
    ghost = {}
    jh = johor_for(land).intersection(clipr if board is None else board)
    jh = unary_union([q for q in getattr(jh, "geoms", [jh]) if q.geom_type == "Polygon" and q.area > 2e4])
    if not jh.is_empty:
        jh = jh.simplify(cam.mpp * 0.6)
        zj = (0.03 * T) if board is None else (T * 0.42 + 0.02 * T)
        dist = np.linspace(0.0, JOHOR_DEPTH, len(JOHOR_BIDS) + 1)
        prev = Polygon()
        for k, bid_ in enumerate(JOHOR_BIDS):
            reach = land.buffer(dist[k + 1], quad_segs=4) if k < len(JOHOR_BIDS) - 1 else None
            band = (jh if reach is None else jh.intersection(reach)).difference(prev)
            prev = prev.union(band)
            if band.is_empty:
                continue
            mid = 0.5 * (dist[k] + dist[k + 1])
            alpha = JOHOR_ALPHA * float(np.clip(1.0 - (mid - JOHOR_FADE0) / (JOHOR_DEPTH - JOHOR_FADE0), 0.0, 1.0))
            if board is None:
                col = lin(JOHOR_COL)          # mixed with the sea gradient in the ink pass (ink.finish ghost=...)
                ghost[bid_] = round(alpha, 3)
            else:
                col = lin(PAL.mix("#74C3E3", JOHOR_COL, alpha))     # board water is flat: mix here
            v2, f = triangulate(band)
            if len(f):
                pack.add(np.c_[v2 - origin, np.full(len(v2), zj)], f, col, 0, bid_, 2)
    view["_ghost"] = ghost
    nw = 0
    if not w_open.is_empty:
        from kit.mesh import walls
        zw = T - min(T * 0.25, 14.0 * cam.mpp / cam.ce)       # pool surface a few px below the land top
        for q in getattr(w_open, "geoms", [w_open]):
            w = walls(q, zw, T)
            if len(w.F):
                # banks must face into the water (towards the viewer across the pool)
                a, b_, c = w.V[w.F[:, 0]], w.V[w.F[:, 1]], w.V[w.F[:, 2]]
                nrm = np.cross(b_ - a, c - a)[:, :2]
                mid = (a[:, :2] + c[:, :2]) / 2
                inside = shapely.contains(q, shapely.points(mid + 0.01 * nrm / (np.linalg.norm(nrm, axis=1)[:, None] + 1e-9)))
                if inside.mean() < 0.5:
                    w.flip()
                V = w.V.copy()
                V[:, :2] -= origin
                pack.add(V, w.F, lin(PAL.SIDE_SAND), 0, 5)
            flat(q, zw, pack, origin, lin("#6FBFE0"), 6)
            nw += 1

    # ground texture over the land bounds
    res = cam.mpp / (1.25 if not island else 1.6)
    lb = land.bounds
    while (lb[2] - lb[0]) / res > 8192 or (lb[3] - lb[1]) / res > 8192:
        res *= 1.15
    smooth_m = cam.mpp * (2.5 if island else 0.6)
    hkey = f"{year if year == 'far' or year < 2025 else 2025}"
    fut = _FUTURE.get(str(year))
    fut = fut.intersection(land) if fut is not None and not fut.is_empty else None
    grid, gtr = ground_texture(zones, land, lb, res, smooth_m, outdir / "ground.png",
                               hatch=hatch_reserve(zones, hkey), planned=fut,
                               water=unary_union([water, zones.get("water", Polygon()).intersection(land)]))
    top = land.difference(w_open.buffer(0.3)) if not w_open.is_empty else land
    flat(top, T, pack, origin, lin("#FFFFFF"), 4, pat=9)
    log(f"  land+ground {time.time() - t0:.1f}s  tex {grid.shape[1]}x{grid.shape[0]} @ {res:.2f} m, "
        f"{nw} recessed water bodies")

    # ---- landmarks first (they clear the generic buildings under them)
    anchors, clear_areas, lm_parts = {}, [], []
    lm_extent = None
    must_ids = must_show_ids(view.get("name", ""))
    items = load_items(ROOT)
    osm = OSM.get()
    if with_items:
        for it in items:
            if items_only is not None and it["id"] not in items_only:
                continue
            if not visible(it, year):
                continue
            X, Y = TO3414.transform(it["lon"], it["lat"])
            if not vb.contains(Point(X, Y)):
                continue
            if board is not None and not board.contains(Point(X, Y)):
                continue
            res_ = build_item(it, osm, detail=detail, year=year)
            must = it["id"] in must_ids
            is_bridge = _brief_dims(it)[5] == "bridge" or any(w in it["id"] for w in ("bridge", "causeway",
                                                                                         "second_link"))
            if island and res_["parts"] and is_bridge:
                # island scale: long road links read as land strips (v6), not thin decks on stilts
                L, Wd, brg, *_ = _brief_dims(it)
                L = L or 200.0
                strip = shapely.affinity.rotate(shapely.box(-max(Wd or 0, 3.2 * cam.mpp) / 2, -L / 2,
                                                            max(Wd or 0, 3.2 * cam.mpp) / 2, L / 2), -brg, origin=(0, 0))
                strip = res_["frame"].geom_to_world(strip)
                if must or L > 150:
                    res_["parts"] = [_world_prism(strip, -T / cam.zx, T / cam.zx, "#E9DFC8", "road")]
                    res_["top"] = 0.0
                else:
                    res_["parts"] = []
            drawn = bool(res_["parts"])
            if not drawn and (it["category"] in AREA_CATS or _brief_dims(it)[5] == "area" or must) and \
                    land.buffer(cam.mpp * 3).contains(Point(X, Y)):
                # areas (and must-show items with no geometry at all) are anchored on the ground they occupy
                drawn, res_["source"] = True, "ground"          # areas (parks, estates, islands) are the ground itself
            top_model = res_["top"]
            s = float(view.get("lm_xy_extra", {}).get(it["id"]) or res_.get("lm_xy") or
                      (view.get("lm_xy_must") if must else None) or view.get("lm_xy", 1.0))
            if island and is_bridge:
                s = 1.0       # links keep their true length: they join real shores
            if drawn and res_["parts"] and island and not is_bridge:
                # thin tall things (chimneys, masts, lone towers) are pins at island scale: drop them unless they are
                # must-show, in which case they get at least a ~3 px plan
                allv = np.vstack([p.V for p in res_["parts"]])
                ext = min(np.ptp(allv[:, 0]), np.ptp(allv[:, 1])) * s
                if ext < 3.0 * cam.mpp:
                    # thin things (masts, chimneys, lone towers) get a 3 px minimum plan instead of vanishing;
                    # heights stay true, and soft ink keeps them from reading as black sticks
                    s = max(s, 3.0 * cam.mpp / max(ext / s, 1.0))
            if drawn:
                ax, ay = res_["frame"].x0, res_["frame"].y0
                for p in res_["parts"]:
                    if s != 1.0:
                        p.V[:, 0] = ax + (p.V[:, 0] - ax) * s
                        p.V[:, 1] = ay + (p.V[:, 1] - ay) * s
                    lm_parts.append((it["id"], p))
                if res_.get("clear", True) and res_["footprint"] is not None:
                    fp = res_["footprint"]
                    if s != 1.0:
                        fp = shapely.affinity.scale(fp, s, s, origin=(ax, ay))
                    clear_areas.append(fp.buffer(3.0 * s))
                if res_.get("outline") is not None:
                    clear_areas.append(res_["outline"].buffer(1.0))
                if isinstance(res_.get("clear"), (list, tuple)):
                    for ref in res_["clear"]:
                        g = osm.geometry(ref)
                        if g is not None:
                            clear_areas.append(g.buffer(1.0))
            gx, gy = X, Y          # label anchor = the (corrected) catalogue point, even if a spec re-anchors its frame
            u, v0 = cam.project(gx, gy, T)
            _, v1 = cam.project(gx, gy, cam.to_blender_z(top_model))
            anchors[it["id"]] = dict(xy=[round(100 * float(u), 2), round(100 * float(v0), 2), round(100 * float(v1), 2),
                                         1 if drawn else 0], source=res_["source"] or "anchor")
        # drawn landmark extents (vignettes keep out of them: tuas_port etc. draw their own cranes)
        from shapely.geometry import MultiPoint
        _by = {}
        for iid, p in lm_parts:
            _by.setdefault(iid, []).append(p.V[:, :2])
        lm_extent = unary_union([MultiPoint(np.vstack(v)).convex_hull for v in _by.values()]) if _by else None
        cats = {it["id"]: it["category"] for it in items}
        focal = set()
        if island:
            # focal points: must-show landmarks and CBD towers get crisp ink; must-show buildings stand on a subtle
            # cream plinth (~1.2 px) so they read as icons above the token city
            ph = 1.2 * cam.mpp / (cam.ce * cam.zx)
            for iid, vs in _by.items():
                hull = MultiPoint(np.vstack(vs)).convex_hull
                compact = 1.0 < hull.area <= (40 * cam.mpp) ** 2
                # crisp ink only for compact icons: big many-part sites (Jurong Island tanks, ports) would turn black
                if compact and (iid in must_ids or cats.get(iid) == "cbd_tower"):
                    focal.add(iid)
                if iid not in must_ids or not compact or any(w in iid for w in ("bridge", "causeway", "second_link")):
                    continue
                for iid2, p in lm_parts:
                    if iid2 == iid:
                        p.V[:, 2] += ph
                pl = shapely.geometry.polygon.orient(hull.buffer(1.4 * cam.mpp, quad_segs=4), 1.0)
                pack.add_part(_world_prism(pl, 0.0, ph, PLINTH, PLINTH), cam, origin, pack.new_id(), 3)
        if board is not None:
            # nothing may overhang the board (runways, bridges, tank farms, new-town towers)
            bc = board.buffer(-0.5).simplify(cam.mpp * 0.5)
            lm_parts = [(iid, q) for iid, q in ((iid, clip_part_convex(p, bc)) for iid, p in lm_parts) if q is not None]
        for iid, p in lm_parts:
            ink = 1 if any(m == "planned" for m in p.fm) else ((0 if iid in focal else 3) if island else 0)
            pack.add_part(p, cam, origin, pack.new_id(), ink)
        log(f"  landmarks {len(lm_parts)} parts / {sum(1 for a in anchors.values() if a['xy'][3])} drawn "
            f"{time.time() - t0:.1f}s")
    if extra_parts:
        for p in extra_parts:
            pack.add_part(p, cam, origin, pack.new_id(), 0)

    # ---- generic buildings
    nb = 0
    polys = []
    if with_city:
        df = osm.df
        sel = df.iloc[osm.tree.query(vb, predicate="intersects")]
        osm_all = sel.geometry.values
        sel = sel[~((sel.kind == "building") & sel.has_parts)]
        # Overture fills what the OSM fetch has not covered yet (Overture footprints that touch no OSM building)
        import pandas as pd
        from pipeline.overture import Overture
        ov = Overture.get()
        oi = ov.query(vb)
        oi = oi[ov.area[oi] > (240.0 if island else 45.0)]
        # Overture footprints over 2 ha with no height are site / landuse outlines, not buildings (e.g. a 5 ha plate
        # over Gardens by the Bay East)
        oi = oi[(ov.area[oi] < 20000.0) | np.isfinite(ov.h[oi])]
        if len(osm_all) and len(oi):
            hit = shapely.STRtree(osm_all).query(ov.geoms[oi], predicate="intersects")
            oi = np.setdiff1d(oi, oi[np.unique(hit[0])])
        n_ov = len(oi)
        if n_ov:
            add = pd.DataFrame({"kind": "building", "has_parts": False, "h_overture": ov.h[oi].astype(float),
                                "id": [f"ov{i}" for i in oi]})
            add = type(sel)(add, geometry=ov.geoms[oi], crs=sel.crs)
            sel = pd.concat([sel, add], ignore_index=True)
        geoms = sel.geometry.values
        rp = shapely.point_on_surface(geoms)
        keep = shapely.contains(land.buffer(cam.mpp * 2), rp) if not island else shapely.contains(land.buffer(60), rp)
        if clear_areas:
            ca = unary_union(clear_areas)
            keep &= ~shapely.contains(ca, rp)
        ex = era_exclusion(year, items) if with_items else None
        if ex is not None and not ex.is_empty:
            shapely.prepare(ex)
            n0 = int(keep.sum())
            keep &= ~shapely.contains(ex, rp)
            log(f"  era filter {year}: {n0 - int(keep.sum())} later buildings dropped")
        sel = sel[keep]
        geoms = sel.geometry.values
        area = shapely.area(geoms)
        min_a = 240.0 if island else 120.0     # < 120 m2: kiosks, site huts, shelters -> dark dashes
        small_kinds = {"roof", "carport", "shed", "kiosk", "hut", "garage", "garages", "shelter", "toilets", "cabin"}
        noise = np.array([(b in small_kinds) for b in sel.get("building", pd.Series([None] * len(sel))).values],
                         dtype=bool).reshape(-1) & (area < 250.0)      # dtype: an empty list would be float
        okm = (area > min_a) & ~noise
        sel, geoms, area = sel[okm], geoms[okm], area[okm]
        tol = cam.mpp * (0.3 if island else 0.3)
        geoms = shapely.simplify(geoms, tol, preserve_topology=True)
        if board is not None:
            # clip at the board edge: nothing may overhang the oval
            inside = shapely.within(geoms, land)
            if (~inside).any():
                geoms = geoms.copy()
                geoms[~inside] = shapely.intersection(geoms[~inside], land)
        # drop footprints emptied by the board clip or by simplification (an empty geometry has no
        # point_on_surface: GEOS 'getX called on empty Point' in small auto map windows)
        ne = ~shapely.is_empty(geoms) & (shapely.area(geoms) > 1.0)
        if not ne.all():
            sel, geoms, area = sel[ne], geoms[ne], area[ne]
        rpx = shapely.get_x(shapely.point_on_surface(geoms))
        rpy = shapely.get_y(shapely.point_on_surface(geoms))
        codes = zone_at(grid, gtr, rpx, rpy)
        polys, z0s, z1s, cols_w, cols_r, pats, inks, roofs = [], [], [], [], [], [], [], []
        recs = sel.to_dict("records")
        for r, g, a, c in zip(recs, geoms, area, codes):
            code = CODES[int(c)]
            if code == "none":
                code = "com" if (r.get("building") in ("commercial", "office", "retail", "hotel")) else "none"
            mh, h = generic_height(r, code, a)
            for poly in getattr(g, "geoms", [g]):
                if poly.geom_type != "Polygon" or poly.area < min_a * 0.5:
                    continue
                polys.append(shapely.geometry.polygon.orient(poly, 1.0))
                z0s.append(mh)
                z1s.append(h)
                rc = PAL.ROOF.get(code, PAL.ROOF["none"])
                construction = r.get("building") == "construction"
                if construction:
                    if not any(_ok(r.get(k)) for k in ("height", "levels")):
                        z1s[-1] = max(mh + 3.0, 10.0)
                    cols_w.append(lin("#FFFFFF"))
                    cols_r.append(lin("#FFFFFF"))
                else:
                    cols_w.append(lin(PAL.mix(PAL.WALL, rc, PAL.WALL_TINT + (0.1 if h > 60 else 0.0))))
                    cols_r.append(lin(rc))
                wide = cam.mpp > 4.5          # wide boards (changi, tuas: ~10 m/px): full ink would turn estates black
                pats.append(1 if (h > 30 and not island and not wide) else 0)
                inks.append(1 if construction else (3 if ((a < 450.0 or wide) and not island) else 0))   # soft ink
        if island and polys:
            polys, z0s, z1s, cols_w, cols_r, pats, inks = generalise_island(
                polys, z0s, z1s, cols_r, cam, grid, gtr)
        polys_l = [shapely.affinity.translate(p, -origin[0], -origin[1]) for p in polys]
        z0b = cam.to_blender_z(np.array(z0s)) if z0s else np.zeros(0)
        z1b = cam.to_blender_z(np.array(z1s)) if z1s else np.zeros(0)
        V, F, own, isroof = extrude_polys(polys_l, z0b, z1b)
        if len(F):
            cw, cr = np.array(cols_w, np.float32), np.array(cols_r, np.float32)
            col = np.where(isroof[:, None], cr[own], cw[own])
            pat = np.where(isroof, 0, np.array(pats, np.uint8)[own])
            bid = 100000 + own
            pack.add(V, F, col, pat, bid, np.array(inks, np.uint8)[own], False)
        nb = len(polys)
        log(f"  buildings {nb} ({len(F)} tris; {n_ov} Overture fill) {time.time() - t0:.1f}s")

    # ---- trees (WorldCover tree cover), sized in screen pixels so they read at every scale
    nt = 0
    if with_city:
        nt = add_trees(pack, cam, land, grid, gtr, origin, island, polys, vb, clear_areas)
        log(f"  trees {nt} {time.time() - t0:.1f}s")
        from pipeline import vignettes
        fr = cam.ground_bbox(0.0, 0.0)
        if view.get("_oval"):
            fr = fr.intersection(board) if board is not None else fr
        sea_z = (0.0 if board is None else T * 0.42)
        vignettes.place(pack, cam, origin, land, zones, fr, island, log=log, sea_model_z=(sea_z - T) / cam.zx,
                        exclude=lm_extent)

    nf = pack.save(outdir / "scene.npz")
    band_m = 0.0 if island else 7.0 * cam.mpp / (cam.zx * cam.ce)
    meta = dict(view=view, land_source=land_src, T=T, zx=cam.zx, band_m=band_m, faces=int(nf), buildings=nb, trees=nt,
                tex=dict(path=str(outdir / "ground.png"), bounds=[lb[0] - origin[0], lb[1] - origin[1],
                                                                  lb[2] - origin[0], lb[3] - origin[1]]),
                origin=origin.tolist(), anchors=anchors, oval=view.get("_oval"))
    (outdir / "scene.json").write_text(json.dumps(meta, indent=1))
    log(f"  scene: {nf} faces, {time.time() - t0:.1f}s")
    return meta


def add_trees(pack, cam, land, grid, gtr, origin, island, bpolys, vb, clear_areas):
    import rasterio
    r_m = cam.mpp * (4.6 if island else 5.0)      # v6: fewer, bigger clumps
    spacing = r_m * (4.6 if island else 3.4)
    lb = land.bounds
    xs = np.arange(lb[0], lb[2], spacing)
    ys = np.arange(lb[1], lb[3], spacing * 0.8)
    X, Y = np.meshgrid(xs, ys)
    rng = np.random.default_rng(5)
    X = X + rng.uniform(-0.35, 0.35, X.shape) * spacing
    Y = Y + rng.uniform(-0.35, 0.35, Y.shape) * spacing
    X, Y = X.ravel(), Y.ravel()
    lon, lat = TO3414_inv(X, Y)
    with rasterio.open(ROOT / "data" / "worldcover" / "worldcover_2021_sg.tif") as src:
        inv = ~src.transform
        cc, rr = inv * (np.asarray(lon), np.asarray(lat))
        rr = np.clip(np.floor(rr).astype(int), 0, src.height - 1)
        cc = np.clip(np.floor(cc).astype(int), 0, src.width - 1)
        # tree share in a small window (avoid single-pixel speckle)
        band = src.read(1)
    tree = (band == 10).astype(np.float32)
    k = max(1, int(round(r_m / 10)))
    tshare = ndimage.uniform_filter(tree, size=2 * k + 1)
    m = tshare[rr, cc] > (0.70 if island else 0.60)
    code = zone_at(grid, gtr, X, Y)
    m &= (code != CI["water"]) & (code != CI["road"]) | ((code == CI["road"]) & (tshare[rr, cc] > 0.8))
    pts = shapely.points(X[m], Y[m])
    m2 = shapely.contains(land.buffer(-r_m * 0.6), pts)
    X, Y = X[m][m2], Y[m][m2]
    # not inside buildings / landmarks
    if len(X):
        bl = [g for g in bpolys if g.area > (60 if not island else 400)]
        blocked = list(shapely.buffer(np.array(bl, dtype=object), r_m * 0.5)) + list(clear_areas)
        if blocked:
            from shapely.strtree import STRtree
            st = STRtree(blocked)
            hit = st.query(shapely.points(X, Y), predicate="intersects")
            bad = np.zeros(len(X), bool)
            bad[np.unique(hit[0])] = True
            X, Y = X[~bad], Y[~bad]
    n = len(X)
    if not n:
        return 0
    from kit.mesh import ellipsoid
    crown = ellipsoid(1.0, 1.0, 0.9, 0.0, n=9, rings=5)
    cv, cf = crown.V, crown.F
    sizes = rng.uniform(0.8, 1.15, n)
    shade = rng.uniform(0, 1, n)
    Vs, Fs, cols = [], [], []
    hb = cam.T + r_m * 0.55 / 1.0          # crowns float just above ground on a stub trunk (visual units)
    base = np.array([[0.0, 0.0, 0.0]])
    dark, light = lin(PAL.MATERIALS["tree"][0]), lin(PAL.MATERIALS["tree_light"][0])
    nvc = len(cv)
    allV = np.empty((n * nvc, 3), np.float64)
    for i in range(n):
        s = r_m * sizes[i]
        v = cv * s
        v[:, 2] = v[:, 2] + hb + s * 0.35
        v[:, 0] += X[i] - origin[0]
        v[:, 1] += Y[i] - origin[1]
        allV[i * nvc:(i + 1) * nvc] = v
    allF = (cf[None, :, :] + (np.arange(n) * nvc)[:, None, None]).reshape(-1, 3)
    col = np.where(shade[:, None] > 0.55, light, dark).astype(np.float32)
    col = np.repeat(col, len(cf), 0)
    bid = np.repeat(np.arange(n) + 5_000_000, len(cf))
    pack.add(allV, allF, col, 0, bid, 3, True)
    return n


def TO3414_inv(X, Y):
    from kit import TO4326
    return TO4326.transform(X, Y)
