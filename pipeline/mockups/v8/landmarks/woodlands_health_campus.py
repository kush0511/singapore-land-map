"""Woodlands Health Campus (2024; renamed Woodlands Hospital 2026) - integrated acute + community hospital,
specialist Medical Centre and the Ren Ci long-term-care tower, beside the SLE.

Data: OSM w1174515658 (campus building envelope 304 x 193 m), w1174515660 (main podium block, 7 levels),
w1174515661 (Medical Centre), w1174515659 (Ren Ci @ Woodlands). Brief massing: 4-6 storey podium ~22 m with
two north-south ward wings (110 x 22 m) rising to ~75 m; Medical Centre and Ren Ci ~32 m. Ward-wing positions are
the brief's estimated offsets; roofs carry gardens and PV (green / grey).
"""
ANCHOR = dict(lon=103.7946, lat=1.4248, bearing=0)
CLEAR = ["w1174515658", "w1174515660", "w1174515661", "w1174515659"]


def build(k, item):
    g = k.Group()
    env = k.osm_footprint("w1174515658")
    pod = k.osm_footprint("w1174515660")
    mc = k.osm_footprint("w1174515661")
    rc = k.osm_footprint("w1174515659")
    rest = env.difference(mc.buffer(1)).difference(rc.buffer(1)).buffer(-0.5)
    g.add(k.prism(rest, 16.0, mat="#EEEBE4:1", roof="green_roof"))                  # low podium / gardens
    g.add(k.prism(pod, 22.0, mat="#F1EFEA:1", roof="#B9C0C6"))                       # main podium, PV roof
    for x in (0.0, 60.0):                                                              # ward wings (N-S)
        g.add(k.box(22.0, 110.0, 53.0, cx=x, cy=-10.0, z0=22.0, mat="#F4F2EC:2", roof="#C9CED3"))
    g.add(k.prism(mc, 32.0, mat="#E8ECEE:1", roof="green_roof"))
    g.add(k.prism(rc, 32.0, mat="#F1EBDD:1", roof="green_roof"))
    return g
