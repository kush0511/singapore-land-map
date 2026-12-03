"""Pulau Tekong south reclamation (announced; 2030s-2050s est.) - flat new land on Tekong's south side, of which
~500 ha is earmarked for civilian use (with an undersea-tunnel study). No buildings planned; renders as a white
model platform with a revetted edge.

Data: brief est. outline - a 3500 x 1450 m rounded rectangle at 80 deg centred on the anchor (north part of the
URA MP2025 sea reserve south of Tekong); platform +4 m. Location of the civilian share within it is not published.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=104.058, lat=1.385, bearing=0)
LM_XY = {"island": 1.0}
CLEAR = False


def build(k, item):
    p = E.opoly(3500, 1450, 0, 0, 80).buffer(-400).buffer(400)
    return k.Group(k.prism(p, 1.5, mat="white", roof="white"), k.prism(p.buffer(-30), 2.5, 1.5, "white", "white"))
