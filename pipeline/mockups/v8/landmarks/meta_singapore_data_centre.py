"""Meta Singapore data centre (Sunview Way, Tanjong Kling; opened 2022) - one long windowless N-S slab that
stands well above the 1-5 storey factories around it, with cooling plant on the flat roof.

Data: OSM way/941784004 footprint (265 x 97 m, long axis ~10 deg); Overture lists 11 floors.
Estimated: 55 m to the main roof (11 data-hall floors at ~5 m; no published height), rooftop plant zone inset
8 m to 60 m, broken into four bays by service gaps.
"""
ANCHOR = dict(lon=103.702955, lat=1.317158, bearing=10)    # +y along the slab
WALL = "#D9DCDD:2"
PLANT = "#B7BCC0"


def build(k, item):
    fp = k.osm_footprint("w941784004")
    g = k.Group()
    g.add(k.prism(fp, 55.0, mat=WALL, roof="#C9CDD0"))
    x0, y0, x1, y1 = fp.minimum_rotated_rectangle.bounds
    top = fp.buffer(-8.0)
    L = (y1 - y0 - 16.0) / 4.0
    for i in range(4):                                       # four plant bays with 6 m service gaps
        ya = y0 + 8.0 + i * L + 3.0
        bay = top.intersection(k.shapely.box(x0, ya, x1, ya + L - 6.0))
        if not bay.is_empty:
            g.add(k.prism(bay, 5.0, 55.0, mat=PLANT, roof="#A9AFB4"))
    return g
