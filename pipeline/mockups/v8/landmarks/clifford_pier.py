"""Clifford Pier (1933, Frank Dorrington Ward, PWD) - Art Deco pier hall jutting into Marina Bay, its tall nave
roofed by a row of transverse concrete arch ribs, with lower side aisles; restaurant of the Fullerton Bay Hotel
since 2010.  Data: OSM outline w99348745 (90 x 42 m) and nave part w407926383 (67 x 20 m, roof #e9827d).
Heights (aisles 6 m, vault crown ~13 m) and the 10 ribs are estimates from photos.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702
import numpy as np

WALL = "#F4EFE2"


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w99348745")
    g.add(Z.prism(fp.buffer(-0.5, join_style="mitre"), 6.0, mat=WALL + ":3", roof="#D9D2C2"))
    nave = k.osm_footprint("w407926383")
    mr = nave.minimum_rotated_rectangle
    c = np.asarray(mr.exterior.coords)[:4]
    e1, e2 = c[1] - c[0], c[2] - c[1]
    if np.linalg.norm(e1) < np.linalg.norm(e2):
        c = np.roll(c, -1, 0)
        e1, e2 = c[1] - c[0], c[2] - c[1]
    L, W = np.linalg.norm(e1), np.linalg.norm(e2)
    u, v = e1 / L, e2 / W
    o = c[0]
    z0, rise = 6.0, 7.0

    def vault(s, t):                       # s along nave 0..1, t across 0..1
        s, t = np.asarray(s, float), np.asarray(t, float)
        x = o[0] + u[0] * s * L + v[0] * t * W
        y = o[1] + u[1] * s * L + v[1] * t * W
        return x, y, z0 + rise * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.8

    g.add(Z.prism(nave, 1.0, 6.0, mat=WALL))
    g.add(k.surface(vault, nu=24, nv=20, mat="#DE8E7E", smooth=True))
    for s in np.linspace(0.02, 0.98, 10):
        pts = np.stack(vault(np.full(21, s), np.linspace(0, 1, 21)), 1)
        pts[:, 2] += 0.4
        g.add(k.sweep(pts, 0.55, n=8, mat="#F7F3EA"))
    for s in (0.0, 1.0):                   # gable end walls
        ring = np.stack(vault(np.full(21, s), np.linspace(0, 1, 21)), 1)
        g.add(k.Part(ring, [[0, i, i + 1] for i in range(1, 20)], WALL))
    return g
