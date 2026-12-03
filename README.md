# Singapore, Moving Day: an illustrated map of changing land use, 2003 to the 2050s

**Live map: https://kush0511.github.io/singapore-land-map/**

[![The whole island in 2025 on the Moving Day map, with the history menu, key and event card](docs/screenshot.jpg)](https://kush0511.github.io/singapore-land-map/)

A zoomable, illustrated picture map of how Singapore's land changed from 2003 to today, and what is planned up to
the 2050s. Step through **458 dated changes** (new land, new towns, rail lines, landmarks opening or being
demolished, zoning moving from one use to another) on a 2.5D cel-shaded map with **323 modelled landmarks**,
URA Master Plan zoning for each edition, and satellite-derived coastlines for every year.

> **Status: deep-zoom tiles coming.** The map currently runs on temporary image pyramids cut from the 2400 px
> renders, so close zooms are soft. Higher-resolution pyramids are being rendered and will replace them in place
> (same manifest format, no code change).

## What it shows

- **Seven eras of the whole island:** 2003, 2008, 2014, 2019 and 2025 as built, and 2030 and the 2040s–50s as
  planned. Ground colour is the URA Master Plan land use of that edition; white models and blueprint-white land
  are plans.
- **458 changes** from a researched timeline (320 dated events, 2003–2026) and the catalogue's future projects
  (138; undated plans are grouped as "2040s–50s").
- **Visible transitions.** Changing era does not crossfade. The old coastline stays as a dashed ghost line, new
  land fills in year by year and sweeps out from the old shore with a sand highlight and a "+N ha · years" label,
  new landmarks rise, demolished ones fade to a dashed outline, and zoning changes flash in the new class colour.
  Stepping to an event highlights exactly its change and frames it.
- **Show changes** overlays what differs from the previous era (land added, new landmarks, demolished, zoning
  changed). **Compare** adds a divider you can drag between two eras.
- A **landmark library** (`/library`) with all 323 models, and an **about page** (`/about`) on method, caveats and
  sources.

## How to use it

| | |
|---|---|
| Step through changes | card arrows (bottom right), `←` / `→`, or play / pause (`Space`) |
| Zoom and pan | wheel, pinch, drag, double-click, `+` / `−`, `0` for the whole island, **Places** for the ten district close-ups |
| Filter and jump | **History** menu (top left): kinds, years `'03`…`'27`, 2028–30, 2030s, 2040s–50s |
| Share a change | link button on the card, or any `#event=<id>` URL, e.g. [`#event=2010_marina_bay_sands_opens`](https://kush0511.github.io/singapore-land-map/#event=2010_marina_bay_sands_opens) |
| Skip an animation | `Esc`, or click the map |

Transitions respect `prefers-reduced-motion` (everything switches instantly).

## How it's built

1. **Research catalogue** (`pipeline/data/catalog`, `pipeline/research_notes`): 350 places and 320 dated events, each
   with sources.
2. **Data:** URA Master Plan land use per edition, yearly coastlines from Landsat and Sentinel-2 (published as
   [singapore-historic-coastlines](https://github.com/kush0511/singapore-historic-coastlines)), OpenStreetMap 3D
   buildings with Overture heights, ESA WorldCover trees.
3. **Landmarks:** 165 hand-written model specs (`pipeline/mockups/v8/landmarks/*.py`) built with a small modelling kit,
   plus 158 OSM / Overture footprint models.
4. **Rendering:** each view is assembled into one mesh and rendered in Blender (orthographic camera, cel shader, ink
   pass). A QA gate checks every render against that year's land mask, the catalogue and the timeline.
5. **Website** (`site/`): plain HTML, CSS and JavaScript with [OpenLayers](https://openlayers.org/) for the deep-zoom
   tile layers. Transitions are polygon masks (canvas `destination-in` compositing in each era layer's
   `postrender`) driven by change geometry projected with each view's camera.

Rebuilding from scratch is documented in [`pipeline/README.md`](pipeline/README.md).

### Repository layout

| path | |
|---|---|
| `site/` | the static site (map, `library/`, `about/`, `data/`, `img/`, `assets/`) |
| `tools/make_tiles.py` | cuts DZI pyramids + `tiles/manifest.json` from flat renders |
| `tools/build_dist.sh` | assembles `site/` + a tiles folder into `build/dist` |
| `tools/deploy_pages.sh` | publishes `build/dist` to the `gh-pages` branch (one orphan commit, so tiles never pile up in history) |
| `pipeline/` | the renderer, landmark specs, QA gate, exporters, research catalogue and notes |

### Run locally

```sh
uv run --with pillow python tools/make_tiles.py --renders <folder with v8_island_<era>.png> --out build/tiles
tools/build_dist.sh build/tiles build/dist
python3 -m http.server 8000 --directory build/dist     # http://localhost:8000
```

The image pyramids are not in the `main` branch; they are deployed with the site on `gh-pages`.

### Tile manifest (`tiles/manifest.json`)

One Deep Zoom (DZI) pyramid per era: 512 px WebP tiles, overlap 0, edge tiles cropped. Levels deeper than
`levels.full_max` may be sparse; the tiles present are listed in `sparse_index` (`{"<level>": ["x_y", ...]}`), and
missing ones fall back to the upscaled parent level.

```json
{
  "version": 1, "tile_size": 512, "overlap": 0, "format": "webp",
  "eras": [{
    "id": "2014", "label": "2014", "year": 2014, "master_plan": "MP2014",
    "dzi": "2014/2014.dzi", "tiles": "2014/2014_files/{level}/{x}_{y}.webp",
    "width": 2400, "height": 1350,
    "levels": {"min": 0, "full_max": 12, "max": 12}, "sparse_index": null,
    "lonlat_to_px": [[a, b, c], [d, e, f]],
    "camera": {"lon": 103.843, "lat": 1.352, "width_m": 68000, "elev_deg": 40, "azim_deg": -25}
  }]
}
```

`lonlat_to_px` maps ground lon/lat to full-resolution pyramid pixels (`px = a·lon + b·lat + c`, `py = d·lon + e·lat + f`),
fitted from the orthographic camera (about 0.2 px error on the 2400 px frame). An era may also carry
`lonlat_to_px_quadratic` (`{"coef": [[6], [6]], "terms": ["lon", "lat", "1", "lon^2", "lon*lat", "lat^2"]}`), which is used instead
when present. Change geometry in `site/data/changes/`
is either lon/lat (`"space": "lonlat"`) or pixels of a given frame width (`"space": "px"`, `"px_width"`).

## Add or improve a landmark

See [`pipeline/mockups/v8/AUTHORING.md`](pipeline/mockups/v8/AUTHORING.md): write a spec file
`landmarks/<item_id>.py`, iterate with `preview.py <item_id>`, re-render, run the QA gate, and open a pull request with
the preview sheet. Corrections to the catalogue (dates, sources, coordinates) are welcome as issues or pull requests
against `pipeline/data/catalog/`.

## Data sources and licences

- **OpenStreetMap**: © OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/). The
  renders are Produced Works from OSM data: credit "© OpenStreetMap contributors" when you reuse them.
- **Overture Maps Foundation**, buildings theme: ODbL 1.0 (© OpenStreetMap contributors, Overture Maps Foundation).
- **URA Master Plan** 2003, 2008 (amended), 2014, 2019 and 2025 (amended) land use, via data.gov.sg:
  [Singapore Open Data Licence v1.0](https://data.gov.sg/open-data-licence).
- **SLA National Map Polygon** via data.gov.sg: Singapore Open Data Licence v1.0.
- **Landsat** 5/7/8/9 Collection 2: courtesy of the U.S. Geological Survey (public domain).
- **Sentinel-2**: contains modified Copernicus Sentinel data 2015–2026.
- **ESA WorldCover 2021**: © ESA WorldCover project 2021, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Timeline sources**: each event's main source is linked on its card; all are in `pipeline/data/catalog`
  (`source_urls`).
- Fonts: Bricolage Grotesque and DM Mono (SIL OFL). Map library: OpenLayers (BSD 2-Clause).

**Licence of this repository:** code is [MIT](LICENSE). Renders, image pyramids, change geometry, site data and
texts are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), subject to the upstream attributions above.

## Caveats

- **Era buildings are a proxy.** OSM shows today's buildings. Earlier eras filter them by that edition's zoning, the
  year's land and the catalogue's opening and demolition years. Ordinary buildings are not tracked one by one.
- **Some landmark forms are estimated** from photos and published figures; plans are white models with approximate
  shapes.
- **Undated plans** are grouped as "2040s–50s, date not announced".
- **Land area differs from SLA's.** The masks count land when it is physically there (including unsurveyed fill and
  enclosed reservoirs), so they run 16–27 km² above SLA's registered area, mostly from registration lag.
- Master Plan zoning is planned use; a few known mismatches are drawn as they are on the ground.
- Change geometry used by the transitions is currently derived from the coastline masks, Master Plan change patches
  and landmark anchors; landmark silhouettes are approximated by boxes.
- The map is illustrative, not a survey map.

## Related

- [singapore-historic-coastlines](https://github.com/kush0511/singapore-historic-coastlines): the yearly land masks
  and reclamation patches used here.
