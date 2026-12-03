"""Tiger Sky Tower (2004-2018; opened as Carlsberg Sky Tower) - a 110 m free-standing white column on Imbiah with a
glazed doughnut cabin for 72 people that rotated as it rose; tallest structure on Sentosa until it was dismantled.

Data: brief (height 110 m, column 2.5 m diameter); position = catalogue point at the Imbiah Lookout, ~20 m from
today's SkyHelix (OSM w176839464).
Estimated: cabin 12.5 m diameter (drawn part-way up, at 72 m), base pavilion 20 m diameter.
"""
FACING = 0.0


def build(k, item):
    g = k.Group()
    g.add(k.cylinder(10.0, 5.0, 0, n=40, mat="white", smooth=True))                 # base pavilion
    g.add(k.cylinder(1.25, 110.0, 0, n=24, mat="white"))                            # the mast
    g.add(k.cylinder(1.8, 3.0, 107.0, n=24, mat="red"))                             # beacon / branding cap
    zc = 72.0
    g.add(k.revolve([(1.6, zc - 2.6), (5.6, zc - 2.6), (6.3, zc - 1.2), (6.3, zc + 1.4), (5.4, zc + 2.6),
                     (1.6, zc + 2.6)], n=48, mat="glass_clear", crease_deg=50))        # glazed doughnut cabin
    g.add(k.cylinder(6.4, 0.6, zc - 2.9, n=48, mat="steel_dark"))                   # cabin floor ring
    return g
