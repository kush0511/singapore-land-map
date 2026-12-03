"""Changi Airport Terminal 3 (2008, CPG with SOM roof) - a 1.3 km linear terminal along 23 deg; the main hall's
huge flat roof is patterned by a regular grid of ~900 skylights with 'butterfly' louvres (silver dotted grid),
glass walls all round; long straight piers to the SSW and NNE.

Data: outline OSM w173010413 (1345 x 263 m, height 30; its interior shop building:parts are ignored). Brief:
main hall ~380 x 260 m at [44, 101] m from the OSM centroid. Estimated: hall 30 m, piers 20 m; skylight rows
drawn as raised silver strips every 14 m across the hall (the grid reads as stripes at map scale).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

OUT = "w173010413"
ANCHOR = dict(lon=103.985922, lat=1.355318, bearing=0)


def build(k, item):
    g = E.terminal(k, OUT, [(380, 260, 44, 101, 23.1, 30.0)], pier_h=20.0,
                      wall="#CFE2EC:3", roof="#B9C0C7", block_roof="#9FA8B1", skylights=(14.0, 5.0, 113.1))
    fp = k.osm_footprint(OUT)
    skip = lambda x, y: x * 0.920 - y * 0.391 > 20                    # landside (east, toward T2)
    g.add(E.gate_planes(fp, fp, skip=skip, seed=9))
    return g
