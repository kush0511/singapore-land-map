"""Pulau Tekong polder (2016-2025) - Singapore's first polder: ~800 ha of land on Tekong's north-west coast held
below sea level behind a ~10 km ring dyke, kept dry by drainage canals, a retention pond and pumping stations.
The polder floor is drawn by the renderer as ground (and its pond as inland water); this spec adds the dyke,
which is what makes it read as a polder.

Data: polder outline from mockups/design-kit/future_shapes.geojson (TK_POLDER, 796 ha traced). The dyke is drawn
as a 45 m-wide embankment along the seaward outline, crest +6.5 m (published crest height is ~6 m above sea
level). Pumping stations are not drawn (positions unverified).
"""
import pathlib

ANCHOR = dict(lon=104.0300, lat=1.4250, bearing=0)
LM_XY = {"island": 1.0}     # a 4.5 km ring: enlargement would bury Tekong's coast
CLEAR = False
SHAPES = pathlib.Path(__file__).resolve().parents[2] / "design-kit" / "future_shapes.geojson"


def build(k, item):
    import json
    f = [f for f in json.loads(SHAPES.read_text())["features"] if f["properties"].get("id") == "TK_POLDER"][0]
    p = k.poly_ll(f["geometry"]["coordinates"][0]).buffer(0)
    ring = p.difference(p.buffer(-45))
    return k.Group(k.prism(ring, 6.5, mat="#C4BCA8", roof="#9DB37A"))
