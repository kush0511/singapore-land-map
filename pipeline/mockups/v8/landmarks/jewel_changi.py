"""Jewel Changi Airport (2019, Safdie Architects / RSP) - a 200 x 150 m toroidal glass-and-steel gridshell in
front of Terminal 1: steep near the rim, rising to a broad crown and dipping into a central oculus from which
the 40 m Rain Vortex falls.

Data: outline OSM w744520551 (203 x 153 m, long axis ~117 deg, height 37, roof:shape dome, glass #516272).
Estimated: radial profile (peak ~37 m at 35 % of the radius, oculus ~12 m across dipping ~6 m below the crown),
oculus at the outline centroid (brief: within ~10 m of it). Glass drawn lighter than OSM so it reads as glass,
with the diamond-lattice pattern for the steel grid.
"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.989747, lat=1.360219, bearing=0)
H, S_PK, S_EYE = 37.0, 0.33, 0.08


def zfun(s):
    if s >= S_PK:
        u = (s - S_PK) / (1 - S_PK)
        return H * max(0.0, 1 - u ** 3.0) ** 0.5
    if s >= S_EYE:                                  # gentle dish into the oculus
        u = (S_PK - s) / (S_PK - S_EYE)
        return H - 5.0 * u ** 1.8
    return H - 5.0 - (S_EYE - s) / S_EYE * 60.0     # the funnel throat


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w744520551").convex_hull   # OSM outline has two small notches; the roof is a clean oval
    rim = [S_PK + (1 - S_PK) * math.cos(t) for t in np.linspace(0, math.pi / 2, 16)][:-1]
    dish = list(np.linspace(S_PK, S_EYE, 7))
    throat = [0.065, 0.055]
    ss = rim + dish + throat
    g.add(E.profile_shell(fp, zfun, ss, n=120, mat="#A9C1D3:4", cap_mat="water"))
    return g
