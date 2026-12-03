"""St Andrew's Cathedral (1856-61, Ronald MacPherson) - brilliant white Early-English Gothic cathedral, cruciform,
with a square tower with corner pinnacles and a slender white octagonal spire to 63.1 m (cathedral website),
alone on a green lawn opposite the Padang.
Data: OSM parts w699194167 nave (51 x 12 m), w699194166 transept (63 x 9 m), w699194152 aisles/body,
w699194163/2 tower base. Ridge ~20 m (brief est.); OSM roof colour #241F16 lightened to slate grey so it keeps
its ink; tower top ~28 m and spire proportions estimated from photos.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

WALL = "#FAF8F2"
ROOF = "#6F7780"


def build(k, item):
    g = k.Group()
    body = k.osm_footprint("w699194152")
    g.add(Z.prism(body.buffer(-0.3), 9.0, mat=WALL + ":3", roof="#8A9098"))
    g.add(Z.roofed(k.osm_footprint("w699194167"), 13.0, 7.0, "gabled", mat=WALL + ":3", roof=ROOF))
    g.add(Z.roofed(k.osm_footprint("w699194166"), 12.5, 6.0, "gabled", mat=WALL + ":3", roof=ROOF))
    tw = k.osm_footprint("w699194163")
    c = tw.centroid
    g.add(Z.prism(tw, 28.0, mat=WALL + ":3", roof=WALL))
    ext = k.np.asarray(tw.minimum_rotated_rectangle.exterior.coords)[:4]
    for x, y in ext:                                    # corner pinnacles
        px, py = c.x + (x - c.x) * 0.9, c.y + (y - c.y) * 0.9
        g.add(k.cone(0.9, 0.1, 6.0, 28.0, n=8, mat=WALL).move(px, py))
    g.add(k.cone(4.3, 0.2, 35.1, 28.0, n=8, mat=WALL, smooth=False).move(c.x, c.y))
    return g
