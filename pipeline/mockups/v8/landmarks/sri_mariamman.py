"""Sri Mariamman Temple (1827; gopuram 1925, rebuilt in renovations) - Singapore's oldest Hindu temple: a low white
hall behind a tall, tapering, densely sculpted and brightly painted gopuram (gateway tower) on South Bridge Road,
with small domed vimanas over the shrines.  Data: OSM hall w300380459 (47 x 23 m, 10 m), compound wing w692228306,
shrine parts w692228313/16/22/25. Gopuram (~12 x 6 m base, 5 painted tiers to ~18 m + barrel crown, est.) at
the brief offset (23, -3) m on the east (street) front; tier colours are an illustrative multicolour.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

ANCHOR = dict(lon=103.845208, lat=1.282681, bearing=0)
TIERS = ["#E59A5A", "#79B9D6", "#E8879F", "#F0D06A", "#86C38F"]


def build(k, item):
    g = k.Group()
    g.add(Z.prism(k.osm_footprint("w300380459"), 9.0, mat="#F6F1E6:2", roof="#E8E0CF"))
    try:
        g.add(Z.prism(k.osm_footprint("w692228306"), 6.0, mat="#F6F1E6", roof="#E8E0CF"))
    except KeyError:
        pass
    for r in ("w692228313", "w692228316", "w692228322", "w692228325"):
        try:
            s = k.osm_footprint(r)
        except KeyError:
            continue
        c = s.centroid
        g.add(Z.prism(s, 9.5, mat="#F6F1E6"))
        g.add(k.dome(2.2, 3.5, z0=9.5, n=24, rings=6, mat="#F0C25E").move(c.x, c.y))
    gx, gy = 23.0, -3.0
    L, W, z = 12.0, 6.5, 0.0
    gp = k.Group()
    gp.add(Z.prism(k.rect(W, L), 6.0, mat="#F6F1E6", roof="#F6F1E6"))
    z = 6.0
    for i, col in enumerate(TIERS):
        w, l = W - 0.55 * (i + 1), L - 1.0 * (i + 1)
        gp.add(Z.prism(k.rect(w, l), 2.4, z, mat=col, roof=col))
        z += 2.4
    gp.add(k.cylinder(1.4, l - 0.4, 0.0, n=16, mat="#E4B44F").rotate_x(90).move(0, (l - 0.4) / 2, z))   # barrel crown
    for dy in (-l / 2 + 0.8, 0.0, l / 2 - 0.8):
        gp.add(k.cone(0.45, 0.05, 1.6, z + 1.2, n=8, mat="gold").move(0, dy))
    gp.rotate(-7.0)
    g.add(gp.move(gx, gy))
    return g
