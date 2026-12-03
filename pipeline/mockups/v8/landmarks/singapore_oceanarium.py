"""Singapore Oceanarium (2025; ex-S.E.A. Aquarium, 2012) - at the west tip of Resorts World Sentosa by the water,
expanded into the former Maritime Experiential Museum hall: a long low vault of white ribs like an upturned ship's
hull, with a copper-red roof between the ribs and glazed gable ends.

Data: outline OSM w171984328 (105 x 65 m, roof:shape round, roof:colour #c27e6f, metal).
Estimated: vault height ~22 m to the crown on 5 m walls (not published; photos), rib spacing 8 m.
Note the catalogue year (2025) is the rebrand; the building exists from 2011 and the aquarium from 2012.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_south as Z  # noqa: E401,E702
import numpy as np

H_WALL, H_TOP = 5.0, 22.0
ROOF = "#C9907F"          # OSM #c27e6f, lightened a little


def build(k, item):
    g = k.Group()
    fp = Z.poly_xy(k.osm_footprint("w171984328"))
    c, u, L, W = Z.long_axis(fp)
    v = np.array([-u[1], u[0]])

    def prof(t):            # t in [-1, 1] across the hall -> height
        return H_WALL + (H_TOP - H_WALL) * np.sqrt(np.clip(1 - t ** 2, 0, 1)) ** 0.8

    def fn(a, b):
        s = (a - 0.5) * L
        t = (b - 0.5) * 2
        P = c[None, None] + s[..., None] * u + (t * W / 2)[..., None] * v
        return P[..., 0], P[..., 1], prof(t)

    g.add(k.surface(fn, nu=8, nv=36, mat=ROOF, smooth=True, thickness=0.6))
    # side walls and glazed gable ends
    rect = k.Polygon([tuple(c + su * u * L / 2 + sv * v * W / 2) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    g.add(k.walls(rect, 0.0, H_WALL, mat="#E8E4DC"))
    ts = np.linspace(-1, 1, 25)
    gable = k.Polygon([(t * W / 2, prof(t)) for t in ts] + [(W / 2, 0.0), (-W / 2, 0.0)])
    for su in (-1, 1):
        e = k.prism(gable, 0.6, mat="glass_clear").rotate_x(90)
        e.turn(np.degrees(np.arctan2(u[0], u[1]))).move(*(c + su * u * L / 2), 0)
        g.add(e)
    # white ribs standing proud of the roof, every ~8 m
    for s in np.linspace(-L / 2 + 2, L / 2 - 2, int(L / 8)):
        pts = np.array([np.r_[c + s * u + t * W / 2 * v, prof(t) + 0.8] for t in np.linspace(-1.02, 1.02, 22)])
        g.add(k.sweep(pts, [(-0.5, -0.6), (0.5, -0.6), (0.5, 0.6), (-0.5, 0.6)], mat="wire_white"))
    return g
