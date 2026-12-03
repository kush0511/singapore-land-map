"""Tampines North Integrated Transport Hub & Parktown (under construction, ~2030) - a one-storey podium (mall,
bus interchange, community club, hawker centre) filling the site, split by a 15 m open-to-sky pedestrian street,
carrying 12 residential blocks (eight of 11 storeys, two of 12, two of 6-7). White model until completion.

Data: brief massing on the URA MP2025 parcel (5.07 ha) - podium est. 280 x 190 m along 40 deg, 8 m; blocks
est. 45 x 20 m. Block layout estimated (ring around the site, lower blocks at the south-west); heights from the
published storey counts (11-12 storeys x 3.15 m on the podium).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.937785, lat=1.366883, bearing=0)
BRG = 40.0


def build(k, item):
    import numpy as np
    g = k.Group()
    a = np.radians(BRG)
    u, v = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)])
    site = E.opoly(280, 190, 0, 0, BRG)
    street = E.opoly(200, 15, 0, 0, BRG + 90)
    pod = site.difference(street)
    for p in getattr(pod, "geoms", [pod]):
        g.add(k.prism(p, 8.0, mat="white", roof="white"))
    blocks = [(-105, 62, 35), (-35, 62, 35), (35, 62, 38), (105, 62, 35), (-105, -62, 30), (-35, -62, 35),
              (35, -62, 35), (105, -62, 38), (-120, 0, 21), (120, 0, 35), (60, 0, 35), (-60, 0, 21)]
    for du, dv, h in blocks:
        c = du * u + dv * v
        g.add(E.obox(58, 16, h, *c, BRG, z0=8.0, mat="white", roof="white"))
    return g
