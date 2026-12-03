"""Pulau Bukom (Shell depot 1891, refinery 1961; since 2025 Aster Chemicals and Energy) - the refinery island
facing Pasir Panjang and Sentosa, packed with white tank farms.

Data: island outline OSM way/23446401 plus the adjoining Bukom Kechil / Busing islands from the 2025 land mask. Tanks: OSM man_made=storage_tank / gasometer polygons on the island,
plus every round Overture building footprint on it (circularity > 0.8 - the refinery is barely mapped in OSM,
but Overture traces its tanks), each drawn as a white cylinder of its real diameter; other Overture
footprints stay with the generic city.
Estimated: tank heights (half the diameter, clamped 10-22 m), small gas spheres. Process columns and flare
stacks are not placed: no source gives their positions or heights (brief: 'est. 60-100 m, low').
"""
import math

ANCHOR = dict(lon=103.768144, lat=1.232775, bearing=0)
LM_XY = {"island": 1.0}       # tanks sit on their real positions; enlarging would push them into the sea
TANK = "#F1EFE9"


def _islands(k):
    """Pulau Bukom (OSM way/23446401) + Bukom Kechil / Busing: the 2025 land-mask islands within 1.8 km"""
    import geopandas as gpd
    from shapely.ops import unary_union
    from kit.osmdb import Named
    from pipeline.catalog import ROOT
    c = k.Point(k.frame.x0, k.frame.y0).buffer(1800)
    land = gpd.read_file(ROOT / "data" / "coastline" / "land_2025.geojson").to_crs(3414)
    polys = [q for g in land.geometry for q in getattr(g, "geoms", [g]) if q.intersects(c) and q.area < 5e6]
    return unary_union(polys + [Named.get().geometry("w23446401")])


def _tank_polys(k):
    import geopandas as gpd
    from kit.osmdb import Named
    from pipeline.overture import Overture
    nm = Named.get()
    isl = _islands(k).buffer(60)
    s = nm._sg
    geo = gpd.GeoSeries.from_wkb(s.geometry) if s.geometry.dtype == object else s.geometry
    out = [(g, kd) for g, kd in zip(geo, s.kind) if kd in ("storage_tank", "gasometer") and g.geom_type != "Point"
           and isl.intersects(g)]
    ov = Overture.get()
    for i in ov.query(isl):
        p = ov.geoms[i]
        if p.geom_type != "Polygon" or ov.area[i] < 150 or not isl.contains(p.centroid):
            continue
        if 4 * math.pi * p.area / p.length ** 2 > 0.80:
            out.append((p, "storage_tank"))
    return out


def build(k, item):
    g = k.Group()
    seen = []
    for geom, kind in _tank_polys(k):
        poly = k.frame.geom_to_local(geom)
        c = poly.centroid
        r = math.sqrt(poly.area / math.pi)
        if r < 3.0 or r > 50.0 or any(math.hypot(c.x - x, c.y - y) < max(r, rr) * 0.6 for x, y, rr in seen):
            continue
        seen.append((c.x, c.y, r))
        if kind == "gasometer" and r < 13.0:
            g.add(k.cylinder(r * 0.7, r * 0.5, n=12, mat=TANK).move(c.x, c.y, 0))
            g.add(k.sphere(r, c.x, c.y, r * 1.35, n=14, mat=TANK))
        else:
            h = min(22.0, max(10.0, r)) if r >= 6.0 else 8.0 + r * 0.3
            n = 22 if r > 15 else 14
            g.add(k.cylinder(r, h, n=n, mat=TANK).move(c.x, c.y, 0))
            if r > 15:
                g.add(k.dome(r, r * 0.10, z0=h, n=n, rings=2, mat=TANK).move(c.x, c.y, 0))
    return g
