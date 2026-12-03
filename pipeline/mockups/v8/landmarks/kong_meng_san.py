"""Kong Meng San Phor Kark See Monastery, Bright Hill (founded 1921; Hong Choon Memorial Hall 2004).

Singapore's largest Buddhist monastery: huge palace-style halls with double-eaved, golden-yellow glazed hip
roofs on cream/red walls, stepping up Bright Hill, plus a tiered pagoda. Data: OSM w117041966 (Venerable
Hong Choon Memorial Hall, 93 x 63 m), w117041960 (main hall), w117041969 (hall), w543576764 (temple);
pagoda position = OSM node/5652214588 ('Rocana Buddha Pagoda'). No heights are published: hall heights
follow the brief's estimates (35 / 25 / 20 m), the pagoda (9 tiers, c. 35 m) is an estimate.
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_west as W  # noqa: E402

ANCHOR = dict(lon=103.836244, lat=1.361297, bearing=0)   # brief: OSM centroid of monastery way/117041958
GOLD = "#E3B640"
HALLS = [("w117041966", 35.0), ("w117041960", 25.0), ("w117041969", 20.0), ("w543576764", 14.0)]


def _main(p):
    return p if p.geom_type == "Polygon" else max(p.geoms, key=lambda q: q.area)


def palace(k, poly, h):
    """double-eaved hall: walls to ~45 %, a skirt roof, an upper storey set in, and a top hip roof"""
    g = k.Group()
    w1 = 0.42 * h
    g.add(k.prism(poly, w1, mat="#F1E3C6", roof=GOLD))
    skirt = k.roofed(poly.buffer(1.5, join_style=2), 0.1, 0.12 * h, "hipped", z0=w1, mat=GOLD, roof=GOLD)
    g.add(skirt)
    up = _main(poly.buffer(-0.12 * min(poly.minimum_rotated_rectangle.exterior.length / 4, 60), join_style=2))
    g.add(k.roofed(up, 0.2 * h, 0.26 * h, "hipped", z0=w1 + 0.1 * h, mat="#C8463A", roof=GOLD))
    return g


def build(k, item):
    g = k.Group()
    for ref, h in HALLS:
        try:
            g.add(palace(k, _main(k.osm_footprint(ref)), h))
        except Exception:  # noqa: BLE001
            continue
    px, py = k.osm_point("n5652214588")
    g.add(W.pagoda(levels=9, base_r=7.0, top_r=4.0, h=35.0, sides=8, x=px, y=py, wall="#F4ECD8", roof=GOLD,
                   eave=2.0, podium_h=2.0))
    return g
