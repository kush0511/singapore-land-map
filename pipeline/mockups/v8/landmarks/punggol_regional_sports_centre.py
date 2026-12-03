"""Punggol Regional Sports Centre (under construction, beside One Punggol) - a very large, low sports building
(~304 x 198 m, ~4.1 ha) running NNE-SSW with halls and pools under a broad gently curved roof. Renders as a
white model while under construction.

Data: outline OSM w1226134817 (304 x 198 m, long axis 21 deg). Estimated: 16 m walls + 6 m barrel rise (brief
max ~25 m; no design heights published).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.906851, lat=1.408568, bearing=0)


def build(k, item):
    return E.barrel(k.osm_footprint("w1226134817"), 16.0, 6.0, mat="#E4E8EA:3", roof="#CDD3D8", n=16)
