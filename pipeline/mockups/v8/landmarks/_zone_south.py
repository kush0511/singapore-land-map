"""Shared helpers for the south coast / Sentosa / HarbourFront / Keppel / southern-islands landmark specs.

Import from a spec with:
    import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_south as Z

Kit proposals (implemented here locally):
  route(k, ways, n)              chain OSM ways (any order / direction) into one smoothed local polyline
  bent_slab(poly, h, lean, drop) extrude a footprint with a lean that grows with height (bent tower) and a
                                 sliced, sloping top (Libeskind's Reflections, skillion crowns)
  lattice_mast(h, b0, b1)        tapered 4-leg lattice pylon: wire legs + bracing, solid head frame
  catenary(p0, p1, sag, n)       a sagging cable between two 3D points
  deck_on_piers(path, z, w, ...) a viaduct / bridge deck swept along a 3D path with round piers below
  castle_turret(r, h, spire)     round tower with a conical spire (theme-park castles)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import MultiPolygon, Polygon

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit.mesh import (Group, Part, as_polygon, cap, cone, cylinder, loft, merge, ring, struts,  # noqa: E402
                      sweep, box)


# ---------------------------------------------------------------------------------------------- curves
def route(k, ways, n=160, smooth=True):
    """join OSM line ways (refs like 'w123') into one ordered local (m,2) polyline, greedy end-matching"""
    segs = [np.asarray(k.osm_line(w), float) for w in ways]
    P = segs.pop(0)
    while segs:
        best = None
        for i, s in enumerate(segs):
            for flip in (False, True):
                q = s[::-1] if flip else s
                for at_end in (True, False):
                    d = np.linalg.norm((P[-1] - q[0]) if at_end else (P[0] - q[-1]))
                    if best is None or d < best[0]:
                        best = (d, i, flip, at_end)
        _, i, flip, at_end = best
        q = segs.pop(i)
        q = q[::-1] if flip else q
        P = np.vstack([P, q]) if at_end else np.vstack([q, P])
    keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 0.5]
    P = P[keep]
    if smooth and len(P) > 3:
        P = k.spline(P, n=n)
    return P


def resample(P, step):
    """resample a 2D/3D polyline evenly by arc length (about `step` metres)"""
    P = np.asarray(P, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    m = max(2, int(d[-1] / step) + 1)
    s = np.linspace(0, d[-1], m)
    return np.c_[[np.interp(s, d, P[:, j]) for j in range(P.shape[1])]].T


def catenary(p0, p1, sag, n=24):
    """parabolic cable from p0 to p1 (3D) sagging `sag` metres at mid-span"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    t = np.linspace(0, 1, n)
    P = p0[None] + (p1 - p0)[None] * t[:, None]
    P[:, 2] -= 4 * sag * t * (1 - t)
    return P


# ---------------------------------------------------------------------------------------------- solids
def bent_slab(poly, h, lean=(0.0, 0.0), drop=0.0, drop_dir=(1.0, 0.0), steps=12, mat="glass", roof=None, n=None,
              z0=0.0, power=2.0):
    """footprint extruded to h; the plan drifts by `lean` (dx, dy) at the top, growing as t**power (a bent
    slab), and the roof is sliced: it falls by `drop` metres along `drop_dir` (high end at the -drop_dir side)"""
    p = as_polygon(poly)
    if isinstance(p, MultiPolygon):
        p = max(p.geoms, key=lambda q: q.area)
    n = n or max(32, 2 * len(p.exterior.coords))
    base = ring(p, n, start_deg=0)
    zs = np.linspace(0, 1, steps + 1)
    side = loft([base] * len(zs), zs, mat, caps=False)
    bot = cap(Polygon(base), 0.0, False, mat)
    top = cap(Polygon(base), 1.0, True, roof or mat)
    part = merge([side, bot, top])
    d = np.asarray(drop_dir, float)
    d = d / (np.linalg.norm(d) + 1e-12)
    proj = base @ d
    lo, span = proj.min(), max(np.ptp(proj), 1e-6)
    lx, ly = lean

    def fn(V):
        t = V[:, 2].copy()
        s = np.clip(((V[:, :2] @ d) - lo) / span, 0, 1)
        zt = h - drop * s
        V[:, 2] = z0 + t * zt
        V[:, 0] += lx * t ** power
        V[:, 1] += ly * t ** power
        return V

    part.warp(fn)
    part.outward()
    return part


def lattice_mast(h, b0=12.0, b1=4.0, panels=8, leg_r=0.9, brace_r=0.35, head=(14.0, 5.0, 5.0),
                 mat="wire_white", head_mat="metal", z0=0.0):
    """tapered square lattice pylon centred on the origin; head = (w across the line, d, h) box on top, or None"""
    g = Group()
    zs = np.linspace(z0, z0 + h, panels + 1)
    half = np.interp(zs, [z0, z0 + h], [b0 / 2, b1 / 2])
    corners = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    legs, braces = [], []
    for sx, sy in corners:
        legs.append(((sx * half[0], sy * half[0], zs[0]), (sx * half[-1], sy * half[-1], zs[-1])))
    for i in range(panels):
        a, b = half[i], half[i + 1]
        za, zb = zs[i], zs[i + 1]
        for j in range(4):
            (sx, sy), (tx, ty) = corners[j], corners[(j + 1) % 4]
            braces.append(((sx * a, sy * a, za), (tx * b, ty * b, zb)))
            braces.append(((tx * a, ty * a, za), (sx * b, sy * b, zb)))
            braces.append(((sx * b, sy * b, zb), (tx * b, ty * b, zb)))
    g.add(struts(legs, r=leg_r, n=8, mat=mat))
    g.add(struts(braces, r=brace_r, n=5, mat=mat))
    if head:
        w, dd, hh = head
        g.add(box(w, dd, hh, 0, 0, z0 + h - hh * 0.5, mat=head_mat, roof=head_mat))
    return g


def deck_on_piers(path3, w=8.0, t=1.6, mat="concrete", top=None, pier_every=40.0, pier_r=1.2, pier_mat="concrete",
                  skip_ends=1, pier_min_h=1.5):
    """bridge/viaduct deck swept along a 3D path (z = deck top) plus round piers every ~pier_every metres"""
    g = Group()
    P = np.asarray(path3, float)
    sec = [(-w / 2, -t), (w / 2, -t), (w / 2, 0.0), (-w / 2, 0.0)]
    deck = sweep(P, sec, mat=mat)
    if top:
        zc = deck.V[deck.F].mean(1)
        fa = deck.V[deck.F]
        nz = np.cross(fa[:, 1] - fa[:, 0], fa[:, 2] - fa[:, 0])
        nz = nz[:, 2] / (np.linalg.norm(nz, axis=1) + 1e-12)
        deck.fm[nz > 0.7] = top
    g.add(deck)
    Q = resample(P, pier_every)
    for q in Q[skip_ends:len(Q) - skip_ends]:
        hh = q[2] - t
        if hh > pier_min_h:
            g.add(cylinder(pier_r, hh, 0.0, n=12, mat=pier_mat).move(q[0], q[1], 0))
    return g


def castle_turret(r, h, spire_h, mat="#F3E3CF", roof="#4FB3C8", n=24):
    """round tower with a conical spire, at the origin"""
    return Group(cylinder(r, h, 0.0, n=n, mat=mat),
                 cone(r * 1.25, 0.05, spire_h, h, n=n, mat=roof))


def poly_xy(poly):
    p = as_polygon(poly)
    if isinstance(p, MultiPolygon):
        p = max(p.geoms, key=lambda q: q.area)
    return p


def long_axis(poly):
    """(centre (2,), unit long-axis vector, length, width) of a polygon's minimum rotated rectangle"""
    p = poly_xy(poly)
    c = np.asarray(p.minimum_rotated_rectangle.exterior.coords)[:4]
    e1, e2 = c[1] - c[0], c[2] - c[1]
    if np.linalg.norm(e1) < np.linalg.norm(e2):
        e1, e2 = e2, e1
    return c.mean(0), e1 / np.linalg.norm(e1), float(np.linalg.norm(e1)), float(np.linalg.norm(e2))


def _s(v):
    return v if isinstance(v, str) and v and v.lower() != "nan" else None


def massing(k, refs, mat="white", roof=None, default_h=None, use_colour=False, skip=(), round_as="gabled",
            min_area=4.0, hscale=1.0, h_floor=None):
    """OSM 3D massing like k.osm_massing, but NaN-safe: an untagged roof:shape (NaN) is flat, not pitched
    (kit proposal / bug: osm_massing and osmdb.resolve_height treat NaN roof:shape as a pitched roof).
    use_colour: take each part's OSM colour (lightened 15 %) as its wall material."""
    from kit.palette import mix
    g = Group()
    for ref in refs:
        try:
            rows = k.osm_parts(ref)
        except Exception:  # noqa: BLE001
            continue
        if not [r for r in rows if r["kind"] == "part"]:
            rows = [r for r in k.osm_near(1.0, *k.osm_footprint(ref).representative_point().coords[0]) if r["id"] == ref]
            for r in rows:
                r["poly"] = k.osm_footprint(ref)
        for r in rows:
            if r["id"] in skip or r["poly"].area < min_area:
                continue
            h = r["h"] or default_h
            if not h:
                continue
            h *= hscale
            if h_floor and r["poly"].area > 800 and not (r["min_h"] or 0):
                h = max(h, h_floor)
            mh = (r["min_h"] or 0.0) * hscale
            rs = _s(r.get("roof_shape")) or "flat"
            rh = float(r.get("roof_h") or 0.0) if rs != "flat" else 0.0
            if rs == "round":
                rs = round_as
            m = mat
            c = _s(r.get("colour"))
            if use_colour and c and c.startswith("#") and len(c) == 7:
                m = mix(c.upper(), "#FFFFFF", 0.15)
            if h - mh < 0.3:
                continue
            from kit.mesh import roofed
            g.add(roofed(r["poly"], max(0.5, h - mh - rh), rh, rs, mh, m, roof or m))
    return g
