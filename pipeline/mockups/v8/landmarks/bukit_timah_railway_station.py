"""Bukit Timah Railway Station (1932, FMS Railways; closed 1 Jul 2011; now a Rail Corridor node).

A tiny single-storey cottage station: cream walls, red clay-tile hipped roof with deep eaves, beside the
preserved track on the green Rail Corridor. Data: OSM way/241116507 (25.5 x 7 m outline). Heights are
estimates from photos (walls c. 3.5 m, ridge c. 6 m); the rail strip follows the station's long axis.
SCALE: the whole station is ~6 m tall and 25 m long, smaller than the 15 m icon threshold in AUTHORING 6.3,
so it gets a modest close-up exaggeration; it stands alone in the forest corridor (nothing to compare with).
"""
ANCHOR = dict(lon=103.78113, lat=1.334268, bearing=177)   # +y along the station / track axis
SCALE = {"close": 1.8}


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w241116507")
    fp = fp if fp.geom_type == "Polygon" else max(fp.geoms, key=lambda q: q.area)
    g.add(k.prism(fp.buffer(1.0, join_style=2), 0.6, mat="#CFC6B4"))                         # platform plinth
    g.add(k.roofed(fp, 3.5, 2.5, "hipped", z0=0.6, mat="cream", roof="terracotta"))
    # deep eaves: a thin skirt roof slab a little wider than the walls
    g.add(k.slab(fp.buffer(1.6, join_style=2), 4.2, t=0.35, mat="terracotta", top="terracotta"))
    c = fp.centroid
    # preserved track bed along the corridor, west of the station
    g.add(k.box(4.0, 120.0, 0.35, cx=c.x - 7.5, cy=c.y, mat="#B9A78C"))
    for dx in (-0.75, 0.75):
        g.add(k.box(0.3, 120.0, 0.5, cx=c.x - 7.5 + dx, cy=c.y, mat="wire_dark"))
    return g
