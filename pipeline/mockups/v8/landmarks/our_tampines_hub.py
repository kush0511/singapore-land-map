"""Our Tampines Hub (2017, DP Architects) - Singapore's largest integrated community hub: a 236 x 208 m block of
large-span sports/community floors in white screens and planter walls, wrapped around an open-air community
football field (Town Square, ~105 x 68 m) with a grandstand, and the country's largest rooftop pool deck.

Data: outline OSM w231670457 (236 x 208 m); the open-air pitch is OSM leisure=pitch w531249172 (68 x 105 m,
N-S, east-centre of the block) and the roof pool OSM w531249171 (21 x 51 m, west wing) - both read from the local
pbf and hard-coded as lon/lat here. Estimated: block ~40 m (7 large-span floors; brief), 6-8 m apron around
the pitch, a covered grandstand on the pitch's west side, lower (12 m) wings east and south of the field so it
opens to the street, planted roof on the north wing.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.940411, lat=1.353149, bearing=0)
H = 40.0
PITCH = [(103.940312, 1.353268), (103.940314, 1.35232), (103.940925, 1.352321), (103.940923, 1.35327)]
POOL = [(103.939725, 1.353578), (103.939533, 1.353579), (103.939532, 1.35312), (103.939723, 1.353119)]


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w231670457")
    pitch = k.poly_ll(PITCH)
    bay = pitch.buffer(9, join_style="mitre")
    stand = E.opoly(100, 16, pitch.bounds[0] - 17, pitch.centroid.y, 0)
    body = fp.difference(bay.union(stand))
    # the field opens to the south-east: low wings (stand backs, F&B) on its east and south sides
    b = pitch.bounds
    low_zone = k.Polygon([(b[0] - 9, -200), (300, -200), (300, b[3] + 9), (b[0] - 9, b[3] + 9)])
    for part, hh in ((body.difference(low_zone), H), (body.intersection(low_zone), 12.0)):
        for p in ([part] if part.geom_type == "Polygon" else list(getattr(part, "geoms", []))):
            if p.geom_type == "Polygon" and p.area > 200:
                g.add(k.prism(p, hh, mat="#EEF0EC:1", roof="#D9DCD6" if hh == H else "green_roof"))
    # roof: planted north wing, the big pool on the west wing
    north = fp.intersection(E.opoly(60, 120, -45, 75, 90)).difference(bay)
    if not north.is_empty:
        g.add(k.slab(north.buffer(-8), H + 0.6, 0.6, mat="#D9DCD6", top="green_roof"))
    g.add(k.slab(k.poly_ll(POOL), H + 0.8, 0.8, mat="#D9DCD6", top="pool"))
    # Town Square: apron, pitch, raked west grandstand under a white canopy
    g.add(k.prism(bay, 0.5, mat="#E0DCD0", roof="#E0DCD0"))
    g.add(k.prism(pitch, 0.8, mat="#79B65C", roof="#79B65C"))
    x0, x1 = pitch.bounds[0] - 25, pitch.bounds[0] - 9
    y0, y1 = pitch.centroid.y - 50, pitch.centroid.y + 50
    g.add(E.hull([[x0, y0, 0], [x0, y1, 0], [x0, y0, 12], [x0, y1, 12], [x1, y0, 0], [x1, y1, 0]], "#C9CDD0"))
    g.add(k.slab(k.Polygon([(x0, y0), (x1 + 4, y0), (x1 + 4, y1), (x0, y1)]), 20.0, 1.2, mat="white"))
    return g
