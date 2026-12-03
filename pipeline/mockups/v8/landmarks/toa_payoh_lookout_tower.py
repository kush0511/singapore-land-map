"""Toa Payoh Town Park Look-Out Tower (1973, HDB) - conserved; the park is being rebuilt as part of TPID.

A slim exposed-concrete tower: a central core with an external stair and eight cantilevered viewing
platforms stacked in a staggered, rotating pattern, 25 m tall (roots.gov.sg; others 26.8-27 m).
Data: OSM node/4934224939 (position only). Platform sizes (c. 7 x 4 m) and the 45-degree stagger are
estimates from photos. SCALE: an 8 m-wide tower is far below the 15 m icon threshold (AUTHORING 6.3).
"""
ANCHOR = dict(lon=103.847597, lat=1.330765, bearing=0)   # OSM node/4934224939
SCALE = {"close": 2.0}


def build(k, item):
    g = k.Group()
    g.add(k.cylinder(1.8, 25.0, n=24, mat="#E2DED5"))
    for i in range(8):
        z = 4.0 + i * 3.0
        pl = k.box(7.5, 3.6, 0.6, cy=2.2, z0=z - 0.6, mat="#EDEAE3").rotate(i * 135.0)
        g.add(pl)
        g.add(k.box(0.15, 3.6, 1.1, cx=3.7, cy=2.2, z0=z, mat="wire_white").rotate(i * 135.0))   # parapet
    g.add(k.box(5.0, 5.0, 0.8, z0=25.0, mat="#D9D4CA"))                                       # top deck roof
    g.add(k.cylinder(4.0, 0.5, n=32, mat="#CFC9BD"))                                           # base plinth
    return g
