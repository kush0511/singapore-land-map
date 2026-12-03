"""Woodlands Checkpoint extension, Phase 1 (u/c, c. 2028) - a large low clearance complex on the former Old
Woodlands Town Centre, south of the 1999 checkpoint, with vehicle ramps linking north to the Causeway approach.

Data: site = OSM construction way w233963061 (6.5 ha, within the 12.4 ha URA parcel). Massing from the brief
(no published design detail): one broad flat roof slab ~22 m high over 2-3 decks of covered lanes, set 6 m in
from the site edge, with a ramp to the north. Renders as a white architect's model automatically.
"""
ANCHOR = dict(lon=103.77, lat=1.4419, bearing=0)


def build(k, item):
    g = k.Group()
    site = k.Polygon(k.osm_line("w233963061")[:, :2]).buffer(0)
    body = site.buffer(-6.0)
    g.add(k.prism(body, 16.0, mat="white"))
    g.add(k.slab(body.buffer(3.0), 22.0, t=2.0, mat="white"))                          # over-sailing lane roof
    c = site.centroid
    ymax = site.bounds[3]
    g.add(k.beam((c.x - 40, ymax - 10, 9.0), (c.x - 80, ymax + 230, 7.0), 18.0, 1.6, mat="white"))   # link ramp
    return g
