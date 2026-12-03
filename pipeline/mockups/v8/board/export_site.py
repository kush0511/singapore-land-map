"""Export the data the static website needs (site/data/...) from the v8 pipeline and the deep-zoom tile renderer.

All map geometry is in full-resolution pyramid pixels (38400 x 21600, tiles/projection.json), ground level.

  data/views.json         eras, scrub years, projection (lon/lat -> px, per-level height offsets), the 10 district
                          close-ups as zoom presets, and the 27 flat renders (library)
  data/events.json        timeline events with tier (1-3), kind, zoom band, pin and fly-to box. Source:
                          data/catalog/timeline_v3.csv when it exists, else the v2 timeline (board/build_timeline.py ->
                          build/events.json) with PROVISIONAL tiers derived from category and title
  data/changes/
    step_<A>_<B>.json     everything that changes between two consecutive eras, year by year: land gained (clustered,
                          with the old-shore point it grows from and a place name), land lost, the previous year's
                          shoreline near new land (dashed ghost), structures added (silhouette, footprint, year, tier)
                          and removed (silhouette in era A), planned land for 2030 / far
    pixels_<A>_<B>.json   the renderer's pixels[] layer: every visible difference between the two eras (safety mask
                          for the Master Plan year's materialise phase)
    zoning_capture_<A>_<B>.json + _field.png
                          zoning captures per Master Plan pair (INTERACTION_V2 §6 contract). Copied from
                          tiles/changes/ when the zoning workstream's files exist, else a provisional prototype
                          (board/zoning_capture_proto.py)
    event_geom.json       per event: highlight silhouettes, removed silhouettes and reclamation patches
    index.json            file list
  data/landmarks.json     the landmark library grid

usage: uv run --project mockups/v8 python -I mockups/v8/board/export_site.py <site_dir>
"""
from __future__ import annotations

import csv
import json
import math
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import shapely
from pyproj import Transformer
from shapely.affinity import affine_transform
from shapely.geometry import LineString, MultiLineString, Point, Polygon
from shapely.ops import nearest_points, transform as shp_transform, unary_union

HERE = Path(__file__).resolve().parent
V8 = HERE.parent
ROOT = V8.parents[1]
R = V8 / "renders"
TILES = V8 / "tiles"
TCH = TILES / "changes"
sys.path.insert(0, str(V8))
sys.path.insert(0, str(HERE))
from views import VIEWS  # noqa: E402
from pipeline.catalog import load_items  # noqa: E402
import zoning_capture_proto  # noqa: E402

TO3414 = Transformer.from_crs(4326, 3414, always_xy=True)
ERAS = ["2003", "2008", "2014", "2019", "2025", "2030", "far"]
ERA_YEAR = {"2003": 2003, "2008": 2008, "2014": 2014, "2019": 2019, "2025": 2025, "2030": 2030, "far": 2040}
ERA_LABEL = {"far": "2040s–50s"}
MP_ERAS = {"2003": "MP2003", "2008": "MP2008", "2014": "MP2014", "2019": "MP2019", "2025": "MP2025",
           "2030": "MP2025", "far": "MP2025"}
GROUP_COL = {"Residential": "#E9B949", "Commercial & mixed-use": "#5E9BE0", "Industrial & business": "#9D7BD0",
             "Port & airport": "#7F8DA3", "Institutional": "#E2788A", "Defence (Special Use)": "#8C935C",
             "Reserve site (use undetermined)": "#A89F8C", "Parks & open space": "#5FAE45",
             "Sports & recreation (incl. golf)": "#93B83A", "Waterbody": "#2F8FC0", "Utility": "#7C8794",
             "Agriculture": "#A3B84F", "Cemetery": "#7E9471", "Transport (roads, rail, depots)": "#9A9A9A",
             "Not zoned (sea / outside plan)": "#3FA4CC"}
GROUP_SHORT = {"Residential": "Homes", "Commercial & mixed-use": "Offices & shops", "Industrial & business": "Industry",
               "Port & airport": "Port & airport", "Institutional": "Schools & civic", "Defence (Special Use)": "Defence",
               "Reserve site (use undetermined)": "Reserve", "Parks & open space": "Parks",
               "Sports & recreation (incl. golf)": "Sports & golf", "Waterbody": "Water", "Utility": "Utilities",
               "Agriculture": "Farms", "Cemetery": "Cemetery", "Transport (roads, rail, depots)": "Roads & rail",
               "Not zoned (sea / outside plan)": "Sea"}

# a small gazetteer for naming changes (approximate centres; provisional, for card and flag labels only)
PLACES = {
    "Tuas": (103.636, 1.300), "Tuas Port": (103.615, 1.265), "Tuas View": (103.625, 1.320), "Jurong Island": (103.705, 1.265),
    "Pioneer": (103.690, 1.320), "Boon Lay": (103.705, 1.340), "Jurong West": (103.705, 1.350),
    "Jurong East": (103.740, 1.335), "Jurong Lake": (103.727, 1.341), "Tengah": (103.725, 1.365),
    "Bukit Batok": (103.750, 1.355), "Choa Chu Kang": (103.745, 1.385), "Lim Chu Kang": (103.710, 1.420),
    "Kranji": (103.755, 1.425), "Sungei Kadut": (103.750, 1.410), "Woodlands": (103.787, 1.437),
    "Sembawang": (103.820, 1.450), "Yishun": (103.835, 1.425), "Mandai": (103.790, 1.405),
    "Seletar": (103.870, 1.415), "Sengkang": (103.895, 1.392), "Punggol": (103.905, 1.405),
    "Pasir Ris": (103.950, 1.373), "Tampines": (103.945, 1.352), "Changi": (103.985, 1.360),
    "Changi East": (104.020, 1.340), "Changi Airport": (103.990, 1.355), "Bedok": (103.930, 1.325),
    "East Coast": (103.920, 1.303), "Marine Parade": (103.905, 1.302), "Paya Lebar": (103.895, 1.355),
    "Hougang": (103.890, 1.372), "Serangoon": (103.870, 1.355), "Ang Mo Kio": (103.845, 1.370),
    "Bishan": (103.845, 1.352), "Toa Payoh": (103.850, 1.335), "Geylang": (103.885, 1.318),
    "Kallang": (103.870, 1.310), "Novena": (103.840, 1.320), "Bukit Timah": (103.790, 1.335),
    "Central Catchment": (103.810, 1.370), "Clementi": (103.765, 1.315), "Queenstown": (103.795, 1.295),
    "Pasir Panjang": (103.770, 1.280), "Bukit Merah": (103.820, 1.280), "Keppel": (103.835, 1.270),
    "Tanjong Pagar": (103.845, 1.270), "Downtown": (103.852, 1.282), "Orchard": (103.832, 1.304),
    "Marina Bay": (103.858, 1.283), "Marina South": (103.865, 1.272), "Marina East": (103.880, 1.290),
    "Sentosa": (103.830, 1.250), "Pulau Brani": (103.840, 1.260), "Southern Islands": (103.760, 1.215),
    "Semakau": (103.765, 1.205), "Pulau Bukom": (103.775, 1.235), "Pulau Tekong": (104.050, 1.410),
    "Pulau Ubin": (103.960, 1.410), "Coney Island": (103.920, 1.410), "Tanah Merah": (103.960, 1.320),
}


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))
    return path.stat().st_size


def jl(p):
    return json.loads(Path(p).read_text())


PROJ = jl(TILES / "projection.json")
Q = PROJ["lonlat_to_px_quadratic"]["coef"]
PX2M = PROJ["px_to_ground_3414"]["matrix"]
M2PX = PROJ["ground_3414_to_px"]["matrix"]
AREA_M2_PER_PX = abs(PX2M[0][0] * PX2M[1][1] - PX2M[0][1] * PX2M[1][0])


def ll2px(lon, lat):
    t = [lon, lat, 1.0, lon * lon, lon * lat, lat * lat]
    return [sum(c * v for c, v in zip(Q[0], t)), sum(c * v for c, v in zip(Q[1], t))]


def lonlat_geom_to_3414(g):
    return shp_transform(lambda x, y, z=None: TO3414.transform(x, y), g)


PLACE_PX = {k: ll2px(*v) for k, v in PLACES.items()}


def place_of(x, y):
    return min(PLACE_PX, key=lambda k: (PLACE_PX[k][0] - x) ** 2 + ((PLACE_PX[k][1] - y) / 0.64) ** 2)


def poly(geom):
    """renderer multipolygon (list of polygons, each a list of flat rings) -> shapely (px)"""
    ps = []
    for p in geom or []:
        rr = [np.asarray(r, float).reshape(-1, 2) for r in p if len(r) >= 6]
        if rr:
            ps.append(shapely.make_valid(Polygon(rr[0], rr[1:])).buffer(0))
    return shapely.make_valid(unary_union(ps)).buffer(0) if ps else Polygon()


def flat(g, tol=1.5, min_area=0.0):
    out = []
    if tol:
        g = g.simplify(tol)
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.is_empty or p.area < min_area:
            continue
        rr = [[int(round(v)) for xy in r.coords[:-1] for v in xy] for r in [p.exterior, *p.interiors]
              if len(r.coords) >= 4]
        if rr:
            out.append(rr)
    return out


def flat_lines(g, tol=1.5):
    out = []
    for ln in getattr(g, "geoms", [g]):
        if ln.geom_type != "LineString" or ln.length < 20:
            continue
        ln = ln.simplify(tol)
        out.append([int(round(v)) for xy in ln.coords for v in xy])
    return out


def ha(g):
    return g.area * AREA_M2_PER_PX / 1e4


def clusters(g, join=10.0):
    """split a (multi)polygon into clusters of pieces closer than `join` px"""
    if g.is_empty:
        return []
    merged = g.buffer(join).buffer(-join)
    merged = unary_union([merged, g])
    return [p for p in getattr(merged, "geoms", [merged]) if p.geom_type == "Polygon" and not p.is_empty]


def lines_of(coast):
    ls = []
    for ln in coast or []:
        a = np.asarray(ln, float).reshape(-1, 2)
        if len(a) >= 2:
            ls.append(LineString(a))
    return MultiLineString(ls) if ls else MultiLineString()


# ---------------------------------------------------------------------------------------------------- events

POLICY_RX = re.compile(r"\b(announc|unveil|gazett|exhibit|ban|bans|agreement|ITLOS|settle|law passed|code of practice|"
                       r"goal|studied|study|pushed|sets|set:|launched|acquired|chosen|terminated|plans? |breaks ground|"
                       r"construction starts|alignment|NDR|leases|review|proposed|targets|to open around|moved to)",
                       re.I)
TIER1_ITEMS = {"marina_bay_sands", "gardens_by_the_bay", "jewel_changi", "marina_barrage", "national_stadium",
               "changi_t3", "changi_t4", "changi_t5", "tuas_port", "singapore_flyer", "universal_studios",
               "tengah_forest_town", "punggol_digital_district", "jurong_island", "tekong_polder",
               "long_island_east_coast", "changi_3rs", "paya_lebar_air_base_new_town", "new_western_island",
               "city_terminals_waterfront", "greater_southern_waterfront", "tuas_port_phase2_finger3",
               "tuas_port_phase3_4", "changi_east_industrial_zone", "punggol_waterway_park", "bidadari_estate",
               "pasir_panjang_terminal", "jurong_lake_district", "changi_air_base_east_new_runway"}


def provisional_tier(e, patch_ha):
    t, c = e["t"], e["c"]
    if re.search(r"Master Plan \d{4} gazetted|Land area", t):
        return 1
    if c == "transport":
        if re.search(r"\bstation opens\b|\bstation\b.*\bopens\b", t, re.I):
            return 3
        if re.search(r"(Line|Extension|LRT|Corridor|Expressway|RTS).*(open|extended)", t):
            return 1 if re.search(r"Line|RTS", t) else 2
        return 2
    if c == "reclamation":
        return 1 if patch_ha >= 100 or set(e["items"]) & TIER1_ITEMS else 2
    if set(e["items"]) & TIER1_ITEMS and c != "announcement":
        return 1
    if c in ("zoning_plan",) and patch_ha >= 200:
        return 1
    if c in ("utility", "nature", "demolition_closure") and not re.search(r"Barrage|reservoir|Reservoir", t):
        return 3 if c != "nature" or not re.search(r"park|Park|reserve|Reserve", t) else 2
    return 2


def kind_of(e):
    c, t = e["c"], e["t"]
    if c == "announcement" or (c in ("zoning_plan", "reclamation", "transport", "port_airport", "housing")
                               and POLICY_RX.search(t) and not re.search(r"\bopens\b|completes|completed", t)):
        return "policy"
    return {"reclamation": "land", "zoning_plan": "zoning", "transport": "network", "nature": "nature",
            "demolition_closure": "loss"}.get(c, "structure")


def scrub_year(y):
    return y if y <= 2030 else ERA_YEAR["far"]


# ---------------------------------------------------------------------------------------------------- main

def main(site):
    site = Path(site)
    out = site / "data"
    ch = out / "changes"
    if ch.exists():
        shutil.rmtree(ch)
    ch.mkdir(parents=True)
    sizes = {}
    items_cat = {r["id"]: r for r in load_items(ROOT)}
    J = {n: jl(R / f"{n}.json") for n in VIEWS if (R / f"{n}.json").exists()}
    IT = {e: jl(TCH / f"items_{e}.json")["items"] for e in ERAS}
    LY = jl(TCH / "land_yearly.json")
    REC = {p["id"]: p for p in jl(TCH / "reclamation.json")["patches"]}
    rev = {e["id"]: e for e in jl(TCH / "events.json")["events"]}

    # ---------------------------------------------------------------- events (+ item tiers)
    v2 = jl(V8 / "build" / "events.json")
    v3p = ROOT / "data" / "catalog" / "timeline_v3.csv"
    rows, egeom = [], {}
    item_tier = {}
    source = "timeline_v2 + provisional tiers (category / title rules)"

    def geom_for(eid, item_ids=None, patch_ids=None, era=None):
        r = rev.get(eid)
        if r is None and not (item_ids or patch_ids):
            return None, None, None
        era = (r or {}).get("era") or era
        iids = list((r or {}).get("items") or []) or list(item_ids or [])
        pids = list((r or {}).get("patches") or []) or list(patch_ids or [])
        g = dict(items=[], rem=[], patches=[])
        for i in iids:
            it = IT.get(era, {}).get(i)
            if it and it.get("sil"):
                g["items"].append(dict(id=i, name=it["name"], sil=it["sil"], foot=it.get("foot"), bbox=it["bbox"],
                                       anchor=it["anchor"]))
        rera = (r or {}).get("items_removed_era")
        for i in (r or {}).get("items_removed") or []:
            it = IT.get(rera, {}).get(i)
            if it and it.get("sil"):
                g["rem"].append(dict(id=i, name=it["name"], sil=it["sil"], bbox=it["bbox"], anchor=it["anchor"]))
        tot = 0.0
        for pid in pids:
            p = REC.get(pid)
            if p and p["change"] == "gain":
                gg = poly(p["geom"])
                c = gg.centroid
                tot += float(p["area_ha"])
                g["patches"].append(dict(id=pid, y=int(p["first_year"]), ha=round(float(p["area_ha"]), 1),
                                         rings=flat(gg, 2), c=[int(c.x), int(c.y)], bbox=p["bbox"]))
        pin = (r or {}).get("pin")
        bbox = (r or {}).get("bbox")
        has = g["items"] or g["rem"] or g["patches"]
        return (g if has else None), pin, bbox if (has or pin) else None

    if v3p.exists():
        source = "timeline_v3"
        v2c = {e["id"]: e for e in v2}
        KIND_CAT = {"land": "reclamation", "zoning": "zoning_plan", "network": "transport", "nature": "nature",
                    "loss": "demolition_closure", "policy": "announcement", "structure": "landmark_open"}
        with v3p.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                y = int(float(r["year"]))
                sp = lambda k: [s.strip() for s in re.split(r"[;|]", r.get(k) or "") if s.strip()]  # noqa: E731
                base = v2c.get(r["id"], {})
                era = ERAS[min(i for i, e in enumerate(ERAS) if ERA_YEAR[e] >= scrub_year(y))]
                station = bool(r.get("parent_id")) and r.get("kind") == "network" and r["id"].startswith("stn_")
                if station:
                    g, pin, bbox = None, None, None
                else:
                    g, pin, bbox = geom_for(r["id"], sp("item_ids"), sp("patch_ids"), era)
                lon = float(r["lon"]) if r.get("lon") else (base.get("lon") if base.get("pin") else None)
                lat = float(r["lat"]) if r.get("lat") else (base.get("lat") if base.get("pin") else None)
                if pin is None and lon is not None:
                    pin = [int(v) for v in ll2px(lon, lat)]
                    if bbox is None:
                        bbox = [pin[0] - 300, pin[1] - 300, pin[0] + 300, pin[1] + 300]
                if g:
                    egeom[r["id"]] = g
                tier = int(r.get("tier") or 2)
                if not station:
                    for i in sp("item_ids"):
                        item_tier[i] = min(item_tier.get(i, 9), tier)
                urls = [u for u in sp("source_urls") if u.startswith("http")]
                rows.append(dict(id=r["id"], y=y, ys=scrub_year(y), yl=base.get("yl") or str(y), d=r.get("date") or "",
                                 c=base.get("c") or ("transport" if station else KIND_CAT.get(r.get("kind"), "landmark_open")),
                                 t=r["title"], s=r.get("summary") or "", p=r.get("place") or "", f=int(y > 2025),
                                 tier=tier, band=r.get("band_min") or {1: "island", 2: "district"}.get(tier, "local"),
                                 kind=r.get("kind") or "structure", group=r.get("group_id") or "", members=sp("members"),
                                 parent=r.get("parent_id") or "", src=urls[0] if urls else "", pin=pin, bbox=bbox,
                                 geo=int(bool(g))))
    else:
        for e in v2:
            g, pin, bbox = geom_for(e["id"])
            pha = sum(p["ha"] for p in (g or {}).get("patches", []))
            tier = provisional_tier(e, pha)
            kind = kind_of(e)
            if tier == 1 and kind == "policy" and not re.search(r"Master Plan \d{4} gazetted", e["t"]):
                tier = 2
            if tier == 1 and e["y"] > 2030 and kind != "land" and not {"changi_t5", "tuas_port_phase3_4"} & set(e["items"]):
                tier = 2
            if tier == 1 and re.search(r"Depot|extended|resume|keys|campus|BTO|caisson|begins", e["t"]):
                tier = 2
            for i in e["items"]:
                item_tier[i] = min(item_tier.get(i, 9), tier)
            if g:
                egeom[e["id"]] = g
            rows.append(dict(id=e["id"], y=e["y"], ys=scrub_year(e["y"]), yl=e["yl"], d=e["d"], c=e["c"], t=e["t"],
                             s=e["s"], p=e["p"], f=e["f"], tier=tier,
                             band={1: "island", 2: "district", 3: "local"}[tier], kind=kind, group="", members=[],
                             parent="", src=e.get("src") or "", pin=pin if e["pin"] else None,
                             bbox=bbox if e["pin"] else None, geo=int(bool(g))))
    rows.sort(key=lambda r: (r["ys"], r["y"], r["d"] or "", r["tier"]))
    sizes["event_geom"] = dump(ch / "event_geom.json", egeom)
    dump(out / "events.json", rows)

    def tier_of_item(iid, it):
        if iid in item_tier:
            return item_tier[iid]
        if iid in TIER1_ITEMS:
            return 1
        return 2 if it.get("cat") in ("modern_icon", "cbd_tower", "infrastructure", "transport", "sport",
                                      "residential_icon", "leisure") else 3

    # ---------------------------------------------------------------- steps between consecutive eras
    years_meta = []
    for i, e in enumerate(ERAS):
        years_meta.append(dict(y=ERA_YEAR[e], era=e, mp=e in ("2003", "2008", "2014", "2019", "2025"),
                               label=ERA_LABEL.get(e, str(ERA_YEAR[e]))))
        if i == len(ERAS) - 1:
            break
        for y in range(ERA_YEAR[e] + 1, ERA_YEAR[ERAS[i + 1]]):
            if y <= 2030:
                years_meta.append(dict(y=y, era=None, mp=False, label=str(y)))
    years_meta.sort(key=lambda d: d["y"])

    land_poly = {}

    def landp(y):
        if y not in land_poly:
            land_poly[y] = poly(LY["years"][str(y)]["land"])
        return land_poly[y]

    ledger_files = {}
    for i in range(len(ERAS) - 1):
        A, B = ERAS[i], ERAS[i + 1]
        yA, yB = ERA_YEAR[A], ERA_YEAR[B]
        pair = jl(TCH / f"pair_{A}_{B}.json")
        step = {"from": A, "to": B, "years": [y for y in range(yA + 1, yB + 1) if y <= 2030 or y == yB],
                "land": [], "loss": [], "coast": {}, "add": [], "rem": []}
        # land gained / lost, year by year
        for y in range(yA + 1, min(yB, 2025) + 1):
            Y = LY["years"].get(str(y))
            if not Y:
                continue
            gain = poly(Y["gain"])
            loss = poly(Y["loss"])
            prev = landp(y - 1) if str(y - 1) in LY["years"] else None
            big = []
            for k, cl in enumerate(clusters(gain)):
                c = cl.representative_point() if not cl.centroid.within(cl) else cl.centroid
                o = nearest_points(prev.boundary, cl.centroid)[0] if prev is not None else c
                h = ha(cl)
                step["land"].append(dict(id=f"L{y}_{k}", y=y, ha=round(h, 1), rings=flat(cl, 1.5),
                                         o=[int(o.x), int(o.y)], c=[int(cl.centroid.x), int(cl.centroid.y)],
                                         bbox=[int(v) for v in cl.bounds], place=place_of(cl.centroid.x, cl.centroid.y)))
                if h >= 2:
                    big.append(cl)
            if not loss.is_empty:
                step["loss"].append(dict(y=y, rings=flat(loss, 1.5)))
            if big and str(y - 1) in LY["years"]:
                near = unary_union(big).buffer(500)
                ghost = lines_of(LY["years"][str(y - 1)]["coast"]).intersection(near)
                ln = flat_lines(ghost, 2)
                if ln:
                    step["coast"][str(y)] = ln
        # planned land (white blueprint ground)
        if B in ("2030", "far"):
            fut = poly(LY["future"][B]["land"])
            if B == "far":
                fut = fut.difference(poly(LY["future"]["2030"]["land"]).buffer(2)).buffer(0)
            base = landp(2025)
            for k, cl in enumerate(clusters(fut, 6)):
                if ha(cl) < 0.5:
                    continue
                o = nearest_points(base.boundary, cl.centroid)[0]
                step["land"].append(dict(id=f"P{B}_{k}", y=yB, ha=round(ha(cl), 1), rings=flat(cl, 1.5),
                                         o=[int(o.x), int(o.y)], c=[int(cl.centroid.x), int(cl.centroid.y)],
                                         bbox=[int(v) for v in cl.bounds], place=place_of(cl.centroid.x, cl.centroid.y),
                                         plan=1))
        # structures
        for a in pair["added"]:
            it = IT[B].get(a["id"])
            if not it or not it.get("sil"):
                continue
            yf = it.get("year_from")
            yf = int(yf) if yf not in (None, "") else yB
            step["add"].append(dict(id=a["id"], name=it["name"], cat=it.get("cat"), y=max(yA + 1, min(yB, yf)),
                                    yr=yf, tier=tier_of_item(a["id"], it), sil=it["sil"], foot=it.get("foot"),
                                    bbox=it["bbox"], anchor=it["anchor"], top_m=it.get("top_m"),
                                    plan=int(it.get("status") not in (None, "existing", "demolished", "closed"))))
        for r in pair["removed"]:
            if not r.get("sil"):
                continue
            yt = r.get("year_to")
            yt = int(yt) if yt not in (None, "") else yB
            bb = r["bbox"] if isinstance(r["bbox"], list) else json.loads(r["bbox"])
            it = IT[A].get(r["id"], {})
            step["rem"].append(dict(id=r["id"], name=r["name"], y=max(yA + 1, min(yB, yt)), yr=yt, why=r.get("why"),
                                    tier=tier_of_item(r["id"], it), sil=r["sil"], bbox=bb,
                                    anchor=it.get("anchor") or [(bb[0] + bb[2]) // 2, bb[3]]))
        step["add"].sort(key=lambda d: (d["y"], -(d["bbox"][3] - d["bbox"][1])))
        sizes[f"step_{A}_{B}"] = dump(ch / f"step_{A}_{B}.json", step)
        sizes[f"pixels_{A}_{B}"] = dump(ch / f"pixels_{A}_{B}.json",
                                        dict(**{"from": A, "to": B}, geom=[p["geom"] for p in pair["pixels"]]))
        # zoning captures
        if pair["zoning"]:
            real = TCH / f"zoning_capture_{A}_{B}.json"
            if real.exists():
                shutil.copy(real, ch / real.name)
                fp = jl(real).get("field", {}).get("file") or f"zoning_capture_{A}_{B}_field.png"
                if (TCH / fp).exists():
                    shutil.copy(TCH / fp, ch / Path(fp).name)
                ledger_files[f"{A}_{B}"] = dict(file=real.name, provisional=False)
            else:
                meta, img = zoning_capture_proto.build(
                    pair, ROOT / "data" / "derived" / f"landuse_{A}_grouped.geojson", PROJ, GROUP_COL, place_of,
                    lonlat_geom_to_3414)
                img.save(ch / meta["field"]["file"], optimize=True)
                dump(ch / f"zoning_capture_{A}_{B}.json", meta)
                ledger_files[f"{A}_{B}"] = dict(file=f"zoning_capture_{A}_{B}.json", provisional=True)
            sizes[f"zoning_capture_{A}_{B}"] = (ch / f"zoning_capture_{A}_{B}.json").stat().st_size
        print(A, B, "land", len(step["land"]), "add", len(step["add"]), "rem", len(step["rem"]),
              "captures", len(jl(ch / f"zoning_capture_{A}_{B}.json")["captures"]) if pair["zoning"] else 0)

    dump(ch / "index.json", dict(version=2, eras=ERAS, space="full-res px (38400 x 21600)",
                                 steps={f"{ERAS[i]}_{ERAS[i + 1]}": dict(step=f"step_{ERAS[i]}_{ERAS[i + 1]}.json",
                                                                         pixels=f"pixels_{ERAS[i]}_{ERAS[i + 1]}.json")
                                        for i in range(len(ERAS) - 1)},
                                 zoning=ledger_files, event_geom="event_geom.json"))

    # ---------------------------------------------------------------- views.json
    eras = [dict(id=e, label=ERA_LABEL.get(e, e), year=ERA_YEAR[e], master_plan=MP_ERAS[e],
                 plan=int(e in ("2030", "far")), dzi=f"{e}/{e}.dzi") for e in ERAS]
    presets = []
    for n, v in VIEWS.items():
        if n.endswith("_now") and v.get("district"):
            presets.append(dict(id=v["district"], label=v["label"], lon=v["lon"], lat=v["lat"], width_m=v["width_m"]))
    flats = [dict(id=n, label=VIEWS[n].get("label") or "Whole island", title=VIEWS[n]["title"],
                  master_plan=J[n].get("master_plan") or "MP2025") for n in J]
    dump(out / "views.json", dict(eras=eras, years=years_meta, presets=presets, renders=flats,
                                  events_source=source, group_col=GROUP_COL, group_short=GROUP_SHORT,
                                  projection=dict(full_res=PROJ["full_res"], lonlat_to_px_quadratic=Q,
                                                  lonlat_to_px_affine=PROJ["lonlat_to_px_affine"]["matrix"],
                                                  px_to_ground_3414=PX2M,
                                                  levels=[{k: lv[k] for k in ("level", "dzi_level", "m_per_px",
                                                                               "z_exaggeration", "top_dy_full_px_per_m",
                                                                               "landmark_plan_scale_must",
                                                                               "landmark_plan_scale")}
                                                          for lv in PROJ["levels"]])))

    # ---------------------------------------------------------------- landmark library grid
    lm = []
    src_of = {}
    for n in J:
        src_of.update(J[n].get("item_source", {}))
    for f in sorted((V8 / "previews").glob("*.png")):
        it = items_cat.get(f.stem)
        if not it:
            continue
        lm.append(dict(id=f.stem, name=it["name"], y=int(it["year_from"]) if it.get("year_from") else None,
                       status=it.get("status") or "", cat=it.get("category") or "", district=it.get("district") or "",
                       model=src_of.get(f.stem, "")))
    dump(out / "landmarks.json", lm)
    from collections import Counter
    print("events", len(rows), "source:", source, "tiers", dict(Counter(r["tier"] for r in rows)),
          "kinds", dict(Counter(r["kind"] for r in rows)), "with geometry", len(egeom))
    print({k: f"{v / 1024:.0f} KB" for k, v in sizes.items()})


if __name__ == "__main__":
    main(sys.argv[1])
