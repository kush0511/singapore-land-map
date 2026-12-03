# URA Master Plan land-use layers, 2003 → 2025: GIS change analysis

Primary-data analysis run on 2 Dec 2026 by the coordinator (not web research). Script: `scripts/mp_change_analysis.py`. Outputs are in `data/derived/`.

## Source data (downloaded from data.gov.sg, Singapore Open Data Licence)

| Edition | data.gov.sg dataset id | Features | Notes |
|---|---|---|---|
| MP2003 | d_78c9a05019ea8594a657c192bddcd2d6 | ~110k | Master Plan 2003 Land Use |
| MP2008 (amended, Apr 2014) | d_70c30cbe7e5cc1286e7ed9fdea27ce28 | 111,008 | Amendment to MP08 Land Use |
| MP2014 | d_6c3e60b98c170edc47024795330c1353 | — | Master Plan 2014 Land Use |
| MP2019 | d_90d86daa5bfaa371668b84fa5f01424f | — | Master Plan 2019 Land Use layer |
| MP2025 (amended, Nov 2026) | d_7a03324bed531cdff76a16239b0e84e1 | 113,414 | Amendment to Master Plan 2025 Land Use Layer (latest: features updated to May 2026, dataset refreshed 29 Nov 2026). MP2025 was gazetted 1 Dec 2025 (dataset d_a8c3546b26712e35021f3a681d0353ae). |

Other related layers not downloaded: "Amendment to Master Plan 2019 Land Use layer" (Sep 2025), the Land Use Text and Symbol layers, and the URA "no sea" planning boundaries for 1998/2008/2014/2019/2025 (useful as an actual-coastline outline per year).

## Method
- Every edition reprojected to SVY21 (EPSG:3414) and rasterised onto a common 10 m grid.
- URA's ~33 land-use codes mapped to 14 harmonised groups:
  - Residential: Residential, Residential with Commercial at 1st Storey, Residential/Institution, Commercial & Residential.
  - Commercial & mixed-use: Commercial, Hotel, White, Commercial/Institution.
  - Industrial & business: B1, B2, Business Park and their White variants.
  - Port & airport.
  - Defence: Special Use.
  - Institutional: Civic & Community, Educational, Health, Place of Worship.
  - Parks & open space: Park, Open Space, Beach Area.
  - Sports & recreation (includes golf).
  - Agriculture.
  - Cemetery.
  - Transport: Road, MRT, LRT, Transport Facilities.
  - Utility.
  - Waterbody.
  - Reserve site.
- Each consecutive pair of editions (and 2003 → 2025 overall) was cross-tabulated cell by cell into transition matrices in hectares. Contiguous changed patches of 1 ha or more were turned into polygons with from-group, to-group, change type and area attributes.

## Caveats (important for interpretation)
1. **These are plans, not ground truth.** The Master Plan zones intended land use 10–15 years out, so a change shows a change in intention: land can be zoned residential long before it is built on. The "zoned footprint" also includes reclamation that is planned but not finished. For example, the MP2025 footprint is 79,689 ha, whereas SLA's actual land area in Dec 2025 was 74,430 ha. The difference is mostly sea-area waterbodies, plus planned reclamation and offshore zones.
2. **Some change is cartographic, not real.** The largest 2003 → 2008 flow, 1,188 ha from Residential to Transport, mostly reflects URA starting to map road reserves as separate polygons instead of including them in adjacent parcels. Treat Residential/Industrial → Transport flows with caution, especially for 2003 → 2008.
3. **"Reserve site" means the use is undetermined.** Rezoning land to Reserve signals that the government is holding it for future decision. Examples are Paya Lebar Air Base and newly reclaimed land.
4. The 10 m rasterisation introduces ±1 cell error at edges. Areas agree with the summed source polygon areas to within about 0.1%.

## Harmonised area by edition (ha) — `data/derived/area_by_group.csv`

| Group | 2003 | 2008 | 2014 | 2019 | 2025 | Change 2003 → 2025 |
|---|---|---|---|---|---|---|
| Residential | 14,934 | 13,268 | 13,805 | 13,674 | 14,049 | −885 (mostly road carve-out) |
| Commercial & mixed-use | 739 | 851 | 889 | 1,040 | 998 | +259 |
| Industrial & business | 12,391 | 13,015 | 12,064 | 12,185 | 12,411 | +19 |
| Port & airport | 3,555 | 3,554 | 4,373 | 4,357 | 4,392 | +837 |
| Defence (Special Use) | 3,744 | 3,750 | 4,283 | 4,697 | 4,000 | +256 (peaked in 2019; PLAB rezoned in 2025) |
| Institutional | 2,875 | 2,869 | 2,895 | 2,832 | 2,845 | −30 |
| Parks & open space | 11,888 | 11,988 | 12,354 | 13,072 | 13,271 | **+1,383** |
| Sports & recreation (incl. golf) | 2,445 | 2,367 | 1,963 | 1,738 | 1,722 | **−723 (−30%)** |
| Agriculture | 891 | 817 | 979 | 605 | 653 | −238 (−27%) |
| Cemetery | 453 | 453 | 443 | 360 | 354 | −99 (−22%; Choa Chu Kang for Tengah AB) |
| Transport | 5,839 | 7,499 | 8,144 | 8,844 | 9,138 | +3,299 (part cartographic) |
| Utility | 1,430 | 1,370 | 1,487 | 1,433 | 1,269 | −161 (DTSS frees old WRP land) |
| Waterbody | 4,135 | 4,327 | 4,272 | 4,307 | 4,311 | +176 |
| Reserve site | 12,082 | 11,535 | 10,244 | 9,338 | 10,277 | −1,805 then +939 in 2025 |
| **Total zoned footprint** | **77,401** | **77,663** | **78,195** | **78,481** | **79,689** | **+2,288** |

## Biggest transitions

**2019 → 2025 (top flows):**
- 958 ha: sea → Reserve, in one patch centred near 1.345N 104.039E. This is the reclaimed Changi Bay / south-of-Changi-East area, newly zoned.
- **688 ha: Defence → Reserve, in one patch centred near 1.358N 103.911E. This is Paya Lebar Air Base, rezoned from Special Use to Reserve Site in MP2025.** It is the clearest single planning signal in the data.
- 418 ha: Reserve → Residential. This includes about 82 ha near 1.413N 103.845E (Yishun/Sembawang area) and about 37 ha at 1.268N 103.830E (Greater Southern Waterfront / Keppel).
- 305 ha: Reserve → Industrial. This includes about 92 ha near 1.406N 103.879E (Seletar/Defu area) and about 43 ha near Tuas.
- 196 ha: sea → Industrial. About 189 ha is at 1.370N 104.019E (Changi East Industrial Zone).
- 119 ha: Sports/golf → Residential. About 114 ha is at 1.4224N 103.7648E, the **Kranji racecourse**.
- 80 ha: Utility → Reserve at 1.432N 103.732E. This is near the Kranji Water Reclamation Plant area; the exact site needs checking.
- 135 ha: Residential → Parks & open space. 110 ha goes from Reserve → Sports at 1.259N 103.833E (Sentosa).

**2003 → 2025 (largest single patches):**
- 1,005 ha: sea → Reserve, Changi Bay / Changi East (1.345N 104.035E).
- 686 ha: Defence → Reserve, Paya Lebar Air Base.
- 573 ha: Reserve → Defence at 1.339N 104.015E, the military part of Changi East.
- 361 + 291 + 277 + 134 ha: Industrial/sea → Port & airport around 1.22–1.25N 103.62–103.65E. This is **Tuas Port** (Phases 1–2).
- 345 ha: Industrial → Reserve at 1.218N 103.623E (Tuas South).
- 147 ha: Parks/open space → Defence at 1.402N 103.697E, the **Tengah Air Base expansion**.
- 141 ha: Sports/golf → Transport at 1.337N 103.654E. This is the **Raffles Country Club** site, used for the Tuas West MRT depot (and once for the cancelled HSR).
- 130 ha: Port → Reserve at 1.267N 103.847E, the **Tanjong Pagar / Keppel terminals** (Greater Southern Waterfront).

## Change volume per plan cycle (patches ≥ 1 ha)

| Cycle | Patches | Area |
|---|---|---|
| 2003 → 2008 | 878 | 4,657 ha |
| 2008 → 2014 | 678 | 6,749 ha |
| 2014 → 2019 | 462 | 3,424 ha |
| 2019 → 2025 | 425 | 4,249 ha |
| 2003 → 2025, net | 2,048 | 16,066 ha (about 20% of the zoned footprint) |

## Output files (all WGS84 GeoJSON unless CSV)
- `data/derived/area_by_lu_desc.csv`: raw URA category hectares per edition.
- `data/derived/area_by_group.csv`: harmonised group hectares per edition.
- `data/derived/transition_{a}_{b}.csv`: from × to matrices for 2003→2008, 2008→2014, 2014→2019, 2019→2025 and 2003→2025.
- `data/derived/change_{a}_{b}.geojson`: changed patches ≥ 1 ha, with `from_group`, `to_group`, `change_type` (use changed / new zoned land / dropped from plan) and `area_ha`.
- `data/derived/landuse_{year}_grouped.geojson`: dissolved 20 m display layer for each edition, 3–6 MB each.
- `data/derived/footprint_{year}.geojson`: outline of all zoned land for each edition.
- `data/ura_master_plan/*.geojson`: the raw source layers, 130–190 MB each.
