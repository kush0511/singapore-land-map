"""Landmark preview sheet:  uv run --project mockups/v8 python mockups/v8/preview.py <item_id> [<item_id> ...]

Writes mockups/v8/previews/<item_id>.png (2400 x 1650) with four panels:
  1. HERO       3/4 view from the south-east (true proportions, no exaggeration), the model alone
  2. MAP        the real map camera (orthographic, looking north, 42 deg, close-up height scale) in context:
                zoning ground, OSM neighbours, trees, other landmarks - exactly how it will sit in the map
  3. PLAN       top-down, north up, with the real OSM footprints drawn in red over the model (check plan accuracy)
  4. ELEVATION  silhouettes seen from the south and from the east, next to a 1:1 HDB block (12 storeys, 36 m),
                with a metre scale and the catalogue height (dashed red) for comparison
Options: --width M (map panel ground width, default auto)  --azim DEG (hero view direction, default 325 = from the south-east)
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

V8 = Path(__file__).resolve().parent
ROOT = V8.parents[1]
sys.path.insert(0, str(V8))

from kit import TO3414, palette as PAL  # noqa: E402
from kit.mesh import Part  # noqa: E402
from kit.osmdb import OSM  # noqa: E402
from pipeline import ink  # noqa: E402
from pipeline.catalog import build_item, load_items  # noqa: E402
from pipeline.scene import Cam, Pack, build_scene, flat, lin  # noqa: E402
from render import run_blender, SUN  # noqa: E402
from views import preview_view  # noqa: E402

OUT = V8 / "previews"


def font(sz):
    for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc",
              "/Library/Fonts/Arial.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except Exception:  # noqa: BLE001
            pass
    return ImageFont.load_default()


def outline_texture(osm_rows, bounds, res, path, origin):
    """paper ground with the real OSM footprints in thin red (seen in hero + plan renders)"""
    x0, y0, x1, y1 = bounds
    W, H = int((x1 - x0) / res), int((y1 - y0) / res)
    img = Image.new("RGB", (W, H), "#EFE8D8")
    d = ImageDraw.Draw(img)
    for i in range(0, W, max(1, int(50 / res))):
        d.line([(i, 0), (i, H)], fill="#E4DCCB", width=1)
    for j in range(0, H, max(1, int(50 / res))):
        d.line([(0, j), (W, j)], fill="#E4DCCB", width=1)
    for r in osm_rows:
        g = r["geometry"]
        for p in getattr(g, "geoms", [g]):
            if p.geom_type != "Polygon":
                continue
            for ring in [p.exterior, *p.interiors]:
                a = np.asarray(ring.coords)
                pts = [((x - origin[0] - x0) / res, (y1 - (y - origin[1])) / res) for x, y in a]
                d.line(pts, fill="#D0342C" if r["kind"] == "building" else "#E58A3A", width=max(2, int(0.8 / res)))
    img.save(path)


def silhouette(parts, axis, px_per_m, h_cat, label, size=(780, 640), hdb=True):
    """elevation silhouette (axis 'x' = seen from the south, 'y' = seen from the east) + HDB block for scale"""
    W, H = size
    img = Image.new("RGB", (W, H), "#FBF8F1")
    d = ImageDraw.Draw(img)
    base = H - 70
    V = np.vstack([p.V for p in parts])
    hor = V[:, 0] if axis == "x" else V[:, 1]
    lo, hi = hor.min(), hor.max()
    left = 150
    # metre grid
    f = font(16)
    for m in range(0, 2000, 50):
        y = base - m * px_per_m
        if y < 30:
            break
        d.line([(60, y), (W - 10, y)], fill="#E6E0D2", width=1)
        d.text((14, y - 9), f"{m} m", fill="#7A7468", font=f)
    if hdb:
        hw, hh = 60 * px_per_m, 36 * px_per_m
        d.rectangle([70, base - hh, 70 + hw * (0.25 if axis == "y" else 1.0), base], fill="#EE9B2F", outline="#1E2B3C")
    for p in parts:
        P = p.V
        X = left + ((P[:, 0] if axis == "x" else P[:, 1]) - lo) * px_per_m
        Y = base - P[:, 2] * px_per_m
        for tri in p.F:
            d.polygon([(X[t], Y[t]) for t in tri], fill="#2A3646")
    if h_cat:
        y = base - h_cat * px_per_m
        for xx in range(60, W - 10, 14):
            d.line([(xx, y), (xx + 7, y)], fill="#D0342C", width=2)
        d.text((W - 220, y - 22), f"catalogue {h_cat:.0f} m", fill="#D0342C", font=f)
    top = V[:, 2].max()
    d.line([(60, base), (W - 10, base)], fill="#1E2B3C", width=2)
    d.text((left, H - 55), f"{label}   model top {top:.0f} m   width {hi - lo:.0f} m", fill="#1E2B3C", font=font(18))
    return img


def preview(item_id, width=None, azim=325.0):
    t0 = time.time()
    items = {it["id"]: it for it in load_items(ROOT)}
    if item_id not in items:
        raise SystemExit(f"unknown item {item_id}")
    it = items[item_id]
    osm = OSM.get()
    res = build_item(it, osm)
    if not res["parts"]:
        raise SystemExit(f"{item_id}: nothing to draw (source={res['source']}); error:\n{res.get('error')}")
    work = V8 / "build" / f"preview_{item_id}"
    work.mkdir(parents=True, exist_ok=True)
    fr = res["frame"]
    origin = np.array([fr.x0, fr.y0])
    parts_local = []
    for p in res["parts"]:
        q = p.copy()
        q.V[:, 0] -= origin[0]
        q.V[:, 1] -= origin[1]
        parts_local.append(q)
    Vall = np.vstack([p.V for p in parts_local])
    lo, hi = Vall.min(0), Vall.max(0)
    ext = float(max(hi[0] - lo[0], hi[1] - lo[1], 40.0))
    ctr = (lo + hi) / 2
    top = float(hi[2])

    # ---------- isolated scene (hero + plan)
    pad = ext * 0.9 + top * 1.5
    bounds = (ctr[0] - ext / 2 - pad, ctr[1] - ext / 2 - pad, ctr[0] + ext / 2 + pad, ctr[1] + ext / 2 + pad)
    from shapely.geometry import box
    area = box(bounds[0] + origin[0], bounds[1] + origin[1], bounds[2] + origin[0], bounds[3] + origin[1])
    rows = osm.query(area, parts=True)
    res_m = max(0.15, (bounds[2] - bounds[0]) / 3000)
    outline_texture(rows, bounds, res_m, work / "ground_iso.png", origin)
    pack = Pack()
    flat(box(*bounds), 0.0, pack, np.zeros(2), lin("#FFFFFF"), 4, pat=9)
    from pipeline.scene import Cam as _C  # noqa: F401
    iso_view = dict(lon=it["lon"], lat=it["lat"], width_m=ext, elev=30, zx=1.0, slab_m=0.0)
    camI = Cam(iso_view)
    for p in parts_local:
        pack.add_part(p, camI, np.zeros(2), pack.new_id())
    pack.save(work / "iso.npz")
    meta_iso = dict(T=0.0, zx=1.0, band_m=max(3.5, top / 40), tex=dict(path=str(work / "ground_iso.png"),
                                                                        bounds=list(bounds)))
    (work / "iso.json").write_text(json.dumps(meta_iso))
    hero_w = ext * 1.25 + top * 0.6
    tgt = [float(ctr[0]), float(ctr[1]), top * 0.42]
    cams_iso = [dict(out=str(work / "hero.exr"), w=2400, h=1800, elev=26, azim=azim, width_m=hero_w, target=tgt),
                dict(out=str(work / "plan.exr"), w=1600, h=1400, elev=90, azim=0.0, width_m=ext * 1.3,
                     target=[float(ctr[0]), float(ctr[1]), 0.0])]
    # ---------- context scene (map camera)
    wm = width or max(500.0, ext * 3.2, top * 2.2)
    if width is None and wm > 1500.0:
        wm = 700.0      # large sites: a ~700 m context window around the anchor (wide windows took 10+ min); --width N
    ctx = preview_view(it["lon"], it["lat"], wm, 2025 if it["year_from"] is None or it["year_from"] <= 2025 else 2055)
    lon_c, lat_c = it["lon"], it["lat"]
    ctx["lat"] = lat_c + (top * 0.25 * ctx["zx"] * 0.74 / 111000)       # lift the frame so a tall tower fits
    meta_ctx = build_scene(ctx, work / "ctx", log=lambda *a: None)
    camC = Cam(ctx)
    cams_ctx = [dict(out=str(work / "map.exr"), w=camC.w * 2, h=camC.h * 2, elev=ctx["elev"], azim=ctx.get("azim", 0.0),
                     width_m=ctx["width_m"], target=[0.0, 0.0, camC.T])]
    job = {"scenes": [{"npz": str(work / "iso.npz"), "meta": str(work / "iso.json"), "sun": SUN, "cameras": cams_iso},
                      {"npz": str(work / "ctx" / "scene.npz"), "meta": str(work / "ctx" / "scene.json"), "sun": SUN,
                       "cameras": cams_ctx}]}
    (work / "job.json").write_text(json.dumps(job))
    run_blender(work / "job.json", work / "blender.log")
    hero = ink.finish(work / "hero.exr", work / "hero.png", down=2, mpp_out=hero_w / 1200, sea_style=False, waves=0,
                      ink_px=2.0, bg="#FBF8F1")
    plan = ink.finish(work / "plan.exr", work / "plan.png", down=2, mpp_out=ext * 1.3 / 800, sea_style=False, waves=0,
                      ink_px=2.0, bg="#FBF8F1")
    mp = ink.finish(work / "map.exr", work / "map.png", down=2, mpp_out=camC.mpp, waves=0, ink_px=2.0)

    # ---------- compose sheet
    S = Image.new("RGB", (2400, 1650), "#FBF8F1")
    d = ImageDraw.Draw(S)
    S.paste(hero.resize((1200, 900)), (0, 60))
    S.paste(mp.resize((1200, 900)), (1200, 60))
    S.paste(plan.resize((800, 700)), (0, 950))
    scale = min(560 / max(top, 60), 600 / max(hi[0] - lo[0], 1) * 0.9, 600 / max(hi[1] - lo[1], 1) * 0.9, 3.0)
    s1 = silhouette(parts_local, "x", scale, it["height_m"], "from the south")
    s2 = silhouette(parts_local, "y", scale, it["height_m"], "from the east")
    S.paste(s1, (810, 990))
    S.paste(s2, (1610, 990))
    f, fb = font(22), font(30)
    nf = sum(p.nf for p in parts_local)
    d.text((16, 14), f"{it['name']}  [{item_id}]", fill="#1E2B3C", font=fb)
    tx = int(d.textlength(f"{it['name']}  [{item_id}]", font=fb)) + 40
    d.text((tx, 20), f"source: {res['source']}   catalogue height: {it['height_m'] or '-'} m   model top: {top:.0f} m   "
                      f"plan {hi[0] - lo[0]:.0f} x {hi[1] - lo[1]:.0f} m   {len(parts_local)} parts / {nf} tris   "
                      f"anchor {fr.lon:.5f},{fr.lat:.5f} bearing {fr.bearing:.0f}", fill="#4A5566", font=f)
    for x, y, t in ((12, 66, "HERO 3/4 (true proportions)"), (1212, 66, f"MAP CAMERA in context ({wm:.0f} m wide, "
                                                                          f"heights x{ctx['zx']:.2f})"),
                    (12, 956, "PLAN, north up - red = OSM footprints"), (820, 966, "ELEVATIONS vs 12-storey HDB (36 m)")):
        d.rectangle([x - 4, y - 2, x + 12 * len(t) + 8, y + 28], fill="#FBF8F1")
        d.text((x, y), t, fill="#1E2B3C", font=f)
    d.line([(1200, 60), (1200, 960)], fill="#1E2B3C", width=2)
    d.line([(0, 960), (2400, 960)], fill="#1E2B3C", width=2)
    OUT.mkdir(exist_ok=True)
    S.save(OUT / f"{item_id}.png")
    print(f"{item_id}: {OUT / (item_id + '.png')}  ({time.time() - t0:.0f}s, source {res['source']})", flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    width, azim = None, 325.0
    ids = []
    i = 0
    while i < len(args):
        if args[i] == "--width":
            width = float(args[i + 1])
            i += 1
        elif args[i] == "--azim":
            azim = float(args[i + 1])
            i += 1
        else:
            ids.append(args[i])
        i += 1
    for iid in ids:
        preview(iid, width, azim)
