"""Provisional zoning-capture files for the website, in the INTERACTION_V2 §6 contract format.

The zoning workstream will deliver tiles/changes/zoning_capture_<A>_<B>.json + _field.png. Until then the site uses
these, built from the renderer's pair_<A>_<B>.json zoning pieces and the grouped Master Plan of edition A:

  * false-change filter: grouped classes only (already), 'Not zoned' (new or dropped land) and small road / water
    reclassifications skipped, an opening of 20 m (drops slivers and pieces under 40 m wide), pieces under 0.5 ha dropped
  * seed: the parcel edge shared with class-B land in plan A ('neighbour'), else with roads ('road'), else the
    parcel's inner point ('centroid')
  * arrival field: geodesic distance inside the parcel from the seed (8-neighbour Dijkstra in ground metres), plus a
    little low-frequency noise, normalised to 0-1 and packed into one 8-bit grayscale atlas (255 = outside)

Coordinates are full-resolution pyramid pixels (tiles/projection.json).
"""
from __future__ import annotations

import heapq
import json
import math
from pathlib import Path

import numpy as np
import shapely
from PIL import Image
from scipy.ndimage import gaussian_filter
from shapely.affinity import affine_transform
from shapely.geometry import Polygon, shape
from shapely.ops import unary_union

CELL = 8                      # full-res px per field px
NOT_ZONED = "Not zoned"
MINOR = ("Transport", "Waterbody")


def poly_px(geom):
    """renderer multipolygon (list of polygons of flat rings) -> shapely"""
    ps = []
    for p in geom:
        rr = [np.asarray(r, float).reshape(-1, 2) for r in p if len(r) >= 6]
        if rr:
            ps.append(shapely.make_valid(Polygon(rr[0], rr[1:])).buffer(0))
    return shapely.make_valid(unary_union(ps)) if ps else Polygon()


def flat_rings(g, tol=2.0):
    out = []
    g = g.simplify(tol)
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.is_empty:
            continue
        rings = [p.exterior, *p.interiors]
        out.append([[int(round(v)) for xy in r.coords[:-1] for v in xy] for r in rings if len(r.coords) >= 4])
    return out


def build(pair_json, old_plan_geojson, proj, palette, place_of, to3414_lonlat):
    A, B = pair_json["from"], pair_json["to"]
    M = proj["px_to_ground_3414"]["matrix"]
    Mi = proj["ground_3414_to_px"]["matrix"]
    to_m = [M[0][0], M[0][1], M[1][0], M[1][1], M[0][2], M[1][2]]
    to_px = [Mi[0][0], Mi[0][1], Mi[1][0], Mi[1][1], Mi[0][2], Mi[1][2]]

    # plan A by group, in EPSG:3414 metres
    old = {}
    for f in json.loads(Path(old_plan_geojson).read_text())["features"]:
        grp = f["properties"]["group"]
        g = shapely.make_valid(shape(f["geometry"]))
        old.setdefault(grp, []).append(to3414_lonlat(g))
    old = {k: shapely.make_valid(unary_union(v)) for k, v in old.items()}
    for g in old.values():
        shapely.prepare(g)
    roads = next((v for k, v in old.items() if k.startswith("Transport")), None)

    # metres per step along the field's x, y and diagonal (the px grid is foreshortened on the ground)
    ex = math.hypot(M[0][0], M[1][0]) * CELL
    ey = math.hypot(M[0][1], M[1][1]) * CELL
    ed = math.hypot((M[0][0] + M[0][1]) * CELL, (M[1][0] + M[1][1]) * CELL)
    ea = math.hypot((M[0][0] - M[0][1]) * CELL, (M[1][0] - M[1][1]) * CELL)
    steps = [(1, 0, ex), (-1, 0, ex), (0, 1, ey), (0, -1, ey), (1, 1, ed), (-1, -1, ed), (1, -1, ea), (-1, 1, ea)]

    rng = np.random.default_rng(7)
    caps, fields = [], []
    for z in pair_json["zoning"]:
        fr, to = z["from"], z["to"]
        if NOT_ZONED in fr or NOT_ZONED in to or z.get("change") == "dropped from plan":
            continue
        gm = affine_transform(poly_px(z["geom"]), to_m).buffer(0)
        opened = gm.buffer(-20).buffer(20).intersection(gm)
        for piece in getattr(opened, "geoms", [opened]):
            if piece.geom_type != "Polygon" or piece.area < 5000:
                continue
            ha = piece.area / 1e4
            if (fr.startswith(MINOR) or to.startswith(MINOR)) and ha < 25:
                continue
            seed_type, seed_m = "centroid", None
            for kind, ref in (("neighbour", old.get(to)), ("road", roads)):
                if ref is None:
                    continue
                edge = piece.exterior.intersection(ref.buffer(15))
                if not edge.is_empty and edge.length >= 30:
                    seed_type, seed_m = kind, edge
                    break
            gp = affine_transform(piece, to_px)
            x0, y0, x1, y1 = gp.bounds
            fx0, fy0 = math.floor(x0 / CELL) - 1, math.floor(y0 / CELL) - 1
            nx, ny = math.ceil(x1 / CELL) - fx0 + 2, math.ceil(y1 / CELL) - fy0 + 2
            xs = (np.arange(nx) + fx0 + 0.5) * CELL
            ys = (np.arange(ny) + fy0 + 0.5) * CELL
            XX, YY = np.meshgrid(xs, ys)
            inside = shapely.contains_xy(gp, XX, YY)
            if inside.sum() < 3:
                continue
            if seed_m is not None:
                sp = affine_transform(seed_m, to_px)
                seed = inside & (shapely.distance(sp, shapely.points(XX, YY)) <= CELL * 1.5)
                flag = sp.interpolate(0.5, normalized=True) if sp.geom_type != "MultiLineString" else \
                    max(sp.geoms, key=lambda q: q.length).interpolate(0.5, normalized=True)
                flag_px = [int(flag.x), int(flag.y)]
                edge_px = [[int(round(v)) for xy in ln.coords for v in xy]
                           for ln in getattr(sp.simplify(2), "geoms", [sp.simplify(2)]) if ln.geom_type == "LineString"]
            else:
                rp = gp.representative_point()
                d = (XX - rp.x) ** 2 + (YY - rp.y) ** 2
                d[~inside] = np.inf
                seed = np.zeros_like(inside)
                seed[np.unravel_index(np.argmin(d), d.shape)] = True
                flag_px, edge_px = [int(rp.x), int(rp.y)], None
            if not seed.any():
                d = (XX - flag_px[0]) ** 2 + (YY - flag_px[1]) ** 2
                d[~inside] = np.inf
                seed[np.unravel_index(np.argmin(d), d.shape)] = True
            # geodesic distance from the seed inside the parcel
            dist = np.full(inside.shape, np.inf)
            hq = []
            for j, i in zip(*np.nonzero(seed)):
                dist[j, i] = 0.0
                hq.append((0.0, int(j), int(i)))
            heapq.heapify(hq)
            while hq:
                d0, j, i = heapq.heappop(hq)
                if d0 > dist[j, i]:
                    continue
                for di, dj, w in steps:
                    jj, ii = j + dj, i + di
                    if 0 <= jj < ny and 0 <= ii < nx and inside[jj, ii] and d0 + w < dist[jj, ii]:
                        dist[jj, ii] = d0 + w
                        heapq.heappush(hq, (d0 + w, jj, ii))
            ok = inside & np.isfinite(dist)
            if not ok.any():
                continue
            dmax = dist[ok].max() or 1.0
            noise = gaussian_filter(rng.standard_normal(inside.shape), sigma=max(2.0, min(nx, ny) / 6))
            noise /= (np.abs(noise).max() or 1.0)
            f = dist / dmax
            f = np.where(ok, np.clip(f + 0.10 * noise * np.sqrt(f), 0, None), 0)
            f = f / (f[ok].max() or 1.0)
            img = np.where(ok, np.round(f * 254), 255).astype(np.uint8)
            cid = f"{A}_{B}_{len(caps)}"
            band = "island" if ha >= 10 else "district" if ha >= 2 else "local"
            caps.append(dict(id=cid, **{"from": fr, "to": to}, area_ha=round(ha, 1),
                             district=place_of(gp.centroid.x, gp.centroid.y),
                             bbox_px=[int(x0), int(y0), int(math.ceil(x1)), int(math.ceil(y1))],
                             poly_px=flat_rings(gp, 2.0), seed=dict(type=seed_type, point_px=flag_px, edge_px=edge_px),
                             flag_px=flag_px, field_rect=None, field_origin_px=[fx0 * CELL, fy0 * CELL],
                             field_size=[nx, ny], t_scale=round(min(1.0, math.sqrt(ha / 100)), 3),
                             dur_s=round(1.5 + min(1.0, math.sqrt(ha / 100)), 2), band_min=band))
            fields.append(img)

    # shelf-pack the fields into one atlas
    AW = 2048
    order = sorted(range(len(fields)), key=lambda k: -fields[k].shape[0])
    x = y = sh = 0
    for k in order:
        h, w = fields[k].shape
        if x + w > AW:
            x, y, sh = 0, y + sh + 1, 0
        caps[k]["field_rect"] = [x, y, w, h]
        x += w + 1
        sh = max(sh, h)
    AH = max(1, y + sh)
    atlas = np.full((AH, AW), 255, np.uint8)
    for k, c in enumerate(caps):
        fx, fy, w, h = c["field_rect"]
        atlas[fy:fy + h, fx:fx + w] = fields[k]
    caps.sort(key=lambda c: -c["area_ha"])
    led = {}
    for c in caps:
        q = led.setdefault((c["from"], c["to"]), dict(**{"from": c["from"], "to": c["to"]}, area_ha=0.0, count=0))
        q["area_ha"] += c["area_ha"]
        q["count"] += 1
    ledger = sorted(led.values(), key=lambda q: -q["area_ha"])
    for q in ledger:
        q["area_ha"] = round(q["area_ha"], 1)
    meta = dict(pair=f"{A}_{B}", provisional=True, px_width=38400, px_height=21600, palette=palette,
                field=dict(file=f"zoning_capture_{A}_{B}_field.png", scale=CELL,
                           encoding="8-bit grayscale: 0 = seed, 254 = last point captured, 255 = outside; "
                                    "field_rect = [x, y, w, h] in the atlas, field_origin_px = full-res px of the "
                                    "rect's top-left corner"),
                ledger=ledger, captures=caps,
                note="provisional prototype built by the site exporter (board/zoning_capture_proto.py); replaced by the "
                     "zoning workstream's files when they land")
    return meta, Image.fromarray(atlas, "L")
