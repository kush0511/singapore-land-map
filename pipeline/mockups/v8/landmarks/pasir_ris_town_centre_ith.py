"""Pasir Ris Town Centre ITH - Pasir Ris Mall & Pasir Ris 8 (2024) - a 4-storey podium (mall, bus interchange,
polyclinic) filling most of the site beside the elevated EWL station, with seven slender residential slabs
(Pasir Ris 8) standing on its roof in two rows, all aligned ~105 deg.

Data: podium OSM w1162445410 (269 x 132 m, 4 levels); slabs OSM w1162445402-w1162445408 (10-11 levels each).
OSM tags the slabs' residential storeys only, so they are stacked on the podium: podium 20 m (brief), slabs
20 m + levels x 3.1 m (~51-54 m, brief max ~52 m).
"""
ANCHOR = dict(lon=103.948837, lat=1.373887, bearing=0)
SLABS = ["w1162445402", "w1162445403", "w1162445404", "w1162445405", "w1162445406", "w1162445407",
         "w1162445408"]


def build(k, item):
    g = k.Group()
    g.add(k.prism(k.osm_footprint("w1162445410"), 20.0, mat="#E6E1D6:1", roof="green_roof"))
    for ref in SLABS:
        lv = k.osm.row(ref)["levels"]
        lv = 11.0 if lv != lv else float(lv)
        g.add(k.prism(k.osm_footprint(ref), lv * 3.1, 20.0, "#F1EEE6:2", "#D3CBBE"))
    return g
