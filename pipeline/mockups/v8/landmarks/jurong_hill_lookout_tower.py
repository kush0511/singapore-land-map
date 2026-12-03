"""Jurong Hill Lookout Tower (1970, JTC's Jurong Hill Park) - a small white concrete lookout on the 60 m
Jurong Hill: a central core wrapped by a spiral ramp climbing to stacked round viewing decks.

Data: OSM way/115826789 (18 x 18 m footprint) for position and plan size.
Estimated (photos; height not published, brief est. 15-20 m): core 3.5 m radius to 18 m, three round decks
(r 9 / 8 / 7 m) at 6, 12 and 17 m, a 2.5 m spiral ramp of 2.2 turns wrapping outside the decks, white parapets with a red band on the top deck (accent colour low confidence).
The map has no terrain, so the hill itself is not raised.
SCALE close 2.5: an 18 m icon that would otherwise be a speck beside the factories of Jurong.
"""
import math

ANCHOR = dict(lon=103.707856, lat=1.317422, bearing=0)
SCALE = {"close": 2.5}


def build(k, item):
    g = k.Group()
    g.add(k.cylinder(3.5, 18.0, n=32, mat="white"))
    g.add(k.dome(3.5, 1.5, z0=18.0, n=32, rings=4, mat="white"))
    for z, r in ((6.0, 9.0), (12.0, 8.0), (17.0, 7.0)):
        g.add(k.cylinder(r, 0.6, z0=z - 0.6, n=40, mat="white"))
        g.add(k.cylinder(r, 1.1, z0=z, n=40, mat="#C9554A" if z > 16 else "white"))   # parapets; red top band
    path = [(9.6 * math.cos(t), 9.6 * math.sin(t), 17.0 * t / (2.2 * 2 * math.pi))
            for t in k.np.linspace(0, 2.2 * 2 * math.pi, 120)]
    g.add(k.sweep(path, section=[(-1.25, -0.5), (1.25, -0.5), (1.25, 0.0), (-1.25, 0.0)], mat="white",
                  smooth=True))
    return g
