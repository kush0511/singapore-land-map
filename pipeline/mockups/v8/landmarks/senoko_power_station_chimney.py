"""Senoko Power Station chimney (Stage 3, 1976-83) - the 182 m concrete stack on the north coast, the tallest
object in the north, with the nine short HRSG stacks of the later combined-cycle units.

Data: chimney = OSM node/4252678732 (height 182) at the anchor; HRSG stack positions = OSM chimney nodes
9525235890-898 (local offsets below, from the PBF); main turbine hall = OSM w503766821 (365 x 73 m).
Estimated: chimney diameters (18 m base, 10 m top, by analogy with the Pulau Seraya 182 m stacks), the red/white
aviation bands, HRSG stack height ~60 m / 6 m diameter, turbine hall ~35 m.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_west as W  # noqa: E402

ANCHOR = dict(lon=103.797459, lat=1.464725, bearing=0)   # OSM node/4252678732
HRSG = [(58, 88), (88, 106), (194, 130), (223, 148), (250, 167), (348, 248), (362, 228), (375, 209), (388, 189)]
CLEAR = ["w503766821"]


def build(k, item):
    g = k.Group()
    g.add(W.chimney(182.0, r0=9.0, r1=5.0, mat="#CFCAC0", bands=3, band_h=6.0))
    for x, y in HRSG:
        g.add(k.cylinder(3.0, 60.0, 0.0, n=24, mat="#B4BCC6").move(x, y, 0))
    g.add(k.prism(k.osm_footprint("w503766821"), 35.0, mat="#D9DCDD:1", roof="#AEB4BA"))
    return g
