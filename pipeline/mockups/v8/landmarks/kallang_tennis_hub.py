"""Kallang Tennis Hub (2024, Kallang Alive) - a big low indoor hall with three show courts (c. 1,300-1,400 seats)
under one huge roof, a second large covered-court roof (WCH Arena) to the north, and blocks of open hard courts.

Data: hall OSM w172472782 (117 x 87 m, long axis 65 deg), second roof OSM w1491118211 'WCH Arena' (100 x 79 m).
Estimated: hall 20 m (brief: international indoor tennis needs 12 m+ clear), second roof an open shelter at 15 m.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.877244, lat=1.301414, bearing=0)


def build(k, item):
    g = k.Group()
    g.add(E.barrel(k.osm_footprint("w172472782"), 15.0, 5.0, mat="#E3E7E9:3", roof="#C3CBD2"))
    g.add(E.canopy(k.osm_footprint("w1491118211"), 15.0, mat="#D8DEE2"))
    return g
