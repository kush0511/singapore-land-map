"""Seletar Airport (RAF Seletar 1928/30; civil since 1971) - single-runway airfield in Seletar Aerospace Park.
Modelled: the 2018 passenger terminal (OSM w628368920, 90 x 88 m, 2 levels) with its broad overhanging white
metal roof, and the control tower (OSM w453372729 base building 86 x 68 m with the tower shaft at its centre).
The runway and aprons are drawn by the airport ground. Estimated: terminal roof ~12 m with a 6 m overhang,
control tower ~30 m with a glazed cab (no published height).
"""
ANCHOR = dict(lon=103.871474, lat=1.414565, bearing=0)   # OSM centroid of the 2018 terminal
CLEAR = ["w628368920", "w453372729"]


def build(k, item):
    g = k.Group()
    t = k.osm_footprint("w628368920")
    g.add(k.prism(t, 10.0, mat="glass", roof="white"))
    g.add(k.slab(t.buffer(6.0, join_style=2), 12.5, t=1.2, mat="#F2F2EE"))
    b = k.osm_footprint("w453372729")
    g.add(k.prism(b, 8.0, mat="#ECEAE4:1", roof="#C9CED3"))
    c = b.centroid
    g.add(k.cylinder(3.5, 24.0, 8.0, n=24, mat="white").move(c.x, c.y, 0))
    g.add(k.cone(5.5, 6.5, 4.0, 24.0, n=8, mat="glass_dark").move(c.x, c.y, 0))        # cab
    g.add(k.cylinder(6.8, 1.0, 28.0, n=8, mat="white").move(c.x, c.y, 0))
    g.add(k.cylinder(0.3, 3.0, 29.0, n=6, mat="wire").move(c.x, c.y, 0))
    return g
