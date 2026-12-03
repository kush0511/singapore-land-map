"""Punggol Coast Mall (Mar 2025) - a compact 4-storey retail podium sitting on Punggol Coast MRT, with a 9-storey
JTC office slab on its south side and the single-storey Punggol Coast Bus Interchange to the west; bridges link
it to SIT and on toward Coney Island.

Data: OSM w1283851771 / w1283851772 (mall podium, no height: est. 4 storeys = 20 m), w1283851776 (9 levels;
office floor-to-floor ~4.6 m -> 42 m), w1456883732 bus interchange (1 level, est. 10 m clear height).
"""
ANCHOR = dict(lon=103.90899, lat=1.41517, bearing=0)


def build(k, item):
    g = k.Group()
    for ref in ("w1283851771", "w1283851772"):
        g.add(k.prism(k.osm_footprint(ref), 20.0, mat="#E8E4DA:1", roof="green_roof"))
    g.add(k.prism(k.osm_footprint("w1283851776"), 42.0, mat="#9FB4C2:3", roof="#C9CED1"))
    g.add(k.prism(k.osm_footprint("w1456883732"), 10.0, mat="#DCD8CF:0", roof="#BFC4C6"))
    return g
