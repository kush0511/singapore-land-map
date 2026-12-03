"""Upper Seletar Reservoir 'rocket' lookout tower (1969, PWD) - a small white space-age tower: splayed fins at
the base, slender shaft with an external stair, an encircling gallery and a pointed nose.

Data: footprint/anchor = OSM w263020418 (8.6 x 8.5 m); height 18 m (60 ft, Docomomo SG / NParks). Fin count,
shaft and gallery diameters are estimates from photos. SCALE close 2.5: an 18 m icon would otherwise vanish at
~2 m/px (allowed for small icons, AUTHORING 6.3); the island view uses the default plan enlargement.
"""
ANCHOR = dict(lon=103.806598, lat=1.400721, bearing=0)
SCALE = {"close": 2.5}


def build(k, item):
    g = k.Group()
    g.add(k.cone(1.9, 1.5, 14.0, 0.0, n=32, mat="white"))                          # shaft
    for a in (0, 120, 240):                                                          # base fins
        fin = k.Part([[0, -0.3, 0], [4.3, -0.3, 0], [0, -0.3, 6.0], [0, 0.3, 0], [4.3, 0.3, 0], [0, 0.3, 6.0]],
                     [[0, 1, 2], [3, 5, 4], [0, 3, 4], [0, 4, 1], [1, 4, 5], [1, 5, 2], [0, 2, 5], [0, 5, 3]], "white")
        g.add(fin.rotate(a + 90))
    g.add(k.cylinder(3.2, 0.6, 13.6, n=32, mat="white"))                             # gallery deck
    g.add(k.cylinder(2.3, 2.4, 14.2, n=32, mat="glass"))                             # viewing room
    g.add(k.cone(2.5, 0.1, 1.4, 16.6, n=32, mat="red"))                        # pointed nose
    return g
