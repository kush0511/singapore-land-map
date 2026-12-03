"""New Science Centre Singapore, Jurong Lake District (Zaha Hadid Architects + Architects 61; u/c, c. 2028).

Five interlocking rectangular boxes, each turned to its own angle, stacked and overlapping so the upper ones
appear to float over the parkland; planted roof gardens; up to 5 storeys / 40 m (ZHA project data).
Site: OSM way/973019769 (7.32 ha, corrected coordinate; brief site anchor). Box sizes, offsets, bearings and
base/top levels follow the brief's massing parts (estimates read from the published renders); support cores
under the lifted boxes are estimates. Under construction -> renders as a white architect's model automatically.
"""
ANCHOR = dict(lon=103.731239, lat=1.342238, bearing=0)   # brief: centroid of OSM way/973019769

# (name, length, width, offset east, offset north, long-axis bearing, z base, z top)
BOXES = [
    ("A east, by MRT", 110, 40, 90, -10, 125, 8, 30),
    ("B lower", 120, 45, 40, -80, 150, 0, 24),
    ("C tallest", 110, 45, 10, -20, 100, 16, 40),
    ("D north", 100, 40, -30, 40, 175, 6, 28),
    ("E south", 90, 40, 20, -150, 135, 0, 20),
]


def build(k, item):
    g = k.Group()
    for name, L, W, ox, oy, brg, z0, z1 in BOXES:
        b = k.box(W, L, z1 - z0, z0=z0, mat="#F1EEE7:1", roof="green_roof").turn(brg).move(ox, oy, 0)
        g.add(b.named(name))
        if z0 > 0:
            # two solid cores carrying the lifted box
            for t in (-0.3, 0.3):
                c = k.box(12, 14, z0, cy=t * L).turn(brg).move(ox, oy, 0)
                g.add(c.mat("#E4E0D8"))
    return g
