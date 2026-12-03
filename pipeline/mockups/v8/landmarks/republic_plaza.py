"""Republic Plaza (1995, Kisho Kurokawa) - 280 m granite and glass tower with a chamfered square plan and a
stepped, tapering crown (OSM w171999304 + parts w407705571, w46385799x).
"""
def build(k, item):
    g = k.osm_massing(["w171999304"], mat="granite", roof="metal", podium="stone",
                      skip=("w463857990", "w463857991", "w463857992"))
    core = k.osm_footprint("w407705571")
    for i, (z, inset) in enumerate(((262.0, 3.0), (268.0, 6.0), (274.0, 9.0))):
        g.add(k.prism(core.buffer(-inset, join_style="mitre"), 6.0, z, mat="granite", roof="metal"))
    return g
