"""Mandai Rainforest Resort by Banyan Tree (2025, WOW Architects) - a low, branching, green-roofed hotel whose
guest wings meander through the forest, lifted on columns so wildlife can pass beneath.

Data: footprint = OSM w1368694109 (301 x 106 m branching outline, 1.54 ha). Height from the brief: 5 storeys
raised ~3 m on columns, top ~21 m (below the ~30 m canopy). The planted roof, timber-toned walls with balcony
bands and the open undercroft are from photos. The 24 treehouse pods are not individually mapped - omitted.
"""
ANCHOR = dict(lon=103.79099, lat=1.40728, bearing=0)
OUTLINE = "w1368694109"
CLEAR = [OUTLINE, "w1394461540"]


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint(OUTLINE).buffer(0)
    core = fp.buffer(-5.0)
    if not core.is_empty:
        g.add(k.prism(core, 3.2, mat="#8E8270"))                       # shaded undercroft / cores on columns
    # 5 guest floors stepping back as planted terraces (reads as green-roofed fingers under the canopy)
    g.add(k.terraces(fp, [(13.5, 0.0), (17.5, 7.0), (21.0, 14.0)], mat="#D8C6A6:1", deck="green_roof", trees=3.0))
    return g
