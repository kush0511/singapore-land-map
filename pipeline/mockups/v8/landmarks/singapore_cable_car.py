"""Singapore Cable Car, Mount Faber Line (1974; rebuilt as a monocable gondola 2010) - Faber Peak -> HarbourFront ->
Sentosa (Imbiah), strung high over Keppel Harbour between two tall lattice towers.

Data: route = OSM aerialway w28755868 (5 vertices = Imbiah station, Sentosa tower, HarbourFront station, Seah Im
tower, Faber Peak). Station buildings OSM w159637725 (Sentosa / Imbiah) and w184389542 (Faber Peak).
Heights (brief / SCC): Sentosa tower 88 m, Seah Im tower 80 m; HarbourFront station sits at the top of
HarbourFront Tower 2 (OSM 59 m, station ~69 m asl), drawn by the generic city, so the cables pass at ~62 m.
The map has no terrain: the hill stations (Faber 93 m asl, Imbiah 47 m asl) stand on flat ground, so the
cables drop to them - heights above ground, not above sea level.
Estimated: tower base/top widths, sag, cabin size and spacing (67 cabins). The 2015 Sentosa Line is not drawn
(this item starts in 1974 and the spec has no per-year switch).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_south as Z  # noqa: E401,E702

ANCHOR = dict(lon=103.818538, lat=1.263373, bearing=0)    # brief: centroid of the aerialway
LM_XY = {"island": 1.0}      # a 1.7 km line: no plan enlargement on the island (it would overshoot both ends)
ROUTE = "w28755868"
Z_AT = [9.0, 88.0, 62.0, 80.0, 9.0]       # cable height at each route vertex (station / tower tops)
TOWERS = {1: (88.0, 13.0, 5.0), 3: (80.0, 12.0, 5.0)}    # vertex -> (height, base width, top width)


def build(k, item):
    np = k.np
    g = k.Group()
    P = np.asarray(k.osm_line(ROUTE), float)
    d = P[-1] - P[0]
    u = d / np.linalg.norm(d)
    side = np.array([u[1], -u[0]])
    bearing = k.math.degrees(k.math.atan2(u[0], u[1]))
    # lattice towers, turned so the head beam lies across the line
    for i, (h, b0, b1) in TOWERS.items():
        m = Z.lattice_mast(h - 4.0, b0, b1, panels=9, head=(14.0, 4.0, 4.0))
        m.turn(bearing).move(P[i][0], P[i][1], 0)
        g.add(m)
    # two haul ropes (up / down line) 4 m either side of the axis, sagging between supports
    for s in (-4.0, 4.0):
        for i in range(len(P) - 1):
            a = np.r_[P[i] + side * s, Z_AT[i]]
            b = np.r_[P[i + 1] + side * s, Z_AT[i + 1]]
            span = np.linalg.norm(b[:2] - a[:2])
            cab = Z.catenary(a, b, sag=0.025 * span, n=28)
            g.add(k.sweep(cab, 0.45, 5, mat="wire_dark"))
            # cabins hang every ~55 m on each rope
            nc = max(1, int(span / 55))
            for t in (np.arange(nc) + 0.5) / nc:
                j = t * (len(cab) - 1)
                q = cab[int(j)] + (cab[min(int(j) + 1, len(cab) - 1)] - cab[int(j)]) * (j - int(j))
                g.add(k.box(2.6, 2.6, 2.6, q[0], q[1], q[2] - 5.0, mat="dark", roof="dark"))
    # stations: Imbiah (Sentosa) and Faber Peak, low glass pavilions on their OSM footprints
    for ref, h in (("w159637725", 11.0), ("w184389542", 9.0)):
        try:
            fp = k.osm_footprint(ref)
            g.add(k.prism(fp, h, mat="#D9E4EA:3", roof="#C9CED4"))
        except KeyError:
            pass
    return g
