"""SkyVille@Dawson, Queenstown (2015, WOHA for HDB) - a 167 m-wide wall of three linked 47-storey blocks.

White concrete grid facade, sliced by four horizontal open-air 'sky village' bands (double-height
communal gardens) and capped by a rooftop park. Data: OSM ways 440538818 / 440538815 / 408163451
(the three 47-level blocks) inside outline way/440538817; height 148 m (CTBUH; 152 m to roof features).
Sky-village band levels (every ~11 storeys) are estimates from photos; the light roof pergolas are omitted
so the open hexagonal courts stay readable.
"""
ANCHOR = dict(lon=103.809897, lat=1.295811, bearing=0)   # brief: centroid of the combined outline
BLOCKS = ["w440538818", "w440538815", "w408163451"]
H = 148.0
VOIDS = [(34.0, 40.5), (68.0, 74.5), (102.0, 108.5), (134.0, 140.5)]


def _main(p):
    return p if p.geom_type == "Polygon" else max(p.geoms, key=lambda q: q.area)


def build(k, item):
    g = k.Group()
    for ref in BLOCKS:
        fp = _main(k.osm_footprint(ref))
        z = 0.0
        for v0, v1 in VOIDS:
            g.add(k.prism(fp, v0 - z, z0=z, mat="#F3F1EB:2", roof="#DDD8CD"))
            core = _main(fp.buffer(-4.0, join_style=2))
            g.add(k.prism(core, v1 - v0, z0=v0, mat="#7DAE6A"))          # open garden band (greenery)
            z = v1
        g.add(k.prism(fp, H - z, z0=z, mat="#F3F1EB:2", roof="green_roof"))
    return g
