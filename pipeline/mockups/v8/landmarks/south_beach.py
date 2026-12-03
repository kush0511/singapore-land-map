"""South Beach (2015, Foster + Partners with Aedas) - two angular silver-glass towers (south: South Beach
Residences + JW Marriott, catalogue 218 m; north: South Beach Tower offices, ~165 m) linked along Beach Road by a
long, undulating environmental canopy over the conserved 1930s Beach Road Camp blocks (red-tile roofs).
Data: OSM tower outlines w427064883 / w427064886 and their parts, canopy w380512075 (280 x 102 m, roof colour
orange), conserved blocks w380512068/70/72/74. OSM part heights (113-147 m) conflict with the catalogue; tower tops
follow the brief (218 m / ~165 m, low confidence) with the facets as an upward taper. Canopy wave (10-28 m,
two crests along the 30 deg axis) estimated from photos.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702
import numpy as np

GLASS = "#B9C7D1:3"


def build(k, item):
    g = k.Group()
    for ref, h in (("w427064883", 218.0), ("w427064886", 165.0)):
        fp = k.osm_footprint(ref)
        g.add(k.tower(Z.ccw(fp), h * 0.55, taper=1.0, mat=GLASS, roof="#D3DBE0"))
        g.add(k.tower(Z.ccw(fp), h * 0.45, z0=h * 0.55, taper=0.72, steps=6, mat=GLASS, roof="#D3DBE0"))
    for r in ("w380512068", "w380512070", "w380512072", "w380512074"):
        try:
            g.add(Z.colonial(k.osm_footprint(r), 7.0, pitch=28, max_roof=3.0, wall="#F7F4EC:2", roof="#B8603F"))
        except KeyError:
            pass
    can = k.osm_footprint("w380512075")
    c = np.array(can.centroid.coords[0])
    ux, uy = np.sin(np.radians(30)), np.cos(np.radians(30))

    def wave(x, y):
        s = (x - c[0]) * ux + (y - c[1]) * uy                         # metres along Beach Road
        return 19.0 + 8.0 * np.cos(2 * np.pi * s / 140.0)

    g.add(Z.wave_slab(can, wave, t=1.2, mat="#E9A15F", top="#E3E7EA", step=4.0))
    return g
