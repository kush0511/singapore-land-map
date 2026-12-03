"""Long Island (planned East Coast reclamation, 2030s-2050s) - about 650 ha of new land in three long, low islands
running ~11.5 km parallel to East Coast Park, raised as a continuous coastal defence and separated from the park by
a freshwater reservoir lagoon. Renders as a white architect's model (plan status from the catalogue); the islands'
future housing is not designed, so none is drawn.

Data: the project's traced outlines in mockups/design-kit/future_shapes.geojson (LI_W 505 ha, LI_C 105 ha,
LI_E 40 ha; traced from URA's public plan). Platform +2 m with a 40 m terraced edge inset rising to +5 m (est.).
The renderer also draws these shapes as future land in post-2025 views; this model sits on top as the plan.
"""
import pathlib

ANCHOR = dict(lon=103.92917, lat=1.29822, bearing=0)
LM_XY = {"island": 1.0}     # already 11.5 km long: no plan enlargement in the island view
CLEAR = False
SHAPES = pathlib.Path(__file__).resolve().parents[2] / "design-kit" / "future_shapes.geojson"


def build(k, item):
    import json
    g = k.Group()
    feats = json.loads(SHAPES.read_text())["features"]
    for f in feats:
        if f["properties"].get("id") not in ("LI_W", "LI_C", "LI_E"):
            continue
        p = k.poly_ll(f["geometry"]["coordinates"][0]).buffer(0)
        g.add(k.prism(p, 2.0, mat="white", roof="white"))
        g.add(k.prism(p.buffer(-40), 5.0, 2.0, "white", "white"))
    return g
