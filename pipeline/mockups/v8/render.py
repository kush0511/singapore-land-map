"""Render v8 map views:  uv run --project mockups/v8 python mockups/v8/render.py marina_2025 [island_2025 ...]

  scene build (python)  ->  Blender EEVEE, headless (one mesh, one sun, cel shader, passes)  ->  ink + finish
Outputs mockups/v8/renders/<view>.png / .jpg / .json (projected anchors).  Work files in mockups/v8/build/<view>/.
Options: --scale N (render supersampling, default 2)   --items a,b,c (only these catalogue items)
         --no-city (skip generic buildings + trees: fast landmark-only check)
"""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

V8 = Path(__file__).resolve().parent
ROOT = V8.parents[1]
sys.path.insert(0, str(V8))

from pipeline import ink  # noqa: E402
from pipeline.scene import Cam, build_scene  # noqa: E402
from views import ALIASES, VIEWS  # noqa: E402

BLENDER = os.environ.get("BLENDER", "blender")
SUN = {"azim": 215.0, "elev": 52.0}      # light from the south-west, high: shadows fall north-east, away from us


def run_blender(job_path, log_path, timeout=1800):
    """run Blender headless in its own process group; always cleaned up"""
    with open(log_path, "w") as lf:
        p = subprocess.Popen([BLENDER, "-b", "--factory-startup", "-noaudio", "--python-exit-code", "1", "-P",
                              str(V8 / "pipeline" / "blender_render.py"), "--", str(job_path)],
                             stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            rc = p.wait(timeout=timeout)
        except BaseException:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            raise
        finally:
            try:
                os.killpg(p.pid, 0)
                os.killpg(p.pid, signal.SIGKILL)       # stray children
            except ProcessLookupError:
                pass
    if rc != 0 or "Error" in Path(log_path).read_text()[-3000:]:
        tail = Path(log_path).read_text()[-3000:]
        if rc != 0:
            raise RuntimeError(f"blender failed ({rc}):\n{tail}")
    return Path(log_path).read_text()


def event_anchors(view, cam, oval):
    """timeline pins in view: events dated <= the render year ('far' = all), projected at ground level"""
    p = V8 / "build" / "events.json"
    if not p.exists():
        return {}
    from shapely.geometry import Point, Polygon
    import math as _m
    import numpy as _np
    from kit import TO3414
    ov = None
    if oval:
        a = _m.radians(float(oval.get("azim_deg", 0.0) or 0.0))
        t = _np.linspace(0, 2 * _np.pi, 120, endpoint=False)
        r, f = oval["a"] * _np.cos(t), oval["b"] * _np.sin(t)
        ov = Polygon(_np.c_[oval["cx"] + r * _m.cos(a) + f * _m.sin(a), oval["cy"] - r * _m.sin(a) + f * _m.cos(a)])
    Y = 2055 if view["year"] == "far" else int(view["year"])
    out = {}
    for e in json.loads(p.read_text()):
        if not e.get("pin") or e.get("lon") is None or int(e["y"]) > Y:
            continue
        X, Yw = TO3414.transform(e["lon"], e["lat"])
        if ov is not None and not ov.contains(Point(X, Yw)):
            continue
        u, v = cam.project(X, Yw, cam.T)
        if 0.01 <= u <= 0.99 and 0.01 <= v <= 0.99:
            out[e["id"]] = [round(100 * float(u), 2), round(100 * float(v), 2)]
    return out


def render_view(name, view, scale=2, items_only=None, with_city=True, outdir=None, waves=150, sun=SUN):
    t0 = time.time()
    view = dict(view, name=name)
    outdir = Path(outdir or V8 / "renders")
    outdir.mkdir(parents=True, exist_ok=True)
    work = V8 / "build" / name
    work.mkdir(parents=True, exist_ok=True)
    print(f"[{name}] building scene", flush=True)
    meta = build_scene(view, work, items_only=items_only, with_city=with_city)
    t1 = time.time()
    cam = Cam(view)
    job = {"scenes": [{"npz": str(work / "scene.npz"), "meta": str(work / "scene.json"), "sun": sun,
                       "cameras": [{"out": str(work / "render.exr"), "w": cam.w * scale, "h": cam.h * scale,
                                    "elev": view["elev"], "azim": view.get("azim", 0.0), "width_m": view["width_m"],
                                    "target": [0.0, 0.0, cam.T]}]}]}
    (work / "job.json").write_text(json.dumps(job))
    log = run_blender(work / "job.json", work / "blender.log")
    t2 = time.time()
    ink.finish(work / "render.exr", outdir / f"{name}.png", outdir / f"{name}.jpg", down=scale, mpp_out=cam.mpp,
               waves=waves, ink_px=1.0 if view.get("detail") == "island" else 2.0,
               ghost=meta["view"].get("_ghost"))
    t3 = time.time()
    anchors = {k: v["xy"] for k, v in meta["anchors"].items()}
    ev_anchors = event_anchors(view, cam, meta.get("oval"))
    sources = {k: v["source"] for k, v in meta["anchors"].items()}
    out = {"view": name, "year": view["year"], "era": view.get("era", view["year"]),
           "master_plan": view.get("master_plan"), "district": view.get("district"), "label": view.get("label"),
           "w": cam.w, "h": cam.h,
           "camera": {"lon_lat_centre": [view["lon"], view["lat"]], "m_per_px": round(cam.mpp, 3),
                      "elev_deg": view["elev"], "z_exaggeration": cam.zx, "landmark_plan_scale": view.get("lm_xy", 1.0),
                      "oy": 0.5, "slab_top_m": round(cam.T, 2), "azim_deg": cam.azim,
                      "projection": "orthographic; looking along compass bearing azim_deg (0 = north); "
                                    "anchors = slab top (ground) and model top"},
           "clip_oval_3414": meta.get("oval"),
           "land_source": meta["land_source"],
           "items": anchors, "item_source": sources,
           "events": ev_anchors,
           "anchor_format": {"items": "[x%, y% ground, y% top, drawn 0/1]",
                             "events": "event id -> [x%, y% ground]; only pinned events dated <= the render year, "
                                       "at the linked item's resolved coordinate (build/events.json)"},
           "timing_s": {"scene": round(t1 - t0, 1), "blender": round(t2 - t1, 1), "ink": round(t3 - t2, 1),
                        "total": round(t3 - t0, 1)},
           "stats": {"faces": meta["faces"], "buildings": meta["buildings"], "trees": meta["trees"]}}
    (outdir / f"{name}.json").write_text(json.dumps(out, indent=1))
    print(f"[{name}] done: scene {t1 - t0:.0f}s, blender {t2 - t1:.0f}s, ink {t3 - t2:.0f}s -> {outdir / (name + '.png')}",
          flush=True)
    return out


def main():
    args = sys.argv[1:]
    scale = 2
    items = None
    city = True
    names = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--scale":
            scale = int(args[i + 1])
            i += 1
        elif a == "--items":
            items = set(args[i + 1].split(","))
            i += 1
        elif a == "--no-city":
            city = False
        else:
            names.append(a)
        i += 1
    for n in names or list(VIEWS):
        n = ALIASES.get(n, n)
        render_view(n, VIEWS[n], scale, items, city)
    # the resolved catalogue (items.csv + override layer) for the QA gate: qa_checks.py --items <this>
    from pipeline.catalog import export_csv
    export_csv(V8 / "build" / "items_resolved.csv")


if __name__ == "__main__":
    main()
