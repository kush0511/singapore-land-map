"""The Fullerton Hotel (1928, Keys & Dowdeswell; ex-General Post Office) - massive pale granite-look neoclassical
block at the Singapore River mouth with giant Doric colonnades on every facade.
Data: OSM outline w46595395 (25 m, colour #c7c3b7), central raised block w407926378 (30 m) and rooftop
'lighthouse' pavilion w407926385 (36 m). Colonnade = mullion-pattern facade band with a heavy cornice slab
(estimated proportions from photos); the 30 m block gets a low hipped glass/grey skylight roof (est.).
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

WALL = "#E2D9C6"


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint("w46595395")
    g.add(Z.prism(fp, 4.0, mat="#CFC8B8"))                                  # rusticated base
    g.add(Z.prism(fp.buffer(-0.6, join_style="mitre"), 17.0, 4.0, mat=WALL + ":3", roof=WALL))   # giant order
    g.add(Z.slab(fp.buffer(0.8, join_style="mitre"), 23.0, 2.0, mat="#E6E0D2"))                 # cornice
    g.add(Z.prism(fp.buffer(-1.5, join_style="mitre"), 2.0, 23.0, mat=WALL, roof="#C9BFAE"))   # attic to 25 m
    core = k.osm_footprint("w407926378")
    g.add(Z.prism(core, 4.0, 25.0, mat=WALL, roof="#B9B3A6"))
    g.add(Z.prism(core.buffer(-12, join_style="mitre"), 1.2, 29.0, mat="#A9B8C2"))               # atrium skylight
    lh = k.osm_footprint("w407926385")
    g.add(Z.prism(lh, 5.5, 30.0, mat="#E6E0D2:3", roof="#BB7961"))           # lighthouse pavilion
    g.add(Z.hip_roof(lh, 35.5, 20.0, 0.8, mat="#BB7961"))
    return g
