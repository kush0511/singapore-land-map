"""Marina Bay Sands (2010, Moshe Safdie) - reference implementation.

Real data used
  * tower footprints  OSM w116801004 (Tower 1, south), w172307472 (Tower 2), w172307471 (Tower 3, north; partly mapped)
  * SkyPark outline   OSM w116800998 (339 x 58 m, long axis bearing ~25 deg, min_height 193, height 207)
  * podium            OSM building:parts inside the three podium outlines (Shoppes / casino / MICE, 16-35 m)
Form (Safdie / Arup descriptions): three 55-storey towers in a row; each tower is two slab legs - a vertical
west leg and an east leg that leans in on a curve and joins it at about level 23 - so each tower end reads as a
stiff inverted 'V'. The SkyPark 'ship' spans all three and cantilevers ~67 m past Tower 3 to the north.
"""
import numpy as np

LM_XY = {"island": 2.6}    # plan enlargement in the island view (heights stay true)
AXIS = 24.5          # bearing of the tower row / SkyPark (deg)
TOWERS = ["w116801004", "w172307472", "w172307471"]
SKYPARK = "w116800998"
PODIUM = ["w172014440", "w172014442", "w172014438"]
TOP = 194.0          # top of the hotel floors (SkyPark hull starts here)


def tower_section(k, merge_z=78.0, top=TOP):
    """cross-section in (v, z): v across the row (+ = east, towards Gardens by the Bay)"""
    west = k.Polygon([(-25.5, 0), (-7.0, 0), (-7.0, top), (-25.5, top)])
    zs = np.linspace(0, merge_z, 14)
    outer = 7.5 + 18.0 * (1 - zs / merge_z) ** 1.5          # east leg outer face curves in
    inner = outer - 15.0
    inner = np.maximum(inner, -7.0)
    pts = [(o, z) for o, z in zip(outer, zs)] + [(7.5, top), (-7.0, top)] + [(i, z) for i, z in
                                                                              zip(inner[::-1], zs[::-1])]
    east = k.Polygon(pts).buffer(0)
    return west.union(east).buffer(0)


def one_tower(k, length=58.0):
    sec = tower_section(k)
    # extrude the (v, z) section along the row: prism along local z, then stand it up
    t = k.prism(sec, length, mat="white_panel")
    t.rotate_x(90).move(0, length / 2, 0)            # section y -> z, extrusion -> -y (centred)
    return t


def build(k, item):
    g = k.Group()
    b = np.radians(AXIS)
    u = np.array([np.sin(b), np.cos(b)])            # along the row (NNE)
    v = np.array([np.cos(b), -np.sin(b)])           # across (ESE)
    cs = [np.array(k.osm_footprint(t).centroid.coords[0]) for t in TOWERS]
    # Tower 3 is only partly mapped: keep its position along the row, put it on the line of towers 1-2
    a0 = cs[0]
    across = np.mean([np.dot(c - a0, v) for c in cs[:2]])
    pos = [a0 + np.dot(c - a0, u) * u + across * v for c in cs]
    for p in pos:
        g.add(one_tower(k).turn(AXIS).move(p[0], p[1], 0))
    # SkyPark: real outline (OSM: 340 m long, 38-40 m wide over the towers, tapering to 17 m at the cantilever tip).
    # The 'ship' is a ~14 m deep box girder: a tapered keel under the towers' tops, the hull band, and the deck.
    # (round 1 drew 8 m, which read as a ribbon next to 194 m towers)
    sp = k.osm_footprint(SKYPARK)
    g.add(k.prism(sp.buffer(-6.0, join_style="mitre"), 6.0, TOP - 6.0, mat="white_panel", roof="white"))  # keel
    g.add(k.prism(sp.buffer(-1.5, join_style="mitre"), 5.0, TOP, mat="white", roof="white"))              # hull band
    g.add(k.slab(sp, TOP + 8.0, 3.0, mat="white", top="deck"))                                            # deck
    deck = TOP + 8.0
    # infinity pool along the west (bay) edge over towers 2-3, garden strip and pavilions on the east side
    pool_c = (pos[1] + pos[2]) / 2 + (-13.5) * v
    pool = k.rect(9.0, 150.0)
    pool = k.affinity.rotate(pool, -AXIS, origin=(0, 0))
    pool = k.affinity.translate(pool, *pool_c)
    g.add(k.slab(pool.intersection(sp.buffer(-1.0)), deck + 0.4, 0.5, mat="pool"))
    trees = [pos[0] + t * u + 9.0 * v for t in np.linspace(-10, 230, 16)]
    trees = [p for p in trees if sp.buffer(-3).contains(k.Point(*p))]
    g.add(k.trees(trees, r=3.2, z_base=deck))
    for t in (20.0, 120.0):
        pc = pos[0] + t * u + 6.0 * v
        g.add(k.box(14, 30, 5.0, mat="white", roof="metal").turn(AXIS).move(pc[0], pc[1], deck))
    # podium: real OSM 3D parts (Shoppes, casino, MICE), light glass with pale metal roofs
    # (the 'round'-roofed base parts are tagged 25 m; the glazed skillion 'waves' start at 16 m, so cap the base
    #  at 16 m and let the waves show)
    for ref in PODIUM:
        for r in k.osm_parts(ref):
            if r["poly"].area < 20:
                continue
            if r["roof_shape"] in (None, "flat", "round") or not r["h"]:
                g.add(k.prism(r["poly"], 16.0, mat="glass", roof="#D5DCE2"))
            else:
                g.add(k.roofed(r["poly"], max(1.0, r["h"] - r["min_h"] - 6.0), 6.0, "skillion", r["min_h"],
                               "glass_clear", "#D5DCE2"))
    return g
