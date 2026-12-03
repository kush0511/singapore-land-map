"""Changi Airport Control Tower (1981) - 81 m white stalk with a stacked 'layer-cake' crown of white slabs and
dark glass rings, the tallest object at the airport, just SW of Jewel.

Data: OSM w173010406 and its 12 building:parts (shaft 0-57 m; crown tiers 57-76 m alternating white concrete
#E9E4EA and dark glass #293F54; mast 76-78; finial to 81 m). Estimated: shaft drawn 7 m across (OSM core part is
5.6 m; the brief puts the visual shaft at 8-10 m incl. lift core), glass lightened ~20 % so it keeps its ink.
"""
ANCHOR = dict(lon=103.989334, lat=1.359169, bearing=0)
SCALE = {"close": 1.0}
GLASS = "#4A6680"      # OSM #293F54 lightened


def build(k, item):
    g = k.Group()
    for r in k.osm_parts("w173010406"):
        h, mh = r["h"], r["min_h"]
        if not h or r["id"] in ("w319987004",):
            continue
        dark = str(r.get("colour")).upper() == "#293F54"
        if r["id"] in ("w533598052", "w738597395"):          # mast + finial
            continue
        g.add(k.prism(r["poly"], h - mh, mh, GLASS if dark else "white", "white"))
    g.add(k.cylinder(3.5, 57.5, 0, n=24, mat="white"))                       # shaft
    g.add(k.cone(5.5, 3.5, 4.0, 0, n=24, mat="white"))                       # flared foot
    g.add(k.cylinder(1.4, 2.5, 76.0, n=16, mat="#E3D3C3"))                   # mast base
    g.add(k.cone(1.6, 0.3, 2.5, 78.5, n=16, mat="#C9B69A"))                  # finial to 81 m
    return g
