"""Singapore Flyer (2008) - reference implementation.

165 m to the top, 150 m wheel, 28 air-conditioned capsules outside the rim, hub held from ONE side by an A-frame
of inclined columns standing on a 3-storey terminal. OSM w230082125 = the wheel's footprint (147 x 8 m, plane at
bearing ~52 deg); w51761904 = terminal building (118 x 103 m).
"""
import numpy as np

LM_XY = {"island": 1.0}    # keep the wheel true-size on the island so it does not hide MBS
PLANE = 52.0          # bearing of the wheel's plane
R, HUB = 75.0, 90.0   # wheel radius, hub height (top = 165 m)


def build(k, item):
    g = k.Group()
    term = k.osm_footprint("w51761904")
    g.add(k.prism(term, 12.0, mat="glass_teal", roof="green_roof"))
    wl = k.osm_footprint("w230082125")
    c = np.array(wl.centroid.coords[0])
    wheel = k.wheel(R, HUB, rim_r=1.4, spokes=28, cabins=28, cab=(7.0, 4.0), width=7.0, mat="white",
                    cabin_mat="glass_clear")
    # A-frame support on the north-west side of the hub (two pairs of raking columns)
    sup = k.Group()
    for side in (-1, 1):
        for off in (6.0, 14.0):
            sup.add(k.struts([((side * 34.0, off, 12.0), (0.0, 7.5, HUB))], r=1.6, n=8, mat="white"))
    sup.add(k.struts([((-34, 6, 12), (34, 6, 12)), ((-34, 14, 12), (34, 14, 12))], r=1.0, n=6, mat="white"))
    sup.add(k.cylinder(3.0, 10.0, 0, n=16, mat="white").rotate_x(90).move(0, 9.0, HUB))
    whole = k.Group(wheel, sup)
    # wheel local: plane = x/z, axle along y; turn so +x points along the plane bearing
    whole.turn(PLANE - 90.0).move(c[0], c[1], 0)
    g.add(whole)
    return g
