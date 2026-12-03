"""Rainforest Wild ASIA (2025), Mandai - forest park with elevated boardwalks, a karst 'cavern' and a treetop
adventure tower, north of Bird Paradise.

Data: elevated boardwalk routes = OSM footways tagged bridge=boardwalk inside way/767316593 (w1364036126,
w1364036131, w1364036133, w1364036124, w1364036127, w1364036129, w1364036122, w1501287867); the arrival / exhibit
building OSM w1364036119 (72 x 30 m) and w1501287856; attraction nodes 'Wild Apex Adventure' and 'Wild Cavern
Adventure' place the tower and the cave. Estimated: boardwalk height 6 m, tower ~20 m with three platforms,
cavern mound ~10 m, building heights 8-10 m with planted roofs.
"""
ANCHOR = dict(lon=103.781816, lat=1.409651, bearing=0)   # brief: OSM centroid of way/767316593
WALKS = ["w1364036126", "w1364036131", "w1364036133", "w1364036124", "w1364036127", "w1364036129",
         "w1364036122", "w1501287867"]
CLEAR = ["w1364036119", "w1501287856"]


def build(k, item):
    g = k.Group()
    for ref in WALKS:                                   # elevated timber boardwalks through the canopy
        try:
            pts = k.osm_line(ref)[:, :2]
        except KeyError:
            continue
        g.add(k.slab(k.band(pts, 3.2), 6.0, t=0.8, mat="deck"))
        L = k.shapely.LineString(pts)
        for d in k.np.arange(0, L.length, 18.0):        # piers
            p = L.interpolate(d)
            g.add(k.cylinder(0.35, 5.4, 0.0, n=6, mat="wire_dark").move(p.x, p.y, 0))
    for ref, h in (("w1364036119", 9.0), ("w1501287856", 7.0)):
        fp = k.osm_footprint(ref)
        g.add(k.prism(fp, h, mat="#CDBB9A", roof="green_roof"))
    # Wild Apex Adventure: open treetop tower, three platforms on four legs (~20 m)
    ax, ay = -230.0, 41.0
    for sx in (-6, 6):
        for sy in (-6, 6):
            g.add(k.box(1.4, 1.4, 20.0, cx=ax + sx, cy=ay + sy, mat="#8C6E52"))
    for z in (7.0, 13.0, 19.5):
        g.add(k.slab(k.rect(15.0, 15.0, ax, ay), z, t=0.9, mat="deck"))
    g.add(k.roofed(k.rect(16.0, 16.0, ax, ay), 0.5, 4.0, "pyramidal", z0=20.0, mat="deck", roof="#9C7A52"))
    # Wild Cavern Adventure: grey limestone karst mound
    g.add(k.dome(16.0, 10.0, ry=12.0, n=48, rings=10, mat="#B9B4AA").move(55.0, -167.0, 0))
    return g
