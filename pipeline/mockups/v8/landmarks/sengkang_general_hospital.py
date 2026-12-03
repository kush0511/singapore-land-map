"""Sengkang General Hospital & Sengkang Community Hospital (2018, HOK / CPG) - a long low podium carrying three
~10-storey ward/clinic blocks (general hospital east, community hospital west, specialist clinics south), flat
roofs, multi-storey car parks around.

Data: OSM massing - building r15790672 with its podium building:parts (r15788794/6/7/8, 6-15 m) and the blocks
w547096807 (SKGH, 151 x 123 m), w547096805 (SKCH, 138 x 84 m), w547096802 (Specialist Clinic, 82 x 76 m), all
tagged 10 levels / 32 m. Hospital storeys are taller: blocks drawn at 45 m (10 x 4.5 m, brief est. 45-50 m).
"""
ANCHOR = dict(lon=103.892674, lat=1.395686, bearing=0)
BLOCKS = ["w547096807", "w547096805", "w547096802"]


def build(k, item):
    g = k.osm_massing(["r15790672"], mat="#E9ECEA:1", roof="#CDD3D0", default_h=12.0, skip=set(BLOCKS))
    for b in BLOCKS:
        g.add(k.prism(k.osm_footprint(b), 45.0, mat="#EEF1EE:2", roof="#C9D0CC"))
    return g
