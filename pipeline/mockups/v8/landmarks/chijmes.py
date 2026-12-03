"""CHIJMES (Convent of the Holy Infant Jesus: Caldwell House 1841, Gothic chapel 1903; lifestyle complex 1996) -
white Gothic chapel with a single front spire on Victoria Street, and a ring of white arcaded convent blocks with
red-tiled hipped roofs around grassy and sunken courtyards.
Data: OSM w97666818 chapel (48 x 17 m), convent blocks w183320721, w183319245, w97666815, w97666817 (OSM 24 m
is too high for 2-3 storeys; drawn 11 m eaves + roof, est.). Chapel ridge ~20 m and spire 36 m from the brief;
the spire sits at the NW (Victoria Street) end of the nave.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

WALL = "#F7F4EC"


def build(k, item):
    g = k.Group()
    for r in ("w183320721", "w183319245", "w97666815", "w97666817"):
        g.add(Z.colonial(k.osm_footprint(r), 11.0, pitch=30, max_roof=3.5, wall=WALL + ":2", roof="#B8603F"))
    ch = k.osm_footprint("w97666818")
    g.add(Z.roofed(ch, 13.0, 7.0, "gabled", mat=WALL + ":3", roof="#8E959C"))
    c = ch.centroid
    dx, dy = Z.along_bearing(124.5 + 180, 22.0)
    tx, ty = c.x + dx, c.y + dy
    g.add(Z.clock_tower(tx, ty, 5.5, [(18.0, 5.5), (24.0, 4.6)], 0.01, cap=WALL, mat=WALL, turn=-124.5))
    g.add(k.cone(2.6, 0.15, 12.0, 24.0, n=8, mat="#B9BEC3", smooth=False).move(tx, ty))
    return g
