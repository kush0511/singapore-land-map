"""Resorts World Sentosa (2010, Michael Graves & Associates / DP Architects) - the hotel and casino cluster on
Sentosa's north shore opposite VivoCity: the square, crowned Crockfords Tower in the middle (casino below ground),
Hotel Michael's long stepped slab to the east, Hotel Ora (ex-Festive) and The Laurus (ex-Hard Rock) to the north,
Equarius in the west by the forest, joined by the white canopy streets of The Forum and Festive Walk.

Data: OSM 3D parts for every hotel - Crockfords w171984332 (parts incl. the 30-45 m metal crown w320480478),
Hotel Michael w116818193 (8 parts, 12-20 levels, colours #dcd7d8 / #90a29e), Hotel Ora w171984330 (7 levels),
The Laurus w108576080 (5 levels), Equarius w485309547 (7 levels, gabled); canopies The Forum w116818204 and
Festive Walk w116818084 (building=roof); Resorts World Theatre w172008292 (grass roof). Levels -> metres at the
kit's 3.2 m. Universal Studios and the Singapore Oceanarium are separate items.
Estimated: canopy height (14 m), theatre height (15 m), Crockfords podium colour, Ora / Laurus colours.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_south as Z  # noqa: E401,E702

ANCHOR = dict(lon=103.819561, lat=1.255479, bearing=0)     # brief: centroid of Crockfords Tower
HOTELS = [  # (outline, wall, roof, default height)
    ("w171984332", "#E9D6BA:2", "#8F99A3", 30.0),     # Crockfords Tower: cream with a grey metal crown
    ("w116818193", "#DCD7D8:1", "#90A29E", 40.0),     # Hotel Michael
    ("w171984330", "#EFE6DA:1", "#B4B7B1", 22.4),     # Hotel Ora
    ("w108576080", "#E4E4E0:1", "#7F9184", 21.0),     # The Laurus
    ("w485309547", "#E1D8D8:1", "#A7ADB3", 22.4),     # Equarius
]
CANOPIES = ["w116818204", "w116818084"]


def build(k, item):
    g = k.Group()
    for ref, wall, roof, dh in HOTELS:
        m = Z.massing(k, [ref], mat=wall, roof=roof, default_h=dh, skip=("w320480478",))
        if not m.nf:
            m = k.Group(k.prism(k.osm_footprint(ref), dh, mat=wall, roof=roof))
        g.add(m)
    # Crockfords crown: OSM part w320480478 (30-45 m, roof:shape dome) in grey metal (#737d87 lightened)
    try:
        cr = k.osm_footprint("w320480478")
        g.add(k.roofed(cr, 4.0, 11.0, "dome", 30.0, mat="#E9D6BA", roof="#8F99A3"))
    except KeyError:
        pass
    # white membrane / glass canopy streets
    for ref in CANOPIES:
        try:
            fp = k.osm_footprint(ref)
        except KeyError:
            continue
        g.add(k.slab(fp, 14.0, 1.2, mat="#EDEBE6", top="#F4F2EC"))
        for p in [fp.exterior.interpolate(t, normalized=True) for t in k.np.linspace(0, 1, 18, endpoint=False)]:
            g.add(k.cylinder(0.5, 12.8, 0, n=8, mat="wire_white").move(p.x, p.y, 0))
    try:
        g.add(k.prism(k.osm_footprint("w172008292"), 15.0, mat="#D6D2C8", roof="green_roof"))   # theatre
    except KeyError:
        pass
    return g
