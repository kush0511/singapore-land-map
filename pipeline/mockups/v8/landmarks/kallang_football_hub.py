"""Kallang Football Hub (2024, Kallang Alive) - mostly open pitches, with one huge flat roof (152 x 68 m)
sheltering an artificial-turf pitch and a row of four smaller roofs over futsal courts stepping north-east.

Data: pitch roof OSM w1435050028 (building=roof, 152 x 68 m); futsal shelters OSM w455162322-w455162325
(~35 x 31 m each). Estimated heights (not published): pitch roof 16 m, futsal roofs 9 m, open sides.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.879438, lat=1.303166, bearing=0)


def build(k, item):
    g = k.Group()
    roof = k.osm_footprint("w1435050028")
    g.add(k.prism(roof.buffer(-4), 0.6, mat="#79B65C", roof="#79B65C"))
    g.add(E.canopy(roof, 16.0, mat="#E4E8EA", col_step=26.0))
    for ref in ("w455162322", "w455162323", "w455162325", "w455162324"):
        g.add(E.canopy(k.osm_footprint(ref), 9.0, 1.0, mat="#E4E8EA", col_step=16.0))
    return g
