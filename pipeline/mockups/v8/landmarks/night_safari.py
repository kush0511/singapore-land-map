"""Night Safari (1994), Mandai - the world's first nocturnal zoo, in forest west of the Zoo.

The park itself is forest (drawn by the ground). Its one recognisable built element is the entrance village:
tribal-style pavilions with tall, steep, dark thatch/shingle roofs (Ulu Ulu restaurant, Village Bazaar,
ticketing) on the north edge of the park. Footprints = the OSM buildings of that cluster (w262885938, w1165406835,
w246274172, w1006761205, w246274173, w1165406834, w246274170). Roof pitch and heights are estimates from
photos (walls ~4 m, steep 50-degree roofs up to ~10 m); roofs follow each true outline (_zone_cbd.hip_roof).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_cbd as Z  # noqa: E402

ANCHOR = dict(lon=103.787902, lat=1.401911, bearing=0)   # brief: OSM centroid of way/262885924
VILLAGE = ["w262885938", "w1165406835", "w246274172", "w1006761205", "w246274173", "w1165406834", "w246274170"]
CLEAR = VILLAGE
THATCH = "#9C7A52"


def build(k, item):
    g = k.Group()
    for ref in VILLAGE:
        fp = k.osm_footprint(ref)
        g.add(k.prism(fp.buffer(-1.2), 4.0, mat="#D9C3A0"))
        g.add(Z.hip_roof(fp.buffer(0.6), 4.0, pitch=50.0, max_h=10.0 if fp.area > 1500 else 7.0, mat=THATCH))
    return g
