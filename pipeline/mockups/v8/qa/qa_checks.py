"""QA gate for the illustrated Singapore map renders (v7 format and later).

Checks one or more renders (the JSON anchor file written next to each image) against the land mask of
the render's year, the item catalogue and the timeline, and reports every failure.

  land    area vs SLA land area; land components that are not on any reference island (phantom land);
          pieces of one reference island split apart (detached plates, e.g. the 2003 Pasir Panjang chunk);
          near-rectangular small plates; holes > 1 ha cut into the plate (drawn as sea pits with slab walls)
  items   every item standing in that year and inside the frame/board must be anchored; anchors must match
          the camera projection of the item's lon/lat; the item must be on land that year (bridges, barrages,
          floating things are allowed near the shore); anchored items that do not exist that year are flagged
  events  pinned events must sit on land that year (reclamation / zoning-of-sea events only warn) and within
          --max-pin-dist m of every linked point item
  must    per-view must-show landmarks (must_show.json) must be anchored AND drawn
  tokens  optional: if the render JSON carries "tokens" ([[lon, lat, code], ...]) each token must be on land and,
          with --water, not on a water body

Usage (uv):
  uv run --python 3.12 --with geopandas --with pyogrio --with pyproj --with pillow python mockups/v8/qa/qa_checks.py \
      --root . --render 'mockups/v7/renders/v7_*.json' \
      --land 'data/coastline/land_{year}.geojson' \
      [--views mockups/v7/renders/views.json] [--events-json mockups/v7/cache/events.json] \
      [--ref-islands mockups/v8/qa/ref/osm_land_2026.geojson] [--annotate mockups/v8/qa/annotated] \
      [--out mockups/v8/qa/results]
--land may be a single file or a template containing {year}; the newest file with year <= the render year
is used (e.g. land_2003.geojson for a 2005 render). Exit code 1 when any FAIL is found.
"""
import argparse
import glob
import json
import math
import re
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import Transformer
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep

T = Transformer.from_crs(4326, 3414, always_xy=True)
TI = Transformer.from_crs(3414, 4326, always_xy=True)
HERE = Path(__file__).resolve().parent

# ----------------------------------------------------------------------------- catalogue rules
PLAN_STATUS = {"planned", "under_construction", "announced"}
# things that legitimately stand on / over water: allowed up to WATER_OK_M from the year's land
WATER_OK_IDS = {"johor_causeway", "tuas_second_link", "benjamin_sheares_bridge", "helix_bridge", "cavenagh_bridge",
                "marina_barrage", "the_float_marina_bay", "ns_square", "clifford_pier", "singapore_cable_car",
                "sentosa_express", "sentosa_monorail", "tengeh_floating_solar", "pandan_reservoir_floating_solar",
                "kusu_island", "sisters_islands", "lazarus_island", "marina_bay_cruise_centre", "henderson_waves",
                "palawan_suspension_bridge", "marina_centre_bay_east_bridge", "tekong_undersea_tunnels",
                "jurong_rock_caverns", "dtss_phase2", "raffles_lighthouse", "woodlands_checkpoint_extension"}
WATER_OK_M = 400
# items that are lines / areas: no point-distance test for linked events
AREA_CATS = {"district", "reclamation"}
LINEAR_RX = re.compile(r"(_line|lrt|rail_corridor|corridor|causeway|second_link|express|monorail|cable_car|"
                       r"_extension|_link|undersea|dtss|nature_park|beaches|waterway)")
SEA_OK_EVENT_CATS = {"reclamation", "zoning_plan", "announcement"}
# point-like catalogue categories: a linked pin far from these is an error, not a judgement call
POINT_CATS = {"landmark", "modern_icon", "cbd_tower", "heritage", "religious", "culture", "hotel_retail", "sport",
              "residential_icon", "education", "health", "civic", "leisure"}
# pieces of one 2026 reference island that may legitimately be separate in [from_year, until_year)
# (lon, lat, radius_m, from_year, until_year, why)
ALLOW_SPLIT = [(103.69, 1.265, 6000, 1900, 2010, "Jurong Island constituent islands (merged by 2009)"),
               (103.765, 1.205, 2500, 1900, 2000, "Semakau / Sakeng (landfill bund 1999)"),
               (104.03, 1.425, 4000, 2016, 2026, "Pulau Tekong polder dikes under construction 2016-2025")]


def changi_split(rows):
    """mirror of mockups/v7/landmarks/catalog.py: changi_airport_terminals -> T1..T4"""
    out = []
    bt = next((x for x in rows if x["id"] == "changi_budget_terminal"), None)
    for r in rows:
        if r["id"] == "changi_airport_terminals" and bt is not None:
            for tid, nm, yr, lon, lat in (("changi_t1", "Changi T1", 1981, 103.9894, 1.3614),
                                          ("changi_t2", "Changi T2", 1990, 103.9900, 1.3555),
                                          ("changi_t3", "Changi T3", 2008, 103.9860, 1.3560),
                                          ("changi_t4", "Changi T4", 2017, bt["lon"], bt["lat"])):
                q = dict(r)
                q.update(id=tid, name=nm, year_from=yr, lon=lon, lat=lat, status="existing")
                out.append(q)
            p = dict(r)
            p.update(category="district", _split_parent=True)   # kept only so events linking it resolve
            out.append(p)
            continue
        out.append(r)
    return out


def load_items(path):
    d = pd.read_csv(path)
    rows = d.to_dict("records")
    for r in rows:
        for k in ("year_from", "year_to", "lon", "lat"):
            v = r.get(k)
            r[k] = None if v is None or (isinstance(v, float) and math.isnan(v)) else float(v)
        for k in ("status", "category", "name"):
            v = r.get(k)
            r[k] = "" if v is None or (isinstance(v, float) and math.isnan(v)) else str(v)
    rows = changi_split(rows)
    return {r["id"]: r for r in rows}


def is_plan(r):
    if r["status"] not in PLAN_STATUS:
        return False
    return not (r["status"] == "under_construction" and r["year_from"] is not None and r["year_from"] <= 2025)


def visible(r, year):
    far = year == "far"
    Y = 2055 if far else int(year)
    if r["lon"] is None:
        return False
    yf, yt = r["year_from"], r["year_to"]
    if yt is not None and yt <= Y:
        return False
    if is_plan(r):
        if Y <= 2025:
            return False
        return far if yf is None else yf <= Y
    return True if yf is None else yf <= Y


# ----------------------------------------------------------------------------- inputs
def resolve_land(template, year):
    if "{year}" not in template:
        return Path(template), None
    rx = re.compile(re.escape(template).replace(re.escape("{year}"), r"(\d{4})") + "$")
    cands = []
    for f in glob.glob(template.replace("{year}", "*")):
        m = rx.match(f)
        if m:
            cands.append((int(m.group(1)), Path(f)))
    if not cands:
        raise SystemExit(f"no land file matches {template}")
    cands.sort()
    ok = [c for c in cands if c[0] <= year]
    y, p = (ok[-1] if ok else cands[0])
    return p, y


_LAND, _PREP = {}, {}


def load_land(path):
    if path not in _LAND:
        g = gpd.read_file(path)
        g = g.set_crs(4326) if g.crs is None else g
        geom = g.to_crs(3414).geometry.buffer(0).union_all()
        _LAND[path] = geom
    return _LAND[path]


def prepped(path, tol):
    """(land, prepared land+tol, prepared land+WATER_OK_M) cached per file"""
    if path not in _PREP:
        land = load_land(path)
        simple = land.simplify(5)
        _PREP[path] = (land, prep(simple.buffer(tol, quad_segs=2)), prep(simple.buffer(WATER_OK_M, quad_segs=2)))
    return _PREP[path]


class Cam:
    """parallel camera looking north (mockups/v6/render_v6.py Cam)"""

    def __init__(self, meta, views):
        c = meta["camera"]
        self.W, self.H = meta.get("w", 2400), meta.get("h", 1350)
        lon, lat = c["lon_lat_centre"]
        self.cx, self.cy = T.transform(lon, lat)
        self.k = 1.0 / c["m_per_px"]
        self.se = math.sin(math.radians(c["elev_deg"]))
        oy = c.get("oy")
        if oy is None and views and meta.get("view") in views:
            oy = views[meta["view"]].get("camera", {}).get("oy")
        self.oy = 0.5 if oy is None else oy
        self.oval = meta.get("clip_oval_3414")

    def P(self, x, y):
        return self.W / 2 + (x - self.cx) * self.k, self.H * self.oy - (y - self.cy) * self.se * self.k

    def ground(self, X, Y):
        return self.cx + (X - self.W / 2) / self.k, self.cy - (Y - self.H * self.oy) / (self.se * self.k)

    def frame(self):
        x0, y1 = self.ground(0, 0)
        x1, y0 = self.ground(self.W, self.H)
        fr = box(x0, y0, x1, y1)
        if self.oval:
            o = self.oval
            t = np.linspace(0, 2 * np.pi, 96, endpoint=False)
            fr = fr.intersection(Polygon(np.c_[o["cx"] + o["a"] * np.cos(t), o["cy"] + o["b"] * np.sin(t)]))
        return fr


def year_of(meta):
    y = meta.get("year", meta.get("era"))
    return 2055 if y == "far" else int(y)


# ----------------------------------------------------------------------------- land checks (once per land file)
def land_vs_reference(land, refland, year, min_ha, label):
    """patches where the drawn land and a reference land mask of the same year disagree"""
    out = []
    a, b = land.simplify(5), refland.simplify(5)
    for kind, g, sev in (("extra_land_vs_ref", a.difference(b.buffer(40)), "FAIL"),
                         ("missing_land_vs_ref", b.difference(a.buffer(40)), "FAIL")):
        for p in getattr(g, "geoms", [g]):
            p = p.buffer(-15).buffer(15)
            if p.is_empty or p.area < min_ha * 1e4:
                continue
            out.append(_poly(kind, sev, p, f"{p.area/1e4:.0f} ha {'drawn but not in' if kind.startswith('extra') else 'in'} "
                                           f"{label}{'' if kind.startswith('extra') else ' but not drawn'} ({year})"))
    return out


def land_checks(land, year, ref, sla, tol_pct):
    out = []
    km2 = land.area / 1e6
    if sla is not None and year <= 2026:
        s = sla.get(year)
        if s is not None:
            d = km2 - s
            sev = "FAIL" if abs(d) > s * tol_pct / 100 else "OK"
            out.append(dict(check="land_area_vs_SLA", severity=sev, msg=f"{km2:.1f} km2 drawn vs SLA {s:.1f} km2 ({d:+.1f})",
                            value=round(d, 1)))
    parts = list(getattr(land, "geoms", [land]))
    if ref is not None:
        refs = list(getattr(ref, "geoms", [ref]))
        rtree = gpd.GeoSeries(refs).sindex
        by = {}
        for p in parts:
            hits = list(rtree.query(p, predicate="intersects"))
            if not hits:
                if p.area > 1e4:
                    out.append(_poly("phantom_land", "FAIL", p, f"{p.area/1e4:.1f} ha land plate on no reference island"))
                continue
            i = max(hits, key=lambda h: refs[h].intersection(p).area)
            by.setdefault(i, []).append(p)
            outside = p.difference(ref).area
            if outside > 5e4 and outside > 0.3 * p.area and year <= 2026:
                out.append(_poly("land_outside_reference", "WARN", p,
                                 f"{outside/1e4:.0f} ha of this plate is sea in the reference coastline"))
        for i, ps in by.items():
            if len(ps) < 2:
                continue
            ps.sort(key=lambda q: -q.area)
            for p in ps[1:]:
                if p.area < 5e3:
                    continue
                c = p.representative_point()
                allow = [a for a in ALLOW_SPLIT if a[3] <= year < a[4] and math.hypot(*(np.subtract(T.transform(a[0], a[1]), (c.x, c.y)))) < a[2]]
                rect = p.area / max(p.minimum_rotated_rectangle.area, 1)
                sev = "WARN" if allow else "FAIL"
                why = f" (allowed: {allow[0][5]})" if allow else ""
                out.append(_poly("detached_plate", sev, p, f"{p.area/1e4:.1f} ha piece split from its island, gap "
                                                           f"{p.distance(ps[0]):.0f} m, rectangularity {rect:.2f}{why}"))
    for p in parts:
        rect = p.area / max(p.minimum_rotated_rectangle.area, 1)
        if 2e4 < p.area < 3e6 and rect > 0.85:
            out.append(_poly("rectangular_plate", "WARN", p, f"{p.area/1e4:.0f} ha near-rectangular plate (rect {rect:.2f})"))
        for h in p.interiors:
            hp = Polygon(h)
            if hp.area > 1e4:
                out.append(_poly("hole_in_plate", "FAIL", hp, f"{hp.area/1e4:.1f} ha hole drawn as sea inside the land "
                                                             "(reservoir/river should be painted on the plate)"))
    return out


def _poly(check, sev, g, msg):
    c = g.representative_point()
    lon, lat = TI.transform(c.x, c.y)
    return dict(check=check, severity=sev, msg=msg, lon=round(lon, 5), lat=round(lat, 5), geom=g)


# ----------------------------------------------------------------------------- render checks
def render_checks(meta, cam, lpath, items, events, must, args):
    year = year_of(meta)
    era = meta.get("era")
    yr_key = "far" if era == "far" else year
    out = []
    fr = cam.frame()
    frp = prep(fr)
    land, pl, near = prepped(lpath, args.land_tol)
    anchors = meta.get("items", {})

    def add(check, sev, msg, iid=None, x=None, y=None):
        d = dict(check=check, severity=sev, msg=msg, id=iid)
        if x is not None:
            lon, lat = TI.transform(x, y)
            X, Y = cam.P(x, y)
            d.update(lon=round(lon, 5), lat=round(lat, 5), X=round(float(X), 1), Y=round(float(Y), 1))
        out.append(d)

    # items
    for iid, r in items.items():
        if r["lon"] is None:
            continue
        x, y = T.transform(r["lon"], r["lat"])
        vis = visible(r, yr_key)
        inside = frp.contains(Point(x, y))
        a = anchors.get(iid)
        if a is not None and not vis:
            add("anchored_wrong_era", "FAIL", f"{iid} anchored but not standing in {yr_key}", iid, x, y)
        if not (vis and inside):
            continue
        if a is None and r["category"] not in AREA_CATS:
            add("missing_anchor", "WARN", f"{iid} stands in {yr_key} and is in frame but has no anchor", iid, x, y)
        if a is not None:
            X, Y = cam.P(x, y)
            dx, dy = a[0] - X / cam.W * 100, a[1] - Y / cam.H * 100
            if math.hypot(dx, dy) > args.anchor_tol:
                add("anchor_drift", "FAIL", f"{iid} anchor off projection by ({dx:+.2f}%, {dy:+.2f}%)", iid, x, y)
        P = Point(x, y)
        if r["category"] in AREA_CATS:
            continue
        if not pl.contains(P):
            if LINEAR_RX.search(iid):
                d = land.distance(P)
                if d > 1500:
                    add("item_in_sea", "FAIL", f"{iid} (line) anchor point {d:.0f} m from {year} land", iid, x, y)
            elif iid in WATER_OK_IDS or "bridge" in iid:
                if not near.contains(P):
                    add("item_in_sea", "FAIL", f"{iid} ({r['category']}) > {WATER_OK_M} m from {year} land", iid, x, y)
            else:
                d = land.distance(P)
                add("item_in_sea", "FAIL", f"{iid} ({r['category']}) not on {year} land ({d:.0f} m off)", iid, x, y)

    # events: only those dated up to the render year; each pin is tested on the land of its own year
    ev_anch = meta.get("events", {})
    n_future = 0
    for k in ev_anch:
        e = events.get(str(k))
        if e is None:
            add("event_unknown", "WARN", f"event key {k} not found in events list")
            continue
        if e.get("lon") is None:
            continue
        ey = e.get("y")
        ey = int(ey) if isinstance(ey, (int, float)) or str(ey).isdigit() else year
        if ey > year:
            n_future += 1
            continue
        if str(e.get("id", "")).startswith("item_"):
            continue                      # synthetic 'item opens' events: covered by the item checks
        x, y = T.transform(e["lon"], e["lat"])
        P = Point(x, y)
        cat = e.get("c", e.get("category", ""))
        ep, _ = resolve_land(args._land_tpl, ey)
        eland, epl, _n = prepped(str(ep), args.land_tol)
        if not epl.contains(P):
            sev = "WARN" if cat in SEA_OK_EVENT_CATS else "FAIL"
            add("pin_in_sea", sev, f"event {e.get('id')} ({cat}) pinned {eland.distance(P):.0f} m off {ey} land", e.get("id"), x, y)
        for iid in e.get("items", []) or []:
            r = items.get(iid)
            if r is None:
                add("pin_unknown_item", "FAIL", f"event {e.get('id')} links unknown item {iid}", e.get("id"), x, y)
                continue
            if r["lon"] is None or r["category"] in AREA_CATS or LINEAR_RX.search(iid):
                continue
            xi, yi = T.transform(r["lon"], r["lat"])
            d = math.hypot(xi - x, yi - y)
            if d > args.max_pin_dist:
                sev = "FAIL" if r["category"] in POINT_CATS else "WARN"
                add("pin_far_from_item", sev, f"event {e.get('id')} pinned {d:.0f} m from linked item {iid}", e.get("id"), x, y)
    if n_future:
        add("events_after_year", "INFO", f"{n_future} anchored events are dated after {year} (not checked here)")

    # must-show
    name = re.sub(r"^v\d+_", "", meta.get("view", ""))
    for key, spec in must.items():
        if key.startswith("_") or key not in name:
            continue
        for iid in spec.get("all", []):
            r = items.get(iid)
            if r is None:
                add("must_show_unknown", "WARN", f"must-show id {iid} not in catalogue")
                continue
            if not visible(r, yr_key):
                continue
            x, y = T.transform(r["lon"], r["lat"])
            a = anchors.get(iid)
            if not frp.contains(Point(x, y)):
                add("must_show_out_of_frame", "FAIL", f"{iid} is outside the {name} frame/board", iid, x, y)
            elif a is None:
                add("must_show_missing", "FAIL", f"{iid} has no anchor", iid, x, y)
            elif not a[3]:
                add("must_show_culled", "FAIL", f"{iid} anchored but not drawn (decluttered away)", iid, x, y)
        for grp in spec.get("any", []):
            vis = [i for i in grp if i in items and visible(items[i], yr_key)]
            if vis and not any(anchors.get(i, [0, 0, 0, 0])[3] for i in vis):
                r = items[vis[0]]
                x, y = T.transform(r["lon"], r["lat"])
                add("must_show_group_missing", "FAIL", f"none of {vis} drawn", vis[0], x, y)

    # tokens (optional, v8)
    toks = meta.get("tokens") or []
    water = args._water
    bad = 0
    for t in toks:
        lon, lat, code = (t["lon"], t["lat"], t.get("code")) if isinstance(t, dict) else (t[0], t[1], t[2] if len(t) > 2 else None)
        x, y = T.transform(lon, lat)
        P = Point(x, y)
        if not pl.contains(P) or (water is not None and water.contains(P) and code not in (None, "water")):
            bad += 1
            if bad <= 200:
                add("token_off_land", "FAIL", f"generic token '{code}' on sea/water", None, x, y)
    if toks:
        add("tokens_checked", "INFO", f"{len(toks)} tokens, {bad} on sea/water")
    elif args.require_tokens:
        add("tokens_missing", "FAIL", "render JSON has no 'tokens' list; cannot check generic buildings on water")
    return out


# ----------------------------------------------------------------------------- annotation
def annotate(img_path, out_path, cam, findings, land_findings, title=""):
    """numbered markers on the render + a legend strip underneath"""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(img_path).convert("RGB")
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 17)
        big = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 22)
    except Exception:
        font = big = ImageFont.load_default()
    col = {"FAIL": (220, 20, 40), "WARN": (240, 130, 0)}
    fr = cam.frame()
    marks = []
    for f in land_findings:
        if f["severity"] in col and f.get("geom") is not None and f["geom"].intersects(fr):
            marks.append(("L", f))
    for f in findings:
        if f["severity"] in col and "X" in f and -20 <= f["X"] <= cam.W + 20 and -20 <= f["Y"] <= cam.H + 20:
            marks.append(("P", f))
    marks.sort(key=lambda m: (m[1]["severity"] != "FAIL", m[1]["check"]))
    marks = marks[:60]
    rows = (len(marks) + 1) // 2
    canvas = Image.new("RGB", (im.width, im.height + 40 + 22 * rows), "white")
    canvas.paste(im, (0, 0))
    d = ImageDraw.Draw(canvas)
    for n, (kind, f) in enumerate(marks, 1):
        c = col[f["severity"]]
        if kind == "L":
            g = f["geom"]
            for poly in getattr(g, "geoms", [g]):
                xy = np.asarray(poly.exterior.coords)
                X, Y = cam.P(xy[:, 0], xy[:, 1])
                d.line(list(zip(X.tolist(), Y.tolist())), fill=c, width=4)
            p = g.representative_point()
            X, Y = cam.P(p.x, p.y)
        else:
            X, Y = f["X"], f["Y"]
            d.ellipse([X - 14, Y - 14, X + 14, Y + 14], outline=c, width=4)
        d.text((X + 14, Y - 26), str(n), fill=c, font=big, stroke_width=3, stroke_fill="white")
        txt = f"{n}. [{f['severity']}] {f['check']}: {f.get('msg', '')}"[:118]
        cx = 10 + (n - 1) % 2 * (im.width // 2)
        cy = im.height + 34 + (n - 1) // 2 * 22
        d.text((cx, cy), txt, fill=c, font=font)
    d.text((10, im.height + 6), title + f"   ({len(marks)} markers shown; full list in results.csv)", fill=(30, 43, 60), font=big)
    canvas.save(out_path)


# ----------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".")
    ap.add_argument("--render", action="append", required=True, help="render JSON path or glob (repeatable)")
    ap.add_argument("--land", required=True, help="land mask file or template with {year} (GeoJSON/GPKG, any CRS)")
    ap.add_argument("--items", default="data/catalog/items.csv")
    ap.add_argument("--timeline", default="data/catalog/timeline_v2.csv")
    ap.add_argument("--events-json", default=None, help="events list with 'i' keys used by render JSON (v7: mockups/v7/cache/events.json)")
    ap.add_argument("--views", default=None, help="views.json (supplies camera oy if the render JSON lacks it)")
    ap.add_argument("--must-show", default=str(HERE / "must_show.json"))
    ap.add_argument("--ref-islands", default=str(HERE / "ref" / "osm_land_2026.geojson"))
    ap.add_argument("--ref-land", default=None, help="optional reference land of the same year (file or {year} template), "
                    "e.g. the rebuilt historic coastlines; patches that disagree by > --ref-min-ha are reported")
    ap.add_argument("--ref-min-ha", type=float, default=20.0)
    ap.add_argument("--sla", default="data/land_area_timeseries.csv")
    ap.add_argument("--water", default=None, help="optional water-body polygons (tokens must not sit on them)")
    ap.add_argument("--area-tol-pct", type=float, default=1.5)
    ap.add_argument("--land-tol", type=float, default=30.0, help="metres of slack for on-land tests")
    ap.add_argument("--anchor-tol", type=float, default=0.5, help="% of frame")
    ap.add_argument("--max-pin-dist", type=float, default=750.0)
    ap.add_argument("--require-tokens", action="store_true")
    ap.add_argument("--annotate", default=None, help="directory for annotated PNGs")
    ap.add_argument("--out", default=None, help="directory for results.json / results.md")
    args = ap.parse_args(argv)
    R = Path(args.root)
    rp = lambda p: p if p is None or Path(p).is_absolute() else str(R / p)

    renders = []
    for pat in args.render:
        renders += sorted(glob.glob(rp(pat))) or [rp(pat)]
    renders = [r for r in renders if r.endswith(".json") and not r.endswith("views.json")]
    items = load_items(rp(args.items))
    if args.events_json:
        ev = json.loads(Path(rp(args.events_json)).read_text())
        events = {str(e["i"]): e for e in ev}
        events.update({e["id"]: e for e in ev})
    else:
        tl = pd.read_csv(rp(args.timeline))
        events = {}
        for i, e in tl.iterrows():
            rec = dict(id=e["id"], y=int(e["year"]) if not pd.isna(e["year"]) else None, c=e["category"],
                       lon=None if pd.isna(e["lon"]) else float(e["lon"]), lat=None if pd.isna(e["lat"]) else float(e["lat"]),
                       items=[s.strip() for s in re.split(r"[;|,]", str(e["item_ids"])) if s.strip() and s.strip() != "nan"])
            events[e["id"]] = rec
    views = json.loads(Path(rp(args.views)).read_text()) if args.views else None
    must = json.loads(Path(rp(args.must_show)).read_text()) if args.must_show and Path(rp(args.must_show)).exists() else {}
    ref = None
    if args.ref_islands and Path(rp(args.ref_islands)).exists():
        ref = gpd.read_file(rp(args.ref_islands)).to_crs(3414).geometry.buffer(0).union_all()
    sla = None
    if args.sla and Path(rp(args.sla)).exists():
        s = pd.read_csv(rp(args.sla))
        s = s[s.series == "SLA_as_at_December"]
        sla = dict(zip(s.year.astype(int), s.land_area_km2.astype(float)))
    args._land_tpl = rp(args.land)
    args._water = prep(gpd.read_file(rp(args.water)).to_crs(3414).union_all()) if args.water else None

    all_find, land_cache, summary = [], {}, []
    for rpath in renders:
        meta = json.loads(Path(rpath).read_text())
        meta.setdefault("view", Path(rpath).stem)
        year = year_of(meta)
        lpath, lyear = resolve_land(rp(args.land), min(year, 2100))
        land = load_land(str(lpath))
        if str(lpath) not in land_cache:
            land_cache[str(lpath)] = land_checks(land, lyear or year, ref, sla, args.area_tol_pct)
            if args.ref_land:
                rpth, ry = resolve_land(rp(args.ref_land), lyear or year)
                if ry is None or abs(ry - (lyear or year)) <= 1:
                    land_cache[str(lpath)] += land_vs_reference(land, load_land(str(rpth)), lyear or year, args.ref_min_ha, Path(rpth).name)
            elif ref is not None and (lyear or year) >= 2024:
                land_cache[str(lpath)] += land_vs_reference(land, ref, lyear or year, args.ref_min_ha, "OSM coastline 2026")
        lf = land_cache[str(lpath)]
        cam = Cam(meta, views)
        fr = cam.frame()
        lf_here = [f for f in lf if f.get("geom") is None or f["geom"].intersects(fr)]
        rf = render_checks(meta, cam, str(lpath), items, events, must, args)
        for f in lf_here + rf:
            g = {k: v for k, v in f.items() if k != "geom"}
            g.update(render=meta["view"], year=year, land_file=Path(lpath).name)
            all_find.append(g)
        nf = sum(1 for f in lf_here + rf if f["severity"] == "FAIL")
        nw = sum(1 for f in lf_here + rf if f["severity"] == "WARN")
        summary.append((meta["view"], year, Path(lpath).name, nf, nw))
        if args.annotate:
            Path(rp(args.annotate)).mkdir(parents=True, exist_ok=True)
            stem = Path(rpath).with_suffix("")
            img = next((Path(str(stem) + e) for e in (".png", ".jpg") if Path(str(stem) + e).exists()), None)
            if img:
                annotate(img, Path(rp(args.annotate)) / f"{meta['view']}_qa.png", cam, rf, lf_here,
                         title=f"QA {meta['view']}  year {year}  land {Path(lpath).name}")

    lines = ["| render | year | land file | FAIL | WARN |", "|---|---|---|---|---|"]
    lines += [f"| {v} | {y} | {lf} | {a} | {b} |" for v, y, lf, a, b in summary]
    by = pd.DataFrame(all_find)
    if len(by):
        piv = by[by.severity.isin(["FAIL", "WARN"])].groupby(["check", "severity"]).size().reset_index(name="n")
        lines += ["", "| check | severity | count |", "|---|---|---|"] + [f"| {a} | {b} | {c} |" for a, b, c in piv.values]
    md = "\n".join(lines)
    print(md)
    if args.out:
        o = Path(rp(args.out))
        o.mkdir(parents=True, exist_ok=True)
        (o / "results.json").write_text(json.dumps(all_find, indent=1, default=str))
        (o / "results.md").write_text(md + "\n")
        if len(by):
            by.to_csv(o / "results.csv", index=False)
    return 1 if any(s[3] for s in summary) else 0


if __name__ == "__main__":
    sys.exit(main())
