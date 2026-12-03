"""The Istana (Government House, 1867-69, J.F.A. McNair) - white Palladian palace with hipped roofs, deep
verandahs and loggias, and a central three-storey tower, set on a rise in its 40 ha green Domain.
Data: OSM w41895536 (main building outline, no height). Eaves 13 m, hipped roofs to ~17 m and the central tower
(~15 m square, ~28 m tip) are estimates from photos (brief; low confidence). Roof drawn light slate grey.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

WALL = "#F8F5EC"
ROOF = "#9AA2A9"


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w41895536")
    g.add(Z.colonial(fp, 13.0, pitch=28, max_roof=4.0, wall=WALL + ":2", roof=ROOF))
    c = fp.centroid
    sq = Z.obb(c.x, c.y, 15.0, 15.0, 127.8)
    g.add(Z.prism(sq, 24.0, mat=WALL + ":2", roof=WALL))
    g.add(Z.hip_roof(sq.buffer(0.8, join_style="mitre"), 24.0, pitch=30, max_h=4.0, mat=ROOF))
    g.add(k.cylinder(0.25, 8.0, 28.0, n=8, mat="wire_white").move(c.x, c.y))              # flagpole
    return g
