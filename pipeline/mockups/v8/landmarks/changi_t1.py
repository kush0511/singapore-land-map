"""Changi Airport Terminal 1 (1981; upgraded 2012; arrival hall expanded with Jewel 2019) - low flat terminal on
the airport's 23 deg runway grid: processor block facing Jewel (SSW), two airside finger piers to the NNE that
splay apart at their ends, and two landside arms flanking Jewel.

Data: outline OSM w26561741 (785 x 595 m, height 30, 3 levels). Brief: processor block ~320 x 220 m at
[-38, -94] m from the OSM centroid, long side at 113 deg; piers and arms est. 15-20 m. Estimated: block 30 m,
piers/arms 18 m, pale grey-white cladding with mullion stripes, flat grey roofs.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

OUT = "w26561741"
ANCHOR = dict(lon=103.990643, lat=1.36237, bearing=0)


def build(k, item):
    g = E.terminal(k, OUT, [(320, 220, -38, -94, 113.3, 30.0)], pier_h=18.0,
                      wall="#DDE2E6:3", roof="#BFC5CB", block_roof="#B3BAC1")
    fp = k.osm_footprint(OUT)
    jx, jy = k.ll(103.989747, 1.360219)
    skip = lambda x, y: (x - jx) ** 2 + (y - jy) ** 2 < 330 ** 2     # landside: Jewel forecourt
    g.add(E.gate_planes(fp, fp, skip=skip, seed=9))
    return g
