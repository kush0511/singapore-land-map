"""Supreme Court Building (2005, Foster + Partners with CPG) - pale stone-louvred court block split by a central
glazed atrium, crowned by the 67 m diameter flat 'flying saucer' disc of the Court of Appeal, right behind the
green dome of the old Supreme Court.
Data: OSM outline w46594825 (116 x 77 m), upper block w334127043, disc w172368145 (66.8 m) and its core
w334127050. OSM heights (16-30 m) are too low for 9 court storeys + disc; vertical levels follow the brief /
catalogue (block to ~48 m, disc 52-60 m, viewing deck to 62 m; low confidence, no published height).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

STONE = "#E9E3D6"


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w46594825")
    g.add(Z.prism(fp, 26.0, mat=STONE + ":3", roof="#D9D3C6"))
    up = k.osm_footprint("w334127043")
    c = up.centroid
    atrium = Z.obb(c.x, c.y, 140.0, 9.0, 119.0)
    for q in k.polys_of(up.difference(atrium)):
        g.add(Z.prism(q, 22.0, 26.0, mat=STONE + ":3", roof="#D9D3C6"))
    g.add(Z.prism(up.intersection(atrium), 22.0, 26.0, mat="glass_clear", roof="#C9D6DC"))
    core = k.osm_footprint("w334127050")
    g.add(Z.prism(core.buffer(-4), 5.0, 48.0, mat="glass"))
    d = k.osm_footprint("w172368145").centroid
    R = 33.4
    g.add(k.revolve([(0, 52.0), (R - 4, 52.0), (R, 55.0), (R, 58.0), (R - 2.5, 60.0), (0, 60.0)], n=72,
                    mat="#C9CFD5").move(d.x, d.y))
    g.add(k.cylinder(R - 9, 2.0, 60.0, n=48, mat="#E6EAEC").move(d.x, d.y))
    return g
