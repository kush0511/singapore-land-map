"""Export the data the static website needs (site/data/...) from the v8 pipeline outputs.

  data/events.json        the 458 timeline events (board/build_timeline.py -> build/events.json), each routed to an
                          era pyramid (2003 / 2008 / 2014 / 2019 / 2025 / 2030 / far) with a camera target
  data/views.json         eras (label, Master Plan edition, lon/lat -> pixel projection of the island camera),
                          the 10 district close-ups as zoom presets, and the 27 flat renders
  data/changes/index.json what changed between consecutive eras (prototype change geometry, lon/lat or island-render
                          pixels), used by the era transitions, the event highlight and the 'Show changes' overlay:
    land_<era>.json       reclamation patches that became land in (previous era, era], with first year, area and
                          the point on the old shore they grow from; for 2030 / far the future reclamation shapes
    coast_<era>.json      the era's coastline (land outline) as polylines, drawn as the dashed ghost of the old shore
    zoning_<era>.json     Master Plan zoning changes vs the previous edition (>= 3 ha), coloured by the new class
    items_<era>.json      landmarks that appear (rise) or disappear (dissolve) vs the previous era: silhouette boxes
                          in island-render pixels (2400 px wide frame)
    events.json           per-event highlight geometry (an item box that rises, or a reclamation patch)

The renderer can replace any of these with exact pyramid-pixel geometry (space 'px', px_width = pyramid width).

usage: uv run --project mockups/v8 python -I mockups/v8/board/export_site.py <site_dir>
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import shapely
from pyproj import Transformer
from shapely.geometry import Point, shape
from shapely.ops import nearest_points, transform as shp_transform, unary_union

HERE = Path(__file__).resolve().parent
V8 = HERE.parent
ROOT = V8.parents[1]
R = V8 / "renders"
sys.path.insert(0, str(V8))
from views import VIEWS  # noqa: E402
from pipeline.catalog import load_items  # noqa: E402

TO3414 = Transformer.from_crs(4326, 3414, always_xy=True)
TO4326 = Transformer.from_crs(3414, 4326, always_xy=True)
ERAS = ["2003", "2008", "2014", "2019", "2025", "2030", "far"]
ERA_YEAR = {"2003": 2003, "2008": 2008, "2014": 2014, "2019": 2019, "2025": 2025, "2030": 2030, "far": 2055}
ERA_LABEL = {"far": "2040s–50s"}
W, H = 2400, 1350
GROUP_COL = {"Residential": "#E9B949", "Commercial & mixed-use": "#5E9BE0", "Industrial & business": "#9D7BD0",
             "Port & airport": "#7F8DA3", "Institutional": "#E2788A", "Defence (Special Use)": "#8C935C",
             "Reserve site (use undetermined)": "#A89F8C", "Parks & open space": "#5FAE45",
             "Sports & recreation (incl. golf)": "#93B83A", "Waterbody": "#2F8FC0", "Utility": "#7C8794",
             "Agriculture": "#A3B84F", "Cemetery": "#7E9471"}


def r5(v):
    return round(float(v), 5)


def to3414(g):
    return shp_transform(lambda x, y, z=None: TO3414.transform(x, y), g)


def to4326(g):
    return shp_transform(lambda x, y, z=None: TO4326.transform(x, y), g)


def rings(g, tol):
    """exterior rings of a (multi)polygon in EPSG:3414, simplified, as lon/lat lists"""
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.geom_type != "Polygon":
            continue
        q = p.simplify(tol)
        if q.is_empty:
            continue
        for qq in getattr(q, "geoms", [q]):
            xs, ys = TO4326.transform(*np.asarray(qq.exterior.coords).T)
            out.append([[r5(a), r5(b)] for a, b in zip(xs, ys)])
    return out


def lines(g, tol):
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty:
            continue
        q = p.simplify(tol)
        for ring in [q.exterior, *q.interiors] if q.geom_type == "Polygon" else []:
            if ring.length < 400:
                continue
            xs, ys = TO4326.transform(*np.asarray(ring.coords).T)
            out.append([[r5(a), r5(b)] for a, b in zip(xs, ys)])
    return out


def read3414(path):
    d = json.loads(Path(path).read_text())
    return [(f["properties"], to3414(shape(f["geometry"]))) for f in d["features"]]


def land(year):
    year = min(int(year), 2025)
    p = ROOT / "data" / "coastline" / f"land_{year}.geojson"
    return shapely.make_valid(unary_union([g for _, g in read3414(p)])).buffer(0)


def camera_affine(v):
    """lon/lat -> full-frame pixel affine of an orthographic view (ground plane), fitted on a grid: max error
    about 0.2 px on the 2400 px island frame. [[a, b, c], [d, e, f]]: px = a*lon + b*lat + c, py = d*lon + e*lat + f"""
    cx, cy = TO3414.transform(v["lon"], v["lat"])
    Wm = float(v["width_m"])
    Hm = Wm * H / W
    a = math.radians(v["azim"])
    se = math.sin(math.radians(v["elev"]))
    A, B = [], []
    span = Wm / 111320 * 0.7
    for lo in np.linspace(v["lon"] - span, v["lon"] + span, 31):
        for la in np.linspace(v["lat"] - span * 0.7, v["lat"] + span * 0.7, 31):
            X, Y = TO3414.transform(lo, la)
            dx, dy = X - cx, Y - cy
            r = dx * math.cos(a) - dy * math.sin(a)
            f = dx * math.sin(a) + dy * math.cos(a)
            A.append([lo, la, 1.0])
            B.append([(r / Wm + 0.5) * W, (0.5 - f * se / Hm) * H])
    M = np.linalg.lstsq(np.array(A), np.array(B), rcond=None)[0]
    return [[float(M[0, 0]), float(M[1, 0]), float(M[2, 0])], [float(M[0, 1]), float(M[1, 1]), float(M[2, 1])]]


def era_of(y):
    if y < 2025:
        return str(min(v for v in (2003, 2008, 2014, 2019, 2025) if v >= y))
    if y == 2025:
        return "2025"
    return "2030" if y <= 2030 else "far"


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))
    return path.stat().st_size


def item_box(a):
    """render anchor [x%, ground y%, top y%, drawn] -> silhouette box [x0, y0, x1, y1] in 2400 x 1350 px"""
    x, gy, ty = a[0] * W / 100, a[1] * H / 100, a[2] * H / 100
    h = max(gy - ty, 6.0)
    w = max(10.0, min(44.0, 0.8 * h))
    return [round(x - w / 2, 1), round(ty - 2, 1), round(x + w / 2, 1), round(gy + 3, 1)]


def main(site):
    site = Path(site)
    out = site / "data"
    ev = json.loads((V8 / "build" / "events.json").read_text())
    items = {r["id"]: r for r in load_items(ROOT)}
    J = {n: json.loads((R / f"{n}.json").read_text()) for n in VIEWS if (R / f"{n}.json").exists()}
    isl = {e: J[f"v8_island_{e}"] for e in ERAS}

    # ---------------------------------------------------------------- views.json
    eras = []
    for e in ERAS:
        v = VIEWS[f"v8_island_{e}"]
        eras.append(dict(id=e, label=ERA_LABEL.get(e, e), year=ERA_YEAR[e], master_plan=v["master_plan"],
                         render=f"v8_island_{e}", width_m=v["width_m"], lonlat_to_px=camera_affine(v),
                         px_width=W, px_height=H,
                         camera=dict(lon=v["lon"], lat=v["lat"], width_m=v["width_m"], elev_deg=v["elev"],
                                     azim_deg=v["azim"], z_exaggeration=v["zx"], slab_m=v["slab_m"])))
    presets = []
    for n, v in VIEWS.items():
        if n.endswith("_now") and v.get("district"):
            presets.append(dict(id=v["district"], label=v["label"], lon=v["lon"], lat=v["lat"], width_m=v["width_m"]))
    flats = [dict(id=n, label=VIEWS[n].get("label") or "Whole island", title=VIEWS[n]["title"],
                  master_plan=J[n].get("master_plan") or "MP2025") for n in J]
    dump(out / "views.json", dict(eras=eras, presets=presets, renders=flats))

    # ---------------------------------------------------------------- change geometry
    ch = out / "changes"
    sizes = {}
    lands = {e: land(ERA_YEAR[e]) for e in ERAS[:5]}
    patches = [(p, g) for p, g in read3414(ROOT / "data" / "coastline" / "reclamation_patches.geojson")
               if p["change"] == "gain"]
    yearly = {}

    def shore_origin(g, y):
        if y not in yearly:
            yearly[y] = land(y - 1) if y > 2003 else lands["2003"]
        L = yearly[y]
        try:
            q = nearest_points(L.boundary, g.centroid)[0]
        except Exception:  # noqa: BLE001
            q = g.centroid
        lo, la = TO4326.transform(q.x, q.y)
        return [r5(lo), r5(la)]

    fut = json.loads((ROOT / "mockups" / "design-kit" / "future_shapes.geojson").read_text())
    for i, e in enumerate(ERAS):
        y1 = ERA_YEAR[e]
        y0 = ERA_YEAR[ERAS[i - 1]] if i else None
        feats = []
        if e in ("2030", "far"):
            base = lands["2025"]

            for f in fut["features"]:
                p = f["properties"]
                if "(water)" in str(p.get("name")):
                    continue
                m = re.search(r"(\d{4})(s?)", str(p.get("year_label") or ""))
                yy = int(m.group(1)) + (5 if m and m.group(2) == "s" else 0) if m else 2040
                g = to3414(shape(f["geometry"])).buffer(0).difference(base).buffer(0)
                show_in = "2030" if yy <= 2030 else "far"
                if show_in != e or g.area < 5e4:
                    continue
                lo, la = TO4326.transform(g.centroid.x, g.centroid.y)
                q = nearest_points(base.boundary, g.centroid)[0]
                qo = TO4326.transform(q.x, q.y)
                feats.append(dict(y=yy, ha=round(g.area / 1e4), name=p.get("project") or p.get("name"),
                                  label=p.get("year_label"), o=[r5(qo[0]), r5(qo[1])], c=[r5(lo), r5(la)],
                                  rings=rings(g, 12), plan=1))

        elif y0 is not None:
            for p, g in patches:
                fy = int(p["first_year"])
                if y0 < fy <= y1 and p["area_ha"] >= 1.0:
                    lo, la = TO4326.transform(g.centroid.x, g.centroid.y)
                    feats.append(dict(y=fy, ha=round(p["area_ha"], 1), o=shore_origin(g, fy), c=[r5(lo), r5(la)],
                                      rings=rings(g, 12)))
        feats.sort(key=lambda f: (f["y"], -f["ha"]))
        sizes[f"land_{e}"] = dump(ch / f"land_{e}.json", dict(space="lonlat", era=e, from_era=ERAS[i - 1] if i else None,
                                                             years=[y0, y1], patches=feats))
        if e in lands:
            sizes[f"coast_{e}"] = dump(ch / f"coast_{e}.json", dict(space="lonlat", era=e, lines=lines(lands[e], 12)))

    # zoning changes per MP edition pair
    MP = {"2008": "2003_2008", "2014": "2008_2014", "2019": "2014_2019", "2025": "2019_2025"}
    for e, pair in MP.items():
        zz = []
        for p, g in read3414(ROOT / "data" / "derived" / f"change_{pair}.geojson"):
            col = GROUP_COL.get(p.get("to_group"))
            if col is None or p.get("area_ha", 0) < 3 or p.get("change_type") == "dropped from plan":
                continue
            rr = rings(g, 10)
            if rr:
                zz.append(dict(to=p["to_group"], fr=p.get("from_group"), ha=p["area_ha"], col=col, rings=rr))
        sizes[f"zoning_{e}"] = dump(ch / f"zoning_{e}.json", dict(space="lonlat", era=e, mp_pair=pair, polys=zz))

    # landmarks that appear / disappear between consecutive island eras
    for i, e in enumerate(ERAS):
        cur = isl[e]["items"]
        prev = isl[ERAS[i - 1]]["items"] if i else {}
        new, gone = [], []
        for iid, a in cur.items():
            if a[3] and not (iid in prev and prev[iid][3]) and i:
                it = items.get(iid, {})
                new.append(dict(id=iid, name=it.get("name") or iid, y=int(it["year_from"]) if it.get("year_from") else
                                ERA_YEAR[e], plan=int(e in ("2030", "far") and iid not in isl["2025"]["items"]),
                                box=item_box(a)))
        for iid, a in prev.items():
            if a[3] and not (iid in cur and cur[iid][3]):
                it = items.get(iid, {})
                gone.append(dict(id=iid, name=it.get("name") or iid,
                                 y=int(it["year_to"]) if it.get("year_to") else ERA_YEAR[e], box=item_box(a)))
        new.sort(key=lambda d: d["y"])
        sizes[f"items_{e}"] = dump(ch / f"items_{e}.json", dict(space="px", px_width=W, px_height=H, era=e,
                                                               new=new, gone=gone))

    # ---------------------------------------------------------------- events.json + per-event highlight
    rows, hl = [], {}
    landj = {e: json.loads((ch / f"land_{e}.json").read_text()) for e in ERAS}
    for e in ev:
        era = era_of(e["y"])
        pin = bool(e["pin"] and e["lon"] is not None)
        h = None
        if pin:
            ja = isl[era]["items"]
            boxes = [dict(id=i, box=item_box(ja[i])) for i in e["items"] if i in ja and ja[i][3]]
            if boxes:
                h = dict(kind="rise", space="px", px_width=W, boxes=boxes[:3])
            elif e["c"] in ("reclamation", "port_airport"):
                X, Y = TO3414.transform(e["lon"], e["lat"])
                P = Point(X, Y)
                best = []
                for f in landj[era]["patches"]:
                    if abs(f["y"] - e["y"]) > 1 and not f.get("plan"):
                        continue
                    cx, cy = TO3414.transform(*f["c"])
                    if math.hypot(cx - P.x, cy - P.y) < (6000 if f.get("plan") else 3500):
                        best.append(f)
                if best:
                    best.sort(key=lambda f: -f["ha"])
                    h = dict(kind="patch", space="lonlat", patches=[dict(o=f["o"], rings=f["rings"], ha=f["ha"], y=f["y"])
                                                                    for f in best[:4]])
        if h:
            hl[e["id"]] = h
        rows.append(dict(id=e["id"], y=e["y"], yl=e["yl"], d=e["d"], c=e["c"], t=e["t"], s=e["s"], p=e["p"],
                         f=e["f"], era=era, lon=e["lon"] if pin else None, lat=e["lat"] if pin else None,
                         src=e.get("src") or "", hl=int(bool(h))))
    sizes["events_hl"] = dump(ch / "events.json", hl)
    dump(out / "events.json", rows)
    dump(ch / "index.json", dict(version=1, eras=ERAS, files={k: f"{k}.json" for k in sizes if k != "events_hl"},
                                 events="events.json",
                                 note="prototype change geometry derived from the coastline / Master Plan data and the "
                                      "island render anchors; the renderer may replace files with pyramid-pixel versions"))
    # landmark library grid: catalogue items that have a preview sheet
    lm = []
    src_of = {}
    for n in J:
        src_of.update(J[n].get("item_source", {}))
    for f in sorted((V8 / "previews").glob("*.png")):
        it = items.get(f.stem)
        if not it:
            continue
        lm.append(dict(id=f.stem, name=it["name"], y=int(it["year_from"]) if it.get("year_from") else None,
                       status=it.get("status") or "", cat=it.get("category") or "", district=it.get("district") or "",
                       model=src_of.get(f.stem, "")))
    dump(out / "landmarks.json", lm)
    print("events", len(rows), "with pin", sum(r["lon"] is not None for r in rows), "highlights", len(hl))
    print({k: f"{v / 1024:.0f} KB" for k, v in sizes.items()})


if __name__ == "__main__":
    main(sys.argv[1])
