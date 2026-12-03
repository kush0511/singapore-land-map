# Promoted into the kit in round 2 (snapshot of landmarks/_zone_east.py, which stays importable for existing specs).
"""Shared helpers for the EAST zone landmark specs (Kallang, Geylang, Paya Lebar, Bedok, Tampines, Pasir Ris,
Punggol, Sengkang, Changi, Tekong, Ubin).

Import from a spec with:
    import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_east as E

Kit proposals (implemented here locally, see the report):
  hull(points, mat)                 closed convex solid from a 3D point cloud (hipped/pagoda roofs, kites,
                                    wedge roofs) - quickest way to a clean closed mesh with crisp creases
  lathe_ring(profile, sx, sy)       solid of revolution from a CLOSED (r, z) profile (annular bowls,
                                    terraced stadium rings, tanks with a hole) - kit revolve() only caps poles
  profile_shell(poly, zfun, ss)     a shell over any outline with an arbitrary radial profile z(s), incl. a
                                    central dip / oculus (Jewel's torus) - kit shell_over is single-peaked
  obox(L, W, h, cx, cy, brg)        a box given by its long axis bearing (brief-style parts)
  strip(p0, p1, w)                  a flat slab between two points (runways, taxiways, jetties, decks)
  aircraft(len, span)               a tiny generic airliner (fuselage, wings, tail) for aprons
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull
from shapely.geometry import Polygon

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit.mesh import Group, Part, as_polygon, cap, merge, prism, ring  # noqa: E402


# ---------------------------------------------------------------------------------------------- solids
def hull(pts, mat="white", smooth=False, top=None, top_nz=0.5):
    """closed convex solid around 3D points, faces outward; top: material for faces facing up (nz > top_nz)"""
    P = np.asarray(pts, float)
    h = ConvexHull(P)
    F = h.simplices.copy()
    c = P[h.vertices].mean(0)
    a, b, d = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    nrm = np.cross(b - a, d - a)
    flip = np.einsum("ij,ij->i", nrm, (a + b + d) / 3 - c) < 0
    F[flip] = F[flip][:, ::-1]
    part = Part(P, F, mat, smooth)
    if top:
        a, b, d = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
        nrm = np.cross(b - a, d - a)
        nz = nrm[:, 2] / (np.linalg.norm(nrm, axis=1) + 1e-12)
        part.fm[nz > top_nz] = top
    return part


def lathe_ring(profile, sx=1.0, sy=1.0, n=96, mat="concrete", smooth=False, mats=None):
    """revolve a CLOSED (r, z) profile (no repeat of the first point) about z; plan squashed to an ellipse by
    sx/sy. mats: optional per-profile-edge material list (edge i = point i -> i+1)."""
    P = np.asarray(profile, float)
    m = len(P)
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    cs, sn = np.cos(t) * sx, np.sin(t) * sy
    g = Group()
    for i in range(m):
        (r0, z0), (r1, z1) = P[i], P[(i + 1) % m]
        V = np.r_[np.c_[r0 * cs, r0 * sn, np.full(n, z0)], np.c_[r1 * cs, r1 * sn, np.full(n, z1)]]
        a = np.arange(n)
        b = (a + 1) % n
        F = np.r_[np.c_[a, b, b + n], np.c_[a, b + n, a + n]]
        g.add(Part(V, F, (mats[i] if mats else mat), smooth))
    out = merge(g)
    # orientation from the profile winding: CCW in (r, z) => faces outward with this vertex order
    area = 0.5 * sum(P[i][0] * P[(i + 1) % m][1] - P[(i + 1) % m][0] * P[i][1] for i in range(m))
    if area > 0:
        out.flip()
    return out


def profile_shell(poly, zfun, ss, apex=None, n=96, mat="white", cap_mat=None, smooth=True):
    """shell over an outline: ring i = apex + (outline - apex) * ss[i] at height zfun(ss[i]); ss runs from 1
    (rim) inward. The innermost ring is closed by a flat cap (cap_mat) - use it for an oculus / pool."""
    p = as_polygon(poly)
    base = ring(p, n, start_deg=0)
    c = np.array(p.centroid.coords[0]) if apex is None else np.asarray(apex, float)
    R = [np.c_[c + (base - c) * s, np.full(n, float(zfun(s)))] for s in ss]
    V = np.vstack(R)
    F = []
    for i in range(len(R) - 1):
        a = i * n + np.arange(n)
        b = i * n + (np.arange(n) + 1) % n
        F += [np.c_[a, b, b + n], np.c_[a, b + n, a + n]]
    sh = Part(V, np.vstack(F), mat, smooth)
    fa = sh.V[sh.F]
    if np.cross(fa[:, 1] - fa[:, 0], fa[:, 2] - fa[:, 0])[:, 2].sum() < 0:
        sh.flip()
    g = [sh]
    inner = R[-1]
    if Polygon(inner[:, :2]).area > 1:
        g.append(cap(Polygon(inner[:, :2]), inner[0, 2], True, cap_mat or mat))
    return merge(g)


def obox(L, W, h, cx=0.0, cy=0.0, brg=0.0, z0=0.0, mat="white", roof=None):
    """box L (along bearing brg) x W, centred at (cx, cy)"""
    p = Polygon([(-W / 2, -L / 2), (W / 2, -L / 2), (W / 2, L / 2), (-W / 2, L / 2)])
    b = prism(p, h, z0, mat, roof, bottom=z0 > 0)
    return b.turn(brg).move(cx, cy, 0)


def opoly(L, W, cx=0.0, cy=0.0, brg=0.0):
    """rectangle polygon L along bearing brg"""
    a = math.radians(brg)
    u = np.array([math.sin(a), math.cos(a)])
    v = np.array([math.cos(a), -math.sin(a)])
    c = np.array([cx, cy])
    return Polygon([c + sx * L / 2 * u + sy * W / 2 * v for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


def strip(p0, p1, w, z=0.3, t=0.3, mat="road", top=None):
    """flat slab of width w from 2D p0 to p1, top at z"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d)
    nrm = np.array([-d[1], d[0]]) / L * w / 2
    poly = Polygon([p0 - nrm, p1 - nrm, p1 + nrm, p0 + nrm])
    return prism(poly, t, z - t, mat, top or mat, bottom=z - t > 0)


def aircraft(length=60.0, span=None, mat="white", tail="#D9DDE2"):
    """generic airliner pointing +y (nose at +length/2), wheels at z=0"""
    span = span or length * 0.95
    r = length * 0.055
    g = Group()
    body = np.array([[0, -length / 2, r * 1.6], [0, length / 2 - r * 1.5, r * 1.6]])
    from kit.mesh import sweep, cone
    g.add(sweep(body, r, n=10, mat=mat))
    g.add(cone(r, 0.15 * r, r * 2.2, 0, n=10, mat=mat).rotate_x(-90).move(0, length / 2 - r * 1.5, r * 1.6))
    wing = Polygon([(-span / 2, -length * 0.12), (-r, length * 0.10), (r, length * 0.10), (span / 2, -length * 0.12),
                    (span / 2, -length * 0.17), (0, -length * 0.02), (-span / 2, -length * 0.17)])
    g.add(prism(wing, 0.8, r * 1.2, mat, mat, bottom=True))
    tp = Polygon([(-span * 0.18, -length / 2 + 1), (0, -length / 2 + length * 0.1), (span * 0.18, -length / 2 + 1),
                  (span * 0.18, -length / 2 - 1), (-span * 0.18, -length / 2 - 1)])
    g.add(prism(tp, 0.6, r * 2.2, mat, mat, bottom=True))
    fin = Polygon([(-length / 2 + 0.5, 0), (-length / 2 + length * 0.14, 0), (-length / 2 + 1.5, length * 0.16)])
    finp = prism(fin, 0.8, -0.4, tail, tail, bottom=True).rotate_x(90).rotate(90)
    g.add(finp.move(0, 0, r * 2.4))
    return merge(g)


def stripes(poly, z, pitch=12.0, w=3.0, brg=0.0, t=0.6, mat="white", margin=6.0):
    """parallel thin raised strips (skylights, solar rows, louvres) clipped to a roof polygon"""
    p = as_polygon(poly).buffer(-margin)
    if p.is_empty:
        return Group()
    a = math.radians(brg)
    u = np.array([math.sin(a), math.cos(a)])      # strip direction
    v = np.array([math.cos(a), -math.sin(a)])
    c = np.array(p.centroid.coords[0])
    R = max(p.bounds[2] - p.bounds[0], p.bounds[3] - p.bounds[1])
    g = Group()
    for o in np.arange(-R, R, pitch):
        q = c + o * v
        s = Polygon([q - R * u - w / 2 * v, q + R * u - w / 2 * v, q + R * u + w / 2 * v, q - R * u + w / 2 * v])
        s = s.intersection(p)
        if not s.is_empty and s.area > 4:
            g.add(prism(s, t, z, mat, mat))
    return merge(g) if len(g) else g


def terminal(k, outline, blocks, pier_h=18.0, wall="#DCE3E8:3", roof="#C3C9CF", block_roof=None, cap_h=None,
             skylights=None, extra=()):
    """airport terminal: the OSM outline extruded at pier height, with the higher processor block(s) cut out of
    it from brief rectangles. blocks: [(L, W, cx, cy, brg, h), ...] (brief offsets, metres east/north).
    skylights: (pitch, width, brg) roof strips on the blocks."""
    from shapely.ops import unary_union
    g = Group()
    fp = outline if hasattr(outline, "geom_type") else k.osm_footprint(outline)
    fp = fp.buffer(0)
    hi = []
    for (L, W, cx, cy, brg, h) in blocks:
        b = opoly(L, W, cx, cy, brg).intersection(fp)
        if not b.is_empty:
            hi.append((b, h))
    hiu = unary_union([b for b, _ in hi]) if hi else None
    low = fp.difference(hiu.buffer(0.01)) if hiu is not None else fp
    for p in ([low] if low.geom_type == "Polygon" else list(getattr(low, "geoms", []))):
        if p.area > 30:
            g.add(prism(p, pier_h, 0, wall, roof))
    for b, h in hi:
        for p in ([b] if b.geom_type == "Polygon" else list(b.geoms)):
            if p.area < 30:
                continue
            g.add(prism(p, h, 0, wall, block_roof or roof))
            if skylights:
                pitch, w, brg = skylights
                s = stripes(p, h, pitch, w, brg, 0.8, "wire_white", margin=8)
                if len(s.F) if hasattr(s, "F") else len(s):
                    g.add(s)
    for e in extra:
        g.add(e)
    return g


def gate_planes(piers, avoid, spacing=78.0, length=62.0, min_edge=140.0, max_n=24, seed=1, skip=None):
    """parked airliners nose-in along the long straight edges of pier polygons. avoid: polygon to keep clear
    (terminal outline incl. piers). skip(x, y) -> True to drop a stand (e.g. the landside side)."""
    from shapely.geometry import Point
    rng = np.random.default_rng(seed)
    g, used = Group(), []
    polys = [piers] if piers.geom_type == "Polygon" else list(piers.geoms)
    keep_out = avoid.buffer(4)
    for p in polys:
        c = np.asarray(p.exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            d = b - a
            L = np.linalg.norm(d)
            if L < min_edge:
                continue
            u = d / L
            nrm = np.array([u[1], -u[0]])                  # right of a->b = outside for CCW rings
            if p.contains(Point(*(a + d / 2 + nrm * 3))):
                nrm = -nrm
            for t in np.arange(spacing / 2, L - spacing / 2 + 1, spacing):
                q = a + u * t + nrm * (length / 2 + 7)
                if skip and skip(*q):
                    continue
                if keep_out.contains(Point(*q)) or keep_out.distance(Point(*q)) < length * 0.25:
                    continue
                if any(np.linalg.norm(q - o) < spacing * 0.8 for o in used):
                    continue
                used.append(q)
                ln = length * rng.choice([0.75, 0.9, 1.0, 1.15])
                brg = math.degrees(math.atan2(-nrm[0], -nrm[1]))     # nose toward the pier
                g.add(aircraft(ln).turn(brg).move(q[0] - nrm[0] * (length - ln) / 2,
                                                  q[1] - nrm[1] * (length - ln) / 2, 0))
                if len(used) >= max_n:
                    return g
    return g


def barrel(poly, wall_h, rise, mat="white", roof="metal", n=12, z0=0.0, along_long=True):
    """box on the polygon's minimum rotated rectangle with a barrel-vault roof (axis along the long side)"""
    from kit.mesh import sweep
    mr = as_polygon(poly).minimum_rotated_rectangle
    c = np.asarray(mr.exterior.coords)[:4]
    e1, e2 = c[1] - c[0], c[2] - c[1]
    if (np.linalg.norm(e1) < np.linalg.norm(e2)) == along_long:
        c = np.roll(c, -1, 0)
        e1, e2 = c[1] - c[0], c[2] - c[1]
    L, W = np.linalg.norm(e1), np.linalg.norm(e2)
    u = e1 / L
    mid0 = c[0] + e2 / 2
    t = np.linspace(0, math.pi, n + 1)
    sec = np.c_[np.cos(t) * W / 2, np.sin(t) * rise]
    path = np.array([[*mid0, z0 + wall_h], [*(mid0 + e1), z0 + wall_h]])
    vault = sweep(path, sec, mat=roof, smooth=True)
    return merge([prism(mr, wall_h, z0, mat, roof), vault])


def leaf(cx, cy, L, W, brg, z_eave, rise, mat="white", n=48):
    """a curved roof 'leaf': elliptical plan, shallow dome rising `rise` above its eave at z_eave, with a thin
    fascia down to z_eave - 2 so it reads as a separate overlapping roof"""
    from kit.mesh import ellipse
    from shapely import affinity
    p = affinity.translate(affinity.rotate(ellipse(W / 2, L / 2, n), -brg, origin=(0, 0)), cx, cy)
    ss = list(np.cos(np.linspace(0, math.pi / 2, 8))[:-1]) + [0.05]
    sh = profile_shell(p, lambda s: z_eave + rise * (1 - s ** 2), ss, n=n, mat=mat)
    return merge([sh, prism(p, 2.0, z_eave - 2.0, mat, mat, bottom=True)])


def canopy(poly, h, t=1.5, mat="white", top=None, col_r=0.9, col_step=24.0, col_mat="wire_white"):
    """open-sided roof on slender columns around its edge (pitch/court shelters)"""
    from kit.mesh import slab, cylinder
    p = as_polygon(poly)
    g = Group(slab(p, h, t, mat, top or mat))
    ring_ = p.buffer(-3).exterior
    for d in np.arange(0, ring_.length, col_step):
        q = ring_.interpolate(d)
        g.add(cylinder(col_r, h - t, 0, n=8, mat=col_mat).move(q.x, q.y, 0))
    return merge(g)
