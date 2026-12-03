"""Parkview Square (2002, James Adams Design / DP Architects) - the 'Gotham building': a dark brown granite and
bronze Art Deco slab with strong vertical piers, a stepped gold-lit crown with statues, low granite wings and a
statue plaza, alone among glass towers on Beach Road.  Data: OSM parts of w560274700 - base w560274699 (lv 0-6,
#585658), setback w560274698 (lv 6-8), wings w560274696/7, lobby w560274694, shaft w560274695 (lv 8-24, #766a5a).
OSM has no metre heights: 144 m to roof (Wikipedia, 24 storeys of ~6 m); base 36 m, setbacks 48 m, crown tiers
130-144 m estimated. Granite colours lightened ~20 % so they keep their ink.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

BASE = "#7A746E"
SHAFT = "#93857A"
GOLD = "#CDAA5E"


def build(k, item):
    g = k.Group()
    for ref, z0, z1, m in (("w560274694", 0, 6, BASE), ("w560274699", 0, 36, BASE), ("w560274698", 36, 48, BASE),
                           ("w560274696", 0, 48, BASE), ("w560274697", 0, 48, BASE)):
        try:
            g.add(Z.prism(k.osm_footprint(ref), z1 - z0, z0, mat=m + ":3", roof="#8B857E"))
        except KeyError:
            pass
    sh = k.osm_footprint("w560274695")
    g.add(Z.prism(sh, 82.0, 48.0, mat=SHAFT + ":3", roof="#8B857E"))
    z = 130.0
    for h, d in ((5.0, 2.0), (5.0, 4.5), (4.0, 7.5)):
        g.add(Z.prism(sh.buffer(-d, join_style="mitre"), h, z, mat=GOLD + ":3", roof=GOLD))
        z += h
    return g
