"""Alexandra Arch and Forest Walk (2008, Southern Ridges) - an 80 m curved bridge over Alexandra Road under a tilted,
leaf-like white steel arch, leading on to the Forest Walk, a 1.3 km elevated steel-grating walkway through the
forest canopy of Telok Blangah Hill.

Data: bridge route OSM w41664963 ('Alexandra Arch'); Forest Walk OSM w173088750 + w173088751 (bridge=yes).
The 2026 Forest Walk extension (w1258469844, construction_end 2026) is not drawn.
Estimated: deck height (~8 m over the road), arch apex ~16 m above the deck and its 30 degree tilt, Forest Walk
height (3-18 m in reality, drawn at a steady 8 m since the map has no terrain), column spacing.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_south as Z  # noqa: E401,E702
import numpy as np

ANCHOR = dict(lon=103.802501, lat=1.280128, bearing=0)
LM_XY = {"island": 1.0}
CLEAR = False
DECK = 8.0


def build(k, item):
    g = k.Group()
    P = Z.resample(np.asarray(k.osm_line("w41664963"), float), 3.0)
    P = k.spline(P, n=60)
    g.add(Z.deck_on_piers(np.c_[P, np.full(len(P), DECK)], w=4.5, t=1.0, mat="white", top="deck",
                          pier_every=40.0, pier_r=0.9, skip_ends=0))
    # tilted arch: springs from both deck ends, leans 30 deg to the north side of the curve
    a, b = np.r_[P[0], DECK], np.r_[P[-1], DECK]
    mid = (a + b) / 2
    d = (b - a)[:2] / np.linalg.norm((b - a)[:2])
    side = np.array([-d[1], d[0]])
    t = np.linspace(0, 1, 40)
    span = np.linalg.norm((b - a)[:2])
    up = 16.0 * np.sin(np.pi * t)
    tilt = np.radians(30)
    arch = np.c_[a[0] + (b - a)[0] * t + side[0] * up * np.sin(tilt),
                 a[1] + (b - a)[1] * t + side[1] * up * np.sin(tilt),
                 DECK + up * np.cos(tilt)]
    g.add(k.sweep(arch, [(-2.2, -0.7), (2.2, -0.7), (2.2, 0.7), (-2.2, 0.7)], mat="white",
                  scale=0.7 + 0.6 * np.sin(np.pi * t)))
    hang = [(arch[i], np.r_[P[min(int(i * (len(P) - 1) / 39), len(P) - 1)], DECK]) for i in range(3, 37, 3)]
    g.add(k.struts(hang, r=0.12, n=4, mat="wire_white"))
    # Forest Walk
    try:
        F = Z.route(k, ["w173088750", "w173088751"], smooth=False)
        F = Z.resample(F, 6.0)
        g.add(Z.deck_on_piers(np.c_[F, np.full(len(F), DECK)], w=3.0, t=0.8, mat="metal", top="#C9CFD5",
                              pier_every=20.0, pier_r=0.35, pier_mat="wire_dark", skip_ends=0))
    except KeyError:
        pass
    return g
