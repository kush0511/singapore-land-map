"""Kranji Racecourse (2000-2024), Singapore Turf Club - long white grandstand facing a huge flat racetrack.

Data: grandstand footprint = OSM w125344385 (Spectator Stand, 369 x 106 m) and the adjoining block w543958500;
the three track rings are the OSM leisure=track multipolygons r2746788 (outer turf course), r2746785 (Polytrack)
and r2746822 (inner sand training track), read from the local PBF and embedded here (local metres from the
anchor, simplified to 2.5 m). Estimated from photos (no published heights): stand base 12 m, raked seating up to
24 m, cantilevered white roof canopy at ~32 m overhanging the track side. Final race 5 Oct 2024; year_to from
the catalogue hides it afterwards.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit.mesh import triangulate  # noqa: E402

ANCHOR = dict(lon=103.7627, lat=1.422646, bearing=0)   # brief: OSM centroid of the Spectator Stand
STAND = "w125344385"
ANNEX = "w543958500"
TRACKS = {"2746788": [[[45.1, -97.8], [349.9, 402.5], [391.3, 447.5], [424.0, 467.4], [460.4, 480.3], [522.0, 484.3], [561.3, 475.3], [596.9, 457.7], [622.5, 437.2], [645.1, 411.4], [665.1, 374.2], [677.0, 315.7], [669.2, 255.9], [654.4, 219.6], [203.7, -513.6], [178.4, -497.8], [193.7, -473.3], [196.6, -475.1], [299.2, -311.0], [295.4, -308.8], [257.3, -321.9], [233.5, -325.7], [188.4, -323.4], [163.3, -317.6], [124.3, -299.6], [79.0, -257.4], [54.8, -223.5], [48.1, -201.3], [39.5, -125.6]], [[108.7, -42.9], [298.6, 271.1], [337.2, 323.2], [353.4, 338.8], [390.4, 361.5], [411.3, 369.3], [455.8, 373.3], [512.7, 360.0], [540.2, 343.9], [568.9, 314.5], [590.0, 273.2], [598.5, 229.6], [592.1, 178.8], [580.0, 149.0], [356.7, -214.8], [323.0, -257.9], [308.8, -270.1], [291.0, -282.4], [253.4, -295.6], [212.4, -299.8], [190.7, -297.4], [157.0, -286.9], [111.8, -255.8], [81.1, -211.2], [69.6, -166.3], [71.1, -127.1], [76.9, -108.6]], [[383.7, 388.7], [400.9, 408.9], [425.0, 428.2], [469.1, 446.9], [502.3, 451.0], [533.1, 447.7], [580.6, 427.8], [601.7, 410.9], [617.9, 391.6], [638.1, 346.8], [643.1, 299.4], [636.3, 263.6], [625.2, 237.8], [615.8, 279.1], [596.1, 319.1], [573.2, 348.5], [540.4, 375.3], [506.6, 390.4], [459.6, 399.2], [432.8, 398.9]]], "2746785": [[[122.5, -49.0], [311.7, 260.4], [337.6, 295.7], [365.3, 321.7], [399.7, 340.1], [435.5, 346.9], [472.2, 343.0], [499.1, 334.3], [524.9, 319.2], [549.9, 293.8], [568.2, 260.6], [575.9, 225.4], [571.8, 171.8], [556.9, 138.3], [307.7, -235.2], [256.9, -253.7], [225.3, -260.8], [197.3, -260.3], [169.9, -252.5], [143.0, -238.1], [123.8, -220.1], [106.5, -195.8], [95.2, -161.7], [94.2, -127.7], [101.5, -95.1]], [[332.9, 248.8], [367.0, 292.4], [395.1, 312.0], [436.2, 322.4], [468.0, 320.1], [511.9, 299.3], [539.5, 265.7], [552.3, 223.2], [549.6, 186.8], [533.6, 147.6], [293.8, -202.4], [275.1, -218.6], [254.0, -230.0], [222.1, -237.2], [188.3, -233.8], [156.7, -218.6], [140.3, -204.0], [127.1, -184.6], [116.6, -143.1], [123.5, -100.5], [143.3, -60.1]]], "2746822": [[[148.9, -63.9], [338.3, 245.9], [371.3, 287.8], [409.9, 310.9], [450.5, 315.8], [488.1, 305.6], [517.7, 284.5], [532.9, 263.1], [544.9, 223.3], [542.9, 188.3], [534.9, 166.0], [322.0, -155.3], [289.7, -197.5], [252.4, -223.6], [220.4, -230.7], [180.8, -223.9], [145.7, -199.0], [128.4, -168.6], [123.7, -131.0], [129.3, -102.1]], [[165.3, -73.8], [377.0, 263.4], [407.6, 286.9], [437.0, 295.1], [471.8, 290.0], [504.2, 268.5], [519.8, 242.6], [525.0, 220.5], [522.6, 191.6], [515.8, 174.2], [304.3, -144.5], [270.7, -187.2], [246.5, -203.9], [220.8, -209.7], [196.6, -207.1], [167.6, -191.9], [153.0, -172.4], [144.2, -142.1], [149.1, -106.9]]]}
TRACK_MAT = {"2746788": "#86C062", "2746785": "#C49A6C", "2746822": "#D2BC8C"}


def sloped(k, poly, zf, mat, roof=None):
    """prism whose top height is zf(x, y) per vertex (raked seating)"""
    v2, f = triangulate(poly)
    top = k.Part(np.c_[v2, [zf(x, y) for x, y in v2]], f, roof or mat)
    ext = np.asarray(poly.exterior.coords)[:-1]
    wall = k.walls(k.Polygon(ext), 0.0, np.array([zf(x, y) for x, y in ext]), mat)
    return k.Group(top, wall)


def halfplane(k, c, nrm, d0):
    """polygon of points whose distance along nrm from c is >= d0 (a big square rotated to nrm)"""
    sq = k.rect(4000, 4000, 0.0, 2000.0)                       # y >= 0
    ang = np.degrees(np.arctan2(nrm[1], nrm[0])) - 90.0
    sq = k.affinity.rotate(sq, ang, origin=(0, 0))
    return k.affinity.translate(sq, c[0] + nrm[0] * d0, c[1] + nrm[1] * d0)


def build(k, item):
    g = k.Group()
    for oid, rings in TRACKS.items():                       # flat track rings (grass / polytrack / sand)
        poly = k.Polygon(rings[0], rings[1:]).buffer(0)
        g.add(k.prism(poly, 0.35, mat=TRACK_MAT[oid]))
    fp = k.osm_footprint(STAND).buffer(0)
    tc = k.Polygon(TRACKS["2746785"][0]).centroid           # the stand faces the track (south-east)
    c = fp.centroid
    ang = np.radians(90 - 41.0)                             # long axis bearing ~41 deg
    u = np.array([np.cos(ang), np.sin(ang)])
    nrm = np.array([-u[1], u[0]])
    if np.dot(nrm, [tc.x - c.x, tc.y - c.y]) < 0:
        nrm = -nrm
    # signed distance from the stand's front (track-side) line
    off = max(np.dot(np.asarray(fp.exterior.coords) - [c.x, c.y], nrm))
    dfront = lambda x, y: off - np.dot([x - c.x, y - c.y], nrm)          # noqa: E731
    cc = np.array([c.x, c.y])
    front = fp.intersection(halfplane(k, cc, nrm, off - 45.0))
    back = fp.difference(front)
    g.add(k.prism(back, 18.0, mat="#EEEDE8:1", roof="#D9DCDF"))                            # hospitality block
    if not front.is_empty:
        for p in getattr(front, "geoms", [front]):
            if p.area > 50:
                g.add(sloped(k, p, lambda x, y: 4.0 + 20.0 * min(1.0, dfront(x, y) / 45.0), "#E4E2DA", "#C9CDD2"))
    # cantilever roof canopy: the stand outline pushed 14 m out over the track, at ~32 m
    canopy = fp.intersection(halfplane(k, cc, nrm, off - 40.0))
    canopy = k.affinity.translate(canopy.buffer(2.0), *(nrm * 14.0))
    g.add(k.slab(canopy, 32.0, t=1.6, mat="white"))
    # roof masts / trusses along the back of the canopy (thin)
    L = k.shapely.LineString([np.array([c.x, c.y]) - u * 170 + nrm * (off - 40), np.array([c.x, c.y]) + u * 170 + nrm * (off - 40)])
    for d in np.linspace(0, L.length, 9):
        p = L.interpolate(d)
        g.add(k.cylinder(0.9, 34.0, 0.0, n=8, mat="wire_white").move(p.x, p.y, 0))
    ax = k.osm_footprint(ANNEX)
    g.add(k.prism(ax, 14.0, mat="#E8E6DF:1", roof="#CFD3D6"))
    return g
