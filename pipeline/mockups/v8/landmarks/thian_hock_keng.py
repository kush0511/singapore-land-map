"""Thian Hock Keng Temple (1839-42) - Hokkien temple of low courtyard halls with richly ornamented, upswept
orange-glazed roof ridges on Telok Ayer Street, with the small Chong Wen Ge pagoda at one corner, surrounded by
CBD towers.  Data: OSM w172272611 (73 x 48 m, 12 m, long side along 29 deg = Telok Ayer St, street to the SE)
and pagoda part w738990967 (10 x 10 m). Layout from plans/photos (estimates): a 28 m wide central axis of
front hall / courtyard / main hall / courtyard / rear hall running back from the street, flanked by side
corridors, with lower side ranges filling the rest of the outline. Main hall roof to ~12 m; pagoda to ~14 m.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

ROOF = "#D9823F"


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w172272611")
    c = fp.centroid
    DEP = 119.0                                    # axis from the halls towards Telok Ayer Street

    def rect(v0, v1, u0=-14.0, u1=14.0):
        du, dv = Z.along_bearing(DEP - 90.0, (u0 + u1) / 2), Z.along_bearing(DEP, (v0 + v1) / 2)
        return Z.obb(c.x + du[0] + dv[0], c.y + du[1] + dv[1], v1 - v0, u1 - u0, DEP).intersection(fp)

    axis = rect(-30, 30)
    side = fp.difference(axis.buffer(0.5, join_style="mitre"))
    for q in getattr(side, "geoms", [side]):
        if q.area > 40:
            g.add(Z.colonial(q, 5.5, pitch=28, max_roof=2.5, wall="#C9574A:3", roof=ROOF, eave=0.8))
    halls = [(13.0, 30.0, 7.0, 3.5),               # front (entrance) hall on the street
             (-9.0, 4.0, 8.0, 4.5),                # main hall
             (-30.0, -18.0, 6.5, 3.5)]             # rear hall
    for v0, v1, wall, rh in halls:
        q = rect(v0, v1)
        if not q.is_empty:
            g.add(Z.colonial(q, wall, pitch=33, max_roof=rh, wall="#C9574A:3", roof=ROOF, eave=1.2))
    for v0, v1 in ((4.0, 13.0), (-18.0, -9.0)):    # courtyard side corridors
        for u0, u1 in ((-14.0, -10.0), (10.0, 14.0)):
            q = rect(v0, v1, u0, u1)
            if not q.is_empty:
                g.add(Z.colonial(q, 4.5, pitch=25, max_roof=1.5, wall="#C9574A", roof=ROOF, eave=0.5))
    try:
        p = k.osm_footprint("w738990967")
        z = 0.0
        for i, (h, d) in enumerate(((5.0, 0.0), (3.5, 1.5), (3.0, 3.0))):
            q = p.buffer(-d, join_style="mitre")
            g.add(Z.prism(q, h, z, mat="#C9574A", roof=ROOF))
            g.add(Z.hip_roof(q.buffer(1.2, join_style="mitre"), z + h, pitch=30, max_h=1.2 if i < 2 else 2.5,
                             mat=ROOF))
            z += h + (1.2 if i < 2 else 0)
    except KeyError:
        pass
    return g
