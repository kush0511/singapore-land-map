"""Science Centre Singapore, Jurong East (1977, Raymond Woo; Omni-Theatre 1987).

A sprawling 1970s brutalist complex: off-white concrete blocks with battered (inward-sloping) walls and
angular roof forms, plus the squat domed Omni-Theatre to the north-west and the small observatory dome.
Data: OSM relation/20505795 (outline, 4 levels) and its part relation/20505796, w462044192 (The Annexe),
w175097819 (Omni-Theatre), w736557971 (observatory). Heights estimated (brief: 4 storeys x ~4.5 m = 18 m;
Omni-Theatre ~26 m to the dome crown, est. from photos). The complex is vacated when the new Science
Centre opens (year_to is the catalogue's job, nothing hard-coded here).
"""
ANCHOR = dict(lon=103.735989, lat=1.332709, bearing=0)   # brief: OSM centroid of relation/20505795


def _main(p):
    return p if p.geom_type == "Polygon" else max(p.geoms, key=lambda q: q.area)


def build(k, item):
    g = k.Group()
    out = k.osm_footprint("r20505795")
    core = _main(k.osm_footprint("r20505796"))
    annexe = _main(k.osm_footprint("w462044192"))
    # low wings: everything in the outline that is not the main hall part
    wings = out.difference(core.buffer(0.5)).difference(annexe.buffer(0.5))
    for p in getattr(wings, "geoms", [wings]):
        if p.area > 150:
            g.add(k.tower(p.buffer(-0.5), 12.0, taper=0.93, mat="#E6E1D6:1", roof="#C9C2B4"))
    # main hall: battered walls up to 18 m, then a raised angular lantern roof
    g.add(k.tower(core, 14.0, taper=0.95, mat="#ECE8DF:1", roof="#C9C2B4"))
    # angular sawtooth roof lanterns: parallel gabled ridges across the hall (stylised folded-plate roof)
    inner = _main(core.buffer(-9.0))
    x0, y0, x1, y1 = inner.bounds
    step = 22.0
    xs = k.np.arange(x0 + step / 2, x1, step)
    for x in xs:
        strip = inner.intersection(k.rect(14.0, y1 - y0, cx=x, cy=(y0 + y1) / 2))
        for p in getattr(strip, "geoms", [strip]):
            if p.geom_type == "Polygon" and p.area > 200:
                g.add(k.roofed(p, 1.0, 5.0, "gabled", z0=14.0, mat="#DCD6CA", roof="#B4AD9F"))
    g.add(k.tower(annexe, 10.0, taper=0.94, mat="#E6E1D6:1", roof="#C9C2B4"))
    # Omni-Theatre: a squat drum base with a broad dome
    omni = _main(k.osm_footprint("w175097819"))
    c = omni.centroid
    r = (omni.area / 3.1416) ** 0.5
    g.add(k.prism(omni, 9.0, mat="#D9D6CF", roof="#C9C5BC"))
    g.add(k.dome(r * 0.82, 17.0, z0=9.0, n=64, rings=14, mat="#E9E7E2").move(c.x, c.y, 0))
    obs = _main(k.osm_footprint("w736557971"))
    oc = obs.centroid
    g.add(k.prism(obs, 6.0, mat="#E6E1D6"))
    g.add(k.dome(4.0, 4.0, z0=6.0, n=48, rings=10, mat="metal").move(oc.x, oc.y, 0))
    return g
