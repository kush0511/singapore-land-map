"""Compare URA Master Plan land-use editions (2003, 2008, 2014, 2019, 2025).

Rasterises each edition onto a common 10 m grid in SVY21 (EPSG:3414), maps the
~33 URA land-use codes to 14 harmonised groups, then writes:
  data/derived/area_by_lu_desc.csv          raw URA category hectares per edition
  data/derived/area_by_group.csv            harmonised group hectares per edition
  data/derived/transition_<a>_<b>.csv       from-group x to-group hectares
  data/derived/change_<a>_<b>.geojson       patches >= MIN_HA that changed group (WGS84)
  data/derived/landuse_<ed>_grouped.geojson dissolved, simplified group layer per edition
  data/derived/footprint_<ed>.geojson       outline of everything the plan zones
Usage: uv run --with geopandas --with rasterio --with pyogrio scripts/mp_change_analysis.py <root>
"""
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio.features
from rasterio.transform import from_origin
from shapely.geometry import shape

ROOT = Path(sys.argv[1])
SRC = ROOT / "data" / "ura_master_plan"
OUT = ROOT / "data" / "derived"
OUT.mkdir(parents=True, exist_ok=True)

EDITIONS = {
    "2003": "MP2003_land_use.geojson",
    "2008": "MP2008_amended_land_use.geojson",
    "2014": "MP2014_land_use.geojson",
    "2019": "MP2019_land_use.geojson",
    "2025": "MP2025_amended_2026_land_use.geojson",
}
RES = 10.0            # metres per cell for change detection
VEC_RES = 20.0        # coarser grid for the per-edition display layers
MIN_HA = 1.0          # drop change patches smaller than this

GROUPS = [  # code, label (order = raster value; 0 = not zoned / sea)
    (1, "Residential"), (2, "Commercial & mixed-use"), (3, "Industrial & business"),
    (4, "Port & airport"), (5, "Defence (Special Use)"), (6, "Institutional"),
    (7, "Parks & open space"), (8, "Sports & recreation (incl. golf)"),
    (9, "Agriculture"), (10, "Cemetery"), (11, "Transport (roads, rail, depots)"),
    (12, "Utility"), (13, "Waterbody"), (14, "Reserve site (use undetermined)"),
]
LABEL = {0: "Not zoned (sea / outside plan)", **dict(GROUPS)}
MAP = {
    "RESIDENTIAL": 1, "RESIDENTIAL WITH COMMERCIAL AT 1ST STOREY": 1,
    "RESIDENTIAL / INSTITUTION": 1, "COMMERCIAL & RESIDENTIAL": 1,
    "COMMERCIAL": 2, "HOTEL": 2, "WHITE": 2, "COMMERCIAL / INSTITUTION": 2,
    "BUSINESS 1": 3, "BUSINESS 2": 3, "BUSINESS PARK": 3, "BUSINESS 1 - WHITE": 3,
    "BUSINESS 2 - WHITE": 3, "BUSINESS PARK - WHITE": 3,
    "PORT / AIRPORT": 4, "SPECIAL USE": 5,
    "CIVIC & COMMUNITY INSTITUTION": 6, "EDUCATIONAL INSTITUTION": 6,
    "HEALTH & MEDICAL CARE": 6, "PLACE OF WORSHIP": 6,
    "PARK": 7, "OPEN SPACE": 7, "BEACH AREA": 7,
    "SPORTS & RECREATION": 8, "AGRICULTURE": 9, "CEMETERY": 10,
    "ROAD": 11, "MASS RAPID TRANSIT": 11, "LIGHT RAPID TRANSIT": 11, "TRANSPORT FACILITIES": 11,
    "UTILITY": 12, "WATERBODY": 13, "RESERVE SITE": 14,
}


def group_of(desc):
    if desc is None:
        return None
    d = str(desc).strip().upper()
    if d in MAP:
        return MAP[d]
    if d.startswith("RESIDENTIAL WITH COMMERCIAL"):
        return 1
    return None


def main():
    layers, raw_rows = {}, []
    for ed, fn in EDITIONS.items():
        print("reading", ed, flush=True)
        g = gpd.read_file(SRC / fn, engine="pyogrio").to_crs(3414)
        g["grp"] = g["LU_DESC"].map(group_of)
        unmapped = g.loc[g["grp"].isna() & g["LU_DESC"].notna(), "LU_DESC"].unique()
        if len(unmapped):
            print("  unmapped:", unmapped)
        g = g[g["grp"].notna()]
        g["area_ha"] = g.geometry.area / 1e4
        for desc, ha in g.groupby("LU_DESC")["area_ha"].sum().items():
            raw_rows.append({"edition": ed, "lu_desc": desc, "area_ha": round(ha, 1)})
        layers[ed] = g
    pd.DataFrame(raw_rows).pivot(index="lu_desc", columns="edition", values="area_ha") \
        .fillna(0).to_csv(OUT / "area_by_lu_desc.csv")

    xmin, ymin, xmax, ymax = np.array([l.total_bounds for l in layers.values()]).T
    xmin, ymin, xmax, ymax = xmin.min() - 50, ymin.min() - 50, xmax.max() + 50, ymax.max() + 50

    def raster(g, res):
        w, h = int(np.ceil((xmax - xmin) / res)), int(np.ceil((ymax - ymin) / res))
        t = from_origin(xmin, ymax, res, res)
        # rasterise small groups last so they are not hidden under big neighbours
        shapes = ((geom, int(v)) for geom, v in zip(g.geometry, g["grp"]))
        arr = rasterio.features.rasterize(shapes, out_shape=(h, w), transform=t, fill=0, dtype="uint8")
        return arr, t

    grids, cell_ha = {}, RES * RES / 1e4
    group_rows = []
    for ed, g in layers.items():
        print("rasterising", ed, flush=True)
        arr, t = raster(g, RES)
        grids[ed] = arr
        counts = np.bincount(arr.ravel(), minlength=15)
        for code, label in GROUPS:
            group_rows.append({"edition": ed, "group": label, "area_ha": round(counts[code] * cell_ha, 1)})
        group_rows.append({"edition": ed, "group": "TOTAL zoned", "area_ha": round(counts[1:].sum() * cell_ha, 1)})
    transform = t
    pd.DataFrame(group_rows).pivot(index="group", columns="edition", values="area_ha") \
        .reindex([l for _, l in GROUPS] + ["TOTAL zoned"]).to_csv(OUT / "area_by_group.csv")

    eds = list(EDITIONS)
    pairs = list(zip(eds, eds[1:])) + [("2003", "2025")]
    min_cells = int(MIN_HA / cell_ha)
    for a, b in pairs:
        print("comparing", a, b, flush=True)
        A, B = grids[a], grids[b]
        m = np.zeros((15, 15))
        np.add.at(m, (A.ravel(), B.ravel()), 1)
        labels = [LABEL[i] for i in range(15)]
        pd.DataFrame(m * cell_ha, index=labels, columns=labels).round(1) \
            .rename_axis(f"from {a} \\ to {b}").to_csv(OUT / f"transition_{a}_{b}.csv")

        changed = (A != B) & (B != 0) | ((A != 0) & (B == 0))
        code = np.where(changed, A.astype("int32") * 100 + B.astype("int32") + 1, 0).astype("int32")
        feats = []
        for geom, v in rasterio.features.shapes(code, mask=code > 0, transform=transform, connectivity=4):
            v = int(v) - 1
            fa, fb = v // 100, v % 100
            s = shape(geom)
            ha = s.area / 1e4
            if ha < MIN_HA:
                continue
            kind = "new zoned land" if fa == 0 else ("dropped from plan" if fb == 0 else "use changed")
            feats.append({"from_group": LABEL[fa], "to_group": LABEL[fb], "change_type": kind,
                          "area_ha": round(ha, 2), "geometry": s.simplify(RES)})
        cg = gpd.GeoDataFrame(feats, crs=3414)
        cg = cg.to_crs(4326)
        cg.to_file(OUT / f"change_{a}_{b}.geojson", driver="GeoJSON", engine="pyogrio",
                   layer_options={"COORDINATE_PRECISION": 6})
        print(f"  {len(cg)} patches >= {MIN_HA} ha, {cg.area_ha.sum():.0f} ha total", flush=True)

    for ed, g in layers.items():
        print("display layer", ed, flush=True)
        arr, t = raster(g, VEC_RES)
        feats = [{"group": LABEL[int(v)], "geometry": shape(geom).simplify(VEC_RES)}
                 for geom, v in rasterio.features.shapes(arr, mask=arr > 0, transform=t, connectivity=4)]
        dg = gpd.GeoDataFrame(feats, crs=3414).dissolve("group").reset_index()
        dg["area_ha"] = (dg.geometry.area / 1e4).round(1)
        dg.to_crs(4326).to_file(OUT / f"landuse_{ed}_grouped.geojson", driver="GeoJSON", engine="pyogrio",
                                layer_options={"COORDINATE_PRECISION": 5})
        fp = (arr > 0).astype("uint8")
        fps = [shape(geom).simplify(VEC_RES) for geom, v in
               rasterio.features.shapes(fp, mask=fp > 0, transform=t, connectivity=8)]
        fg = gpd.GeoDataFrame({"edition": [ed]}, geometry=[gpd.GeoSeries(fps, crs=3414).union_all()], crs=3414)
        fg["area_ha"] = (fg.geometry.area / 1e4).round(1)
        fg.to_crs(4326).to_file(OUT / f"footprint_{ed}.geojson", driver="GeoJSON", engine="pyogrio",
                                layer_options={"COORDINATE_PRECISION": 5})
    print("done", flush=True)


if __name__ == "__main__":
    main()
