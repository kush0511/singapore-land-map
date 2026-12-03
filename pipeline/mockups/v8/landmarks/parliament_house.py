"""Parliament House (1999, PWD/CPG) - low slate-grey granite modern-classical blocks with a colonnade of square
piers, and the Chamber block crowned by a faceted prism (pyramidal) pinnacle; includes the restored white
1867 colonial building (Secretariat) with a hipped roof.
Data: OSM w474991675 Front Hall, w474991677 Chamber, w474991678 Secretariat (all 15 m), w474991676 Hallpike
Public Hall (tagged 1 m - wrong; drawn as a 9 m colonial block, est.). Pinnacle base ~28 m square and tip ~30 m
are estimates from photos. Granite drawn a lightened grey so it keeps its ink outline.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

GRANITE = "#A2A7AC"


def build(k, item):
    g = k.Group()
    fh = k.osm_footprint("w474991675")
    g.add(Z.prism(fh, 15.0, mat=GRANITE + ":3", roof="#B9BDC0"))
    ch = k.osm_footprint("w474991677")
    g.add(Z.prism(ch, 15.0, mat=GRANITE + ":3", roof="#B9BDC0"))
    c = ch.centroid
    sq = Z.obb(c.x, c.y, 26.0, 26.0, 36.0)
    g.add(Z.prism(sq, 1.5, 15.0, mat=GRANITE))
    g.add(Z.pyramid(sq, 16.5, 13.5, mat="#C4CCD2"))
    g.add(Z.colonial(k.osm_footprint("w474991678"), 11.0, pitch=30, max_roof=4.0, wall="#F5F1E6:2",
                     roof="#B5603F"))
    g.add(Z.colonial(k.osm_footprint("w474991676"), 8.0, pitch=30, max_roof=3.5, wall="#F5F1E6:2",
                     roof="#B5603F"))
    return g
