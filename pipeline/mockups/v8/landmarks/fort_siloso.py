"""Fort Siloso (1880s; museum since 1975) - the coastal battery on Sentosa's forested western headland. From the
south the one vertical is the 11-storey Fort Siloso Skywalk lift tower (2015) and its 181 m treetop walkway that
climbs to the fort; the historic barracks, gun emplacements and command post are low and drawn by the city.

Data: lift tower OSM w689102097 (13 x 11 m); Skywalk route OSM footways w689102103 + w689102105 (bridge);
fort boundary w95600876 (8.4 ha) is drawn by the ground. Tower ~34 m (11 storeys, brief).
Estimated: walkway falling from 34 m at the tower to ~18 m at the fort end (the map has no terrain - the real
walk lands on the hilltop), column spacing; two 6-inch gun positions on the headland (brief offsets, est.).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_south as Z  # noqa: E401,E702
import numpy as np

ANCHOR = dict(lon=103.808641, lat=1.258997, bearing=0)
CLEAR = False                # keep the historic fort buildings from OSM
TOP = 34.0


def build(k, item):
    g = k.Group()
    try:
        tw = k.osm_footprint("w689102097")
    except KeyError:
        tw = k.rect(13, 11, 238, -99)
    tc = np.array(tw.centroid.coords[0])
    g.add(k.prism(tw, TOP + 2.0, mat="#7C8793:3", roof="steel_dark"))
    g.add(k.prism(tw.buffer(-3.5), TOP + 2.0, mat="glass_clear"))
    try:
        P = Z.route(k, ["w689102103", "w689102105"], smooth=False)
        if np.linalg.norm(P[0] - tc) > np.linalg.norm(P[-1] - tc):
            P = P[::-1]
        P = Z.resample(P, 5.0)
        t = np.linspace(0, 1, len(P))
        path = np.c_[P, TOP - 16.0 * t]
        g.add(Z.deck_on_piers(path, w=3.2, t=1.0, mat="steel_dark", top="deck", pier_every=18.0, pier_r=0.6,
                              pier_mat="wire_dark", skip_ends=1))
    except KeyError:
        pass
    # gun emplacements on the headland (circular pits with a gun)
    for x, y in ((-20.0, -25.0), (-75.0, 20.0)):
        g.add(k.cylinder(6.0, 1.5, 0, n=24, mat="concrete").move(x, y, 0))
        g.add(k.beam((x, y, 2.2), (x - 7.0, y + 3.0, 2.8), 0.9, 0.9, mat="dark"))
    return g
