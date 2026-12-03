"""Buddha Tooth Relic Temple and Museum (2007, Tang-dynasty mandala style) - big red-and-gold temple in Chinatown
with stacked grey-tiled roofs with upturned eaves (three tiers) and a rooftop pavilion in an orchid garden.
Data: OSM outline w47298635 (30 m), main block w429674890 and rooftop pavilion w429674895. Tier heights and eave
overhangs (walls 8 / 16 / 22 m, pavilion to 30 m) are estimates from photos; roof tiles lightened so they ink.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

RED = "#C24A3E"
TILE = "#7F878E"


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w47298635")
    main = k.osm_footprint("w429674890")
    g.add(Z.prism(fp, 6.0, mat=RED + ":3", roof=TILE))
    g.add(Z.hip_roof(fp.buffer(2.0, join_style="mitre"), 6.0, pitch=28, max_h=2.0, mat=TILE))
    b1 = main.buffer(-1.0, join_style="mitre")
    g.add(Z.prism(b1, 9.0, 6.0, mat=RED + ":3", roof=TILE))
    g.add(Z.hip_roof(b1.buffer(2.5, join_style="mitre"), 15.0, pitch=28, max_h=2.2, mat=TILE))
    b2 = main.buffer(-4.5, join_style="mitre")
    g.add(Z.prism(b2, 6.5, 15.0, mat=RED, roof=TILE))
    g.add(Z.hip_roof(b2.buffer(2.5, join_style="mitre"), 21.5, pitch=30, max_h=3.0, mat=TILE))
    pav = k.osm_footprint("w429674895")
    g.add(Z.prism(pav, 4.0, 22.5, mat="#D9B254", roof=TILE))
    g.add(Z.hip_roof(pav.buffer(1.5, join_style="mitre"), 26.5, pitch=35, max_h=3.5, mat=TILE))
    return g
