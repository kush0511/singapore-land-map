"""The Hive, NTU Learning Hub (2015, Heatherwick Studio with CPG) - twelve rounded towers of stacked
'dim-sum basket' tutorial rooms around a hollow central atrium, each tower narrower at the foot than the top,
in horizontally grooved warm-grey precast concrete.

Data: OSM way/389084380 outline (61 x 49 m, long axis 54 deg) for the cluster extent and centre; catalogue
height 33.6 m (8 storeys).
Estimated: tower layout (12 towers on an elliptical ring 25.5 x 19.5 m, fitted to the scalloped OSM outline, alternating 6/7/8 storeys), floor height
4.2 m, tower radius 4.6 m at the foot swelling to 7.2 m at the top, each floor a rounded 'basket' ring.
"""
import math

ANCHOR = dict(lon=103.682711, lat=1.343233, bearing=54.3)    # +y along the outline's long axis
WALL = "#CDBFAD"
FLOORS = [8, 6, 7, 8, 7, 6, 8, 7, 6, 8, 7, 7]
FH = 33.6 / 8


def tower(k, x, y, floors):
    prof = []
    for i in range(floors):
        t = i / 7.0
        r = 4.6 + (7.2 - 4.6) * t
        z0 = i * FH
        prof += [(r * 0.86, z0 + 0.05), (r * 0.98, z0 + FH * 0.22), (r, z0 + FH * 0.5),
                 (r * 0.98, z0 + FH * 0.78), (r * 0.86, z0 + FH - 0.05)]
    prof = [(prof[0][0], 0.0)] + prof + [(prof[-1][0] * 0.98, floors * FH)]
    return k.revolve(prof, n=28, mat=WALL, smooth=True, crease_deg=60.0).move(x, y, 0)


def build(k, item):
    fp = k.osm_footprint("w389084380")
    c = fp.centroid
    g = k.Group()
    g.add(k.prism(fp.buffer(-6.0), 4.0, mat=WALL, roof="#B9AD9C"))           # ground-floor base / atrium floor
    for i, n in enumerate(FLOORS):
        a = 2 * math.pi * (i + 0.5) / len(FLOORS)
        g.add(tower(k, c.x + 19.5 * math.cos(a), c.y + 25.5 * math.sin(a), n))
    return g
