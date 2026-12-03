"""Sentosa Merlion (1995-2019, James Martin) - a 37 m glass-fibre-reinforced-concrete Merlion on Imbiah, far larger
than the Marina Bay statue: lion head with an open mouth (viewing gallery at level 9, crown gallery at level 12) on a
scaly fish body rising from a coiled tail, at the head of the mosaic Merlion Walk. Demolished in 2019 for the
Sensoryscape link.

Data: position OSM node 3686388538 (catalogue point, 0.4 m); height 37 m (brief).
Estimated (photos): base ~16 x 20 m including the tail coil, body width 10-12 m, facing north towards the harbour,
sandstone colour with a darker ochre mane.
"""
import numpy as np

SCALE = {"close": 1.5}       # 37 m but only ~11 m wide: a modest boost so the figure reads (icon rule, AUTHORING 6.3)
FACING = 0.0
SAND, MANE = "#E2C48E", "#C99A5A"


def build(k, item):
    g = k.Group()
    g.add(k.cylinder(10.0, 2.0, 0, n=40, mat="#D8CDB8"))                            # plaza / base
    # coiled tail wrapping the base, fin lifting at the back
    t = np.linspace(0, 1.6, 60)
    coil = np.c_[6.5 * np.cos(2 * np.pi * t + 1.6) * (1 - 0.25 * t), 6.5 * np.sin(2 * np.pi * t + 1.6) * (1 - 0.25 * t) - 1.0,
                 2.0 + 3.5 * t]
    g.add(k.sweep(coil, 1.0, 14, mat=SAND, scale=np.linspace(2.6, 1.3, len(t))))
    # tail fin fanning up behind (south of) the coil
    g.add(k.surface(lambda u, v: ((v - 0.5) * (2.0 + 7.0 * u), -6.5 - 4.5 * u, 4.0 + 13.0 * u - 2.5 * np.abs(v - 0.5) * u),
                    nu=8, nv=6, mat=MANE, thickness=0.8))
    # fish body: a scaly column narrowing at the waist, arching slightly forward
    spine = k.spline([(0, -1.5, 2.5), (0, -0.9, 9.0), (0, 0.0, 16.0), (0, 0.8, 24.0)], n=30)
    g.add(k.sweep(spine, 1.0, 24, mat=SAND, scale=np.interp(np.linspace(0, 1, len(spine)), [0, 0.5, 1], [5.2, 3.9, 4.4])))
    # lion head: mane behind, face forward, open mouth (upper and lower jaw), crown on top
    g.add(k.ellipsoid(6.6, 5.4, 6.2, 28.9, n=40, rings=16, mat=MANE).move(0, -0.4, 0))     # mane, 22.7-35.1
    g.add(k.ellipsoid(4.4, 4.0, 4.6, 29.6, n=36, rings=14, mat=SAND).move(0, 2.6, 0))      # face
    g.add(k.ellipsoid(3.0, 2.8, 1.5, 29.2, n=24, rings=8, mat=SAND).move(0, 5.6, 0))       # upper jaw / snout
    g.add(k.ellipsoid(2.5, 2.4, 0.9, 26.6, n=24, rings=8, mat=SAND).move(0, 5.2, 0))       # lower jaw
    g.add(k.cylinder(2.4, 1.8, 35.0, n=24, mat=MANE).move(0, -0.2, 0))                     # crown gallery
    g.add(k.cone(2.4, 1.6, 0.6, 36.8, n=24, mat=MANE).move(0, -0.2, 0))
    return g.turn(FACING)
