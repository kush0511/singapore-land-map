"""Raffles Lighthouse (1855, John Bennett / J.T. Thomson) on Pulau Satumu, Singapore's southernmost point: a slim
29 m whitewashed granite tower with a gallery and white lantern, with keeper's rooms at its foot and a jetty on the
east side of the tiny islet.

Data: brief (OSM w162288645 lighthouse, height 29, 12 x 24 m footprint incl. annexe; jetty w162288666 ~58 m on the
east side; islet long axis 13 deg). The islet itself comes from the land mask. OSM is not in the local extract
(south of lat 1.23), so parts are placed from the brief offsets.
Estimated: tower base 6.6 m / top 5.0 m diameter, lantern 4 m, annexe 12 x 8 x 4 m, jetty width 3 m.
"""
import numpy as np

ANCHOR = dict(lon=103.740788, lat=1.160051, bearing=13)    # +y along the islet's long axis
SCALE = {"close": 2.0}       # 29 m tower alone 14 km offshore (listed as an icon to exaggerate in the brief issues)
LM_XY = {"island": 3.0}      # plan-only boost on the island so the islet's tower reads as a pin


def build(k, item):
    g = k.Group()
    g.add(k.revolve([(3.3, 0), (2.5, 24.5), (0, 24.5)], n=32, mat="white"))           # tapered granite tower
    g.add(k.cylinder(3.6, 0.7, 24.5, n=32, mat="white"))                               # gallery
    g.add(k.cylinder(2.0, 3.2, 25.2, n=24, mat="glass_clear"))                         # lantern
    g.add(k.dome(2.2, 1.8, z0=28.4, n=24, rings=6, mat="#8E979F"))                    # lantern cap
    g.add(k.cylinder(0.25, 1.4, 30.0, n=8, mat="#8E979F"))
    g.add(k.roofed(k.rect(8, 12, 0, -10), 3.5, 1.5, "hipped", mat="white", roof="#B9574A"))   # keeper's rooms
    # jetty to the east (brief offset ~68 m E of the tower, ~58 m long, E-W)
    jx, jy = 68 * np.cos(np.radians(13)) - 7 * np.sin(np.radians(13)), 68 * np.sin(np.radians(13)) + 7 * np.cos(np.radians(13))
    jetty = k.slab(k.rect(58, 3), 2.0, 0.8, mat="concrete", top="deck").rotate(13).move(jx - 20, jy - 2, 0)
    g.add(jetty)
    return g
