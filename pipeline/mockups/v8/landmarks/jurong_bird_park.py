"""Jurong Bird Park (3 Jan 1971 - 3 Jan 2023) - hillside park on the western slope of Jurong Hill, recognisable
by its huge walk-in mesh aviaries slung from tall masts (birds moved to Bird Paradise, Mandai, in 2023).

Data: aviary outlines from OSM - Waterfall Aviary way/442433259 (146 x 119 m, over the 30 m man-made
waterfall), Lory Loft way/442433254 (69 x 56 m), Wings of Asia way/442433261 (61 x 45 m).
Estimated: net heights (Waterfall Aviary 35 m, the others 20 / 18 m) drawn as soft tents over each outline
with a diamond-mesh pattern, plus the support masts (wire, so no ink) poking ~5 m above each net, and a
rock-coloured waterfall cliff inside the Waterfall Aviary.
Visible 1971-2023 only (catalogue year_to).
"""
import math

ANCHOR = dict(lon=103.706134, lat=1.31917, bearing=0)
NET = "#C6CFC9:4"
AVIARIES = [("w442433259", 35.0, 6), ("w442433254", 20.0, 3), ("w442433261", 18.0, 3)]


def build(k, item):
    g = k.Group()
    for ref, h, masts in AVIARIES:
        fp = k.osm_footprint(ref).buffer(0)
        g.add(k.shell_over(fp, h, n=64, rings=12, a=1.6, b=0.9, mat=NET))
        c = fp.centroid
        rr = math.sqrt(fp.area / math.pi) * 0.45
        pts = [(c.x, c.y)] + [(c.x + rr * math.cos(2 * math.pi * i / (masts - 1)),
                                 c.y + rr * math.sin(2 * math.pi * i / (masts - 1))) for i in range(masts - 1)]
        for x, y in pts:
            top = float(k.shell_z(fp, h, k.np.array([[x, y]]), None, 1.6, 0.9, 0.0)[0]) + 5.0
            g.add(k.cylinder(0.9, top, n=8, mat="wire_dark").move(x, y, 0))
    # the Waterfall Aviary's rock cliff and falls (30 m published) at the high end of the aviary
    wf = k.osm_footprint("w442433259")
    c = wf.centroid
    g.add(k.box(30.0, 14.0, 20.0, cx=c.x + 20.0, cy=c.y + 25.0, mat="#B9A58C", roof="#8FBF6E"))
    g.add(k.box(8.0, 2.0, 19.0, cx=c.x + 20.0, cy=c.y + 17.5, mat="#CFE8F2"))
    return g
