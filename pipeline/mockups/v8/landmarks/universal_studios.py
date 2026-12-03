"""Universal Studios Singapore (2010) - a ring of themed zones around a central lagoon on Resorts World Sentosa: big
flat-roofed show buildings (several with grass roofs), the pale Far Far Away castle with blue cone spires, the
Egyptian temple of Revenge of the Mummy, and the red (Human) and blue (Cylon) Battlestar Galactica duelling
coasters tangled together in Sci-Fi City - the only things, with the castle spires, that break the skyline.

Data: every building inside the OSM park boundary w95756945 (56 outlines, footprints as mapped; grass roofs from
roof:material); castle w95756955; coaster routes = OSM roller_coaster tracks (Human 746171847 [station] ... ,
Cylon 746171845 [station] ...). Lift height 42.5 m (published ride height).
Estimated: show-building heights (6-20 m from footprint size; OSM has none), the coaster height profile along
the track (lift hill, then decaying hills; OSM tracks have no z), castle tower and spire heights (brief 35-40 m),
the globe (brief offset -202 m E / +268 m N, ~7 m sphere).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_south as Z  # noqa: E401,E702
import numpy as np

ANCHOR = dict(lon=103.823027, lat=1.254222, bearing=0)     # brief: centroid of the park boundary
BOUNDARY = "w95756945"
CASTLE = "w95756955"
HUMAN = ["w746171847", "w1172943917", "w1172943916", "w1172943915", "w1172943914", "w1172943913", "w121883611",
         "w746171846"]
CYLON = ["w746171845", "w1168454997", "w1168454996", "w1168454995", "w104213399", "w1168455000", "w1168454998",
         "w746171844", "w1168454999"]
HEIGHTS = {"w116818184": 20.0, "w95756943": 20.0, "w116818166": 18.0, "w176908042": 16.0, "w176839441": 18.0,
           "w176839512": 14.0, "w176839428": 12.0, "w176839395": 14.0, "w176839403": 9.0}
SAND, SILVER, EARTH, PALE = "#E4C894", "#C9D0D8", "#BFA77E", "#ECE1CD"
THEME = {"w116818184": SAND, "w176839395": SILVER, "w95756943": SILVER, "w176839394": SILVER,
         "w176839428": EARTH, "w176908042": EARTH, "w176839401": EARTH, "w176839403": EARTH}


def coaster(k, ways, mat, phase):
    P = Z.route(k, ways, smooth=False)
    P = Z.resample(P, 4.0)
    P = k.spline(np.vstack([P, P[:1]]), n=len(P) + 1)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = d / d[-1]
    lift = 0.16
    z = np.where(s < lift, 6.0 + 36.5 * np.sin(np.pi / 2 * s / lift) ** 2,
                 6.0 + 36.5 * np.exp(-2.6 * (s - lift)) * (0.62 + 0.38 * np.cos(2 * np.pi * (4.5 * (s - lift) + phase))))
    z = np.where(s > 0.92, 6.0 + (z - 6.0) * (1 - s) / 0.08, z)
    path = np.c_[P, z]
    g = k.Group(k.sweep(path, [(-1.8, -0.8), (1.8, -0.8), (1.8, 0.0), (-1.8, 0.0)], mat=mat))
    sup = [((q[0], q[1], 0.0), (q[0], q[1], q[2] - 1.0)) for q in Z.resample(path, 14.0) if q[2] > 4.0]
    g.add(k.struts(sup, r=0.6, n=5, mat="wire"))
    return g


def castle(k, fp):
    g = k.Group()
    wall, roof = "#F3E3CF", "#4FB3C8"
    body = fp.buffer(-4.0, join_style="mitre")
    g.add(k.prism(body, 14.0, mat=wall, roof="#E3D3BE"))
    c, u, L, W = Z.long_axis(fp)
    v = np.array([-u[1], u[0]])
    for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1), (0.0, 1.05), (1.05, 0.0)):
        p = c + u * a * (L / 2 - 5) + v * b * (W / 2 - 5)
        g.add(Z.castle_turret(3.6, 19.0, 9.0, wall, roof).move(p[0], p[1], 0))
    keep = c - v * 4.0
    g.add(Z.castle_turret(6.5, 27.0, 11.5, wall, roof).move(keep[0], keep[1], 0))       # 38.5 m to the finial
    g.add(k.cylinder(0.4, 2.0, 38.5, n=8, mat="gold").move(keep[0], keep[1], 0))
    return g


def build(k, item):
    g = k.Group()
    park = Z.poly_xy(k.frame.geom_to_local(__import__("kit.osmdb", fromlist=["Named"]).Named.get().geometry(BOUNDARY)))
    rows = [r for r in k.osm_near(420, 0, 0) if park.buffer(2).contains(r["poly"].representative_point())]
    for r in rows:
        rid, poly = r["id"], r["poly"]
        if rid == CASTLE or poly.area < 20:
            continue
        if r.get("building") == "roof":
            g.add(k.slab(poly, 6.0, 0.8, mat="#E7E4DD", top="#E7E4DD"))
            continue
        a = poly.area
        h = HEIGHTS.get(rid) or (18.0 if a > 3000 else 12.0 if a > 1000 else 9.0 if a > 300 else 6.0)
        grass = str(r.get("roof_material") or "") == "grass"
        mat = THEME.get(rid, PALE)
        g.add(k.prism(poly, h, mat=mat, roof="green_roof" if grass else "#CFC7B9"))
    g.add(castle(k, k.osm_footprint(CASTLE)))
    # Mummy temple: an obelisk at the gate
    mc = np.array(k.osm_footprint("w116818184").centroid.coords[0])
    g.add(k.tower(k.rect(3.0, 3.0), 22.0, taper=0.55, mat=SAND, roof="gold").move(mc[0] + 30, mc[1] + 38, 0))
    g.add(coaster(k, HUMAN, "#D2483E", 0.0))
    g.add(coaster(k, CYLON, "#4F7FC0", 0.35))
    # the Universal globe on the RWS plaza outside the gate
    gx, gy = -202.0, 268.0
    g.add(k.cylinder(7.0, 1.5, 0, n=32, mat="#D8E6EE").move(gx, gy, 0))
    g.add(k.cylinder(0.8, 3.0, 1.5, n=12, mat="metal").move(gx, gy, 0))
    g.add(k.sphere(3.6, gx, gy, 8.0, n=28, mat="#4F8FD0"))
    g.add(k.torus(4.4, 0.35, 8.0, n=40, m=8, mat="wire_white").move(gx, gy, 0))
    return g
