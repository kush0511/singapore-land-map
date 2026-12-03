"""Underwater World (1991-2016) - Asia's first walk-through acrylic-tunnel oceanarium at Siloso Point, next to Fort
Siloso; mostly underground, with low aqua-themed entrance pavilions on the surface. Demolished after closing in 2016.

Data: position = catalogue (80 Siloso Road); not in OSM (the site now holds newer buildings).
Estimated: one ~40 x 30 m, 9 m pavilion with a wave roof plus a smaller drum (marker-scale item).
"""
import numpy as np


def build(k, item):
    g = k.Group()
    hall = k.prism(k.rect(40, 30), 6.0, mat="#BFE3E8:1", roof="#6FB7C9")
    g.add(hall)
    roof = k.surface(lambda a, b: ((a - 0.5) * 42, (b - 0.5) * 32, 6.0 + 2.5 * np.sin(np.pi * a * 2) * 0.5 + 1.5),
                     nu=16, nv=4, mat="#6FB7C9", thickness=0.6)
    g.add(roof)
    g.add(k.cylinder(8.0, 7.0, 0, n=32, mat="#9FD3DE").move(28, -6, 0))
    g.add(k.dome(8.0, 3.0, z0=7.0, n=32, rings=6, mat="#6FB7C9").move(28, -6, 0))
    return g
