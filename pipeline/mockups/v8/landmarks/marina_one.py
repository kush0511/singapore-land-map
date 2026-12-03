"""Marina One (2017, ingenhoven architects) - two 207 m office towers and two 141 m residential towers wrapped
round a terraced 'Green Heart' valley. OSM parts (w463857945/46) + residences (w463858904/05).
"""
def build(k, item):
    g = k.osm_massing(["w463857949"], mat="glass_teal", roof="green_roof", podium="glass_teal")
    g.add(k.osm_massing(["w463858904", "w463858905"], mat="white_panel", roof="green_roof"))
    # the Green Heart: planted terraces in the courtyard between the towers
    site = k.osm_footprint("w463857949").union(k.osm_footprint("w463858904")).union(
        k.osm_footprint("w463858905")).convex_hull
    heart = site.buffer(-28.0)
    if not heart.is_empty:
        g.add(k.terraces(heart, [(8.0, 0.0), (16.0, 10.0), (24.0, 20.0)], mat="concrete", deck="green_roof",
                         trees=6))
    return g
