"""Sky Habitat, Bishan (2015, Moshe Safdie) - two 38-storey stepped 'pixel' towers tied by three garden sky bridges.

Data: OSM ways 672730543 (north tower) and 672730542 (south tower), both 38 levels / 133 m, with
building:parts for the stepped stacks and the three bridges (1025757358 L13-14, 1025757356 L25-26,
1025757355 L37-38). Where the OSM parts give the massing it is used directly; the terrace stepping
and the bridge decks are added from the brief (towers bulge out towards mid-height and step back in
towards the top; estimates from photos). White frame, green planted bridges and roof.
"""
ANCHOR = dict(lon=103.85187, lat=1.352272, bearing=0)   # brief: midpoint of the two tower centroids
TOWERS = ["w672730543", "w672730542"]
BRIDGES = {"w1025757358": (13, 14), "w1025757356": (25, 26), "w1025757355": (37, 38)}
LV = 133.0 / 38


def _main(p):
    return p if p.geom_type == "Polygon" else max(p.geoms, key=lambda q: q.area)


def build(k, item):
    g = k.Group()
    north, south = (_main(k.osm_footprint(r)) for r in TOWERS)
    # the north outline is a T (slab + low stepped base wing): find the 27 m slab inside it by sliding a copy
    # of the south slab across it and keeping the best overlap; the wing only rises to L9
    a = k.math.radians(102.0)
    nx, ny = -k.math.cos(a), k.math.sin(a)          # unit normal to the slab axis (bearing 102)
    best = None
    for s in k.np.linspace(-30, 30, 61):
        cand = k.affinity.translate(south, north.centroid.x - south.centroid.x + s * nx,
                                    north.centroid.y - south.centroid.y + s * ny)
        ov = cand.intersection(north).area
        if best is None or ov > best[0]:
            best = (ov, cand)
    slab_n = _main(best[1].intersection(north).buffer(0))
    wing = north.difference(slab_n.buffer(0.3))
    for p in getattr(wing, "geoms", [wing]):
        if p.area > 40:
            g.add(k.prism(p, 9 * LV, mat="#F2F0EA:2", roof="green_roof"))
    for fp in (slab_n, south):
        # 'hill' profile: narrow base, widest around L14-26, tapering terraces to the crown
        tiers = [(0, 4, -4.0), (4, 9, -2.5), (9, 14, -1.0), (14, 20, 0.0), (20, 26, 0.0),
                 (26, 30, -1.5), (30, 34, -3.0), (34, 38, -4.5)]
        for l0, l1, inset in tiers:
            p = _main(fp.buffer(inset, join_style=2)) if inset else fp
            g.add(k.prism(p, (l1 - l0) * LV, z0=l0 * LV, mat="#F2F0EA:2", roof="green_roof"))
    for ref, (l0, l1) in BRIDGES.items():
        try:
            p = _main(k.osm_footprint(ref))
        except Exception:  # noqa: BLE001
            continue
        g.add(k.prism(p, (l1 - l0) * LV, z0=(l0 - 1) * LV, mat="#E9E6DE", roof="green_roof"))
    return g
