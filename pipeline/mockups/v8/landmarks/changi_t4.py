"""Changi Airport Terminal 4 (2017, on the site of the 2006-2012 Budget Terminal) - an isolated long box at the
south end of the terminal row: a broad processor block under a silver roof on the landside (west) and a single
long airside pier along the whole east side.

Data: outline OSM w409015814 (794 x 187 m, 3 levels, no height) and building:part w937078222 (the 3-4 level
processor block, 439 x 149 m). Estimated heights: block 25 m (4 levels x ~6 m), pier 15 m.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.983901, lat=1.338465, bearing=0)


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w409015814")
    blk = k.osm_footprint("w937078222")
    pier = fp.difference(blk.buffer(0.5))
    for p in ([pier] if pier.geom_type == "Polygon" else list(pier.geoms)):
        if p.area > 50:
            g.add(k.prism(p, 15.0, mat="#E2E7EA:3", roof="#C6CCD2"))
    g.add(k.prism(blk, 25.0, mat="#D5E3EA:3", roof="#C0C7CD"))
    g.add(E.stripes(blk, 25.0, 24.0, 2.0, 25.0, 0.6, "#E6EAEC", margin=10))     # standing-seam roof bands
    return g
