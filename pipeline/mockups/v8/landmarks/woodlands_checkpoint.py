"""Woodlands Checkpoint (1999) - Singapore's land border crossing at the Causeway: two large boxy blocks, long
vehicle-clearance canopies and the KTM train checkpoint (since 2011).

Data: OSM w450538612 main building (132 x 125 m), w450538616 Block B (183 x 81 m), w450538607 (189 x 73 m),
w450538618 clearance canopy roof (216 x 96 m, building=roof), w450538617 Woodlands Train Checkpoint (246 x 41 m).
No heights are tagged: main building ~25 m (5 storeys), blocks ~18-20 m, canopy roof at ~12 m and the train
checkpoint ~12 m are estimates from the brief / photos.
"""
ANCHOR = dict(lon=103.76857, lat=1.445906, bearing=0)
CLEAR = ["w450538612", "w450538616", "w450538607", "w450538618", "w450538617"]


def build(k, item):
    g = k.Group()
    g.add(k.prism(k.osm_footprint("w450538612"), 25.0, mat="#E4E6E6:1", roof="#B4BCC6"))
    g.add(k.prism(k.osm_footprint("w450538616"), 20.0, mat="#E8E8E4:1", roof="#B4BCC6"))
    g.add(k.prism(k.osm_footprint("w450538607"), 18.0, mat="#E8E8E4:1", roof="#B4BCC6"))
    can = k.osm_footprint("w450538618")
    g.add(k.slab(can, 12.0, t=1.5, mat="#F2F3F1"))                                    # clearance canopy
    for p in [can.buffer(-8).exterior.interpolate(t, normalized=True) for t in k.np.linspace(0, 1, 13)[:-1]]:
        g.add(k.box(1.2, 1.2, 10.5, cx=p.x, cy=p.y, mat="wire"))
    g.add(k.prism(k.osm_footprint("w450538617"), 12.0, mat="#E1E3E0:1", roof="#AEB4BA"))
    return g
