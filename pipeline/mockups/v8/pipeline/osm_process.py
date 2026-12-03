"""Raw Overpass tiles (data/osm/raw/*.json) -> data/osm/buildings_sg.parquet (GeoParquet, EPSG:3414).

One row per OSM building outline or building:part (ways and multipolygon relations), with parsed 3D tags:
  id ('w123' / 'r456'), kind ('building' | 'part'), building, name, height, min_height, levels, min_level,
  roof_shape, roof_height, roof_levels, colour, roof_colour, material, roof_material, has_parts (outline that
  contains parts: renderers draw the parts instead), h_overture (Overture height at the representative point),
  geometry (EPSG:3414 Polygon / MultiPolygon).
Also writes data/osm/buildings_cbd.geojson (EPSG:4326 subset around Marina Bay / CBD) for quick inspection.

Sources (merged, de-duplicated by OSM id; the PBF wins):
  data/osm/raw/pbf/*.osm.pbf   full-island extract (BBBike Singapore, 28 Nov 2026; stops at about lat 1.23), read
                               with GDAL's OSM driver and pipeline/osmconf_v8.ini
  data/osm/raw/*.json          Overpass tiles / --around / --ids responses (cover the south, below 1.23)
Also writes data/osm/named_sg.parquet: named / structural lines (paths, bridges, rail, cable car, piers), points
and non-building areas from the PBF, used by Kit.osm_line / osm_point / osm_named island-wide.

usage: uv run --project mockups/v8 python -I mockups/v8/pipeline/osm_process.py <ROOT>
"""
import os
import json
import re
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from shapely.geometry import LineString, MultiPolygon, Polygon
from shapely.ops import linemerge, polygonize, unary_union

ROOT = Path(sys.argv[1])
RAW = ROOT / "data" / "osm" / "raw"
OUT = ROOT / "data" / "osm"

NUM = re.compile(r"[-+]?\d*\.?\d+")


def num(v, feet_ok=True):
    if v is None:
        return np.nan
    s = str(v).strip().lower().replace(",", ".")
    m = NUM.search(s)
    if not m:
        return np.nan
    x = float(m.group())
    if feet_ok and ("ft" in s or "'" in s):
        x *= 0.3048
    return x


def way_poly(el):
    g = el.get("geometry") or []
    if len(g) < 4:
        return None
    pts = [(p["lon"], p["lat"]) for p in g if p]
    if pts[0] != pts[-1]:
        return None
    try:
        p = Polygon(pts)
        return p if p.is_valid else p.buffer(0)
    except Exception:  # noqa: BLE001
        return None


def rel_poly(el):
    outers, inners = [], []
    for m in el.get("members", []):
        if m.get("type") != "way" or not m.get("geometry"):
            continue
        pts = [(p["lon"], p["lat"]) for p in m["geometry"] if p]
        if len(pts) < 2:
            continue
        (inners if m.get("role") == "inner" else outers).append(LineString(pts))
    if not outers:
        return None
    try:
        o = unary_union(list(polygonize(linemerge(outers))))
        if inners:
            i = unary_union(list(polygonize(linemerge(inners))))
            o = o.difference(i)
        return o if not o.is_empty else None
    except Exception:  # noqa: BLE001
        return None


def _s(v):
    return None if v is None or (isinstance(v, float) and np.isnan(v)) else str(v)


def pbf_rows(path, seen):
    """building outlines + building:parts from an .osm.pbf (GDAL OSM driver) -> rows like the Overpass loader"""
    import pyogrio
    os.environ["OSM_CONFIG_FILE"] = str(Path(__file__).with_name("osmconf_v8.ini"))
    df = pyogrio.read_dataframe(path, layer="multipolygons")
    rows = []
    for r in df.itertuples(index=False):
        isb = _s(r.building) is not None and r.building != "no"
        isp = _s(r.building_part) is not None and r.building_part != "no"
        if not (isb or isp) or r.geometry is None:
            continue
        key = ("way", int(r.osm_way_id)) if _s(r.osm_way_id) else ("relation", int(r.osm_id))
        if key in seen:
            continue
        seen.add(key)
        g = r.geometry
        if len(getattr(g, "geoms", [g])) == 1 and key[0] == "way":
            g = g.geoms[0] if hasattr(g, "geoms") else g
        rows.append(dict(
            id=("w" if key[0] == "way" else "r") + str(key[1]),
            kind="part" if isp and not isb else "building",
            building=_s(r.building) or _s(r.building_part), name=_s(r.name), height=num(_s(r.height)),
            min_height=num(_s(r.min_height)), levels=num(_s(r.building_levels), False),
            min_level=num(_s(r.building_min_level), False), roof_shape=_s(r.roof_shape),
            roof_height=num(_s(r.roof_height)), roof_levels=num(_s(r.roof_levels), False),
            colour=_s(r.building_colour) or _s(r.colour), roof_colour=_s(r.roof_colour),
            material=_s(r.building_material), roof_material=_s(r.roof_material),
            construction=_s(r.construction), start_date=_s(r.start_date), geometry=g))
    return rows


def pbf_named(path, out):
    """named / structural lines, points and non-building areas -> data/osm/named_sg.parquet (EPSG:3414)"""
    import pyogrio
    os.environ["OSM_CONFIG_FILE"] = str(Path(__file__).with_name("osmconf_v8.ini"))
    parts = []
    L = pyogrio.read_dataframe(path, layer="lines")
    keep = L.name.notna() | L.railway.notna() | L.aerialway.notna() | L.bridge.notna() | L.man_made.notna() | \
        L.aeroway.notna()
    L = L[keep]
    parts.append(gpd.GeoDataFrame({"key": "w" + L.osm_id.astype(str), "name": L.name,
                                   "kind": L.railway.fillna(L.aerialway).fillna(L.highway).fillna(L.waterway)
                                   .fillna(L.man_made).fillna(L.aeroway), "bridge": L.bridge},
                                  geometry=L.geometry.values, crs=4326))
    P = pyogrio.read_dataframe(path, layer="points")
    P = P[P.name.notna() | P.man_made.notna()]
    parts.append(gpd.GeoDataFrame({"key": "n" + P.osm_id.astype(str), "name": P.name,
                                   "kind": P.man_made.fillna(P.tourism).fillna(P.historic).fillna(P.amenity),
                                   "bridge": None}, geometry=P.geometry.values, crs=4326))
    A = pyogrio.read_dataframe(path, layer="multipolygons")
    A = A[A.building.isna() & A.building_part.isna() & (A.name.notna() | A.man_made.notna() | A.aeroway.notna())]
    k = np.where(A.osm_way_id.notna(), "w" + A.osm_way_id.astype(str), "r" + A.osm_id.astype(str))
    parts.append(gpd.GeoDataFrame({"key": k, "name": A.name, "kind": A.leisure.fillna(A.landuse).fillna(A.natural)
                                   .fillna(A.man_made).fillna(A.aeroway).fillna(A.amenity), "bridge": None},
                                  geometry=A.geometry.values, crs=4326))
    g = pd.concat(parts, ignore_index=True)
    g = gpd.GeoDataFrame(g, geometry="geometry", crs=4326).to_crs(3414)
    g = g[g.geometry.notna() & ~g.geometry.is_empty].drop_duplicates("key").reset_index(drop=True)
    g.to_parquet(out)
    return len(g)


def main():
    seen, rows = set(), []
    pbfs = sorted((RAW / "pbf").glob("*.osm.pbf"))
    for p in pbfs:
        got = pbf_rows(p, seen)
        print(f"{p.name}: {len(got)} building / part rows", flush=True)
        rows.extend(got)
    files = sorted(RAW.glob("*.json"))
    for f in files:
        try:
            js = json.loads(f.read_text())
        except Exception as ex:  # noqa: BLE001
            print("skip", f.name, ex)
            continue
        for el in js.get("elements", []):
            key = (el["type"], el["id"])
            if key in seen:
                continue
            seen.add(key)
            t = el.get("tags", {})
            if not t:
                continue
            isb = "building" in t and t.get("building") != "no"
            isp = "building:part" in t and t.get("building:part") != "no"
            if not (isb or isp):
                continue
            g = way_poly(el) if el["type"] == "way" else rel_poly(el) if el["type"] == "relation" else None
            if g is None or g.is_empty:
                continue
            rows.append(dict(
                id=("w" if el["type"] == "way" else "r") + str(el["id"]),
                kind="part" if isp and not isb else "building",
                building=t.get("building") or t.get("building:part"),
                name=t.get("name"), height=num(t.get("height")), min_height=num(t.get("min_height")),
                levels=num(t.get("building:levels"), False), min_level=num(t.get("building:min_level"), False),
                roof_shape=t.get("roof:shape"), roof_height=num(t.get("roof:height")),
                roof_levels=num(t.get("roof:levels"), False),
                colour=t.get("building:colour") or t.get("colour"), roof_colour=t.get("roof:colour"),
                material=t.get("building:material"), roof_material=t.get("roof:material"),
                construction=t.get("construction"), start_date=t.get("start_date"),
                geometry=g))
    n_named = pbf_named(pbfs[-1], OUT / "named_sg.parquet") if pbfs else 0
    g = gpd.GeoDataFrame(rows, geometry="geometry", crs=4326).to_crs(3414)
    g["geometry"] = shapely.make_valid(g.geometry.values)
    g = g[g.geometry.geom_type.isin(["Polygon", "MultiPolygon", "GeometryCollection"])].copy()
    g["geometry"] = [x if x.geom_type != "GeometryCollection" else
                     unary_union([p for p in x.geoms if p.geom_type in ("Polygon", "MultiPolygon")]) for x in g.geometry]
    g = g[~g.geometry.is_empty & (g.geometry.area > 1.0)].reset_index(drop=True)
    # outlines that contain parts
    parts = g[g.kind == "part"]
    g["has_parts"] = False
    if len(parts):
        rp = gpd.GeoDataFrame(geometry=parts.geometry.representative_point(), crs=3414)
        bl = g[g.kind == "building"]
        j = gpd.sjoin(rp, bl[["geometry"]], predicate="within")
        g.loc[j["index_right"].unique(), "has_parts"] = True
    # Overture height at representative point
    ov = gpd.read_parquet(ROOT / "data" / "overture" / "buildings_sg.parquet", columns=["height", "num_floors", "geometry"])
    ov = ov[ov.height.notna() | ov.num_floors.notna()].to_crs(3414)
    ov["hov"] = ov.height.fillna(ov.num_floors * 3.2)
    rp = gpd.GeoDataFrame({"i": g.index}, geometry=g.geometry.representative_point(), crs=3414)
    j = gpd.sjoin(rp, ov[["hov", "geometry"]], predicate="within").drop_duplicates("i")
    g["h_overture"] = np.nan
    g.loc[j["i"].values, "h_overture"] = j["hov"].values
    g.to_parquet(OUT / "buildings_sg.parquet")
    cbd = g.cx[27500:33500, 27500:32500].to_crs(4326)
    cbd.to_file(OUT / "buildings_cbd.geojson", driver="GeoJSON")
    stamp = OUT.parent.parent / "mockups" / "v8" / "build" / "OSM_READY"
    stamp.parent.mkdir(parents=True, exist_ok=True)
    import datetime
    stamp.write_text(f"{datetime.datetime.now().isoformat(timespec='seconds')} buildings_sg.parquet rows={len(g)} "
                     f"parts={(g.kind == 'part').sum()} with_parts={g.has_parts.sum()} named_sg.parquet rows={n_named} "
                     f"sources={len(pbfs)} pbf + {len(files)} overpass json\n")
    print(f"{len(files)} tiles, {len(g)} rows ({(g.kind == 'part').sum()} parts, {g.has_parts.sum()} outlines with parts); "
          f"height {g.height.notna().sum()}, levels {g.levels.notna().sum()}, overture {g.h_overture.notna().sum()}")


if __name__ == "__main__":
    main()
