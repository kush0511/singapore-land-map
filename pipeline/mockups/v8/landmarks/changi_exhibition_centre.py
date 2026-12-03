"""Changi Exhibition Centre (2008) - home of the Singapore Airshow: one big pale hall with a gently curved metal
roof on the empty Changi East reclamation, facing a large static-display apron.

Data: hall outline OSM w174717966 (235 x 189 m, 2 levels, long axis ~113 deg). Estimated: 16 m walls, 6 m
barrel rise (brief: roof ~20 m, tip ~25 m, not published); apron not modelled (paved ground).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=104.022209, lat=1.364059, bearing=0)


def build(k, item):
    return E.barrel(k.osm_footprint("w174717966"), 16.0, 7.0, mat="#E9ECEE:3", roof="#D3D8DC", n=16)
