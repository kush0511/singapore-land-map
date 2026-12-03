"""Oasia Hotel Downtown (2016, WOHA) - a 193 m square tower wrapped in a red/coral aluminium mesh overgrown with
creepers, opened up by tall multi-storey sky gardens punched right through it, with a roof garden.
Data: OSM w393100847 (48 x 47 m, 193 m, colour #e8907d, roof dome 12 m). The roof is an open crown frame (not a dome) to 193 m. Sky-garden levels (three ~18-24 m
voids at ~30, ~100 and ~155 m: the brief lists levels 6, 12, 21 and roof) are estimates from photos; inside each
void only the core and corner columns remain. Mesh drawn coral with the creepers as green bands.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

RED = "#D8806C"
VOIDS = [(30.0, 52.0), (98.0, 120.0), (152.0, 172.0)]


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w393100847")
    z = 0.0
    for z0, z1 in VOIDS + [(181.0, 181.0)]:
        if z0 > z:
            g.add(Z.prism(fp, z0 - z, z, mat=RED + ":2", roof="green_roof"))
            g.add(Z.prism(fp.buffer(0.3, join_style="mitre"), 2.0, z0 - 6.0, mat="#7DB66A"))   # creeper band
        if z1 > z0:
            g.add(Z.prism(fp.buffer(-15.0, join_style="mitre"), z1 - z0, z0, mat="#E9E2D6"))
            ext = k.np.asarray(fp.minimum_rotated_rectangle.exterior.coords)[:4]
            c = fp.centroid
            for x, y in ext:
                cx, cy = c.x + (x - c.x) * 0.78, c.y + (y - c.y) * 0.78
                g.add(k.box(3.0, 3.0, z1 - z0, cx, cy, z0, mat=RED))
            ring = fp.buffer(-1.5, join_style="mitre").difference(fp.buffer(-15.0, join_style="mitre"))
            g.add(k.trees([(p.x, p.y) for p in [ring.representative_point()]] +
                          [(c.x + (x - c.x) * 0.6, c.y + (y - c.y) * 0.6) for x, y in ext], r=3.0, z_base=z0))
        z = z1
    # open roof-garden crown 181-193: corner piers and a mesh ring beam around a planted terrace
    c = fp.centroid
    g.add(k.trees([(c.x + dx, c.y + dy) for dx, dy in ((-10, -10), (10, 10), (-10, 10), (10, -10), (0, 0))],
                  r=3.5, z_base=181.0))
    for x, y in k.np.asarray(fp.minimum_rotated_rectangle.exterior.coords)[:4]:
        g.add(k.box(3.0, 3.0, 9.0, c.x + (x - c.x) * 0.8, c.y + (y - c.y) * 0.8, 181.0, mat=RED))
    ring = fp.difference(fp.buffer(-2.0, join_style="mitre"))
    g.add(Z.prism(ring, 3.0, 190.0, mat=RED + ":4", roof=RED))
    return g
