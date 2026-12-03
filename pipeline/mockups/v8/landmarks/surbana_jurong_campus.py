"""Surbana Jurong Campus (Jurong Innovation District, Safdie Architects, completed 2024) - a N-S chain of
stepped office pavilions of 5, 7 and 10 storeys strung along a covered central pedestrian spine, with open
courtyards, roof gardens and a saw-tooth west elevation.

Data: OSM way/1228269608 site centroid (320 x 133 m site; way not in the local OSM extract) for position; built envelope ~222 x 112 m from the catalogue brief.
Estimated: five 40 m bays along the spine; pavilions 22 / 30 / 45 m (5 / 7 / 10 storeys at ~4.4 m), the
tallest at the north end; west blocks staggered 6 m in and out; south-east bay left open as the courtyard;
6 m spine canopy 18 m wide; planted roofs. Block arrangement is a reading of published renders, not surveyed.
"""
ANCHOR = dict(lon=103.691781, lat=1.352782, bearing=0)
WALL = "#ECE8E0:1"
GREEN = "#9CC58A"
# (bay index from south, west height, east height or None for an open courtyard)
BAYS = [(0, 22.0, None), (1, 30.0, 22.0), (2, 30.0, 30.0), (3, 45.0, 30.0), (4, 45.0, 45.0)]


def build(k, item):
    ox, oy = 7.0, 8.0                    # anchor = OSM site centroid; envelope offset from the brief
    g = k.Group()
    bay = 40.0
    y_s = oy - 2.5 * bay
    for i, hw, he in BAYS:
        ya = y_s + i * bay + 2.0
        stagger = 6.0 if i % 2 else 0.0
        g.add(k.box(36.0, bay - 4.0, hw, cx=ox - 9.0 - 18.0 - stagger, cy=ya + (bay - 4.0) / 2, mat=WALL,
                    roof=GREEN))
        if he:
            g.add(k.box(36.0, bay - 4.0, he, cx=ox + 9.0 + 18.0, cy=ya + (bay - 4.0) / 2, mat=WALL, roof=GREEN))
        if he and he < 45.0:                 # stepped setback terrace on the lower east blocks
            g.add(k.box(18.0, bay - 10.0, 4.4, cx=ox + 9.0 + 9.0, cy=ya + (bay - 4.0) / 2, z0=he, mat=WALL,
                        roof=GREEN))
    g.add(k.box(18.0, 5 * bay, 1.0, cx=ox, cy=oy, z0=6.0, mat="#D7D2C8", roof="#D7D2C8"))   # spine canopy
    return g
