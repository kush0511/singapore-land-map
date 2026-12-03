"""Chinese and Japanese Gardens, Jurong Lake (1973/1975; part of Jurong Lake Gardens since 2024).

The gardens themselves are lake islands drawn by the ground. This spec adds the structures that make them
recognisable from the map camera: the 7-storey octagonal Ru Yun Ta (Cloud Pagoda) on its hill platform
(OSM way/426110732, the anchor), the Twin Pagoda by the water (OSM node/2005650593), the 13-arch White
Rainbow Bridge / Bai Hong Qiao (OSM way/1411082592) and the Moonrise Bridge to the Japanese Garden
(OSM way/1347739544). Pagoda height is not published: brief estimate 30 m (7 storeys x c. 4 m + finial);
Twin Pagoda c. 12 m; bridge deck heights estimated.
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_west as W  # noqa: E402

ANCHOR = dict(lon=103.73094, lat=1.339157, bearing=0)   # Ru Yun Ta pagoda (OSM way/426110732)


def _bridge(k, ref, w, hump, mat):
    pts = k.osm_line(ref)
    line = k.shapely.geometry.LineString(pts)
    n = 24
    P = k.np.array([line.interpolate(t, normalized=True).coords[0] for t in k.np.linspace(0, 1, n)])
    t = k.np.linspace(0, 1, n)
    z = 1.5 + hump * k.np.sin(k.np.pi * t)
    path = k.np.c_[P, z]
    g = k.Group(k.sweep(path, section=k.rect(w, 1.2), mat=mat, smooth=False))
    for i in range(2, n - 2, 3):     # stone piers between the arches
        g.add(k.box(w, 1.6, z[i] - 0.6, cx=P[i, 0], cy=P[i, 1], mat=mat))
    return g


def build(k, item):
    g = k.Group()
    plat = k.osm_footprint("w426110732")
    plat = plat if plat.geom_type == "Polygon" else max(plat.geoms, key=lambda q: q.area)
    c = plat.centroid
    g.add(k.prism(plat, 1.5, mat="stone", roof="#E2D6BC"))
    g.add(W.pagoda(levels=7, base_r=6.0, top_r=3.6, h=30.0, sides=8, x=c.x, y=c.y, wall="#F4ECD8",
                   roof="#3E9A6E", eave=2.0, podium_h=1.5).move(0, 0, 1.5))
    tx, ty = k.osm_point("n2005650593")
    for dx in (-5.0, 5.0):
        g.add(W.pagoda(levels=3, base_r=2.6, top_r=1.8, h=12.0, sides=8, x=tx + dx, y=ty, wall="#F4ECD8",
                       roof="#3E9A6E", eave=1.2, podium_h=1.0))
    try:
        g.add(_bridge(k, "w1411082592", 5.0, 4.0, "#F2EFE8"))     # White Rainbow Bridge (13 arches)
    except KeyError:
        pass
    try:
        g.add(_bridge(k, "w1347739544", 4.0, 2.5, "#E9E4DA"))     # Moonrise Bridge
    except KeyError:
        pass
    return g
