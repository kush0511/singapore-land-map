"""Landmark library contact sheets: the HERO and MAP panels of every preview sheet (mockups/v8/previews/<id>.png),
grouped by category, captioned with name, years and 'spec' (hand-written landmarks/<id>.py) or 'auto' (OSM 3D /
massing fallback). 2400 px wide, <= ~6000 px tall each -> mockups/v8/library/library_<n>.png

usage: uv run --project mockups/v8 python -I mockups/v8/library/build_library.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

V8 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(V8))
from pipeline.catalog import is_plan, load_items  # noqa: E402

GROUPS = [
    ("Icons and towers", {"modern_icon", "cbd_tower", "mixed_use", "hotel_retail", "landmark"}),
    ("Heritage, religious and civic", {"heritage", "religious", "civic"}),
    ("Culture, education and health", {"culture", "education", "health"}),
    ("Sport, leisure and nature", {"sport", "leisure", "nature"}),
    ("Homes", {"housing", "residential_icon", "district"}),
    ("Transport, port and airport", {"transport", "port", "airport"}),
    ("Infrastructure and utilities", {"infrastructure", "reclamation"}),
]
W, PW, PH, CAP, GAP, HEAD = 2400, 400, 288, 46, 0, 64
TILE_W, TILE_H = 2 * PW, PH + CAP
COLS = W // TILE_W
MAX_H = 6000
BG, INK, MUTED, PLAN = "#FBF8F1", "#1E2B3C", "#5A6B7C", "#5F86AE"


def font(n, bold=False):
    for p in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
              "/Library/Fonts/Arial.ttf"):
        try:
            return ImageFont.truetype(p, n)
        except OSError:
            pass
    return ImageFont.load_default()


def years(it):
    a, b = it.get("year_from"), it.get("year_to")
    a = str(int(a)) if a else "?"
    if is_plan(it):
        return f"plan {a if a != '?' else 'no date'}"
    return f"{a}-{int(b)}" if b else f"{a}-"


def tile(it, specs):
    src = V8 / "previews" / f"{it['id']}.png"
    im = Image.open(src).convert("RGB")
    hero = im.crop((0, 96, 1200, 960)).resize((PW, int(PW * 864 / 1200)))
    mp = im.crop((1200, 96, 2400, 960)).resize((PW, int(PW * 864 / 1200)))
    t = Image.new("RGB", (TILE_W, TILE_H), BG)
    t.paste(hero.crop((0, 0, PW, PH)), (0, 0))
    t.paste(mp.crop((0, 0, PW, PH)), (PW, 0))
    d = ImageDraw.Draw(t)
    d.line([(PW, 0), (PW, PH)], fill="#E4DCCB", width=2)
    name = it["name"] if len(it["name"]) <= 52 else it["name"][:50] + "…"
    d.text((10, PH + 5), name, fill=INK, font=font(19, True))
    tag = "spec" if it["id"] in specs else "auto"
    d.text((10, PH + 26), f"{years(it)}  ·  {it['category']}  ·  {it['id']}", fill=MUTED, font=font(14))
    tw = d.textlength(tag, font=font(15, True))
    d.rounded_rectangle([TILE_W - tw - 26, PH + 8, TILE_W - 8, PH + 30], 6,
                        fill=INK if tag == "spec" else "#FFFFFF", outline=INK if tag == "spec" else PLAN, width=2)
    d.text((TILE_W - tw - 17, PH + 10), tag, fill="#FFFFFF" if tag == "spec" else PLAN, font=font(15, True))
    return t


def main():
    specs = {p.stem for p in (V8 / "landmarks").glob("*.py") if not p.stem.startswith("_")}
    items = [it for it in load_items() if (V8 / "previews" / f"{it['id']}.png").exists()]
    seen, blocks = set(), []
    for gname, cats in GROUPS + [("Other", None)]:
        mem = [it for it in items if it["id"] not in seen and (cats is None or it["category"] in cats)]
        mem.sort(key=lambda it: (it["id"] not in specs, it["name"].lower()))
        for it in mem:
            seen.add(it["id"])
        if mem:
            blocks.append((gname, mem))
    out_dir = V8 / "library"
    for f in out_dir.glob("library_*.png"):
        f.unlink()
    sheets, cur, y = [], [], 0
    # lay out: group heading + rows of COLS tiles; break sheets at MAX_H (a group may continue on the next sheet)
    for gname, mem in blocks:
        rows = [mem[i:i + COLS] for i in range(0, len(mem), COLS)]
        first = True
        for r in rows:
            need = (HEAD if first or not cur else 0) + TILE_H + 8
            if y + need > MAX_H and cur:
                sheets.append(cur)
                cur, y = [], 0
            if first or not cur:
                cur.append(("head", gname + ("" if first else " (continued)")))
                y += HEAD
            cur.append(("row", r))
            y += TILE_H + 8
            first = False
    if cur:
        sheets.append(cur)
    n_tiles = 0
    for k, sh in enumerate(sheets, 1):
        H = sum(HEAD if a == "head" else TILE_H + 8 for a, _ in sh) + 70
        S = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(S)
        d.text((16, 14), f"v8 landmark library  ·  sheet {k} of {len(sheets)}  ·  hero 3/4 view | map camera in context",
               fill=INK, font=font(26, True))
        y = 60
        for a, v in sh:
            if a == "head":
                d.rectangle([0, y + 8, W, y + HEAD - 6], fill="#EFE7D6")
                d.text((16, y + 18), v, fill=INK, font=font(28, True))
                y += HEAD
            else:
                for j, it in enumerate(v):
                    S.paste(tile(it, specs), (j * TILE_W, y))
                    n_tiles += 1
                y += TILE_H + 8
        S.save(out_dir / f"library_{k}.png", optimize=True)
        print(f"library_{k}.png {W}x{H}")
    print("tiles", n_tiles, "spec", sum(1 for it in items if it["id"] in specs), "auto",
          sum(1 for it in items if it["id"] not in specs))


if __name__ == "__main__":
    main()
