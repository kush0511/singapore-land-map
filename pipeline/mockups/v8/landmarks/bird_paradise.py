"""Bird Paradise, Mandai (2023, Mandai Wildlife Group) - replacement for Jurong Bird Park.

What makes it read from the air: eight walk-through aviaries roofed with dark stainless-steel mesh nets hung from
tall masts - a field of grey translucent tents with mast peaks - set in forest, plus the Penguin Cove building.
Data: aviary outlines are the real OSM zoo-enclosure polygons inside the park (way/767316592):
Heart of Africa w1166189244, Crimson Wetlands w1166189253, Wings of Asia w1166189245, Mysterious Papua w1166189243,
Australia Outback w1166189242, Lory Loft w1166189250, Songs of the Forest w1166189251, Amazonian Jewels w1166189252.
Penguin Cove = OSM w1165406854 (56 x 47 m). Estimated: mast heights (not published; 18-32 m from photos, the two
largest aviaries tallest), mesh perimeter wall ~9 m, number of masts per aviary (1 per ~2,600 m2).
"""
import numpy as np
from scipy.spatial import Delaunay

ANCHOR = dict(lon=103.781103, lat=1.405587, bearing=0)   # brief: OSM centroid of way/767316592
NET = "#A7B0B5:4"         # dark stainless mesh seen against sky: mid grey, diamond-lattice pattern reads as netting
MAST = "wire_white"

AVIARIES = {               # OSM ref: (peak height m, perimeter wall m)
    "w1166189244": (32.0, 10.0),   # Heart of Africa (largest, 1.6 ha)
    "w1166189253": (30.0, 10.0),   # Crimson Wetlands
    "w1166189245": (26.0, 9.0),    # Wings of Asia
    "w1166189243": (24.0, 9.0),    # Mysterious Papua
    "w1166189242": (22.0, 8.0),    # Australia Outback (Winged Australia)
    "w1166189250": (20.0, 8.0),    # Lory Loft
    "w1166189251": (18.0, 7.0),    # Songs of the Forest
    "w1166189252": (18.0, 7.0),    # Amazonian Jewels
}


def _peaks(poly, n, rng):
    """n mast positions spread over the polygon (a few Lloyd iterations on random interior samples)"""
    x0, y0, x1, y1 = poly.bounds
    pts = rng.uniform((x0, y0), (x1, y1), (4000, 2))
    from shapely import contains_xy
    pts = pts[contains_xy(poly, pts[:, 0], pts[:, 1])]
    c = pts[rng.choice(len(pts), n, replace=False)]
    for _ in range(12):
        lab = np.argmin(((pts[:, None] - c[None]) ** 2).sum(-1), 1)
        c = np.array([pts[lab == i].mean(0) if (lab == i).any() else c[i] for i in range(n)])
    return c


def net_tent(k, poly, H, base, mat=NET, step=4.0, seed=1):
    """tensile mesh roof over ANY outline: perimeter mesh wall of height `base`, net hung from masts of height H
    (z = base + max_i (H - base) * (1 - d_i / R_i)^2.2, concave like a hung net), as a smooth heightfield. Returns (net Part, mast points)."""
    poly = poly.buffer(0)
    if poly.geom_type == "MultiPolygon":
        poly = max(poly.geoms, key=lambda q: q.area)
    poly = poly.simplify(0.8)
    n = int(np.clip(round(poly.area / 2600.0), 1, 6))
    P = _peaks(poly, n, np.random.default_rng(seed))
    # boundary samples + interior grid
    ext = poly.exterior
    L = ext.length
    bd = np.array([ext.interpolate(t).coords[0] for t in np.arange(0, L, step)])
    x0, y0, x1, y1 = poly.bounds
    gx, gy = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))
    g = np.c_[gx.ravel(), gy.ravel()]
    from shapely import contains_xy, distance, points
    inside = contains_xy(poly.buffer(-step * 0.6), g[:, 0], g[:, 1])
    pts = np.vstack([bd, g[inside], P])
    tri = Delaunay(pts)
    cen = pts[tri.simplices].mean(1)
    keep = contains_xy(poly, cen[:, 0], cen[:, 1])
    F = tri.simplices[keep]
    # mast reach = distance to the outline (so the net meets the wall), slightly extended
    R = np.array([poly.exterior.distance(k.Point(*p)) for p in P]) * 1.8 + 18.0
    d = np.sqrt(((pts[:, None] - P[None]) ** 2).sum(-1))
    f = np.clip(1.0 - d / R[None], 0.0, 1.0) ** 2.2
    z = base + (H - base) * f.max(1)
    nb = len(bd)
    z[:nb] = base
    V = np.c_[pts, z]
    roof = k.Part(V, F, mat, True)
    fa = roof.V[roof.F]
    if np.cross(fa[:, 1] - fa[:, 0], fa[:, 2] - fa[:, 0])[:, 2].sum() < 0:
        roof.flip()
    wall = k.walls(k.Polygon(bd), 0.0, base, mat)
    return k.Group(roof, wall), P


def build(k, item):
    g = k.Group()
    for i, (ref, (H, base)) in enumerate(AVIARIES.items()):
        geom = k.osm_line(ref)                       # outline ring from the named table
        poly = k.Polygon(geom[:, :2])
        net, P = net_tent(k, poly, H, base, seed=i + 3)
        g.add(net)
        for p in P:                                  # masts poke a few metres above the net
            g.add(k.cylinder(0.8, H + 4.0, 0.0, n=8, mat=MAST).move(p[0], p[1], 0))
    pc = k.osm_footprint("w1165406854")              # Penguin Cove (indoor penguin habitat)
    g.add(k.prism(pc, 12.0, mat="#E9E5DC:1", roof="#B9C3C9"))
    return g
