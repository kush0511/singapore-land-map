"""Raffles Hotel (Main Building 1899, Swan & Maclaren; Raffles Arcade 1991) - long white three-storey colonial
range with red-brown hipped tile roofs facing Beach Road, white verandah wings around palm courts behind, and
the matching Arcade wing along North Bridge Road / Seah Street.
Data: OSM r3413910 main block (20 m), verandah/courtyard wings w2548xxxxx (14 m; untagged ones set to 14 m),
r3413596 Raffles Arcade (22 m). Roof pitch and eave heights estimated so ridges meet the tagged heights;
the porte-cochere pediment bay on the Beach Road front (centre of the SE facade) is an estimate from photos.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702
from shapely.ops import unary_union

WALL = "#F7F4EC"
ROOF = "#C06848"


def build(k, item):
    g = k.Group()
    main = k.osm_footprint("r3413910")
    g.add(Z.colonial(main, 15.0, pitch=32, max_roof=5.0, wall=WALL + ":2", roof=ROOF))
    # central pediment bay + carriage porch on the Beach Road (SE, 125 deg) front
    c = main.centroid
    fx, fy = Z.along_bearing(125.0, 22.0)
    bay = Z.obb(c.x + fx, c.y + fy, 20.0, 6.0, 35.0)
    g.add(Z.colonial(bay, 17.0, pitch=35, max_roof=4.0, wall=WALL, roof=ROOF, eave=0.3))
    px, py = Z.along_bearing(125.0, 28.0)
    g.add(Z.prism(Z.obb(c.x + px, c.y + py, 14.0, 7.0, 35.0), 5.0, mat=WALL, roof="#E8E2D4"))
    wings = [r["poly"].buffer(0.6, join_style="mitre") for r in k.osm_near(130.0)
             if r["id"].startswith("w2548") and r["kind"] != "part" and r["poly"].area > 40]
    for q in k.polys_of(unary_union(wings).buffer(-0.6, join_style="mitre")):   # merge touching verandah wings
        if q.area > 40:
            g.add(Z.colonial(q, 10.5, pitch=32, max_roof=3.5, wall=WALL + ":2", roof=ROOF, eave=0.6))
    arc = k.osm_footprint("r3413596")
    g.add(Z.colonial(arc, 17.0, pitch=30, max_roof=5.0, wall=WALL + ":2", roof=ROOF))
    return g
