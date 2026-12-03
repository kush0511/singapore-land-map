"""Fort Canning Park - Fort Gate (1859-61) and Fort Canning Centre (1926 barracks) on the wooded hill. The park
itself is drawn by the ground; this spec adds the white crenellated fort gate (OSM w688185418, 13 x 6 m, ~7 m)
and the long beige barracks with a red-tile hipped roof (OSM w172368090, 2 storeys, eaves 9 m + roof, est.).
The gate alone is enlarged 2.5x about its own centre (icon exaggeration, AUTHORING 6.3) - at true size it is a
single pixel; the barracks stay at true scale. CLEAR only the barracks/gate outlines.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

CLEAR = True


def build(k, item):
    g = k.Group()
    gate = k.osm_footprint("w688185418")
    c = gate.centroid
    gt = k.Group()
    gt.add(Z.prism(gate, 5.5, mat="#F4F1E8", roof="#E4DFD2"))
    mr = k.np.asarray(gate.minimum_rotated_rectangle.exterior.coords)[:4]
    for i in range(4):                                         # corner merlons of the crenellated parapet
        x, y = c.x + (mr[i][0] - c.x) * 0.8, c.y + (mr[i][1] - c.y) * 0.8
        gt.add(k.box(1.6, 1.6, 1.5, x, y, 5.5, mat="#F4F1E8"))
    gt.scale(2.5, 2.5, 2.5, origin=(c.x, c.y, 0.0))
    g.add(gt)
    g.add(Z.colonial(k.osm_footprint("w172368090"), 9.0, pitch=28, max_roof=3.5, wall="#EEDFC0:2", roof="#B8603F"))
    return g
