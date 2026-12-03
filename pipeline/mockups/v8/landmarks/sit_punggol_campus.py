"""Singapore Institute of Technology, Punggol Campus (2024-25) - a campus of mid-rise blocks either side of the
Punggol Coast MRT, stepping down toward the waterfront and tied together by elevated link bridges (the red/orange
bridges are a campus signature), with the Ngee Ann Kongsi Library and the University Tower at the heart.

Data: OSM block outlines (W3, W5, E2, E5, E6, Library, University Tower, Ho Bee Auditorium, The Hatchery) and
bridge parts w1283901247-w1283901255 (with OSM colours). OSM heights are levels x 3.2 m; campus floor-to-floor
is ~4.6 m, so heights are scaled x1.46 (W3: 12 storeys -> ~56 m). E6 has no tag: est. 45 m. Bridges keep their
OSM storey (min_height 12.8 m) scaled the same way.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))

ANCHOR = dict(lon=103.9105, lat=1.4115, bearing=0)
F = 1.46
BLOCKS = {"w1161271359": None, "w1161271358": None, "w1161271361": None, "w1283901242": None,
          "w1161271363": 45.0, "w1161271360": None, "w1161271362": None, "w1283901244": None,
          "w1228643150": None}
BRIDGES = ["w1283901247", "w1283901248", "w1283901249", "w1283901250", "w1283901251", "w1283901252",
           "w1283901253", "w1283901254"]


def _h(k, ref):
    r = k.osm.row(ref)
    h = r.get("height")
    if h is None or h != h:
        lv = r.get("levels")
        h = 3.2 * lv if lv == lv and lv else 30.0
    return float(h)


def build(k, item):
    g = k.Group()
    for ref, h in BLOCKS.items():
        h = h if h else _h(k, ref) * F
        g.add(k.prism(k.osm_footprint(ref), h, mat="#EEEDE8:2", roof="green_roof"))
    for ref in BRIDGES:
        r = k.osm.row(ref)
        col = r.get("colour")
        mat = col if isinstance(col, str) and col.startswith("#") else "#D9D6CF"
        g.add(k.prism(k.osm_footprint(ref), 16.0 * F, 12.8 * F, mat, mat))
    return g
