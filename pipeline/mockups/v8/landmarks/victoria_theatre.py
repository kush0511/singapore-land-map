"""Victoria Theatre and Concert Hall (Town Hall 1862 + Victoria Memorial Hall 1905, clock tower 1906) - two
parallel white Victorian halls with pitched roofs joined by a slender 54 m clock tower on the Empress Place front.
Data: OSM outline r3899820 (15 m, single multipolygon). The split into two halls (along the 35 deg axis through
the centroid, with a lower link between them), the roof pitch (ridge ~21 m) and the tower stages are estimates
from photos; tower position from the brief offset (-20, -29) m from the brief anchor; tower top 54 m (NHB).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

ANCHOR = dict(lon=103.851583, lat=1.288346, bearing=0)
WALL = "#F5F1E6"


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("r3899820")
    c = fp.centroid
    ax = Z.obb(c.x, c.y, 300, 300, 35.0)
    # half planes either side of the 35 deg axis line through the centroid
    nx, ny = Z.along_bearing(125.0, 1.0)
    half_nw = k.affinity.translate(Z.obb(c.x, c.y, 300, 150, 35.0), -nx * 79, -ny * 79)
    half_se = k.affinity.translate(Z.obb(c.x, c.y, 300, 150, 35.0), nx * 79, ny * 79)
    for h in (half_nw, half_se):
        hall = fp.intersection(h).buffer(-0.5)
        hall = max(k.polys_of(hall), key=lambda q: q.area)
        g.add(Z.prism(hall, 15.0, mat=WALL + ":2", roof="#C9C4B8"))
        core = hall.minimum_rotated_rectangle.intersection(fp).buffer(-1.5, join_style="mitre")
        core = core.minimum_rotated_rectangle                    # one pitched roof per hall, ridge along 35 deg
        g.add(Z.roofed(core, 0.3, 6.0, "gabled", z0=15.0, mat=WALL, roof="#A0A8AF"))
    link = fp.intersection(Z.obb(c.x, c.y, 300, 8, 35.0))
    g.add(Z.prism(link, 16.0, mat=WALL, roof="#C9C4B8"))
    # clock tower on the SW (Empress Place) front, between the halls
    tx, ty = -20.0, -29.0
    g.add(Z.clock_tower(tx, ty, 9.0, [(24.0, 9.0), (38.0, 7.6), (44.0, 6.6), (47.0, 5.4)], 7.0, cap="#A0A8AF",
                        mat=WALL, turn=-35.0, finial=0.0))
    g.add(k.cone(0.5, 0.08, 2.5, 51.5, n=8, mat="wire_dark").move(tx, ty))
    return g
