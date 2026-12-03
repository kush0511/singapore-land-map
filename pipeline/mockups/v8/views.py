"""Camera / scene presets for v8 renders.

All map views use an orthographic camera at a fixed elevation (40-42 deg) looking along bearing AZIM (335 deg).
  azim      compass bearing of the look direction (0 = north, negative = west of north)
  lm_xy_must plan enlargement for the view's must-show landmarks (qa/must_show.json)
  width_m   ground width across the frame (metres)          elev     camera elevation (deg)
  zx        vertical exaggeration applied to EVERYTHING (one honest height scale per view)
  lm_xy     plan enlargement of catalogue landmarks about their anchor (1 = true size; island icons > 1)
  clip      'oval' cuts the land into a board piece (close-ups: keeps the UI corners open sea) or None
  detail    'close' | 'island': building simplification, tree size/spacing, facade band spacing
"""
import math

W, H = 2400, 1350


def zx_from_vk(width_m, elev, vk):
    """v6/v7 used 'vk' px per metre of height; same look in a true ortho camera = this z-exaggeration"""
    k = W / width_m
    return vk / (k * math.cos(math.radians(elev)))


AZIM = -25.0   # camera looks along bearing 335 deg (NNW) in every map view: see the note below

# Why -25: the MBS tower row runs along bearing ~24.5 deg, so a due-north camera sees it almost end-on (the three
# towers stack into one).  At -25 the view meets the row at ~50 deg: a 3/4 view with the SkyPark ship and all three
# towers readable, the Esplanade shells and the Gardens domes stop overlapping MBS, and the island's long axis
# (WSW-ENE) still fits the 16:9 frame.  Sun stays at 215 deg, so shadows fall away from the viewer (to the NE/N).

# whole island, framed so all of Tekong plus a margin of sea fits and the UI corners (menu top-left, key top-right,
# event card bottom-right) stay open sea / ghosted Johor: land spans ~6-90 % of the width, ~23-74 % of the height
ISLAND = dict(lon=103.843, lat=1.352, width_m=68000, elev=40, azim=AZIM, zx=3.5, lm_xy=1.9, lm_xy_must=3.2,
              clip=None, detail="island", slab_m=420.0,
              # view-level icon boosts (win over a spec's LM_XY): the Gardens domes must read next to MBS
              lm_xy_extra={"flower_dome": 3.2, "cloud_forest": 3.2, "artscience_museum": 2.4})

MASTER_PLAN = {2003: "MP2003", 2008: "MP2008", 2014: "MP2014", 2019: "MP2019", 2025: "MP2025", 2030: "MP2025",
               "far": "MP2025"}
ERA_LABEL = {2030: "2030", "far": "2040s\u201350s"}


def _close(lon, lat, width_m, vk, label, district, **kw):
    """a district board (oval) at the v7 centre / width / height scale, looking along AZIM"""
    base = dict(lon=lon, lat=lat, width_m=width_m, elev=42, azim=AZIM, zx=round(zx_from_vk(width_m, 42, vk), 3),
                lm_xy=1.0, clip="oval", clip_dy=-0.03, oval_ab=(0.405, 0.315), detail="close",
                slab_m=round(80.0 * width_m / 5200, 1), label=label, district=district)
    base.update(kw)
    return base


DISTRICTS = {
    "marina": _close(103.8555, 1.2855, 5200, 0.5, "Marina Bay & CBD", "marina"),
    "civic": _close(103.8405, 1.2995, 5200, 0.5, "Orchard & civic district", "civic"),
    "sentosa": _close(103.8270, 1.2630, 8600, 0.45, "Sentosa, HarbourFront & the Greater Southern Waterfront",
                      "sentosa"),
    "jld": _close(103.7380, 1.3375, 6000, 0.5, "Jurong Lake District", "jld"),
    "kallang": _close(103.8740, 1.3055, 5200, 0.5, "Kallang", "kallang"),
    "paya_lebar": _close(103.9055, 1.3445, 8000, 0.45, "Paya Lebar", "paya_lebar"),
    # reframed (QA R4): the board must hold Jewel, the terminals, T5, Changi Naval Base and the Tekong polder
    # (Tekong ~92 % on the board, so no separate tekong view)
    "changi": _close(104.0170, 1.3730, 23000, 0.3, "Changi & Tekong", "changi"),
    # reframed (QA R4): Tuas Port (south) to the Second Link (north), Tuas Nexus and the desalination plants
    "tuas": _close(103.6320, 1.2960, 24000, 0.3, "Tuas", "tuas"),
    "punggol": _close(103.9050, 1.4055, 7000, 0.45, "Punggol", "punggol"),
    "mandai": _close(103.7850, 1.4230, 10000, 0.4, "Mandai, Kranji & Woodlands", "mandai"),
}

VIEWS = {}
for _y in (2003, 2008, 2014, 2019, 2025, 2030, "far"):
    VIEWS[f"v8_island_{_y}"] = dict(ISLAND, year=_y, era=_y, label="Whole island", district=None,
                                    master_plan=MASTER_PLAN[_y], title=f"Singapore, {ERA_LABEL.get(_y, _y)}")
for _d, _v in DISTRICTS.items():
    VIEWS[f"v8_{_d}_now"] = dict(_v, year=2025, era=2025, master_plan="MP2025", title=f"{_v['label']}, 2025")
    VIEWS[f"v8_{_d}_future"] = dict(_v, year="far", era="far", master_plan="MP2025",
                                    title=f"{_v['label']}, plans to the 2050s")
# round-1/2 names kept as aliases (not rendered by default)
ALIASES = {"marina_2025": "v8_marina_now", "island_2025": "v8_island_2025", "island_2014": "v8_island_2014",
           "island_2003": "v8_island_2003"}


def preview_view(lon, lat, width_m=700.0, year=2025):
    """map-camera close-up around one landmark (the 'in context' panel of a preview sheet)"""
    return dict(year=year, lon=lon, lat=lat, width_m=width_m, elev=42, azim=AZIM, zx=VIEWS["v8_marina_now"]["zx"], lm_xy=1.0,
                clip="oval", clip_dy=0.0, detail="close", slab_m=8.0, title="context", w=1200, h=900,
                oval_ab=(0.46, 0.40))
