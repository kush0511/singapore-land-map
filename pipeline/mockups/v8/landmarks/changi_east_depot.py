"""Changi East Depot (Cross Island Line depot, under construction, ~2030) - a long WNW-ESE rail depot on the
Changi East reclamation: large workshop sheds at the west end, two long covered stabling facilities to the east,
train-wash sheds and an admin block. Renders as a white architect's model until it opens.

Data: OSM outlines (building=construction, no heights): w1463479423 Main Workshop, w1463479424 Locomotive
Workshop, w1391149242 / w1391149241 Stabling Facilities 1-2, w1463479426 Admin Building, w1463479420 /
w1463479425 train washes, w1463479427, w1463479421. Heights estimated (brief: sheds 15-25 m).
"""
ANCHOR = dict(lon=104.025447, lat=1.358718, bearing=0)
H = {"w1463479423": 22, "w1463479424": 18, "w1391149242": 14, "w1391149241": 14, "w1463479426": 24,
     "w1463479420": 9, "w1463479425": 9, "w1463479427": 10, "w1463479421": 12}


def build(k, item):
    return k.Group(*[k.prism(k.osm_footprint(r), h, mat="white", roof="white") for r, h in H.items()])
