"""Jurong Town Hall (1974, Architects Team 3; National Monument 2015) - the 'ship' with a clock-tower mast.

A long 5-storey block whose upper floors step out beyond the ones below (an inverted ziggurat / ship hull
with deep sunshade overhangs), off-white exposed concrete with dark recessed glazing, plus a slim
rectangular clock tower ('mast'). Data: OSM way/96764520 (outline = widest upper floor, height 32 m).
The ground-floor setbacks per storey and the tower position (near the north-west end, the entrance side)
are estimates from photos; tower height c. 50 m (brief: most sources).
"""
ANCHOR = dict(lon=103.741853, lat=1.328743, bearing=123.6)   # +y along the block's long axis
OUTLINE = "w96764520"


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint(OUTLINE)
    fp = fp if fp.geom_type == "Polygon" else max(fp.geoms, key=lambda q: q.area)
    # inverted steps: each storey band a little wider than the one below; the top band is the OSM outline
    bands = [(0.0, 6.0, -7.5), (6.0, 12.5, -5.5), (12.5, 19.0, -3.6), (19.0, 25.5, -1.8), (25.5, 32.0, 0.0)]
    for z0, z1, inset in bands:
        p = fp.buffer(inset, join_style=2) if inset else fp
        p = p if p.geom_type == "Polygon" else max(p.geoms, key=lambda q: q.area)
        g.add(k.prism(p, z1 - z0 - 2.6, z0=z0, mat="#8C98A6"))                # recessed dark glazing band
        g.add(k.slab(p, z1, t=2.6, mat="#EEEAE1", top="#D9D3C6"))            # concrete sun-shade fascia
    # clock tower mast near the NW end of the block, rising well above the roof
    mrr = fp.minimum_rotated_rectangle
    x0, y0, x1, y1 = mrr.bounds
    tx, ty = 0.5 * (x0 + x1), y0 + 0.18 * (y1 - y0)
    g.add(k.box(4.0, 6.0, 50.0, cx=tx, cy=ty, mat="#F1EEE7", roof="#D9D3C6"))
    g.add(k.box(4.6, 6.6, 6.0, cx=tx, cy=ty, z0=40.0, mat="#E4DFD4"))          # clock-face head
    return g
