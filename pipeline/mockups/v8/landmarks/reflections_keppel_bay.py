"""Reflections at Keppel Bay (2011, Daniel Libeskind) - six curved glass towers in three pairs (one tall, one short)
on the Keppel Bay waterfront, with sky gardens bridging each pair, plus 11 low villa blocks by the water.

Data: tower footprints OSM w764621913 / w825346209 / w825346207 (tall) and w825346211 / w764621914 / w764621915
(short); sky-bridge parts w825346191-199 (L7 / L14 / L21 between each pair); villa blocks = OSM buildings coloured
#CCD5E0 near the site. Heights: SkyscraperCenter 174 m (tall, 40-41 storeys) and 116 m (short, 23-24 storeys);
OSM levels understate them, the catalogue 178 m is ~4 m high (brief).
Estimated: the bend (top drifts ~7 m / ~4 m sideways towards the partner tower) and the sliced roof drop
(14 m / 9 m along each slab) - read from photos, not published.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_south as Z  # noqa: E401,E702

ANCHOR = dict(lon=103.810441, lat=1.266913, bearing=0)     # brief: mean of the six tower centroids
PAIRS = [("w764621913", "w825346211"), ("w825346209", "w764621914"), ("w825346207", "w764621915")]
BRIDGE_PARTS = ["w825346191", "w825346192", "w825346193", "w825346194", "w825346195", "w825346196",
                "w825346197", "w825346198", "w825346199"]
TALL, SHORT = 174.0, 116.0
GLASS = "#6F8FA8:1"          # OSM colour #474C50 (dark grey glass) lightened ~35 % so it keeps its ink


def build(k, item):
    np = k.np
    g = k.Group()
    for tall, short in PAIRS:
        fps = {r: k.osm_footprint(r) for r in (tall, short)}
        cs = {r: np.array(fps[r].centroid.coords[0]) for r in fps}
        for ref, h, lean, drop in ((tall, TALL, 7.0, 14.0), (short, SHORT, 4.0, 9.0)):
            other = short if ref == tall else tall
            c, u, L, W = Z.long_axis(fps[ref])
            v = np.array([-u[1], u[0]])
            to = cs[other] - cs[ref]
            side = v if to @ v > 0 else -v          # bend towards the partner
            hi = u if to @ u > 0 else -u            # roof is highest at the end nearest the partner
            g.add(Z.bent_slab(fps[ref], h, lean=tuple(side * lean), drop=drop, drop_dir=tuple(-hi), steps=14,
                              mat=GLASS, roof="#8FA3B3"))
    # sky gardens bridging each pair (three decks per pair), green tops
    rows = k.osm_near(140, 0, 0, parts=True)
    for r in rows:
        if r["id"] in BRIDGE_PARTS and r["h"]:
            top = r["h"] * (TALL / 127.7)            # OSM levels -> real storey height (174 m / 127.7 m tagged)
            g.add(k.prism(r["poly"].buffer(-1.0), 3.5, top - 3.5, mat="#9AA9B5", roof="green_roof"))
    # villa blocks (6-8 storeys, pale grey #CCD5E0) along the water
    for r in k.osm_near(230, 0, 0):
        col = str(r.get("colour") or "").upper()
        if col == "#CCD5E0" and r["kind"] == "building" and r["poly"].area > 300:
            h = r["h"] or 24.0
            g.add(k.prism(r["poly"], h, mat="#DCE2EA:1", roof="#9AA3AD"))
    return g
