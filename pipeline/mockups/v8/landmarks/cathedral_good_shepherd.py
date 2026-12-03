"""Cathedral of the Good Shepherd (1843-47, D.L. McSwiney; Catholic cathedral since 1888) - white Palladian
Latin-cross church with pitched tile roofs and a slender staged steeple with an octagonal spire, in a walled
green compound off Queen Street.  Data: OSM w155986466 (cross outline, 15 m); roof hips/valleys follow the
true cross outline (eaves 10.5 m, ridge ~15 m). Steeple (~6 m square, ~35 m tip) at the brief offset (-25, 16) m
- the NW end of the nave; size and height are estimates from photos.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

ANCHOR = dict(lon=103.851222, lat=1.29605, bearing=0)
WALL = "#F7F4EC"


def build(k, item):
    g = k.Group()
    g.add(Z.colonial(k.osm_footprint("w155986466"), 10.5, pitch=32, max_roof=4.5, wall=WALL + ":3", roof="#B5674A"))
    tx, ty = -25.0, 16.0
    g.add(Z.clock_tower(tx, ty, 6.0, [(18.0, 6.0), (23.0, 5.0), (26.0, 4.2)], 0.01, cap=WALL, mat=WALL, turn=-127))
    g.add(k.cone(2.4, 0.12, 9.0, 26.0, n=8, mat="#E9E6DE", smooth=False).move(tx, ty))
    return g
