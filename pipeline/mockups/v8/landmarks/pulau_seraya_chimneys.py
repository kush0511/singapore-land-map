"""Pulau Seraya Power Station chimneys (YTL PowerSeraya, units from 1987-1992) - three identical 182 m stacks in
a row at the north-east tip of Jurong Island, the western skyline marker seen from the whole south coast.

Data: OSM chimney ways 537648922 / 537648923 / 537648924 (20 m diameter, height=182, positions used as is);
the three power-block halls beside them, ways 537648862 / 537648863 / 537648864 (~160 x 115 m, on the
station's 134-degree grid), are included so the row reads as a power station and survives the island view.
Estimated: hall height 40 m, chimney top diameter 11 m, red/white aviation bands on the top ~20 %.
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_west as W  # noqa: E402

ANCHOR = dict(lon=103.726917, lat=1.278989, bearing=0)
STACKS = ["w537648922", "w537648923", "w537648924"]
HALLS = ["w537648862", "w537648863", "w537648864"]


def build(k, item):
    g = k.Group()
    for ref in HALLS:
        g.add(k.prism(k.osm_footprint(ref), 40.0, mat="#D8D6CF:1", roof="#A9B1B8"))
    for ref in STACKS:
        c = k.osm_footprint(ref).centroid
        g.add(W.chimney(182.0, r0=10.0, r1=5.5, x=c.x, y=c.y, mat="#D9D5CC", bands=3, band_h=6.0))
    return g
