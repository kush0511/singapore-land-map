"""River Wonders (River Safari, 2013; renamed 2021), Mandai - river-themed park between the Zoo and Night Safari.

Recognisable built parts: the Amazon Flooded Forest hall (OSM w380599765, height 20 m tagged) - a big vaulted
dark-glazed exhibit hall - and the Giant Panda Forest (OSM w380599774 + annex w380599776) under a curved
translucent membrane roof. Footprints are OSM; roof profiles and the panda hall height (15 m, brief) are
estimates from photos. Everything else (boat-ride sheds, kiosks) is left to the generic OSM buildings.
"""
ANCHOR = dict(lon=103.791579, lat=1.402272, bearing=0)   # brief: OSM centroid of way/262885929
CLEAR = ["w380599765", "w380599774", "w380599776"]


def build(k, item):
    g = k.Group()
    amazon = k.osm_footprint("w380599765").convex_hull   # outline has a notch; the vault spans it
    g.add(k.shell_over(amazon.buffer(-0.5), 11.0, a=2.6, b=0.55, base_h=9.0, n=64, rings=12, mat="#8FB0C2:3"))
    for ref, h in (("w380599774", 15.0), ("w380599776", 12.0)):
        fp = k.osm_footprint(ref)
        g.add(k.shell_over(fp.buffer(-0.5), h - 6.0, a=2.2, b=0.6, base_h=6.0, n=56, rings=10, mat="#F2F1EA"))
    return g
