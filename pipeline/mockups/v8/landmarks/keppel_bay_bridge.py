"""Keppel Bay Bridge (2008) - 250 m cable-stayed road bridge from Keppel Bay Drive to Keppel Island at the mouth of
the Keppel Bay marina, beside Reflections at Keppel Bay: one white inclined steel pylon with a semi-fan of stays.

Data: deck outline OSM w1160662923 (man_made=bridge, 244 x 23 m), from data/osm/named_sg.parquet.
Structurae: two-span cable-stayed bridge, semi-fan system, steel pylon.
Estimated (low confidence, photos): pylon ~50 m above the water at ~38 % of the length from the Keppel Island
(west) end, leaning back towards the island by ~15 degrees; 7 stays per side; deck clearance ~6 m, gently arched.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_south as Z  # noqa: E401,E702
import numpy as np

ANCHOR = dict(lon=103.814048, lat=1.263988, bearing=0)
LM_XY = {"island": 1.0}
CLEAR = False
DECK = 7.0


def build(k, item):
    from kit.osmdb import Named
    g = k.Group()
    geo = Named.get().geometry("w1160662923")
    fp = Z.poly_xy(k.frame.geom_to_local(geo))
    c, u, L, W = Z.long_axis(fp)
    if u[0] > 0:            # u points west (towards Keppel Island)
        u = -u
    v = np.array([-u[1], u[0]])
    # deck: the real outline, gently arched (+2 m at mid-span)
    deck = k.prism(fp, 1.8, DECK - 1.8, mat="concrete", roof="road")
    deck.warp(lambda V: np.c_[V[:, :2], V[:, 2] + 2.0 * (1 - (((V[:, :2] - c) @ u) / (L / 2)) ** 2).clip(0)])
    g.add(deck)
    g.add(k.cylinder(1.6, DECK - 1.8, 0, n=12, mat="concrete").move(*(c + u * (L * 0.5 - 6)), 0))
    g.add(k.cylinder(1.6, DECK - 1.8, 0, n=12, mat="concrete").move(*(c - u * (L * 0.5 - 6)), 0))
    # inclined pylon (box section, tapering) leaning towards the island
    base = c + u * (L * 0.5 - 0.38 * L)
    H, lean = 50.0, np.tan(np.radians(15))
    top = np.r_[base + u * (H * lean), H]
    p0 = np.r_[base, 0.0]
    g.add(k.sweep(np.array([p0, top]), [(-2.2, -1.6), (2.2, -1.6), (2.2, 1.6), (-2.2, 1.6)], mat="white",
                  scale=[1.0, 0.55]))
    # stays: semi-fan to both spans, anchored along the deck centreline
    stays = []
    for i in range(7):
        f = 0.55 + 0.45 * i / 6
        anchor_z = top[2] * f
        a = p0 + (top - p0) * f
        for sgn, span in ((-1, 0.62 * L - 8), (1, 0.38 * L - 8)):
            x = base + u * sgn * span * (0.25 + 0.75 * i / 6)
            stays.append((a, np.r_[x, DECK + 1.0]))
    g.add(k.struts(stays, r=0.25, n=5, mat="wire_white"))
    return g
