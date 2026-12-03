"""Kampung Admiralty (2017, WOHA) - Singapore's first integrated public development: a terraced green 'club
sandwich' (plaza, hawker centre, medical centre, community park) with two blocks of seniors' flats on top.
WAF World Building of the Year 2018.

Data: OSM building:parts (the outline w505212759 is no longer in OSM): r15088147 podium / L2-3 roof terrace,
w1127462205 medical centre L3-5, w1127462201 community park L5-7, residential blocks w775855009 / w775855010
(29 x 29 m each, L5-11). Storey heights (~4.5 m in the podium, ~3 m in the flats) are estimates fitted to the
brief's ~45 m top; the stepped planted roofs and trees follow the photos.
"""
ANCHOR = dict(lon=103.800719, lat=1.439751, bearing=0)
CLEAR = ["r15088147", "w1127462205", "w1127462201", "w775855009", "w775855010"]


def build(k, item):
    g = k.Group()
    pod = k.osm_footprint("r15088147")
    g.add(k.prism(pod, 13.5, mat="#E9E6DE:2", roof="green_roof"))                       # L1-3 plaza, hawker
    g.add(k.trees([(p.x, p.y) for p in [pod.buffer(-6).exterior.interpolate(t, normalized=True)
                                        for t in (0.05, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95)]], r=2.6, z_base=13.5))
    clinic = k.osm_footprint("w1127462205")
    g.add(k.prism(clinic, 9.0, z0=13.5, mat="#ECE9E1:1", roof="green_roof"))              # medical centre L3-5
    park = k.osm_footprint("w1127462201")
    g.add(k.prism(park, 5.0, z0=22.5, mat="#D9CDB4", roof="green_roof"))                  # Kampung Park L6-7
    c = park.centroid
    g.add(k.trees([(c.x - 12, c.y), (c.x, c.y + 8), (c.x + 12, c.y - 2), (c.x + 4, c.y - 10)], r=3.0, z_base=27.5))
    for ref in ("w775855009", "w775855010"):                                              # seniors' flats
        fp = k.osm_footprint(ref)
        g.add(k.prism(fp, 22.5, z0=22.5, mat="#F3F0E8:2", roof="green_roof"))
    return g
