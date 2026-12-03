"""Haw Par Villa, Pasir Panjang (1937 Tiger Balm Gardens; theme park since 1990) - the gateway icon.

The park itself (a terraced, tree-covered hill dotted with painted statues) is drawn by the ground; this spec
adds its recognisable entrance: the ornate Chinese paifang gateway with green-and-yellow glazed tile roofs
on white columns. Data: brief anchor (OSM way/54519182 centroid) and gateway offset [110, -90] m, facing
c. 45 deg (brief); gateway size (c. 15 m wide, c. 10 m tall) estimated from photos.
SCALE: a 15 m gate is at the icon threshold (AUTHORING 6.3); modest exaggeration, nothing nearby to compare.
"""
ANCHOR = dict(lon=103.782393, lat=1.28431, bearing=0)
SCALE = {"close": 2.0}


def build(k, item):
    g = k.Group()
    gate = k.Group()
    for x in (-6.5, -2.2, 2.2, 6.5):
        gate.add(k.box(1.0, 1.0, 7.0 if abs(x) > 3 else 8.0, cx=x, mat="#F4F0E6"))
    gate.add(k.roofed(k.rect(6.0, 2.6), 0.6, 1.6, "hipped", z0=8.0, mat="#C8463A", roof="#3E9A6E"))
    for x in (-4.4, 4.4):
        gate.add(k.roofed(k.rect(4.6, 2.2, cx=x), 0.5, 1.3, "hipped", z0=7.0, mat="#C8463A", roof="#3E9A6E"))
    gate.add(k.box(14.0, 0.8, 1.0, z0=6.0, mat="#D9B33C"))          # gilded lintel
    g.add(gate.turn(45).move(110, -90, 0))
    return g
