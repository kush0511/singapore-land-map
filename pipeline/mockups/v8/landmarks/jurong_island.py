"""Jurong Island (amalgamated from seven islets 1995-2009, opened 14 Oct 2000) - the petrochemical island.

The ground draws the island itself; this spec adds what makes it read as Jurong Island: the white tank farms
and the forest of process stacks.
Data: every OSM man_made=storage_tank / gasometer polygon inside relation/15701697 (data/osm/named_sg.parquet,
plus building=storage_tank footprints from buildings_sg.parquet; duplicates merged by position) becomes a
white cylinder of its real diameter (polygons over 100 m across, e.g. basins mis-tagged as tanks, are skipped); every OSM man_made=chimney node becomes a stack.
Estimated: tank heights (half the diameter, clamped 10-22 m; small tanks <12 m across become squat 8-10 m),
gasometers (<26 m across) drawn as spheres on a short skirt, stack height 70 m (no height tags; brief gives
'columns est. 60-100 m'). The three 182 m Pulau Seraya chimneys are a separate item and are skipped here.
LM_XY island 1.0: the model spans the whole 9.5 km island; enlarging it would push tanks into the sea.
"""
import math
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_west as W  # noqa: E402

ANCHOR = dict(lon=103.691726, lat=1.265963, bearing=0)
LM_XY = {"island": 1.0}
SERAYA = (103.726917, 1.278989)       # pulau_seraya_chimneys item - skip stacks within 300 m of it
TANK = "#F1EFE9"


def _features(k):
    import geopandas as gpd
    from kit.osmdb import Named
    nm = Named.get()
    isl = nm.geometry("r15701697").buffer(150)
    s = nm._sg
    geo = gpd.GeoSeries.from_wkb(s.geometry) if s.geometry.dtype == object else s.geometry
    hit = geo.intersects(isl).values
    s, geo = s[hit], geo[hit]
    tanks = [(g, kd) for g, kd in zip(geo, s.kind) if kd in ("storage_tank", "gasometer") and g.geom_type != "Point"]
    stacks = [g for g, kd in zip(geo, s.kind) if kd == "chimney"]
    rows = k.osm.query(isl, parts=False)
    tanks += [(r["geometry"], "storage_tank") for r in rows if r.get("building") == "storage_tank"]
    return tanks, stacks


def build(k, item):
    g = k.Group()
    tanks, stacks = _features(k)
    seen = []
    for geom, kind in tanks:
        poly = k.frame.geom_to_local(geom)
        c = poly.centroid
        r = math.sqrt(poly.area / math.pi)
        if r < 3.0 or r > 50.0 or any(math.hypot(c.x - x, c.y - y) < max(r, rr) * 0.6 for x, y, rr in seen):
            continue
        seen.append((c.x, c.y, r))
        if kind == "gasometer" and r < 13.0:
            g.add(k.cylinder(r * 0.7, r * 0.5, n=12, mat=TANK).move(c.x, c.y, 0))
            g.add(k.sphere(r, c.x, c.y, r * 1.35, n=14, mat=TANK))
        elif r < 6.0:
            g.add(k.cylinder(r, 8.0 + r * 0.3, n=10, mat=TANK).move(c.x, c.y, 0))
        else:
            h = min(22.0, max(10.0, r))
            n = 22 if r > 15 else 14          # ~700 tanks: keep the whole island well under 100 k triangles
            g.add(k.cylinder(r, h, n=n, mat=TANK).move(c.x, c.y, 0))
            if r > 15:
                g.add(k.dome(r, r * 0.10, z0=h, n=n, rings=2, mat=TANK).move(c.x, c.y, 0))
    sx, sy = k.ll(*SERAYA)
    for p in stacks:
        q = k.frame.geom_to_local(p).centroid
        if math.hypot(q.x - sx, q.y - sy) < 300:
            continue
        g.add(W.chimney(70.0, r0=2.6, r1=2.0, x=q.x, y=q.y, mat="#DDD9D0", bands=2, band_h=3.5))
    return g
