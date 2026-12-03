"""Cloud Forest, Gardens by the Bay (2012, WilkinsonEyre / Atelier One) - reference implementation.

The smaller but taller conservatory (0.8 ha, 58 m): a steep glass gridshell over a 35 m planted 'mountain'
with a waterfall. Outline = OSM w171142597 (~99 x 93 m).
"""
import numpy as np

ANCHOR = dict(lon=103.8636, lat=1.2820, bearing=0.0)


def build(k, item):
    g = k.Group()
    fp = k.Polygon(k.osm_line("w171142597")).buffer(0)
    g.add(k.prism(fp.buffer(2.0), 3.0, mat="concrete", roof="green_roof"))
    c = np.array(fp.centroid.coords[0])
    g.add(k.shell_over(fp, 55.0, apex=c + (-6, 4), n=96, rings=18, a=1.7, b=0.72, z0=3.0, mat="gridshell"))
    return g
