"""VivoCity (2006, Toyo Ito) - Singapore's largest mall on the HarbourFront waterfront facing Sentosa: a huge low
white-and-silver block whose long sea frontage undulates under a white wave canopy, with a rooftop Sky Park of
shallow wading pools; the Sentosa Express leaves from its upper level.

Data: outline OSM w46671408 (347 x 262 m) and its building:parts (2-7 levels, colour #dddddd). Retail floors are
tall, so OSM levels are converted at 3.2 m x 1.3 (~4.2 m/level), giving ~17 m for the 4-level waterfront range and
~29 m for the 7-level north range (brief: roof ~25 m, tip ~30 m); the mall body is at least 15 m (basement + 3
retail floors), since several large parts are tagged only 1-2 levels.
Estimated: canopy depth (6 m) and height (~13 m) along the sea frontage, its wave amplitude, the rooftop pools.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_south as Z  # noqa: E401,E702
import numpy as np

ANCHOR = dict(lon=103.822296, lat=1.264317, bearing=0)
OUTLINE = "w46671408"


def build(k, item):
    g = k.Group()
    g.add(Z.massing(k, [OUTLINE], mat="#ECEFF1:1", roof="#D9DEE2", default_h=12.0, hscale=1.3, h_floor=15.0))
    fp = Z.poly_xy(k.osm_footprint(OUTLINE))
    c = fp.centroid
    # wave canopy along the sea frontage (south / south-east side of the outline)
    south = k.Polygon([(-400, c.y - 30), (400, c.y - 30), (400, -400), (-400, -400)])
    band = fp.buffer(6.0, join_style="round").difference(fp.buffer(-2.0)).intersection(south)
    for p in k.polys_of(band):
        if p.area < 50:
            continue
        s = k.slab(p, 13.0, 1.2, mat="white", top="white")
        s.warp(lambda V: np.c_[V[:, :2], V[:, 2] + 2.2 * np.sin(V[:, 0] / 18.0)])
        g.add(s)
    # rooftop Sky Park: shallow wading pools on the waterfront roof (part w469423362, 2 levels x 4.2 m)
    zr = 15.0
    for dx, dy, w, d in ((-70, -45, 46, 14), (-20, -55, 38, 12), (25, -50, 30, 11)):
        g.add(k.slab(k.rect(w, d, dx, dy), zr + 0.35, 0.4, mat="pool", top="pool"))
        g.add(k.slab(k.rect(w + 4, 3, dx, dy + d / 2 + 4), zr + 4.0, 0.4, mat="white", top="white"))
    return g
