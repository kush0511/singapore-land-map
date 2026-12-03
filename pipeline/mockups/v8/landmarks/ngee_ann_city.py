"""Ngee Ann City / Takashimaya (1993, Raglan Squire & Partners) - fortress-like maroon granite podium on Orchard
Road with identical twin square towers with chamfered corners rising at either end, and a big forecourt plaza.
Data: OSM outline w46515799 and parts w539763815 (podium), w539763811 (upper podium), w539763800 / w539763808
(towers). OSM heights (podium 16 m, towers 64 m) are far below the published figures, so levels follow the brief:
7-storey podium ~35 m, towers to 128.4 m (Archify; single source). Granite lightened slightly to keep its ink.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

GRANITE = "#A9786A"


def build(k, item):
    g = k.Group()
    g.add(Z.prism(k.osm_footprint("w539763815"), 30.0, mat=GRANITE + ":1", roof="#B98F82"))
    g.add(Z.prism(k.osm_footprint("w539763811"), 6.0, 30.0, mat=GRANITE, roof="#B98F82"))
    for r in ("w539763800", "w539763808"):
        sq = k.osm_footprint(r)
        ch = sq.buffer(-5.0, join_style="mitre").buffer(5.0, join_style="bevel")     # chamfered corners
        g.add(Z.prism(ch, 92.0, 30.0, mat=GRANITE + ":1", roof="#B98F82"))
        g.add(Z.prism(ch.buffer(-3.0, join_style="mitre"), 6.4, 122.0, mat=GRANITE, roof="#8E949A"))
    return g
