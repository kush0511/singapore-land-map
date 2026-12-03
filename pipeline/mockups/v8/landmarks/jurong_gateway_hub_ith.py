"""Jurong Gateway Hub (Jurong East Integrated Transport Hub) - u/c, c. 2028.

An 8-storey podium block (air-conditioned bus interchange, regional library, community club, sports hall)
and a 27-storey office tower, joined by a ~90 m sky bridge between their roofs; landscaped roofs and
horizontal banded layering. Data: brief site anchor (OSM way/1082341590 footprint), part sizes, offsets and
heights from the brief (estimates from LTA/URA renders). Under construction -> white architect's model.
"""
ANCHOR = dict(lon=103.74133, lat=1.33468, bearing=0)


def build(k, item):
    g = k.Group()
    g.add(k.box(90, 170, 40.0, mat="#EEEBE4:1", roof="green_roof").turn(156).move(25, 20, 0))
    g.add(k.box(40, 50, 122.0, mat="#EEEBE4:1", roof="#DAD5CA").turn(156).move(-45, -50, 0))
    g.add(k.box(10, 90, 6.0, z0=36.0, mat="white").turn(66).move(-10, -15, 0))
    return g
