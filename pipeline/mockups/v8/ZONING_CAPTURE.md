# Zoning captures

This document covers the data for the zoning "capture" animation described in `INTERACTION_V2.md` §4. The contract is §6 of that file. For each pair of consecutive Master Plans, every parcel whose grouped class changed is stored as one capture: class A becomes class B, the new class spreads in from where B already is, and an arrival field says when each point turns over.

Paths are relative to `mockups/v8/`.

| file | what |
|---|---|
| `tiles/changes/zoning_capture_<A>_<B>.json` | captures, ledger, palette, seeds, flags (A_B = 2003_2008, 2008_2014, 2014_2019, 2019_2025) |
| `tiles/changes/zoning_capture_<A>_<B>_field.png` | atlas of per-capture arrival fields, 8-bit grey |
| `pipeline/zoning_capture.py` | the script that builds both (and the QA images) |
| `qa/zoning_capture/` | check images and per-capture field statistics |

Rebuild everything (about 1 minute, CPU only, peak about 4 GB RAM):

```
uv run --project mockups/v8 python mockups/v8/pipeline/zoning_capture.py --qa        # all four pairs
uv run --project mockups/v8 python mockups/v8/pipeline/zoning_capture.py 2014_2019    # one pair
uv run --project mockups/v8 python mockups/v8/pipeline/zoning_capture.py --qa-only    # QA images from existing files
```

Per-year 5 m class grids are cached in `build/zoning_capture/grid_<Y>.npz` (21 MB). Delete them if the renderer's zones, land files or overrides change.

## 1. Coordinates and geometry

The geometry conventions are those of `TILES.md` §6:
- All coordinates are whole full-resolution pyramid pixels (38400 × 21600) at ground level, from `projection.json` `ground_3414_to_px`. Level L pixels are full-res / 2^(4−L).
- A polygon is a list of rings, and each ring is a flat list `[x0, y0, x1, y1, …]`. The first ring is the outside; any others are holes. A multipolygon is a list of polygons.
- A polyline is a flat list. A point is `[x, y]`.
- A bbox is `[x0, y0, x1, y1]`.
- Polygons are simplified at 6 px (1.5 px at L2), the same tolerance as the other zoning geometry.

## 2. JSON

```
{
  pair: "2014_2019",
  plans: ["MP2014", "MP2019"],
  px_width: 38400, px_height: 21600,
  palette:        {class: hex},   // ground colours the tiles use (kit/palette.py GROUND), classes used in this pair
  palette_accent: {class: hex},   // the strong roof colour of the same class (kit/palette.py ROOF): use for wash / front band
  labels:         {class: "Homes"},             // short labels for flags and ledger rows
  labels_long:    {class: "Residential"},
  field: {file, scale: 8, encoding, size: [w, h], cell_centre},
  timing: {...},                  // how t_scale and band_min were set (text)
  stats: {...},                   // counts before and after filtering (section 5)
  ledger: [{from, to, area_ha, count}],            // island-wide, largest first
  ledger_district: {district: [{from, to, area_ha, count}]},
  captures: [ {
    id: "zc2014_2019_0001",       // sorted by area, largest first
    from, to,                     // renderer class codes (below)
    area_ha, district,
    bbox_px: [x0, y0, x1, y1],    // = the field's footprint, snapped to the 8 px field grid, 2 field px padding
    poly_px: multipolygon,        // the parcel; clip drawing to it
    seed: {type: "neighbour" | "road" | "centroid", why, point_px: [x, y], edge_px?: polyline},
    flag_px: [x, y],              // where the flag stands: just inside the parcel, next to the seed
    field_rect: [x, y, w, h],     // in the atlas PNG
    t_scale,                      // duration = 2.0 s * t_scale (1.5 s at 0.5 ha ... 2.5 s at >= 100 ha, sqrt of area)
    band_min: "island" | "district" | "local",     // area >= 10 ha / >= 2 ha / >= 0.5 ha
    // extras
    from_lu, from_lu_share, to_lu, to_lu_share,    // dominant raw Master Plan LU_DESC ("Business 2", "Residential") and its share
    from_hatched, to_hatched,     // a reserve side drawn hatched (building cover < 8 %) in that era's tiles
    centre_px,                    // a point inside the parcel, for labels and tooltips
    override?: {side, site, note} // class comes from the renderer's known-site override (section 6)
  } ]
}
```

Class codes are the renderer's (`pipeline/scene.py` `CODES`): `res com ind port airport civic def reserve road util park sports farm cemetery water`. `road` stands for the whole "Transport (roads, rail, depots)" group.

The tooltip in §4 ("MP2014: Business 2 → MP2019: Residential, 42 ha, Paya Lebar") can be built from `plans`, `from_lu`, `to_lu`, `area_ha` and `district`. The flag label ("■ Industry → ■ Homes · 42 ha") uses `labels` and `palette_accent`.

`district` is the nearest of the 55 URA planning-area centres, plus a few named localities where the large changes are (Lentor, Bidadari, Jurong Lake District, Keppel / Greater Southern Waterfront, Paya Lebar Air Base and others). It uses approximate centres, not boundaries, because no planning-area boundary file is in the project. Treat it as a place label, not an exact administrative area.

## 3. Field atlas

- Mode `L` (8-bit grey), width 2048. For a capture, its field is `atlas[y:y+h, x:x+w]` with `[x, y, w, h] = field_rect`.
- Value `v`: arrival = `v / 254`. 0 is the seed and 1 is the last point captured. **255 is outside.**
- Field pixel `(i, j)` covers full-res px `bbox_px[0] + 8i … +8`, `bbox_px[1] + 8j … +8`. Its centre is at `bbox_px[0] + 8(i + 0.5)`. To sample at full-res `(x, y)`: `u = (x − bbox_px[0]) / 8 − 0.5`, `v = (y − bbox_px[1]) / 8 − 0.5`, bilinear.
- The values are extended 2 field px beyond the parcel, so a bilinear sample anywhere inside `poly_px` never touches 255 (checked for every capture). The field is only meaningful inside `poly_px`: clip to the polygon, not to `v < 255`.
- In WebGL, upload the atlas once with `LINEAR` filtering. Per capture, pass `bbox_px` and `field_rect` as uniforms and the polygon as a stencil or mask.

**Drawing at progress t (0..1)** (as the QA images do):
- inside `poly_px` with `arrival < t`: the new era's tile pixels;
- `t − 0.25 < arrival < t`: in addition, a wash of `palette_accent[to]` that fades towards older arrivals;
- `|arrival − t| <` about 3 screen px: the front band, a lighter tint of `palette_accent[to]`;
- `arrival > t`: the old era's pixels.

Run t from 0 to 1 over `2.0 s × t_scale`.

## 4. Method

**Classes.** These are exactly what the tiles paint. `scene.zones_for(year)` supplies the grouped MP zones (v6/v7 caches from `data/derived/landuse_<Y>_grouped.geojson`), with the `ZONE_FIX` overrides applied. Water is `scene.inland_water_for` plus MP water on land. Classes are rasterised in `scene.ground_texture`'s paint order on a 5 m EPSG:3414 grid. Each plan is clipped to its own year's land (`data/coastline/land_<Y>` plus offshore islets, minus any future blueprint shapes), and a capture must be on land in both years. Zoning on sea that was reclaimed between the plans therefore belongs to the land layer, not to zoning. The raw `data/ura_master_plan/MP*.geojson` files are used only for the `from_lu` / `to_lu` labels.

**Filtering** (§4 "false changes"):
1. Only a change of grouped class counts. Land unzoned in either plan (`none`) is skipped, since that is plan coverage, not a capture.
2. Jitter: each transition piece is shrunk by 20 m and dropped if nothing is left, then grown back by 20 m inside itself (a morphological opening). This also removes every part narrower than 40 m.
3. Slivers under 0.5 ha are dropped.
4. Road, drain and waterbody reclassification (a transition from or to `road` or `water`) counts only if it is at least 80 m wide (40 m opening) and at least 5 ha. Depots and big reservoir works survive; road-reserve redraws and canal edges do not.
5. Pieces of the same transition within 30 m of each other (across a road reserve) are merged into one capture. The arrival field flows across the gap.

**Seed.**
- `neighbour`: the parcel's edge within 30 m of old-plan class-B land of at least 0.25 ha. Every B edge that has at least 25 % of the longest one's length is a source, so homes flow in from each adjoining estate.
- `road`: if there is no B neighbour, the road frontage (old or new plan's `road` class, within 15 m). The frontage chosen is the one facing the nearest old-plan B land within about 1.5 km (`why` gives the distance). If there is none, it is the widest road. For transitions to Transport, the neighbour rule is skipped because roads adjoin everything.
- `centroid`: if there is no road frontage either, an interior point near the centroid.
- `edge_px` is the longest stretch of the parcel outline along the seed. `point_px` is its middle.

**Arrival field.** This is a multi-source Dijkstra over the field cells (8 full-res px, about 14 × 22 m on the ground), using a 16-neighbour stencil with true ground-metre edge lengths (pixel space is anisotropic). Noise is applied as a slowness `1 + 0.3·n(X, Y)`, a sum of four plane waves with wavelengths of 250 to 650 m, rather than added to the result. A geodesic distance under positive slowness has no local minima except at the seeds, so the front never strands an island or leaves a hole: 0 local minima in all four pairs. The noise moves the normalised arrival by 3.3 to 3.9 % on average, and by about 9 to 10 % at a typical capture's 95th percentile. It moves more (up to 0.3 to 0.58) only on a few 1 to 2 ha parcels with two seed edges, where the noise decides which edge fills a corner first. The field is normalised to 0..1 over the parcel.

## 5. Counts (before → after filtering)

"Changed" is grouped-class change on land in both years, including unzoned land, roads and water.

| pair | changed ha | of which unzoned | raw pieces (≥ 0.5 ha) | after jitter / width ha | slivers dropped ha | **captures** | **capture ha** | island / district / local | seed n / r / c |
|---|---|---|---|---|---|---|---|---|---|
| 2003→2008 | 5783 | 1327 | 26 236 (821) | 2145 | 86 | **450** | **2060** | 49 / 140 / 261 | 224 / 201 / 25 |
| 2008→2014 | 6038 | 707 | 10 388 (574) | 4069 | 109 | **467** | **3960** | 62 / 152 / 253 | 249 / 202 / 16 |
| 2014→2019 | 4197 | 587 | 9 747 (424) | 2598 | 93 | **324** | **2505** | 47 / 112 / 165 | 136 / 168 / 20 |
| 2019→2025 | 3284 | 473 | 8 324 (390) | 1990 | 49 | **322** | **1941** | 34 / 112 / 176 | 168 / 141 / 13 |

Top transitions (ledger):
- **2003→2008:** Reserve → Industry 543 ha (41), Homes → Reserve 302 ha (37), Homes → Industry 153 ha (5), Reserve → Institutions 92 ha (19), Homes → Institutions 90 ha (44), Institutions → Reserve 88 ha (35).
- **2008→2014:** Reserve → Homes 828 ha (68; Tengah alone is 566 ha), Reserve → Defence 526 ha (1, Changi Bay), Sports → Reserve 314 ha (8), Reserve → Parks 301 ha (26), Reserve → Industry 287 ha (13), Reserve → Farmland 180 ha (17).
- **2014→2019:** Reserve → Homes 355 ha (28; Lentor/Springleaf 104 ha), Farmland → Parks 314 ha (8, Lim Chu Kang), Reserve → Parks 209 ha (26), Parks → Defence 155 ha (1), Sports → Transport 140 ha (1), Reserve → Commercial 116 ha (6, Jurong Lake District).
- **2019→2025:** Reserve → Homes 359 ha (41), Reserve → Industry 286 ha (9), Port → Sports 109 ha (1, Pulau Brani), Utilities → Reserve 98 ha (4), Reserve → Airport 94 ha (2, PLAB override, section 6), Homes → Parks 88 ha (26).

Sanity checks against known changes:
- **Tengah** becomes housing in **MP2014**: Reserve → Homes 566 ha and Reserve → Industry 121 ha (the largest capture of any pair). The front comes in from the existing Bukit Batok and Bukit Panjang estates to the east. MP2019 then refines it: 281 ha of captures in all, mostly Homes → Parks and Homes → Institutions, plus a 46 ha Industry → Transport depot.
- **Greater Southern Waterfront** in **2019→2025**: Port → Homes 37 ha (Keppel) and Port → Sports 109 ha (Pulau Brani). Both are flagged `override` on the *from* side, because the 2019 tiles draw that land as port through the Tanjong Pagar `ZONE_FIX` (MP2019 itself says Reserve Site).
- **Paya Lebar Air Base** never shows as a capture to housing or mixed use. MP2025 zones the whole base RESERVE SITE (not mixed use), and the renderer's `ZONE_FIX` keeps it airport with no end date, so the tiles never change there. See section 6.

## 6. Known issues

- **The PLAB override grows the airport in 2025.** `ZONE_FIX` repaints the *whole MP polygon* that contains the PLAB point. In MP2025 that polygon is one large Reserve Site, which also covers the Paya Lebar industrial estate along the west edge and a reserve strip to the south. The 2025 tiles therefore show the airport taking over about 80 ha of industry and 86 ha of reserve. Those two captures (`zc2019_2025_0004`, `_0006`) match the tiles, so they are kept, but they carry `override` and are historically wrong. The fix belongs in the renderer: limit the PLAB override to the base's 2019 footprint. Once that is done, rerun this script. The other overridden captures are Pulau Brani, Keppel and Kranji (10 in all, `stats.overrides`).
- `from_lu` / `to_lu` come from the raw Master Plan files. Where an override applies, they disagree with `from` / `to` (for example `port` with "Reserve Site"). That disagreement is expected.
- The district names are nearest-centre approximations (section 2).
- The 2003→2008 pair has the most noise left (26 236 raw pieces): MP2003's boundaries are coarser. All the survivors are at least 40 m wide and 0.5 ha.

## 7. QA

`qa/zoning_capture/`:
- `zc_<A>_<B>_island.png`: the old plan's colours, the capture at t = 0.5, and the new plan, stacked; island at 1/16 scale.
- `zc_<A>_<B>_{paya_lebar,tengah,punggol}.png`: the same three frames side by side at 1/3 scale, with parcel outlines (A's accent colour), seed edges (black), flags and labels (`[n]`, `[r]`, `[c]` = seed type).
- `zc_<A>_<B>_largest_sequence.png`: the pair's largest capture at t = 0, 0.2 … 1.
- `field_stats_<A>_<B>.json`: per capture, the local minima (all 0), unreached cells (all 0) and noise deviation.

The QA images draw only from the published JSON and PNG, the way a client would. A separate check sampled every capture's polygon at 2 px with bilinear taps: none hit the 255 sentinel, and every field rect contains a 0 (a seed).
