"""Chronological event list for the v8 board -> mockups/v8/build/events.json

  1. the 320 dated events of data/catalog/timeline_v2.csv
  2. one future entry per plan in the RESOLVED catalogue (items.csv + the v8 override layer: project specs with
     corrected status / completion year, the 49 researched missing projects) that no event already covers;
     plans with no year go in the '2040s-50s, date not announced' bucket.

Pins (QA R5): an event is pinned at its PRIMARY linked item's resolved coordinate (first linked point item, or the
item named in LINK_FIX). Other linked point items more than 750 m from the pin are kept as 'related' (shown in the
text, not used to place or check the pin). Events with no point item keep their own coordinate; pins that fall just
off that year's land (< 600 m, categories that must be on land) are moved onto the nearest land.
Render JSONs carry an anchor only for events dated <= the render year (render.py).

usage: uv run --project mockups/v8 python -I mockups/v8/board/build_timeline.py
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path

import pandas as pd
import shapely
from shapely.geometry import Point
from shapely.ops import nearest_points

V8 = Path(__file__).resolve().parents[1]
ROOT = V8.parents[1]
sys.path.insert(0, str(V8))
from kit import TO3414, TO4326  # noqa: E402
from pipeline.catalog import is_plan, load_items  # noqa: E402

TODAY = "2026-12-03"
FAR = 2050
FAR_LABEL = "2040s–50s, date not announced"
ITEM_CAT = {"transport": "transport", "airport": "port_airport", "port": "port_airport", "reclamation": "reclamation",
            "housing": "housing", "residential_icon": "housing", "district": "zoning_plan", "infrastructure": "utility",
            "nature": "nature"}
# event -> (primary items, related items): links the QA audit flagged (REPORT.md section 4)
LINK_FIX = {
    "2017_changi_airport_terminal_4_opens": (["changi_t4"], ["changi_airport_terminals"]),
    "2025_jurong_hill_tower_and_dakota_blocks_conserved": (["jurong_hill_lookout_tower"], ["dakota_crescent"]),
    "2026_rsaf_begins_using_changi_east_4_km": (["changi_air_base_east_new_runway", "changi_3rs"],
                                                ["paya_lebar_air_base"]),
    "2027_city_container_terminals_move_to_tuas_scheduled": (["tanjong_pagar_terminal", "city_terminals_waterfront"],
                                                             ["tuas_port"]),
    "2012_port_to_consolidate_at_tuas_announced": (["tuas_port"], ["city_terminals_waterfront"]),
    # the catalogue splits 'changi_airport_terminals' into changi_t1..t4: link the terminal the event is about
    "2008_changi_airport_terminal_3_opens": (["changi_t3"], []),
    "2023_changi_terminal_2_fully_reopens": (["changi_t2"], []),
}


def qa_module():
    spec = importlib.util.spec_from_file_location("qa_checks_ro", V8 / "qa" / "qa_checks.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def clip(s, n=170):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[:n - 1].rsplit(" ", 1)[0] + "…"


def num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(f) else f


_LAND = {}


def land_of(year):
    import geopandas as gpd
    import glob
    import re
    Y = min(int(year), 2025)
    c = []
    for f in glob.glob(str(ROOT / "data" / "coastline" / "land_*.geojson")):
        m = re.search(r"land_(\d{4})\.geojson$", f)
        if m and int(m.group(1)) <= Y:
            c.append((int(m.group(1)), f))
    f = max(c)[1]
    if f not in _LAND:
        g = gpd.read_file(f).to_crs(3414)
        _LAND[f] = shapely.make_valid(shapely.union_all(list(g.geometry))).buffer(0)
    return _LAND[f]


def main():
    qa = qa_module()
    items = {r["id"]: r for r in load_items(ROOT)}

    def is_point(iid):
        r = items.get(iid)
        return r is not None and r["lon"] is not None and r["category"] not in qa.AREA_CATS and \
            not qa.LINEAR_RX.search(iid)

    t = pd.read_csv(ROOT / "data" / "catalog" / "timeline_v2.csv", dtype=str).fillna("")
    ev, covered, log = [], set(), []
    for _, r in t.iterrows():
        ids = [i.strip() for i in r["item_ids"].split(";") if i.strip()]
        y = int(r["year"])
        lon, lat = num(r["lon"]), num(r["lat"])
        related = []
        if r["id"] in LINK_FIX:
            prim, rel = LINK_FIX[r["id"]]
            ids, related = [i for i in prim if i in items], [i for i in rel if i in items or i == "changi_airport_terminals"]
            log.append(f"link fix {r['id']}: items {ids}, related {related}")
        for i in ids:
            covered.add((i, y))
        pts = [i for i in ids if is_point(i)]
        src = "event"
        if pts:
            p0 = items[pts[0]]
            lon, lat, src = p0["lon"], p0["lat"], f"item {pts[0]}"
            X0, Y0 = TO3414.transform(lon, lat)
            keep = []
            for i in ids:
                if i in pts[1:]:
                    xi, yi = TO3414.transform(items[i]["lon"], items[i]["lat"])
                    if math.hypot(xi - X0, yi - Y0) > 750:
                        related.append(i)
                        continue
                keep.append(i)
            ids = keep
        cat = r["category"]
        pin = int(r["pin"] == "1" and lon is not None)
        if pin and src == "event" and cat not in qa.SEA_OK_EVENT_CATS:
            land = land_of(y)
            P = Point(*TO3414.transform(lon, lat))
            if not land.contains(P):
                d = land.distance(P)
                if d < 600:
                    q = nearest_points(land, P)[0]
                    vx, vy = q.x - P.x, q.y - P.y
                    n = math.hypot(vx, vy) or 1.0
                    q2 = Point(q.x + vx / n * 40, q.y + vy / n * 40)
                    if not land.contains(q2):
                        q2 = q
                    lon, lat = TO4326.transform(q2.x, q2.y)
                    src = f"event, moved {d:.0f} m onto {y} land"
                    log.append(f"snapped {r['id']} {d:.0f} m onto land")
        ev.append(dict(id=r["id"], y=y, yl=str(y), d=r["date"], c=cat, t=r["title"], s=clip(r["summary"]),
                       p=r["place"], f=int(r["date"] > TODAY or (len(r["date"]) == 4 and y > 2026)),
                       lon=round(lon, 6) if lon is not None else None, lat=round(lat, 6) if lat is not None else None,
                       pin=pin, pin_source=src, items=ids, related=related,
                       src=r["source_urls"].split("|")[0].strip()))
    n_past = len(ev)
    for it in items.values():
        if not is_plan(it):
            continue
        yf = it["year_from"]
        y = int(yf) if yf else None
        if y is not None and any((it["id"], yy) in covered for yy in (y, y - 1, y + 1)):
            continue
        st = {"planned": "planned", "under_construction": "under construction", "announced": "announced",
              "study": "under study", "on_hold": "on hold"}.get(it["status"], it["status"])
        verb = "opens" if it["category"] not in ("reclamation", "port", "district", "housing", "nature") else "completes"
        title = f"{it['name']} {verb} (target)" if y else f"{it['name']} ({st}, date not announced)"
        summ = it.get("summary") or it.get("form_notes") or ""
        su = it.get("source_urls")
        ev.append(dict(id="item_" + it["id"], y=y or FAR, yl=str(y) if y else FAR_LABEL, d=str(y) if y else "",
                       c=ITEM_CAT.get(it["category"], "landmark_open"), t=title,
                       s=clip(f"{st.capitalize()}. " + summ), p=it["district"] or "", f=1,
                       lon=it["lon"], lat=it["lat"], pin=int(it["lon"] is not None), pin_source=f"item {it['id']}",
                       items=[it["id"]], related=[], src=su.split("|")[0].strip() if isinstance(su, str) else ""))
    ev.sort(key=lambda e: (e["y"], e["d"] or str(e["y"]), e["t"]))
    for i, e in enumerate(ev):
        e["i"] = i
    out = V8 / "build" / "events.json"
    out.write_text(json.dumps(ev, ensure_ascii=False))
    fut = [e for e in ev if e["f"]]
    print("events", len(ev), "from timeline", n_past, "future", len(fut), "from catalogue", len(ev) - n_past,
          "undated", sum(e["yl"] == FAR_LABEL for e in ev), "pinned", sum(e["pin"] for e in ev))
    for line in log:
        print(" ", line)


if __name__ == "__main__":
    main()
