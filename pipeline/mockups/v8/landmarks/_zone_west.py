"""Shared helpers for the west / north / central-heartland landmark specs.

Import from a spec with:
    import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_west as W

Kit proposals (implemented here locally, see the report):
  quay_crane(...)      ship-to-shore container crane: two portal legs, boom over the water, machinery house
  quay_cranes(...)     a row of quay cranes along a wharf polyline
  chimney(...)         tapered stack with red/white aviation bands at the top
  lattice_mast(...)    tapered square lattice radio mast (wire members + a few solid nodes)
  pagoda(...)          n-tier Chinese pagoda (polygonal tiers with flared eaves) + finial
  tank(...)            storage tank (cylinder + shallow dome roof)
  oval_track(...)      flat racecourse / running track ring(s) on the ground
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import LineString, Polygon

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit.mesh import (Group, Part, as_polygon, beam, box, cone, cylinder, dome, merge, prism, rect,  # noqa: E402
                      regular, revolve, slab, struts)


def quay_crane(h=55.0, gauge=30.0, width=26.0, boom_out=60.0, boom_back=25.0, mat="#7FA6C9", house="white"):
    """STS container crane in local frame: +y = towards the water (boom), x = along the quay.
    Legs at y=0 (water side) and y=-gauge (land side); boom top at z=h."""
    g = Group()
    lw = 2.2
    for x in (-width / 2, width / 2):
        for y in (0.0, -gauge):
            g.add(box(lw, lw, h - 6, cx=x, cy=y, mat=mat))
        g.add(box(lw, gauge + lw, 2.5, cx=x, cy=-gauge / 2, z0=h * 0.32, mat=mat))   # sill beam
    g.add(box(width + lw, gauge + lw, 3.5, cx=0, cy=-gauge / 2, z0=h - 9.5, mat=mat))  # portal frame
    L = boom_out + gauge + boom_back
    g.add(box(6.0, L, 4.0, cx=0, cy=boom_out - L / 2, z0=h - 6.0, mat=mat))          # boom / girder
    g.add(box(10.0, 12.0, 7.0, cx=0, cy=-gauge - boom_back + 8, z0=h - 6.0, mat=house))  # machinery house
    g.add(box(3.0, 3.0, 14.0, cx=0, cy=-4.0, z0=h - 2.0, mat=mat))                   # apex post
    return g


def quay_cranes(path, n=None, spacing=90.0, water_side=1, **kw):
    """cranes placed along a local polyline (n, 2) facing water_side (+1 = left of travel, -1 = right)"""
    line = LineString(np.asarray(path)[:, :2])
    L = line.length
    n = n or max(1, int(L // spacing))
    g = Group()
    for i in range(n):
        d = (i + 0.5) * L / n
        p = line.interpolate(d)
        q = line.interpolate(min(L, d + 1.0))
        p0 = line.interpolate(max(0.0, d - 1.0))
        tx, ty = q.x - p0.x, q.y - p0.y
        ang = math.degrees(math.atan2(ty, tx))           # travel direction (maths angle)
        c = quay_crane(**kw)
        # crane +y must point to the water: left normal of travel is (ang + 90)
        rot = ang + (0 if water_side > 0 else 180)
        c.rotate(rot).move(p.x, p.y, 0)
        g.add(c)
    return g


def chimney(h, r0=9.0, r1=5.5, x=0.0, y=0.0, mat="#D8D4CC", bands=3, band_h=None):
    """tapered chimney with red/white aviation bands on the top ~quarter"""
    g = Group()
    band_h = band_h or h * 0.05
    top0 = h - 2 * bands * band_h
    g.add(cone(r0, r0 + (r1 - r0) * top0 / h, top0, 0.0, n=32, mat=mat).move(x, y, 0))
    for i in range(2 * bands):
        z0 = top0 + i * band_h
        ra = r0 + (r1 - r0) * z0 / h
        rb = r0 + (r1 - r0) * (z0 + band_h) / h
        g.add(cone(ra, rb, band_h, z0, n=32, mat="red" if i % 2 == 0 else "white").move(x, y, 0))
    return g


def lattice_mast(h, base=6.0, top=1.5, x=0.0, y=0.0, mat="wire_dark", panels=None, tip="red"):
    """square lattice radio mast (all thin members in wire), plus a small solid tip"""
    panels = panels or max(4, int(h / 8))
    segs = []
    zs = np.linspace(0, h, panels + 1)
    hw = lambda z: (base + (top - base) * z / h) / 2  # noqa: E731
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for a, b in zip(zs[:-1], zs[1:]):
        wa, wb = hw(a), hw(b)
        for i, (cx, cy) in enumerate(corners):
            nx, ny = corners[(i + 1) % 4]
            segs.append(((x + cx * wa, y + cy * wa, a), (x + cx * wb, y + cy * wb, b)))
            segs.append(((x + cx * wa, y + cy * wa, a), (x + nx * wb, y + ny * wb, b)))
            segs.append(((x + cx * wb, y + cy * wb, b), (x + nx * wb, y + ny * wb, b)))
    g = Group(struts(segs, r=0.35, n=4, mat=mat))
    g.add(box(top * 1.6, top * 1.6, 4.0, cx=x, cy=y, z0=h - 2.0, mat=tip))
    return g


def pagoda(levels=7, base_r=8.0, top_r=4.5, h=43.0, sides=8, x=0.0, y=0.0, wall="#F2E6CE", roof="#C9673F",
           eave=2.2, finial="gold", podium_h=2.0):
    """n-tier Chinese pagoda: polygonal storeys shrinking upwards, each capped by a flared eave ring"""
    g = Group()
    g.add(prism(regular(sides, base_r + eave + 2.0, x, y, 90 + 180 / sides), podium_h, 0.0, mat="stone"))
    fin_h = h * 0.12
    body = h - podium_h - fin_h
    sh = body / levels
    for i in range(levels):
        t = i / max(1, levels - 1)
        r = base_r + (top_r - base_r) * t
        z0 = podium_h + i * sh
        g.add(prism(regular(sides, r, x, y, 90 + 180 / sides), sh * 0.72, z0, mat=wall))
        # flared eave: a shallow frustum from r+eave down-out to the tier above
        g.add(revolve([(r + eave, z0 + sh * 0.70), (r + eave * 0.9, z0 + sh * 0.80), (r * 0.8, z0 + sh)],
                      n=sides, mat=roof, smooth=False, start_deg=90 + 180 / sides).move(x, y, 0))
    g.add(cone(top_r * 0.35, 0.15, fin_h, h - fin_h, n=12, mat=finial).move(x, y, 0))
    return g


def tank(r, h, x=0.0, y=0.0, mat="#EDEBE4", roof_h=None):
    roof_h = r * 0.12 if roof_h is None else roof_h
    g = Group(cylinder(r, h, 0.0, n=40, mat=mat).move(x, y, 0))
    if roof_h > 0.2:
        g.add(dome(r, roof_h, z0=h, n=40, rings=4, mat=mat).move(x, y, 0))
    return g


def oval_track(length, width, lanes=((0.0, 22.0, "#B9895F"), (24.0, 30.0, "#8DBF5E")), z=0.4, cx=0.0, cy=0.0,
               rot=0.0):
    """flat stadium-oval rings on the ground: lanes = [(inset_from_outer, ring_width, colour)];
    length/width = outer dimensions; rot = maths degrees CCW"""
    from shapely import affinity
    r = width / 2.0
    core = LineString([(-length / 2 + r, 0), (length / 2 - r, 0)])
    g = Group()
    for inset, w, col in lanes:
        outer = core.buffer(r - inset, quad_segs=24)
        inner = core.buffer(r - inset - w, quad_segs=24)
        ring = outer.difference(inner)
        ring = affinity.translate(affinity.rotate(ring, rot, origin=(0, 0)), cx, cy)
        g.add(prism(ring, z, 0.0, mat=col))
    return g
