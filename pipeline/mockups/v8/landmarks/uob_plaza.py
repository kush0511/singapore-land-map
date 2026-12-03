"""UOB Plaza (1992/1995, Kenzo Tange) - two octagonal granite towers (226 m and 128 m tagged; One is 280 m to the
tip of its rotated-square crown) on Boat Quay. OSM parts w1075244649 / w1075244650.
"""
def build(k, item):
    g = k.osm_massing(["w335167827", "w171999282"], mat="granite", roof="#8C8079")
    t1 = k.osm_footprint("w335167827")
    # crown: two rotated tiers that take Tower 1 to 280 m
    c = t1.centroid
    g.add(k.prism(k.affinity.rotate(t1.buffer(-3.0), 45, origin=c), 30.0, 226.0, mat="granite"))
    g.add(k.prism(t1.buffer(-9.0), 24.0, 256.0, mat="granite", roof="metal"))
    return g
