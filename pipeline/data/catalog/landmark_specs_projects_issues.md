# Project specs: issues, corrections and omissions

Research date 2 December 2026. Companion to `landmark_specs_projects.jsonl` (one 3D-modelling spec per `kind=project` row of `items.csv`) and `landmark_specs_projects_missing.jsonl` (specs for projects the catalogue lacks). Nothing in `items.csv` was edited; apply the corrections below when the catalogue is next rebuilt.

## Summary

- **Specs written:** 144 of 144 catalogue projects, each with a verified status, site anchor, outline where one exists, massing parts and sources.
- **Verified status:** under_construction 65, planned 31, completed 21, announced 20, study 6, on_hold 1.
- **Confidence:** low 69, medium 68, high 7. Most low ratings are for items with no published design, where massing is a neutral estimate marked "est.".
- **Status or year changed:** 58 items (section 1).
- **Coordinates more than 75 m off:** 105 items (section 2). 48 are more than 500 m off.
- **Missing projects:** 49 records (section 4). One of them, `golden_mile_redevelopment`, duplicates the landmark row `golden_mile_complex` and is kept only as that row's future-massing spec.
- **Method:** nine zone researchers worked from architect, agency and press pages, plus OSM (Overpass/Nominatim through a shared rate limiter, at most one request per 1.2 s), Overture buildings and URA MP2025 parcels. The shared web-search budget ran out in the last third of the run, so the later records in each zone, and most missing-project records, rely on fetches of known URLs and on local OSM/MP2025 data. Their `confidence_notes` say so.

Field conventions in the JSONL: metres; bearings clockwise from true north; part offsets are [east, north] metres from `site.lon/lat`; "est." marks an estimate and states the method. `site.delta_from_catalog_m` and `delta_flag` (>75 m) are computed against `items.csv`.

## 1. Status and year corrections

`completed_recently` in items.csv is treated as `completed`. Year = `year_from` in items.csv vs `completion_year` in the spec (blank = none published).

| id | status (catalogue → verified) | year (catalogue → verified) | note |
|---|---|---|---|
| `pearls_hill_housing` | planned | 2035 → **–** | Catalogue year_from 2035 is a decade-convention placeholder; no official completion year exists. Status 'planned' confirmed (sited, not launched). Announcement year: URA pr23-40 (2023); BTO announced 4 Mar 2026. |
| `mount_pleasant_housing` | under_construction | 2035 → **2030** | Estate enlarged from 5,000 to ~6,000 flats in 4 BTO projects on 33 ha (HDB 2 Sep 2025). Catalogue year_from 2035 is a decade placeholder; first phase ~2030. Status under_construction plausible (BTO launched Oct 2025; OSM marks the Crest site as construction). |
| `scis_suss_rochor_campus` | announced → **planned** | – → **2035** | Catalogue 'announced' with no year -> planned (sited, consultancy tender called); completion mid-2030s (MOE Mar 2025), coded 2035. |
| `shaw_tower_redevelopment` | completed | 2025 → **2026** | Catalogue says TOP in 2025; TOP was actually announced 6 Jul 2026 (EdgeProp 6 Jul 2026). Year 2025 -> 2026. Status completed is correct. |
| `marina_centre_bay_east_bridge` | planned → **under_construction** | 2029 | planned -> under_construction (construction start reported for Q1 2026; not confirmed on site in OSM snapshot). Year 2029 unchanged. |
| `bay_east_garden_expansion` | planned → **under_construction** | – → **2027** | planned -> under_construction (works since Oct 2023; OSM tags the garden landuse=construction); year blank -> 2027 (reported, ambiguous). |
| `marina_south_housing` | planned → **under_construction** | 2030 → **2028** | planned -> under_construction (One Marina Gardens is building, OSM way/1287179109 opening_date 2028); first completion 2028 vs catalogue 2030. District build-out continues into the 2030s. |
| `kallang_new_indoor_arena` | planned → **announced** | – | planned -> announced (no committed plot, design team or programme published; Arup did feasibility only). |
| `the_kallang_precinct_refresh` | under_construction | 2026 → **2028** | Year 2026 -> 2028 for the main visible works (Kallang Wave Mall AEI through 2028). |
| `nicoll_tanjong_rhu_housing` | announced → **study** | – | announced -> study (detailed planning still being studied per DMP2025 coverage). |
| `changi_wrp_phase3_newater3` | under_construction | 2026 → **2028** | Year 2026 -> 2028 for NEWater Factory 3 (Toray order, Sep 2026); Phase 3 WRP expansion is mid-2030s (PUB Jun 2024). Catalogue point is ~1.6 km N of the actual plant: moved to the URA MP2025 UTILITY parcel at Changi East Close. |
| `tel_extension_changi_t5` | planned → **under_construction** | 2035 | Status planned -> under_construction (T316 tunnels and Tanah Merah platform works are physical works in progress/complete; T318 tendered Jan 2026). Year unchanged (mid-2030s). |
| `tekong_undersea_tunnels` | announced → **study** | – | Status announced -> study (only feasibility/engineering studies exist). |
| `bayshore_sails_oasis_bto` | announced → **planned** | 2030 | Status announced -> planned (sales launched, OSM shows sites under construction/cleared; construction start not confirmed in text). Year 2030 confirmed by waiting times. |
| `tuas_port_phase2_finger3` | under_construction | 2027 → **2028** | Catalogue year 2027 was the reclamation target; reclamation of the Northern Berths actually completed Nov 2026, Southern Berths still in progress (PMN 43/2026 works area valid to 25 Sep 2026, extensions likely). Suggest year 2028 for first operations, with Ph… |
| `jurong_island_low_carbon_dc_park` | planned → **announced** | – | Catalogue 'planned' -> 'announced': land set aside, but no site plan, tender or award published; exact plot not disclosed. |
| `dtss_phase2` | under_construction | 2026 → **2027** | Year 2026 -> 2027: commissioning of Tuas WRP (the system's terminus) slipped to phased commissioning from 2027 (COS 2026). Status unchanged. |
| `new_western_island` | announced | 2055 → **–** | Unchanged (announced). Catalogue year 2055 is a convention, not a published date; suggest null/2050s+. |
| `woodlands_health_campus` | completed | 2023 → **2024** | Catalogue 'completed_recently' 2023 -> completed; year_from 2023 is fine for first opening, full opening 2024. Renamed Woodlands Hospital on 2 Jan 2026 (Wikipedia). |
| `lentor_hills_estate` | under_construction | 2025 → **2030** | Catalogue year 2025 = first TOP; estate build-out runs to ~2030. 8th GLS site (Lentor Central, ~560-580 units) awarded 6 Mar 2026 to GuocoLand/Intrepid/TID (URA pr26-15). |
| `woodlands_north_coast_housing` | under_construction | 2028 → **2029** | Catalogue 2028 is optimistic: first BTO completions est. 2029-2030 (Feb/Jul 2025 launches; exact HDB completion dates not verified - web search budget exhausted). |
| `sungei_kadut_eco_district` | under_construction | 2035 → **2050** | Catalogue year_from 2035 is a mid-programme convention; programme end ~2050. |
| `kranji_wrp_redevelopment` | planned | 2034 → **2035** | Year 2034 -> 2035 (PUB press release: 'operational by 2035'). Site is NOT 'unconfirmed': PUB describes it as north of the existing plant near Kranji MRT. |
| `sembawang_north_housing` | under_construction | 2025 → **2029** | Catalogue year 2025 = first launch; first homes est. ~2029-2030 (OSM tag says 2028 for Deck, unverified). |
| `punggol_digital_district` | completed | 2024 → **2025** | Catalogue 'completed_recently' 2024 kept as completed for Phase 1; district not fully built out (remaining business-park plots + Tower 98 hotel 1H 2027). |
| `sit_punggol_campus` | completed | 2024 → **2025** | Phase 1 opened for AY2024; move completed May 2025; officially opened by PM Wong 16 Sep 2025 |
| `paya_lebar_air_base_new_town` | planned | 2045 → **–** | Catalogue year_from 2045 was a decade convention; no official completion year. Status 'planned' kept (committed relocation, MP2025 regional plan) though no masterplan design exists. |
| `sungei_loyang_new_homes` | announced → **study** | – | Catalogue 'announced' -> 'study' (URA: 'plans are still being studied', environmental study under way). |
| `seletar_line_study` | announced → **study** | – | Catalogue 'announced' -> 'study' (only engineering/feasibility studies). |
| `super_nintendo_world_uss` | announced → **under_construction** | – → **2030** | announced -> under_construction (Genting AR2025 'progressing well'; construction start Feb 2025 per Wikipedia sources). Year blank -> 2030 (press, aligned with RWS 2.0 completion; not an official date). |
| `harbourfront_centre_redevelopment` | planned → **under_construction** | 2031 | planned -> under_construction (centre closed 27 Jul 2026 for redevelopment; demolition date not published, so strictly 'site cleared/closing works'). Year 2031 unchanged. |
| `nuh_kent_ridge_redevelopment` | under_construction | 2033 → **2038** | year_from 2033 is the first milestone; full completion 2038 (MOH). Status kept under_construction (MOH says works started 2025; enabling works/relocations e.g. orthopaedic centres moved to Medical Centre L18-19). No design or architect published as of Dec 202… |
| `greater_sentosa_master_plan` | announced | 2035 → **–** | Designers now known: Grant Associates (masterplanner/landscape) leading WilkinsonEyre, Arup, WOHA, Atelier Ten (catalogue said none named). Brani is 120 ha and MP2025 already rezones the 84 ha Brani Terminal parcel to SPORTS & RECREATION. Catalogue year 2035 … |
| `brani_west_attractions` | announced | 2035 → **–** | Coordinate corrected: catalogue point (103.83,1.2645) lies in the Keppel Harbour channel north of Brani; moved onto the western half of the Brani Terminal. Year: none published (catalogue 2035 is a decade convention; TTG says beyond 2030). |
| `imbiah_canopy` | announced | 2035 → **2030** | Year 2035 -> 2030 (TTG phasing; unofficial). Anchor moved to the Mount Imbiah summit (OSM peak node) since the canopy is 'atop Mount Imbiah'; the Lookout Walk runs from Sensoryscape (103.8187,1.2531) to Imbiah Lookout (~103.8168,1.2550). |
| `sentosa_sensorium` | announced | 2035 → **–** | Location resolved: Siloso Beach (e-architect/Grant Associates), not Palawan; catalogue point (103.822,1.2485) is on Palawan Beach - moved ~1.3 km NW. Year 2035 is a convention; none published. |
| `sentosa_beaches_islet_hopping` | announced | 2035 → **2030** | year 2035 -> 2030 for first works (TTG); beaches upgraded progressively after. Islet boardwalk still 'under study' per SDC. |
| `sentosa_island_heart_people_mover` | announced | 2035 → **–** | Kept announced; year 2035 is a convention (none published). New facts: Island Heart is on new reclaimed land; people mover described as a surface tram (TTG) - mode not confirmed by SDC. |
| `berlayar_estate_keppel_club` | under_construction | 2030 → **2031** | Year 2030 -> 2031 (est. first BTO completion; HDB completion dates for Berlayar Residences not found). Added Berlayar Rise (Jun 2026). Anchor moved ~450 m W to the centre of the OSM construction cluster. |
| `mount_faber_node` | planned → **announced** | – | planned -> announced (no committed project, design or tender found; funicular remains a concept study). |
| `pasir_panjang_power_district` | planned → **announced** | – | planned -> announced (only an ideas competition; no committed scheme or tender). Coordinate corrected ~720 m: catalogue point is north of Pasir Panjang Rd; the power-station site is the coastal URA MP2025 RESERVE SITE west of Labrador Nature Reserve. |
| `rail_corridor` | under_construction | 2011 → **2027** | unchanged (under_construction). year_from 2011 = opening of the corridor to walkers; works ongoing 2026; completion 2027 is est. (not published). |
| `city_terminals_waterfront` | planned | 2045 → **–** | unchanged (planned; year 2045 is a decade convention, none published). MP2025 shows the terminals as a 138 ha RESERVE SITE and Keppel Distripark/west Keppel Terminal already as a 37 ha RESIDENTIAL (SDP) parcel. |
| `jurong_gateway_hub_ith` | under_construction | 2027 → **2028** | Year 2027 -> 2028 (URA JLD guide Jul 2026; NLB/URA library relocation 2028). |
| `new_science_centre` | under_construction | 2027 → **2028** | Year 2027 -> 2028: URA's July 2026 JLD guide says completion 'by around 2028' (SCB still says end-2027; treat as late 2027/2028). Status and year unchanged. COORDINATE CORRECTED: catalogue point (103.7342, 1.3396) is 440 m SE (bearing 312 deg from catalogue t… |
| `jld_integrated_tourism_development` | announced → **on_hold** | – | Status announced -> on_hold (failed RFP, site parked and marketed by STB; no relaunch). COORDINATE CORRECTED by ~410 m: real site is the URA MP2025 WHITE parcel (6.67 ha) at the Boon Lay Way / Jurong Town Hall Road junction directly SE of the new Science Cent… |
| `jurong_lake_district` | under_construction | 2040 → **–** | Catalogue year_from 2040 (parsed from '2040-2050') has no official basis; URA now says 20-30 years and beyond (i.e. ~2045-2055). Jobs/homes figures (100,000 / 20,000) and 410 ha now confirmed on URA pages. The 6.5 ha master developer tender (2024, not awarded… |
| `tengah_forest_town` | under_construction | 2023 → **–** | Status unchanged. Catalogue year_from 2023 is first completion; full build-out ~late 2030s/2040 (URA Annex B Jul 2026: 10-15 years). |
| `tengah_parc_point` | completed | 2026 → **2025** | completed_recently/2026 -> completed, building TOP 2025 (opened to public 1Q 2026). |
| `tengah_brickland_district` | under_construction | 2025 → **–** | Status unchanged. COORDINATE CORRECTED by ~1.4 km: catalogue point (103.744, 1.358) is on West Plains/West Glades @ Bukit Batok (Bukit Batok West, not Tengah). Brickland district lies on Tengah's NE edge along Tengah Boulevard / Brickland Crescent, centred ~1… |
| `jrl_js2a_tengah_infill` | planned → **under_construction** | 2035 | Status planned -> under_construction (LTA: civil construction of the station structure underway; shell built as part of JRL viaduct works). Year 2035 kept as 'mid-2030s'. |
| `tengah_line_study` | announced → **study** | – | Status announced -> study (engineering studies starting 2026). |
| `former_jurong_bird_park_jurong_hill` | planned → **announced** | – | Catalogue 'planned' -> 'announced': only an ideas competition exists; MP2025 still zones the former Bird Park as RESERVE SITE (32.7 ha); no master plan, tender or design as of Dec 2026 (no 2026 JTC/URA announcement found). |
| `pandan_reservoir_floating_solar` | under_construction → **planned** | 2028 | Catalogue 'under_construction' -> 'planned': contract awarded but no evidence of on-water installation as of Dec 2026 (GEM lists it pre-construction). Year 2028 kept (PUB); could slip toward 2030. |
| `dover_forest_ulu_pandan_bto` | under_construction | – → **2029** | Catalogue had no year -> 2029 (HDB est. completion via BTOHQ/99.co). Catalogue point lies in Dover Forest WEST (retained nature park), ~1 km W of the BTO sites. |
| `bukit_timah_turf_city` | planned → **under_construction** | 2045 → **2050** | Catalogue 'planned' 2045 -> 'under_construction' (first private plots under construction: OSM shows Dunearn House and second Dunearn Rd site as landuse=construction) with full build-out ~2050 (midpoint of 20-30 years from 2024). Site area 176 ha (URA). |
| `clementi_nature_corridor` | under_construction | – → **2027** | Catalogue had no year -> est. 2027 for the trail network (Old Jurong Line trail opens progressively from end-2026; Clementi Nature Trail end-2025 target apparently slipped into 2026). |
| `jrl_west_coast_extension` | announced → **study** | 2038 | Catalogue 'announced' -> 'study' (only engineering studies). Year 2038 is a placeholder for 'late 2030s' (unofficial). |

## 2. Coordinates more than 75 m from the catalogue point

Use `site.lon/lat` from the spec. Sorted by distance.

| id | delta m | new lon, lat | basis |
|---|---|---|---|
| `dtss_phase2` | 5189 | 103.646350, 1.283500 | Anchor = Tuas Water Reclamation Plant, the only large visible DTSS2 element (OSM way/1004232926 landuse=construction 'Tuas Water Reclamation Plant', 52.6 ha centroid). Tunnels are 35-55 m underground… |
| `changi_air_base_east_new_runway` | 4200 | 104.019596, 1.332023 | OSM way/1316461447 (aeroway=runway, construction:aeroway=runway, ref 03/21, length=3660, width=60) midpoint |
| `tel_extension_changi_t5` | 3879 | 103.992780, 1.324440 | Changi Terminal 5 MRT station (TE32/CR1) coordinate from Wikipedia (01 19 28 N, 103 59 34 E), under the T5 ground transportation centre at the south end of the T5 midfield |
| `tuas_port_phase2_finger3` | 2644 | 103.633720, 1.233680 | Centroid of Finger 3 = the middle finger of the URA MP2025 'PORT / AIRPORT' parcel (1,090 ha) clipped to lat 1.2292-1.2386; matches MPA Port Marine Notice 43/2026 'Works at Tuas Terminal Phase 2' wor… |
| `changi_3rs` | 2458 | 104.006977, 1.339285 | OSM way/628361086 (aeroway=runway, ref 02R/20L, length=4000, width=60) midpoint |
| `pacificlight_h2_plant` | 2438 | 103.673600, 1.250000 | est.: EIA summary says 'reclaimed land at a greenfield site, located at Meranti Road, Jurong Island', surrounded by industries, vacant land and a dormitory, in the low-carbon energy zone on the 'empt… |
| `changi_east_industrial_zone` | 2307 | 104.005998, 1.358769 | est.: centroid of OSM way/1569853327 (landuse=construction, 187 ha), the only large unassigned Changi East land parcel in the R2-R3 midfield north of the T5 satellite (T5C) and the Runway 3 north thr… |
| `changi_t5` | 2258 | 103.995380, 1.332024 | OSM way/683354842 (aeroway=terminal, building=construction, note=Phase 1) centroid; consistent with Changi Terminal 5 MRT station at 1.32444, 103.99278 (Wikipedia) sitting on the same N-S axis ~300 m… |
| `sembcorp_jurong_island_ccgt` | 2188 | 103.671400, 1.263600 | URA MP2025 BUSINESS 2 parcel (11.2 ha, GPR 1.0) centroid at Banyan; OSM way/1052009279 (landuse=greenfield, 9.58 ha, stale) occupies it; Global Energy Monitor lists the plant at 1.26209, 103.66986 (S… |
| `north_south_corridor` | 2174 | 103.832500, 1.394500 | Anchor = at-grade transition at Lentor Ave/SLE (OSM way/139889913, 373 m, 103.832-103.835, 1.3937-1.3954), the only point where the expressway is visible at ground level and where viaduct meets tunne… |
| `tekong_undersea_tunnels` | 2132 | 104.020000, 1.383000 | est.: midpoint of the shortest Changi (Changi Point / north Changi East coast ~104.010,1.376) to Tekong SW shore (~104.030,1.390) sea crossing; no alignment published |
| `ytl_powerseraya_h2_ccgt` | 2123 | 103.727550, 1.279460 | Centroid of OSM way/367588034 'Pulau Seraya Power Station' (landuse=industrial, 45.7 ha) via Nominatim; inside URA MP2025 UTILITY parcel (89.2 ha, incl. the station's oil tank farm to the SW). The ne… |
| `jurong_island_low_carbon_dc_park` | 2051 | 103.664000, 1.250800 | est. (no plot published): centroid of the largest vacant URA MP2025 BUSINESS 2 parcel in Jurong Island's south-west (156.3 ha, 4,670 x 1,013 m, bearing 150; Overture building coverage 0.3%), consiste… |
| `tengah_air_base_expansion` | 1873 | 103.696464, 1.398834 | OSM way/1258945207 landuse=construction 'Tengah Air Base Expansion' centroid (225 ha); second OSM part way/1258945215 (46 ha) at 103.693017, 1.379042 |
| `kranji_wrp_redevelopment` | 1693 | 103.760000, 1.430000 | est.: ~250 m N of the centroid of the URA MP2025 UTILITY parcel (27.15 ha, centroid 103.75882,1.427784) that contains the existing Kranji WRP buildings (Overture industrial blocks 103.757-103.761, 1.… |
| `changi_wrp_phase3_newater3` | 1603 | 104.004402, 1.316914 | URA MP2025 UTILITY parcel centroid (61.7 ha) at Changi East Close; grid of ~40 x 39 m tanks in Overture confirms the existing plant |
| `bukit_batok_hillside_nature_park` | 1487 | 103.745308, 1.359215 | OSM way/123096145 leisure=park 'Bukit Batok Hillside Park' centroid (9.35 ha, matches NParks 9 ha) |
| `woodlands_north_coast_housing` | 1451 | 103.782200, 1.448500 | Centre of the three MP2025 RESIDENTIAL parcels (GPR 4.3 Verge 103.7808,1.4498; GPR 4.3 Grove 103.7816,1.4477; GPR 4.2 103.7838,1.4496) west of Woodlands North station. |
| `tekong_south_civilian` | 1447 | 104.058000, 1.385000 | est.: north part of the URA MP2025 RESERVE SITE parcel south of Tekong (2,746 ha, centroid 104.0577,1.3811, bbox 104.015-104.088 E, 1.3375-1.4075 N), directly south of the existing Tekong SAF land (S… |
| `tengah_brickland_district` | 1328 | 103.744500, 1.370000 | est. centre of Brickland Weave (OSM way/1211992707, 6.93 ha, centroid 103.743481, 1.370955) and the proposed residential parcels SE of it (OSM way/1334556847 5.52 ha at 103.745145, 1.368272; way/1334… |
| `sentosa_sensorium` | 1293 | 103.812390, 1.255076 | OSM way/42067604 natural=beach 'Siloso Beach' centroid; exact plot not published |
| `jrl_west_coast_extension` | 1125 | 103.751500, 1.315500 | midpoint between OSM JE7 Pandan Reservoir node 5629903715 and CR18 West Coast stop node 14248002401 |
| `tengah_town_centre` | 1061 | 103.731948, 1.366095 | URA MP2025 COMMERCIAL & RESIDENTIAL GPR 3.2 parcel centroid (10.96 ha); second C&R GPR 3.2 parcel (4.89 ha) at 103.728934, 1.366374 W of the station; Tengah JS3 station box under construction OSM way… |
| `tengah_general_community_hospital` | 1057 | 103.726346, 1.360182 | URA MP2025 HEALTH & MEDICAL CARE (GPR EVA) parcel centroid, 6.87 ha; overlaps OSM landuse=construction way/766369215 (9.94 ha). Identification as the hospital site is inferred (only large health parc… |
| `dover_forest_ulu_pandan_bto` | 1033 | 103.781000, 1.311200 | area-weighted centroid of OSM construction ways 380518631 (Ulu Pandan Vista), 1114952786 (Ulu Pandan Banks), 1184451061 (Ulu Pandan Glades) |
| `tengah_line_study` | 1020 | 103.730092, 1.366225 | placeholder: Tengah JS3 station (OSM node 5629904473), the likely Tengah-side node; alignment unpublished |
| `nicoll_tanjong_rhu_housing` | 952 | 103.862500, 1.297500 | est.: centre of the Nicoll Highway/Marina Centre-north land between The Gateway/Concourse and Kallang Basin (MP2025 RESERVE SITE parcels 5.6 ha at 103.863351,1.29672 and 4.99 ha at 103.86218,1.298774… |
| `city_terminals_waterfront` | 885 | 103.843700, 1.268000 | URA MP2025 RESERVE SITE parcel centroid (138.27 ha) covering Tanjong Pagar and Keppel terminals |
| `tuas_port_phase3_4` | 883 | 103.637800, 1.219100 | Centroid of the southern strip of the URA MP2025 PORT / AIRPORT parcel (lat 1.2166-1.2216), the only port-zoned land south of Phase 2's Finger 3 that lies outside MPA's Phase 2 works polygon (PMN 43/… |
| `pasir_panjang_power_district` | 791 | 103.797363, 1.269695 | URA MP2025 RESERVE SITE parcel centroid (25.9 ha) on the coast between Pasir Panjang Rd and the sea, immediately W of Labrador Nature Reserve (park parcels at 103.8007,1.2692 and 103.8025,1.2666) |
| `new_western_island` | 785 | 103.750200, 1.210200 | Centroid of the convex hull of the existing OSM land polygons of Pulau Sudong, Semakau (incl. landfill), Bukom, Bukom Kechil group, Hantu, Jong and Sebarok (local OSM land data). Catalogue point is ~… |
| `downtown_south_resort` | 776 | 103.837500, 1.260500 | est.: eastern half of OSM Brani Terminal way/428878457; exact plot not published (catalogue's 'eastern shore' is an assumption from 2019 reports) |
| `tengah_forest_town` | 743 | 103.733000, 1.362000 | est. centre of the town between Plantation (S, ~1.350), Garden (W, ~103.725), Park (centre-E), Brickland (NE, ~103.744,1.370) and Forest Hill (N, ~1.372) from OSM construction/residential polygons an… |
| `keppel_sakra_cogen` | 742 | 103.691500, 1.263500 | est. from Keppel EIA summary (Sep 2023) site description: on Sakra Avenue, with Mitsui Phenols to the east, ExxonMobil chemical plant and Jurong Island Highway to the north, and Banyan Basin as the s… |
| `bay_east_garden_expansion` | 741 | 103.870820, 1.287737 | URA MP2025 PARK parcel (EVA) centroid: the Bay East Garden strip along Marina Channel |
| `crl_punggol_extension` | 703 | 103.916111, 1.396259 | OSM construction way/1207715736 at Riviera (CRL station works next to LRT Riviera, P103 site office) - representative mid-route point |
| `loyang_viaduct_changi_northern_corridor` | 691 | 103.970000, 1.371300 | est. midpoint of the viaduct along Loyang Avenue between OSM construction strips way/1246238430 (TPE end) and way/1246236247 (Loyang Way end); way/1149024801 (714 x 86 m, bearing 46) is the central w… |
| `long_island_east_coast` | 678 | 103.929170, 1.298220 | est.: centre of the middle island of the recommended 3-island outline (generated 300-1020 m seaward of the OSM coastline of East Coast Park between Marina East and Tanah Merah) |
| `kranji_nature_corridor` | 646 | 103.768000, 1.420000 | est. mid-point of a corridor between Mandai mangroves (103.763,1.443) and Central Catchment at Mandai (103.775,1.400), passing east of the former Kranji racecourse. |
| `singapore_sports_school_kallang` | 637 | 103.878659, 1.306119 | est.: URA MP2025 SPORTS & RECREATION parcel (11.19 ha) along Stadium Boulevard N of the Football Hub, containing the Kallang Squash Centre (bus stop 'Kallang Squash Centre' at 103.87977,1.30517); one… |
| `jrl_js2a_tengah_infill` | 631 | 103.735000, 1.372700 | est.: on the JRL viaduct midway between Choa Chu Kang West JS2 (OSM node 5629904494, 103.74, 1.379215) and Tengah JS3 (OSM node 5629904473, 103.730092, 1.366225), in Tengah's Forest Hill district nea… |
| `bayshore_vista_palms_bto` | 595 | 103.945810, 1.314108 | midpoint of OSM ways 1292602139 (Bayshore Vista) and 1292410637 (Bayshore Palms) construction polygons |
| `jld_town_hall_link_white_site` | 572 | 103.739756, 1.329993 | URA MP2025 (amended 2026) WHITE parcel GPR 5.0 centroid; area 37,229 m2 matches GLS 37,227.7 m2 and GFA 186,139 m2 = GPR 5.0 |
| `toa_payoh_integrated_development` | 564 | 103.850500, 1.330400 | est. combined centroid of OSM way/736926088 'Toa Payoh Integrated Development (U/C)' (7.29 ha) and OSM way/106840181 Toa Payoh Town Park (U/C, ~3.4 ha) |
| `tampines_north_ith_parktown` | 544 | 103.937785, 1.366883 | URA MP2025 COMMERCIAL & RESIDENTIAL parcel (GPR 2.5, 5.07 ha = published site area 50,679.7 m2) centroid |
| `brani_west_attractions` | 525 | 103.828500, 1.260000 | est.: western half of OSM Brani Terminal landuse way/428878457 (83.6 ha, bbox 103.8242-103.8425 E, 1.2561-1.2638 N); URA MP2025 zones the terminal SPORTS & RECREATION (84.3 ha parcel) |
| `mount_pleasant_housing` | 513 | 103.836015, 1.329028 | OSM way/140743430 'Old Police Academy' landuse=brownfield centroid (25.15 ha) |
| `berlayar_estate_keppel_club` | 504 | 103.810500, 1.268500 | centre of OSM construction cluster (Berlayar Residences way/1423013741, Berlayar Rise way/1423013740, GLS way/1423013744, others) within the former Keppel Club golf course |
| `circle_line_stage6` | 500 | 103.836760, 1.273090 | OSM way/1008913157 (railway=station 'Cantonment') centroid = mid-point of the 4 km extension |
| `woodlands_regional_centre` | 495 | 103.786000, 1.442000 | est. centre between Woodlands Central (Woodlands MRT/Causeway Point 103.786,1.436) and Woodlands North station (103.786,1.448). |
| `seletar_line_study` | 495 | 103.878000, 1.384000 | est. midpoint between Sengkang West (~103.880,1.396) and Serangoon North CRL station area (103.8747,1.3706); no alignment published |
| `maju_forest_sunset_way` | 483 | 103.771253, 1.326380 | OSM way/111818158 'Maju Forest' landuse=forest centroid (21.7 ha); MP2025 RESIDENTIAL (SDP) parcel 17.6 ha centroid 103.770946,1.326539 coincides |
| `woodlands_checkpoint_extension` | 469 | 103.770000, 1.441900 | OSM way/233963061 'Woodlands Checkpoint Extension' (landuse=construction, 1 Woodlands Centre Road = Old Woodlands Town Centre) centroid 103.769978,1.441408, and URA MP2025 CIVIC & COMMUNITY INSTITUTI… |
| `woodlands_gateway` | 459 | 103.788500, 1.447800 | Centre of URA MP2025 BUSINESS 2-WHITE parcels east of the RTS/TEL Woodlands North station (7.1 ha GPR 1.0 parcel centroid 103.788182,1.447733 = likely transport-hub site next to the stations; 10.26 h… |
| `pasir_ris_neighbourhood_3` | 447 | 103.963666, 1.377191 | est.: centroid of the vacant URA MP2025 RESIDENTIAL (GPR 2.1) parcel near the catalogue point (only 12 tiny structures inside per Overture, i.e. undeveloped/forested); exact HDB study-area boundary n… |
| `new_science_centre` | 440 | 103.731239, 1.342238 | OSM way/973019769 landuse=construction centroid (check_date 2026-11-10); identical to URA MP2025 CIVIC & COMMUNITY INSTITUTION parcel (7.38 ha) |
| `super_nintendo_world_uss` | 421 | 103.822900, 1.257500 | est.: Wikipedia says the land is built 'outside the traditional park boundary, north of the Sentosa Express monorail tracks' with a Warp Pipe tunnel under them; OSM shows the monorail running E-W (un… |
| `sembawang_north_housing` | 421 | 103.816500, 1.458500 | Centre of OSM BTO construction polygons along Admiralty Road West south-west of the shipyard (ways 1208715888 Beacon, 1442749629 Deck, 1442749627 Voyage, 1208715887 Anchor, 1530255101 Brook). |
| `jld_integrated_tourism_development` | 413 | 103.733183, 1.339929 | URA MP2025 WHITE (GPR EVA) parcel centroid; 66,692 m2 vs STB 67,596 m2 'subject to cadastral survey'; location per STB: junction of Boon Lay Way and Jurong Town Hall Road, adjacent to new Science Cen… |
| `paya_lebar_air_base_new_town` | 388 | 103.911486, 1.357383 | URA MP2025 RESERVE SITE parcel (air base) centroid |
| `psa_supply_chain_hub_tuas` | 370 | 103.618040, 1.267300 | OSM way/1426814363 landuse=construction, name 'PSA Supply Chain Hub @ Tuas', opening_date 2027 (centroid) |
| `mbs_ir2` | 366 | 103.859314, 1.280872 | OSM way/1229470019 (building=construction, name=IR2, 'Site of planned expansion of Marina Bay Sands') centroid; matches URA MP2025 WHITE parcel (3.0 ha, centroid 103.85934,1.280905) |
| `founders_memorial` | 357 | 103.869808, 1.288115 | URA MP2025 parcel CIVIC & COMMUNITY INSTITUTION (GPR EVA), 1.78 ha, centroid; lies within OSM way/884118657 landuse=construction 'Bay East Garden' (alt_name Founders' Memorial, addr 10 Founders Drive… |
| `brickland_mrt_station` | 356 | 103.749623, 1.368457 | OSM way/1195545435 (Brickland NS3A, building=construction, railway=construction) centroid; stop nodes 7202133756/13420986327 agree |
| `bayshore_estate` | 355 | 103.944500, 1.314500 | est. centre of the Bayshore precinct from URA MP2025 residential parcels (GPR 2.8-4.2) and OSM construction sites between Bayshore Rd (W) and Bedok South MRT (E) |
| `kampong_bugis_precinct` | 345 | 103.867400, 1.308000 | est.: between the URA MP2025 RESIDENTIAL (SDP) parcel (3.51 ha, 103.867509,1.308554) and the riverside PARK parcel (5.05 ha, 103.867343,1.307086) on the Kallang River bend |
| `punggol_digital_district` | 340 | 103.910745, 1.413064 | centroid of union of 13 URA MP2025 parcels (5 BUSINESS PARK, 4 EDUCATIONAL INSTITUTION (SIT), 4 PARK incl. Heritage Trail strip) |
| `tampines_north_polyclinic` | 335 | 103.937560, 1.363342 | OSM way/819300336 amenity=clinic building centroid (35 Tampines St 61) |
| `woodlands_waterfront_housing` | 333 | 103.782700, 1.452300 | URA MP2025 RESIDENTIAL parcel (GPR 'SDP' = subject to detailed planning) centroid 103.782696,1.452326. |
| `sungei_kadut_eco_district` | 332 | 103.750000, 1.420000 | est. centre of the Sungei Kadut/Kranji industrial estate between Kranji Reservoir (W), Woodlands Road/NSL (E), KJE (S) and Kranji Loop/Kranji Way (N). |
| `agri_food_innovation_park` | 323 | 103.747500, 1.422500 | Cluster of OSM landuse=construction ways 1569799204 (3.14 ha), 1569799205 (1.41 ha), 1569799206 (0.92 ha) on URA MP2025 BUSINESS 2 (SDP) parcels 9.57 ha (centroid 103.7455,1.4224) and 5.06 ha (103.74… |
| `sentosa_island_heart_people_mover` | 312 | 103.826200, 1.256800 | est.: reclaimed land in the narrow channel where Brani's west tip (OSM way/16691602, W edge lon 103.8242) meets Sentosa's north shore east of RWS, beside the Sentosa Gateway bridge landing; exact rec… |
| `imbiah_canopy` | 310 | 103.814713, 1.256925 | OSM node/14209722406 natural=peak 'Mount Imbiah' |
| `jurong_gateway_hub_ith` | 293 | 103.741330, 1.334680 | OSM way/1082341590 (building=office, 10 Jurong East Street 12; 12,826 m2 footprint) centroid; construction site OSM way/945797455 'Jurong Gateway Hub' (3.8 ha, opening_date=2028) |
| `lentor_hills_estate` | 278 | 103.833500, 1.384500 | Centre of the cluster of OSM construction polygons (Hillock Green way/1209975217, Lentor Hills Residences way/1107328777, Lentor Mansion way/1210018837, Lentor Central Residences way/1210018836, Lent… |
| `sembawang_shipyard_redevelopment` | 236 | 103.823500, 1.464200 | Combined centroid of URA MP2025 RESERVE SITE parcels 27.86 ha (103.819694,1.464963) and 52.84 ha (103.825861,1.463768) covering the shipyard along the Sembawang coast north of Admiralty Road East/Wes… |
| `marina_south_housing` | 235 | 103.861500, 1.273000 | est. centre of the Marina South reserve/white parcels in URA MP2025 between Marina Gardens Drive and Marina Coastal Expressway (One Marina Gardens OSM way/1287179109 at 103.862935,1.275779 on its NE … |
| `sentosa_beaches_islet_hopping` | 235 | 103.820500, 1.247500 | est.: midpoint of the 3 km beach front between Siloso Beach (103.8124,1.2551) and Tanjong Beach (103.8289,1.2420); near Palawan Beach (OSM way/42067598) |
| `tel5_dtl3e_sungei_bedok` | 227 | 103.957174, 1.320399 | OSM way/298087598 station outline 'Sungei Bedok' (TE31;DT37, 6 underground levels) centroid |
| `paterson_hub` | 223 | 103.831307, 1.302469 | URA MP2025 WHITE parcel GPR 5.6 (3.38 ha) behind ION Orchard between Paterson Road and Orchard Boulevard, over/next to Orchard MRT (NSL/TEL) - inferred as the 'development above Orchard MRT' |
| `jurong_lake_district` | 221 | 103.736500, 1.334500 | est. visual centre of the 410 ha district between Jurong East MRT (Jurong Gateway) and Jurong Lake (Lakeside); catalogue point kept within ~230 m |
| `the_kallang_precinct_refresh` | 208 | 103.874855, 1.303211 | URA MP2025 SPORTS & RECREATION parcel centroid (Kallang Alive core incl. National Stadium) |
| `cross_island_line_phase2` | 201 | 103.782285, 1.334253 | OSM CR15 King Albert Park stop node 14248002407 (deepest interchange, 50 m); catalogue point 180 m NE |
| `minion_land_uss` | 200 | 103.822800, 1.255500 | OSM node/1873233371 (old 'Madagascar' zone label, 103.822841,1.255499); Wikipedia: Madagascar area closed 2022 and its carousel re-themed as Buggie Boogie in Minion Land |
| `defu_neighbourhood` | 200 | 103.894500, 1.354000 | est. midpoint between MP2025 Defu industrial BUSINESS 1/2 parcels union centroid (103.8934,1.3561) and the Airport Road strip of PLAB (103.8973,1.3515) |
| `clementi_nature_corridor` | 197 | 103.776431, 1.321732 | OSM way/1532311298 'Clementi Nature Trail' (opened section) centroid |
| `bayshore_sails_oasis_bto` | 183 | 103.943060, 1.313360 | area-weighted centre of OSM way/1535460992 (Bayshore Sails, 4.44 ha) and way/1292602141 (Bayshore Oasis, 2.46 ha) |
| `mandai_wildlife_reserve_rejuvenation` | 179 | 103.787400, 1.404800 | URA MP2025 PARK parcel (Mandai precinct, 123.6 ha) centroid 103.787429,1.404787. |
| `eastern_general_hospital` | 172 | 103.916216, 1.336385 | OSM way/591108378 landuse=construction 'Eastern Integrated Health Campus' centroid (MP2025 HEALTH & MEDICAL CARE parcel centroid 103.916156,1.336213 agrees within 20 m) |
| `pearls_hill_housing` | 169 | 103.839775, 1.281498 | URA MP2025 WHITE parcel GPR 6.3 (2.93 ha) over Outram Park MRT interchange = vacant former Outram Park Complex site (demolished 2003); identification inferred from 'former Outram Park Complex site ne… |
| `former_jurong_bird_park_jurong_hill` | 168 | 103.706838, 1.318035 | URA MP2025 RESERVE SITE parcel centroid (32.7 ha, covers former Bird Park + Jurong Hill Park); OSM way/75614690 (Former Jurong Bird Park, 20.6 ha) and way/44638522 (Jurong Hill Park, 14.0 ha) overlap… |
| `sit_punggol_campus` | 163 | 103.910738, 1.413048 | OSM way/900972701 amenity=university centroid |
| `kranji_racecourse_estate` | 156 | 103.764850, 1.422320 | URA MP2025 RESIDENTIAL (SDP) parcel centroid 103.764853,1.422315 = former racecourse. |
| `pandan_reservoir_floating_solar` | 142 | 103.742295, 1.312457 | URA MP2025 WATERBODY parcel centroid (Pandan Reservoir, 172 ha) |
| `woodlands_health_campus` | 136 | 103.794600, 1.424800 | OSM hospital outline way/1174515658 centroid 103.794611,1.424815 (5.2 ha building envelope) within URA MP2025 HEALTH & MEDICAL CARE parcel (7.67 ha, centroid 103.794734,1.424696). |
| `ttsh_medical_tower` | 132 | 103.847186, 1.320286 | est.: URA MP2025 HEALTH & MEDICAL CARE parcel (2.12 ha) on the S side of the TTSH campus along Moulmein Road, inferred as the former CDC 2 / Annex 2 site (low-rise 2-6 storey hospital buildings per O… |
| `gillman_barracks_housing` | 126 | 103.804478, 1.275795 | URA MP2025 RESIDENTIAL (GPR SDP) parcel centroid (28.79 ha) at Gillman Barracks / Lock Road |
| `safra_bayshore` | 123 | 103.947740, 1.315410 | URA MP2025 SPORTS & RECREATION parcel centroid (2.2 ha) next to Bedok South MRT (URA MP map labels 'Proposed New SAFRA Clubhouse' near Bayshore/Bedok South MRT) |
| `shaw_tower_redevelopment` | 119 | 103.856934, 1.296518 | OSM way/47247812 landuse=construction centroid (snapshot), = URA MP2025 COMMERCIAL parcel GPR 8.7 (0.53 ha) |
| `mandai_mangrove_mudflat_np` | 111 | 103.763000, 1.443000 | est.: Mandai mangroves at the mouth of Sungei Mandai (MP2025 RESERVE SITE 43.5 ha centroid 103.763391,1.439468 behind the shore) with the 42 ha mudflat offshore to the north; ~3 km east of Sungei Bul… |
| `dtl2e_sungei_kadut_interchange` | 100 | 103.748900, 1.413400 | OSM way/1350641872 (building=construction, construction=subway, layer 2, opening 2035: elevated NS6 station, 203 x 31 m, bearing 170) and way/1350641873 (layer -2: DE2 box, 176 x 32 m) on URA MP2025 … |
| `changi_t2_expansion` | 99 | 103.989710, 1.354632 | Overture building 32c59023 (T2 terminal, 1176 x 513 m, height 30 m) centroid |
| `istana_park_dhoby_ghaut_green` | 98 | 103.844900, 1.298900 | est. midpoint between OSM way/46522850 Istana Park and way/52235738 Dhoby Ghaut Green, on Orchard Road |
| `marina_centre_bay_east_bridge` | 88 | 103.868000, 1.294200 | est.: mid-channel point c. 30 m S of the Benjamin Sheares Bridge (OSM bridge relation/15699602, channel span runs 103.8655,1.2939 -> 103.8707,1.2950, bearing c. 78 deg); side of BSB (S) est. from the… |
| `rws_waterfront_lifestyle` | 84 | 103.822245, 1.257645 | OSM way/1530948606 landuse=construction centroid (Dec 2026 snapshot), RWS north shore between Singapore Oceanarium (W) and the Sentosa Boardwalk landing (E), north of the Sentosa Express tracks |

## 3. Duplicates and overlaps

Lead notes across zones:

- **Umbrella vs part.** Build each structure once. PDD (`punggol_digital_district`) is the umbrella for `sit_punggol_campus` and `punggol_coast_mall`. Bayshore (`bayshore_estate`) is the umbrella for both Bayshore BTO rows and `safra_bayshore`. Tengah (`tengah_forest_town`) is the umbrella for its centres and Brickland. JLD is the umbrella for the Science Centre, Gateway Hub, ITD, Town Hall Link and HSR/country-club land. `greater_sentosa_master_plan` is the umbrella for the Sentosa and Brani items. The new `greater_southern_waterfront` record is an outline only.
- **Duplicated missing record.** `golden_mile_redevelopment` (missing file) duplicates landmark row `golden_mile_complex`. Use it only as the post-2029 massing (the conserved slab plus the 45-storey Aurea tower). Do not add a second map item. It carries `duplicate_of`.
- **Rail depots.** `tengah_jrl_integrated_depot` (missing file) is the JRL depot. The `jurong_region_line` spec references it, so do not model it twice. `changi_east_depot` and `crl_changi_branch_t5` are shared by the CRL and T5 records.
- **Id collision.** `mandai_depot` was written by both the north and west_other researchers. The append helper replaces by id, so the north version was restored. If you rebuild, check that only one record per id survives.
- **Landmark rows that become umbrellas or predecessors:** `paya_lebar_air_base` → `paya_lebar_air_base_new_town`; `tuas_port` (Phase 1) + `tuas_port_phase2_finger3` + `tuas_port_phase3_4`; `tuas_nexus` ← end of `dtss_phase2`; `semakau_landfill` and `pulau_bukom` inside `new_western_island`; `changi_airport_terminals` contains `changi_t2_expansion`; `science_centre` (old building) is kept as a heritage anchor in URA's 2026 JLD guide, separate from `new_science_centre`.
- **Possibly the same area:** `pasir_ris_neighbourhood_3` and `sungei_loyang_new_homes` may cover the same land. Model one until HDB or URA publishes a map.

### Zone notes: south

- RWS 2.0 is an umbrella over rws_waterfront_lifestyle, super_nintendo_world_uss, minion_land_uss and the singapore_oceanarium landmark, plus Weave (the ex-Forum, opened Jul 2025, not catalogued). SNW and the Waterfront may share OSM construction polygon way/1530948606. Model them as separate parts and check for overlap.
- greater_sentosa_master_plan is the umbrella for imbiah_canopy, sentosa_sensorium, brani_west_attractions, sentosa_island_heart_people_mover, sentosa_beaches_islet_hopping, sentosa_sensoryscape and downtown_south_resort. Model the umbrella as land and landscape only, and draw the buildings from the part records.
- sentosa_island_heart_people_mover replaces the sentosa_express landmark (remove the viaduct in the post-mover state). sentosa_sensoryscape replaces sentosa_merlion (the OSM footprint covers the old Merlion site).
- city_terminals_waterfront overlaps the tanjong_pagar_terminal landmark (replaces it) and adjoins brani/greater_sentosa. Brani Terminal belongs to the Sentosa plan, not this item.
- berlayar_estate_keppel_club, gillman_barracks_housing, mount_faber_node and pasir_panjang_power_district all sit within the Greater Southern Waterfront. There is no GSW umbrella row; that is fine.
- rail_corridor passes alexandra_hospital_redevelopment and tanjong_pagar_railway_station (landmark, south end).
- Missing alexandra_redhill_bto_cluster (Redhill/Henderson) borders the central group's zone. I checked the current missing file and found no duplicate. Dover Forest BTOs (Ulu Pandan Banks/Vista/Glades) were left to dover_forest_ulu_pandan_bto.

### Zone notes: farwest

- tuas_port (landmark, 103.61619, 1.24156) sits on the port's N-S spine at the Phase 1/Phase 2 boundary. Model the landmark as the umbrella for existing Phase 1: Finger 1 at lat 1.245-1.254, 2.98 x 0.99 km, plus the spine and the northern wharf. Phase 2 (Finger 3) and Phases 3-4 are separate add-on parts. Be careful not to draw Finger 3 under the landmark row for pre-2026 states.
- psa_supply_chain_hub_tuas lies inside the Tuas Port free-trade zone at the port's NW root (MP2025 port parcel north end). Model it as a separate building, not part of the port landmark.
- tuas_nexus (landmark) = Tuas WRP + IWMF (OSM way/1004232931, 66 ha). DTSS2's only visible element is Tuas WRP. Model the WRP under tuas_nexus and draw DTSS2 as a dashed underground line ending there.
- new_western_island contains the landmarks semakau_landfill and pulau_bukom, plus the Pulau Sudong SAF airstrip. Treat it as an umbrella outline and keep the existing islands' own models. Note the OSM military construction way/1507767081 (48.5 ha, Sudong east, checked Jul 2026).
- jurong_island (landmark) is the umbrella for all four power plants and the DC park.
- The PLM Power site, DC park and Sembcorp solar plots may all compete for the same SW vacant land. Confirm before placing all three.

### Zone notes: north

- woodlands_regional_centre is an umbrella over woodlands_gateway, woodlands_north_coast_housing ("Housing by the Woods"), woodlands_waterfront_housing, rts_link_woodlands_north, woodlands_checkpoint_extension and woodlands_health_campus. Render it as a label/outline only. The only unique element is the Woodlands Central MP2025 white site (4.36 ha, GPR 4.2), with no project announced.
- woodlands_checkpoint_extension vs landmark woodlands_checkpoint: they are on separate footprints. The extension is the new OWTC block about 450 m south. Keep both.
- The RTS station/CIQ abuts woodlands_gateway (the hub bridges to the CIQ). Don't double-model the CIQ.
- mandai_wildlife_reserve_rejuvenation is an umbrella over landmarks bird_paradise, rainforest_wild, singapore_zoo, night_safari and river_wonders, plus the mandai_rainforest_resort project. Render the parts from their own rows.
- sungei_kadut_eco_district is an umbrella over agri_food_innovation_park, dtl2e_sungei_kadut_interchange (NS6/DE2) and kranji_wrp_redevelopment (adjacent). kranji_nature_corridor links kranji_racecourse_estate's east edge to mandai_mangrove_mudflat_np.
- kranji_racecourse_estate replaces landmark kranji_racecourse (same MP2025 parcel, 123.8 ha).
- north_south_corridor: the at-grade/portal section sits beside lentor_hills_estate's west edge.
- New missing row marsiling_woodlands_centre_hdb sits right beside woodlands_checkpoint_extension.

### Zone notes: changi

- changi_t2_expansion overlaps the landmark changi_airport_terminals (T1-4). Make it a part of the landmark. Its changes are interior only (Wonderfall, Dreamscape), so no new exterior mass is needed.
- changi_3rs (02R/20L) vs changi_air_base_east_new_runway (03/21): these are two separate parallel runways ~1.6 km apart. Model both. The old catalogue text conflated them.
- changi_t5, tel_extension_changi_t5 and crl_changi_branch_t5 (missing) share one underground interchange under the T5 ground transport centre. T5 owns all the visible mass; the lines are underground.
- changi_east_industrial_zone vs ALPS2 (second Airport Logistics Park, construction from 2030, Changi Aviation Park): related but separate sites. ALPS2 was not added.
- bayshore_estate is the umbrella. Its parts are bayshore_vista_palms_bto, bayshore_sails_oasis_bto, safra_bayshore, bayshore_drive_bedok_south_ith (missing) and Vela Bay (2 x 31 storeys, inside the estate record). Model the children and let the estate supply the park, streets and later phases.
- tekong_south_civilian vs tekong_undersea_tunnels: the catalogue summaries repeat each other. Keep them separate (land vs line). Both sit next to the landmark tekong_polder.
- long_island_east_coast vs the landmark east_coast_park: Long Island lies seaward of the park. Keep the park as it is and add a ~300 m reservoir lagoon between it and the islands.
- changi_east_depot (missing) vs cross_island_line_phase1 (another group): the depot is a separate visible complex. The line row should not draw it.
- east_coast_integrated_depot sits next to the Sungei Bedok station site of tel5_dtl3e_sungei_bedok. They are separate items.

### Zone notes: northeast

- punggol_digital_district is the umbrella. sit_punggol_campus (the Campus Heart and Campus Court blocks) and punggol_coast_mall (the podium under JTC Towers 80/82/84) are parts of it. Build the existing PDD blocks once from Overture and use the umbrella only for the shared roof canopy, bridges, the Heritage Trail forest band and the phase-2 parcels. Do not double-extrude the SIT or mall blocks.
- paya_lebar_air_base_new_town replaces the landmark row paya_lebar_air_base, so swap them in time. defu_neighbourhood is phase 1 of PLAB on the west flank: keep it as a separate part, outside the base fence. changi_air_base_east_new_runway (changi group) is the relocation facility.
- The CRL nodes are separate records: Pasir Ris CR5 = pasir_ris_town_centre_ith (shared by cross_island_line_phase1 and crl_punggol_extension), Tampines North CR6 = tampines_north_ith_parktown, Hougang CR8 = hougang_central_ith (new missing record). The lines themselves are underground, so model only entrances.
- pasir_ris_neighbourhood_3 and sungei_loyang_new_homes may be the same or adjoining areas near Pasir Ris Park / Sungei Api Api / Sungei Loyang. Until HDB/URA maps confirm otherwise, model only one of them (prefer pasir_ris_neighbourhood_3, which has the 36/20/13 ha figures).
- Neighbouring landmarks: coney_island borders PDD on the east; punggol_waterway_park sits next to punggol_regional_sports_centre; our_tampines_hub is unaffected.
- paya_lebar_quarter (missing record) sits in Geylang East / Paya Lebar Central and may also be claimed by another zone. De-duplicate by id.

### Zone notes: central_marina_kallang

- ns_square replaces the_float_marina_bay (landmark, demolished): show one or the other depending on the time slice.
- skywaters_residences replaces axa_tower (landmark, demolished).
- founders_memorial sits inside bay_east_garden_expansion. Model the memorial as its own part and the garden as landscape.
- marina_east_housing and bay_east_garden_expansion split the former golf course: about 35 ha is housing (two MP2025 residential parcels) and the rest is park. Don't overlap them.
- the_kallang_precinct_refresh is an umbrella row over national_stadium and singapore_indoor_stadium (landmarks) and the two hubs. It adds little new built mass.
- nicoll_tanjong_rhu_housing overlaps the 0.8 ha housing plot next to golden_mile_complex/Aurea, and golden_mile_redevelopment (missing file, another group).
- marina_square_redevelopment (new) sits next to ns_square and links to it. The three retained hotels are existing OSM buildings.
- wetlands_by_the_bay and bay_south_bay_east_bridge (new) both touch supertree_grove/flower_dome (Bay South) and bay_east_garden_expansion.

### Zone notes: central_city_north

- golden_mile_redevelopment (missing file): this duplicates the landmark golden_mile_complex, which already carries the merged project record (golden_mile_singapore). I noticed this after appending. Treat the record only as the post-2029 massing (4 added floors plus the 45-storey Aurea tower) for that landmark and do not create a second map item. The central_marina_kallang zone may also cover it.
- circle_line_stage6 is part of the landmark circle_line, the loop umbrella. Cantonment station is built into the landmark tanjong_pagar_railway_station; model the platform canopies under the landmark.
- sgh_outram_campus contains the landmark sgh_bowyer_block (clock tower). Use the campus as the umbrella and the landmark as a part.
- scis_suss_rochor_campus occupies the site of the landmark rochor_centre (demolished 2018). They are sequential: Rochor Centre until 2018, then the campus in the 2030s.
- bidadari_estate (missing) surrounds the landmark bidadari_park. The estate is the umbrella; the park is modelled under the landmark.
- toa_payoh_integrated_development contains the conserved Town Park Lookout Tower, which has no row. toa_payoh_dragon_playground is separate, outside the site.
- istana_park_dhoby_ghaut_green adjoins the istana and fort_canning landmarks.
- paterson_hub is next to ion_orchard. guoco_midtown (missing) shares a block with shaw_tower_redevelopment; Midtown Bay sits in the notch of Shaw Tower's L-shaped plot.
- ttsh_medical_tower: I used this record as the HealthCity Novena umbrella. It lists the Phase 1 buildings (NCID 2019, Integrated Care Hub 2024, LKCMedicine CSB 2017) as context parts instead of separate missing rows.
- pearls_hill_housing is next to the one_pearl_bank and pinnacle_duxton landmarks.
- mount_pleasant_housing: its Mount Pleasant TEL station is part of the thomson_east_coast_line landmark.

### Zone notes: west_jld_tengah

- jurong_lake_district is the umbrella. Its parts are new_science_centre, jld_integrated_tourism_development, jld_former_hsr_jurong_country_club (now called "Jurong Lake Central", 120 ha), jld_town_hall_link_white_site (the first Lake Central parcel, which overlaps the JCC polygon by 1.35 ha), jurong_gateway_hub_ith and jden_jurong_east (missing). Landmark rows jurong_lake_gardens, chinese_japanese_gardens and science_centre also fall inside it. Model the parts and use JLD only as a label.
- Keep landmark science_centre (old Raymond Woo building): the JLD guide 2026 retains it as a heritage anchor at the end of a view corridor from Jurong Town Hall.
- tengah_forest_town is the umbrella for tengah_plantation_plaza, tengah_parc_point, tengah_brickland_district, tengah_town_centre, tengah_general_community_hospital and jrl_js2a_tengah_infill. JRL stations, the viaduct and the depot overlap jurong_region_line (another group). The Brickland NS3A station is a separate row (brickland_mrt_station).
- tengah_line_study has no geometry to model.

### Zone notes: west_other

- `jurong_region_line` vs `jrl_js2a_tengah_infill` (west_jld_tengah) and the missing record `tengah_jrl_integrated_depot` (added by west_jld_tengah). My JRL record lists the depot as one part (OSM way/1077945431, 44 ha). Build the depot once, from the dedicated record, and treat JRL as the umbrella for viaduct and stations.
- `former_jurong_bird_park_jurong_hill` contains landmark `jurong_hill_lookout_tower` (conserve; model as a part on the hill) and replaces `jurong_bird_park`.
- `clementi_nature_corridor` overlaps `clementi_forest`, `maju_forest_sunset_way` (retained south 10 ha), Dover Forest West in `dover_forest_ulu_pandan_bto`, and `rail_corridor` (south group). Treat the corridor as the umbrella; give it trees and trails only.
- `cross_island_line_phase3` includes the CRL West Depot (OSM way/75619441, 84 ha, opening 2037), next to the new missing record `singapore_rail_test_centre`.
- `jrl_west_coast_extension` ends at CRL2 CR18 West Coast (shared interchange).
- `bulim_square_jid` is a part of the 600 ha JID. The missing records `hmgics_bulim` and `surbana_jurong_campus` are other JID parts.
- Mandai Depot: I appended a `mandai_depot` record and that replaced the north group's existing one with the same id. I re-appended north's own file (`work/north/mandai_depot.json`), so north's version is back in the file. The append helper silently replaces records across groups; ids need a check before appending.
- Tuas Depot (EWL, opened Jun 2017, bus terminal on its roof) is not a separate row. It belongs under the existing landmark `tuas_west_extension`.

## 4. Missing projects added

49 records are in `landmark_specs_projects_missing.jsonl`, with the same schema plus `category` and `why_missing`. The lead added `greater_southern_waterfront` (umbrella, verified against the NDR 2019 speech). Prioritised by visual impact on the map.

| id | name | category | status | year | confidence |
|---|---|---|---|---|---|
| `one_comcentre_orchard` | One Comcentre (Singtel Comcentre redevelopment), 31 Exeter Road | commercial | under_construction | 2028 | medium |
| `river_peaks_rochor` | River Peaks I & II (Rochor PLH BTO, Kelantan Road / Weld Road) | housing | under_construction | 2028 | high |
| `guoco_midtown` | Guoco Midtown (office tower, Midtown Bay, Midtown Modern), Beach Road | mixed_use | completed | 2024 | medium |
| `pan_pacific_orchard` | Pan Pacific Orchard (10 Claymore Road) | hotel | completed | 2023 | medium |
| `golden_mile_redevelopment` | The Golden Mile (conserved Golden Mile Complex intensification) and Aurea tower, Beach Ro… | mixed_use | under_construction | 2029 | medium |
| `bidadari_estate` | Bidadari housing estate (Alkaff, Woodleigh, Park Edge, Bartley Heights districts) | housing | completed | 2024 | medium |
| `toa_payoh_west_hillside` | Toa Payoh West 'Hillside Gardens' (Toa Payoh Hillside BTO, Toa Payoh Ascent, mixed-use ce… | housing | planned | – | low |
| `farrer_park_bto` | Farrer Park BTO cluster (Farrer Park Fields and Farrer Park Arena) | housing | under_construction | – | low |
| `marina_square_redevelopment` | Marina Square redevelopment (SingLand 'hyper-mixed' scheme: 49-storey residential tower, … | mixed_use | planned | 2031 | medium |
| `newport_plaza_anson` | Newport Plaza (Newport Tower + Newport Residences), 80 Anson Road | mixed_use | under_construction | 2030 | medium |
| `keppel_south_central` | Keppel South Central (10 Hoe Chiang Road, ex-Keppel Towers) | office | completed | 2025 | medium |
| `solitaire_on_cecil` | Solitaire on Cecil (148 Cecil Street) | office | under_construction | 2028 | medium |
| `v_on_shenton` | V on Shenton (5 Shenton Way) | residential_icon | completed | 2017 | medium |
| `wetlands_by_the_bay` | Wetlands by the Bay (Gardens by the Bay) with teamLab museum | nature | planned | 2028 | low |
| `bay_south_bay_east_bridge` | Bay South-Bay East Garden bridge (Gardens by the Bay) | infrastructure | under_construction | 2028 | low |
| `verandah_at_kallang_bto` | Verandah @ Kallang (HDB BTO, Kallang Airport Way) | housing | under_construction | – | medium |
| `kallang_horizon_bto` | Kallang Horizon (HDB BTO, Kallang Bahru) | housing | under_construction | – | medium |
| `river_valley_new_condos` | River Valley / Kim Seng new condominium cluster (Zyon Grand, River Green, River Valley Gr… | housing | under_construction | – | low |
| `crl_changi_branch_t5` | Cross Island Line Changi branch extension to Terminal 5 (CR2 Aviation Park - CR1 Changi T… | transport | planned | 2035 | medium |
| `changi_east_depot` | Changi East Depot (Cross Island Line depot) | transport | under_construction | 2030 | medium |
| `changi_southern_corridor` | Changi Southern Corridor (PIE/ECP/Airport Blvd interchange and T5 road access) | transport | under_construction | 2034 | low |
| `bayshore_drive_bedok_south_ith` | Bayshore Drive mixed-use development & Bedok South Integrated Transport Hub | mixed_use | planned | – | low |
| `sutd_campus` | Singapore University of Technology and Design (SUTD) campus | education | completed | 2015 | medium |
| `changi_east_urban_district` | Changi East Urban District | district | announced | – | low |
| `tuasone_wte_plant` | TuasOne Waste-to-Energy Plant (TWTE) | infrastructure | completed | 2021 | medium |
| `tuaspring_desal_ccgt` | Tuaspring (Tuas South) Desalination Plant and Tuaspring CCGT | infrastructure | completed | 2013 | medium |
| `jurong_island_desalination_plant` | Jurong Island Desalination Plant | infrastructure | completed | 2022 | low |
| `meta_singapore_data_centre` | Meta Singapore Data Center (Sunview Way, Tanjong Kling) | infrastructure | completed | – | low |
| `queenstown_tanglin_halt_stirling_bto_cluster` | Queenstown 2020s BTO towers (Tanglin Halt, Stirling, Queensway, Ghim Moh) | housing | under_construction | 2029 | medium |
| `alexandra_redhill_bto_cluster` | Alexandra-Redhill-Telok Blangah 2020s BTO towers (Redhill Peaks, Alexandra Peaks/Vista/Va… | housing | under_construction | 2030 | medium |
| `pasir_panjang_terminal_redevelopment` | Pasir Panjang Terminal redevelopment (future waterfront neighbourhood) | district | study | – | low |
| `jden_jurong_east` | J'den (CapitaLand, former JCube site, Jurong Gateway) | housing | under_construction | 2028 | medium |
| `tengah_garden_residences` | Tengah Garden Residences (first private condo in Tengah) | housing | under_construction | 2029 | medium |
| `tengah_jrl_integrated_depot` | Tengah Integrated Depot (Jurong Region Line depot) | transport | under_construction | 2028 | low |
| `jurong_polyclinic_econ_care_residence` | Redeveloped Jurong Polyclinic and ECON Care Residence (Jurong East health hub) | health | under_construction | 2030 | low |
| `lucerne_grand_lakeside_drive` | Lucerne Grand (Lakeside Drive GLS condo, CDL) | housing | under_construction | – | low |
| `hougang_central_ith` | Hougang Central Integrated Transport Hub & mixed-use development (above Hougang MRT, NEL/… | mixed_use | under_construction | – | low |
| `sengkang_general_hospital` | Sengkang General Hospital & Sengkang Community Hospital | health | completed | 2018 | medium |
| `paya_lebar_quarter` | Paya Lebar Quarter (PLQ): offices, PLQ Mall, Park Place Residences | mixed_use | completed | 2019 | low |
| `punggol_northshore` | Punggol Northshore district (waterfront BTO cluster) | housing | completed | 2024 | low |
| `punggol_regional_sports_centre` | Punggol Regional Sports Centre (next to One Punggol) | sport | under_construction | – | low |
| `springleaf_residence` | Springleaf Residence (Upper Thomson) | residential_tower | under_construction | 2028 | medium |
| `marsiling_woodlands_centre_hdb` | Marsiling Peaks I & II / Marsiling Cascadia (SERS) HDB cluster | housing | under_construction | 2028 | medium |
| `the_reserve_residences_beauty_world` | The Reserve Residences (Beauty World integrated development), Jalan Anak Bukit | mixed_use | under_construction | 2028 | medium |
| `surbana_jurong_campus` | Surbana Jurong Campus (JID, by Safdie Architects) | office | completed | 2024 | medium |
| `hmgics_bulim` | Hyundai Motor Group Innovation Center Singapore (HMGICS), 2 Bulim Avenue | industrial | completed | 2023 | low |
| `singapore_rail_test_centre` | Singapore Rail Test Centre (SRTC), Tuas | transport | completed | 2025 | medium |
| `mandai_depot` | Mandai Depot (TEL train depot with rooftop bus depot) | transport | completed | 2020 | medium |
| `greater_southern_waterfront` | Greater Southern Waterfront (umbrella district) | district | under_construction | – | medium |

### Seen but not written up (no search budget left, or could not be located or verified)

- **Central and city:** Whampoa/Balestier and Bishan BTO clusters; Toa Payoh town-centre BTO; LASALLE extension; new HSA building; People's Park Centre collective-sale site, with no outcome.
- **East:** Marine Parade/Siglap BTOs; Simei, Expo and Tanah Merah land sales; Tanah Merah Country Club land; Changi Village plans; Changi Prison complex. Checked but left out as low visual impact: Heartbeat@Bedok, Bedok Mall/Residences, the Porsche Experience Centre, the T2 hotel, the second Airport Logistics Park, the Temasek JC rebuild and the Bedok South Blossoms BTO.
- **West:** NTU Gaia; One Holland Village; Clementi condo and BTO towers; Sengkang LRT depot expansion; Gali Batu depot; Canberra station. Ng Teng Fong/JCH, Lakegarden Residences, Sora, and the Bukit Batok and Choa Chu Kang BTOs were checked and not added: they are already in OSM or of ordinary height.
- **Far west and utilities:** PUB Tuas Desalination Plant (2018); Sembcorp's 118 MWp Jurong Island solar plots; Northern Tuas Basin infill (OSM construction way/1127511216); an unnamed 61.8 ha OSM construction site on north Jurong Island; other data centres.
- **Umbrella not added:** Jurong Innovation District (JTC, about 600 ha). The area could not be re-verified this session. `bulim_square_jid` and `hmgics_bulim` stand in for it.
- **Missing-project records with unverified years or programme:** `farrer_park_bto`, `river_valley_new_condos`, `verandah_at_kallang_bto`, `kallang_horizon_bto`, `lucerne_grand_lakeside_drive`, `hougang_central_ith`, `punggol_regional_sports_centre`, `meta_singapore_data_centre`, `hmgics_bulim` (from memory, low confidence). Each needs one search pass.

## 5. Weak spots

69 catalogue specs are low confidence. Most of them have no published design, so their massing is a recommended neutral form marked "est.". The table gives each one's own note on what is missing.

| id | status | what is weak |
|---|---|---|
| `toa_payoh_integrated_development` | under_construction | Site outline solid (OSM U/C polygon). Massing is est.: a SportSG/MKPL site plan or render description (2023 exhibition boards) would fix the stadium position and the stacked hall block. Catalogue point lies ~550 m N in the town centre; cor… |
| `pearls_hill_housing` | planned | Storeys/units official; site parcel inferred from MP2025 white parcel. Block count, footprints and layout are est.; the BTO launch brochure (homes.hdb.gov.sg) will give blocks, storeys and site plan. |
| `ttsh_medical_tower` | planned | Programme official; site location inferred (CDC 2/Annex 2 positions not geocoded); massing est. The 2025 artist's impressions (aerial and Moulmein Road views) would fix tower position and height. |
| `scis_suss_rochor_campus` | planned | Site inferred from MP2025 education parcels; no design. Award of the consultancy and a concept design would fix massing. Overlaps landmark rochor_centre (the demolished predecessor). |
| `newton_urban_village` | planned | Programme official; parcel positions partially inferred; tower massing est. URA GLS site plans for the two parcels would fix the first towers. |
| `paterson_hub` | planned | Only DMP2025 text; site inferred; massing est. Overlaps landmark ion_orchard (adjacent). |
| `bishan_subregional_centre` | planned | Only planning intent published; all massing est. Overlaps nothing in catalogue (Sky Habitat landmark is ~500 m W). |
| `founders_memorial` | under_construction | Solid: designers, programme (2 two-storey buildings + basement + amphitheatre + viewing gallery), status/opening end-2028, Bay East Garden setting. Probable: site = MP2025 civic parcel S of the TE22A station. Est.: all massing dims and the… |
| `marina_centre_bay_east_bridge` | under_construction | Solid: endpoints, 2029, curved form, adjacency to BSB, clearance. Est.: exact alignment and which side of BSB, length, width. URA/LTA tender drawings would fix the alignment. |
| `marina_east_housing` | planned | Zoning extents solid (MP2025); homes, heights, timing unknown. Wait for a URA GLS launch or a URA Marina East masterplan release. |
| `kallang_new_indoor_arena` | announced | Only capacity and general location known. A SportSG design tender or URA plan would fix plot and form. |
| `the_kallang_precinct_refresh` | under_construction | Umbrella item with little new mass; boulevard route unpublished. |
| `singapore_sports_school_kallang` | announced | Site is an inference from the netball/squash-centre report and MP2025 zoning; massing entirely est. |
| `kampong_bugis_precinct` | planned | Programme known; exact plot outlines and heights not. URA Kampong Bugis urban design guidelines or a relaunched GLS would fix them. |
| `nicoll_tanjong_rhu_housing` | study | Only intent and approximate area known. The 9.65 ha construction polygon at Nicoll needs identifying (could be interim/event use or site preparation). |
| `changi_east_industrial_zone` | planned | Status/year solid; location inferred from OSM construction parcels and elimination (T5 south midfield, CABE east). A Changi East site plan (MOT 2016 infographic / URA MP2025 East map) would confirm the site; massing is entirely est. |
| `changi_wrp_phase3_newater3` | under_construction | Site and existing plant solid; expansion layout and NEWater 3 progress uncertain (ROTEC 'final design' vs SIWW 'construction underway'). PUB EIS/site plan would fix layout. |
| `tekong_undersea_tunnels` | study | Only the study is sourced; endpoints are guesses based on shortest crossing. Do not model more than a dashed line. |
| `tekong_south_civilian` | announced | Area and intent sourced; location/shape est. A URA/NDR map would fix the outline. |
| `long_island_east_coast` | planned | Area, function, reservoir and prep-works phasing solid (URA). Shape is est.: URA has not published a final profile; a 3-island form is an assumption. The URA long-island page map/concept image would fix the outline. |
| `bayshore_sails_oasis_bto` | planned | Sites solid (OSM); storeys/block count for Sails est. HDB Nov 2026 sales brochures would fix both. |
| `safra_bayshore` | planned | Site parcel inferred from MP2025 land use near Bedok South MRT; no design. |
| `cgh_capacity_expansion` | under_construction | Form of the expansion unknown; probably not visible at map scale. Suggest not rendering a new mass. |
| `tuas_port_phase3_4` | planned | Total area and 2040s timing are official; the location of Phases 3-4 is inferred from MP2025 zoning (port strip + reserve site) and could be wrong. An MPA phase map, an MPA PMN for 'Tuas Terminal Phase 3', or recent satellite imagery showi… |
| `pacificlight_h2_plant` | under_construction | Status/capacity/areas high (EIA + release). Exact plot on Meranti Road unknown (the full EIA PDF, Figure 1, would pin it: https://pacificlight.com.sg/pdf/PLM-Power_Final-Approved-EIA-April-2026.pdf). Heights est. |
| `ytl_powerseraya_h2_ccgt` | under_construction | Status/year medium-high; site = the existing station (high), but the new unit's position inside the 46-ha station and all heights are est. Recent imagery or a YTL site plan would fix it. |
| `jurong_island_low_carbon_dc_park` | announced | Area/capacity/status official; location is an educated guess among vacant SW/NW parcels; massing entirely est. A JTC land-tender notice or site plan would fix both. |
| `new_western_island` | announced | Existence/purpose high; outline, size and timing unknown (own envelope). The MTI parliamentary reply on reclamation for the new western island (linked from gov.sg) and any URA Long-Term Plan map would raise confidence; web-search budget ra… |
| `woodlands_checkpoint_extension` | under_construction | Site and status solid (OSM construction polygon named 'Woodlands Checkpoint Extension', ICA, Woh Hup). Massing heights/decks est.: no storey count or roof form published in text. The Jan 2024 ICA artist's impression and the 2023 EIA report… |
| `woodlands_health_campus` | completed | Site, block programme, orientation and status solid. Storey counts and tower heights are NOT published in any source found; heights est. from GFA. OSM Overture already has footprints: use them and override heights once a photo-based storey… |
| `woodlands_gateway` | planned | Programme, area and years solid (JTC). No design: block positions/heights are neutral est. JTC artist's impression and design tender would raise confidence. |
| `woodlands_waterfront_housing` | announced | Site medium (MP2025 parcel adjacent to waterfront park fits URA description); everything else est. |
| `woodlands_regional_centre` | under_construction | Umbrella; parts are modelled in their own rows. Outline est. |
| `agri_food_innovation_park` | under_construction | Location inferred from OSM construction near Kranji Close (catalogue point 103.746,1.425 agrees within ~300 m). Whether these parcels are AFIP proper, and all massing, unverified. |
| `sungei_kadut_eco_district` | under_construction | Umbrella; outline est. Named developments located via Nominatim. Heights est. |
| `kranji_racecourse_estate` | planned | Site/outline high (MP2025); massing entirely est. pending master plan. |
| `kranji_wrp_redevelopment` | planned | Area/timeline solid; exact boundary and massing est. EIA/heritage study (Jacobs) would give the footprint. |
| `mandai_mangrove_mudflat_np` | planned | Area/status solid; outline est. (no published boundary in fetched text). |
| `kranji_nature_corridor` | planned | End points from URA; route and width est. |
| `sembawang_shipyard_redevelopment` | announced | Site medium-high (MP2025 reserve parcels coincide with the yard); dock position and all future massing est. |
| `sembawang_north_housing` | under_construction | BTO site positions solid (OSM); Sembawang Brook confirmed as a Sembawang North project (Jun 2026 launch). 53 ha boundary and Sembawang Portico position (Sembawang Drive) not mapped; heights est. |
| `khatib_bongsu_nature_park` | under_construction | Site medium; boundary and features est. |
| `defu_neighbourhood` | planned | Location solid (Defu Industrial Estate next to PLAB); boundary, homes and timing not published; massing entirely est. |
| `pasir_ris_neighbourhood_3` | announced | Location/boundary unverified (could overlap sungei_loyang_new_homes); HDB's own study-area map would fix it. |
| `sungei_loyang_new_homes` | study | Location vague; may be the same or adjacent to the Pasir Ris coastal-forest study area (pasir_ris_neighbourhood_3) announced Nov 2026. A URA/HDB map would resolve. |
| `seletar_aerospace_expansion` | under_construction | Dates solid; exact plots and hangar dimensions unknown. A JTC plot address (Seletar Aerospace Crescent/Link number) would fix the location. |
| `seletar_line_study` | study | Only a corridor description exists. |
| `super_nintendo_world_uss` | under_construction | Existence and approximate site are reasonable; exact plot, layout and heights are not published. A Universal/RWS render or a URA/BCA development approval would fix it. Consider modelling as part of RWS 2.0 if overlap with the waterfront si… |
| `alexandra_hospital_redevelopment` | under_construction | Programme solid but tower heights/positions not published. DP Architects project page or a BCA/URA approval listing (storeys) would fix massing; the AH 'redeveloped campus' render would fix placement. |
| `nuh_kent_ridge_redevelopment` | under_construction | Site and programme solid; massing entirely est. A NUH masterplan render, tender award (main contractor) or URA approval would fix placement and heights. Low visual delta vs existing campus until ~2033. |
| `brani_west_attractions` | announced | Only the site is reasonably known. Partner announcement or the SDC zoning plan would fix extent and massing. |
| `downtown_south_resort` | announced | Only 'on Pulau Brani' is confirmed. NTUC/SDC plot announcement needed. |
| `imbiah_canopy` | announced | Programme and hill location solid; canopy form/size est. Render description or SDC exhibition panel would fix the canopy shape. |
| `sentosa_sensorium` | announced | Beach now known; plot, form and size unknown. SDC exhibition plan or render description needed. |
| `sentosa_beaches_islet_hopping` | announced | Beaches are fixed; boardwalk alignment and structures are concepts. SDC render (bird's-eye of beaches) description would help. |
| `sentosa_island_heart_people_mover` | announced | Function and 'only reclamation' solid; location, size and route est. A reclamation EIA (sentosa.gov.sg/eia-reports) or SDC plan would fix the outline. |
| `gillman_barracks_housing` | planned | Parcel and programme solid; layout and heights est. HDB/URA plan maps (Oct 2026 revised plan) would show the built vs retained areas. |
| `mount_faber_node` | announced | Site certain; project content undefined. Suggest rendering as no change unless URA/SLA announce a scheme. |
| `pasir_panjang_power_district` | announced | Site medium-confidence (reserve parcel adjacency to Labrador matches descriptions; verify with an OSM power=plant/historic tag). No future design exists. |
| `dover_medway` | planned | Location along Dover Rd confirmed; extent/homes/heights not. URA DMP2025 Greater one-north map or a GLS/BTO launch would fix it. Web search budget ran out before a 2026 status check. |
| `jld_former_hsr_jurong_country_club` | planned | Outline/area solid; no master plan massing exists publicly. A URA Draft Master Plan/UDG plan with block layout and height controls would raise confidence. |
| `tengah_brickland_district` | under_construction | Location now solid; district extent, block count and storeys est. HDB Brickland Weave site plan (HDB Flat Portal) would give blocks/storeys. |
| `tengah_town_centre` | planned | Site from MP2025 zoning beside the station is solid; no design or date. HDB Tengah Town Design Guide or a future HDB/URA announcement would fix massing. |
| `jrl_js2a_tengah_infill` | under_construction | Status solid; exact position est. along the JS2-JS3 segment. OSM viaduct geometry (railway=construction ways of the JRL) or the LTA station map would pin it. |
| `tengah_line_study` | study | Only the existence of studies is known. |
| `tengah_air_base_expansion` | under_construction | Footprint from OSM (good); contents unpublished by MINDEF (military). Current satellite imagery would show the pavement layout. |
| `former_jurong_bird_park_jurong_hill` | announced | Site/outline solid; no design so massing is a neutral est. A JTC master plan or GLS/IGLS release would fix it. |
| `maju_forest_sunset_way` | planned | Site and homes solid; layout and heights est. HDB's revised plan map on HDB InfoWEB / future BTO launch would fix it. |
| `jrl_west_coast_extension` | study | Only endpoints known; alignment, structure type and dates unpublished. |

Flagship designed items, where better sources would help most:

- **`new_science_centre`.** The design facts are verified: five interlocking orthogonal boxes, each oriented differently, 5 floors, 40 m, GFA 52,460 m², "monocle" windows, roof gardens, an observatory and a 30 m plaza to the lake. There is no dome and no "Infinite Loop" roof; the catalogue's form notes are wrong on both. The position, size and angle of each box are estimates, and a ZHA site plan would fix them.
- **`changi_t5`.** The overlapping curved "roof leaves" are confirmed by CAG. The plan comes from a mapper-drawn OSM polygon of about 1,232 x 800 m in an inverted-T at a bearing of 23°. Leaf count and heights (max about 40 m) are estimates. The superstructure award, still pending, would bring drawings.
- **`mbs_ir2`.** Safdie is confirmed as tower architect and Populous for the arena. The tower is 55 storeys, rotated 45°, with two curved wings and a "Skyloop" of stacked elliptical decks at about 245 m. The site is south-west of the existing towers (OSM way/1229470019), not east as the catalogue has it.
- **`skywaters_residences`.** 305 m and 63 storeys, with seven garden terraces cut into the tower. The catalogue's crown "sky forest" is not supported by any source.
- **`founders_memorial`.** Two 2-storey buildings on a shared basement, an amphitheatre and grassed slopes. The anchor is the URA civic parcel, which is probable but not confirmed by an official site plan.
- **`eastern_general_hospital`.** Not twin towers but a 9-storey (about 45 m) groundscraper on 6.8 ha. Its internal layout is estimated.
- **`rts_link_woodlands_north`.** A pier-supported concrete viaduct, 25 m above high water over a 75 m navigation span. It is not cable-stayed as the catalogue says.

### Zone notes: south

- super_nintendo_world_uss: no Singapore render or plot; the massing is generic SNW. Needs an RWS/Universal render or a URA approval.
- rws_waterfront_lifestyle: the hotel-ridge shape and sculpture position are estimates. Needs the Benoy site plan or a description of the Genting AR2025 cover render.
- alexandra_hospital_redevelopment: tower storeys and positions are unpublished. A DP Architects project page or a BCA approval would fix them. A 104 x 65 m hospital building is under construction in the NE 1.26 ha parcel (OSM way/1291003884).
- nuh_kent_ridge_redevelopment: no design; massing is indicative.
- harbourfront_centre_redevelopment: height (~155 m est.) and tower position are estimates. Needs Mapletree's render or approval.
- Greater Sentosa nodes (Imbiah Canopy, Sensorium, Island Heart, Brani West, Downtown South, islet boardwalk): forms are all estimates. Needs the SDC exhibition masterplan (Grant Associates zoning plan) and the Island Heart reclamation EIA.
- dover_medway: extent and homes figure unverified (search budget ran out). Needs the URA DMP2025 Greater one-north map.
- gillman_barracks_housing: built vs retained areas need the HDB revised-plan map (Oct 2026).
- BTO clusters: block positions within plots are estimates. HDB brochure site plans would fix them.

### Zone notes: farwest

- pacificlight_h2_plant: the exact Meranti Road plot is unknown. Figure 1 of the full EIA PDF (>10 MB, could not be fetched) would fix it.
- sembcorp_jurong_island_ccgt: two candidate plots, 830 m apart. Recent imagery or an OSM power=plant polygon would decide. Overpass was down or 429 for this session.
- keppel_sakra_cogen / ytl_powerseraya_h2_ccgt: the block position within each site and all stack/HRSG heights are est. (typical J/HA-class 1-on-1: HRSG ~38-40 m, stack ~60-70 m).
- tuas_port_phase3_4: the location is inferred from MP2025 zoning (port strip + reserve site, ~650 ha vs 536 ha arithmetic). An MPA phase map is needed.
- jurong_island_low_carbon_dc_park: both location and massing are est.
- new_western_island: the outline is my own convex hull (upper bound 4,354 ha). The MTI parliamentary reply on reclamation for the new western island, linked from gov.sg/ndr2026, was not read.
- Tuas Port fit-out (yard-block orientation, crane counts): copy Phase 1 from imagery.
- psa_supply_chain_hub_tuas: levels and height are est. (GFA 185,000 m2 on 13.9-18.6 ha).

### Zone notes: north

- woodlands_health_campus: **ward-tower storeys/heights are not published** in any source found. Heights est. ~75 m from GFA; OSM tags 7 levels on parts. Fix: WH "Vibrant Campus Handbook" PDF (429 during fetch), SkyscraperCenter or a photo count.
- woodlands_checkpoint_extension: deck count, roof form and BKE alignment est. Fix: ICA Jan 2024 artist's impression, or the 2023 EIA (CPG).
- rts_link_woodlands_north: the route is solid. The CIQ building footprint and height are est. (LTA says only "3 storeys aboveground"). The 'clasped hands' feature form is est. The catalogue's cable-stayed idea is wrong: it is a pier-supported concrete viaduct with no pylons.
- north_south_corridor: mid-route waypoints are est. because Overpass vertex fetches failed (429). The modeller should use OSM ways 139889916/750821501 (viaduct), 139889913/750821502 (at-grade) and 139889918/481614982/480260109/139727878 (tunnel). Viaduct height and width are est.
- woodlands_gateway, woodlands_waterfront_housing, kranji_racecourse_estate, sembawang_shipyard_redevelopment, kranji_wrp_redevelopment, kranji_nature_corridor: no designs exist. Massing is neutral est. on verified parcels.
- agri_food_innovation_park: AFIP identity of the OSM construction parcels near Kranji Close is inferred. The completion date is unknown.
- HDB estates (north coast, Sembawang North, Chencharu): block storeys are est. HDB BTO brochures would fix them.
- mandai_rainforest_resort: treehouse positions unknown. Fix: WOW site plan.

### Zone notes: changi

- changi_t5 (medium): the plan outline is a mapper-drawn OSM polygon (an inverted-T: south head house, ~90 m spine, 800 m cross pier), and heights and leaf count are estimates. MustShareNews says "T5A/T5B divided by Runway 2", which does not fit the geometry. Fix with CAG's "Annex B - T5 artist impressions" PDF or the superstructure tender drawings.
- changi_east_industrial_zone (low): location inferred. Fix with the MOT/CAG Changi East site plan or the URA MP2025 East map.
- long_island_east_coast (low): the 3 islands x ~266 ha outline is my construction. URA has published no final profile (Nov 2026). Fix with the URA Long Island concept map.
- tekong_south_civilian and tekong_undersea_tunnels (low): no maps exist yet.
- bayshore_sails_oasis_bto (low): storeys and Sails block count not published here. Fix with the HDB Nov 2026 brochures.
- changi_wrp_phase3_newater3 (low): expansion layout unknown. Fix with the PUB EIS site plan.
- cgh_capacity_expansion (low): form of the 160-bed works unpublished. Recommend no new mass.
- changi_southern_corridor and changi_east_urban_district (low): geometry estimated.

### Zone notes: northeast

- eastern_general_hospital: the podium/ward-block split is estimated. Needs a SingHealth render description or a BCA/URA plan. Storeys, floor area and site are solid.
- tampines_north_ith_parktown: block positions are estimated. Needs the developer site plan.
- paya_lebar_air_base_new_town and defu_neighbourhood: no masterplan exists, so all future massing is estimated. The "runway as green spine" idea appears only in the NUS concept (the SIA/SIP concept retains the runway); URA does not state it. Heritage terminal and control tower positions are estimated (Airport Road strip).
- pasir_ris_neighbourhood_3 and sungei_loyang_new_homes: boundaries unknown. Needs the HDB 23 Nov 2026 feedback map (the CNA page could not be fetched).
- seletar_aerospace_expansion: Bombardier and WingsOverAsia plots not located. Needs JTC plot addresses.
- cross_island_line_phase1: station points for Aviation Park, Pasir Ris East, Serangoon North and Tavistock are estimated (no worksite polygon found while geocoders were down). Elias on the CPE is also estimated.
- hougang_central_ith, punggol_regional_sports_centre, paya_lebar_quarter, punggol_northshore: programme, years and attribution need a search pass once the budget is available.
- PDD and SIT: the mapping of block names (T1-T8 / Towers 80-98 / W1-W6) to Overture footprints is estimated. Heights are anchored by SkyscraperCenter (T2 54.3 m/10 fl, T3 52.8 m/7 fl, SIT W3 56.7 m/12 fl).

### Zone notes: central_marina_kallang

- founders_memorial (low): the anchor parcel is inferred, and the ramp orientation and dimensions are estimates. Fix with the KKAA site plan or the official virtual tour.
- mbs_ir2 (medium): it's unclear which end of the plot holds the tower and which holds the arena, and the wing azimuth is estimated (site axis minus 45°). Fix with a Safdie site plan or URA approval drawings.
- ns_square (medium): all heights and the stage-deck size are estimates. Fix with a WOHA section or the ST March 2024 graphic.
- skywaters_residences (medium): tower footprint and terrace levels are estimates.
- kallang_new_indoor_arena, singapore_sports_school_kallang, marina_east_housing, nicoll_tanjong_rhu_housing, kampong_bugis_precinct (low): no designs exist, so massing is neutral and estimated.
- marina_centre_bay_east_bridge and bay_south_bay_east_bridge (low): alignments are estimates. Fix with tender drawings.
- marina_square_redevelopment: tower positions on the site are not published. The SGX announcement PDF renders should show them.

### Zone notes: central_city_north

- toa_payoh_integrated_development: the stadium position, stacked sports hall and library/polyclinic block are estimates. Needs a SportSG/MKPL site plan or the 2023 exhibition boards.
- pearls_hill_housing: block count, layout and the white-parcel site are inferred. Needs the HDB BTO brochure (site plan).
- ttsh_medical_tower: site and tower are inferred. Needs the 2025 artist's impressions or a site plan from NHG.
- scis_suss_rochor_campus, paterson_hub, newton_urban_village, bishan_subregional_centre: these are planning-stage, so the massing is a recommended neutral estimate. They need consultant designs or GLS site plans.
- sgh_outram_campus: heights are estimated from storeys, and the ECC tower/podium split and the whole Phase 2 complex are unknown.
- shaw_tower_redevelopment: sources give 154-200 m for the height; the 165 m figure and the tower position within the L-plot are estimates. CTBUH or the completed OSM building outline would fix this.
- guoco_midtown: Midtown Modern storeys need checking.
- river_valley_new_condos, farrer_park_bto: years and storeys mostly come from OSM. Each needs one developer/HDB lookup.

### Zone notes: west_jld_tengah

- new_science_centre: the five-box arrangement (sizes, angles, levels) is estimated. The published facts are 5 floors, 40 m, GFA 52,460 m2, monocle windows, roof gardens and the observatory. No "Infinite Loop" roof and no dome is described anywhere, so the catalogue's "domed observatory" is unverified. The fix is a ZHA/Archello site plan or current aerial imagery (the frame should be visible).
- jurong_gateway_hub_ith: the storeys (27 + 8) and the 90 m sky bridge are published. The tower position within the footprint and the metre heights are estimated. The fix is Aedas or SkyscraperCenter.
- jld_town_hall_link_white_site / jld_former_hsr_jurong_country_club / jld_integrated_tourism_development / tengah_town_centre: no designs exist, so these are white placeholder massings.
- tengah_general_community_hospital: the site is inferred and the layout estimated.
- tengah_brickland_district: block counts and storeys are not published. The HDB Brickland Weave site plan would fix this.
- tengah_forest_town: district boundaries are estimated. The HDB Tengah Town Design Guide PDF (>10 MB, could not be fetched) has them.
- tengah_air_base_expansion: MINDEF publishes nothing about what is being built. Use satellite imagery.
- jrl_js2a_tengah_infill: exact position estimated. OSM JRL viaduct geometry would fix it; Overpass timed out.

### Zone notes: west_other

- `maju_forest_sunset_way`, `former_jurong_bird_park_jurong_hill`, `jrl_west_coast_extension`, `clementi_forest`: no design, so all massing is a neutral estimate. HDB's revised plan map, a JTC master plan, or an LTA alignment would fix them.
- `bukit_timah_turf_city`: the oval's position and the height bands are estimates. The URA pr24-24 concept plan annex would fix them.
- `pandan_reservoir_floating_solar`: the array layout is an estimate. The PUB tender annex has a conceptual layout.
- `jurong_region_line`: viaduct deck width (9.5 m), rail height (12-15 m) and station heights are estimates. Only Toh Guan has height=20 in OSM.
- `hmgics_bulim`: storeys, opening date and track length are from memory and need checking.
- `dover_forest_ulu_pandan_bto`: block positions within the sites are estimates. The HDB site plans would fix them.
- Tooling: Overpass was unreachable for much of the session ("No route to host"). I took rail stations, depots and building tags from the local `osm_dl/Singapore.osm.pbf` with pyosmium (script at `work/west_other/scripts/railx.py`, output `work/west_other/rail_osm.json`). Other researchers can reuse that file for rail geometry.

