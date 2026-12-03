"""National Museum of Singapore (1887, Henry McCallum; glass wing 2006, W Architects) - long white Neo-Palladian
range with red tile roofs on Stamford Road, a central rotunda topped by a silver-grey scaled dome, and the
2006 glass block and Glass Rotunda behind against Fort Canning Hill.
Data: OSM outline w32342169 and parts w106669384x-5x (1887 range 10 m, red roofs; glass block 10 m; Glass
Rotunda 15 m; west wing 6.4 m). Eaves raised to 12 m (OSM 10 m reads low for two tall colonial storeys, brief
est. ~14 m). Dome on drum to ~25 m (brief estimate) at the OSM dome part w1066693848.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

WALL = "#F7F4EC"
ROOF = "#B8603F"


def build(k, item):
    g = k.Group()
    for r in ("w1066693853", "w1066693850", "w1066693852", "w1066693851"):
        g.add(Z.colonial(k.osm_footprint(r), 12.0, pitch=28, max_roof=4.0, wall=WALL + ":2", roof=ROOF))
    g.add(Z.prism(k.osm_footprint("w1066693849"), 12.5, mat=WALL + ":2", roof="#D9D4C8"))
    g.add(Z.colonial(k.osm_footprint("w1066693846"), 7.0, pitch=25, max_roof=2.5, wall=WALL, roof="#A7AEB4"))
    g.add(Z.prism(k.osm_footprint("w1066693844"), 3.2, mat="#D9D4C8"))
    g.add(Z.prism(k.osm_footprint("w1066693847"), 10.0, mat="glass_clear", roof="#C7D3D9"))
    gr = k.osm_footprint("w1066693845").centroid
    g.add(k.cylinder(11.5, 15.0, n=48, mat="glass_clear").move(gr.x, gr.y))
    g.add(k.dome(11.5, 2.0, z0=15.0, n=48, rings=6, mat="#C7D3D9").move(gr.x, gr.y))
    d = k.osm_footprint("w1066693848").centroid
    g.add(k.cylinder(8.2, 4.5, 12.0, n=48, mat=WALL + ":3").move(d.x, d.y))
    g.add(k.dome(7.6, 6.5, z0=16.5, n=48, rings=12, mat="#BCC4CA").move(d.x, d.y))
    g.add(k.cylinder(1.4, 1.8, 22.8, n=16, mat=WALL).move(d.x, d.y))
    g.add(k.cone(1.6, 0.1, 1.6, 24.4, n=16, mat="#BCC4CA").move(d.x, d.y))
    return g
