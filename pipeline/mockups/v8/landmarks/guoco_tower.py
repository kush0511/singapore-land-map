"""Guoco Tower (2016, SOM) - Singapore's tallest building until 2023: 30 m podium, office tower to 180 m and the
narrower Wallich Residence on top to 290 m (OSM parts w393100845 / w393100848), slim glass with vertical fins.
"""
def build(k, item):
    g = k.osm_massing(["w393100849"], mat="glass", roof="#8FA9BF", podium="glass_teal")
    return g
