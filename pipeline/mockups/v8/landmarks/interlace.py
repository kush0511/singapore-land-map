"""The Interlace (2013, OMA / Ole Scheeren) - 31 six-storey apartment bars stacked in a hexagonal 'Jenga' weave.

Data: OSM relation/7441127 (site outline) and its ~87 building:part ways, which carry building:levels /
building:min_level in 6-storey bands (0-2, 2-6, 6-12, 12-18, 18-24) but no heights. The kit converts levels
at 3.2 m; here levels are re-scaled to 3.7 m/level so the 24-storey peak lands on the published 88.7 m
(Wikipedia/CTBUH). Every bar gets white walls with dark horizontal balcony bands and a green roof terrace.
Estimated: storey height; the 2-storey base is kept low and pale.
"""
ANCHOR = dict(lon=103.803123, lat=1.282583, bearing=0)   # brief: OSM centroid of relation/7441127
SITE = "r7441127"
LV = 3.7 / 3.2          # kit converts levels x 3.2 m; published 88.7 m / 24 storeys = 3.7 m


def build(k, item):
    g = k.Group()
    rows = [r for r in k.osm_parts(SITE) if r["kind"] == "part"]
    for r in rows:
        h, mh = r["h"], r["min_h"]
        if not h or h != h or r["poly"].area < 20:
            continue
        h, mh = h * LV, mh * LV
        if h - mh < 1.0:
            continue
        if h <= 9.0:        # the 2-storey podium / car-park base
            g.add(k.prism(r["poly"], h - mh, z0=mh, mat="#E9E4DA:1", roof="green_roof"))
        else:
            g.add(k.prism(r["poly"], h - mh, z0=mh, mat="#F3F0EA:1", roof="green_roof"))
    return g
