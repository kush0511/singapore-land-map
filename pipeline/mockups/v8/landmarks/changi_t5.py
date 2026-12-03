"""Changi Airport Terminal 5 (under construction, opening mid-2030s; KPF / Heatherwick concept) - a >1 km terminal
in the midfield between Runways 2 and 3 on the 23 deg grid: a fan-shaped head house at the south roofed by many
overlapping curved 'roof leaves' (highest over the immigration halls), a long central spine with the APM and
retail streets, a cross pier at the north end, and a separate linear satellite pier (T5C) ~1.1 km further north.
Renders as a white architect's model (status from the catalogue).

Data: outlines OSM w683354842 (Phase 1 main terminal, mapper-traced from the concept plan) and w683354843
(satellite pier). Brief: ground transportation centre ~250 x 150 m at [-290, -839]. Estimated: piers/spine
18-20 m, head-house leaves with eaves 24-32 m rising to <= 40 m, leaf layout illustrative (not published).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.99538, lat=1.332024, bearing=0)
CLEAR = False


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w683354842").buffer(0)
    south = fp.intersection(k.Polygon([(-900, -900), (600, -900), (600, -100), (-900, -100)]))
    rest = fp.difference(south)
    for p in ([rest] if rest.geom_type == "Polygon" else list(rest.geoms)):
        if p.area > 100:
            g.add(k.prism(p, 18.0, mat="white", roof="white"))
    for p in ([south] if south.geom_type == "Polygon" else list(south.geoms)):
        if p.area > 100:
            g.add(k.prism(p, 20.0, mat="white", roof="white"))
    # head-house roof leaves (overlapping, staggered heights; tallest over the central immigration halls)
    for cx, cy, L, W, brg, ze, rise in [(-300, -360, 300, 170, 113, 24, 7), (-120, -300, 280, 190, 108, 30, 9),
                                        (-20, -470, 260, 180, 125, 27, 8), (-430, -320, 200, 130, 113, 22, 6),
                                        (40, -230, 180, 120, 23, 24, 6), (60, 60, 240, 80, 23, 20, 5),
                                        (160, 280, 240, 80, 23, 20, 5)]:
        lf = E.leaf(cx, cy, L, W, brg, ze, rise, mat="white")
        g.add(lf)
    g.add(k.prism(k.osm_footprint("w683354843"), 18.0, mat="white", roof="white"))       # satellite T5C
    g.add(E.obox(250, 150, 20.0, -290, -839, 23, mat="white"))                             # GTC + MRT
    return g
