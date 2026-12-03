"""OCBC Centre (1976, I. M. Pei) - the 'calculator': two full-height half-round concrete cores at the ends of a
slab, with the office floors hung in three blocks between them and open sky gaps between the blocks.
Data: OSM w335167787 (tower 65 x 23 m, bearing 117, 198 m) and the OSM block parts (lower 16-76, middle 85-136,
upper 142-188 m, about 38 m long); podium w171999325 (16 m), w407705497 (19.2 m), w407705501 (22.4 m).
The auto resolution drew one solid 198 m prism over the whole tower, which hid the gaps.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

BRG = 117.0
BLOCKS = [(16.0, 76.0), (85.0, 136.0), (142.0, 188.0)]


def build(k, item):
    g = k.Group()
    t = k.osm_footprint("w335167787")
    c = t.centroid
    dx, dy = Z.along_bearing(BRG, 21.0)
    stadium = k.shapely.geometry.LineString([(c.x - dx, c.y - dy), (c.x + dx, c.y + dy)]).buffer(11.5, quad_segs=12)
    slab = Z.obb(c.x, c.y, 39.0, 23.0, BRG).intersection(stadium)
    cores = stadium.difference(Z.obb(c.x, c.y, 38.0, 30.0, BRG))
    for q in getattr(cores, "geoms", [cores]):
        g.add(Z.prism(q, 198.0, 0.0, mat="#9EA6A9:1", roof="#8E9699"))
    for z0, z1 in BLOCKS:
        g.add(Z.prism(slab, z1 - z0, z0, mat="#B2BABD:2", roof="#9EA6A9"))
    keep_out = stadium.buffer(0.5)
    for ref, h in (("w171999325", 16.0), ("w407705497", 19.2), ("w407705501", 22.4)):
        try:
            p = k.osm_footprint(ref).difference(keep_out)
        except KeyError:
            continue
        for q in getattr(p, "geoms", [p]):
            if q.area > 20:
                g.add(Z.prism(q, h, 0.0, mat="#7C7B76:1", roof="#8B8A85"))
    return g
