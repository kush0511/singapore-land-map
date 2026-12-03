"""Singapore EXPO (1999; halls 7-9 and the MAX Pavilion 2005-07) - a 1.2 km row of huge exhibition halls beside
Expo MRT: six ~100 x 100 m halls (1-6) with low pyramidal metal roofs strung along a covered concourse, and four
long parallel halls (7, 8, 9, MAX Pavilion) at the north-east end set across the site axis.

Data: OSM r1337396 (halls 1-6 building with building:parts w633060846 Hall 1 ... w633062467 Hall 6) and outlines
w173028314 (Hall 7), w173028315 (Hall 8), w173028316 (Hall 9), w173028317 (MAX Pavilion). Heights are not
published (brief est. 25-30 m): halls 1-6 drawn 20 m walls + 9 m pyramid caps, the concourse 8 m, halls 7-MAX
18 m walls with 8 m barrel vaults along their length (kept 2 m apart so the four halls read separately).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.96006, lat=1.335105, bearing=0)
NE_HALLS = ["w173028314", "w173028315", "w173028316", "w173028317"]


def build(k, item):
    g = k.Group()
    site = k.osm_footprint("r1337396")
    halls = [r for r in k.osm_parts("r1337396") if r["kind"] == "part" and r["poly"].area > 5000]
    rest = site
    for r in halls:
        g.add(k.roofed(r["poly"], 20.0, 9.0, "pyramidal", mat="#ECEDEA:3", roof="#C5CBD0"))
        rest = rest.difference(r["poly"].buffer(0.5))
    for p in ([rest] if rest.geom_type == "Polygon" else list(rest.geoms)):
        if p.area > 300:
            g.add(k.prism(p, 8.0, mat="#E6E9EA:3", roof="#D2D7DB"))
    for ref in NE_HALLS:
        fp = k.osm_footprint(ref)
        g.add(E.barrel(fp.buffer(-2), 18.0, 8.0, mat="#ECEDEA:3", roof="#CBD1D6", along_long=True))
    return g
