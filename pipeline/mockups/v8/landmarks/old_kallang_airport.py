"""Old Kallang Airport terminal (1937, Frank Dorrington Ward) - a symmetrical white Streamline-Moderne
terminal with curved wings, long bands of steel windows and, on the centre, a glazed cylindrical control
cabin. Conserved; later the People's Association HQ.

Data: outline OSM w394333149 (78 x 38.5 m, long axis ~59 deg). Estimated from photos: wings 2 storeys (9 m),
centre block 3 storeys (13 m), glazed drum ~8 m across to 19 m with a white rim/cap to 20 m.
"""
ANCHOR = dict(lon=103.873598, lat=1.307418, bearing=0)


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w394333149")
    c = fp.centroid
    g.add(k.prism(fp, 9.0, mat="#F3EEDF:1", roof="#E3DDCB"))
    core = fp.intersection(k.circle(18, 48, c.x, c.y))
    g.add(k.prism(core.buffer(-1.5), 4.0, 9.0, "#F3EEDF:1", "#E3DDCB"))
    g.add(k.cylinder(4.2, 6.0, 13.0, n=32, mat="#9CC4E4").move(c.x, c.y, 0))
    g.add(k.cylinder(5.0, 1.0, 19.0, n=32, mat="white").move(c.x, c.y, 0))
    return g
