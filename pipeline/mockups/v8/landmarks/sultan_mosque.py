"""Sultan Mosque / Masjid Sultan (1932, Denis Santry of Swan & Maclaren) - cream prayer hall with a crenellated
parapet and green roof, crowned by two big golden onion domes on drums (with the dark bottle-glass collars) and
little gold-domed corner turrets, angled at the head of Bussorah Street.  Data: OSM parts of w155990076: hall
w1165450369 (12 m, #dddddd), roof w1165450368 (12-16 m, #94A98C), dome drums w694102548 / w1165450377 (to 17 m),
onion domes w694102549 / w1165450378 (17-29 m, #EFC68D), turrets w116545037[5-9]/80. Onion profile and finials
(+3 m, to ~32 m) estimated from photos.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

CREAM = "#F1E7CF"
GOLD = "#E6BE6E"
ONION = [(0.0, 0.0), (0.82, 0.0), (0.96, 0.12), (1.0, 0.25), (0.9, 0.45), (0.64, 0.63), (0.33, 0.8), (0.1, 0.93),
         (0.0, 1.0)]


def onion(k, cx, cy, r, z0, h, mat=GOLD):
    return k.revolve([(a * r, z0 + b * h) for a, b in ONION], n=48, mat=mat, smooth=True).move(cx, cy)


def build(k, item):
    g = k.Group()
    hall = k.osm_footprint("w1165450369")
    g.add(Z.prism(hall, 12.0, mat=CREAM + ":3", roof="#A9BBA2"))
    roof = k.osm_footprint("w1165450368")
    g.add(Z.hip_roof(roof.buffer(-0.5), 12.0, pitch=18, max_h=4.0, mat="#94A98C"))
    for drum_ref, dome_ref in (("w694102548", "w694102549"), ("w1165450377", "w1165450378")):
        d = k.osm_footprint(drum_ref)
        c = d.centroid
        r = (d.area / 3.1416) ** 0.5
        g.add(k.cylinder(r, 5.0, 12.0, n=8, mat=CREAM, smooth=False).move(c.x, c.y))
        g.add(k.cylinder(r * 1.02, 1.2, 16.8, n=48, mat="#5B5E58").move(c.x, c.y))        # bottle-glass collar
        g.add(onion(k, c.x, c.y, r * 1.12, 17.0, 12.0))
        g.add(k.cylinder(0.12, 3.0, 29.0, n=6, mat="wire_dark").move(c.x, c.y))
    for i in (5, 6, 7, 8, 9):
        try:
            t = k.osm_footprint(f"w116545037{i}")
        except KeyError:
            continue
        c = t.centroid
        r = max(1.4, (t.area / 3.1416) ** 0.5)
        g.add(k.cylinder(r, 14.0, n=8, mat=CREAM, smooth=False).move(c.x, c.y))
        g.add(onion(k, c.x, c.y, r * 1.1, 14.0, 4.0))
    try:
        t = k.osm_footprint("w1165450380")
        c = t.centroid
        r = max(1.4, (t.area / 3.1416) ** 0.5)
        g.add(k.cylinder(r, 14.0, n=8, mat=CREAM, smooth=False).move(c.x, c.y))
        g.add(onion(k, c.x, c.y, r * 1.1, 14.0, 4.0))
    except KeyError:
        pass
    return g
