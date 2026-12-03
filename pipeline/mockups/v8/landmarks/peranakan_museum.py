"""Peranakan Museum - Old Tao Nan School (1912) - small white three-storey Eclectic-Classical school with deep
verandahs, a central pediment and a terracotta hipped roof, on Armenian Street.
Data: OSM w127348526 (38 x 25 m, 20 m incl. roof); eaves 16 m (brief) + hipped roof to 20 m.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702


def build(k, item):
    return Z.colonial(k.osm_footprint("w127348526"), 16.0, pitch=32, max_roof=4.0, wall="#F7F2E4:2", roof="#B8603F")
