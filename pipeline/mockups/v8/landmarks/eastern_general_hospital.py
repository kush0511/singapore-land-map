"""Eastern General Hospital campus (EGH + Eastern Community Hospital; under construction, opening ~2029) - a broad
nine-storey 'groundscraper' filling a 480 x 200 m site on Bedok North Road: a clinical podium over most of the
site with three ward bars on top, a flat roofline at ~45 m, no towers. Renders as a white model until it opens.

Data: brief massing (no design drawings mapped): podium est. 400 x 115 m along 108 deg, 22 m; ward bars est.
130/130/100 x 28 m at the brief offsets, 22-45 m. Site = OSM landuse=construction w591108378 (not in the
buildings table). Positions/heights estimated (published 'nine-storey', ~250,000 m2).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.916216, lat=1.336385, bearing=0)
BRG = 108.0


def build(k, item):
    g = k.Group()
    pod = E.opoly(400, 115, 0, 0, BRG).buffer(18, join_style="round").buffer(-18)
    g.add(k.prism(pod, 22.0, mat="white", roof="white"))
    for L, cx, cy in ((130, -120, 20), (130, 20, -20), (100, 150, 15)):
        g.add(E.obox(L, 28, 23.0, cx, cy, BRG, z0=22.0, mat="white", roof="white"))
    g.add(k.slab(pod.buffer(-6), 22.6, 0.6, mat="white", top="green_roof"))
    return g
