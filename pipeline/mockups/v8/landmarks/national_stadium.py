"""National Stadium, Singapore Sports Hub (2014, Arup / DP Architects).

The world's largest free-spanning dome (310 m span, 82.5 m high) over a bowl; a silver, gently ribbed shell
with a retractable centre strip. Footprint = OSM w182827369 (circular, ~317 m across).
"""
OUTLINE = "w182827369"
DOME_H = 82.5


def build(k, item):
    g = k.Group()
    fp = k.osm_footprint(OUTLINE)
    g.add(k.prism(fp, 6.0, mat="concrete", roof="concrete"))                      # podium ring / concourse
    g.add(k.shell_over(fp.buffer(-4.0), DOME_H - 6.0, z0=6.0, a=2.0, b=0.6, n=96, rings=16, mat="white_panel"))
    # retractable roof: two darker panels draped on the shell along the north-south axis
    c = fp.centroid
    xs, ys = k.np.meshgrid(k.np.linspace(-30, 30, 7), k.np.linspace(-80, 80, 17))
    pts = k.np.c_[xs.ravel() + c.x, ys.ravel() + c.y]
    z = k.shell_z(fp.buffer(-4.0), DOME_H - 6.0, pts, None, 2.0, 0.6, 6.0) + 0.6
    V = k.np.c_[pts, z]
    F = []
    for j in range(16):
        for i in range(6):
            a0 = j * 7 + i
            F += [[a0, a0 + 1, a0 + 8], [a0, a0 + 8, a0 + 7]]
    g.add(k.Part(V, k.np.array(F), "metal"))
    return g
