"""Johor-Singapore Causeway (1923/24) - 1,056 m rock-filled causeway across the Johor Strait, Woodlands to
Johor Bahru, carrying the road (both directions), the KTM railway and three large water pipelines.

Data: the centreline is fitted (principal axis) through the OSM road and rail ways on the causeway
(w523631512, w709126761 road; w925109455 KTM; w60798953 / w184746808 the bridge over the lock channel) and
centred on the catalogue mid-strait anchor; length 1,056 m (published). Section from the brief: ~28 m deck on a
rock embankment widening to ~40 m at the waterline, deck ~4 m above high water. The lock channel and lift
bridge sit ~170 m from the Johor end (brief offset). Pipe diameters (~2 m) and deck layout are estimates.
"""
import numpy as np

ANCHOR = dict(lon=103.76915, lat=1.45277, bearing=0)
WAYS = ["w523631512", "w709126761", "w925109455", "w60798953", "w184746808"]
LENGTH = 1056.0
LOCK_FROM_NORTH = 170.0     # m from the Johor end
LOCK_GAP = 22.0


def build(k, item):
    pts = []
    for ref in WAYS:
        try:
            pts.append(k.osm_line(ref)[:, :2])
        except KeyError:
            pass
    P = np.vstack(pts) if pts else np.array([[0, -1.0], [0, 1.0]])
    c = P.mean(0) * 0.0                                   # centred on the anchor (mid-strait)
    u = np.linalg.svd(P - P.mean(0))[2][0]
    if u[1] < 0:
        u = -u                                            # u points north (towards Johor)
    nrm = np.array([u[1], -u[0]])                         # east side
    s0, s1 = -LENGTH / 2, LENGTH / 2
    lock = s1 - LOCK_FROM_NORTH
    g = k.Group()
    sec = k.Polygon([(-20, 0), (20, 0), (14, 4.0), (-14, 4.0)])  # (across, z) trapezoid embankment

    def run(a, b):
        L = b - a
        # extrude the cross-section along u: build in (across=x, along=y, z) then rotate
        V2 = np.asarray(sec.exterior.coords)[:-1]
        part = k.prism(k.Polygon(V2), L, mat="#B7AE9E", roof="#B7AE9E")   # section in x-y, extruded along z
        part.rotate_x(90)                                 # y (height) -> z ; z (length) -> -y
        part.move(0, b, 0)
        ang = np.degrees(np.arctan2(u[1], u[0])) - 90.0
        part.rotate(ang).move(c[0], c[1], 0)
        g.add(part)
        deck = k.rect(26.0, L, 0.0, (a + b) / 2)
        g.add(k.slab(k.affinity.translate(k.affinity.rotate(deck, ang, origin=(0, 0)), c[0], c[1]), 4.6, t=0.6,
                     mat="#9BA2A8"))
        rail = k.rect(5.0, L, -9.0, (a + b) / 2)          # KTM track strip on the west side
        g.add(k.slab(k.affinity.translate(k.affinity.rotate(rail, ang, origin=(0, 0)), c[0], c[1]), 4.8, t=0.4,
                     mat="#8C7B6A"))
        for dx in (13.5, 15.6, 17.7):                      # the three water mains along the east edge
            p0 = c + u * a + nrm * dx
            p1 = c + u * b + nrm * dx
            g.add(k.sweep(np.array([[p0[0], p0[1], 3.6], [p1[0], p1[1], 3.6]]), 1.0, n=10, mat="#C9CDD1"))

    run(s0, lock - LOCK_GAP / 2)
    run(lock + LOCK_GAP / 2, s1)
    # lift bridge over the lock channel: a deck plus two small towers
    ang = np.degrees(np.arctan2(u[1], u[0])) - 90.0
    br = k.rect(26.0, LOCK_GAP + 6.0, 0.0, lock)
    g.add(k.slab(k.affinity.translate(k.affinity.rotate(br, ang, origin=(0, 0)), c[0], c[1]), 4.6, t=1.2,
                 mat="#7E8790"))
    for side in (-1, 1):
        q = c + u * lock + nrm * side * 15.0
        g.add(k.box(3.0, 3.0, 12.0, cx=q[0], cy=q[1], mat="#7E8790"))
    return g
