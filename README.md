# Singapore, Moving Day: an illustrated map of changing land use, 2003 to the 2050s

**Live map: https://kush0511.github.io/singapore-land-map/**

[![The whole island in 2025 on the Moving Day map, with the history menu, key and event card](docs/screenshot.jpg)](https://kush0511.github.io/singapore-land-map/)

A zoomable, illustrated picture map of how Singapore's land changed from 2003 to today, and what is planned up to
the 2050s. Scrub year by year through **572 dated changes** (new land, new towns, rail lines and stations, landmarks
opening or being demolished, zoning moving from one use to another) on a 2.5D cel-shaded map with **323 modelled
landmarks**, URA Master Plan zoning for each edition, and satellite-derived coastlines for every year. The island is
rendered at five zoom levels down to about 1.8 m per pixel (38,400 × 21,600 px per era).

## What it shows

- **Seven eras of the whole island:** 2003, 2008, 2014, 2019 and 2025 as built, and 2030 and the 2040s–50s as
  planned. Ground colour is the URA Master Plan land use of that edition; white models and blueprint-white land
  are plans.
- **572 changes** in three tiers (51 headline, 155 notable, 366 local), from a researched timeline and the
  catalogue's future projects. Undated plans are grouped as "2040s–50s". Each tier shows from a zoom band up:
  island, district or local. Policy events appear only in the story.
- **True year-by-year state.** Every year from 2003 to 2030 is its own map: the latest rendered era, with the next
  era's pixels revealed inside that year's new land and the silhouettes of what opened by then. Zoning switches at
  Master Plan years.
- **Two-phase reveal.** Stepping a year never moves the camera. What is about to change first shows as a red
  hologram, with pings and edge arrows for changes outside the view. Then it materialises: buildings rise behind a
  scan line, new land sweeps out from the old shore with a "+N ha · year" label, zoning spreads across each parcel
  from the side it was captured from, and demolitions leave a dashed ghost. Going back plays it in reverse.
- **Story mode.** Clicking an event flies to it and plays its change. "Back to your view" returns you to where you
  were.
- **Show changes** outlines everything since the last Master Plan, with "■ A → ■ B · N ha" flags on the biggest
  zoning changes and a ledger in the key. **Land / Zoning / Buildings** toggles follow the zoom band until you set
  them. **Compare** adds a divider you can drag to the earlier map.
- A **landmark library** (`/library`) with all 323 models, and an **about page** (`/about`) on method, caveats and
  sources.

## How to use it

| | |
|---|---|
| Step through years | card arrows or the scrubber (bottom right), `←` / `→`, or play / pause (`Space`); dragging the scrubber is instant and the last step animates |
| Zoom and pan | two-finger scroll or wheel, pinch, drag (with a kinetic release), double-click, `+` / `−`, `0` for the whole island, **Places** for the ten district close-ups |
| See what is in view | **In view** menu (top left): kinds, a year grid, and the changes in view for the year |
| Open an event | click it in the list or on the card: the map flies there; `←` / `→` go to the next event of the same tier; `Esc` or the scrubber returns to the years |
| Share | link button on the card: `#year=<year>` or `#event=<id>`, e.g. [`#event=2010_marina_bay_sands_opens`](https://kush0511.github.io/singapore-land-map/#event=2010_marina_bay_sands_opens) |

With `prefers-reduced-motion` the map switches instantly and outlines what changed instead of animating it.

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
5. **Deep-zoom tiles:** each era is rendered island-wide at five levels (L0 2400 px to L4 38,400 px wide) with
   less height exaggeration at each level, and cut into 512 px WebP Deep Zoom tiles.
6. **Website** (`site/`): plain HTML, CSS and JavaScript with [OpenLayers](https://openlayers.org/) for the deep-zoom
   tile layers. A year at rest is a single tile layer: each tile is the base era's tile with the next era's tile
   drawn inside that year's changes (yearly land, landmark silhouettes), composed once when the tile loads and
   shared between years that reveal the same things. While a change animates, both eras are drawn live with a
   per-frame canvas mask, the zoning captures spreading along their arrival fields. Tiles are decoded and cropped
   with `createImageBitmap`, every coarser level is preloaded so zooming never shows a blank tile, and wheel,
   trackpad and pinch zoom are applied per event about the cursor (gains in `ZOOM` at the top of `site/assets/map.js`).
   `pipeline/mockups/v8/board/export_site.py` builds `site/data/` from the renderer's change files and the timeline.

Rebuilding from scratch is documented in [`pipeline/README.md`](pipeline/README.md).

### Repository layout

| path | |
|---|---|
| `site/` | the static site (map, `library/`, `about/`, `data/`, `img/`, `assets/`) |
| `tools/make_tiles.py` | cuts DZI pyramids + `tiles/manifest.json` from flat renders |
| `tools/build_dist.sh` | assembles `site/` + a tiles folder into `build/dist` (incremental rsync) |
| `tools/deploy_pages.sh` | publishes `build/dist` to the `gh-pages` branch as one parentless commit, so tiles never pile up in history. It keeps a checkout in `build/pages` and syncs by checksum, so only changed files are uploaded; `--only <path>` limits the sync to named paths, `--dry-run` lists the changes |
| `pipeline/` | the renderer, landmark specs, QA gate, exporters, research catalogue and notes |

### Run locally

```sh
tools/build_dist.sh <renderer tiles folder> build/dist
python3 -m http.server 8000 --bind 127.0.0.1 --directory build/dist     # http://localhost:8000
```

`tools/make_tiles.py` can cut quick pyramids from flat renders (`--renders <folder with v8_island_<era>.png>`) if
you do not have the renderer's tiles.

The image pyramids are not in the `main` branch; they are deployed with the site on `gh-pages`.

### Tiles and projection

One Deep Zoom (DZI) pyramid per era (`tiles/<era>/<era>.dzi`, `tiles/<era>/<era>_files/<level>/<x>_<y>.webp`):
512 px WebP tiles with a 1 px overlap, complete at every level (no sparse tiles). All eras share one size
(38,400 × 21,600 px at DZI level 16) and one projection. Our levels L0–L4 are DZI levels 12–16; lower DZI levels
are downsampled from L0. `tiles/manifest.json` lists the eras and per-level sizes, metres per pixel, height
exaggeration and landmark plan scales. `tiles/projection.json` maps ground to full-resolution pixels:
`lonlat_to_px_quadratic` (terms `lon, lat, 1, lon², lon·lat, lat²`), an affine fallback, and SVY21 (EPSG:3414)
matrices both ways. Heights shift upward on screen by `top_dy_full_px_per_m` for each level, so ground pins use the
ground point and lift by the level's offset.

`site/data/` holds the site's own exports: `views.json` (eras, years, presets, projection), `events.json` (the
timeline with tier, zoom band, group and parent links), and `changes/` (per-step yearly land, landmark silhouettes,
the safety-mask pixels, and the renderer's zoning-capture files with their arrival fields).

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
- Between rendered eras, a year's state is assembled from the next era's pixels inside that year's land and
  landmark silhouettes; ordinary buildings switch at the next rendered era.
- The map is illustrative, not a survey map.

## Related

- [singapore-historic-coastlines](https://github.com/kush0511/singapore-historic-coastlines): the yearly land masks
  and reclamation patches used here.
