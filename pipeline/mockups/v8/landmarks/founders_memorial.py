"""Founders' Memorial (Kengo Kuma & Associates with K2LD; under construction, opens end-2028) - a garden landform
in Bay East Garden facing the city across Marina Channel: long grass 'memorial slopes' rising out of the ground
as walkable ramps over two two-storey gallery buildings, a sunken garden amphitheatre between them, and the
Founders' Path spine with thin canopies.  Data: project brief only (site = URA MP2025 civic parcel, long axis
170 deg; slope 160 x 60 m to ~15 m at (-10, 40), cafe building 70 x 40 m to ~10 m at (0, -90), amphitheatre
d 40 m at (-5, -30), 300 m path canopy); all dimensions and the ramp direction are estimates (low confidence).
Renders as a white model until open.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702


def build(k, item):
    g = k.Group()
    # main memorial slope: rises from the garden (south) to the skyline viewing end (north)
    g.add(Z.wedge(60.0, 160.0, 0.5, 15.0, mat="concrete", top="grass").turn(170).move(-10.0, 40.0))
    g.add(Z.wedge(40.0, 70.0, 0.5, 10.0, mat="concrete", top="grass").turn(-10).move(0.0, -90.0))
    amph = k.circle(20.0, n=48, cx=-5.0, cy=-30.0)
    for i, r in enumerate((20.0, 15.0, 10.0)):
        g.add(Z.prism(k.circle(r, n=48, cx=-5.0, cy=-30.0), 0.4, -0.4 * (i + 1) - 0.1, mat="deck"))
    path = Z.obb(0.0, 0.0, 300.0, 8.0, 170.0)
    g.add(Z.slab(path.difference(amph), 5.0, 0.4, mat="white"))
    return g
