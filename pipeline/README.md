# Pipeline: rebuilding the renders and the site data

This folder is the project root for the Python pipeline. Every script resolves paths relative to it, so run
commands from here (`cd pipeline`). The layout keeps the working names used while building the map:

| path | what |
|---|---|
| `mockups/v8/` | the v8 renderer: `views.py` (camera presets), `render.py`, `preview.py`, `kit/` (modelling kit), `landmarks/` (165 landmark specs plus `_zone_*` helpers), `pipeline/` (scene assembly, Blender job, ink pass, OSM fetch/processing, QA wrapper), `qa/` (QA gate), `board/` (timeline and site exporters), `library/` (contact sheets), `AUTHORING.md`, `pyproject.toml` / `uv.lock` |
| `mockups/v6/prep_v6.py`, `mockups/v7/prep_v7.py` | build the zoning and land caches (`mockups/v6/cache/geo.pkl`, `mockups/v7/cache/era.pkl`) that the v8 scene reads |
| `mockups/design-kit/future_shapes.geojson` | traced future reclamation (Long Island, southern Tekong, Western Island) |
| `data/catalog/` | the research catalogue: `items.csv` (350 places), `timeline_v2.csv` (320 dated events), landmark and project model briefs (`landmark_specs_*.jsonl`) and the issue logs |
| `data/sites_inventory.*`, `data/land_area_timeseries.csv` | reclamation sites inventory and SLA land-area series |
| `research_notes/` | the research notes behind the catalogue (landmarks, timeline, projects, reclamation and land use) |
| `scripts/` | data preparation: Master Plan change analysis, WorldCover / Overture fetch, catalogue merge, layers for the v6 caches |

## Requirements

- Python 3.12 and [uv](https://docs.astral.sh/uv/) (`uv run --project mockups/v8 ...` installs the locked dependencies)
- Blender 4.x on the `PATH`, or set `BLENDER=/path/to/blender`
- About 2 GB of disk for the raw data below

## Third-party data (not in the repository)

Fetch these into `pipeline/data/` (all are excluded by `.gitignore`):

| path | source | how |
|---|---|---|
| `data/osm/raw/`, `data/osm/buildings_sg.parquet`, `data/osm/named_sg.parquet` | OpenStreetMap via the Overpass API (ODbL) | `python3 -I mockups/v8/pipeline/osm_fetch.py "$PWD"` then `uv run --project mockups/v8 python -I mockups/v8/pipeline/osm_process.py "$PWD"` |
| `data/overture/buildings_sg.parquet` | Overture Maps buildings theme (ODbL) | `uv run --python 3.12 --with duckdb --with rasterio python scripts/fetch_3d_data.py "$PWD" buildings` |
| `data/worldcover/worldcover_2021_sg.tif` | ESA WorldCover 2021 (CC BY 4.0) | `uv run --python 3.12 --with duckdb --with rasterio python scripts/fetch_3d_data.py "$PWD" worldcover` |
| `data/ura_master_plan/MP{2003,2008_amended,2014,2019,2025_amended_2026}_land_use.geojson` | URA Master Plan land use via data.gov.sg (Singapore Open Data Licence). Dataset ids: MP2003 `d_78c9a05019ea8594a657c192bddcd2d6`, MP2008 amended `d_70c30cbe7e5cc1286e7ed9fdea27ce28`, MP2014 `d_6c3e60b98c170edc47024795330c1353`, MP2019 `d_90d86daa5bfaa371668b84fa5f01424f`, MP2025 amended `d_7a03324bed531cdff76a16239b0e84e1` | download the GeoJSON from data.gov.sg (about 775 MB in total) |
| `data/derived/` | built from the Master Plan layers | `uv run --with geopandas --with rasterio --with pyogrio python scripts/mp_change_analysis.py "$PWD"` |
| `data/coastline/` (`land_YYYY.geojson`, `inland_water_YYYY.geojson`, `reclamation_patches.geojson`, `areas.csv`, `raw/sla/national_map_polygon.geojson`) | the [Singapore historic coastlines dataset](https://github.com/kush0511/singapore-historic-coastlines) (Landsat, Sentinel-2 and SLA National Map) | copy or symlink the dataset's files into `data/coastline/`; the SLA National Map Polygon comes from data.gov.sg dataset `d_29f066d67df3eae91df8a42f443863c8` |

Then build the intermediate layers and caches:

```sh
uv run --python 3.12 --with geopandas --with pyogrio python scripts/build_mockup_data.py "$PWD"          # mockups/shared-data/
uv run --python 3.12 --with rasterio --with geopandas --with pyogrio --with pillow python scripts/prep_3d_layers.py "$PWD"   # mockups/render3d/layers/
uv run --project mockups/v8 python mockups/v6/prep_v6.py "$PWD"                                          # mockups/v6/cache/geo.pkl
uv run --project mockups/v8 python mockups/v7/prep_v7.py "$PWD"                                          # mockups/v7/cache/era.pkl
```

## Render, check, export

```sh
uv run --project mockups/v8 python -I mockups/v8/board/build_timeline.py        # mockups/v8/build/events.json (458 events)
uv run --project mockups/v8 python mockups/v8/render.py                         # all 27 views -> mockups/v8/renders/
uv run --project mockups/v8 python -I mockups/v8/pipeline/qa_gate.py            # QA gate -> mockups/v8/qa_results/
uv run --project mockups/v8 python -I mockups/v8/board/export_site.py ../site   # site/data/ (events, views, change geometry, landmarks)
```

Then, from the repository root, make the image pyramids and assemble the site:

```sh
uv run --with pillow python tools/make_tiles.py --renders pipeline/mockups/v8/renders --out build/tiles
tools/build_dist.sh build/tiles build/dist        # site/ + tiles/ -> build/dist (serve it with python3 -m http.server)
```

`tools/make_tiles.py` makes temporary pyramids from the 2400 px island renders. Deep-zoom pyramids rendered at
higher resolution use the same `tiles/manifest.json` format (see the main README).

## Add or improve a landmark

Read [`mockups/v8/AUTHORING.md`](mockups/v8/AUTHORING.md). In short: write `mockups/v8/landmarks/<item_id>.py` with
`build(k, item)` using the kit, iterate on `preview.py <item_id>` (about 10 s per sheet), re-render the views that
show it, run the QA gate, and open a pull request with the preview sheet.
