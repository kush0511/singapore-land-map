"""Hyundai Motor Group Innovation Center Singapore (HMGICS, 2 Bulim Avenue, opened Nov 2023) - a long
seven-storey NW-SE box whose flat roof carries the 'Skytrack', a ~620 m elevated test track looping the roof.

Data: OSM way/1016525137 footprint (284 x 100 m, long axis ~146 deg).
Estimated: 36 m to the roof (7 storeys of ~5 m; not published), Skytrack as a 12 m-wide banked stadium loop
inset ~6 m from the roof edge, deck at 39-40 m on short columns every ~30 m; 620 m track length is published
and the drawn loop is ~600 m.
"""
import math

ANCHOR = dict(lon=103.711584, lat=1.353599, bearing=146)   # +y along the long axis
WALL = "#E3E5E6:1"
TRACK = "#5F6870"


def build(k, item):
    fp = k.osm_footprint("w1016525137")
    x0, y0, x1, y1 = fp.minimum_rotated_rectangle.bounds
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    W, L = x1 - x0, y1 - y0
    g = k.Group()
    g.add(k.prism(fp, 36.0, mat=WALL, roof="#CDD1D4"))
    r = W / 2 - 6.0
    core = k.shapely.LineString([(cx, cy - (L / 2 - 6.0 - r)), (cx, cy + (L / 2 - 6.0 - r))])
    outer = core.buffer(r, quad_segs=24)
    ring = outer.difference(core.buffer(r - 12.0, quad_segs=24))
    g.add(k.prism(ring, 1.2, 38.8, mat=TRACK, roof=TRACK))
    edge = core.buffer(r - 6.0, quad_segs=24).exterior          # columns along the track centreline
    n = int(edge.length // 30)
    for i in range(n):
        p = edge.interpolate(i * edge.length / n)
        g.add(k.box(1.6, 1.6, 2.8, cx=p.x, cy=p.y, z0=36.0, mat="#9AA1A7"))
    return g
