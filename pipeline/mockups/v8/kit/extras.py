"""Kit helpers promoted from landmarks/_zone_south.py (round 2). Additive: nothing existing changed.

  resample(P, step)                 even arc-length resampling of a 2D/3D polyline
  catenary(p0, p1, sag, n)          parabolic sagging cable between two 3D points -> (n,3)
  lattice_mast(h, b0, b1, ...)      tapered 4-leg lattice pylon (wire legs + bracing, solid head)
  deck_on_piers(path3, w, t, ...)   deck swept along a 3D path (z = deck top) + round piers below
  thick_walls(poly, z0, z1, t)      walls with real thickness t (kit.walls is a zero-thickness skin)
Kit methods (kit/__init__.py): k.route(ways, n, smooth), k.massing_safe(...) and the functions above.
"""
from __future__ import annotations

import numpy as np

from .mesh import Group, box, cylinder, polys_of, prism, struts, sweep


def resample(P, step):
    """resample a 2D/3D polyline evenly by arc length (about `step` metres)"""
    P = np.asarray(P, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    m = max(2, int(d[-1] / step) + 1)
    s = np.linspace(0, d[-1], m)
    return np.c_[[np.interp(s, d, P[:, j]) for j in range(P.shape[1])]].T


def catenary(p0, p1, sag, n=24):
    """parabolic cable from p0 to p1 (3D) sagging `sag` metres at mid-span -> (n,3); draw it with sweep or struts"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    t = np.linspace(0, 1, n)
    P = p0[None] + (p1 - p0)[None] * t[:, None]
    P[:, 2] -= 4 * sag * t * (1 - t)
    return P


def lattice_mast(h, b0=12.0, b1=4.0, panels=8, leg_r=0.9, brace_r=0.35, head=(14.0, 5.0, 5.0),
                 mat="wire_white", head_mat="metal", z0=0.0):
    """tapered square lattice pylon centred on the origin; head = (w, d, h) box on top, or None"""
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


def thick_walls(poly, z0, z1, t=0.6, mat="white", top=None):
    """walls with real thickness: the ring between poly and poly.buffer(-t), extruded z0..z1 (closed solid with a
    wall-top). Use it for parapets, enclosures and open-roofed shells that are seen from above."""
    g = Group()
    for p in polys_of(poly):
        band = p.difference(p.buffer(-t, join_style="mitre"))
        if not band.is_empty:
            g.add(prism(band, z1 - z0, z0, mat, top or mat))
    return g


def route(k, ways, n=160, smooth=True):
    """join OSM line ways (refs like 'w123', any order / direction) into one ordered local (m,2) polyline by greedy
    end matching; smoothed with k.spline when smooth"""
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
