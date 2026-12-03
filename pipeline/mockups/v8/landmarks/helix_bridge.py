"""The Helix Bridge (2010, Cox Architecture / Architects 61 / Arup) - reference implementation.

A 280 m curved pedestrian bridge (Marina Centre -> Marina South, beside Bayfront Bridge) wrapped in a stainless
steel double helix (DNA-like): two helices of different radii, half a turn apart, tied by struts; deck runs
through the lower part of the tube. Route = the OSM 'The Helix' footways (data/osm/raw/named).
"""
import numpy as np

WAYS = ["w395120470", "w395120469", "w164881537", "w687965213", "w687965212", "w687965211"]   # north -> south


def route(k):
    pts = []
    for w in WAYS:
        p = k.osm_line(w)
        if pts and np.linalg.norm(pts[-1][-1] - p[0]) > np.linalg.norm(pts[-1][-1] - p[-1]):
            p = p[::-1]
        pts.append(p)
    P = np.vstack(pts)
    keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 0.5]
    return k.spline(P[keep], n=120)


def build(k, item):
    g = k.Group()
    P2 = route(k)
    deck_z = 4.0
    axis = np.c_[P2, np.full(len(P2), deck_z + 3.2)]
    deck_path = np.c_[P2, np.full(len(P2), deck_z)]
    g.add(k.sweep(deck_path, [(-3.2, -1.2), (3.2, -1.2), (3.2, 0.0), (-3.2, 0.0)], mat="deck"))
    outer = k.helix_along(axis, 5.6, 22.0, 0.0)
    inner = k.helix_along(axis, 4.4, 22.0, 180.0)
    g.add(k.sweep(outer, 0.35, 6, mat="wire_white"))
    g.add(k.sweep(inner, 0.28, 6, mat="wire_white"))
    # ties between the two helices every few metres
    idx = np.arange(0, min(len(outer), len(inner)), 4)
    g.add(k.struts([(outer[i], inner[i]) for i in idx], r=0.12, n=4, mat="wire"))
    # piers
    for t in (0.2, 0.45, 0.7):
        i = int(t * (len(P2) - 1))
        g.add(k.cylinder(1.0, deck_z - 1.0, -2.0, n=10, mat="concrete").move(P2[i][0], P2[i][1], 0))
    return g
