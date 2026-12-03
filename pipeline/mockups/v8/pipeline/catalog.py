"""Catalogue items (data/catalog/items.csv) -> 3D parts in world coordinates.

Resolution order per item (first that yields geometry wins):
  1. spec file   mockups/v8/landmarks/<item_id>.py   build(k, item) -> parts           source='spec'
  2. OSM 3D      building:part massing (or the outline with its height) at the item's point  source='osm'
  3. massing     a box from items.csv footprint_m / height_m / floors / category        source='massing'
Area-like items (districts, parks, lines, reclamations) without a spec only get an anchor.
Plans (status planned / under_construction / announced and not open yet) are recoloured to the white-model
material automatically; items show only when year_from <= year < year_to (v7 rules).
"""
from __future__ import annotations

import importlib.util
import json
import math
import re
import traceback
from pathlib import Path

import sys

import numpy as np
import pandas as pd
import shapely
import shapely.affinity
from shapely.geometry import MultiPoint, Point
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit import Frame, Group, Kit, Part, merge  # noqa: E402
from kit.mesh import box as kbox, prism, roofed  # noqa: E402
from kit.osmdb import OSM, colour_mat  # noqa: E402

V8 = Path(__file__).resolve().parents[1]
ROOT = V8.parents[1]
LMDIR = V8 / "landmarks"
PLAN_STATUS = {"planned", "under_construction", "announced", "study", "on_hold"}
AREA_CATS = {"district", "reclamation", "nature", "port", "airport"}
LINEAR = {"downtown_line", "circle_line_stage6", "thomson_east_coast_line", "cross_island_line", "jurong_region_line",
          "rts_link", "north_south_corridor", "rail_corridor"}
CAT_MAT = {"cbd_tower": ("glass", "glass"), "modern_icon": ("glass", "white"), "hotel_retail": ("glass", "concrete"),
           "mixed_use": ("glass", "concrete"), "residential_icon": ("white", "green_roof"), "housing": ("white", "#EE9B2F"),
           "heritage": ("stone", "terracotta"), "religious": ("cream", "terracotta"), "civic": ("stone", "roof_grey"),
           "culture": ("white", "concrete"), "education": ("concrete", "#D9465A"), "health": ("white", "concrete"),
           "sport": ("metal", "white"), "leisure": ("white", "concrete"), "transport": ("concrete", "metal"),
           "infrastructure": ("concrete", "metal"), "landmark": ("stone", "concrete")}
CAT_H = {"cbd_tower": 200, "hotel_retail": 60, "mixed_use": 80, "residential_icon": 90, "housing": 45, "heritage": 12,
         "religious": 14, "civic": 18, "culture": 20, "education": 18, "health": 40, "sport": 30, "leisure": 15,
         "transport": 14, "infrastructure": 15, "modern_icon": 40, "landmark": 12}


# ---------------------------------------------------------------------------------------------- items
def load_items(root=ROOT):
    d = pd.read_csv(Path(root) / "data" / "catalog" / "items.csv")
    rows = d.to_dict("records")
    out = []
    for r in rows:
        if r["id"] == "changi_airport_terminals":
            bt = next(x for x in rows if x["id"] == "changi_budget_terminal")
            for tid, nm, yr, lon, lat in (("changi_t1", "Changi Airport Terminal 1", 1981, 103.9894, 1.3614),
                                          ("changi_t2", "Changi Airport Terminal 2", 1990, 103.9900, 1.3555),
                                          ("changi_t3", "Changi Airport Terminal 3", 2008, 103.9860, 1.3560),
                                          ("changi_t4", "Changi Airport Terminal 4", 2017, bt["lon"], bt["lat"])):
                q = dict(r)
                q.update(id=tid, name=nm, year_from=yr, lon=lon, lat=lat, status="existing")
                out.append(q)
            continue
        out.append(r)
    for r in out:
        for k in ("year_from", "year_to", "height_m", "floors", "area_ha", "lon", "lat"):
            v = r.get(k)
            r[k] = None if v is None or (isinstance(v, float) and math.isnan(v)) else float(v)
        for k in ("form_notes", "summary", "designer", "district", "category", "status", "name", "footprint_m", "kind"):
            v = r.get(k)
            r[k] = "" if v is None or (isinstance(v, float) and math.isnan(v)) else str(v)
    apply_overrides(out, Path(root))
    return out


def _spec_records(path):
    recs = {}
    if path.exists():
        for line in path.read_text().splitlines():
            try:
                js = json.loads(line)
            except Exception:  # noqa: BLE001
                continue
            recs[js.get("id") or js.get("item_id")] = js
    return recs


def coord_fixes(root=ROOT):
    """catalogue override layer: {id: (lon, lat, source)}.
    1. the 'Coordinate errors' table of data/catalog/landmark_specs_landmarks_issues.md (spec anchors)
    2. mockups/v8/qa/coord_fixes.csv (vetted by the QA gate) wins where both list an id"""
    fixes = {}
    md = Path(root) / "data" / "catalog" / "landmark_specs_landmarks_issues.md"
    if md.exists():
        txt = md.read_text()
        sec = txt.split("## 1.", 1)[-1].split("\n## ", 1)[0]
        for line in sec.splitlines():
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) >= 4 and re.fullmatch(r"[a-z0-9_]+", c[0] or "-"):
                m = re.fullmatch(r"(\d+\.\d+),\s*(\d+\.\d+)", c[3])
                if m:
                    fixes[c[0]] = (float(m.group(1)), float(m.group(2)), "landmark_specs_landmarks_issues.md")
    # v8 decisions where the issues table offered two points
    fixes.pop("changi_naval_base", None)     # both spec points are off the 2025 land mask; items.csv point is on it
    csvp = Path(root) / "mockups" / "v8" / "qa" / "coord_fixes.csv"
    if csvp.exists():
        for r in pd.read_csv(csvp).to_dict("records"):
            fixes[r["id"]] = (float(r["new_lon"]), float(r["new_lat"]), "qa/coord_fixes.csv")
    return fixes


def apply_overrides(out, root):
    """coordinate fixes, spec anchors for the split Changi terminals, modelling briefs, and the researched
    additions (new_item: true) from data/catalog/landmark_specs_*.jsonl. items.csv itself is never modified."""
    cat = Path(root) / "data" / "catalog"
    specs = _spec_records(cat / "landmark_specs_landmarks.jsonl")
    specs.update({k: v for k, v in _spec_records(cat / "landmark_specs.jsonl").items() if k not in specs})
    proj = _spec_records(cat / "landmark_specs_projects.jsonl")
    fixes = coord_fixes(root)
    ids = {r["id"] for r in out}
    for r in out:
        r["brief"] = specs.get(r["id"]) or proj.get(r["id"])
        r["coord_source"] = "items.csv"
        if r["id"] in fixes:
            r["lon"], r["lat"], r["coord_source"] = fixes[r["id"]]
        elif r["id"].startswith("changi_t") and specs.get(r["id"], {}).get("anchor"):
            a = specs[r["id"]]["anchor"]
            r["lon"], r["lat"], r["coord_source"] = float(a["lon"]), float(a["lat"]), "landmark_specs anchor"
    # project specs (landmark_specs_projects*.jsonl): researched status / completion year and the site anchor
    # (105 catalogue points were > 75 m off; the coordinator ruled: use the spec anchors for projects)
    for r in out:
        js = proj.get(r["id"])
        if not js:
            continue
        site = js.get("site") if isinstance(js.get("site"), dict) else {}
        if site.get("lon") and site.get("lat"):
            r["lon"], r["lat"], r["coord_source"] = float(site["lon"]), float(site["lat"]), "landmark_specs_projects site"
        st = js.get("status")
        if st:
            r["status"] = "existing" if st == "completed" else st
        cy = _num(js.get("completion_year"))
        if cy and 1950 < cy < 2100:
            r["year_from"] = cy
    missing = _spec_records(cat / "landmark_specs_projects_missing.jsonl")
    cmap = {"office": "cbd_tower", "commercial": "mixed_use", "hotel": "hotel_retail", "residential_tower": "housing",
            "industrial": "infrastructure"}
    for sid, js in missing.items():
        site = js.get("site") if isinstance(js.get("site"), dict) else {}
        if sid in ids or js.get("duplicate_of") or not site.get("lon"):
            continue
        st = js.get("status") or "planned"
        cy = _num(js.get("completion_year"))
        out.append(dict(id=sid, name=js.get("name", sid), kind="project", category=cmap.get(js.get("category"),
                        js.get("category") or "mixed_use"), status="existing" if st == "completed" else st,
                        lon=float(site["lon"]), lat=float(site["lat"]), year_from=cy if cy and cy > 1950 else None,
                        year_to=None, height_m=None, floors=None, area_ha=None, footprint_m="", form_notes="",
                        summary=js.get("why_missing", ""), designer=js.get("designers") or "", district="", brief=js,
                        new_item=True, coord_source="landmark_specs_projects_missing site"))
    for sid, js in specs.items():
        if not js.get("new_item") or sid in ids or not js.get("anchor"):
            continue
        h = js.get("height") or {}
        mc = js.get("model_class") or ""
        cat_ = js.get("suggested_category") or ("district" if mc == "area" else "line" if mc == "line" else
                                                  "infrastructure" if mc in ("bridge", "tower_structure") else
                                                  "landmark")
        hm = h.get("tip_m") or h.get("roof_m") if isinstance(h, dict) else None
        out.append(dict(id=sid, name=js.get("name", sid), kind="landmark", category=cat_, status="existing",
                        lon=float(js["anchor"]["lon"]), lat=float(js["anchor"]["lat"]),
                        year_from=float(js["suggested_year_from"]) if js.get("suggested_year_from") else None,
                        year_to=float(js["suggested_year_to"]) if js.get("suggested_year_to") else None,
                        height_m=float(hm) if isinstance(hm, (int, float)) else None,
                        floors=float(h["floors"]) if isinstance(h, dict) and isinstance(h.get("floors"), (int, float))
                        else None, area_ha=None, footprint_m="", form_notes="", summary=js.get("why", ""),
                        designer="", district="", brief=js, new_item=True, coord_source="landmark_specs anchor",
                        model_class=mc))
    # landmark_specs_landmarks_issues.md sections 2 (year / status) and 3 (heights), encoded field by field
    for r in out:
        for k, v in ISSUE_FIXES.get(r["id"], {}).items():
            r[k] = v
            r.setdefault("fix_source", "landmark_specs_landmarks_issues.md")
    apply_replaces(out)


# successor -> predecessor pairs missing from items.csv 'replaces' (the successors are added project items)
REPLACES_EXTRA = {"marina_square_redevelopment": "marina_centre_hotels",
                  "singapore_chinese_heritage_gallery": "conference_hall_trade_union_house"}


def apply_replaces(out):
    """a redeveloped / replaced item hides its predecessor from its own year_from (items.csv 'replaces', ';' or ','
    separated ids, plus REPLACES_EXTRA). Undated plans count from 2050, so they only replace in the 'far' view.
    Keeps the earlier of an existing year_to and the successor's year_from."""
    by_id = {r["id"]: r for r in out}
    for r in out:
        rep = r.get("replaces")
        ids = [x.strip() for x in str(rep).replace(";", ",").split(",")] if isinstance(rep, str) and rep.strip() else []
        if r["id"] in REPLACES_EXTRA:
            ids.append(REPLACES_EXTRA[r["id"]])
        yf = r.get("year_from")
        yf = 2050.0 if yf is None or (isinstance(yf, float) and math.isnan(yf)) else float(yf)
        for pid in ids:
            p = by_id.get(pid)
            if p is None:
                continue
            yt = p.get("year_to")
            if yt is None or (isinstance(yt, float) and math.isnan(yt)) or yt > yf:
                p["year_to"] = yf
                p["replaced_by"] = r["id"]


# sections 2-3 of data/catalog/landmark_specs_landmarks_issues.md (items.csv untouched; staged parts are left to specs)
ISSUE_FIXES = {
    "national_gallery": dict(year_from=1929.0),                   # City Hall 1929 / Old Supreme Court 1939 stand
    "singapore_art_museum_old": dict(year_to=None, status="existing"),
    "dakota_crescent": dict(status="existing", year_to=None),      # 6 central blocks conserved
    "uob_plaza": dict(year_from=1992.0),
    "singapore_oceanarium": dict(year_from=2012.0, status="existing"),
    "lian_shan_shuang_lin": dict(year_from=1907.0),
    "tanjong_pagar_terminal": dict(year_to=2027.0),
    "pasir_panjang_terminal": dict(year_to=2040.0),
    "tanjong_pagar_railway_station": dict(status="existing", year_to=None),
    "bukit_timah_railway_station": dict(status="existing", year_to=None),
    "kranji_racecourse": dict(year_to=2027.0),
    "golden_mile_complex": dict(status="existing"),
    "science_centre": dict(year_to=2027.0),
    "reflections_keppel_bay": dict(height_m=174.0),
    "marina_one": dict(height_m=210.0),
    "skyville_dawson": dict(height_m=148.0),
    "civilian_war_memorial": dict(height_m=68.0),
    "marina_bay_sands": dict(height_m=207.0),                      # tip; towers ~194 (spec models both)
    "guoco_tower": dict(height_m=290.0),
    "axa_tower": dict(height_m=234.7),
    "golden_mile_complex_h": {},
    "supreme_court_new": dict(height_m=62.0),
    "singapore_land_tower": dict(height_m=191.0),
}
ISSUE_FIXES["golden_mile_complex"]["height_m"] = 58.0
ISSUE_FIXES.pop("golden_mile_complex_h")
# QA item_in_sea (round 2): catalogue points 33-39 m offshore on the 2014/2025 masks -> the OSM node of the place
ISSUE_FIXES["wings_of_time"] = dict(lon=103.817055, lat=1.251281, fix_source="OSM n6418096891")     # OSM n6418096891 'Wings of Time' (Siloso)
ISSUE_FIXES["sentosa_cove"] = dict(lon=103.840607, lat=1.248112, fix_source="OSM n368584059")      # OSM n368584059 'Sentosa Cove' place node
# QA item_in_sea (round 3): catalogue points 160 m / 101 m off the 2025 mask -> nearest 2025 land + 40 m inland
ISSUE_FIXES["mandai_mangrove_mudflat_np"] = dict(lon=103.764736, lat=1.442519, fix_source="v8 QA r3: onto 2025 land (was 160 m off)")
ISSUE_FIXES["sentosa_island_heart_people_mover"] = dict(lon=103.826859, lat=1.25789, fix_source="v8 QA r3: onto 2025 land (was 101 m off)")


def is_plan(r):
    if r["status"] not in PLAN_STATUS:
        return False
    return not (r["status"] == "under_construction" and r["year_from"] is not None and r["year_from"] <= 2025)


def visible(r, year):
    """year: int, or 'far' (2040s-50s). v7 rules."""
    far = year == "far"
    Y = 2055 if far else year
    yf, yt = r["year_from"], r["year_to"]
    if r["lon"] is None:
        return False
    if yt is not None and yt <= Y:
        return False
    if is_plan(r):
        if Y <= 2025:
            return False
        return far if yf is None else yf <= Y
    return True if yf is None else yf <= Y


# ---------------------------------------------------------------------------------------------- building
def spec_module(item_id):
    p = LMDIR / f"{item_id}.py"
    if not p.exists():
        return None
    spec = importlib.util.spec_from_file_location(f"landmark_{item_id}", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _footprint_dims(item):
    m = re.search(r"(\d+(?:\.\d+)?)\s*[x×]\s*(\d+(?:\.\d+)?)\s*m", item.get("footprint_m") or "")
    return (float(m.group(1)), float(m.group(2))) if m else None


def _osm_fallback(item, frame, osm):
    X, Y = frame.x0, frame.y0
    pt = Point(X, Y)
    rows = osm.query(pt.buffer(35), parts=False)
    if not rows:
        return None, None
    rows.sort(key=lambda r: (0 if r["geometry"].contains(pt) else 1, r["geometry"].distance(pt), -r["geometry"].area))
    b = rows[0]
    outline = b["geometry"]
    wall, roof = CAT_MAT.get(item["category"], ("concrete", "concrete"))
    g = Group()
    parts = osm.query(outline.buffer(1.0), parts=True, within=True)
    parts = [p for p in parts if p["kind"] == "part"]
    use = parts if parts else [b]
    hmax = 0.0
    for r in use:
        h = r["h"] or (item["height_m"] if len(use) == 1 else None) or (
            item["floors"] * 3.6 if item["floors"] and len(use) == 1 else None)
        if not h:
            continue
        m = r.get("mat") if isinstance(r.get("mat"), str) else wall
        shape = r["roof_shape"] if isinstance(r["roof_shape"], str) else "flat"
        rc = r.get("roof_colour") if isinstance(r.get("roof_colour"), str) else None
        rf = colour_mat(rc) or (roof if shape != "flat" else m)
        loc = frame.geom_to_local(r["geometry"])
        g.add(roofed(loc, max(0.5, h - r["min_h"] - r["roof_h"]), r["roof_h"], shape, r["min_h"], m, rf))
        hmax = max(hmax, h)
    if not g:
        return None, None
    return g, frame.geom_to_local(outline)


def _num(v):
    if isinstance(v, (int, float)) and not (isinstance(v, float) and math.isnan(v)):
        return float(v)
    m = re.search(r"\d+(?:\.\d+)?", str(v or ""))
    return float(m.group(0)) if m else None


def _brief_dims(item):
    """(length, width, bearing, roof_h, tip_h, model_class) from the landmark_specs brief, Nones if unknown"""
    b = item.get("brief") or {}
    pl = b.get("plan") if isinstance(b.get("plan"), dict) else {}
    ht = b.get("height") if isinstance(b.get("height"), dict) else {}
    return (_num(pl.get("length_m")), _num(pl.get("width_m")), _num(b.get("bearing_deg")) or 0.0,
            _num(ht.get("roof_m")), _num(ht.get("tip_m")), b.get("model_class") or item.get("model_class"))


def _bridge(item):
    L, Wd, brg, roof, tip, mc = _brief_dims(item)
    L = L or 80.0
    b = item.get("brief") or {}
    notes = " ".join(str(x) for x in ((b.get("plan") or {}).get("footprint_note"), b.get("bearing_note")))
    if L > 320 and "curv" in notes.lower():
        return None          # curved viaducts (Benjamin Sheares, ECP): model them from the OSM route in a spec
    Wd = min(Wd or 12.0, 60.0)
    deck = roof if roof and roof < 40 else (min(tip, 30.0) * 0.6 if tip else (4.0 if "causeway" in item["id"] else 8.0))
    g = Group(kbox(Wd, L, 1.6, z0=max(deck - 1.6, 0.5), mat="concrete", roof="road"))
    for t in (-0.3, 0.0, 0.3):
        if L > 60 or t == 0.0:
            g.add(kbox(Wd * 0.5, 3.0, max(deck - 1.6, 0.5), cy=t * L, mat="concrete"))
    return g.turn(brg)


def _overture_fallback(item, frame):
    """footprints from Overture where the OSM fetch has no building at the item: the building under the point, or
    for complexes every Overture building inside the brief's plan rectangle"""
    from pipeline.overture import Overture
    ov = Overture.get()
    L, Wd, brg, roof, tip, mc = _brief_dims(item)
    pt = Point(frame.x0, frame.y0)
    if mc in ("complex", "hero_building") and L and Wd and L < 600:
        rect = shapely.affinity.rotate(shapely.box(-Wd / 2, -L / 2, Wd / 2, L / 2), -brg, origin=(0, 0))
        area = shapely.affinity.translate(rect, frame.x0, frame.y0)
        idx = [i for i in ov.query(area) if ov.geoms[i].intersection(area).area > 0.5 * ov.area[i]]
    else:
        idx = [i for i in ov.query(pt.buffer(25)) if ov.area[i] > 60]
        idx = sorted(idx, key=lambda i: ov.geoms[i].distance(pt))[:1]
    if not idx:
        return None, None
    wall, rf = CAT_MAT.get(item["category"], ("concrete", "concrete"))
    hi = roof or item["height_m"] or (item["floors"] * 3.6 if item["floors"] else None)
    g = Group()
    big = max(ov.area[i] for i in idx)
    for i in idx:
        h = float(ov.h[i]) if ov.h[i] == ov.h[i] else (hi if (hi and ov.area[i] > 0.25 * big) else 18.0)
        g.add(prism(frame.geom_to_local(ov.geoms[i]), max(h, 3.0), mat=wall, roof=rf))
    return g, frame.geom_to_local(unary_union([ov.geoms[i] for i in idx]))


def _massing(item):
    L, Wd, brg, roof, tip, mc = _brief_dims(item)
    if mc == "bridge" or any(w in item["id"] for w in ("bridge", "causeway", "second_link")):
        return _bridge(item)
    if mc in ("area", "line"):
        return None
    if item["category"] in AREA_CATS or item["id"] in LINEAR or item.get("model_class") in ("area", "line") or \
            item["category"] == "line" or item["kind"] == "project" and item["category"] in (
            "housing", "transport", "infrastructure") and not item["height_m"]:
        return None
    dims = _footprint_dims(item)
    h = item["height_m"] or (item["floors"] * 3.6 if item["floors"] else CAT_H.get(item["category"], 15))
    if dims is None:
        a = 40.0 if h > 60 else 50.0
        dims = (a, a * 0.8)
    wall, roof = CAT_MAT.get(item["category"], ("concrete", "concrete"))
    if item["category"] in ("heritage", "religious") and h < 30:
        return Group(roofed(shapely.box(-dims[0] / 2, -dims[1] / 2, dims[0] / 2, dims[1] / 2),
                            h * 0.75, h * 0.25, "hipped", 0, wall, roof))
    return Group(kbox(dims[0], dims[1], h, mat=wall, roof=roof))


def build_item(item, osm=None, want_errors=True, detail=None, year=None):
    """detail: view detail level ("close" / "island") for a spec's SCALE = {detail: factor} icon exaggeration.
    year: the view year (int or "far"); a spec may switch by year via k.year or build(k, item, year).
    -> dict(parts=[Part world coords], footprint=world polygon, source, top=max z, anchor=(X,Y), clear=...)"""
    osm = osm or OSM.get()
    mod = spec_module(item["id"])
    anc = dict(lon=item["lon"], lat=item["lat"], bearing=0.0)
    if mod is not None and getattr(mod, "ANCHOR", None):
        anc.update(mod.ANCHOR)
    frame = Frame(anc["lon"], anc["lat"], anc.get("bearing", 0.0))
    k = Kit(frame, item, osm)
    k.year = year
    parts, source, outline, err = None, None, None, None
    if mod is not None:
        try:
            import inspect
            npar = len(inspect.signature(mod.build).parameters)
            parts = Group(mod.build(k, item, year) if npar >= 3 else mod.build(k, item))
            source = "spec"
        except Exception:  # noqa: BLE001
            err = traceback.format_exc()
            if want_errors:
                print(f"[landmark {item['id']}] build() failed:\n{err}")
    if not parts and item["category"] not in AREA_CATS and item["id"] not in LINEAR and \
            _brief_dims(item)[5] not in ("area", "line") and \
            not any(w in item["id"] for w in ("bridge", "causeway", "second_link")):
        try:
            parts, outline = _osm_fallback(item, frame, osm)
            source = "osm" if parts else None
        except Exception:  # noqa: BLE001
            err = traceback.format_exc()
    if not parts and item["category"] not in AREA_CATS and item["id"] not in LINEAR and \
            _brief_dims(item)[5] not in ("area", "line", "bridge") and \
            not any(w in item["id"] for w in ("bridge", "causeway", "second_link")):
        try:
            parts, outline = _overture_fallback(item, frame)
            source = "overture" if parts else None
        except Exception:  # noqa: BLE001
            err = traceback.format_exc()
    if not parts:
        parts = _massing(item)
        source = "massing" if parts else None
    if not parts:
        return dict(parts=[], footprint=None, source=None, top=0.0, frame=frame, error=err)
    plist = [p for p in Group(parts) if p.nf]
    sc = (getattr(mod, "SCALE", None) or {}).get(detail, 1.0) if (mod is not None and detail) else 1.0
    if sc != 1.0:
        for p in plist:
            p.scale(sc)
    if is_plan(item):
        for p in plist:
            p.fm[:] = "planned"
    # plan footprint (for clearing generic buildings + the anchor)
    hulls = []
    for p in plist:
        if p.nf and np.ptp(p.V[:, 0]) * np.ptp(p.V[:, 1]) > 0.5:
            hulls.append(MultiPoint(p.V[:, :2]).convex_hull)
    foot = unary_union(hulls).buffer(0) if hulls else None
    clear = getattr(mod, "CLEAR", True) if mod is not None else True
    world = [frame.part_to_world(p) for p in plist]
    top = max(float(p.V[:, 2].max()) for p in plist)
    lmxy = (getattr(mod, "LM_XY", None) or {}).get(detail) if (mod is not None and detail) else None
    return dict(parts=world, footprint=frame.geom_to_world(foot) if foot is not None else None, lm_xy=lmxy,
                outline=frame.geom_to_world(outline) if outline is not None else None, source=source, top=top,
                frame=frame, clear=clear, error=err)


def export_csv(path, root=ROOT):
    """the resolved catalogue (items.csv + override layer) in items.csv columns, for qa_checks.py --items"""
    rows = load_items(root)
    cols = list(pd.read_csv(Path(root) / "data" / "catalog" / "items.csv", nrows=1).columns) + ["coord_source"]
    df = pd.DataFrame([{c: r.get(c) for c in cols} for r in rows])
    df["status"] = [{"completed": "existing", "study": "announced", "on_hold": "announced"}.get(s, s) for s in df["status"]]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path


if __name__ == "__main__":
    import sys
    print(export_csv(sys.argv[1] if len(sys.argv) > 1 else V8 / "build" / "items_resolved.csv"))
