"""Henderson Waves (2008, IJP Corporation / RSP) - Singapore's highest pedestrian bridge: a 274 m timber-slatted
deck 36 m above Henderson Road, between Mount Faber and Telok Blangah Hill, whose curved steel ribs rise into seven
undulating 'waves' that alternate from side to side to form shaded alcoves.

Data: route = OSM footway w41665003 (230 m; the published 274 m includes the approaches, so the ends are
extended ~22 m each along the end tangents). Deck height 36 m (brief).
Estimated: wave crest height (~5 m above the deck), pier positions and diameter.
The map has no terrain, so the deck stands on tall piers along its whole length instead of landing on hillsides.
"""
import numpy as np

LM_XY = {"island": 1.0}     # a 274 m x 8 m ribbon: keep it true-size on the island
DECK, W, CREST, DIP = 36.0, 8.0, 6.5, 3.0
TIMBER = "#C69A64"           # yellow balau slats


def build(k, item):
    g = k.Group()
    P = np.asarray(k.osm_line("w41665003"), float)
    t0 = (P[0] - P[1]) / np.linalg.norm(P[0] - P[1])
    t1 = (P[-1] - P[-2]) / np.linalg.norm(P[-1] - P[-2])
    P = np.vstack([P[0] + 22 * t0, P, P[-1] + 22 * t1])
    C = k.spline(P, n=140)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    L = d[-1]

    def at(u):
        s = u * L
        x = np.interp(s, d, C[:, 0])
        y = np.interp(s, d, C[:, 1])
        dx = np.interp(s, d, np.gradient(C[:, 0]))
        dy = np.interp(s, d, np.gradient(C[:, 1]))
        n = np.hypot(dx, dy) + 1e-9
        return x, y, -dy / n, dx / n          # point + left normal

    def fn(u, v):
        x, y, nx, ny = at(u)
        a = 2 * v - 1                          # -1 .. 1 across the deck
        w = np.sin(7 * np.pi * u)              # seven crests, alternating sides
        side = np.sign(w)
        bump = np.clip(1 - ((a - 0.45 * side) / 0.95) ** 2, 0, None)          # crest over one half
        dip = np.clip(1 - ((a + 0.75 * side) / 0.5) ** 2, 0, None)            # rib dips below the other edge
        z = DECK + np.abs(w) ** 1.3 * (CREST * bump - DIP * dip)
        half = W / 2 * (1 + 0.15 * np.abs(w))  # the ribs flare out a little at each crest
        return x + nx * a * half, y + ny * a * half, z

    g.add(k.surface(fn, nu=210, nv=14, mat=TIMBER, smooth=True, thickness=0.9))
    # curved steel ribs across the waves every ~3.5 m (thin: wire)
    ribs = []
    vv = np.linspace(0, 1, 15)
    for u in np.linspace(0.01, 0.99, int(L / 3.5)):
        x, y, z = fn(np.full_like(vv, u), vv)
        pts = np.c_[x, y, z + 0.5]
        ribs += [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    g.add(k.struts(ribs, r=0.2, n=4, mat="wire"))
    # steel edge ribs under the deck (light steel beam)
    path = np.c_[C, np.full(len(C), DECK - 0.9)]
    g.add(k.sweep(path, [(-W / 2 + 0.5, -1.8), (W / 2 - 0.5, -1.8), (W / 2 - 0.5, 0.0), (-W / 2 + 0.5, 0.0)],
                  mat="metal"))
    # slender concrete piers dropping into the forest
    for s in np.linspace(0.12, 0.88, 6) * L:
        x, y = np.interp(s, d, C[:, 0]), np.interp(s, d, C[:, 1])
        g.add(k.cylinder(1.1, DECK - 2.7, 0, n=12, mat="concrete").move(x, y, 0))
    return g
