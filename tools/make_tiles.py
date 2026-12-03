"""Build Deep Zoom (DZI) pyramids + tiles/manifest.json from flat island renders.

This makes the *temporary* pyramids the site ships until the renderer's deep-zoom tiles land (those come with their
own manifest in the same format). One pyramid per era, 512 px WebP tiles, overlap 0, edge tiles cropped (standard
DZI). The lon/lat -> pixel projection of each era is copied from site/data/views.json.

usage: uv run --with pillow python tools/make_tiles.py --renders <dir with v8_island_<era>.png> --out site/tiles
"""
import argparse
import json
import math
from pathlib import Path

from PIL import Image

TILE = 512


def dzi(img, out_dir, name, quality):
    W, H = img.size
    maxL = math.ceil(math.log2(max(W, H)))
    files = out_dir / f"{name}_files"
    for L in range(maxL, -1, -1):
        s = 2 ** (maxL - L)
        w, h = max(1, math.ceil(W / s)), max(1, math.ceil(H / s))
        im = img if s == 1 else img.resize((w, h), Image.LANCZOS)
        d = files / str(L)
        d.mkdir(parents=True, exist_ok=True)
        for ty in range(math.ceil(h / TILE)):
            for tx in range(math.ceil(w / TILE)):
                box = (tx * TILE, ty * TILE, min(w, (tx + 1) * TILE), min(h, (ty + 1) * TILE))
                im.crop(box).save(d / f"{tx}_{ty}.webp", "WEBP", quality=quality, method=5)
    (out_dir / f"{name}.dzi").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<Image xmlns="http://schemas.microsoft.com/deepzoom/2008" '
        f'Format="webp" Overlap="0" TileSize="{TILE}"><Size Width="{W}" Height="{H}"/></Image>\n')
    return W, H, maxL


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--renders", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--views", default=str(Path(__file__).resolve().parents[1] / "site" / "data" / "views.json"))
    ap.add_argument("--quality", type=int, default=82)
    a = ap.parse_args()
    views = json.loads(Path(a.views).read_text())
    out = Path(a.out)
    eras = []
    for e in views["eras"]:
        src = Path(a.renders) / f"{e['render']}.png"
        img = Image.open(src).convert("RGB")
        W, H, maxL = dzi(img, out / e["id"], e["id"], a.quality)
        k = W / e["px_width"]
        M = [[v * k for v in row] for row in e["lonlat_to_px"]]
        eras.append(dict(id=e["id"], label=e["label"], year=e["year"], master_plan=e["master_plan"],
                         dzi=f"{e['id']}/{e['id']}.dzi", tiles=f"{e['id']}/{e['id']}_files/{{level}}/{{x}}_{{y}}.webp",
                         width=W, height=H, levels=dict(min=0, full_max=maxL, max=maxL), sparse_index=None,
                         lonlat_to_px=M, camera=e["camera"], flat_render=e["render"]))
        print(e["id"], W, H, "levels", maxL)
    man = dict(version=1, kind="temporary", note="built from the 2400 px flat island renders (tools/make_tiles.py); "
               "the renderer's deep-zoom pyramids replace these", tile_size=TILE, overlap=0, format="webp",
               background="#3FA4CC", eras=eras)
    (out / "manifest.json").write_text(json.dumps(man, indent=1))


if __name__ == "__main__":
    main()
