"""Fetch Singapore-only clips of ESA WorldCover 2021 (land cover) and Overture Maps buildings.

Writes:
  data/worldcover/worldcover_2021_sg.tif   10 m land-cover classes, clipped to Singapore
  data/overture/buildings_sg.parquet       building footprints (WKB) with height / num_floors
Usage: uv run --python 3.12 --with rasterio --with duckdb scripts/fetch_3d_data.py <root> [worldcover|buildings|all]
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
WHAT = sys.argv[2] if len(sys.argv) > 2 else "all"
BBOX = (103.59, 1.15, 104.10, 1.48)   # lon/lat, main island + southern and eastern islands


def worldcover():
    import rasterio
    from rasterio.windows import from_bounds
    out = ROOT / "data" / "worldcover"
    out.mkdir(parents=True, exist_ok=True)
    url = ("https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/"
           "ESA_WorldCover_10m_2021_v200_N00E102_Map.tif")
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif"):
        with rasterio.open(url) as src:
            win = from_bounds(*BBOX, transform=src.transform).round_offsets().round_lengths()
            arr = src.read(1, window=win)
            prof = src.profile | {"height": arr.shape[0], "width": arr.shape[1],
                                  "transform": src.window_transform(win), "compress": "deflate",
                                  "tiled": False}
            prof.pop("blockxsize", None); prof.pop("blockysize", None)
    with rasterio.open(out / "worldcover_2021_sg.tif", "w", **prof) as dst:
        dst.write(arr, 1)
    print("worldcover", arr.shape, (out / "worldcover_2021_sg.tif").stat().st_size // 1000, "KB", flush=True)


def buildings():
    import duckdb
    out = ROOT / "data" / "overture"
    out.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    for ext in ("httpfs", "spatial"):
        con.execute(f"INSTALL {ext}; LOAD {ext};")
    con.execute("SET s3_region='us-west-2';")
    x0, y0, x1, y1 = BBOX
    q = f"""
    COPY (
      SELECT id, height, num_floors, subtype, class, geometry
      FROM read_parquet('s3://overturemaps-us-west-2/release/2026-11-18.0/theme=buildings/type=building/*',
                        hive_partitioning=1)
      WHERE bbox.xmin > {x0} AND bbox.xmax < {x1} AND bbox.ymin > {y0} AND bbox.ymax < {y1}
    ) TO '{out / "buildings_sg.parquet"}' (FORMAT PARQUET);
    """
    con.execute(q)
    n = con.execute(f"SELECT count(*), count(height), count(num_floors) FROM '{out / 'buildings_sg.parquet'}'").fetchone()
    print("buildings rows/with height/with floors", n, (out / "buildings_sg.parquet").stat().st_size // 1000, "KB", flush=True)


if WHAT in ("worldcover", "all"):
    worldcover()
if WHAT in ("buildings", "all"):
    buildings()
