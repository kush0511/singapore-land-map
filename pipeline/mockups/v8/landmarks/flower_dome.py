"""Flower Dome, Gardens by the Bay (2012, WilkinsonEyre / Atelier One) - reference implementation.

The larger conservatory (1.2 ha, ~38 m high): a long, smooth glass gridshell carried by a ring of steel arches,
lower and longer than the Cloud Forest. Outline = OSM w171142595 (~168 x 98 m, long axis ~E-W).
"""
import numpy as np

ANCHOR = dict(lon=103.8636, lat=1.2820, bearing=0.0)     # same frame as the grove (positions from OSM)


def build(k, item):
    g = k.Group()
    fp = k.Polygon(k.osm_line("w171142595")).buffer(0)
    g.add(k.prism(fp.buffer(2.0), 3.0, mat="concrete", roof="green_roof"))
    c = np.array(fp.centroid.coords[0])
    apex = c + (6, -8)
    g.add(k.shell_over(fp, 35.0, apex=apex, n=96, rings=16, a=2.0, b=0.62, z0=3.0, mat="gridshell"))
    # the external arches (the dome's signature ribs), across the short direction
    mr = fp.minimum_rotated_rectangle
    q = np.asarray(mr.exterior.coords)[:4]
    e1, e2 = q[1] - q[0], q[2] - q[1]
    if np.linalg.norm(e1) < np.linalg.norm(e2):
        e1, e2 = e2, e1
    u, v = e1 / np.linalg.norm(e1), e2 / np.linalg.norm(e2)
    L, W = np.linalg.norm(e1), np.linalg.norm(e2)
    for t in np.linspace(-0.38, 0.38, 7):
        pts = []
        for s in np.linspace(-0.5, 0.5, 25):
            p = c + u * t * L + v * s * W
            if not fp.contains(k.Point(*p)):
                continue
            z = k.shell_z(fp, 35.0, p, apex=apex, a=2.0, b=0.62, z0=3.0)
            pts.append((p[0], p[1], z + 0.8))
        pts = [p for p in pts if p[2] > 3.6]
        if len(pts) > 3:
            g.add(k.sweep(np.asarray(pts), 0.5, 6, mat="wire_white"))
    return g
