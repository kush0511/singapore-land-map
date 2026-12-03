"""Botanic Gardens Bandstand (1930) - a small white octagonal gazebo on a grassy knoll ringed by rain trees.

Data: OSM node/602090012 (position only). Size and height are estimates from photos (c. 9 m across,
c. 8 m to the finial; the brief). Octagonal raised base, eight slim columns, a bell-shaped octagonal roof. The ring of rain trees is left to the scene's own tree layer.
SCALE: a 9 m pavilion is far below the 15 m icon threshold (AUTHORING 6.3); it stands alone in parkland.
"""
ANCHOR = dict(lon=103.816354, lat=1.310387, bearing=0)   # OSM node/602090012
SCALE = {"close": 3.0}


def build(k, item):
    g = k.Group()
    g.add(k.prism(k.regular(8, 5.2, start_deg=22.5), 0.9, mat="#E9E5DC"))
    for i in range(8):
        a = k.math.radians(22.5 + 45 * i)
        g.add(k.cylinder(0.25, 3.6, z0=0.9, n=8, mat="white").move(4.4 * k.math.cos(a), 4.4 * k.math.sin(a), 0))
    # bell / ogee roof: octagonal revolve
    prof = [(5.3, 4.5), (5.0, 4.8), (3.6, 5.6), (2.0, 6.6), (0.7, 7.4), (0.25, 8.2)]
    g.add(k.revolve(prof, n=8, mat="white", smooth=False, start_deg=22.5))
    return g
