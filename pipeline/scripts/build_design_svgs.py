"""Render static SVG map plates of Singapore for the design mockups.

All plates share one projection (viewBox 0 0 1200 776):
  x = (lon - 103.59) * 2352.94,  y = (1.48 - lat) * 2352.94
Writes mockups/design-kit/*.svg and sites_px.csv.
Usage: uv run --python 3.12 --with geopandas --with pyogrio scripts/build_design_svgs.py <root>
"""
import csv
import json
import sys
from pathlib import Path

import geopandas as gpd

ROOT = Path(sys.argv[1])
SD = ROOT / "mockups" / "shared-data"
OUT = ROOT / "mockups" / "design-kit"
OUT.mkdir(parents=True, exist_ok=True)
LON0, LAT0, K = 103.59, 1.48, 2352.94
W, H = 1200, 776

PALETTE = {  # URA-inspired, softened
    "Residential": "#E8C77E", "Commercial & mixed-use": "#5B8DB8", "Industrial & business": "#9C86B8",
    "Port & airport": "#8E99A6", "Defence (Special Use)": "#6E7A5C", "Institutional": "#C98B7A",
    "Parks & open space": "#7FB77E", "Sports & recreation (incl. golf)": "#B5D38C", "Agriculture": "#D3DC8F",
    "Cemetery": "#A9A08B", "Transport (roads, rail, depots)": "#F2EFE8", "Utility": "#B9A6A0",
    "Waterbody": "#A9CFE3", "Reserve site (use undetermined)": "#E6E1D6",
}
SEA, LAND_MUTED, OUTLINE = "#DCE7EC", "#EEEBE4", "#B8B2A6"


def path_d(geom):
    polys = geom.geoms if geom.geom_type == "MultiPolygon" else [geom]
    out = []
    for p in polys:
        for ring in [p.exterior, *p.interiors]:
            pts = [(f"{(x - LON0) * K:.1f}", f"{(LAT0 - y) * K:.1f}") for x, y in ring.coords]
            out.append("M" + "L".join(f"{a},{b}" for a, b in pts) + "Z")
    return "".join(out)


def load(name, tol_m):
    g = gpd.read_file(SD / name).to_crs(3414)
    g["geometry"] = g.geometry.simplify(tol_m).buffer(0)
    return g.to_crs(4326)


def svg(layers, title):
    body = "".join(layers)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<title>{title}</title><rect width="{W}" height="{H}" fill="{SEA}"/>{body}</svg>')


def landuse_layers(year):
    g = load(f"landuse_{year}.json", 45)
    order = list(PALETTE)
    g["o"] = g["group"].map(order.index)
    return [f'<path d="{path_d(r.geometry)}" fill="{PALETTE[r.group]}" fill-rule="evenodd"/>'
            for r in g.sort_values("o").itertuples() if not r.geometry.is_empty]


def outline(year, fill=LAND_MUTED, stroke=OUTLINE, sw=0.8):
    f = load(f"footprint_{year}.json", 30)
    return f'<path d="{path_d(f.geometry.iloc[0])}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" fill-rule="evenodd"/>'


def write(name, content):
    (OUT / name).write_text(content)
    print(name, f"{(OUT / name).stat().st_size / 1e3:.0f} KB")


for y in ["2003", "2025"]:
    write(f"sg_landuse_{y}.svg", svg(landuse_layers(y), f"Singapore Master Plan {y} land use"))

write("sg_base.svg", svg([outline("2025")], "Singapore silhouette (MP2025 zoned extent)"))

# land added to the plan since 2003 (2025 footprint minus 2003 footprint), on the muted base
f03 = load("footprint_2003.json", 30).to_crs(3414).geometry.iloc[0]
f25 = load("footprint_2025.json", 30).to_crs(3414).geometry.iloc[0]
added = gpd.GeoSeries([f25.difference(f03).buffer(-15).buffer(15)], crs=3414).to_crs(4326).iloc[0]
write("sg_new_land_2003_2025.svg", svg([outline("2003"), f'<path d="{path_d(added)}" fill="#D9822B" fill-rule="evenodd"/>'],
                                       "Zoned land added 2003 to 2025"))

# change hotspots 2003->2025 coloured by what the land became
ch = load("change_2003_2025.json", 15)
ch = ch[ch.change_type != "dropped from plan"]
paths = [f'<path d="{path_d(r.geometry)}" fill="{PALETTE.get(r.to_group, "#999")}" stroke="#4A4F57" stroke-width="0.4" fill-rule="evenodd"/>'
         for r in ch.itertuples() if not r.geometry.is_empty]
write("sg_change_2003_2025.svg", svg([outline("2025")] + paths, "Land-use change 2003 to 2025"))

# site points in plate pixels
sites = json.loads((SD / "sites.json").read_text())["features"]
with open(OUT / "sites_px.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "name", "category", "status", "year_announced", "year_start", "year_complete_planned",
                "year_complete_actual", "area_ha", "homes_planned", "x", "y", "coord_source", "key_fact"])
    for s in sites:
        p = s["properties"]
        lon, lat = s["geometry"]["coordinates"]
        w.writerow([p["id"], p["name"], p["category"], p["status"], p["year_announced"], p["year_start"],
                    p["year_complete_planned"], p["year_complete_actual"], p["area_ha"], p["homes_planned"],
                    round((lon - LON0) * K, 1), round((LAT0 - lat) * K, 1), p["coord_source"], p["key_fact"]])
(OUT / "palette.json").write_text(json.dumps({"sea": SEA, "land_muted": LAND_MUTED, "outline": OUTLINE,
                                              "groups": PALETTE}, indent=1))
print("done")
