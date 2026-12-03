"""NUS University Cultural Centre, Kent Ridge (2000) - the campus performing-arts block.

A broad pale building with a glazed foyer on the plaza and two raised fly / hall volumes (the 1,700-seat
Concert Hall and the Theatre) under sloping metal roofs. Data: OSM way/54583930 (207 x 84 m, 3 levels).
Heights are estimates (brief: hall volumes c. 25-28 m, unverified); hall positions estimated from aerial
imagery (concert hall at the west end, theatre to the east).
"""
ANCHOR = dict(lon=103.772207, lat=1.301694, bearing=104.4)   # +y along the long axis (ESE)


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w54583930")
    fp = fp if fp.geom_type == "Polygon" else max(fp.geoms, key=lambda q: q.area)
    g.add(k.prism(fp, 13.0, mat="#EEEBE4:1", roof="#D6D0C4"))
    x0, y0, x1, y1 = fp.bounds
    cx = 0.5 * (x0 + x1)
    L = y1 - y0
    # concert hall (west, larger) and theatre (east): boxes with a skillion roof rising to the stage end
    for cy, w, d, h in ((y0 + 0.28 * L, 52.0, 62.0, 28.0), (y0 + 0.72 * L, 44.0, 50.0, 25.0)):
        g.add(k.roofed(k.rect(0.7 * w, 0.7 * d, cx, cy), h - 13.0 - 4.0, 4.0, "skillion", z0=13.0,
                       mat="#E4E0D8", roof="metal"))
    # glass foyer strip along the plaza (north-east) side
    g.add(k.box(8.0, 0.8 * L, 11.0, cx=x1 - 6.0, cy=0.5 * (y0 + y1), mat="glass_clear", roof="#D6D0C4"))
    return g
