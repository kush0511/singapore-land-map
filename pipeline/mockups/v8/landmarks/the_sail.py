"""The Sail @ Marina Bay (2008, NBBJ) - two very slender residential towers (Marina Bay Tower 70 storeys 245 m,
Central Park Tower 63 storeys 215 m), each with one convex curved face sweeping up to a raked 'sail' top;
blue-grey glass with white spandrel lines.  Data: OSM w325793771 / w325793747 (footprints, 245 / 215 m) and
podium w47345007 (25 m). The bowed face (~4 m) and the raked tops (~18 m fall along the slab) are estimates.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702
import numpy as np

GLASS = "#8496A8:1"


def build(k, item):
    g = k.Group()
    g.add(Z.prism(k.osm_footprint("w47345007"), 25.0, mat="glass", roof="#B9C6CF"))
    for ref, top, fall, side in (("w325793771", 245.0, 18.0, 1), ("w325793747", 215.0, 16.0, -1)):
        poly, u, v, o, L, W = Z.bowed(k.osm_footprint(ref), 4.0, side)

        def h(x, y, u=u, o=o, L=L, top=top, fall=fall):
            s = ((x - o[0]) * u[0] + (y - o[1]) * u[1]) / L + 0.5          # 0..1 along the slab
            return top - fall * (1.0 - s)

        g.add(Z.raked(poly, h, mat=GLASS, top="#C3CED6", step=2.0))
    return g
