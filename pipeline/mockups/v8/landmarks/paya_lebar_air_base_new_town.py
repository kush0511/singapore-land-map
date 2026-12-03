"""Paya Lebar Air Base redevelopment (planned new town, 2030s-2050s) - after the air base moves out, a town of up
to ~150,000 homes in neighbourhood clusters either side of a ~3.8 km linear park that keeps the runway line as
its spine, with the 1955 terminal/control tower kept as a heritage cluster on the south-west edge. Concept only:
drawn as a neutral white architect's model.

Data: runway OSM way/23924583 (3,786 x 61 m, centroid 103.909514,1.36041, 23 deg) = park spine; site = air base
perimeter (URA MP2025 reserve, 4850 x 1950 m). Everything else estimated: superblocks ~300 m on a 380 m grid,
4-6 slab blocks each (60 x 16 m), 15-36 storeys (45-110 m), no blocks within 250 m of the heritage terminal.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.911486, lat=1.357383, bearing=0)
LM_XY = {"island": 1.0}
CLEAR = False
BRG = 23.0


def build(k, item):
    import numpy as np
    rng = np.random.default_rng(23)
    g = k.Group()
    rc = np.array(k.ll(103.909514, 1.36041))
    a = np.radians(BRG)
    u = np.array([np.sin(a), np.cos(a)])
    v = np.array([np.cos(a), -np.sin(a)])
    g.add(k.prism(E.opoly(3786, 120, *rc, BRG), 0.8, mat="white", roof="white"))           # linear park spine
    heritage = np.array(k.ll(103.9015, 1.3533))
    for su in np.arange(-1710, 1711, 380):
        for side in (-1, 1):
            for sv in (330, 710):
                c = rc + su * u + side * sv * v
                if np.linalg.norm(c - heritage) < 300 or (sv == 710 and abs(su) > 1500):
                    continue
                for j in range(rng.integers(4, 7)):
                    du, dv = rng.uniform(-110, 110), rng.uniform(-110, 110)
                    h = float(rng.choice([45, 60, 75, 90, 110]))
                    turn = BRG + (90 if rng.random() < 0.5 else 0)
                    g.add(E.obox(60, 16, h, *(c + du * u + dv * v), turn, mat="white", roof="white"))
    return g
