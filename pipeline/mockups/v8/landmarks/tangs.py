"""Tangs / Tang Plaza (1982) - cream Chinese-palace-style department store with green glazed upturned eaves at the
Orchard/Scotts corner, and the square Marriott hotel tower crowned by a two-tier green pagoda roof.
Data: OSM w539668175 (podium 16 m), green eave parts w539668170/72 (roof #467852), hotel tower w160969934
(89 m + pyramidal roof). Pagoda crown proportions (two tiers to ~100 m, brief estimate) from photos.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702

CREAM = "#F1E6CC"
GREEN = "#4F9A62"


def build(k, item):
    g = k.Group()
    pod = k.osm_footprint("w539668175")
    g.add(Z.prism(pod, 15.0, mat=CREAM + ":3", roof="#D9CFB8"))
    g.add(Z.hip_roof(pod.buffer(2.5, join_style="mitre"), 15.0, pitch=38, max_h=3.5, mat=GREEN))
    g.add(Z.prism(pod.buffer(-6.0, join_style="mitre"), 4.0, 15.0, mat=CREAM, roof="#D9CFB8"))   # flat roof deck
    tw = k.osm_footprint("w160969934")
    g.add(Z.prism(tw, 72.0, 18.5, mat=CREAM + ":3", roof=CREAM))
    g.add(Z.hip_roof(tw.buffer(3.5, join_style="mitre"), 90.5, pitch=32, max_h=3.0, mat=GREEN))
    core = tw.buffer(-9.0, join_style="mitre")
    g.add(Z.prism(core, 3.0, 93.5, mat="#C9473E"))                       # red drum between the tiers
    g.add(Z.hip_roof(core.buffer(3.0, join_style="mitre"), 96.5, pitch=35, max_h=7.0, mat=GREEN))
    return g
