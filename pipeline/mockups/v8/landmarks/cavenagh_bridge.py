"""Cavenagh Bridge (1869) - white wrought-iron Ordish-Lefeuvre suspension bridge across the Singapore River
between Empress Place and the Fullerton: four short end pylons with straight chain stays fanning to the deck.
Data: OSM bridge area w479234323 and footway w534684103 give the axis; total 79.25 m, span 60.96 m, width
9.45 m (Wikipedia). Deck ~4 m and pylons ~8 m above deck are estimates from photos. Chains in wire_white.
"""
import numpy as np


def build(k, item):
    g = k.Group()
    a = k.osm_line("w534684103")
    p0, p1 = a[0], a[-1]
    d = p1 - p0
    L0 = float(np.linalg.norm(d))
    u = d / L0
    n = np.array([-u[1], u[0]])
    mid = (p0 + p1) / 2
    L, W, zd = 79.25, 9.45, 4.0
    q0, q1 = mid - u * L / 2, mid + u * L / 2
    g.add(k.beam(np.r_[q0, zd], np.r_[q1, zd], W, 1.2, mat="#F4F2EC"))
    for s in (-1, 1):                                          # girders / railings
        g.add(k.beam(np.r_[q0 + n * s * W / 2, zd + 1.3], np.r_[q1 + n * s * W / 2, zd + 1.3], 0.6, 1.3,
                     mat="#F4F2EC"))
    stays = []
    for e in (-1, 1):
        for s in (-1, 1):
            base = mid + u * e * 30.5 + n * s * (W / 2 + 0.3)
            g.add(k.box(1.4, 1.4, 9.0, mat="#F7F6F1").move(base[0], base[1], zd))
            g.add(k.cone(1.0, 0.2, 1.4, zd + 9.0, n=4, mat="#F7F6F1").rotate(45).move(base[0], base[1]))
            top = np.r_[base, zd + 8.6]
            for f in (0.22, 0.42, 0.62, 0.82, 1.0):
                stays.append((top, np.r_[base - u * e * 30.5 * f, zd + 1.4]))
    g.add(k.struts(stays, r=0.22, n=6, mat="wire_white"))
    for e in (-1, 1):                                          # abutments
        q = mid + u * e * (L / 2 - 3)
        ab = k.affinity.rotate(k.rect(6, W + 2), np.degrees(np.arctan2(u[1], u[0])), origin=(0, 0))
        g.add(k.prism(k.affinity.translate(ab, q[0], q[1]), zd, mat="#D8D2C4"))
    return g
