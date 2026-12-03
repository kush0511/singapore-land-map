"""CapitaSpring (2021, BIG + Carlo Ratti) - 280 m tower of vertical louvres on a 26 m podium (OSM w694047464 /
parts w1157548671-2). Signature: the 'Green Oasis' - a four-storey planted cut through the tower at ~ levels 17-20
(about 90-110 m) - and the rooftop garden.
"""
def build(k, item):
    g = k.Group()
    tower = k.osm_footprint("w1157548672")
    podium = k.osm_footprint("w1157548671")
    g.add(k.prism(podium, 25.6, mat="glass_teal", roof="concrete"))
    g.add(k.prism(tower, 90.0 - 25.6, 25.6, mat="glass_teal", roof="green_roof"))
    core = tower.buffer(-9.0, join_style="mitre")
    g.add(k.prism(core, 22.0, 90.0, mat="green_roof"))
    g.add(k.trees([tuple(p) for p in k.ring(tower.buffer(-4.0), 10)], r=2.6, z_base=90.0))
    g.add(k.prism(tower, 280.0 - 112.0, 112.0, mat="glass_teal", roof="green_roof"))
    return g
