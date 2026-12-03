"""The Merlion (1972, Lim Nang Seng; moved to Merlion Park 2002) - reference implementation.

8.6 m cement-fibre statue: lion head on a fish body, tail curling under, standing on a rock plinth at the tip of
Merlion Park, facing east across Marina Bay (towards MBS) and spouting a jet of water.
It is tiny at map scale, so SCALE lets the map views draw it larger (allowed for small icons; see AUTHORING.md).
"""
import numpy as np

SCALE = {"close": 3.0, "island": 1.0}     # uniform exaggeration about the anchor in those views
FACING = 90.0                              # bearing the lion faces (east)


def build(k, item):
    g = k.Group()
    g.add(k.cylinder(3.2, 1.2, 0, n=20, mat="concrete", smooth=False))           # pier tip
    g.add(k.cone(2.4, 1.8, 1.8, 1.2, n=12, mat="stone", smooth=False))           # rock plinth
    # fish body: tapering curve rising from a curled tail
    spine = k.spline([(0.0, -1.2, 3.0), (0.0, -1.9, 2.4), (0.0, -1.4, 2.0), (0.0, 0.0, 2.4), (0.0, 0.2, 4.0),
                      (0.0, 0.0, 5.8), (0.0, 0.3, 6.8)], n=40)
    rad = np.linspace(0.35, 1.25, len(spine)) ** 1.1
    g.add(k.sweep(spine, 1.0, 14, mat="merlion", scale=rad))
    # lion head with mane, mouth towards +y
    g.add(k.ellipsoid(1.35, 1.25, 1.2, 7.6, n=18, rings=10, mat="merlion").move(0, 0.4, 0))
    g.add(k.ellipsoid(1.6, 1.0, 1.45, 7.3, n=18, rings=10, mat="merlion").move(0, -0.2, 0))
    g.add(k.ellipsoid(0.55, 0.6, 0.45, 7.2, n=10, rings=6, mat="merlion").move(0, 1.55, 0))
    # water jet arcing out into the bay
    t = np.linspace(0, 1, 30)
    jet = np.c_[np.zeros_like(t), 1.9 + 9.0 * t, 7.2 + 1.6 * t - 8.4 * t ** 2]
    g.add(k.sweep(jet, 0.22, 8, mat="pool", scale=np.linspace(1.0, 1.8, len(t))))
    return g.turn(FACING)
