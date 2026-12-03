"""Former Ford Factory, Upper Bukit Timah Road (1941; British surrender 15 Feb 1942; National Monument 2006).

A long, low white Art Deco frontage (two storeys, horizontal grooves) with a stepped central entrance tower
with vertical fins. Data: OSM way/243443837 (preserved front block, 83 x 17 m). Heights are estimates from
photos (brief: wings c. 10 m, central tower c. 16 m); tower plan c. 12 x 10 m; the National Archives
repository behind it is left to the generic city.
"""
ANCHOR = dict(lon=103.768867, lat=1.352736, bearing=165)   # +y along the frontage


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w243443837")
    fp = fp if fp.geom_type == "Polygon" else max(fp.geoms, key=lambda q: q.area)
    g.add(k.prism(fp, 10.0, mat="#F4F1E8:1", roof="#DAD5C9"))
    c = fp.centroid
    mrr = fp.minimum_rotated_rectangle
    # stepped Art Deco centre: three set-back stages, front face flush with the street side
    g.add(k.box(14.0, 12.0, 13.0, cx=c.x, cy=c.y, mat="#F7F5EE", roof="#E2DDD2"))
    g.add(k.box(10.0, 9.0, 15.0, cx=c.x, cy=c.y, mat="#F7F5EE", roof="#E2DDD2"))
    g.add(k.box(6.0, 6.0, 16.5, cx=c.x, cy=c.y, mat="#F7F5EE", roof="#E2DDD2"))
    for dy in (-2.0, 0.0, 2.0):     # vertical fins on the tower front (west face, on Upper Bukit Timah Rd)
        g.add(k.box(1.0, 0.6, 15.5, cx=c.x + 7.2, cy=c.y + dy, mat="white"))
    g.add(k.cylinder(0.15, 8.0, z0=16.5, n=6, mat="wire_white").move(c.x, c.y, 0))   # flagpole
    return g
