"""Tuaspring Desalination Plant + Tuaspring CCGT (2013; Hyflux, PUB-owned since 2019) - Singapore's largest
reverse-osmosis plant beside its own combined-cycle power block, on Tuas View.

Data: RO process hall OSM way/531911720 (191 x 162 m), Tuaspring CCGT Power Plant way/531911722 (121 x 48 m),
ancillary sheds ways 531911721 / 531911723 / 531911724 / 531911726.
Estimated (brief, not published): RO hall 15 m, CCGT block 25 m with a ~48 m HRSG stack, sheds 10-12 m.
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_west as W  # noqa: E402

ANCHOR = dict(lon=103.622495, lat=1.302395, bearing=0)
SHEDS = {"w531911721": 12.0, "w531911723": 10.0, "w531911724": 12.0, "w531911726": 10.0}


def build(k, item):
    g = k.Group()
    g.add(k.prism(k.osm_footprint("w531911720"), 15.0, mat="#E8EAE6:1", roof="#9FB8C8"))
    cc = k.osm_footprint("w531911722")
    g.add(k.prism(cc, 25.0, mat="#DCE0E2:1", roof="#B8C0C8"))
    for ref, h in SHEDS.items():
        g.add(k.prism(k.osm_footprint(ref), h, mat="#E8EAE6", roof="#C8CCCC"))
    # HRSG stack at the east end of the CCGT block (along its long axis)
    pts = k.np.asarray(cc.minimum_rotated_rectangle.exterior.coords)[:4]
    e = max(((pts[i], pts[(i + 1) % 4]) for i in range(4)), key=lambda s: k.np.hypot(*(s[1] - s[0])))
    u = (e[1] - e[0]) / k.np.hypot(*(e[1] - e[0]))
    c = k.np.array(cc.centroid.coords[0])
    end = c + u * 50.0 if (c + u * 50.0)[0] > (c - u * 50.0)[0] else c - u * 50.0
    g.add(W.chimney(48.0, r0=3.5, r1=3.0, x=end[0], y=end[1], mat="#E4E2DC", bands=2))
    return g
