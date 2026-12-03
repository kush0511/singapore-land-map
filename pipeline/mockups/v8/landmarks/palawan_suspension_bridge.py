"""Palawan Beach suspension bridge (Sentosa) - a timber rope suspension footbridge from Palawan Beach out to a small
islet, where two brown timber lookout towers with pitched roofs stand by the 'Southernmost Point of Continental
Asia' sign.

Data: bridge route = OSM footway bridges w42067600 + w689911760 + w689911755 (~90 m, beach -> islet); towers on the two
halves of OSM building w163201852 (one outline, two squares) by the 'Southernmost Point' node n512090776.
Estimated: deck 2.4 m wide at ~2.5 m above the water with a gentle sag, rope rails and end posts, tower size
(3.5 m square, viewing deck at ~9 m, roof to ~14 m).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_south as Z  # noqa: E401,E702

ANCHOR = dict(lon=103.82141, lat=1.24794, bearing=0)     # catalogue position
TOWERS = "w163201852"
CLEAR = [TOWERS]                # replace the towers' OSM outline; keep everything else
WAYS = ["w42067600", "w689911760", "w689911755"]
TIMBER, DARK_TIMBER, ROOF = "#B07A4A", "#7E5634", "#8A5A3A"


def build(k, item):
    np = k.np
    g = k.Group()
    P = Z.resample(Z.route(k, WAYS, smooth=False), 2.0)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = d / d[-1]
    z = 3.0 - 1.2 * np.sin(np.pi * s)                           # sagging deck
    deck = np.c_[P, z]
    g.add(k.sweep(deck, [(-1.2, -0.35), (1.2, -0.35), (1.2, 0.0), (-1.2, 0.0)], mat=TIMBER))
    # rope rails and end posts
    t = np.diff(P, axis=0)
    t = np.vstack([t, t[-1:]])
    t /= np.linalg.norm(t, axis=1)[:, None]
    nrm = np.c_[t[:, 1], -t[:, 0]]
    for sd in (-1.2, 1.2):
        rail = np.c_[P + nrm * sd, z + 1.1]
        g.add(k.sweep(rail, 0.12, 5, mat="wire_dark"))
        main = np.c_[P + nrm * sd, 6.0 - 4.2 * np.sin(np.pi * s)]   # main suspension rope
        g.add(k.sweep(main, 0.15, 5, mat="wire_dark"))
        hang = [((q[0], q[1], zq), (q[0], q[1], 6.0 - 4.2 * np.sin(np.pi * sq)))
                for q, zq, sq in zip(P[::3] + nrm[::3] * sd, z[::3] + 0.0, s[::3])]
        g.add(k.struts(hang, r=0.06, n=3, mat="wire_dark"))
        for i in (0, -1):
            p = P[i] + nrm[i] * sd
            g.add(k.box(0.7, 0.7, 6.4, p[0], p[1], 0.0, mat=DARK_TIMBER, roof=DARK_TIMBER))
    # two lookout towers on the islet, either side of the Southernmost Point sign
    c = np.array(k.osm_point("n512090776"))
    u = t[0]
    v = np.array([u[1], -u[0]])
    try:                                       # OSM w163201852 = both towers in one outline (two squares + link)
        fc, fu, L, W = Z.long_axis(k.osm_footprint(TOWERS))
        spots = [fc + fu * sd * L * 0.3 for sd in (-1, 1)]
    except KeyError:
        spots = [c + v * sd * 7.0 - u * 4.0 for sd in (-1, 1)]
    for q in spots:
        tw = k.Group()
        for a in (-1.5, 1.5):
            for b in (-1.5, 1.5):
                tw.add(k.box(0.5, 0.5, 9.0, a, b, 0.0, mat=DARK_TIMBER, roof=DARK_TIMBER))
        tw.add(k.box(4.4, 4.4, 0.5, 0, 0, 9.0, mat=TIMBER, roof=TIMBER))           # viewing deck
        tw.add(k.prism(k.rect(4.4, 4.4).difference(k.rect(3.9, 3.9)), 1.1, 9.5, mat=TIMBER, roof=TIMBER))  # parapet
        for a in (-2.0, 2.0):
            for b in (-2.0, 2.0):
                tw.add(k.box(0.3, 0.3, 2.2, a, b, 9.5, mat=DARK_TIMBER, roof=DARK_TIMBER))
        tw.add(k.roofed(k.rect(5.2, 5.2), 0.2, 2.6, "hipped", 11.6, mat=DARK_TIMBER, roof=ROOF))
        tw.turn(float(np.degrees(np.arctan2(u[0], u[1])))).move(q[0], q[1], 0)
        g.add(tw)
    return g
