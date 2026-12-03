"""Expo MRT Station (2001, Foster + Partners) - elevated EWL Changi-branch platforms under a ~130 m long, shiny
stainless-steel 'blade' roof shaped like a pointed lens, with a ~40 m titanium-clad disc floating over the
ticket hall beside it ('a long silver bean with a flying saucer').

Data: platform building OSM w91111613 (230 x 38 m, long axis ~32 deg, 2 levels); ticket-hall disc OSM part
w534060690 (37 m across, levels 2-3 => 6.4-9.6 m). Estimated: blade 130 x 40 m centred on the platform
building, eaves ~13 m rising to ~21 m at the crown (brief tip 22 m); disc 40 m across at 9-12 m on a central
drum. Station body under the platforms drawn at 8 m.
"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.961582, lat=1.33454, bearing=0)
AXIS = 32.0
STEEL = "#CBD3DA"


def lens(L, W, n=64):
    """pointed-ellipse (vesica) outline, long axis along +y"""
    R = (W ** 2 / 4 + L ** 2 / 4) / W            # circle radius giving chord L and sagitta W/2
    a = math.asin(L / 2 / R)
    t = np.linspace(-a, a, n // 2, endpoint=False)
    right = np.c_[R * np.cos(t) - (R - W / 2), R * np.sin(t)]
    left = -right
    return np.r_[right, left]


def build(k, item):
    g = k.Group()
    st = k.osm_footprint("w91111613")
    g.add(k.prism(st, 8.0, mat="#E8ECEE:3", roof="#BFC6CC"))
    c = np.array(st.centroid.coords[0])
    pl = k.Polygon(lens(130.0, 40.0)).buffer(0)
    pl = k.affinity.translate(k.affinity.rotate(pl, -AXIS, origin=(0, 0)), *c)
    zf = lambda s: 13.0 + 8.0 * (1 - s ** 2) ** 0.6
    ss = list(np.cos(np.linspace(0, math.pi / 2, 12))[:-1]) + [0.04]
    g.add(E.profile_shell(pl, zf, ss, n=96, mat=STEEL))
    g.add(k.prism(pl, 1.0, 12.0, STEEL, STEEL).named("blade edge"))
    g.add(k.slab(pl, 12.0, 0.4, mat="#E9ECEE"))
    # ticket-hall disc (titanium) on a drum
    d = k.osm_footprint("w534060690")
    dc = np.array(d.centroid.coords[0])
    g.add(k.cylinder(7.0, 9.0, 0, n=32, mat="#DDE3E7").move(*dc, 0))
    g.add(k.cylinder(20.0, 2.2, 9.6, n=64, mat="#C6CDD3").move(*dc, 0))
    g.add(k.cone(20.0, 17.0, 0.8, 11.8, n=64, mat="#C6CDD3").move(*dc, 0))
    return g
