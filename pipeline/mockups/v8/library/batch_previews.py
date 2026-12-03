"""Preview sheets in one process for the library: spec items whose preview is missing or older than the spec,
and catalogue point items with no spec ('auto' = OSM 3D / massing fallback). Items with nothing to draw are skipped.

usage: uv run --project mockups/v8 python mockups/v8/library/batch_previews.py [--part K/N] [--list]
"""
import os
import sys
import traceback
from pathlib import Path

V8 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(V8))
from pipeline.catalog import AREA_CATS, LINEAR, _brief_dims, load_items  # noqa: E402


def todo():
    specs = {p.stem for p in (V8 / "landmarks").glob("*.py") if not p.stem.startswith("_")}
    out = []
    for it in load_items():
        i = it["id"]
        pv = V8 / "previews" / f"{i}.png"
        if i in specs:
            if not pv.exists() or os.path.getmtime(V8 / "landmarks" / f"{i}.py") > os.path.getmtime(pv):
                out.append(i)
        elif it["lon"] is not None and it["category"] not in AREA_CATS and i not in LINEAR and \
                _brief_dims(it)[5] not in ("area", "line") and not pv.exists():
            out.append(i)
    return out


def main():
    args = sys.argv[1:]
    ids = todo()
    if "--part" in args:
        k, n = map(int, args[args.index("--part") + 1].split("/"))
        ids = ids[k - 1::n]
    if "--list" in args:
        print(len(ids), " ".join(ids))
        return
    import preview
    ok = bad = 0
    for i in ids:
        try:
            preview.preview(i)
            ok += 1
        except SystemExit as e:
            bad += 1
            print(f"skip {i}: {str(e).splitlines()[0][:120]}", flush=True)
        except Exception as e:  # noqa: BLE001
            bad += 1
            print(f"error {i}: {type(e).__name__}: {e}"[:200], flush=True)
            traceback.print_exc(limit=1)
    print(f"done ok={ok} skipped={bad}", flush=True)


if __name__ == "__main__":
    main()
