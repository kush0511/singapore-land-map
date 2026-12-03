"""Punggol Digital District, JTC business park (WOHA, phase 1 from 2024) - long mid-rise office bars running
E-W along a sheltered 'digital canyon' street north of the SIT campus, with planted, solar-covered roofs.
This spec draws the JTC blocks only; SIT Punggol Campus and Punggol Coast Mall have their own specs.

Data: OSM w1228643146 (12 levels), w1228643123 (10), w1228643148 (11), w1228643122 (11), w1228643149 (no
tags: est. 10), canopy roof w1283901256 (9.6-15.3 m). OSM uses 3.2 m per level; business-park floors are
~4.5 m, so heights are scaled x1.45 (e.g. 12 storeys -> ~56 m). Solar rows drawn as thin dark strips (no ink).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.9105, lat=1.4115, bearing=0)
F = 1.45
LV = {"w1228643146": 12, "w1228643123": 10, "w1228643148": 11, "w1228643122": 11, "w1228643149": 10}


def build(k, item):
    g = k.Group()
    for ref, lv in LV.items():
        fp = k.osm_footprint(ref)
        h = lv * 3.2 * F
        g.add(k.prism(fp, h, mat="#E9E6DE:2", roof="green_roof"))
        g.add(E.stripes(fp, h, 8.0, 3.5, 90.0, 0.4, "wire_dark", margin=6))
    g.add(k.prism(k.osm_footprint("w1283901256"), 15.3 * F, 9.6 * F, "#D6D2C8", "green_roof"))
    return g
