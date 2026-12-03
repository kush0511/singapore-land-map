"""Armenian Church of St Gregory the Illuminator (1835, G.D. Coleman) - Singapore's oldest church: a small white
neoclassical box with four Doric porticos, a hipped roof and a slender louvred steeple with a spire, in a garden
on Hill Street.  Data: OSM w172368093 (27 x 25 m incl. porticos). Body ~12 m and steeple (~4 m square, ~28 m tip,
west end, brief offset (-10, 0) m) are estimates from photos; the dark roof is lightened slate grey.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

ANCHOR = dict(lon=103.849396, lat=1.293105, bearing=0)
WALL = "#F8F6F0"


def build(k, item):
    g = k.Group()
    g.add(Z.colonial(k.osm_footprint("w172368093"), 8.5, pitch=28, max_roof=3.5, wall=WALL + ":3", roof="#7F878F"))
    tx, ty = -10.0, 0.0
    g.add(Z.clock_tower(tx, ty, 4.0, [(15.0, 4.0), (19.0, 3.4)], 0.01, cap=WALL, mat=WALL, turn=-76.4))
    g.add(k.cone(1.6, 0.08, 9.0, 19.0, n=8, mat="#EDEBE4", smooth=False).move(tx, ty))
    return g
