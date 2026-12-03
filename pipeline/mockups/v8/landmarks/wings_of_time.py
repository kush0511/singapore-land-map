"""Wings of Time (2014) - the night show at Siloso / Beach Station: a sculptural rock-like set of arches and a tall
'wing' standing at the sea edge, watched from a long tiered grandstand on the beach that faces south-west out to sea.

Data: set outline OSM w116818158 (building=hut, ~63 x 61 m incl. the platform); grandstand OSM w116818107
(building=grandstand, ~135 x 33 m, long axis ~135 deg).
Estimated: set forms and heights (~18 m; brief: form low confidence), grandstand rake (8 tiers to ~8 m).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_south as Z  # noqa: E401,E702
import numpy as np

ANCHOR = dict(lon=103.816603, lat=1.250777, bearing=0)
ROCK = "#CDBB9C"


def build(k, item):
    g = k.Group()
    set_fp = Z.poly_xy(k.osm_footprint("w116818158"))
    c = np.array(set_fp.centroid.coords[0])
    gs = Z.poly_xy(k.osm_footprint("w116818107"))
    gc, gu, gl, gw = Z.long_axis(gs)
    # the set faces the grandstand: axis from set to stand
    f = gc - c
    f = f / np.linalg.norm(f)
    side = np.array([-f[1], f[0]])
    g.add(k.prism(set_fp.buffer(-0.5), 1.2, mat="#B8AD9B", roof="#C9BFAE"))                     # stage platform
    for off, span, h in ((-14.0, 20.0, 16.0), (12.0, 16.0, 12.0)):                            # rock arches
        t = np.linspace(0, np.pi, 24)
        base = c + side * off
        pts = np.c_[base[0] + side[0] * np.cos(t) * span / 2, base[1] + side[1] * np.cos(t) * span / 2,
                    1.2 + h * np.sin(t)]
        g.add(k.sweep(pts, 1.0, 12, mat=ROCK, scale=np.r_[np.linspace(3.2, 2.0, 12), np.linspace(2.0, 3.2, 12)]))
    w = c - f * 8.0                                                                              # the tall 'wing'
    g.add(k.surface(lambda a, b: (w[0] + side[0] * (b - 0.5) * (6 + 10 * a) - f[0] * 4 * a ** 2,
                                  w[1] + side[1] * (b - 0.5) * (6 + 10 * a) - f[1] * 4 * a ** 2,
                                  1.2 + 18.0 * a), nu=10, nv=6, mat=ROCK, thickness=1.2))
    # grandstand: tiers rising away from the sea
    n = 8
    proj = np.array([np.dot(np.asarray(p) - c, f) for p in gs.exterior.coords])
    lo, hi = proj.min(), proj.max()
    for i in range(n):
        a0 = lo + (hi - lo) * i / n
        strip = k.Polygon([tuple(c + f * a0 + side * s) for s in (-400, 400)] +
                          [tuple(c + f * (hi + 5) + side * s) for s in (400, -400)])
        part = gs.intersection(strip)
        for p in k.polys_of(part):
            if p.area > 5:
                g.add(k.prism(p, 1.0, z0=1.0 * i, mat="concrete", roof="#7FA6CC"))
    return g
