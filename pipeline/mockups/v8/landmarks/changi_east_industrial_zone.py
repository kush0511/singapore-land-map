"""Changi East Industrial Zone (planned, ready mid-2030s) - the airfreight/MRO district in the Changi East
midfield: very large flat-roofed cargo terminals and logistics sheds, wide-span MRO hangars and a freighter apron,
all on the 23 deg runway grid. Neutral white massing (nothing designed).

Data: site OSM way/1569853327 (landuse=construction, 187 ha; CEIZ location inferred). Parts from the brief (all
est.): 2 cargo terminals 400 x 150 m x 30 m, 3 logistics sheds 250 x 120 m x 25 m, 2 MRO hangars 120 x 100 m x 38 m.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=104.005998, lat=1.358769, bearing=0)
LM_XY = {"island": 1.0}
CLEAR = False


def build(k, item):
    g = k.Group()
    for L, W, h, cx, cy in ((400, 150, 30, -300, -250), (400, 150, 30, -100, 200), (250, 120, 25, 180, 300),
                            (250, 120, 25, 330, 420), (250, 120, 25, 30, 470), (120, 100, 38, 400, -350),
                            (120, 100, 38, 520, -240)):
        g.add(E.obox(L, W, h, cx, cy, 23.0, mat="white", roof="white"))
    return g
