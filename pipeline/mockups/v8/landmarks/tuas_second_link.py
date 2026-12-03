"""Malaysia-Singapore Second Link (opened 2 Jan 1998) - a long straight concrete box-girder bridge from Tuas
across the western Johor Strait, with a gentle hump over the central navigation span.

Data: OSM man_made=bridge polygon way/1161929378 (1,946 x 44 m, both carriageways) gives the alignment, length
and width. Estimated: profile (deck ~7 m at the abutments rising smoothly to ~30 m over the central ~700 m
for the ~25 m navigation clearance), twin 18 m decks with an 8 m gap, pier pairs every ~65 m.
LM_XY island 1.0: a 2 km bridge enlarged 1.8x would run onto land at both ends.
"""
import math

ANCHOR = dict(lon=103.627472, lat=1.354975, bearing=0)
LM_XY = {"island": 1.0}
OUTLINE = "w1161929378"
Z_END, Z_TOP, HUMP = 7.0, 30.0, 0.36      # hump spans the central 2*HUMP of the length


def profile(t):
    """deck top height at parameter t in [0, 1]"""
    d = abs(t - 0.5)
    if d >= HUMP:
        return Z_END
    return Z_END + (Z_TOP - Z_END) * 0.5 * (1 + math.cos(math.pi * d / HUMP))


def build(k, item):
    from kit.osmdb import Named
    poly = k.frame.geom_to_local(Named.get().geometry(OUTLINE))
    poly = max(getattr(poly, "geoms", [poly]), key=lambda p: p.area)
    c = k.np.asarray(poly.minimum_rotated_rectangle.exterior.coords)[:4]
    e1, e2 = c[1] - c[0], c[2] - c[1]
    if k.np.hypot(*e1) >= k.np.hypot(*e2):
        a, b, side = (c[0] + c[3]) / 2, (c[1] + c[2]) / 2, e2
    else:
        a, b, side = (c[0] + c[1]) / 2, (c[3] + c[2]) / 2, e1
    u = (b - a) / k.np.linalg.norm(b - a)
    nrm = k.np.array([-u[1], u[0]])
    L = float(k.np.linalg.norm(b - a))
    g = k.Group()
    ts = k.np.linspace(0, 1, 81)
    for off in (-13.0, 13.0):                         # twin carriageways
        path = [(*(a + (b - a) * t + nrm * off), profile(t)) for t in ts]
        sec = [(-9.0, -2.6), (9.0, -2.6), (9.0, 0.0), (-9.0, 0.0)]
        g.add(k.sweep(path, section=sec, mat="concrete"))
    npier = int(L // 65)
    for i in range(1, npier):
        t = i / npier
        z = profile(t) - 2.6
        for off in (-13.0, 13.0):
            p = a + (b - a) * t + nrm * off
            g.add(k.box(4.0, 4.0, z, cx=p[0], cy=p[1], mat="concrete").rotate(0))
    # the pier boxes are axis-aligned squares (4 m); orientation does not read at map scale
    return g
