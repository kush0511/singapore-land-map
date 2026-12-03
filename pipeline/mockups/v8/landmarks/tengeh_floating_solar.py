"""Tengeh Reservoir floating solar farm (PUB / Sembcorp, opened 14 Jul 2021, 60 MWp) - ten dark-blue PV
'islands' covering much of Tengeh Reservoir near Tuas, one of the world's largest inland floating PV farms.

Data: the ten raft outlines are the members of OSM relation/22181727 (38 ha mapped; PUB quotes 45 ha).
Drawn as thin dark-navy slabs a metre proud of the reservoir, with a pale walkway grid every ~60 m.
Estimated: raft thickness and walkway spacing.
"""
ANCHOR = dict(lon=103.644525, lat=1.348297, bearing=0)
LM_XY = {"island": 1.0}       # the rafts must stay inside the reservoir banks
PV = "#3F5F8C"


def build(k, item):
    from kit.osmdb import Named
    rafts = k.frame.geom_to_local(Named.get().geometry("r22181727"))
    g = k.Group()
    for p in getattr(rafts, "geoms", [rafts]):
        if p.area < 500:
            continue
        g.add(k.slab(p, 1.0, t=1.0, mat=PV, top=PV))
    # walkway grid on the long axis (bearing ~139 deg) - pale lines that give the PV texture at close range
    x0, y0, x1, y1 = rafts.bounds
    lines = []
    for d in k.np.arange(-1200, 1200, 60.0):
        a = k.np.radians(139.0)
        u = k.np.array([k.np.sin(a), k.np.cos(a)])           # along the long axis
        nrm = k.np.array([u[1], -u[0]])
        c = k.np.array([(x0 + x1) / 2, (y0 + y1) / 2]) + nrm * d
        lines.append(k.shapely.LineString([c - u * 1500, c + u * 1500]).buffer(1.5))
    grid = k.shapely.unary_union(lines).intersection(rafts.buffer(-2))
    for p in getattr(grid, "geoms", [grid]):
        if p.geom_type == "Polygon" and p.area > 20:
            g.add(k.slab(p, 1.15, t=0.2, mat="#D9DEE4", top="#D9DEE4"))
    return g
