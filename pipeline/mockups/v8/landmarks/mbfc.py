"""Marina Bay Financial Centre (2010-2013, KPF) - OSM 3D massing, reference for 'CBD tower via OSM parts'.
Three office towers (245 m tagged) + Marina Bay Residences / Suites on a 2-4 storey podium; dark blue-grey glass.
"""
SITE = ["w728243729", "w509003525", "w116905041", "w116905040", "w116905042"]


def build(k, item):
    return k.osm_massing(SITE, mat="glass_dark", roof="#7E92A6", podium="glass", default_h=30.0)
