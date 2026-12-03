"""Johor Bahru-Singapore RTS Link (u/c, opening c. end-2026/2027) - the only visible part on the Singapore side is
the single-track-pair concrete viaduct rising from the Woodlands North coast portal and crossing the Johor Strait
(up to 25 m above MHWS, 75 m navigation span) to Bukit Chagar; the station and tunnels are underground and the
CIQ building is low.

Data: viaduct alignment = OSM way/178591205 (railway=construction, bridge=yes, 3.5 km incl. the Malaysian
landing). Deck ~10 m wide; height profile is an estimate: ramps up from the Singapore portal over ~150 m to
~25 m over the strait, ~15 m on the Johor side. Piers every ~50 m. CIQ building (brief: ~180 x 160 m, ~18 m)
at the brief offset, as a low block. Plans render as white models automatically.
"""
import numpy as np

ANCHOR = dict(lon=103.7859, lat=1.4489, bearing=0)


def build(k, item):
    g = k.Group()
    P = k.osm_line("w178591205")[:, :2]
    if np.linalg.norm(P[0]) > np.linalg.norm(P[-1]):
        P = P[::-1]                                         # start at the Singapore end
    line = k.shapely.LineString(P)
    L = line.length
    ds = np.arange(0, L, 12.0)
    def zf(d):                                              # deck height profile
        if d < 150:
            return 2.0 + 23.0 * d / 150.0
        if d < 1600:
            return 25.0
        return max(15.0, 25.0 - (d - 1600) / 100.0)
    pts = np.array([[*line.interpolate(d).coords[0], zf(d)] for d in ds])
    g.add(k.sweep(pts, k.rect(10.0, 2.4, 0.0, -1.2), mat="#E8E6E0"))
    for d in np.arange(50.0, L, 50.0):
        p = line.interpolate(d)
        g.add(k.box(3.0, 3.0, zf(d) - 2.4, cx=p.x, cy=p.y, mat="#D6D2C8"))
    ciq = k.rect(180.0, 160.0, 18.0, 121.0)
    g.add(k.prism(k.affinity.rotate(ciq, 90 - 72, origin=(18.0, 121.0)), 18.0, mat="white"))
    return g
