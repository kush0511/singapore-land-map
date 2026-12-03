"""Lau Pa Sat / Telok Ayer Market (1894, James MacRitchie; re-erected 1989) - octagonal Victorian cast-iron market:
eight radiating pitched-roof wings around a central octagon with a clock tower and spire.
Data: OSM outline w45098520 (68 m octagon) and the eight wedge roof parts w463863828-35 (9 m, white metal,
roof #906961). Hub size, clerestory and the ~25 m clock spire are estimates from photos (not mapped).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

WALL = "#F6F3EA"
ROOF = "#9AA2A8"


def build(k, item):
    g = k.Group()
    for i in range(28, 36):
        p = k.osm_footprint(f"w4638638{i}").buffer(-0.4)
        g.add(Z.colonial(p, 6.0, pitch=26, max_roof=4.0, wall=WALL + ":3", roof=ROOF, eave=0.6))
    hub = k.regular(8, 12.5, start_deg=22.5 + 121)
    g.add(Z.prism(hub, 10.0, mat=WALL + ":3", roof=ROOF))
    g.add(Z.hip_roof(hub.buffer(0.6, join_style="mitre"), 10.05, 30, 3.0, mat=ROOF))
    tw = k.regular(8, 3.4, start_deg=22.5)
    g.add(Z.prism(tw, 7.0, 12.0, mat=WALL, roof=WALL))
    g.add(Z.prism(k.regular(8, 3.0, start_deg=22.5), 2.5, 19.0, mat="#E9E2D0:3", roof=WALL))
    g.add(Z.pyramid(k.regular(8, 3.4, start_deg=22.5), 21.5, 3.5, mat=ROOF))
    return g
