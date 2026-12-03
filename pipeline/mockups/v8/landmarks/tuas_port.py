"""Tuas Port, Phase 1 (first berths Dec 2021, opened Sep 2022) - the operational part of the Tuas mega port.

The ground (land mask) already draws the reclaimed fingers; this spec adds what makes the port read as a port:
rows of ship-to-shore quay cranes along both faces of the Phase 1 basin, and perpendicular automated
container-yard blocks behind each quay.
Data: quay lines measured from the 2025 land mask (= OSM coastline way/1160983553) around the brief anchor
(OSM centroid of way/1004233257 'Tuas Mega Port'): basin between finger 1 (south face y ~ +1150..+1225 m)
and finger 2 (north face y = +446 m), x -1545..+2060 m. Phase 2 Finger 3 (south of finger 2) is a separate
item (tuas_port_phase2_finger3).
Estimated: crane count and spacing (one per ~130 m of quay, ~42 cranes in all),
crane height 55 m frame with a 60 m outreach boom (typical super-post-Panamax STS; brief says 'low confidence'),
yard blocks drawn as 105 m bands of several ASC blocks (pitch 150 m), 13 m (5 high) in muted container colours.
LM_XY island 1.0: the site is 4 km across; enlarging the plan would push the cranes off the quay walls.
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_west as W  # noqa: E402

ANCHOR = dict(lon=103.631264, lat=1.234099, bearing=0)
LM_XY = {"island": 1.0}
CLEAR = False          # keep the OSM port buildings (gateway, transport hub) drawn by the generic city

CRANE = dict(h=55.0, gauge=30.0, width=26.0, boom_out=58.0, boom_back=22.0, mat="#86A9C8", house="white")
COLS = ["#D88A72", "#8FB0D2", "#E6BC7A", "#A9C79F", "#CFC8BC"]


def yard(k, x0, x1, y0, y1, pitch=150.0, w=105.0, h=13.0, gap=40.0):
    """container stacks: each box stands for a pair of ASC blocks; split once along its length by a cross road"""
    g = k.Group()
    n = int((x1 - x0) // pitch)
    ym = (y0 + y1) / 2
    for i in range(n):
        cx = x0 + (i + 0.5) * pitch
        c = COLS[i % len(COLS)]
        for a, b in ((y0, ym - gap / 2), (ym + gap / 2, y1)):
            g.add(k.box(w, b - a, h, cx=cx, cy=(a + b) / 2, mat=c, roof=c))
    return g


def build(k, item):
    g = k.Group()
    # finger 2, north face (water to the north = left of eastward travel)
    g.add(W.quay_cranes(k.np.array([[-1450.0, 446.0 - 8], [2000.0, 446.0 - 8]]), spacing=130.0, water_side=+1,
                        **CRANE))
    # finger 1, south face (water to the south = right of eastward travel)
    g.add(W.quay_cranes(k.np.array([[-1450.0, 1192.0 + 8], [650.0, 1145.0 + 8]]), spacing=130.0, water_side=-1,
                        **CRANE))
    # automated yard blocks, perpendicular to the quays, behind a ~90 m apron
    g.add(yard(k, -1400.0, 1950.0, -420.0, 300.0))
    g.add(yard(k, -1400.0, 600.0, 1300.0, 2120.0))
    return g
