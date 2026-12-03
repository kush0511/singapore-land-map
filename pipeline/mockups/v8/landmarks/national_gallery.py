"""National Gallery Singapore - former City Hall (1929) and Supreme Court (1939), converted 2015 (studioMilou/CPG).
City Hall: flat-roofed 25 m block with the Corinthian colonnade facing the Padang. Supreme Court: hipped wings
around a rotunda with the verdigris copper dome (drum to 26 m, dome to 36 m, lantern/finial to 42 m).
Data: OSM w46595597 (City Hall), w170960936 + parts w33412703x-w33412704x (Supreme Court; heights/roof shapes
from OSM). The 2015 gold 'veil' canopy over the gap between the two buildings is estimated (z 20-23 m).
Note: catalogue year_from is 2015 (gallery opening); the buildings themselves date from 1929/1939.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702
from shapely.ops import unary_union

WALL = "#EFE6D2"


def build(k, item):
    g = k.Group()
    ch = k.osm_footprint("w46595597")
    g.add(Z.prism(ch, 3.0, mat="#E2D8C2"))
    g.add(Z.prism(ch.buffer(-0.5, join_style="mitre"), 18.0, 3.0, mat=WALL + ":3", roof=WALL))
    g.add(Z.slab(ch.buffer(0.6, join_style="mitre"), 22.5, 1.5, mat="#F4EEE0"))
    g.add(Z.prism(ch.buffer(-2.0, join_style="mitre"), 2.5, 22.5, mat=WALL, roof="#C8C3B8"))
    # Supreme Court: main outline at 20 m, wings hipped (OSM), rotunda + dome
    sc = k.osm_footprint("w170960936")
    wings = ["w334127046", "w334127048", "w334127047", "w334127044", "w334127045", "w334127040"]
    wp = [k.osm_footprint(r) for r in wings]
    body = sc.difference(unary_union(wp).buffer(0.3))
    for q in k.polys_of(body):
        if q.area > 30:
            g.add(Z.prism(q, 18.0, mat=WALL + ":2", roof="#D4CDBD"))
    for p in wp:
        g.add(Z.colonial(p, 17.0, pitch=28, max_roof=4.0, wall=WALL + ":2", roof="#A3A9AE", eave=0.5))
    rot = k.osm_footprint("w334127039").centroid
    cx, cy = rot.x, rot.y
    g.add(k.cylinder(11.0, 22.0, n=48, mat=WALL).move(cx, cy))
    g.add(k.cylinder(9.6, 4.5, 22.0, n=48, mat=WALL + ":3").move(cx, cy))
    g.add(k.dome(8.8, 9.5, z0=26.5, n=48, rings=12, mat="#86BFA6").move(cx, cy))
    g.add(k.cylinder(1.6, 3.0, 35.5, n=16, mat="#86BFA6").move(cx, cy))
    g.add(k.cone(1.8, 0.1, 3.5, 38.5, n=16, mat="#86BFA6").move(cx, cy))
    # 2015 'veil': gold perforated canopy over the gap between the buildings
    both = unary_union([ch, sc])
    gap = both.buffer(9, join_style="mitre").buffer(-9, join_style="mitre").difference(both.buffer(0.2))
    for q in k.polys_of(gap):
        if q.area > 200:
            g.add(Z.slab(q, 23.0, 0.8, mat="#D2B06A:4"))
    return g
