"""Old National Stadium, Kallang (1973-2010) - the 55,000-seat open concrete bowl that hosted NDPs: an oval of
raked terraces around a red running track and green pitch, one long covered grandstand on the west side, and
four tall floodlight masts at the corners. Demolished 2010-11 for the Sports Hub (same site).

Data: brief only (nothing left in OSM). Estimated from historic aerials/photos: oval c. 260 x 220 m (N-S x E-W) incl.
outer ramps, rim ~22 m, pitch N-S, west grandstand canopy ~150 m long at 15-30 m, floodlight masts ~55 m.
Catalogue years (1973-2010) are respected by the pipeline.
"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.87461, lat=1.30428, bearing=0)
CLEAR = False          # the 2014 stadium stands on the site in later years; nothing generic to clear pre-2010
AX, AY = 1.0, 1.18     # plan squash: long axis N-S


def build(k, item):
    g = k.Group()
    # bowl: outer battered wall up to the rim, terraces raking down to the track edge (closed (r, z) profile)
    prof = [(100, 0.0), (98, 21.0), (93, 22.0), (64, 3.0), (64, 0.0)]
    mats = ["#D9D3C6:1", "#CFC9BC", "#B9B4AA", "#B9B4AA", "#B9B4AA"]
    g.add(E.lathe_ring(prof, AX, AY, n=128, mats=mats))
    # outer spiral ramps / concourse ring at the base (the 'skirt' seen in aerials)
    g.add(E.lathe_ring([(110, 0.0), (110, 6.0), (99, 6.0), (99, 0.0)], AX, AY, n=128, mat="#D6D0C3"))
    # running track and pitch
    g.add(k.prism(k.ellipse(64, 64 * AY, 96), 0.6, mat="#C8634A", roof="#C8634A"))
    g.add(k.prism(k.rect(68, 105), 0.9, mat="#7DB861", roof="#7DB861"))
    # west covered grandstand: a long cantilevered canopy over the west terraces
    ts = np.linspace(math.radians(150), math.radians(210), 24)
    inner = [(78 * math.cos(t) * AX, 88 * math.sin(t) * AY) for t in ts]
    outer = [(102 * math.cos(t) * AX, 114 * math.sin(t) * AY) for t in ts[::-1]]
    can = k.Polygon(inner + outer)
    g.add(k.slab(can, 30.0, 1.6, mat="#F1EFEA", top="#E6E3DC"))
    g.add(k.prism(can.buffer(-6).difference(k.Polygon(inner).buffer(2)), 6.2, 22.0, "#E4E0D7", "#E4E0D7"))   # stand back wall up to the canopy soffit
    # floodlight masts at the four 'corners' of the oval, lamp banks facing the pitch
    for a in (45, 135, 225, 315):
        t = math.radians(a)
        x, y = 104 * math.cos(t) * AX, 104 * math.sin(t) * AY
        g.add(k.cylinder(1.4, 50.0, 0, n=12, mat="grey"))
        g[-1].move(x, y, 0)
        head = k.box(12, 3, 7, 0, 0, 50.0, "#CBD0D4", "#CBD0D4").rotate(a + 90).move(x, y, 0)
        g.add(head)
    return g
