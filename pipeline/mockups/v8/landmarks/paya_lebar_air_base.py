"""Paya Lebar Air Base (opened 1955 as Singapore International Airport; RSAF base since 1981; to relocate to Changi
from the 2030s) - a single 3.8 km NNE-SSW runway with its parallel taxiway, the 1955 terminal building (now RSAF
use, to be conserved) at the south-west, and hangar rows by the aprons.

Data: runway OSM w23924583 (3,787 m, width 61 m) and parallel taxiway w23924585 from the local PBF extract;
terminal w543731772 (212 x 164 m, est. 12 m) with the 1955 control-tower drum (est. 22 m); hangars w453393605 /
-620 / -635 / -640 (est. 15 m barrel roofs). Other base buildings come from the generic city.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.91279, lat=1.35892, bearing=0)
LM_XY = {"island": 1.0}     # 3.8 km runway: the must-show x2.6 enlargement would overshoot into Hougang/Tampines
CLEAR = False
RWY = [(103.916209, 1.376157), (103.902819, 1.344663)]
TWY = [(103.916961, 1.374423), (103.904141, 1.344333), (103.903845, 1.343536)]
HANGARS = ["w453393605", "w453393620", "w453393635", "w453393640"]


def build(k, item):
    from shapely.geometry import LineString
    g = k.Group()
    rwy = LineString([k.ll(*c) for c in RWY]).buffer(30.5, cap_style=2)
    twy = LineString([k.ll(*c) for c in TWY]).buffer(11.5, cap_style=2)
    g.add(k.prism(rwy, 0.4, mat="#5E6368", roof="#5E6368"))
    g.add(k.prism(twy, 0.3, mat="#6E7378", roof="#6E7378"))
    a, b = k.ll(*RWY[0]), k.ll(*RWY[1])
    g.add(E.strip(a, b, 1.2, z=0.4, t=0.05, mat="wire_white"))          # centreline
    term = k.osm_footprint("w543731772")
    g.add(k.prism(term, 12.0, mat="#E8E2D2:1", roof="#BFC3C2"))
    c = term.centroid
    g.add(k.cylinder(6.0, 10.0, 12.0, n=24, mat="#E8E2D2").move(c.x, c.y, 0))     # tower drum to 22 m
    for ref in HANGARS:
        g.add(E.barrel(k.osm_footprint(ref), 10.0, 5.0, mat="#C9CCC8:3", roof="#9EA5A8", n=10))
    return g
