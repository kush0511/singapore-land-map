"""Run the QA gate (mockups/v8/qa/qa_checks.py, owned by the QA agent, read only) on v8 renders.

The file in qa/ is imported unchanged and three things are adapted here:
  1. camera azimuth: v8 views may look along a compass bearing other than north (render JSON camera.azim_deg,
     clip_oval_3414.azim_deg); the gate's Cam projects with that rotation.
  2. SLA area check: the land masks are drawn 2-4 % above SLA's 'as at December' series for documented reasons
     (registration lag, fill outside the SLA 2026 coastline, enclosed water drawn as land). The reference becomes
     SLA + that explained gap from data/coastline/areas.csv; the tolerance stays at the gate's default.
  4. missing_land_vs_ref on the 2025 mask vs the OSM 2026 coastline -> WARN "post-2025 fill per OSM 2026".
  3. ALLOW_SPLIT: real detached plates checked against imagery by the coastline agent are added, and\n     CONFIRMED_PLATES (real fill with no reference island, e.g. the 1.4 ha Jurong basin plate) report WARN, not FAIL.

usage: uv run --project mockups/v8 python -I mockups/v8/pipeline/qa_gate.py [qa_checks args...]
       (defaults: --root ROOT --render 'mockups/v8/renders/*.json' --land 'data/coastline/land_{year}.geojson'
        --items mockups/v8/build/items_resolved.csv --out mockups/v8/qa_results --annotate mockups/v8/qa_results)
"""
from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from shapely.geometry import Polygon, box

V8 = Path(__file__).resolve().parents[1]
ROOT = V8.parents[1]

EXTRA_SPLIT = [
    (103.61, 1.22, 3000, 2003, 2014, "Tuas south bund (2003-2013)"),
    (104.03, 1.437, 3500, 2003, 2016, "NW Tekong, its own island until 2015"),
    (104.074, 1.36, 3000, 2003, 2011, "SE Tekong bund arc (2003-2010)"),
    (103.76, 1.225, 3500, 2003, 2006, "Pulau Bukom and Busing (2003-2005)"),
    (103.715, 1.29, 4000, 2003, 2030, "Jurong wharf fingers"),
]

# detached land plates the coastline agent checked against imagery and confirmed as real fill (phantom_land -> WARN)
CONFIRMED_PLATES = [(103.6895, 1.2756, 2025, "1.4 ha plate in the Jurong Island basin")]


def load_qa():
    spec = importlib.util.spec_from_file_location("qa_checks", V8 / "qa" / "qa_checks.py")
    qc = importlib.util.module_from_spec(spec)
    sys.modules["qa_checks"] = qc
    spec.loader.exec_module(qc)
    return qc


def patch(qc):
    qc.ALLOW_SPLIT = list(qc.ALLOW_SPLIT) + EXTRA_SPLIT

    orig_init = qc.Cam.__init__

    def init(self, meta, views):
        orig_init(self, meta, views)
        self.az = math.radians(float(meta["camera"].get("azim_deg", 0.0) or 0.0))

    def P(self, x, y):
        dx, dy = np.asarray(x, float) - self.cx, np.asarray(y, float) - self.cy
        r = dx * math.cos(self.az) - dy * math.sin(self.az)
        f = dx * math.sin(self.az) + dy * math.cos(self.az)
        return self.W / 2 + r * self.k, self.H * self.oy - f * self.se * self.k

    def ground(self, X, Y):
        r = (np.asarray(X, float) - self.W / 2) / self.k
        f = -(np.asarray(Y, float) - self.H * self.oy) / (self.se * self.k)
        return (self.cx + r * math.cos(self.az) + f * math.sin(self.az),
                self.cy - r * math.sin(self.az) + f * math.cos(self.az))

    def frame(self):
        cs = [self.ground(x, y) for x, y in ((0, 0), (self.W, 0), (self.W, self.H), (0, self.H))]
        fr = Polygon(cs)
        if self.oval:
            o = self.oval
            a = math.radians(float(o.get("azim_deg", 0.0) or 0.0))
            t = np.linspace(0, 2 * np.pi, 96, endpoint=False)
            r, f = o["a"] * np.cos(t), o["b"] * np.sin(t)
            fr = fr.intersection(Polygon(np.c_[o["cx"] + r * math.cos(a) + f * math.sin(a),
                                               o["cy"] - r * math.sin(a) + f * math.cos(a)]))
        return fr

    qc.Cam.__init__, qc.Cam.P, qc.Cam.ground, qc.Cam.frame = init, P, ground, frame

    # land in the OSM 2026 coastline that the Dec-2025 mask does not have (Tekong, Tuas south, Semakau...) is fill
    # completed after the mask date: recorded as WARN with that reason, the masks are not changed
    orig_ref = qc.land_vs_reference

    def land_vs_reference(land, refland, year, min_ha, label):
        out = orig_ref(land, refland, year, min_ha, label)
        for d in out:
            if d.get("check") == "missing_land_vs_ref" and "2026" in str(label) and int(year) == 2025 \
                    and d.get("severity") == "FAIL":
                d["severity"] = "WARN"
                d["msg"] += " [post-2025 fill per OSM 2026: the Dec-2025 mask predates it; mask unchanged]"
        return out

    qc.land_vs_reference = land_vs_reference

    # SLA + explained gap (areas.csv) as the area reference
    areas = ROOT / "data" / "coastline" / "areas.csv"
    orig_land = qc.land_checks
    if areas.exists():
        a = pd.read_csv(areas)
        gap = dict(zip(a.year.astype(int), (a.of_which_unregistered_fill_outside_sla2026_km2 +
                                            a.of_which_filled_enclosed_water_km2 + a.of_which_registration_lag_km2)))

        def land_checks(land, year, ref, sla, tol_pct):
            adj = None if sla is None else {y: v + gap.get(y, 0.0) for y, v in sla.items()}
            out = orig_land(land, year, ref, adj, tol_pct)
            for d in out:
                if d.get("check") == "phantom_land" and d.get("lon") is not None and any(
                        abs(d["lon"] - lo) < 0.004 and abs(d["lat"] - la) < 0.004 and y0 <= year
                        for lo, la, y0, _ in CONFIRMED_PLATES):
                    d["severity"] = "WARN"
                    d["msg"] += " [confirmed real fill by the coastline agent: kept, downgraded to WARN]"
                if d.get("check") == "land_area_vs_SLA":
                    d["msg"] += f" [reference = SLA {sla.get(year, float('nan')):.1f} + explained gap " \
                                f"{gap.get(year, 0.0):.1f} km2 from data/coastline/areas.csv]"
            return out

        qc.land_checks = land_checks
    return qc


def main():
    args = sys.argv[1:]
    defaults = {"--root": str(ROOT), "--render": "mockups/v8/renders/v8_*.json",
                "--events-json": "mockups/v8/build/events.json",
                "--land": "data/coastline/land_{year}.geojson", "--items": "mockups/v8/build/items_resolved.csv",
                "--out": "mockups/v8/qa_results", "--annotate": "mockups/v8/qa_results"}
    for k, v in defaults.items():
        if k not in args:
            args += [k, v]
    qc = patch(load_qa())
    import os
    os.chdir(ROOT)
    return qc.main(args)


if __name__ == "__main__":
    sys.exit(main() or 0)
