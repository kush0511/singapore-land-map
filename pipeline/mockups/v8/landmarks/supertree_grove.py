"""Supertree Grove, Gardens by the Bay (2012, Grant Associates / Atelier One) - reference implementation.

Twelve 'Supertrees' 25-50 m tall in the grove (plus smaller clusters to the east): a flared base, a slim trunk
wrapped in planted panels, and an open steel canopy that flares out like an umbrella turned up. The tallest
(50 m, with the rooftop bistro) is the mapped OSM tower w572839881 (canopy ~28 m across). The OCBC Skyway
(OSM w687915906, 22 m up, ~128 m long) hangs between them. Tree positions follow the mapped towers and the
skyway's kinks; heights from the published 25-50 m range.
"""
import numpy as np

ANCHOR = dict(lon=103.8636, lat=1.2820, bearing=0.0)

# (x, y, height m, canopy radius m) in local metres; first = 50 m tree with the bistro
GROVE = [(37.4, -6.7, 50, 14.0),
         (6.5, -38.0, 42, 10.5), (-3.2, -14.3, 42, 10.5), (4.5, 18.2, 37, 9.5), (21.9, 37.3, 33, 9.0),
         (56.8, 39.6, 30, 8.5), (67.9, 32.8, 36, 9.5), (80.4, -0.2, 33, 9.0), (98.0, 21.0, 27, 8.0),
         (89.0, 54.6, 25, 7.5), (20.3, -48.1, 29, 8.0), (60.0, -30.0, 31, 8.5)]
EAST = [(229.0, 58.2, 27, 7.5), (244.9, 27.5, 34, 9.0), (260.1, 52.6, 25, 7.0)]


def supertree(k, h, rc, bistro=False):
    """rc from the table is the mapped minimum; real canopies are about 0.7 x the height across (50 m tree ~ 36 m)"""
    rc = max(rc, 0.36 * h)
    g = k.Group()
    trunk = [(4.6, 0.0), (3.0, 0.08 * h), (2.2, 0.35 * h), (2.0, 0.62 * h), (2.6, 0.72 * h)]
    g.add(k.revolve(trunk, n=16, mat="supertree"))
    # vertical gardens: the trunk reads green-on-mauve (planted panels over most of its height)
    for z0, z1 in ((0.10, 0.30), (0.36, 0.50), (0.56, 0.68)):
        r = 2.9 - 1.1 * z0
        g.add(k.cylinder(r, (z1 - z0) * h, z0 * h, n=16, mat="#6FAE5A"))
    # open steel canopy: a flared funnel + stiff rim, the radial ribs read as a lattice
    canopy = [(2.6, 0.72 * h), (0.5 * rc, 0.84 * h), (rc, h)]
    g.add(k.revolve(canopy, n=28, mat="supertree_canopy", cap_ends=False, crease_deg=80))
    rim = k.arc(rc, 0, 360, 48, z=h)
    g.add(k.sweep(rim, 0.6, 6, mat="supertree"))
    if bistro:
        g.add(k.cylinder(7.0, 4.5, 0.80 * h, n=24, mat="glass_clear"))
    return g


def build(k, item):
    g = k.Group()
    for i, (x, y, h, rc) in enumerate(GROVE + EAST):
        g.add(supertree(k, h, rc, bistro=(i == 0)).move(x, y, 0))
    # OCBC Skyway: the mapped path at 22 m, a light deck with railings
    sk = k.osm_line("w687915906")
    P = k.spline(sk[::3], n=60)
    path = np.c_[P, np.full(len(P), 22.0)]
    g.add(k.sweep(path, [(-1.3, -0.5), (1.3, -0.5), (1.3, 0.0), (-1.3, 0.0)], mat="wire_white"))
    return g
