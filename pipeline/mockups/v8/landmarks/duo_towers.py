"""DUO (2017, Buro Ole Scheeren) - twin curving towers (DUO Tower 39 storeys ~185 m, DUO Residences 49 storeys
~193 m) whose facing sides are carved by giant concave scoops, clad in a pale hexagonal honeycomb of aluminium
sunshades, on the Duo Galleria podium beside Parkview Square.  Data: OSM building:parts of w560240330 and
w427064874 (stacked tiers 73/127/185 m and 76/102/193 m). The concave scoops are cylinders cut from each tier
on the side facing the other tower (radius chosen to bite ~10 m into each tower; estimate from photos).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702
import numpy as np

SKIN = "#D9DCDD:4"


def build(k, item):
    g = k.Group()
    a, b = k.osm_footprint("w560240330"), k.osm_footprint("w427064874")
    ca, cb = np.array(a.centroid.coords[0]), np.array(b.centroid.coords[0])
    mid = (ca + cb) / 2
    for ref, other in (("w560240330", b), ("w427064874", a)):
        fp = k.osm_footprint(ref)
        R = fp.distance(k.Point(*mid)) + 10.0
        cut = k.circle(R, n=96, cx=mid[0], cy=mid[1])
        for p in k.osm_parts(ref):
            if p["kind"] != "part" or not p["h"]:
                continue
            poly = p["poly"].difference(cut) if p["h"] > 40 else p["poly"]
            for q in k.polys_of(poly):
                if q.area > 30:
                    g.add(Z.prism(q, p["h"] - p["min_h"], p["min_h"], mat=SKIN if p["h"] > 40 else "glass",
                                  roof="#C9CED1"))
    return g
