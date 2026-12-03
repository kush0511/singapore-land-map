"""ArtScience Museum (2011, Moshe Safdie) - reference implementation.

A white lotus / open hand: ten curved, tapering 'petals' of different heights rise from a round base on a lily
pond; tips point up and out. Tallest petals face the bay (north-west). Overall ~60 m high, base ~ 45 m across,
petal tips spread to ~ 80 m. OSM w261191086 is the lily-pond / plinth outline (85 x 73 m).
"""
import numpy as np

N_PETALS = 10


def petal(k, ang_deg, h, r0=11.0, r1=30.0, w0=17.0, thick=1.6):
    """one petal: a curved shell rising from radius r0 at z=7 to a tip at radius r1, height h"""
    a = np.radians(ang_deg)
    d = np.array([np.cos(a), np.sin(a)])                # outward direction
    s = np.array([-d[1], d[0]])                         # sideways

    def fn(uu, vv):
        # uu: across the petal (0..1), vv: base -> tip (0..1)
        x = (uu - 0.5) * 2
        width = w0 * (1 - vv) ** 0.85 + 0.6
        # radial position bows outward; the petal is cupped (edges curl inward)
        rr = r0 + (r1 - r0) * vv ** 1.6 - 3.0 * (x ** 2) * (1 - vv) * 0.8
        z = 7.0 + h * (np.sin(vv * np.pi / 2) ** 0.9) - 2.5 * x ** 2 * vv
        px = d[0] * rr + s[0] * x * width / 2
        py = d[1] * rr + s[1] * x * width / 2
        return px, py, z

    return k.surface(fn, nu=10, nv=16, mat="lotus", thickness=thick)


def build(k, item):
    g = k.Group()
    # lily pond (real outline) and the round white base
    try:
        pond = k.osm_footprint("w261191086")
    except KeyError:
        pond = k.circle(40)
    g.add(k.prism(pond, 0.6, mat="pool"))
    g.add(k.cylinder(21.0, 7.5, 0.0, n=48, mat="lotus"))
    g.add(k.dome(20.0, 3.0, z0=7.5, mat="lotus"))
    heights = [58, 50, 41, 33, 28, 26, 29, 36, 45, 54]           # tallest towards the bay (NW)
    for i in range(N_PETALS):
        ang = 135 + i * 360 / N_PETALS                           # maths angle; 135 = north-west
        g.add(petal(k, ang, heights[i] - 7.0))
    return g
