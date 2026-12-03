"""Tuas Nexus (PUB Tuas Water Reclamation Plant + NEA Integrated Waste Management Facility), commissioning
2025-2027 - Singapore's first co-located water/waste plant on the Tuas View reclamation.

Data: site OSM way/1004232931 (66 ha); TWRP outline way/1004232926 with its mapped process buildings
(1004232924 306 x 244 m, 1004232925 194 x 189 m, 1004232928/29/34); IWMF outline way/1004232927 with two
mapped buildings (1004232930, 1004232932). No heights are tagged anywhere.
Estimated (low confidence, per brief): TWRP is a compact stacked plant, main block 26 m, secondary 20 m,
ancillary 12 m; the IWMF incineration / materials-recovery hall is not mapped, so a 40 m hall is placed on
the middle of the IWMF outline (55 % of its rotated rectangle). No chimneys: their height is unverified.
Renders as a white architect's model until it is complete (status under_construction).
"""
ANCHOR = dict(lon=103.645743, lat=1.28296, bearing=0)
H = {"w1004232924": 26.0, "w1004232925": 20.0, "w1004232929": 12.0, "w1004232928": 12.0, "w1004232934": 10.0,
     "w1004232930": 18.0, "w1004232932": 18.0}


def build(k, item):
    from kit.osmdb import Named
    g = k.Group()
    for ref, h in H.items():
        g.add(k.prism(k.osm_footprint(ref), h, mat="white_panel", roof="concrete"))
    iw = k.frame.geom_to_local(Named.get().geometry("w1004232927"))
    iw = max(getattr(iw, "geoms", [iw]), key=lambda p: p.area)
    hall = k.affinity.scale(iw.minimum_rotated_rectangle, 0.55, 0.55, origin=iw.centroid)
    hall = hall.difference(k.osm_footprint("w1004232930").buffer(6)).difference(
        k.osm_footprint("w1004232932").buffer(6))
    hall = max(getattr(hall, "geoms", [hall]), key=lambda p: p.area)
    g.add(k.prism(hall, 40.0, mat="white_panel", roof="concrete"))
    return g
