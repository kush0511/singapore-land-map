"""SkyHelix Sentosa (2021) - Singapore's highest open-air panoramic ride on Imbiah hill: a slim 35 m white mast
with an open ring of seats wound helically round it that rises to the top (79 m above sea level).

Data: OSM w176839464 (man_made=tower, height 35, base 12 x 12 m).
Estimated: mast diameter 3 m, ring 12 m across drawn raised at ~24 m, base kiosk 4 m.
"""
import numpy as np


def build(k, item):
    g = k.Group()
    try:
        fp = k.osm_footprint("w176839464")
        c = np.array(fp.centroid.coords[0])
    except KeyError:
        c = np.zeros(2)
    g.add(k.cylinder(6.0, 4.0, 0, n=32, mat="#E9EEF1").move(*c, 0))         # loading platform
    g.add(k.cylinder(1.5, 35.0, 0, n=24, mat="white").move(*c, 0))          # mast
    g.add(k.cone(1.9, 1.2, 1.5, 35.0, n=24, mat="white").move(*c, 0))
    hx = k.helix(6.0, 4.0, 1.0, n=60, axis="z", z=22.0)                     # helical seat ring (raised)
    g.add(k.sweep(hx, [(-0.9, -0.5), (0.9, -0.5), (0.9, 0.5), (-0.9, 0.5)], mat="white").move(*c, 0))
    arms = [((c[0], c[1], 24.0), (c[0] + 6 * np.cos(a), c[1] + 6 * np.sin(a), 22.0 + 4.0 * i / 8))
            for i, a in enumerate(np.linspace(0, 2 * np.pi, 8, endpoint=False))]
    g.add(k.struts(arms, r=0.3, n=5, mat="wire_white"))
    return g
