"""One Raffles Place (1986, Kenzo Tange) - the 283 m silver-grey slab of Tower 1 (OSM w325793773) with the
2012 Tower 2 (209 m, w407705559) and the low podium on Raffles Place.
"""
def build(k, item):
    g = k.osm_massing(["w171999293"], mat="#C9C3C4:1", roof="metal", podium="stone")
    g.add(k.osm_massing(["w407705559"], mat="glass_dark", roof="metal"))
    return g
