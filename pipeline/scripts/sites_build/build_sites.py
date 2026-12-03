"""Build data/sites_inventory.csv + .geojson and data/land_area_timeseries.csv.

Usage: python3 -I build_sites.py <project_dir> <scratch_dir>
Reads (never writes) data/derived/change_*.geojson. Inputs in scratch_dir:
  sites_draft.jsonl  one JSON object per site (blank fields omitted; "src" = URL keys;
                     optional "patch" = "<period>#<feature index>" to snap to a MP change patch)
  urls.tsv           URL key -> URL
"""
import csv
import json
import os
import sys

COLS = ["id", "name", "category", "subcategory", "from_use", "to_use", "area_ha", "area_note",
        "year_announced", "year_start", "year_complete_planned", "year_complete_actual", "status",
        "lat", "lon", "coord_source", "lead_agency", "homes_planned", "key_fact", "source_url",
        "confidence"]
NUM = {"area_ha": float, "year_announced": int, "year_start": int, "year_complete_planned": int,
       "year_complete_actual": int, "lat": float, "lon": float, "homes_planned": int}
ENUMS = {
    "category": {"reclamation", "port_airport", "defence", "housing_redevelopment", "industry",
                 "nature_cleared", "nature_protected", "agriculture", "cemetery", "golf_recreation",
                 "utilities_water", "transport", "coastal_protection", "underground"},
    "status": {"completed", "under_way", "committed", "proposed", "study"},
    "coord_source": {"sourced", "estimated_by_researcher", "matched_master_plan_patch"},
    "confidence": {"high", "medium", "low"},
}
MP_URL_KEYS = {"2003_2025": ["MP2003", "MP2025"], "2019_2025": ["MP2019", "MP2025"]}
BBOX = (1.15, 1.48, 103.59, 104.10)  # lat min/max, lon min/max
BBOX_EXEMPT = {"pedra_branca_expansion"}  # outlying islet, genuinely outside the mainland box


def centroid(geom):
    """Area-weighted centroid (lat, lon) of a Polygon/MultiPolygon, holes subtracted."""
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    tot = sx = sy = 0.0
    for rings in polys:
        for i, ring in enumerate(rings):
            a = cx = cy = 0.0
            pts = [tuple(p[:2]) for p in ring]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                c = x0 * y1 - x1 * y0
                a += c
                cx += (x0 + x1) * c
                cy += (y0 + y1) * c
            if a == 0:
                continue
            a *= 0.5
            cx, cy = cx / (6 * a), cy / (6 * a)
            w = abs(a) if i == 0 else -abs(a)
            tot += w
            sx += w * cx
            sy += w * cy
    return sy / tot, sx / tot


def load_patches(derived):
    out = {}
    for period in MP_URL_KEYS:
        with open(os.path.join(derived, f"change_{period}.geojson")) as f:
            out[period] = json.load(f)["features"]
    return out


def build_rows(draft_path, urls, patches):
    rows, problems = [], []
    with open(draft_path) as f:
        drafts = [json.loads(line) for line in f if line.strip()]
    for d in drafts:
        r = {c: "" for c in COLS}
        for c in COLS:
            if c in d:
                r[c] = d[c]
        keys = list(d.get("src", []))
        if d.get("patch"):
            period, idx = d["patch"].split("#")
            ft = patches[period][int(idx)]
            p = ft["properties"]
            lat, lon = centroid(ft["geometry"])
            r["lat"], r["lon"] = round(lat, 5), round(lon, 5)
            r["coord_source"] = "matched_master_plan_patch"
            note = (f"Coords = centroid of URA MP {period.replace('_', '-')} change patch "
                    f"{p['from_group']} -> {p['to_group']}, {p['area_ha']:.1f} ha (zoning footprint, not site area)")
            r["area_note"] = f"{r['area_note']}; {note}" if r["area_note"] else note
            keys += [k for k in MP_URL_KEYS[period] if k not in keys]
        else:
            r["coord_source"] = d.get("cs", "estimated_by_researcher")
        r["source_url"] = " | ".join(urls[k] for k in keys)
        # validation
        for col, allowed in ENUMS.items():
            if r[col] not in allowed:
                problems.append(f"{r['id']}: bad {col}={r[col]!r}")
        for col, typ in NUM.items():
            if r[col] != "":
                try:
                    typ(r[col])
                except (TypeError, ValueError):
                    problems.append(f"{r['id']}: non-numeric {col}={r[col]!r}")
        lat, lon = float(r["lat"]), float(r["lon"])
        if not (BBOX[0] <= lat <= BBOX[1] and BBOX[2] <= lon <= BBOX[3]) and r["id"] not in BBOX_EXEMPT:
            problems.append(f"{r['id']}: coords outside Singapore box ({lat}, {lon})")
        if len(r["key_fact"].split()) > 25:
            problems.append(f"{r['id']}: key_fact has {len(r['key_fact'].split())} words")
        rows.append(r)
    ids = [r["id"] for r in rows]
    problems += [f"duplicate id {i}" for i in set(ids) if ids.count(i) > 1]
    return rows, problems


def write_geojson_from_csv(csv_path, gj_path):
    feats = []
    with open(csv_path, newline="") as f:
        for r in csv.DictReader(f):
            props = {}
            for c in COLS:
                v = r[c]
                props[c] = (NUM[c](v) if v != "" else None) if c in NUM else v
            feats.append({"type": "Feature", "properties": props,
                          "geometry": {"type": "Point", "coordinates": [props["lon"], props["lat"]]}})
    fc = {"type": "FeatureCollection", "name": "sites_inventory",
          "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}},
          "features": feats}
    with open(gj_path, "w") as f:
        json.dump(fc, f, ensure_ascii=False, indent=1)
    return len(feats)


# Official land-area series transcribed from research_notes/.../reclamation_history_and_data_sources.md (Q1, Q2)
SLA_DEC = [581.5] * 7 + [583.0, 584.3, 585.3, 586.4, 586.4, 586.4, 586.4, 587.6, 596.8, 602.0, 616.3, 616.3,
           617.8, 617.8, 617.9, 618.1, 618.1, 620.2, 620.5, 621.7, 622.6, 625.6, 626.4, 633.0, 639.1, 641.0,
           641.4, 646.1, 647.5, 647.5, 647.8, 648.1, 659.9, 682.7, 682.3, 687.1, 693.4, 696.2, 697.9, 699.5,
           705.1, 710.2, 710.3, 712.4, 714.3, 715.8, 716.5, 718.9, 719.1, 719.7, 721.5, 724.2, 725.7, 728.3,
           733.1, 734.3, 735.2, 735.7, 744.3]  # 1960..2025
JUNE = [692.8, 695.9, 696.9, 698.9, 700.3, 706.9, 710.0, 710.4, 712.7, 715.1, 716.1, 718.3, 719.1, 719.2,
        719.9, 722.5, 725.1, 728.0, 728.6, 733.2, 734.4, 735.6, 736.3, 745.1]  # 2003..2026
URL_SLA = "https://data.gov.sg/datasets/d_f74e5ee9575e98ba439bee67e8f9b097/view | https://data.gov.sg/datasets/d_0b2c034da121ef8efc71949af1694b4d/view"
URL_JUNE = "https://data.gov.sg/datasets/d_d5472d7368d6547892138f779872bbff/view"
URL_TARGET = "https://www.mnd.gov.sg/docs/default-source/mnd-documents/publications-documents/land-use-plan.pdf | https://biblioasia.nlb.gov.sg/vol-13/issue-1/apr-jun-2017/land-from-sand/"


def write_timeseries(path):
    assert len(SLA_DEC) == 66 and len(JUNE) == 24
    rows = [(1960 + i, v, "SLA_as_at_December", URL_SLA) for i, v in enumerate(SLA_DEC)]
    rows += [(2003 + i, v, "SingStat_as_at_June_M890621", URL_JUNE) for i, v in enumerate(JUNE)]
    rows += [(2030, 766.0, "target", URL_TARGET)]  # MND Land Use Plan 2013: 76,600 ha needed by 2030
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "land_area_km2", "series", "source_url"])
        w.writerows(rows)
    return len(rows)


def main():
    proj, scratch = sys.argv[1], sys.argv[2]
    data = os.path.join(proj, "data")
    with open(os.path.join(scratch, "urls.tsv")) as f:
        urls = dict(line.rstrip("\n").split("\t", 1) for line in f if line.strip())
    rows, problems = build_rows(os.path.join(scratch, "sites_draft.jsonl"), urls,
                                load_patches(os.path.join(data, "derived")))
    for p in problems:
        print("PROBLEM:", p)
    if any(not p.startswith(("pedra",)) for p in problems):
        sys.exit("fix problems before writing")
    csv_path = os.path.join(data, "sites_inventory.csv")
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    n = write_geojson_from_csv(csv_path, os.path.join(data, "sites_inventory.geojson"))
    m = write_timeseries(os.path.join(data, "land_area_timeseries.csv"))
    print(f"wrote {len(rows)} CSV rows, {n} GeoJSON features, {m} time-series rows")


if __name__ == "__main__":
    main()
