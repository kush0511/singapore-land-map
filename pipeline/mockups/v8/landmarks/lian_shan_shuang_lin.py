"""Lian Shan Shuang Lin Monastery (Siong Lim Temple), Toa Payoh (1902-07; National Monument 1980).

An axial sequence of single-storey Hokkien halls around courtyards, each under sweeping orange-red clay-tile
half-hip roofs with ornate ridges (Hall of Celestial Kings at the entrance, Mahavira Hall behind), set in a
walled compound beside the PIE. Data: OSM building parts w330069903 (entrance hall), w330069891 (Mahavira
Hall, h 10 m), w330069892, w330069900 (h 10, roof 5), w330069886 (Guan Yin Dian), w330069902.
Smaller temple halls: OSM w330069893-w330069904, w169542539 (Cheng Huang Miao), w766655185/189.
Roof heights estimated (c. 4-6 m above 6-7 m walls). The seven-storey Dragon Light Pagoda (Long Guang Bao Ta)
sits on OSM way/330069890; its height (c. 22 m to the gold finial) is an estimate.
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_west as W  # noqa: E402

ANCHOR = dict(lon=103.857184, lat=1.330137, bearing=10)   # compound centroid, +y along the N-S axis
HALLS = [("w330069903", 6.5, 5.0), ("w330069891", 7.0, 6.0), ("w330069892", 6.0, 4.5),
         ("w330069900", 6.0, 4.5), ("w330069886", 6.0, 4.5), ("w330069902", 5.5, 4.0),
         ("w330069893", 4.5, 3.0), ("w330069894", 4.5, 3.0), ("w330069895", 4.5, 3.0), ("w330069897", 4.5, 3.0),
         ("w330069898", 5.5, 3.5), ("w330069899", 4.5, 3.0), ("w330069901", 5.5, 4.0), ("w330069904", 5.0, 3.5),
         ("w169542539", 6.0, 4.0), ("w766655185", 5.5, 3.5), ("w766655189", 5.5, 3.5)]


def _main(p):
    return p if p.geom_type == "Polygon" else max(p.geoms, key=lambda q: q.area)


def build(k, item):
    g = k.Group()
    for ref, wall, roof in HALLS:
        try:
            p = _main(k.osm_footprint(ref))
        except Exception:  # noqa: BLE001
            continue
        g.add(k.prism(p.buffer(1.0, join_style=2), 0.8, mat="granite"))
        g.add(k.roofed(p, wall, roof, "hipped", z0=0.8, mat="#C8604A", roof="#D86A3A"))
    pg = _main(k.osm_footprint("w330069890"))
    c = pg.centroid
    g.add(W.pagoda(levels=7, base_r=5.5, top_r=3.2, h=22.0, sides=8, x=c.x, y=c.y, wall="#EDE6D6", roof="#D86A3A",
                   eave=1.6, podium_h=1.2))
    return g
