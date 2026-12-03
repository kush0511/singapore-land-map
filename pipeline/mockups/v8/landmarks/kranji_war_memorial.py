"""Kranji War Memorial - the Singapore Memorial (1957, Colin St Clair Oakes) at the crest of the Kranji War
Cemetery: a flat wing-shaped roof on twelve stone columns, pierced by a tall central fin topped by a star, above
lawns with rows of white headstones.

Data: memorial footprint = OSM w851996693 (63 x 16.5 m, long axis E-W); cemetery = OSM w161976783 (3.6 ha).
Heights: central pylon ~22 m (BiblioAsia: 24 m design reduced by 8 ft); columns ~8.5 m and roof slab ~1.3 m are
estimates from photos. Headstone rows are drawn as low white strips parallel to the memorial at 7 m spacing on
the lawn below it (rows are not mapped; spacing estimated).
"""
import numpy as np

ANCHOR = dict(lon=103.758167, lat=1.418336, bearing=0)    # OSM centroid of w851996693
CLEAR = ["w851996693"]


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w851996693")
    rr = fp.minimum_rotated_rectangle
    xy = np.asarray(rr.exterior.coords)[:4]
    e = [xy[1] - xy[0], xy[2] - xy[1]]
    lng = e[0] if np.linalg.norm(e[0]) > np.linalg.norm(e[1]) else e[1]
    ang = np.degrees(np.arctan2(lng[1], lng[0]))
    c = fp.centroid
    L = 63.0
    # wing roof: slab over the outline with rounded, tapering ends
    wing = k.shapely.LineString([(-L / 2 + 8, 0), (L / 2 - 8, 0)]).buffer(8.25, quad_segs=12)
    wing = k.affinity.translate(k.affinity.rotate(wing, ang, origin=(0, 0)), c.x, c.y)
    g.add(k.slab(wing, 9.8, t=1.3, mat="white"))
    u = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
    v = np.array([-u[1], u[0]])
    for i in range(12):                                     # 12 blade columns, 6 per side of the fin
        s = (-26.0 + i * 4.7) if i < 6 else (5.0 + (i - 6) * 4.2)
        p = np.array([c.x, c.y]) + u * s
        g.add(k.box(1.2, 3.0, 8.5, mat="#F4F1E8").rotate(ang).move(p[0], p[1], 0))
    fin = k.box(3.2, 1.6, 22.0, mat="#F4F1E8").rotate(ang).move(c.x, c.y, 0)       # central pylon
    g.add(fin)
    g.add(k.prism(k.regular(5, 1.6), 0.5, mat="gold").rotate_x(90).move(c.x, c.y, 23.0))   # star on the fin
    # headstone rows on the lawn (north / downhill side), clipped to the cemetery
    try:
        cem = k.Polygon(k.osm_line("w161976783")[:, :2]).buffer(-6)
    except KeyError:
        cem = None
    side = 1.0 if (cem is not None and np.dot(np.array(cem.centroid.coords[0]) - [c.x, c.y], v) > 0) else -1.0
    for r in range(1, 18):
        off = np.array([c.x, c.y]) + v * side * (18.0 + 7.0 * r)
        row = k.shapely.LineString([off - u * 90, off + u * 90]).buffer(0.6, cap_style=2)
        if cem is not None:
            row = row.intersection(cem)
        if not row.is_empty and row.area > 5:
            g.add(k.prism(row, 0.9, mat="wire_white"))     # no ink: reads as rows of white stones
    return g
