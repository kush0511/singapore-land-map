"""Changi Airport Budget Terminal (2006-2012) - a plain single-storey white shed with a low pitched metal roof,
no aerobridges (passengers walked across the apron). Closed Sep 2012 and demolished for Terminal 4 (same site).

Data: brief only (no OSM object). Estimated: ~250 x 100 m on the airport grid (25 deg), 9 m walls + 3 m roof,
centred on the catalogue point. Years 2006-2012 come from the catalogue.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _zone_east as E  # noqa: E402

ANCHOR = dict(lon=103.98391, lat=1.33883, bearing=0)
CLEAR = False      # T4 (a separate spec, 2017-) occupies the site in later years


def build(k, item):
    return k.roofed(E.opoly(250, 100, 0, 0, 25), 9.0, 3.0, "gabled", mat="#EEF0F0:3", roof="#D5DADE")
