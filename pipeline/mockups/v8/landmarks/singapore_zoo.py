"""Singapore Zoo (1973), Mandai - 'open zoo' on a forested peninsula in Upper Seletar Reservoir.

From the air it is mostly canopy and water edges (drawn by the ground); the built landmarks are small. Modelled:
the entrance plaza pavilions with tall timber-brown pitched roofs (OSM w262861289, w1006761132, w1006761130,
near the 'Ticketing' node), the Shaw Foundation Amphitheatre (w246273688) and Rainforest KidzWorld amphitheatre
(w246273689) under white tensile tent roofs, and the Fragile Forest biodome (w380600768) under a mesh net.
Footprints are OSM; all heights are estimates (5-14 m, photos) - nothing here is tall.
"""
ANCHOR = dict(lon=103.794517, lat=1.403859, bearing=0)   # brief: OSM centroid of way/262885931
CLEAR = ["w262861289", "w1006761132", "w1006761130", "w246273688", "w246273689", "w380600768"]
ROOF = "#A9805A"          # dark timber / shingle roofs of the entrance pavilions
MEMBRANE = "#F4F3EE"


def build(k, item):
    g = k.Group()
    for ref in ("w262861289", "w1006761132", "w1006761130"):              # entrance plaza
        fp = k.osm_footprint(ref)
        g.add(k.roofed(fp, 5.0, 6.5, "hipped", mat="#E6D7BC", roof=ROOF))
    for ref, h in (("w246273688", 13.0), ("w246273689", 10.0)):           # amphitheatres
        fp = k.osm_footprint(ref)
        g.add(k.shell_over(fp, h - 3.0, a=1.0, b=1.0, base_h=3.0, n=48, rings=10, mat=MEMBRANE))
        g.add(k.cylinder(0.6, h + 3.0, 0.0, n=8, mat="wire_white").move(fp.centroid.x, fp.centroid.y, 0))
    ff = k.osm_footprint("w380600768")                                      # Fragile Forest biodome
    g.add(k.shell_over(ff, 8.0, a=2.0, b=0.6, base_h=6.0, n=48, rings=10, mat="#A7B0B5:4"))
    return g
