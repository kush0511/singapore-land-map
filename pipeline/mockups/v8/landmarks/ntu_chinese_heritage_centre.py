"""Chinese Heritage Centre (1955, former Nanyang University administration building; National Monument 1998)
- a long white palace-style block under green glazed Chinese roofs, with a raised double-eave central pavilion.

Data: OSM way/49968763 outline (112 x 24 m, long axis ~50 deg, roof hipped-and-gabled, roof:colour #67a481).
Estimated (photos): wings 9 m to the eaves with 5 m roofs; central pavilion ~22 m wide, eaves at 13.6 m and
a second, smaller roof tier to ~21 m; eaves overhang 1.5 m.
"""
ANCHOR = dict(lon=103.684012, lat=1.343811, bearing=50.5)   # +y along the building's long axis
ROOF = "#67A481"
WALL = "#F2EEE4"


def build(k, item):
    fp = k.osm_footprint("w49968763")
    mrr = fp.minimum_rotated_rectangle
    x0, y0, x1, y1 = mrr.bounds            # bearing frame: long axis is +y, so bounds ~ the rotated rectangle
    w, L = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    g = k.Group()
    g.add(k.prism(fp, 9.0, mat=WALL, roof=WALL))
    for sgn in (-1, 1):                    # two wings, each with its own hipped green roof
        wl = (L - 22.0) / 2
        g.add(k.roofed(k.rect(w + 3.0, wl + 1.5, cx, cy + sgn * (11.0 + wl / 2)), 0.6, 5.0, "hipped", z0=8.8,
                       mat=ROOF, roof=ROOF))
    g.add(k.box(w + 2.0, 22.0, 5.0, cx=cx, cy=cy, z0=8.8, mat=WALL, roof=WALL))       # pavilion upper storey
    g.add(k.roofed(k.rect(w + 5.0, 25.0, cx, cy), 0.6, 2.4, "hipped", z0=13.6, mat=ROOF, roof=ROOF))
    g.add(k.box(w * 0.55, 13.0, 2.6, cx=cx, cy=cy, z0=15.6, mat=WALL, roof=WALL))     # clerestory under top tier
    g.add(k.roofed(k.rect(w * 0.55 + 3.0, 16.0, cx, cy), 0.4, 2.6, "hipped", z0=18.0, mat=ROOF, roof=ROOF))
    return g
