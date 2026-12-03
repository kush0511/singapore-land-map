"""Mesh core of the landmark kit: Part / Group and every geometric primitive, in metres, pure numpy.

Conventions
  * local frame: x right, y forward (= the item's bearing), z up; metres; ground = z 0
  * a Part is a triangle mesh with one material name per face and a smooth flag per face
  * every transform returns self, so calls chain:  box(10, 20, 30).move(0, 5).rotate(15)
  * rotate(deg) is about +z, counter-clockwise seen from above (maths sense).  To turn a part to a compass
    bearing use .turn(bearing_deg) (clockwise, like a compass).
  * hard edges = separate vertices (prisms, caps); smooth surfaces share vertices and set smooth=True
"""
from __future__ import annotations

import math

import mapbox_earcut as earcut
import numpy as np
import shapely
from shapely.geometry import LineString, MultiPolygon, Polygon, box as _sbox

TAU = 2 * math.pi


# ---------------------------------------------------------------------------------------------- Part / Group
class Part:
    __slots__ = ("V", "F", "fm", "sm", "name")

    def __init__(self, V, F, mat="white", smooth=False, name=""):
        self.V = np.asarray(V, float).reshape(-1, 3)
        self.F = np.asarray(F, np.int64).reshape(-1, 3)
        n = len(self.F)
        self.fm = np.full(n, mat, dtype=object) if isinstance(mat, str) else np.asarray(mat, dtype=object)
        self.sm = np.full(n, bool(smooth)) if np.isscalar(smooth) else np.asarray(smooth, bool)
        self.name = name

    # --- bookkeeping
    def copy(self):
        return Part(self.V.copy(), self.F.copy(), self.fm.copy(), self.sm.copy(), self.name)

    def parts(self):
        return [self]

    def __iter__(self):
        return iter([self])

    @property
    def nf(self):
        return len(self.F)

    def bounds(self):
        return self.V.min(0), self.V.max(0)

    def mat(self, m):
        """set the material of every face"""
        self.fm[:] = m
        return self

    def named(self, n):
        self.name = n
        return self

    # --- transforms (in place, chainable)
    def apply(self, M, t=(0, 0, 0)):
        M = np.asarray(M, float)
        self.V = self.V @ M.T + np.asarray(t, float)
        if np.linalg.det(M) < 0:
            self.F = self.F[:, ::-1].copy()
        return self

    def move(self, dx=0.0, dy=0.0, dz=0.0):
        if hasattr(dx, "__len__"):
            dx, dy, dz = (list(dx) + [0, 0, 0])[:3]
        self.V = self.V + np.array([dx, dy, dz], float)
        return self

    def rotate(self, deg, origin=(0, 0)):
        """about +z, counter-clockwise from above"""
        a = math.radians(deg)
        c, s = math.cos(a), math.sin(a)
        o = np.array([origin[0], origin[1], 0.0])
        return self.move(*-o).apply([[c, -s, 0], [s, c, 0], [0, 0, 1]]).move(*o)

    def turn(self, bearing_deg, origin=(0, 0)):
        """compass sense: clockwise from above (a part pointing +y ends up pointing at bearing)"""
        return self.rotate(-bearing_deg, origin)

    def rotate_x(self, deg, origin=(0, 0, 0)):
        """tilt about the x axis (positive lifts +y up)"""
        a = math.radians(deg)
        c, s = math.cos(a), math.sin(a)
        o = np.asarray(origin, float)
        return self.move(*-o).apply([[1, 0, 0], [0, c, -s], [0, s, c]]).move(*o)

    def rotate_y(self, deg, origin=(0, 0, 0)):
        """tilt about the y axis (positive tips +z towards +x)"""
        a = math.radians(deg)
        c, s = math.cos(a), math.sin(a)
        o = np.asarray(origin, float)
        return self.move(*-o).apply([[c, 0, s], [0, 1, 0], [-s, 0, c]]).move(*o)

    def scale(self, sx, sy=None, sz=None, origin=(0, 0, 0)):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        o = np.asarray(origin, float)
        return self.move(*-o).apply(np.diag([sx, sy, sz])).move(*o)

    def mirror_x(self, x0=0.0):
        return self.scale(-1, 1, 1, origin=(x0, 0, 0))

    def mirror_y(self, y0=0.0):
        return self.scale(1, -1, 1, origin=(0, y0, 0))

    def shear_z(self, kx=0.0, ky=0.0, z0=0.0):
        """lean: x += kx*(z-z0), y += ky*(z-z0)  (vertical things lean without changing height)"""
        dz = self.V[:, 2] - z0
        self.V = self.V + np.stack([kx * dz, ky * dz, np.zeros_like(dz)], 1)
        return self

    def warp(self, fn):
        """fn(V (n,3)) -> V' (n,3); free-form deformation"""
        self.V = np.asarray(fn(self.V.copy()), float)
        return self

    def flip(self):
        self.F = self.F[:, ::-1].copy()
        return self

    def signed_volume(self):
        a, b, c = self.V[self.F[:, 0]], self.V[self.F[:, 1]], self.V[self.F[:, 2]]
        return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6)

    def outward(self):
        """make a closed mesh's faces point outward (fixes lofts/sweeps built 'inside out')"""
        if self.signed_volume() < 0:
            self.flip()
        return self


class Group(list):
    """a list of Parts sharing the Part transform API"""

    def __init__(self, *items):
        super().__init__()
        for it in items:
            self.add(it)

    def add(self, *items):
        for it in items:
            if it is None:
                continue
            if isinstance(it, Part):
                self.append(it)
            else:
                for p in it:
                    self.add(p)
        return self

    def parts(self):
        return list(self)

    def copy(self):
        return Group(*[p.copy() for p in self])

    def _each(self, fn, *a, **k):
        for p in self:
            getattr(p, fn)(*a, **k)
        return self

    def mat(self, m):
        return self._each("mat", m)

    def named(self, n):
        return self._each("named", n)

    def move(self, *a, **k):
        return self._each("move", *a, **k)

    def rotate(self, *a, **k):
        return self._each("rotate", *a, **k)

    def turn(self, *a, **k):
        return self._each("turn", *a, **k)

    def rotate_x(self, *a, **k):
        return self._each("rotate_x", *a, **k)

    def rotate_y(self, *a, **k):
        return self._each("rotate_y", *a, **k)

    def scale(self, *a, **k):
        return self._each("scale", *a, **k)

    def mirror_x(self, *a, **k):
        return self._each("mirror_x", *a, **k)

    def mirror_y(self, *a, **k):
        return self._each("mirror_y", *a, **k)

    def shear_z(self, *a, **k):
        return self._each("shear_z", *a, **k)

    def warp(self, *a, **k):
        return self._each("warp", *a, **k)

    def apply(self, *a, **k):
        return self._each("apply", *a, **k)

    def bounds(self):
        lo = np.min([p.V.min(0) for p in self if len(p.V)], 0)
        hi = np.max([p.V.max(0) for p in self if len(p.V)], 0)
        return lo, hi

    @property
    def nf(self):
        return sum(p.nf for p in self)


def merge(parts, name=""):
    """concatenate parts into one Part (keeps per-face materials / smooth flags)"""
    parts = [p for p in Group(*parts) if p.nf]
    if not parts:
        return Part(np.zeros((0, 3)), np.zeros((0, 3), int), "white", name=name)
    Vs, Fs, off = [], [], 0
    for p in parts:
        Vs.append(p.V)
        Fs.append(p.F + off)
        off += len(p.V)
    return Part(np.vstack(Vs), np.vstack(Fs), np.concatenate([p.fm for p in parts]),
                np.concatenate([p.sm for p in parts]), name or parts[0].name)


# ---------------------------------------------------------------------------------------------- 2D helpers
def as_polygon(poly):
    """shapely Polygon/MultiPolygon, list of (x, y), or (n,2) array -> oriented (CCW exterior) geometry"""
    if isinstance(poly, (Polygon, MultiPolygon)):
        g = poly
    elif hasattr(poly, "geom_type"):
        g = shapely.make_valid(poly)
    else:
        g = Polygon(np.asarray(poly, float)[:, :2])
    if not g.is_valid:
        g = g.buffer(0)
    if isinstance(g, Polygon):
        return shapely.geometry.polygon.orient(g, 1.0)
    return MultiPolygon([shapely.geometry.polygon.orient(p, 1.0) for p in getattr(g, "geoms", [g])
                         if p.geom_type == "Polygon" and not p.is_empty])


def polys_of(g):
    g = as_polygon(g)
    return [g] if isinstance(g, Polygon) else list(g.geoms)


def rect(w, d, cx=0.0, cy=0.0):
    return _sbox(cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2)


def circle(r, n=48, cx=0.0, cy=0.0, ry=None):
    t = np.linspace(0, TAU, n, endpoint=False)
    ry = r if ry is None else ry
    return Polygon(np.c_[cx + r * np.cos(t), cy + ry * np.sin(t)])


def ellipse(rx, ry, n=48, cx=0.0, cy=0.0):
    return circle(rx, n, cx, cy, ry)


def regular(n, r, cx=0.0, cy=0.0, start_deg=90.0):
    t = np.radians(start_deg) + np.linspace(0, TAU, n, endpoint=False)
    return Polygon(np.c_[cx + r * np.cos(t), cy + r * np.sin(t)])


def ring(poly, n, start_deg=None):
    """resample the exterior of a polygon to n points, evenly by arc length, CCW.
    start_deg: begin at the point hit by a ray from the centroid at that angle (aligns rings for lofts)"""
    p = as_polygon(poly)
    if isinstance(p, MultiPolygon):
        p = max(p.geoms, key=lambda q: q.area)
    ext = LineString(np.asarray(p.exterior.coords))
    L = ext.length
    if start_deg is not None:
        c = p.centroid
        a = math.radians(start_deg)
        far = LineString([(c.x, c.y), (c.x + 1e6 * math.cos(a), c.y + 1e6 * math.sin(a))])
        hit = ext.intersection(far)
        pts = [hit] if hit.geom_type == "Point" else list(getattr(hit, "geoms", []))
        s0 = ext.project(pts[0]) if pts else 0.0
    else:
        s0 = 0.0
    s = (s0 + np.linspace(0, L, n, endpoint=False)) % L
    return np.array([ext.interpolate(v).coords[0] for v in s])


def triangulate(poly):
    """earcut triangulation of a (multi)polygon with holes -> (V2 (n,2), F (m,3)) with CCW triangles"""
    Vs, Fs, off = [], [], 0
    for p in polys_of(poly):
        rings = [np.asarray(p.exterior.coords)[:-1]] + [np.asarray(r.coords)[:-1] for r in p.interiors]
        rings = [r for r in rings if len(r) >= 3]
        if not rings:
            continue
        v = np.vstack(rings)
        ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
        f = np.asarray(earcut.triangulate_float64(v, ends), np.int64).reshape(-1, 3)
        if len(f):
            a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
            cr = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
            f[cr < 0] = f[cr < 0][:, ::-1]
        Vs.append(v)
        Fs.append(f + off)
        off += len(v)
    if not Vs:
        return np.zeros((0, 2)), np.zeros((0, 3), np.int64)
    return np.vstack(Vs), np.vstack(Fs)


# ---------------------------------------------------------------------------------------------- solids
def cap(poly, z=0.0, up=True, mat="white"):
    """flat horizontal polygon (with holes) at height z"""
    v2, f = triangulate(poly)
    V = np.c_[v2, np.full(len(v2), float(z))]
    return Part(V, f if up else f[:, ::-1], mat)


def walls(poly, z0, z1, mat="white"):
    """vertical walls of a polygon's rings from z0 to z1 (z0/z1 may be per-vertex arrays for sloped tops).
    A zero-thickness skin facing outward (the back side is culled/dark): use it to close a solid you build from caps
    and roofs. For a free-standing wall, parapet or open shell seen from both sides use kit.thick_walls(poly, z0, z1, t)."""
    Vs, Fs, off = [], [], 0
    for p in polys_of(poly):
        for ri, r in enumerate([p.exterior, *p.interiors]):
            a = np.asarray(r.coords)[:-1, :2]          # 2D only (3D rings from GeoJSON with z)
            n = len(a)
            if n < 3:
                continue
            # outward faces need the exterior counter-clockwise and holes clockwise. OSM outlines and shapely
            # buffer() rings are often clockwise, so check each ring and flip its triangles (not its vertices, so
            # per-vertex z0/z1 arrays keep their order)
            sa = 0.5 * float(np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1]))
            flip = (sa < 0) if ri == 0 else (sa > 0)
            b = np.roll(a, -1, 0)
            za0 = np.broadcast_to(np.asarray(z0, float), (n,)) if np.ndim(z0) == 0 else np.asarray(z0, float)
            za1 = np.broadcast_to(np.asarray(z1, float), (n,)) if np.ndim(z1) == 0 else np.asarray(z1, float)
            zb0, zb1 = np.roll(za0, -1), np.roll(za1, -1)
            V = np.stack([np.c_[a, za0], np.c_[b, zb0], np.c_[b, zb1], np.c_[a, za1]], 1).reshape(-1, 3)
            i = np.arange(n) * 4
            F = np.r_[np.c_[i, i + 1, i + 2], np.c_[i, i + 2, i + 3]]
            if flip:
                F = F[:, ::-1]
            Vs.append(V)
            Fs.append(F + off)
            off += len(V)
    if not Vs:
        return Part(np.zeros((0, 3)), np.zeros((0, 3)), mat)
    return Part(np.vstack(Vs), np.vstack(Fs), mat)


def prism(poly, h, z0=0.0, mat="white", roof=None, bottom=False):
    """extrude a polygon (holes allowed) from z0 to z0+h. roof = material of the top face (default = mat)"""
    p = as_polygon(poly)
    g = Group(walls(p, z0, z0 + h, mat), cap(p, z0 + h, True, roof or mat))
    if bottom:
        g.add(cap(p, z0, False, mat))
    return merge(g)


def box(w, d, h, cx=0.0, cy=0.0, z0=0.0, mat="white", roof=None):
    """w along x, d along y, centred on (cx, cy), from z0 up"""
    return prism(rect(w, d, cx, cy), h, z0, mat, roof, bottom=z0 > 0)


def slab(poly, z, t=1.0, mat="white", top=None):
    """a thin horizontal plate (deck, canopy, sky bridge) whose top is at z"""
    return prism(poly, t, z - t, mat, top, bottom=True)


def beam(p0, p1, w, t, mat="white", z_top=None):
    """a straight rectangular beam / bridge deck between two 3D points (width w, depth t, top at the points)"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    if len(p0) == 2:
        p0, p1 = np.r_[p0, z_top or 0.0], np.r_[p1, z_top or 0.0]
    d = p1 - p0
    L = float(np.linalg.norm(d))
    part = box(L, w, t, z0=-t, mat=mat)
    part.move(L / 2, 0, 0)
    pitch = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
    part.rotate_y(-pitch)
    part.rotate(math.degrees(math.atan2(d[1], d[0])))
    return part.move(*p0)


def loft(rings, zs=None, mat="white", smooth=False, caps=True, closed=True):
    """skin a stack of rings. rings: list of (n,2) with zs, or list of (n,3). All rings need the same n
    (use ring(poly, n) to resample). closed=False lofts open polylines (a ribbon / curved wall)."""
    R = []
    for i, r in enumerate(rings):
        r = np.asarray(r, float)
        if r.shape[1] == 2:
            r = np.c_[r, np.full(len(r), float(zs[i]))]
        R.append(r)
    n = len(R[0])
    assert all(len(r) == n for r in R), "loft rings must have equal point counts (use ring(poly, n))"
    V = np.vstack(R)
    F = []
    m = n if closed else n - 1
    for i in range(len(R) - 1):
        a = i * n + np.arange(m)
        b = i * n + (np.arange(m) + 1) % n
        F.append(np.c_[a, b, b + n])
        F.append(np.c_[a, b + n, a + n])
    side = Part(V, np.vstack(F), mat, smooth)
    g = Group(side)
    if caps and closed:
        for r, up in ((R[0], False), (R[-1], True)):
            if np.ptp(r[:, 2]) < 1e-6 and len(r) >= 3:
                pol = Polygon(r[:, :2])
                if pol.area > 1e-6:
                    g.add(cap(pol, r[0, 2], up, mat))
    out = merge(g)
    if caps and closed:
        out.outward()
    return out


def tower(poly, h, z0=0.0, taper=1.0, twist=0.0, n=None, steps=12, mat="glass", roof=None, smooth=False,
          bulge=0.0):
    """a tower whose plan scales from 1 at the base to `taper` at the top and rotates by `twist` degrees.
    bulge > 0 swells the middle (cigar), < 0 pinches it. Straight prism when taper=1, twist=0, bulge=0."""
    if taper == 1.0 and twist == 0.0 and bulge == 0.0:
        return prism(poly, h, z0, mat, roof)
    p = as_polygon(poly)
    if isinstance(p, MultiPolygon):
        p = max(p.geoms, key=lambda q: q.area)
    n = n or max(16, len(p.exterior.coords) * 3)
    base = ring(p, n, start_deg=0)
    c = np.array(p.centroid.coords[0])
    rs, zs = [], []
    for t in np.linspace(0, 1, steps + 1):
        s = 1 + (taper - 1) * t + bulge * 4 * t * (1 - t)
        a = math.radians(twist * t)
        R2 = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        rs.append((base - c) @ R2.T * s + c)
        zs.append(z0 + h * t)
    part = loft(rs, zs, mat, smooth)
    if roof:
        top = part.F[:, :].copy()
        zc = part.V[part.F].mean(1)
        isroof = (np.abs(zc[:, 2] - (z0 + h)) < 1e-6)
        part.fm[isroof] = roof
    return part


def stepped(poly, tiers, mat="white", roof=None):
    """setback tower: tiers = [(height, inset_m), ...] from the ground up; each tier is the base plan
    shrunk by inset (negative inset grows). Returns one Part."""
    p = as_polygon(poly)
    z, g = 0.0, Group()
    for h, inset in tiers:
        q = p.buffer(-inset, join_style="mitre") if inset else p
        if q.is_empty:
            break
        g.add(prism(q, h, z, mat, roof))
        z += h
    return merge(g)


def revolve(profile, n=48, mat="white", smooth=True, sx=1.0, sy=1.0, crease_deg=40.0, cap_ends=True,
            start_deg=0.0, sweep_deg=360.0):
    """lathe: profile = [(r, z), ...] bottom to top, revolved about the z axis. sx/sy squash the plan into an
    ellipse. A profile point with r=0 becomes a pole. Sharp profile corners (> crease_deg) stay hard edges.
    sweep_deg < 360 makes a partial (open) solid of revolution."""
    P = np.asarray(profile, float)
    full = abs(sweep_deg - 360.0) < 1e-6
    nseg = n if full else max(2, int(round(n * sweep_deg / 360)))
    t = np.radians(start_deg) + np.radians(sweep_deg) * np.arange(nseg if full else nseg + 1) / nseg
    cs, sn = np.cos(t) * sx, np.sin(t) * sy
    m = len(t)
    # split profile at creases into separately-smoothed strips
    cuts = [0]
    for i in range(1, len(P) - 1):
        d0, d1 = P[i] - P[i - 1], P[i + 1] - P[i]
        a = math.degrees(math.acos(np.clip(np.dot(d0, d1) / (np.linalg.norm(d0) * np.linalg.norm(d1) + 1e-12), -1, 1)))
        if a > crease_deg:
            cuts.append(i)
    cuts.append(len(P) - 1)
    g = Group()
    for s0, s1 in zip(cuts[:-1], cuts[1:]):
        Q = P[s0:s1 + 1]
        V = np.concatenate([np.c_[r * cs, r * sn, np.full(m, z)] for r, z in Q])
        F = []
        for i in range(len(Q) - 1):
            a = i * m + np.arange(nseg)
            b = i * m + (np.arange(nseg) + 1) % m if full else i * m + np.arange(nseg) + 1
            # r == 0 rows produce degenerate triangles; drop them
            if Q[i][0] > 1e-9:
                F.append(np.c_[a, b, b + m])
            if Q[i + 1][0] > 1e-9:
                F.append(np.c_[a, b + m, a + m])
        if F:
            g.add(Part(V, np.vstack(F), mat, smooth))
    if cap_ends and full:
        if P[0][0] > 1e-9:
            g.add(cap(ellipse(P[0][0] * sx, P[0][0] * sy, n), P[0][1], False, mat))
        if P[-1][0] > 1e-9:
            g.add(cap(ellipse(P[-1][0] * sx, P[-1][0] * sy, n), P[-1][1], True, mat))
    out = merge(g)
    # profile written top-to-bottom or clockwise -> faces inward; fix by orientation of the first strip
    if full and out.nf:
        a, b, c = out.V[out.F[:, 0]], out.V[out.F[:, 1]], out.V[out.F[:, 2]]
        nrm = np.cross(b - a, c - a)
        cen = (a + b + c) / 3
        radial = np.c_[cen[:, 0], cen[:, 1], np.zeros(len(cen))]
        if np.einsum("ij,ij->i", nrm, radial).sum() < 0:
            out.flip()
    return out


def cylinder(r, h, z0=0.0, n=40, mat="white", ry=None, smooth=True):
    return revolve([(r, z0), (r, z0 + h)], n, mat, smooth, sy=(ry / r if ry else 1.0))


def cone(r0, r1, h, z0=0.0, n=40, mat="white", smooth=True):
    return revolve([(r0, z0), (r1, z0 + h)], n, mat, smooth)


def ellipsoid(rx, ry, rz, z0=0.0, n=40, rings=16, zmin=-1.0, zmax=1.0, mat="white"):
    """ellipsoid centred at z0 (+rz up). zmin/zmax in [-1, 1] cut it (zmin=0 -> dome sitting on z0)."""
    ts = np.linspace(math.asin(np.clip(zmin, -1, 1)), math.asin(np.clip(zmax, -1, 1)), rings + 1)
    prof = [(math.cos(t), math.sin(t)) for t in ts]
    prof = [(r if r > 1e-6 else 0.0, z) for r, z in prof]
    part = revolve(prof, n, mat, True, sx=rx, sy=ry, crease_deg=89)
    part.V[:, 2] = part.V[:, 2] * rz + z0
    return part


def sphere(r, cx=0.0, cy=0.0, cz=0.0, n=24, mat="white"):
    return ellipsoid(r, r, r, 0.0, n, max(8, n // 2), mat=mat).move(cx, cy, cz)


def dome(rx, h, ry=None, z0=0.0, n=48, rings=12, mat="white", power=1.0):
    """a dome of plan radii (rx, ry) and height h sitting on z0. power<1 is fuller (onion-ish), >1 pointier"""
    ry = rx if ry is None else ry
    ts = np.linspace(0, math.pi / 2, rings + 1)
    prof = [(math.cos(t), math.sin(t) ** power) for t in ts]
    prof[-1] = (0.0, prof[-1][1])
    part = revolve(prof, n, mat, True, sx=rx, sy=ry, crease_deg=89)
    part.V[:, 2] = part.V[:, 2] * h + z0
    return part


def torus(R, r, z0=0.0, n=64, m=16, mat="white", ry_scale=1.0, squash=1.0):
    """ring torus around z: major radius R, tube radius r (squash < 1 flattens the tube vertically)"""
    t = np.linspace(0, TAU, m, endpoint=False)
    prof = [(R + r * math.cos(a), z0 + r * squash * math.sin(a)) for a in t]
    P = np.asarray(prof + [prof[0]])
    u = np.linspace(0, TAU, n, endpoint=False)
    V = np.concatenate([np.c_[rr * np.cos(u), rr * np.sin(u) * ry_scale, np.full(n, z)] for rr, z in P[:-1]])
    F = []
    for i in range(m):
        a = i * n + np.arange(n)
        b = i * n + (np.arange(n) + 1) % n
        j = ((i + 1) % m) * n
        a2, b2 = j + np.arange(n), j + (np.arange(n) + 1) % n
        F += [np.c_[a, b, b2], np.c_[a, b2, a2]]
    return Part(V, np.vstack(F), mat, True).outward()


# ---------------------------------------------------------------------------------------------- curves
def frames(path, up=(0, 0, 1)):
    """up-referenced frames along a 3D polyline: T tangent, S horizontal side (left), U = T x S (up-ish).
    Falls back to the previous side vector where the path runs vertically."""
    P = np.asarray(path, float)
    T = np.gradient(P, axis=0) if len(P) > 2 else np.repeat(P[1:2] - P[:1], len(P), 0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    u = np.asarray(up, float)
    S = np.zeros_like(P)
    prev = None
    for i in range(len(P)):
        s = np.cross(u, T[i])
        if np.linalg.norm(s) < 1e-3:
            s = prev if prev is not None else np.cross([0, 1.0, 0], T[i])
        s = s - np.dot(s, T[i]) * T[i]
        s /= np.linalg.norm(s) + 1e-12
        S[i] = prev = s
    U = np.cross(T, S)
    return T, S, U


def sweep(path, section=1.0, n=10, mat="white", smooth=None, scale=None, twist_deg=0.0, closed=False,
          caps=True, up=(0, 0, 1)):
    """sweep a cross-section along a 3D polyline.
    section: radius (round tube with n sides) or an (m,2) polygon in the (side, up) plane, e.g. a deck
    rect(w, t) -> [(-w/2,-t),(w/2,-t),(w/2,0),(-w/2,0)]. scale: per-path-point multiplier (tapering)."""
    P = np.asarray(path, float)
    if closed:
        P = np.vstack([P, P[:1]])
    if np.isscalar(section):
        t = np.linspace(0, TAU, n, endpoint=False)
        S = np.c_[np.cos(t), np.sin(t)] * section
        smooth = True if smooth is None else smooth
    else:
        S = np.asarray(section.exterior.coords[:-1] if hasattr(section, "exterior") else section, float)
        smooth = False if smooth is None else smooth
    T, Sd, Ud = frames(P, up)
    sc = np.ones(len(P)) if scale is None else np.broadcast_to(np.asarray(scale, float), (len(P),))
    tw = np.radians(np.linspace(0, twist_deg, len(P)))
    rings = []
    for i in range(len(P)):
        c, s = math.cos(tw[i]), math.sin(tw[i])
        sx = S[:, 0] * c - S[:, 1] * s
        sy = S[:, 0] * s + S[:, 1] * c
        rings.append(P[i] + sc[i] * (np.outer(sx, Sd[i]) + np.outer(sy, Ud[i])))
    if not smooth:
        # hard edges along the section corners: build each side strip separately
        g = Group()
        m = len(S)
        for j in range(m):
            k2 = (j + 1) % m
            strip = [np.vstack([r[j], r[k2]]) for r in rings]
            V = np.vstack(strip)
            F = []
            for i in range(len(P) - 1):
                a = 2 * i
                F += [[a, a + 1, a + 3], [a, a + 3, a + 2]]
            g.add(Part(V, F, mat, False))
        if caps and not closed:
            for r, up_ in ((rings[0], False), (rings[-1], True)):
                c0 = r.mean(0)
                V = np.vstack([c0, r])
                F = [[0, 1 + j, 1 + (j + 1) % m] for j in range(m)]
                g.add(Part(V, F if up_ else [f[::-1] for f in F], mat, False))
        out = merge(g)
    else:
        out = loft(rings, mat=mat, smooth=True, caps=False)
        if caps and not closed:
            g = Group(out)
            m = len(S)
            for r, up_ in ((rings[0], False), (rings[-1], True)):
                c0 = r.mean(0)
                V = np.vstack([c0, r])
                F = [[0, 1 + j, 1 + (j + 1) % m] for j in range(m)]
                g.add(Part(V, F if up_ else [f[::-1] for f in F], mat, False))
            out = merge(g)
    if not closed and caps:
        out.outward()
    return out


def struts(segments, r=0.3, n=6, mat="metal"):
    """many thin round bars at once: segments = [(p0, p1), ...] 3D. Fast (vectorised)."""
    S = np.asarray(segments, float).reshape(-1, 2, 3)
    if not len(S):
        return Part(np.zeros((0, 3)), np.zeros((0, 3)), mat)
    p0, p1 = S[:, 0], S[:, 1]
    d = p1 - p0
    L = np.linalg.norm(d, axis=1, keepdims=True) + 1e-12
    t = d / L
    ref = np.where(np.abs(t[:, 2:3]) > 0.9, np.array([[1.0, 0, 0]]), np.array([[0, 0, 1.0]]))
    u = np.cross(t, ref)
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    v = np.cross(t, u)
    a = np.linspace(0, TAU, n, endpoint=False)
    off = (np.cos(a)[None, :, None] * u[:, None, :] + np.sin(a)[None, :, None] * v[:, None, :]) * r
    V = np.concatenate([p0[:, None, :] + off, p1[:, None, :] + off], 1)       # (k, 2n, 3)
    k = len(S)
    base = (np.arange(k) * 2 * n)[:, None]
    j = np.arange(n)[None, :]
    a0, b0 = base + j, base + (j + 1) % n
    a1, b1 = a0 + n, b0 + n
    F = np.concatenate([np.stack([a0, b0, b1], -1), np.stack([a0, b1, a1], -1)], 1).reshape(-1, 3)
    return Part(V.reshape(-1, 3), F, mat, True)


def polyline_segments(path, closed=False):
    P = np.asarray(path, float)
    segs = list(zip(P[:-1], P[1:]))
    if closed:
        segs.append((P[-1], P[0]))
    return segs


def surface(fn, nu=24, nv=12, mat="white", smooth=True, closed_u=False, closed_v=False, thickness=0.0):
    """parametric surface fn(u, v) -> (x, y, z) with u, v in [0, 1] (arrays in, arrays out).
    thickness > 0 gives it a solid skin (offset along normals) with rims, for shells and petals."""
    us = np.linspace(0, 1, nu + (0 if closed_u else 1), endpoint=not closed_u)
    vs = np.linspace(0, 1, nv + (0 if closed_v else 1), endpoint=not closed_v)
    U, Vv = np.meshgrid(us, vs, indexing="ij")
    X, Y, Z = fn(U, Vv)
    P = np.stack([np.broadcast_to(X, U.shape), np.broadcast_to(Y, U.shape), np.broadcast_to(Z, U.shape)], -1)
    a, b = P.shape[:2]
    idx = np.arange(a * b).reshape(a, b)
    F = []
    ia = range(a if closed_u else a - 1)
    jb = range(b if closed_v else b - 1)
    for i in ia:
        for j in jb:
            p, q = idx[i, j], idx[(i + 1) % a, j]
            r_, s = idx[(i + 1) % a, (j + 1) % b], idx[i, (j + 1) % b]
            F += [[p, q, r_], [p, r_, s]]
    V = P.reshape(-1, 3)
    F = np.asarray(F)
    part = Part(V, F, mat, smooth)
    if thickness <= 0:
        return part
    # vertex normals
    fa, fb, fc = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    fnrm = np.cross(fb - fa, fc - fa)
    vn = np.zeros_like(V)
    for k in range(3):
        np.add.at(vn, F[:, k], fnrm)
    vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
    V2 = V - vn * thickness
    nV = len(V)
    g = [Part(V, F, mat, smooth), Part(V2, F[:, ::-1], mat, smooth)]
    # rims along open borders
    border = []
    if not closed_u:
        border += [idx[0, :][::-1], idx[-1, :]]
    if not closed_v:
        border += [idx[:, 0], idx[:, -1][::-1]]
    for line in border:
        line = np.asarray(line)
        Vr = np.vstack([V[line], V2[line]])
        m = len(line)
        Fr = [[i, i + 1, m + i + 1] for i in range(m - 1)] + [[i, m + i + 1, m + i] for i in range(m - 1)]
        g.append(Part(Vr, Fr, mat, False))
    out = merge(g)
    if out.signed_volume() < 0:
        out.flip()
    return out


# ---------------------------------------------------------------------------------------------- repetition
def array(part, n, dx=0.0, dy=0.0, dz=0.0):
    g = Group()
    for i in range(n):
        g.add(part.copy().move(dx * i, dy * i, dz * i))
    return g


def radial(part, n, start_deg=0.0, step_deg=None, origin=(0, 0)):
    step = 360.0 / n if step_deg is None else step_deg
    g = Group()
    for i in range(n):
        g.add(part.copy().rotate(start_deg + step * i, origin))
    return g


def along(part, path, n=None, spacing=None, orient=True):
    """copies of part placed along a 3D polyline (each copy's +x follows the path when orient=True)"""
    P = np.asarray(path, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    L = s[-1]
    if n is None:
        n = max(2, int(L / spacing) + 1)
    g = Group()
    for t in np.linspace(0, L, n):
        i = min(np.searchsorted(s, t, side="right") - 1, len(seg) - 1)
        f = (t - s[i]) / (seg[i] + 1e-12)
        p = P[i] + f * (P[i + 1] - P[i])
        c = part.copy()
        if orient:
            d = P[i + 1] - P[i]
            c.rotate(math.degrees(math.atan2(d[1], d[0])))
        g.add(c.move(*p))
    return g


# ---------------------------------------------------------------------------------------------- roofs
def roofed(poly, wall_h, roof_h, shape="gabled", z0=0.0, mat="stone", roof="terracotta"):
    """a building with a pitched roof: shape gabled | hipped | pyramidal | dome | skillion | flat.
    Gabled / hipped work on the polygon's minimum rotated rectangle (ridge along the long side)."""
    p = as_polygon(poly)
    if shape in (None, "", "flat") or roof_h <= 0:
        return prism(p, wall_h, z0, mat, roof)
    body = prism(p, wall_h, z0, mat, roof)
    zt = z0 + wall_h
    if shape in ("dome", "onion"):
        mr = p.minimum_rotated_rectangle
        c = np.asarray(mr.exterior.coords)[:4]
        e1, e2 = c[1] - c[0], c[2] - c[1]
        rx, ry = np.linalg.norm(e1) / 2, np.linalg.norm(e2) / 2
        d = dome(rx, roof_h, ry, zt, n=32, rings=8, mat=roof, power=0.75 if shape == "onion" else 1.0)
        d.rotate(math.degrees(math.atan2(e1[1], e1[0])))
        cc = p.centroid
        return merge([body, d.move(cc.x, cc.y)])
    if shape == "pyramidal":
        ext = np.asarray(p.exterior.coords)[:-1]
        cc = np.array(p.centroid.coords[0])
        n = len(ext)
        V = np.vstack([np.c_[ext, np.full(n, zt)], [[cc[0], cc[1], zt + roof_h]]])
        F = [[i, (i + 1) % n, n] for i in range(n)]
        return merge([walls(p, z0, zt, mat), Part(V, F, roof)])
    mr = p.minimum_rotated_rectangle
    c = np.asarray(mr.exterior.coords)[:4]
    e1, e2 = c[1] - c[0], c[2] - c[1]
    if np.linalg.norm(e1) < np.linalg.norm(e2):
        c = np.roll(c, -1, 0)
        e1, e2 = c[1] - c[0], c[2] - c[1]
    L, Wd = np.linalg.norm(e1), np.linalg.norm(e2)
    ux, uy = e1 / L, e2 / Wd
    o = c[0]
    if p.area / max(mr.area, 1e-9) < 0.8:      # irregular plan: hipped over the rectangle would overhang
        shape = "pyramidal" if p.area < 400 else "flat"
        return roofed(p, wall_h, roof_h, shape, z0, mat, roof)

    def P(x, y, z):
        q = o + ux * x + uy * y
        return [q[0], q[1], z]

    zt2 = zt + roof_h
    hw = Wd / 2
    inset = hw if shape == "hipped" else 0.0
    inset = min(inset, L / 2 - 0.01)
    V = [P(0, 0, zt), P(L, 0, zt), P(L, Wd, zt), P(0, Wd, zt), P(inset, hw, zt2), P(L - inset, hw, zt2)]
    F = [[0, 1, 5], [0, 5, 4], [2, 3, 4], [2, 4, 5]]          # two long slopes
    if shape == "skillion":
        V = [P(0, 0, zt), P(L, 0, zt), P(L, Wd, zt2), P(0, Wd, zt2)]
        F = [[0, 1, 2], [0, 2, 3]]
        rf = Part(V, F, roof)
        gable = Group(Part([P(0, 0, zt), P(0, Wd, zt), P(0, Wd, zt2)], [[0, 2, 1]], mat),
                      Part([P(L, 0, zt), P(L, Wd, zt), P(L, Wd, zt2)], [[0, 1, 2]], mat))
        return merge([walls(mr, z0, zt, mat), rf, gable])
    rf = Part(V, F, roof)
    ends = Part([V[0], V[3], V[4], V[1], V[2], V[5]], [[0, 2, 1], [3, 4, 5]], roof if shape == "hipped" else mat)
    return merge([walls(mr, z0, zt, mat), cap(mr, zt, False, mat), rf, ends])


def shell_over(poly, h, apex=None, n=72, rings=14, a=2.0, b=0.5, z0=0.0, mat="white", base_h=0.0):
    """a dome / shell over ANY star-shaped outline (Esplanade, conservatories, Jewel): rings shrink toward
    `apex` (default: centroid; move it to make the shell rise off-centre) with height z = h * (1 - s^a)^b,
    s = 1 at the outline, 0 at the apex.  a=2,b=0.5 ellipsoidal; b=1 paraboloid; larger a = flatter top.
    base_h > 0 adds a vertical wall of that height under the shell."""
    p = as_polygon(poly)
    if isinstance(p, MultiPolygon):
        p = max(p.geoms, key=lambda q: q.area)
    base = ring(p, n, start_deg=0)
    c = np.array(p.centroid.coords[0]) if apex is None else np.asarray(apex, float)
    ss = np.cos(np.linspace(0, math.pi / 2, rings + 1))          # 1 -> 0, denser near the rim
    ss[-1] = 0.0
    R = []
    for s in ss[:-1]:
        z = z0 + base_h + h * (1 - s ** a) ** b
        R.append(np.c_[c + (base - c) * s, np.full(n, z)])
    V = np.vstack(R + [[[c[0], c[1], z0 + base_h + h]]]).reshape(-1, 3)
    F = []
    m = len(R)
    for i in range(m - 1):
        a0 = i * n + np.arange(n)
        b0 = i * n + (np.arange(n) + 1) % n
        F += [np.c_[a0, b0, b0 + n], np.c_[a0, b0 + n, a0 + n]]
    top = m * n
    a0 = (m - 1) * n + np.arange(n)
    b0 = (m - 1) * n + (np.arange(n) + 1) % n
    F.append(np.c_[a0, b0, np.full(n, top)])
    part = Part(V, np.vstack(F), mat, True)
    g = [part]
    if base_h > 0:
        g.append(walls(Polygon(base), z0, z0 + base_h, mat))
    out = merge(g)
    # outward = up for a shell
    fa = out.V[out.F]
    nz = np.cross(fa[:, 1] - fa[:, 0], fa[:, 2] - fa[:, 0])[:, 2]
    if nz.sum() < 0:
        out.flip()
    return out


def path_frame_points(path, offsets, up=(0, 0, 1)):
    """points offset from a 3D path in its (side, up) frame: offsets (n,2) per path point -> (n,3)"""
    P = np.asarray(path, float)
    T, S, U = frames(P, up)
    O = np.asarray(offsets, float)
    return P + O[:, :1] * S + O[:, 1:2] * U


def helix_along(path, r, pitch, phase_deg=0.0, samples_per_turn=24):
    """a helix of radius r wound around a (curved) 3D path; pitch = path length per turn"""
    P = np.asarray(path, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    L = s[-1]
    n = max(8, int(L / pitch * samples_per_turn))
    t = np.linspace(0, L, n)
    Q = np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1]), np.interp(t, s, P[:, 2])]
    ang = np.radians(phase_deg) + 2 * math.pi * t / pitch
    return path_frame_points(Q, np.c_[r * np.cos(ang), r * np.sin(ang)])


def shell_z(poly, h, p, apex=None, a=2.0, b=0.5, z0=0.0):
    """height of a shell_over() surface above local point p (same parameters) - to hang ribs/details on it.
    p may be one (x, y) point or an (n, 2) array (returns an array)"""
    P = np.asarray(p, float)
    if P.ndim == 2:
        return np.array([shell_z(poly, h, q, apex, a, b, z0) for q in P[:, :2]])
    pg = as_polygon(poly)
    if isinstance(pg, MultiPolygon):
        pg = max(pg.geoms, key=lambda q: q.area)
    c = np.array(pg.centroid.coords[0]) if apex is None else np.asarray(apex, float)
    d = np.asarray(p, float)[:2] - c
    L = float(np.linalg.norm(d))
    if L < 1e-6:
        return z0 + h
    far = LineString([tuple(c), tuple(c + d / L * 1e5)])
    hit = pg.exterior.intersection(far)
    pts = [hit] if hit.geom_type == "Point" else list(getattr(hit, "geoms", []))
    if not pts:
        return z0
    R = min(np.linalg.norm(np.array(q.coords[0]) - c) for q in pts)
    s = min(1.0, L / R)
    return z0 + h * max(0.0, 1 - s ** a) ** b
