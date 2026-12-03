"""Paya Lebar Quarter (2018-2019, Lend Lease / Grimshaw) - PLQ Mall's 3-4 storey podium linked to Paya Lebar MRT
with three ~14-storey office towers (PLQ 1-3) and, on the west, the 16-storey Park Place Residences; a compact
cluster of flat-roofed mid-rises with green terraces.

Data: OSM massing - mall w463063314 (13 lv / 41 m), PLQ 1 w722862132 (no height; Overture 44.8 m), PLQ 3
w463063316 + part w463063317 (19-44 m), residential slabs w400794957 (51 m) and w401190516 (56 m), podium
residential w463063313 (16 m). Colours from OSM building:colour where tagged.
"""
ANCHOR = dict(lon=103.893358, lat=1.317623, bearing=0)


def build(k, item):
    g = k.osm_massing(["w463063314", "w722862132", "w463063316", "w463063313"], mat="glass_teal",
                      roof="#C3CCD0", podium="#D9D4C6:1", podium_below=30.0, default_h=44.8)
    for ref in ("w400794957", "w401190516"):
        g.add(k.osm_massing([ref], mat="#E4DCCD:1", roof="#BFB5A6"))
    return g
