"""Personality vignettes (the v6 touches), placed from real data and drawn as small 3D models in the same scene:
  ships   container ships on the Singapore Strait / Johor Strait sea (never on inland water or land)
  planes  parked airliners at real OSM aeroway=parking_position stands (Changi, Seletar, Paya Lebar)
  cranes  quay cranes at real OSM man_made=crane positions inside port zoning (Tuas, Pasir Panjang, city terminals)
They are icons, not measured objects: a uniform scale per view makes them readable (VIGNETTE_SCALE), and they carry
no anchors.  Year gating: cranes follow the port zoning of the year (city terminals vanish after 2027); planes need
airport zoning; ships are always there.
"""
from __future__ import annotations

import math

import numpy as np
import shapely
import shapely.ops
from shapely.geometry import Point, Polygon

from kit.mesh import Group, box, prism

VIGNETTE_SCALE = {"island": {"ship": 5.5, "plane": 10.0, "crane": 4.0},
                  "close": {"ship": 1.0, "plane": 1.0, "crane": 1.0}}
Z_CAP = 3.0          # vertical scale cap, so icon-sized ships and planes stay flat
SHIP_COLOURS = ["#D2483E", "#3E7CC2", "#E2A33B", "#4FA06B", "#8C6BB1", "#E8E4DA"]


def ship(rng, length=230.0):
    beam = length * 0.15
    L2 = length / 2
    hull = Polygon([(-beam / 2, -L2), (beam / 2, -L2), (beam / 2, L2 * 0.72), (0, L2), (-beam / 2, L2 * 0.72)])
    g = Group(prism(hull, 9.0, 0.0, "#B8423A", "#E8E4DA"))   # v6: red hull, pale deck
    g.add(box(beam * 0.9, length * 0.1, 16.0, cy=-L2 * 0.82, z0=9.0, mat="white", roof="white"))     # bridge aft
    rows = rng.integers(4, 8)
    for i in range(rows):
        y = -L2 * 0.62 + i * (L2 * 1.25 / rows)
        c = SHIP_COLOURS[rng.integers(len(SHIP_COLOURS))]
        g.add(box(beam * 0.84, L2 * 1.1 / rows, 5.0 + 2.5 * rng.integers(0, 3), cy=y, z0=9.0, mat=c, roof=c))
    return g


def plane(span=64.0):
    L = span * 1.0
    g = Group(box(5.5, L, 5.5, z0=2.0, mat="white", roof="white"))                      # fuselage
    g.add(prism(Polygon([(-span / 2, -2), (span / 2, -2), (3, 10), (-3, 10)]), 1.2, 4.0, "white", "white"))
    g.add(prism(Polygon([(-11, -L / 2), (11, -L / 2), (2, -L / 2 + 7), (-2, -L / 2 + 7)]), 1.0, 6.0, "white", "white"))
    g.add(box(1.0, 8.0, 10.0, cy=-L / 2 + 4, z0=6.5, mat="#2F6DB5", roof="#2F6DB5"))    # tail fin
    return g


def crane(out=55.0, h=45.0, w=24.0):
    """ship-to-shore gantry: two A-legs, a high beam and a boom reaching out over the water (+y)"""
    g = Group()
    for x in (-w / 2, w / 2):
        g.add(box(2.0, 18.0, h, cx=x, mat="#D2483E", roof="#D2483E"))
    g.add(box(w + 4, 22.0, 4.0, z0=h, mat="#D2483E", roof="#D2483E"))
    g.add(box(4.0, out + 30.0, 3.0, cy=out / 2 - 8, z0=h - 6, mat="#E8E4DA", roof="#E8E4DA"))  # boom
    g.add(box(8.0, 8.0, 8.0, z0=h + 4, mat="#E8E4DA", roof="#E8E4DA"))
    return g


def _thin(xy, d):
    """greedy thinning: keep points at least d apart"""
    keep = []
    for p in xy:
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= d * d for q in keep):
            keep.append(p)
    return np.array(keep).reshape(-1, 2)


def place(pack, cam, origin, land, zones, frame_poly, island, rng=None, log=print, sea_model_z=0.0, exclude=None):
    """exclude: drawn landmark extents; no crane or plane is placed within 80 m of them (a port spec that models its
    own quay cranes, e.g. tuas_port with _zone_west.quay_cranes, must not get a second set)"""
    """add vignettes to the scene pack; returns counts"""
    import geopandas as gpd
    from kit import palette as PAL  # noqa: F401
    from pipeline.scene import ROOT
    rng = rng or np.random.default_rng(11)
    SC = VIGNETTE_SCALE["island" if island else "close"]
    ink = 3 if island else 0
    counts = dict(ships=0, planes=0, cranes=0)
    named = gpd.read_parquet(ROOT / "data" / "osm" / "named_sg.parquet")
    sub = named[named.intersects(frame_poly)]

    def add(g, x, y, bearing, kind, z_model=0.0, ink_=None):
        sc = SC[kind]
        for p in g:
            q = p.copy().scale(sc, sc, min(sc, Z_CAP)).turn(bearing).move(x, y, z_model)
            pack.add_part(q, cam, origin, pack.new_id(), ink if ink_ is None else ink_)

    # cranes: OSM cranes inside port zoning, on the quay edge (within ~120 m of water)
    port = zones.get("port")
    if port is not None and not port.is_empty:
        cr = sub[sub.kind == "crane"]
        pts = np.array([(g.centroid.x, g.centroid.y) for g in cr.geometry])
        if len(pts):
            P = shapely.points(pts)
            edge = land.boundary
            ok = shapely.contains(port.buffer(60), P) & (shapely.distance(edge, P) < 150)
            if exclude is not None and not exclude.is_empty:
                ok &= ~shapely.contains(exclude.buffer(80), P)
            pts = _thin(pts[ok], cam.mpp * (34 if island else 22))
            for x, y in pts:
                # boom points to the nearest water
                q = shapely.ops.nearest_points(edge, Point(x, y))[0]
                brg = math.degrees(math.atan2(q.x - x, q.y - y)) % 360
                add(crane(), x, y, brg, "crane")
                counts["cranes"] += 1
    # planes: OSM parking positions inside airport zoning, nose towards the nearest building edge
    air = zones.get("airport")
    if air is not None and not air.is_empty:
        pp = sub[sub.kind == "parking_position"]
        pts = np.array([(g.centroid.x, g.centroid.y) for g in pp.geometry])
        if len(pts):
            ok = shapely.contains(air.buffer(100), shapely.points(pts))
            if exclude is not None and not exclude.is_empty:
                ok &= ~shapely.contains(exclude.buffer(80), shapely.points(pts))
            if island:
                # island icons are ~25 px: use the remote stands out on the open apron, not the contact gates
                # where a plane disappears against the terminal piers
                import geopandas as gpd
                bl = gpd.read_parquet(ROOT / "data" / "osm" / "buildings_sg.parquet", columns=["geometry"])
                bl = bl[bl.intersects(air.buffer(200))]
                bl = bl[bl.geometry.area > 3000]
                if len(bl):
                    near = shapely.distance(shapely.union_all(bl.geometry.values), shapely.points(pts))
                    ok &= near > 140.0
            pts = _thin(pts[ok], cam.mpp * (34 if island else 30))
            ctr = pts.mean(axis=0) if len(pts) else None
            for x, y in pts:
                brg = math.degrees(math.atan2(ctr[0] - x, ctr[1] - y)) % 360 if ctr is not None else 0.0
                add(plane(), x, y, brg, "plane", 0.0, 3)      # soft ink: a full outline turns a 20 px plane into a black cross
                counts["planes"] += 1
    # ships: on open sea inside the frame, away from land
    if island:
        # the Singapore Strait and the eastern approaches (south / east of the island): the frame's north edge is
        # Johor, which the map does not draw, so no ships there
        from kit import TO3414
        sx0, sy0 = TO3414.transform(103.55, 1.05)
        sx1, sy1 = TO3414.transform(104.25, 1.268)
        ex0, ey0 = TO3414.transform(104.06, 1.268)
        ex1, ey1 = TO3414.transform(104.25, 1.40)
        lanes = shapely.box(sx0, sy0, sx1, sy1).union(shapely.box(ex0, ey0, ex1, ey1))
        sea = frame_poly.intersection(lanes).difference(land.buffer(1500)).buffer(-cam.mpp * 30)
        if not sea.is_empty:
            minx, miny, maxx, maxy = sea.bounds
            pts = []
            tries = 0
            while len(pts) < 18 and tries < 4000:
                tries += 1
                x, y = rng.uniform(minx, maxx), rng.uniform(miny, maxy)
                if sea.contains(Point(x, y)) and all(math.hypot(x - a, y - b) > cam.mpp * 120 for a, b in pts):
                    pts.append((x, y))
            for x, y in pts:
                brg = (rng.choice([72.0, 252.0]) + rng.uniform(-14, 14)) % 360
                L = rng.uniform(200, 300)
                add(ship(rng, L), x, y, brg, "ship", sea_model_z)
                # wake: a pale wedge on the water behind the stern (v6)
                sc = SC["ship"]
                wk = Polygon([(-L * 0.07, -L * 0.5), (L * 0.07, -L * 0.5), (L * 0.2, -L * 1.05), (-L * 0.2, -L * 1.05)])
                add([prism(wk, 0.3, 0.0, "#9ED3EA", "#9ED3EA")], x, y, brg, "ship", sea_model_z, 2)   # no ink
                counts["ships"] += 1
    log(f"  vignettes {counts}")
    return counts
