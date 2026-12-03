"""ION Orchard (2009, Benoy with RSP) - organic, bulging glass-and-metal 'seed pod' mall podium on Orchard Road
(media wall, curving fritted lattice skin) with the slim 218 m Orchard Residences tower (56 storeys) behind.
Data: OSM outline w231917869 (mall 153 x 127 m), parts w539668178 (0-6.4 m), w539668179 (to 18.5 m) and the
tower w231917896 (218 m from 16 m). The podium is drawn as a lofted, bulging skin to ~30 m (brief: 4 storeys,
est. 30-35 m) - profile estimated from photos; tower plan rounded (curved ends).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w231917869").buffer(-1.0).buffer(6.0).buffer(-6.0)       # rounded mall outline
    g.add(Z.prism(fp.buffer(-5.0), 6.0, mat="#C8CCCB"))
    rings, zs = [], []
    for z, d in ((5.0, -5.0), (10.0, -1.0), (16.0, 0.0), (22.0, -1.0), (27.0, -4.5), (30.0, -10.0)):
        rings.append(k.ring(fp.buffer(d), 160, start_deg=0))
        zs.append(z)
    g.add(k.loft(rings, zs, mat="#C6CED3:4", smooth=True).outward())
    tw = k.osm_footprint("w231917896")
    tw = tw.buffer(-9.0).buffer(9.0)
    g.add(Z.prism(tw, 196.0, 18.0, mat="#A7C2D6:1", roof="#C9D3D9"))
    g.add(Z.prism(tw.buffer(-3.0), 4.0, 214.0, mat="#C9D3D9"))
    return g
