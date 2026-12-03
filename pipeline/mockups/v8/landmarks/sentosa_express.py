"""Sentosa Express (2007) - the 2.1 km monorail from VivoCity (level 3) over the Keppel channel beside the Sentosa
Gateway bridge, underground through Resorts World, then elevated again past Imbiah to Beach station.

Data: route = OSM railway=monorail ways w116818211 (channel viaduct, 1,092 m), w116818165 (underground at Resorts
World, not drawn), w176273834 (RWS -> Imbiah), w116818074 / w104213153 (to Beach), w104212345 (Beach tail track).
Estimated: guideway height (~14 m over the channel, ~9 m on Sentosa), ramps into the Resorts World tunnel,
column spacing, the Beach station canopy (~60 x 16 m, white) and one train (4 cars, ~30 m) on the channel span.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_south as Z  # noqa: E401,E702
import numpy as np

ANCHOR = dict(lon=103.81777, lat=1.25129, bearing=0)       # Beach station (southern terminus)
LM_XY = {"island": 1.0}
CLEAR = False
WAYS = {  # way: (z at north end, z at south end, ramp length at the low end)
    "w116818211": (14.0, 0.0, 110.0),
    "w176273834": (0.0, 9.0, 110.0),
    "w116818074": (9.0, 9.0, 0.0),
    "w104213153": (9.0, 9.0, 0.0),
    "w104212345": (9.0, 9.0, 0.0),
}


def build(k, item):
    g = k.Group()
    train_at = None
    for w, (zn, zs, ramp) in WAYS.items():
        try:
            P = np.asarray(k.osm_line(w), float)
        except KeyError:
            continue
        if P[0, 1] < P[-1, 1]:
            P = P[::-1]                      # north -> south
        P = Z.resample(P, 6.0)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        L = d[-1]
        if ramp and zs < zn:
            z = np.where(d < L - ramp, zn, zn * (L - d) / ramp)
        elif ramp and zn < zs:
            z = np.where(d > ramp, zs, zs * d / ramp)
        else:
            z = np.full(len(d), zn)
        keep = z > 0.6
        if keep.sum() < 2:
            continue
        path = np.c_[P[keep], z[keep]]
        g.add(Z.deck_on_piers(path, w=5.0, t=1.6, mat="concrete", top="#C9CDD2", pier_every=32.0, pier_r=1.0,
                              skip_ends=0))
        if w == "w116818211":
            train_at = path[len(path) // 3: len(path) // 3 + 6]
    if train_at is not None and len(train_at) > 1:
        g.add(k.sweep(train_at + np.array([0, 0, 0.1]), [(-1.5, 0), (1.5, 0), (1.5, 3.4), (-1.5, 3.4)],
                      mat="#F0B23C"))
    # Beach station: curved white canopy over the platforms
    can = k.ellipse(32.0, 9.0).buffer(0)
    s = k.slab(can, 15.5, 1.0, mat="white", top="white")
    s.warp(lambda V: np.c_[V[:, :2], V[:, 2] + 1.5 * (1 - (V[:, 0] / 32.0) ** 2).clip(0)])
    ang = 30.0
    try:                                     # align the canopy with the track at the station
        T = np.vstack([np.asarray(k.osm_line(w), float) for w in ("w116818074", "w104213153", "w104212345")])
        i = int(np.argmin(np.linalg.norm(T, axis=1)))
        a, b = T[max(i - 1, 0)], T[min(i + 1, len(T) - 1)]
        ang = float(np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0])))
        cx, cy = T[i]
    except KeyError:
        cx, cy = 0.0, 0.0
    g.add(s.rotate(ang).move(cx, cy, 0))
    return g
