"""The Arts House / Old Parliament House (1827, G.D. Coleman; Parliament 1965-1999) - white two-storey Palladian
block with hipped tile roofs and a Doric portico, beside the dark-grey 1999 Parliament House; with the Old Civil
District Court annex. Data: OSM w243427705 (74 x 38 m, 15 m) and w243427888 (annex, 15 m). Eaves 11.5 m +
hipped roof to ~16 m (brief: tip ~17 m); roof drawn terracotta (OSM roof colour #ff3333 is a generic red).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

WALL = "#F7F4EC"


def build(k, item):
    g = k.Group()
    g.add(Z.colonial(k.osm_footprint("w243427705"), 11.5, pitch=30, max_roof=4.5, wall=WALL + ":2", roof="#B8603F"))
    g.add(Z.colonial(k.osm_footprint("w243427888"), 10.0, pitch=30, max_roof=4.0, wall=WALL + ":2", roof="#B8603F"))
    return g
