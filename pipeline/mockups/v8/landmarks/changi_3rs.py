"""Changi Three-Runway System - Runway 3 (02R/20L), the former Changi Air Base (East) runway extended to 4 km and
converted for civil use (opening 2027), ~1.8 km east of Runway 2, with the midfield taxiways crossing the T5 site.
Only the new runway and its link taxiways are modelled (Runways 1 and 2 already exist and belong to the airport
ground); renders white while under construction.

Data: Runway 3 OSM way/628361086 thresholds 103.999843,1.322394 (02R) and 104.014107,1.356178 (20L), 60 m wide;
Runway 2 threshold 02C 103.984967,1.328799 / 20C 103.998966,1.36195 (for the taxiway links). Taxiway layout est.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=104.006977, lat=1.339285, bearing=0)
LM_XY = {"island": 1.0}
CLEAR = False


def build(k, item):
    g = k.Group()
    a, b = k.ll(103.999843, 1.322394), k.ll(104.014107, 1.356178)
    g.add(E.strip(a, b, 60.0, z=0.5, t=0.5, mat="#D9DCDE"))
    import numpy as np
    a, b = np.array(a), np.array(b)
    u = (b - a) / np.linalg.norm(b - a)
    v = np.array([u[1], -u[0]])                     # east
    g.add(E.strip(a - 210 * v, b - 210 * v, 23.0, z=0.4, t=0.4, mat="#E2E4E5"))     # parallel taxiway (west)
    r2a, r2b = np.array(k.ll(103.984967, 1.328799)), np.array(k.ll(103.998966, 1.36195))
    for t in (0.25, 0.55, 0.85):                    # cross-midfield links to Runway 2
        p = a + (b - a) * t - 210 * v
        q = r2a + (r2b - r2a) * t
        g.add(E.strip(q + 120 * v, p, 23.0, z=0.4, t=0.4, mat="#E2E4E5"))
    return g
