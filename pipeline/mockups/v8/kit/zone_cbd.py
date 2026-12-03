# Promoted into the kit in round 2 (snapshot of landmarks/_zone_cbd.py, which stays importable for existing specs).
"""Shared helpers for the CBD / civic / Orchard / Chinatown / Bugis / Marina Centre landmark specs.

Import from a spec with:
    import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z

Kit proposals (implemented here locally, see the report):
  hip_roof(poly, z, pitch, max_h)   pitched roof over ANY outline (courtyards, L/U plans, holes) as a
                                    distance-field heightmap - kit `roofed` only handles rectangles
  colonial(...)                     walls + hip_roof (+ eaves overhang) for shophouse/colonial blocks
  clock_tower(...)                  square staged tower with a pyramidal/spire cap
  arch_rib(...)                     a parabolic arch rib (bridges, market halls)
  ccw / prism / roofed / slab       orient rings before extruding. KIT BUG: kit prism/walls use the ring order
                                    as given, and OSM outlines and every shapely buffer() come back clockwise,
                                    so their walls face inwards (black ink blotches in the MAP camera, invisible
                                    in HERO). These wrappers orient exterior CCW / holes CW first.
"""
from __future__ import annotations

import math

import numpy as np
import shapely
from scipy.spatial import Delaunay
from shapely.geometry import LineString, MultiPolygon, Polygon

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit.mesh import Group, Part, as_polygon, merge, polys_of, cone, box, rect, sweep  # noqa: E402
from kit import mesh as _M  # noqa: E402
from shapely.geometry.polygon import orient as _orient  # noqa: E402


def ccw(g):
    """exterior counter-clockwise, holes clockwise (what kit walls() needs for outward faces)"""
    g = as_polygon(g)
    if isinstance(g, MultiPolygon):
        return MultiPolygon([_orient(q, 1.0) for q in g.geoms])
    return _orient(g, 1.0)


def prism(poly, h, z0=0.0, mat="white", roof=None, bottom=False):
    return _M.prism(ccw(poly), h, z0, mat, roof, bottom)


def roofed(poly, wall_h, roof_h, shape="gabled", z0=0.0, mat="stone", roof="terracotta"):
    return _M.roofed(ccw(poly), wall_h, roof_h, shape, z0, mat, roof)


def slab(poly, z, t=1.0, mat="white", top=None):
    return _M.slab(ccw(poly), z, t, mat, top)


def _densify(coords, step):
    out = []
    c = np.asarray(coords)
    for a, b in zip(c[:-1], c[1:]):
        L = float(np.hypot(*(b - a)))
        n = max(1, int(math.ceil(L / step)))
        for t in np.arange(n) / n:
            out.append(a + (b - a) * t)
    return out


def _segs(p):
    S = []
    for q in polys_of(p):
        for r in [q.exterior, *q.interiors]:
            c = np.asarray(r.coords)
            S.append(np.c_[c[:-1], c[1:]])
    return np.vstack(S)


def _seg_dist(P, S):
    """distances (N, M) from points P (N,2) to segments S (M,4)"""
    a, b = S[None, :, :2], S[None, :, 2:]
    ab = b - a
    t = np.clip(((P[:, None, :] - a) * ab).sum(-1) / np.maximum((ab * ab).sum(-1), 1e-12), 0, 1)
    q = a + t[..., None] * ab
    return np.hypot(*(P[:, None, :] - q).transpose(2, 0, 1))


def hip_roof(poly, z, pitch=30.0, max_h=None, mat="terracotta", step=None):
    """pitched roof over any (multi)polygon, holes allowed: height = tan(pitch) * distance to the nearest eave
    (a straight-skeleton roof), clamped at max_h (flat top above). Ridge/hip/valley points are found exactly
    (bisection between neighbouring samples whose nearest eave differs) so the creases come out straight.
    Returns an upward-facing Part (sits on a prism's top cap)."""
    p = as_polygon(poly).buffer(0)
    if p.is_empty:
        return Part(np.zeros((0, 3)), np.zeros((0, 3)), mat)
    p = p.simplify(0.15)
    step = step or float(np.clip(math.sqrt(p.area) / 30.0, 0.8, 4.0))
    S = _segs(p)
    pts = []
    for q in polys_of(p):
        for r in [q.exterior, *q.interiors]:
            pts += _densify(r.coords, step)
    x0, y0, x1, y1 = p.bounds
    gx, gy = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(y0 + step / 2, y1, step))
    g = np.c_[gx.ravel(), gy.ravel()]
    inner = p.buffer(-step * 0.3)
    if not inner.is_empty and len(g):
        pts += list(g[shapely.contains_xy(inner, g[:, 0], g[:, 1])])
    P = np.unique(np.round(np.asarray(pts), 4), axis=0)
    kk = math.tan(math.radians(pitch))
    cap = (max_h / kk) if max_h is not None else np.inf

    def label(Q):
        D = _seg_dist(Q, S)
        return D.argmin(1), D.min(1)

    for _ in range(2):                                   # add exact crease points, twice
        tri = Delaunay(P)
        E = np.vstack([tri.simplices[:, [0, 1]], tri.simplices[:, [1, 2]], tri.simplices[:, [2, 0]]])
        E = np.unique(np.sort(E, 1), axis=0)
        lab, dist = label(P)
        E = E[(lab[E[:, 0]] != lab[E[:, 1]]) & ((dist[E[:, 0]] < cap) | (dist[E[:, 1]] < cap))]
        if not len(E):
            break
        A, B = P[E[:, 0]], P[E[:, 1]]
        la, lb = lab[E[:, 0]], lab[E[:, 1]]
        lo, hi = np.zeros(len(E)), np.ones(len(E))
        for _ in range(12):                              # f(t) = d(seg la) - d(seg lb) changes sign
            m = (lo + hi) / 2
            Q = A + (B - A) * m[:, None]
            sa, sb = S[la], S[lb]
            def d1(Q, s):
                a, b = s[:, :2], s[:, 2:]
                ab = b - a
                t = np.clip(((Q - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-12), 0, 1)
                return np.hypot(*(Q - (a + t[:, None] * ab)).T)
            f = d1(Q, sa) - d1(Q, sb)
            lo = np.where(f < 0, m, lo)
            hi = np.where(f < 0, hi, m)
        Q = A + (B - A) * ((lo + hi) / 2)[:, None]
        Q = Q[shapely.contains_xy(p.buffer(1e-3), Q[:, 0], Q[:, 1])]
        P = np.unique(np.round(np.vstack([P, Q]), 3), axis=0)
    tri = Delaunay(P)
    F = tri.simplices
    cen = P[F].mean(1)
    F = F[shapely.contains_xy(p.buffer(1e-3), cen[:, 0], cen[:, 1])]
    d = _seg_dist(P, S).min(1)
    h = kk * d
    if max_h is not None:
        h = np.minimum(h, max_h)
    V = np.c_[P, z + h]
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    nz = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    F[nz < 0] = F[nz < 0][:, ::-1]
    return Part(V, F, mat)


def colonial(poly, wall_h, pitch=30.0, max_roof=None, wall="cream", roof="terracotta", z0=0.0, eave=0.8,
             base=None):
    """a block with walls to wall_h and a hipped roof over its true outline (eaves overhang `eave` m)"""
    p = as_polygon(poly).buffer(0)
    g = Group(prism(p, wall_h, z0, wall, roof))
    rp = p.buffer(eave, join_style="mitre") if eave else p
    g.add(hip_roof(rp, z0 + wall_h + 0.05, pitch, max_roof, roof))
    if base:
        g.add(prism(p.buffer(0.6, join_style="mitre"), 1.2, z0, base))
    return g


def pyramid(poly, z, h, mat="roof_grey"):
    """pyramid/spire over a polygon outline (square plan -> four-sided cap)"""
    p = as_polygon(poly)
    ext = np.asarray(p.exterior.coords)[:-1]
    if Polygon(ext).exterior.is_ccw is False:
        ext = ext[::-1]
    cc = np.array(p.centroid.coords[0])
    n = len(ext)
    V = np.vstack([np.c_[ext, np.full(n, z)], [[cc[0], cc[1], z + h]]])
    F = [[i, (i + 1) % n, n] for i in range(n)]
    return Part(V, F, mat)


def clock_tower(x, y, w, tiers, cap_h, cap="roof_grey", mat="white", turn=0.0, finial=0.0):
    """square tower centred on (x, y): tiers = [(z_top, width), ...] from the ground up, then a pyramidal
    cap of cap_h (and an optional thin finial in wire). turn = plan rotation (deg ccw)."""
    g = Group()
    z = 0.0
    for zt, wd in tiers:
        g.add(prism(rect(wd, wd), zt - z, z, mat))
        z = zt
    g.add(pyramid(rect(tiers[-1][1] * 1.08, tiers[-1][1] * 1.08), z, cap_h, cap))
    if finial:
        g.add(cone(0.35, 0.05, finial, z + cap_h - 0.5, n=8, mat="wire_dark"))
    out = merge(g)
    out.rotate(turn)
    return out.move(x, y)


def poly_rot(poly, deg, origin=(0, 0)):
    return shapely.affinity.rotate(poly, deg, origin=origin)


def obb(cx, cy, L, W, bearing):
    """rectangle L (along compass bearing) x W centred on (cx, cy), local metres (bearing-0 frame)"""
    r = rect(W, L)
    r = shapely.affinity.rotate(r, -bearing, origin=(0, 0))
    return shapely.affinity.translate(r, cx, cy)


def along_bearing(bearing, d):
    a = math.radians(bearing)
    return d * math.sin(a), d * math.cos(a)


def arch_rib(p0, p1, rise, z0, r=0.5, n=24, mat="white", section=None):
    """parabolic arch from p0 to p1 (2D), springing at z0, rising `rise` -> swept tube"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    t = np.linspace(0, 1, n)
    xy = p0 + np.outer(t, p1 - p0)
    zz = z0 + 4 * rise * t * (1 - t)
    return sweep(np.c_[xy, zz], section if section is not None else r, n=8, mat=mat)


def deck(path2d, w, z, t=1.2, mat="road", top=None):
    """a straight/curved bridge deck along a 2D polyline at height z (top surface at z)"""
    band = LineString(path2d).buffer(w / 2, cap_style="flat", join_style="round")
    return slab(band, z, t, mat, top)


def wedge(L, D, h_front, h_back, mat="concrete", top=None, z0=0.0):
    """a box L (x) by D (y) whose top slopes from h_front (y=-D/2) to h_back (y=+D/2): grandstands, ramps.
    Centred on the origin; .turn()/.move() it into place."""
    x, y = L / 2, D / 2
    V = [(-x, -y, z0), (x, -y, z0), (x, y, z0), (-x, y, z0),
         (-x, -y, z0 + h_front), (x, -y, z0 + h_front), (x, y, z0 + h_back), (-x, y, z0 + h_back)]
    sides = [[0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7], [0, 3, 2], [0, 2, 1]]
    tops = [[4, 5, 6], [4, 6, 7]]
    F = sides + tops
    fm = [mat] * len(sides) + [top or mat] * 2
    p = Part(np.array(V, float), np.array(F), np.array(fm, dtype=object))
    return p


def raked(poly, fn, mat="concrete", top=None, step=None, z0=0.0):
    """a solid over a single-ring polygon whose top height is fn(x, y) (vectorised; arrays in, array out):
    grandstand bowls, landform roofs, ramps. Walls follow the top edge."""
    p = ccw(as_polygon(poly).buffer(0))
    if isinstance(p, MultiPolygon):
        p = max(p.geoms, key=lambda q: q.area)
    p = Polygon(p.exterior)
    step = step or float(np.clip(math.sqrt(p.area) / 40.0, 1.0, 5.0))
    ring = np.array(_densify(p.exterior.coords, step))
    x0, y0, x1, y1 = p.bounds
    gx, gy = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(y0 + step / 2, y1, step))
    g = np.c_[gx.ravel(), gy.ravel()]
    inner = p.buffer(-step * 0.4)
    g = g[shapely.contains_xy(inner, g[:, 0], g[:, 1])] if not inner.is_empty else np.zeros((0, 2))
    P = np.vstack([ring, g])
    F = Delaunay(P).simplices
    cen = P[F].mean(1)
    F = F[shapely.contains_xy(p.buffer(1e-3), cen[:, 0], cen[:, 1])]
    Z = np.asarray(fn(P[:, 0], P[:, 1]), float) + z0
    V = np.c_[P, Z]
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    nz = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    F[nz < 0] = F[nz < 0][:, ::-1]
    from kit.mesh import walls
    w = walls(Polygon(ring), z0, Z[:len(ring)], mat)
    return Group(w, Part(V, F, top or mat, smooth=False))


def named_geom(k, key):
    """local geometry of a non-building OSM feature (bridge areas, piers, relations) from named_sg.parquet"""
    from kit.osmdb import Named
    g = Named.get().geometry(key)
    if g is None:
        raise KeyError(key)
    return k.frame.geom_to_local(g)


def wave_slab(poly, fn, t=1.5, mat="white", top=None, step=None):
    """a thin free-form canopy over a single-ring polygon: top surface at fn(x, y), underside t below
    (South Beach canopy, undulating roofs)"""
    from kit.mesh import walls
    p = ccw(as_polygon(poly).buffer(0))
    if isinstance(p, MultiPolygon):
        p = max(p.geoms, key=lambda q: q.area)
    p = Polygon(p.exterior)
    step = step or float(np.clip(math.sqrt(p.area) / 40.0, 1.0, 5.0))
    ring = np.array(_densify(p.exterior.coords, step))
    x0, y0, x1, y1 = p.bounds
    gx, gy = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(y0 + step / 2, y1, step))
    g = np.c_[gx.ravel(), gy.ravel()]
    inner = p.buffer(-step * 0.4)
    g = g[shapely.contains_xy(inner, g[:, 0], g[:, 1])] if not inner.is_empty else np.zeros((0, 2))
    P = np.vstack([ring, g])
    F = Delaunay(P).simplices
    cen = P[F].mean(1)
    F = F[shapely.contains_xy(p.buffer(1e-3), cen[:, 0], cen[:, 1])]
    Zt = np.asarray(fn(P[:, 0], P[:, 1]), float)
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    nz = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    F[nz < 0] = F[nz < 0][:, ::-1]
    topp = Part(np.c_[P, Zt], F, top or mat, smooth=True)
    bot = Part(np.c_[P, Zt - t], F[:, ::-1].copy(), mat, smooth=True)
    w = walls(Polygon(ring), Zt[:len(ring)] - t, Zt[:len(ring)], mat)
    return Group(topp, bot, w)


def bowed(poly, bulge, side=1):
    """replace a slab footprint by its min. rotated rectangle with one long side bowed outwards by `bulge` m
    (side=+1 / -1 picks which long side): curved 'sail' slabs"""
    mr = as_polygon(poly).minimum_rotated_rectangle
    c = np.asarray(mr.exterior.coords)[:4]
    e1, e2 = c[1] - c[0], c[2] - c[1]
    if np.linalg.norm(e1) < np.linalg.norm(e2):
        c = np.roll(c, -1, 0)
        e1, e2 = c[1] - c[0], c[2] - c[1]
    L, W = np.linalg.norm(e1), np.linalg.norm(e2)
    u, v = e1 / L, e2 / W
    o = c[0] + e1 / 2 + e2 / 2
    t = np.linspace(-1, 1, 25)
    s1 = [o + u * (x * L / 2) - v * W / 2 * side for x in t]
    s2 = [o + u * (x * L / 2) + v * (W / 2 + bulge * (1 - x * x)) * side for x in t[::-1]]
    return ccw(Polygon(np.array(s1 + s2)).buffer(0)), u, v, o, L, W
