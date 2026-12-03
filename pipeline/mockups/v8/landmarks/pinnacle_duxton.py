"""The Pinnacle@Duxton (2009, ARC Studio Architecture + Urbanism with RSP) - seven 50-storey public-housing slabs
in a sinuous double row, stitched together by two continuous sky-garden bridges at levels 26 and 50 (green
rooftop ring with trees).  Data: OSM towers w97585679/81-85/87 (150 m) with rooftop parts to 156 m
(Wikipedia roof 156 m), skybridges r4714989 (72-75 m) and r4714990 (147-150 m), colour #b9b8b9 / #4a4b54.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

TOWERS = ["w97585679", "w97585681", "w97585682", "w97585683", "w97585684", "w97585685", "w97585687"]


def build(k, item):
    g = k.Group()
    for r in TOWERS:
        fp = k.osm_footprint(r)
        g.add(Z.prism(fp, 150.0, mat="#E2E1DD:2", roof="#C9C8C4"))
        for p in k.osm_parts(r):
            if p["kind"] == "part" and p["min_h"] >= 149.0 and p["h"] and p["h"] <= 160:
                g.add(Z.prism(p["poly"], p["h"] - 150.0, 150.0, mat="#E2E1DD", roof="#C9C8C4"))
    for ref, z in (("r4714989", 75.0), ("r4714990", 150.4)):
        br = k.osm_footprint(ref)
        g.add(Z.slab(br, z, 3.0, mat="#7A7E86", top="green_roof"))
    top = k.osm_footprint("r4714990")
    trees = []
    for q in k.polys_of(top):
        for d in range(0, int(q.exterior.length), 36):
            pt = q.exterior.interpolate(d)
            trees.append((pt.x, pt.y))
    g.add(k.trees(trees, r=2.2, z_base=150.4))
    return g
