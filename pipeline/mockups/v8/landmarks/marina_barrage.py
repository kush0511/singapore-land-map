"""Marina Barrage (2008, PUB) - 350 m dam across the Marina Channel mouth with nine 30 m steel crest gates between
concrete piers, and at its south-west end the pump house / Sustainable Singapore Gallery whose roof is a
walkable lawn rising in a spiral of grassy ramps.
Data: OSM crest r15707775 (man_made=bridge, 323 x 19 m) and the eight gate piers w1387783243-50 (6 x 6 m);
pump house outline w150819013 (247 x 166 m). Crest 5 m, piers 9 m and the lawn-roof mound (to ~10 m) are
estimates from photos. LM_XY island 1.0: the barrage is long and thin and would otherwise swallow the channel.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702
import numpy as np

LM_XY = {"island": 1.0}


def build(k, item):
    g = k.Group()
    crest = Z.named_geom(k, "r15707775")
    g.add(Z.prism(crest.buffer(-0.5), 5.0, mat="concrete", roof="#D9D4C8"))
    piers = [k.osm_footprint(f"w13877832{i}") for i in range(43, 51)]
    for p in piers:
        g.add(Z.prism(p, 9.0, mat="#E4E0D6", roof="#C9C4B8"))
    # steel crest gates on the seaward (south-east) face, between the piers
    a = np.array(piers[0].centroid.coords[0]); b = np.array(piers[-1].centroid.coords[0])
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array([u[1], -u[0]])                            # seaward normal (to the right of SW->NE = SE)
    cs = [np.array(p.centroid.coords[0]) for p in piers]
    for c0, c1 in zip(cs[:-1], cs[1:]):
        g.add(k.beam(np.r_[c0 + n * 5.0, 5.5], np.r_[c1 + n * 5.0, 5.5], 2.0, 4.5, mat="#7C8792"))
    ph = k.osm_footprint("w150819013")
    g.add(Z.prism(ph, 2.0, mat="glass_clear", roof="#D6D2C8"))
    g.add(Z.hip_roof(ph.buffer(-1.0), 2.0, pitch=7.0, max_h=8.0, mat="grass"))
    return g
