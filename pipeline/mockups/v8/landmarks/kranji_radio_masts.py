"""Kranji transmitting station mast field (former BBC Far Eastern Relay Station, 1978-2023) - a row of tall
lattice masts carrying HF curtain antennas north of Kranji Marshes; closed July 2023 (year_to from the
catalogue), structures being demolished.

Data: the 18 mast positions are the OSM man_made=tower nodes 1969329376-384 and 1969329560-568 (local offsets
from the anchor, read from the PBF). Mast heights are not published: 75 m is an estimate (typical HF curtain
towers 60-100 m). Masts closer than 30 m are treated as a pair carrying a curtain array, drawn as a thin
'wire' panel (no ink) between them. Lattice members are all wire.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_west as W  # noqa: E402

ANCHOR = dict(lon=103.731892, lat=1.422649, bearing=0)
MASTS = [(365, -133), (367, -36), (291, -1), (235, 25), (159, 60), (-38, 74), (-44, 90), (57, 108), (51, 125),
         (278, -221), (403, -164), (-445, -51), (-520, -15), (-262, -7), (-269, 8), (-136, 38), (-349, 45),
         (-142, 54)]
H = 75.0


def build(k, item):
    g = k.Group()
    for x, y in MASTS:
        g.add(W.lattice_mast(H, base=5.0, top=1.6, x=x, y=y, mat="wire_dark", tip="red"))
    P = np.array(MASTS, float)
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            if np.linalg.norm(P[i] - P[j]) < 30.0:            # curtain array between a mast pair
                a, b = P[i], P[j]
                d = b - a
                L = float(np.linalg.norm(d))
                c = (a + b) / 2
                panel = k.box(L, 0.4, H - 25.0, z0=18.0, mat="wire")
                g.add(panel.rotate(np.degrees(np.arctan2(d[1], d[0]))).move(c[0], c[1], 0))
    g.add(k.box(60.0, 25.0, 9.0, cx=60.0, cy=40.0, mat="#E6E6E2", roof="#AEB4BA"))   # transmitter hall (est.)
    return g
