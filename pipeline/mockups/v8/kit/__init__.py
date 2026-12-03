"""Landmark modelling kit (v8).

A landmark file  mockups/v8/landmarks/<item_id>.py  defines

    ANCHOR = dict(lon=103.8607, lat=1.2837, bearing=0)   # optional; default = items.csv lon/lat, bearing 0
    def build(k, item):                                   # k: Kit bound to that anchor, item: items.csv row
        tower = k.tower(k.rect(30, 60), 200, mat="glass")
        return [tower, ...]                               # Parts / Groups, local metres

Local frame: origin at the anchor, +y points along `bearing` (compass degrees, clockwise from north),
+x is 90 deg clockwise of that, z up, metres, z=0 = ground.  Every primitive returns a Part (or Group)
with chainable transforms: .move(dx,dy,dz) .rotate(deg) .turn(bearing) .rotate_x/.rotate_y(deg)
.scale(sx,sy,sz) .mirror_x() .shear_z(kx,ky) .warp(fn) .mat(name) .copy().
See AUTHORING.md for the full reference.
"""
from __future__ import annotations

import math

import numpy as np
import shapely
from pyproj import Transformer
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon

from . import mesh, palette
from .osmdb import _str  # noqa: E402  NaN-safe tag strings
from .mesh import (Group, Part, shell_over, shell_z, helix_along, path_frame_points, along, array, as_polygon, beam, box, cap, circle, cone, cylinder, dome, ellipse,
                   ellipsoid, loft, merge, polyline_segments, polys_of, prism, radial, rect, regular, revolve,
                   ring, roofed, slab, sphere, stepped, struts, surface, sweep, torus, tower, triangulate, walls)

TO3414 = Transformer.from_crs(4326, 3414, always_xy=True)
TO4326 = Transformer.from_crs(3414, 4326, always_xy=True)


class Frame:
    """anchor lon/lat (EPSG:4326) + bearing -> local metres <-> SVY21 (EPSG:3414)"""

    def __init__(self, lon, lat, bearing=0.0):
        self.lon, self.lat, self.bearing = float(lon), float(lat), float(bearing)
        self.x0, self.y0 = TO3414.transform(self.lon, self.lat)
        b = math.radians(self.bearing)
        self.fwd = np.array([math.sin(b), math.cos(b)])
        self.right = np.array([math.cos(b), -math.sin(b)])

    def to_world(self, xy):
        xy = np.asarray(xy, float)
        return np.c_[self.x0 + xy[..., 0] * self.right[0] + xy[..., 1] * self.fwd[0],
                     self.y0 + xy[..., 0] * self.right[1] + xy[..., 1] * self.fwd[1]]

    def to_local(self, XY):
        XY = np.asarray(XY, float) - [self.x0, self.y0]
        return np.c_[XY[..., 0] * self.right[0] + XY[..., 1] * self.right[1],
                     XY[..., 0] * self.fwd[0] + XY[..., 1] * self.fwd[1]]

    def geom_to_local(self, g):
        return shapely.transform(g, lambda a: self.to_local(a))

    def geom_to_world(self, g):
        return shapely.transform(g, lambda a: self.to_world(a))

    def part_to_world(self, p: Part) -> Part:
        q = p.copy()
        q.V = np.c_[self.to_world(p.V[:, :2]), p.V[:, 2]]
        return q


class Kit:
    """the object handed to build(k, item). All geometry in local metres (see module doc)."""

    # geometry primitives (see kit/mesh.py for signatures)
    Part, Group = Part, Group
    box, prism, slab, beam, tower, stepped, loft = map(staticmethod, (box, prism, slab, beam, tower, stepped, loft))
    revolve, cylinder, cone, ellipsoid, sphere, dome, torus = map(staticmethod, (revolve, cylinder, cone, ellipsoid,
                                                                                 sphere, dome, torus))
    sweep, struts, surface, cap, walls, roofed, merge = map(staticmethod, (sweep, struts, surface, cap, walls,
                                                                         roofed, merge))
    array, radial, along = map(staticmethod, (array, radial, along))
    shell_over, shell_z, helix_along, path_frame_points = map(staticmethod, (shell_over, shell_z, helix_along,
                                                                          path_frame_points))

    # round 2 (promoted from landmarks/_zone_south.py): see kit/extras.py
    from .extras import catenary as _cat, deck_on_piers as _dop, lattice_mast as _lm, resample as _rs, \
        thick_walls as _tw
    catenary, deck_on_piers, lattice_mast, resample, thick_walls = map(staticmethod, (_cat, _dop, _lm, _rs, _tw))
    year = None          # the view year while build() runs (int, or "far"); also passed as build(k, item, year)

    def route(self, ways, n=160, smooth=True):
        """chain OSM ways (refs, any order / direction) into one ordered, smoothed local polyline (m,2)"""
        from .extras import route
        return route(self, ways, n=n, smooth=smooth)
    rect, circle, ellipse, regular, ring, polys_of, as_polygon, triangulate, polyline_segments = map(
        staticmethod, (rect, circle, ellipse, regular, ring, polys_of, as_polygon, triangulate, polyline_segments))
    np, math, shapely, affinity = np, math, shapely, affinity
    Polygon, MultiPolygon, LineString, Point = Polygon, MultiPolygon, LineString, Point
    MATERIALS = palette.MATERIALS

    def __init__(self, frame: Frame, item=None, osm=None):
        self.frame = frame
        self.item = item or {}
        self._osm = osm

    # ---------------------------------------------------------------- location helpers
    @property
    def lon(self):
        return self.frame.lon

    @property
    def lat(self):
        return self.frame.lat

    @property
    def bearing(self):
        return self.frame.bearing

    def ll(self, lon, lat):
        """lon/lat -> local (x, y) metres"""
        X, Y = TO3414.transform(lon, lat)
        return tuple(self.frame.to_local(np.array([[X, Y]]))[0])

    def poly_ll(self, coords):
        """polygon from [(lon, lat), ...] -> local shapely Polygon"""
        return Polygon([self.ll(lo, la) for lo, la in coords])

    # ---------------------------------------------------------------- OSM
    @property
    def osm(self):
        if self._osm is None:
            from .osmdb import OSM
            self._osm = OSM.get()
        return self._osm

    def osm_footprint(self, ref):
        """footprint of an OSM building/part by id ('w123', 'r456', or 'way/123') as a local Polygon"""
        g = self.osm.geometry(ref)
        if g is None:
            raise KeyError(f"OSM {ref} not in data/osm (run pipeline/osm_process.py, or fetch it with osm_fetch --ids)")
        return self.frame.geom_to_local(g)

    def osm_near(self, radius=60.0, x=0.0, y=0.0, parts=False):
        """OSM rows (dicts with local 'poly') whose footprint touches a circle around local (x, y)"""
        X, Y = self.frame.to_world(np.array([[x, y]]))[0]
        rows = self.osm.query(Point(X, Y).buffer(radius), parts=parts)
        for r in rows:
            r["poly"] = self.frame.geom_to_local(r["geometry"])
        return rows

    def osm_parts(self, within, buffer=1.0, include_outline=False):
        """building:part rows inside a local polygon or an OSM ref; each row has local 'poly', 'h', 'min_h',
        'roof_shape', 'roof_h', 'colour', 'material', 'id'"""
        if isinstance(within, str):
            area = self.osm.geometry(within)
        else:
            area = self.frame.geom_to_world(as_polygon(within))
        rows = self.osm.query(area.buffer(buffer), parts=True, within=True)
        if not include_outline:
            rows = [r for r in rows if r["kind"] == "part"] or rows
        for r in rows:
            r["poly"] = self.frame.geom_to_local(r["geometry"])
        return rows

    def osm_massing(self, within, mat="glass", roof=None, default_h=None, min_area=4.0, podium=None, podium_below=60.0,
                    skip=(), override=None):
        """real OSM 3D massing for a site -> Group.
        within: an OSM ref, a list of refs, or a local polygon. For each outline its building:parts are used
        (height, min_height, roof shape); an outline without parts is extruded with its own height.
        mat/roof: tower materials; podium: material for parts lower than podium_below m (default = mat);
        skip: OSM ids to leave out; override: {osm_id: dict(h=.., min_h=.., mat=.., roof=.., roof_shape=..)}"""
        refs = within if isinstance(within, (list, tuple)) else [within]
        rows, seen = [], set()
        for ref in refs:
            got = self.osm_parts(ref)
            if isinstance(ref, str) and not [r for r in got if r["kind"] == "part"]:
                row = self.osm.query(self.osm.geometry(ref).representative_point().buffer(0.5), parts=False)
                row = [r for r in row if r["id"] == ref] or got
                for r in row:
                    r["poly"] = self.frame.geom_to_local(r["geometry"])
                got = row
            for r in got:
                if r["id"] not in seen:
                    seen.add(r["id"])
                    rows.append(r)
        g = Group()
        override = override or {}
        for r in rows:
            if r["id"] in skip or r["poly"].area < min_area:
                continue
            o = override.get(r["id"], {})
            h = o.get("h", r["h"] or default_h)
            if not h:
                continue
            mh = o.get("min_h", r["min_h"])
            rs = o.get("roof_shape", _str(r.get("roof_shape")) or "flat")     # NaN roof:shape = flat
            rh = o.get("roof_h", r["roof_h"] or 0.0) if rs != "flat" else 0.0
            low = h < podium_below
            m = o.get("mat", (podium or mat) if low else mat)
            rf = o.get("roof", roof or m)
            if h - mh < 0.3:
                continue
            g.add(roofed(r["poly"], max(0.5, h - mh - rh), rh, rs, mh, m, rf))
        return g

    def osm_line(self, ref):
        """any OSM way (path, bridge, outline) from data/osm/raw/named or the buildings table -> local (n,2)"""
        from .osmdb import Named
        nm = Named.get()
        ref = str(ref)
        key = ref if ref[0] in "wnr" else "w" + ref
        for table in (nm.ways, nm.rels):          # relations too (named_sg.parquet keys 'r...', e.g. Marina Barrage)
            if key in table:
                return self.frame.to_local(table[key])
        g = self.osm.geometry(key)
        if g is None:
            raise KeyError(f"OSM {ref} not found (fetch it: osm_fetch.py ROOT --named 'way(ID);')")
        g = g if g.geom_type == "Polygon" else max(g.geoms, key=lambda q: q.area)
        return self.frame.to_local(np.asarray(g.exterior.coords))

    def osm_point(self, ref):
        from .osmdb import Named
        key = str(ref) if str(ref)[0] == "n" else "n" + str(ref)
        return tuple(self.frame.to_local(Named.get().nodes[key][None])[0])

    def osm_named(self, name):
        """ids of named OSM features matching a substring (e.g. 'Helix')"""
        from .osmdb import Named
        return Named.get().find(name)

    # ---------------------------------------------------------------- curves & helpers
    @staticmethod
    def arc(r, a0_deg, a1_deg, n=24, cx=0.0, cy=0.0, z=0.0):
        """points on a circular arc (maths angles, CCW from +x)"""
        t = np.radians(np.linspace(a0_deg, a1_deg, n))
        return np.c_[cx + r * np.cos(t), cy + r * np.sin(t), np.full(n, float(z))]

    @staticmethod
    def helix(r, length, turns, n=200, phase_deg=0.0, axis="x", z=0.0):
        """helix around the x axis (bridges) or z axis (towers), centred on the origin"""
        t = np.linspace(0, 1, n)
        a = np.radians(phase_deg) + 2 * math.pi * turns * t
        if axis == "x":
            return np.c_[(t - 0.5) * length, r * np.cos(a), z + r * np.sin(a)]
        return np.c_[r * np.cos(a), r * np.sin(a), z + t * length]

    @staticmethod
    def bezier(ctrl, n=48):
        """Bezier curve through control points (2D or 3D)"""
        Q = np.asarray(ctrl, float)
        pts = []
        for tt in np.linspace(0, 1, n):
            R = Q.copy()
            while len(R) > 1:
                R = (1 - tt) * R[:-1] + tt * R[1:]
            pts.append(R[0])
        return np.asarray(pts)

    @staticmethod
    def spline(pts, n=64, closed=False):
        """Catmull-Rom curve through points (2D or 3D)"""
        P = np.asarray(pts, float)
        if closed:
            P = np.vstack([P[-1:], P, P[:2]])
        else:
            P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
        out = []
        segs = len(P) - 3
        per = max(2, n // segs)
        for i in range(segs):
            p0, p1, p2, p3 = P[i:i + 4]
            for t in np.linspace(0, 1, per, endpoint=False):
                t2, t3 = t * t, t * t * t
                out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                                  + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
        if not closed:
            out.append(P[-2])
        return np.asarray(out)

    @staticmethod
    def offset_curve(pts, d):
        """2D polyline offset sideways by d (left positive)"""
        P = np.asarray(pts, float)[:, :2]
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
        return P + d * np.c_[-T[:, 1], T[:, 0]]

    @staticmethod
    def band(pts, w):
        """a 2D strip polygon of width w along a polyline (paths, decks, canals)"""
        return LineString(np.asarray(pts, float)[:, :2]).buffer(w / 2, cap_style="flat", join_style="round")

    # ---------------------------------------------------------------- compound helpers
    @staticmethod
    def terraces(poly, levels, mat="concrete", deck="green_roof", t=1.2, trees=0, tree_r=2.5):
        """planter decks / terraced podium: levels = [(z_top, inset_m), ...]; each level is the plan shrunk by
        inset with a green top and a thin edge. trees = trees per 1000 m2 of deck (small round crowns)."""
        p = as_polygon(poly)
        g = Group()
        rng = np.random.default_rng(7)
        z_prev = 0.0
        for z, inset in levels:
            q = p.buffer(-inset, join_style="mitre") if inset else p
            if q.is_empty:
                continue
            g.add(prism(q, z - z_prev, z_prev, mat, deck))
            if trees:
                n = int(q.area / 1000 * trees)
                minx, miny, maxx, maxy = q.bounds
                pts = []
                while len(pts) < n:
                    x, y = rng.uniform(minx, maxx), rng.uniform(miny, maxy)
                    if q.buffer(-tree_r).contains(Point(x, y)):
                        pts.append((x, y))
                g.add(Kit.trees(pts, tree_r, z_base=z))
            z_prev = z
        return g

    @staticmethod
    def trees(points, r=3.0, h=None, z_base=0.0, mat="tree"):
        """lollipop trees (short trunk + round crown) at local points; h = total height (default 2.4 r)"""
        h = h or 2.4 * r
        g = Group()
        crown = ellipsoid(r, r, r * 0.9, 0.0, n=10, rings=6, mat=mat)
        trunk = cylinder(r * 0.18, h - 1.6 * r, 0.0, n=6, mat="steel_dark", smooth=False)
        for x, y in points:
            g.add(trunk.copy().move(x, y, z_base), crown.copy().move(x, y, z_base + h - 0.9 * r))
        return g

    @staticmethod
    def hdb(levels=12, length=60.0, depth=14.0, mat="white", roof="#EE9B2F"):
        """a reference HDB slab block (12 storeys ~ 36 m), for scale"""
        return box(length, depth, levels * 3.0, mat=mat, roof=roof)

    @staticmethod
    def gridshell(fn, nu=16, nv=8, r=0.4, skin="glass_clear", rib="wire", skin_nu=None, skin_nv=None):
        """glazed shell with ribs: fn(u, v) -> xyz as for surface(); returns Group(skin, ribs)"""
        sk = surface(fn, skin_nu or nu * 2, skin_nv or nv * 2, mat=skin)
        segs = []
        us, vs = np.linspace(0, 1, nu + 1), np.linspace(0, 1, 4 * nv + 1)
        for u in us:
            X, Y, Z = fn(np.full_like(vs, u), vs)
            P = np.c_[np.broadcast_to(X, vs.shape), np.broadcast_to(Y, vs.shape), np.broadcast_to(Z, vs.shape)]
            segs += polyline_segments(P)
        us2, vs2 = np.linspace(0, 1, 4 * nu + 1), np.linspace(0, 1, nv + 1)
        for v in vs2:
            X, Y, Z = fn(us2, np.full_like(us2, v))
            P = np.c_[np.broadcast_to(X, us2.shape), np.broadcast_to(Y, us2.shape), np.broadcast_to(Z, us2.shape)]
            segs += polyline_segments(P)
        return Group(sk, struts(segs, r, 5, rib))

    @staticmethod
    def wheel(R, hub_h, rim_r=1.2, spokes=28, cabins=28, cab=(5.0, 3.0), width=6.0, mat="metal",
              cabin_mat="glass_clear", bearing_axis=0.0):
        """observation wheel standing in the x-z plane (axis along y), centre at height hub_h"""
        t = np.linspace(0, 2 * math.pi, 97)
        g = Group()
        for yy in (-width / 2, width / 2):
            rim = np.c_[R * np.cos(t), np.full_like(t, yy), hub_h + R * np.sin(t)]
            g.add(sweep(rim, rim_r, 6, mat))
        segs = []
        for i in range(spokes):
            a = 2 * math.pi * i / spokes
            for yy in (-width / 2, width / 2):
                segs.append(((0, yy * 0.2, hub_h), (R * math.cos(a), yy, hub_h + R * math.sin(a))))
        g.add(struts(segs, rim_r * 0.25, 4, "wire"))
        for i in range(cabins):
            a = 2 * math.pi * (i + 0.5) / cabins
            cx, cz = (R + cab[1] * 0.4) * math.cos(a), hub_h + (R + cab[1] * 0.4) * math.sin(a)
            g.add(ellipsoid(cab[1] / 2, cab[0] / 2, cab[1] / 2, cz, n=10, rings=6, mat=cabin_mat).move(cx, 0, 0))
        g.add(cylinder(rim_r * 1.8, width * 1.2, -width * 0.6, 12, mat).rotate_x(90).move(0, 0, hub_h))
        return g.rotate(bearing_axis)


def _promote():
    """round 2: helpers the zone modellers wrote, promoted onto Kit (only names Kit does not already have)
    from kit/zone_cbd.py (hip_roof, colonial, wedge, raked, bowed, clock_tower, arch_rib) and kit/zone_east.py
    (profile_shell, lathe_ring, barrel, leaf, canopy, gate_planes, aircraft)."""
    from . import zone_cbd as _c, zone_east as _e
    names = {_c: ("hip_roof", "colonial", "wedge", "raked", "bowed", "clock_tower", "arch_rib"),
             _e: ("profile_shell", "lathe_ring", "barrel", "leaf", "canopy", "gate_planes", "aircraft")}
    for mod, ns in names.items():
        for n in ns:
            f = getattr(mod, n, None)
            if f is not None and not hasattr(Kit, n):
                setattr(Kit, n, staticmethod(f))


_promote()
