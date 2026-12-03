"""Singapore Indoor Stadium (1989, Kenzo Tange) - a rhombus-plan arena under a huge pale metal 'temple' roof:
hipped, with the ridge along the long diagonal and the two roof halves split by a clerestory step, eaves
swept up at the four corners.

Data: OSM w172472785 (outline incl. Kallang Theatre wings) and roof part w530727666 (rhombus 175 x 109 m,
height 47, roof:height 32, pyramidal, metal #e5e7dd). The rhombus corners are read from the part. Estimated:
15 m glazed base, ridge ~60 % of the long diagonal, 5 m clerestory step between the halves.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.874295, lat=1.300826, bearing=0)
ROOF = "#E2E4DA"
Z0, ZT, STEP = 15.0, 47.0, 5.0


def corners(k):
    p = np.asarray(k.osm_footprint("w530727666").exterior.coords)[:-1]
    c = p.mean(0)
    # the four rhombus corners = extreme points along the two diagonals
    d1 = p[np.argmax(p[:, 1] - 0.5 * p[:, 0])], p[np.argmin(p[:, 1] - 0.5 * p[:, 0])]     # N, S
    d2 = p[np.argmax(p[:, 0] + 0.5 * p[:, 1])], p[np.argmin(p[:, 0] + 0.5 * p[:, 1])]     # E, W
    return np.array(d1[0]), np.array(d2[0]), np.array(d1[1]), np.array(d2[1]), c


def build(k, item):
    g = k.Group()
    N, Ea, S, W, c = corners(k)
    base = k.Polygon([N, Ea, S, W])
    g.add(k.prism(base.buffer(-5, join_style="mitre"), Z0, mat="#D7DDE0:3", roof="#C9CED1"))
    # eave rim slightly beyond the base; corners lifted (swept-up eaves)
    def rim(p, lift=0.0):
        q = c + (p - c) * 1.05
        return [q[0], q[1], Z0 + lift]
    r1 = N + (S - N) * 0.2
    r2 = N + (S - N) * 0.8
    # west half higher, east half lower: the clerestory step reads as a crease along the ridge
    west = [rim(N, 3), rim(W, 3), rim(S, 3), [*r1, ZT], [*r2, ZT], [*(c + (N - c) * 0.02), Z0]]
    east = [rim(N, 3), rim(Ea, 3), rim(S, 3), [*r1, ZT - STEP], [*r2, ZT - STEP], [*(c + (N - c) * 0.02), Z0]]
    g.add(E.hull(west, ROOF))
    g.add(E.hull(east, "#D3D6CC"))
    # glazed clerestory band under the step
    g.add(E.hull([[*r1, ZT - STEP - 0.5], [*r2, ZT - STEP - 0.5], [*r1, ZT - 0.6], [*r2, ZT - 0.6],
                  [*(r1 + (Ea - c) * 0.02), ZT - STEP - 0.5], [*(r2 + (Ea - c) * 0.02), ZT - STEP - 0.5]],
                 "#8FB3C8"))
    return g
