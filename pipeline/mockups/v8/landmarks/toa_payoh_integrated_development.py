"""Toa Payoh Integrated Development (TPID) - sports, community and health hub along the PIE (u/c, c. 2030).

A long, low E-W sports complex: a 10,000-seat football stadium with stands and roof canopies at the east
end, a long stacked sports building (5,000-seat hall over / with the aquatic centre and team sports hall)
facing the PIE, sheltered outdoor courts and pools, and a library + polyclinic block toward Lorong 6, with
landscaped roofs. The Town Park and its conserved Look-Out Tower (separate item) form the west third.
Data: brief site anchor (OSM way/736926088 + Town Park way/106840181; URA MP2025), part sizes / offsets /
heights are the brief's estimates from the published masterplan images (no official heights).
Under construction -> renders as a white architect's model automatically.
"""
ANCHOR = dict(lon=103.8505, lat=1.3304, bearing=92)   # +y along the E-W strip (bearing 92)


def build(k, item):
    g = k.Group()
    # brief offsets are metres east/north; with bearing 92 local +y ~ east, +x ~ south. Convert:
    def L(e, n):
        import math
        a = math.radians(92.0)
        # local x axis points to bearing 182, local y to bearing 92
        return (e * math.sin(a + math.pi / 2) + n * math.cos(a + math.pi / 2),
                e * math.sin(a) + n * math.cos(a))

    # football stadium: oval bowl of stands + roof canopy ring over them
    sx, sy = L(120, 0)
    outer = k.ellipse(65, 85, 64)
    pitch = k.ellipse(38, 55, 64)
    g.add(k.prism(outer.difference(pitch), 18.0, mat="#E8E4DB").move(sx, sy, 0))
    canopy = k.ellipse(66, 86, 64).difference(k.ellipse(46, 64, 64))
    g.add(k.slab(canopy, 30.0, t=1.5, mat="white").move(sx, sy, 0))
    for a in range(0, 360, 30):
        import math
        x, y = 62 * math.cos(math.radians(a)), 82 * math.sin(math.radians(a))
        g.add(k.box(2.0, 2.0, 28.5, cx=sx + x, cy=sy + y, mat="#E0DCD2"))
    g.add(k.prism(pitch, 0.3, mat="grass").move(sx, sy, 0))
    # stacked sports building facing the PIE
    bx, by = L(-120, -40)
    g.add(k.box(75, 230, 26.0, cx=bx, cy=by, mat="#ECE9E1:1", roof="#DAD5CA"))
    g.add(k.box(60, 150, 12.0, cx=bx + 4, cy=by + 20, z0=26.0, mat="#F2F0EA:1", roof="green_roof"))
    # sheltered courts / outdoor pools canopy
    cx_, cy_ = L(-110, 50)
    g.add(k.slab(k.rect(60, 120, cx_, cy_), 12.0, t=1.2, mat="white", top="green_roof"))
    for dx in (-26, 26):
        for dy in (-55, -18, 18, 55):
            g.add(k.box(1.5, 1.5, 10.8, cx=cx_ + dx, cy=cy_ + dy, mat="#E0DCD2"))
    # library + polyclinic block
    lx, ly = L(-240, 60)
    g.add(k.box(50, 70, 30.0, cx=lx, cy=ly, mat="#EEEBE4:2", roof="green_roof"))
    return g
