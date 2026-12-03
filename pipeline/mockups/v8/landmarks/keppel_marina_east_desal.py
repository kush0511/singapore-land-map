"""Keppel Marina East Desalination Plant (2020) - Singapore's first dual-mode (sea/reservoir) desalination plant,
a low plant hall buried under a ~20,000 m2 walkable green roof that reads as a park: the lawn rises gently from
the landward park side to the seaward (east) facade, crossed by skylight strips.

Data: outline OSM w934999018 (222 x 127 m, long axis 27 deg; OSM height 3.2 m is the landward eave). Estimated:
roof slopes from ~3 m on the west edge to ~12 m on the sea side (brief roof ~12 m, est.), grey seaward facade.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.876982, lat=1.293959, bearing=0)


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w934999018")
    mr = fp.minimum_rotated_rectangle
    c = k.np.asarray(mr.exterior.coords)[:4]
    sea = k.np.array([k.math.sin(k.math.radians(117)), k.math.cos(k.math.radians(117))])   # ESE
    d = c @ sea
    lo, hi = d.min(), d.max()
    pts = [[x, y, 0.0] for x, y in c] + [[x, y, 3.0 + 9.0 * (v - lo) / (hi - lo)] for (x, y), v in zip(c, d)]
    g.add(E.hull(pts, "#C9CED1:3", top="green_roof"))
    g.add(E.stripes(mr, 0.0, 30.0, 3.0, 27.0, 0.1, "wire_white", margin=20).warp(
        lambda V: k.np.c_[V[:, :2], 3.3 + 9.0 * ((V[:, :2] @ sea) - lo) / (hi - lo) + (V[:, 2] > 0.05) * 0.4]))
    return g
