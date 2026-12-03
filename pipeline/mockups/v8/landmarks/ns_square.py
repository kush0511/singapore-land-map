"""NS Square (WOHA with Populous; under construction, completion 2027) - permanent NDP venue on the former Float
site: a curved open-air ~30,000-seat grandstand bowl wrapping a flat stage deck at the water's edge, opening
south-west to the CBD skyline and MBS; low planted-roof gallery / sports blocks under the seating; no roof.
Data: OSM building envelope w1492514975 (296 x 197 m, U/L plan). Seating rake modelled as a bowl rising with
distance from the stage centre (from ~6 m to 30 m, published 25 m cantilevers; heights are estimates).
Stage deck 120 x 85 m and promenade from the project brief (estimates). Renders as a white model until open.
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import _zone_cbd as Z  # noqa: E401,E702
import numpy as np


def build(k, item):
    g = k.Group()
    env = k.osm_footprint("w1492514975")
    sx, sy = -40.0, -45.0                                  # stage centre (brief offset, est.)

    def rake(x, y):
        r = np.hypot(x - sx, y - sy)
        return np.clip(4.0 + (r - 60.0) * 0.17, 4.0, 28.0)

    g.add(Z.raked(env, rake, mat="concrete", top="#B9C0C6", step=3.0))
    stage = Z.obb(sx, sy, 120.0, 85.0, 93.0)
    g.add(Z.prism(stage.difference(env.buffer(1.0)), 2.0, mat="#D6D2C8"))
    return g
