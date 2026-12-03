"""Asian Civilisations Museum - Empress Place Building (1867, J.F.A. McNair; extended 1875-1920) - a row of linked
white neo-Palladian blocks with red-brown hipped tile roofs on the Singapore River bend, plus the 2015 glass
Kwek Hong Png Wing on the river side.
Data: OSM outline w46595390 (15 m) and parts w460264251/2/3 (hipped, roof #8e4528). Walls are drawn cream
(the OSM wall colour #89867b is a grey that does not match photos). Roof pitch/ridge (to ~20 m) estimated.
The part of the outline not covered by the three parts is the 2015 glass wing (10 m, est.).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702
from shapely.ops import unary_union


def build(k, item):
    g = k.Group()
    parts = [k.osm_footprint(r) for r in ("w460264251", "w460264252", "w460264253")]
    for p in parts:
        g.add(Z.colonial(p, 14.0, pitch=28, max_roof=6.0, wall="#F3EBD8:2", roof="#B5603F"))
    rest = k.osm_footprint("w46595390").difference(unary_union(parts).buffer(0.5)).buffer(-0.8).buffer(0.8)
    for q in k.polys_of(rest):
        if q.area > 150:
            g.add(Z.prism(q, 9.0, mat="glass_clear", roof="#E9EEF0"))
    return g
