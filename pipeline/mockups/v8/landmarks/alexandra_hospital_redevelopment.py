"""Redeveloped Alexandra Hospital campus, Queenstown (u/c, c. 2028).

Two new hospital towers - an inpatient tower (ED, ~1,300 beds) and an outpatient tower with a specialist
outpatient centre - linked by an elevated 'community boulevard' bridge, on a terraced green campus that keeps
the low red-roofed 1938 British Military Hospital blocks (left to the generic city / OSM) as its heritage core.
Data: brief site anchor (URA MP2025 health parcels); tower sizes, offsets, bearings and heights are the brief's
estimates from MOH/NHG published images. Under construction -> white architect's model automatically.
"""
ANCHOR = dict(lon=103.800778, lat=1.286696, bearing=0)


def build(k, item):
    g = k.Group()
    # inpatient tower: podium + slab
    g.add(k.box(70, 130, 18.0, mat="#EEEBE4:1", roof="green_roof").turn(45).move(-60, 120, 0))
    g.add(k.box(45, 110, 88.0, mat="#EEEBE4:2", roof="#DAD5CA").turn(45).move(-60, 120, 0))
    # outpatient tower + specialist outpatient centre
    g.add(k.box(70, 100, 18.0, mat="#EEEBE4:1", roof="green_roof").turn(45).move(80, 150, 0))
    g.add(k.box(45, 80, 55.0, mat="#EEEBE4:2", roof="#DAD5CA").turn(45).move(80, 150, 0))
    g.add(k.box(10, 60, 5.0, z0=15.0, mat="white").turn(135).move(10, 140, 0))   # community boulevard bridge
    return g
