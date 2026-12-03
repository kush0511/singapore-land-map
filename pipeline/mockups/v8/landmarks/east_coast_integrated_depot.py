"""East Coast Integrated Depot (completing 2026) - the world's first four-in-one depot: DTL depot underground, TEL
depot at grade and the EWL depot on a deck above, forming a ~1 km long flat-roofed slab ~36 m high covered in
solar panels, plus a multi-storey bus depot at the north-west end and tall workshop sheds.

Data: OSM w1223211256 (stabling deck, 341 x 214 m), w1223214660 (East Coast Bus Depot, 391 x 136 m),
w1223211257 (rolling stock workshop), w1223214661 (permanent way workshop) - all tagged 36 m. Solar rows on the
roofs are drawn as thin dark strips (no ink). Renders white until the catalogue year.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.958537, lat=1.327295, bearing=0)
REFS = ["w1223211256", "w1223214660", "w1223211257", "w1223214661"]


def build(k, item):
    g = k.Group()
    for ref in REFS:
        fp = k.osm_footprint(ref)
        g.add(k.prism(fp, 36.0, mat="#D9D6CE:1", roof="#C9CCCC"))
        g.add(E.stripes(fp, 36.0, 9.0, 4.0, 30.0, 0.4, "wire_dark", margin=8))
    return g
