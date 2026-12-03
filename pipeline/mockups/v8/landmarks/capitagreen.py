"""CapitaGreen (2014, Toyo Ito with RSP) - 40-storey box whose double-skin facade is about half covered in
climbing plants behind patterned glass (mottled green and silver), crowned by the red 'Sky Funnel', a calyx of
curved red steel petals that scoops wind into the building.  Data: OSM w1566865514 (tower, 242 m incl. crown)
and w1566865513 (lower wing 20-30 m); roof ~238 m and the funnel to 245 m (catalogue) - funnel shape estimated.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702


def build(k, item):
    g = k.Group()
    tw = k.osm_footprint("w1566865514").buffer(-2.0).buffer(2.0)
    g.add(Z.prism(tw, 236.0, mat="#9FBDA8:3", roof="#C2CEC6"))
    g.add(Z.prism(k.osm_footprint("w1566865513"), 10.0, 20.0, mat="glass", roof="#B9C6CF"))
    c = tw.centroid
    prof = [(5.0, 236.0), (6.5, 239.0), (9.5, 242.5), (12.0, 245.0), (11.0, 245.0), (8.5, 242.5), (5.8, 239.5),
            (4.2, 236.0)]
    for i in range(6):                                          # six petals of the calyx
        g.add(k.revolve(prof, n=10, mat="#CC4B3E", start_deg=i * 60 + 6, sweep_deg=46, smooth=True).move(c.x, c.y))
    return g
