"""TuasOne Waste-to-Energy Plant (2021; Hyflux / MHIEC, now NEA-contracted) - Singapore's largest WtE plant,
a compact tall boiler hall with a lower flue-gas wing and a single stack, on Tuas View.

Data: main boiler / tipping hall OSM way/981947207 (144 x 106 m), flue-gas / turbine wing way/1136270199
(117 x 46 m); both rotated ~110 deg to the Tuas View grid.
Estimated (brief, not published): hall 45 m, wing 30 m, chimney ~80 m, 8 m diameter, placed at the brief's
offset on the wing side. Pale grey metal cladding.
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_west as W  # noqa: E402

ANCHOR = dict(lon=103.621744, lat=1.298932, bearing=0)


def build(k, item):
    g = k.Group()
    hall = k.osm_footprint("w981947207")
    wing = k.osm_footprint("w1136270199")
    g.add(k.prism(hall, 45.0, mat="#D9DEE2:1", roof="#B8C0C8"))
    g.add(k.prism(wing, 30.0, mat="#E6E8EA:1", roof="#B8C0C8"))
    c = wing.centroid
    g.add(W.chimney(80.0, r0=4.5, r1=3.6, x=c.x + 40.0, y=c.y, mat="#E4E2DC", bands=2))
    return g
