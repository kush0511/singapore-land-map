"""PARKROYAL COLLECTION Pickering (2013, WOHA) - 'hotel-in-a-garden': three glass hotel wings standing on a
contoured, terraced podium (strata like eroded rock / rice terraces, planted with trees) facing Hong Lim Park,
linked by big curved planter decks and sky gardens every few floors.  Data: OSM outline w172271707, podium part
w1228460447 (26 m), wings w393410563/4/5 (89 m), link w393410561 (78.6 m), roof garden r16780065 (69.6 m).
Podium strata and sky-garden levels (every ~15 m) are estimates from photos.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702


def build(k, item):
    g = k.Group()
    pod = k.osm_footprint("w1228460447")
    z = 0.0
    for i, (h, d) in enumerate(((7.0, -2.0), (6.0, -0.5), (6.0, 0.5), (7.0, 1.5))):      # bulging strata
        layer = pod.buffer(d).buffer(-4.0).buffer(4.0)
        g.add(Z.prism(layer, h, z, mat="#D8CFC0", roof="green_roof"))
        z += h
    wings = [k.osm_footprint(r) for r in ("w393410563", "w393410564", "w393410565")]
    for w in wings:
        g.add(Z.prism(w, 89.0 - 26.0, 26.0, mat="#A9C8DA:1", roof="#C9D3D9"))
    g.add(Z.prism(k.osm_footprint("w393410561"), 78.6 - 26.0, 26.0, mat="#A9C8DA:1", roof="green_roof"))
    span = pod.buffer(-2.0)
    for zz in (41.0, 56.0, 71.0):                                 # sky-garden planter decks between the wings
        g.add(Z.slab(span.buffer(1.5), zz, 1.6, mat="#EDEAE3", top="green_roof"))
    xy = []
    for zz in (26.0, 41.0, 56.0, 71.0):
        ring = span.exterior
        for d in range(0, int(ring.length), 14):
            p = ring.interpolate(d)
            xy.append((p.x, p.y, zz))
    for zz in (26.0, 41.0, 56.0, 71.0):
        g.add(k.trees([(x, y) for x, y, z_ in xy if z_ == zz], r=2.4, z_base=zz))
    return g
