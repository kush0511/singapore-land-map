"""Changi Airport Terminal 2 (1990; refreshed and extended 2020-2023) - the middle terminal: a long landside
processor block facing T3/Jewel, with airside piers splaying ESE toward Runway 2 (chevron plan) and a long
south link pier.

Data: outline OSM w173010412 (1176 x 513 m, height 30). Brief: main block ~360 x 175 m at [-56, 73] m from the
OSM centroid along 23.4 deg. Estimated: block 30 m, piers 18 m, white/silver cladding, flat silver roofs.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

OUT = "w173010412"
ANCHOR = dict(lon=103.98971, lat=1.354632, bearing=0)


def build(k, item):
    g = E.terminal(k, OUT, [(360, 175, -56, 73, 23.4, 30.0)], pier_h=18.0,
                      wall="#E4E8EB:3", roof="#C8CED3", block_roof="#BCC3C9")
    fp = k.osm_footprint(OUT)
    skip = lambda x, y: (x + 56) * 0.917 - (y - 73) * 0.397 < -40     # landside (west, toward T3)
    g.add(E.gate_planes(fp, fp, skip=skip, seed=9))
    return g
