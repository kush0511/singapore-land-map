"""The Float @ Marina Bay (2007-2023) - the world's largest floating stage: a flat 120 x 83 m steel pontoon on
Marina Bay with a 27,000-seat raked grandstand on the shore behind it, facing the CBD skyline; NDP venue
2007-2022, demolished 2023 for NS Square.  Data: brief (Wikipedia platform size, bearing 93; platform offset
(0, -90) m and a ~250 x 50 m grandstand at (0, 10) m from the site anchor are estimates from aerial photos).
Grandstand rises from ~2 m at the water side to 12 m at the back.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

ANCHOR = dict(lon=103.858898, lat=1.288625, bearing=93)    # +y along 93 deg (east), +x = south


def build(k, item):
    g = k.Group()
    # local frame: bearing 93 -> +y points east, +x points south
    deck = k.box(83.0, 120.0, 1.4, cx=90.0, cy=0.0, mat="#A7AEB5", roof="#B9C0C6")
    g.add(deck)
    g.add(k.box(36.0, 60.0, 0.3, cx=90.0, cy=0.0, z0=1.4, mat="#D46A5E"))           # NDP stage marking
    st = Z.wedge(250.0, 50.0, 2.0, 12.0, mat="#C9CDD2", top="#8FA3B8")
    st.rotate(90)                          # wedge front (low side) faces +x = south, towards the water
    g.add(st.move(-10.0, 0.0))
    for s in (-1, 1):                      # roof canopies over the two ends of the stand
        g.add(Z.slab(k.rect(30.0, 60.0, -12.0, s * 95.0), 16.0, 1.0, mat="white"))
    return g
