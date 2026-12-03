"""Raffles' Landing Site (1972) - white polymarble cast of Woolner's 1887 Raffles statue (standing, arms folded)
on a grey stone plinth on the north bank of the Singapore River opposite Boat Quay.
Data: brief anchor (OSM n4601396854); ~2.5 m figure on ~2.5 m plinth (estimates). SCALE close 3: a 5 m icon
would vanish. This spec also stops the OSM fallback from drawing the whole Asian Civilisations Museum here.
"""
ANCHOR = dict(lon=103.8507866, lat=1.2877192, bearing=0)
SCALE = {"close": 3.0}
CLEAR = False


def build(k, item):
    g = k.Group()
    g.add(k.box(3.2, 3.2, 0.6, mat="#CFC8BA"))
    g.add(k.box(2.0, 2.0, 2.0, z0=0.6, mat="#B9B3A8"))
    g.add(k.cylinder(0.55, 1.3, 2.6, n=16, mat="merlion"))              # coat / legs
    g.add(k.cone(0.62, 0.42, 0.8, 3.9, n=16, mat="merlion"))            # torso, folded arms
    g.add(k.sphere(0.26, 0, 0, 4.95, n=16, mat="merlion"))
    return g
