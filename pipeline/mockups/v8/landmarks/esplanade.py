"""Esplanade - Theatres on the Bay (2002, DP Architects / Michael Wilford) - reference implementation.

Two rounded glass shells clad in ~7,000 triangular aluminium sunshades ('the durians'): the Theatre (larger,
north-east) and the Concert Hall (south-west), on a low podium along the bay. Shells rise steeply from the
waterfront side and slope more gently inland. OSM: w256163012 Theatre, w256163011 Concert Hall (both tagged
roof:shape=dome, 35 m), w97582570 podium (13 m).
"""
import numpy as np


def shell(k, ref, h, lean=(0.0, 0.0)):
    fp = k.osm_footprint(ref)
    c = np.array(fp.centroid.coords[0]) + np.asarray(lean)
    return k.shell_over(fp.buffer(1.5), h, apex=c, n=80, rings=16, a=2.3, b=0.62, mat="durian")


def build(k, item):
    g = k.Group()
    pod = k.osm_footprint("w97582570")
    g.add(k.prism(pod.buffer(-1.0), 9.0, mat="#C9AE98", roof="#BFA48E"))     # warm brown podium (OSM #ad9585), 13 m tagged incl. terrace
    # apexes pulled towards the bay (south-east) so the shells rise from the water side
    g.add(shell(k, "w256163012", 38.0, lean=(4.0, -6.0)))     # Theatre 107 x 63 m (OSM)
    g.add(shell(k, "w256163011", 35.0, lean=(5.0, -3.0)))     # Concert Hall 97 x 62 m (OSM; tip 35 m)
    return g
