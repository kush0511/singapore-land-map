"""Changi Naval Base (RSS Singapura - Changi Naval Base, opened 2004) - a 128 ha base on reclaimed land at Changi's
south-east tip: a long L-shaped breakwater-wharf enclosing the basin and three finger piers, able to berth an
aircraft carrier. Grey warships alongside make it read as a naval base.

Data: piers/wharves from the local PBF extract - w104359781 (breakwater wharf, ~1.2 km + 1.2 km), w117393900 and
w180551423 (finger piers ~320 x 26 m), w180551425 (~98 m). Deck +3 m (est.). Ships are illustrative: Formidable-
class frigates (114 x 16 m) and a Victory-class corvette (62 x 9 m) berthed along the piers; positions are not
real berthing data. Base buildings come from the generic city.
"""
ANCHOR = dict(lon=104.02583, lat=1.32111, bearing=0)
CLEAR = False
PIERS = {
    "w104359781": [(104.023013, 1.315721), (104.02312, 1.31147), (104.023313, 1.311148), (104.027218, 1.311244),
                   (104.027245, 1.310585), (104.030104, 1.307447), (104.030619, 1.307013), (104.031252, 1.306675),
                   (104.031901, 1.306493), (104.03254, 1.30645), (104.035495, 1.306541), (104.035565, 1.306509),
                   (104.035528, 1.306375), (104.035399, 1.306482), (104.03255, 1.30638), (104.031869, 1.306423),
                   (104.031231, 1.306605), (104.030565, 1.306959), (104.030034, 1.30741), (104.026853, 1.310923),
                   (104.022916, 1.310815), (104.022796, 1.315713)],
    "w117393900": [(104.025056, 1.317127), (104.025292, 1.317122), (104.025221, 1.320024), (104.024989, 1.320018)],
    "w180551423": [(104.026618, 1.317139), (104.026577, 1.320057), (104.026808, 1.320061), (104.026855, 1.317142)],
    "w180551425": [(104.02778, 1.320083), (104.0278, 1.319199), (104.027998, 1.319204), (104.027978, 1.320087)],
}


def _ship(k, x, y, L, W, brg):
    import pathlib
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _zone_east as E
    import numpy as np
    a = np.radians(brg)
    hull = E.opoly(L, W, x, y, brg)
    bow = (x + np.sin(a) * L * 0.62, y + np.cos(a) * L * 0.62)
    from shapely.geometry import Polygon
    side = np.array([np.cos(a), -np.sin(a)]) * W / 2
    fwd = np.array([np.sin(a), np.cos(a)]) * L / 2
    tip = Polygon([tuple(np.array([x, y]) + fwd + side), bow, tuple(np.array([x, y]) + fwd - side)])
    g = k.Group(k.prism(hull.union(tip), 5.0, mat="#7D868C", roof="#9AA2A6"))
    g.add(E.obox(L * 0.32, W * 0.6, 7.0, x - np.sin(a) * L * 0.05, y - np.cos(a) * L * 0.05, brg, z0=5.0,
                 mat="#8C959A", roof="#A9B0B3"))
    g.add(k.prism(E.opoly(3, 3, x + np.sin(a) * L * 0.03, y + np.cos(a) * L * 0.03, brg), 20.0 + L * 0.08, 12.0,
                  "wire_dark", "wire_dark"))
    return g


def build(k, item):
    g = k.Group()
    for ref, ll in PIERS.items():
        g.add(k.prism(k.poly_ll(ll).buffer(0), 3.0, mat="concrete", roof="#BDB8AE"))
    for lon, lat, L, W, side in ((104.025140, 1.31857, 114, 16, -1), (104.026720, 1.31860, 114, 16, 1),
                                 (104.025140, 1.31857, 62, 9, 1)):
        x, y = k.ll(lon, lat)
        off = (13 + W / 2 + 1) * side
        dy = -40 if L < 100 else 0
        g.add(_ship(k, x + off, y + dy, L, W, 1.0))
    return g
