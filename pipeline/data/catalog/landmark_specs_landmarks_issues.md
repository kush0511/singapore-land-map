# Landmark specs: issues, corrections and gaps

Companion to `landmark_specs_landmarks.jsonl` (247 records: 205 catalogue landmarks + `changi_t1`–`changi_t4` split out of `changi_airport_terminals` + 37 proposed additions flagged `new_item: true`). Compiled 2 Dec 2026.

## Using the JSONL

- `anchor` is the OSM centroid of the main structure (6 dp). Each record also carries `catalog` (the items.csv values), `coord_delta_m` (anchor to catalog point) and `coord_flag` (true when over 75 m).
- Parts: `offset_m` = [east, north] metres of the part centre from the anchor. `z_m` = [bottom, top] metres above ground. `rotation_deg` = long-axis bearing clockwise from true north.
  - Repeated parts (Pinnacle towers, Supertrees, mosque domes, Dakota blocks…) carry `instances_offset_m`. Their `offset_m` is the mean of the instances.
  - `offset_m: null` (with `offset_note`) means the position was not determined. That applies to the pagodas at Shuang Lin and Kong Meng San, the Rochor Centre blocks, and district-type parts. Place these from OSM or imagery.
  - Sky bridges and stacked voids carry `z_levels_m`.
- Estimates are labelled "est." in notes, with the method used. `confidence` is given per field group.
- `model_class` is one of: hero_building, building, complex, bridge, tower_structure, sculpture, area, line, demolished_building. For `area` and `line`, draw the OSM boundary or route and model only the listed parts.
- OSM source: the BBBike Singapore extract of 28 Nov 2026 (public Overpass servers were overloaded). The extract stops at about lat 1.23. For Raffles Lighthouse, Kusu, Sisters', Lazarus, St John's and Semakau, the data came from Nominatim (≤1 req/s) plus small OSM API calls.
- The web-search budget ran out near the end. A few heights below are still estimates for that reason.

## 1. Coordinate errors (catalog point more than 75 m off; fix these in items.csv)

Genuine errors (the catalog point is not on the object):

| id | delta (m) | catalog lon, lat | corrected lon, lat (spec anchor) | note |
|---|---|---|---|---|
| tuas_port | 1870 | 103.61619, 1.24156 | 103.631264, 1.234099 | OSM Tuas Mega Port way/1004233257 |
| pasir_panjang_terminal | 1926 | 103.75782, 1.28044 | 103.774219, 1.274839 | catalog point is the W tip; relation/15401088 |
| semakau_landfill | 1348 | 103.76194, 1.20611 | 103.773594, 1.202755 | OSM landfill way/748561459 |
| tuas_second_link | 778 | 103.63313, 1.35085 | 103.627472, 1.354975 | catalog point is on the approach road; bridge way/1161929378 |
| bishan_amk_park | 776 | 103.83637, 1.36525 | 103.84293, 1.36286 | catalog point is the centroid of the west half only |
| sengkang_lrt | 638 | 103.90016, 1.39456 | 103.895322, 1.391465 | Sengkang station (hub of both loops) |
| tengeh_floating_solar | 325 | 103.64659, 1.34623 | 103.644525, 1.348297 | catalog point is on open water |
| dairy_farm_nature_park | 318 | 103.77075, 1.35927 | 103.773258, 1.360637 | |
| changi_naval_base | 279 | 104.02583, 1.32111 | 104.0259, 1.3186 | piers; base centroid 104.026782, 1.313362 |
| rifle_range_nature_park | 263 | 103.78471, 1.34641 | 103.782348, 1.346223 | |
| jurong_bird_park | 228 | 103.70703, 1.32101 | 103.706134, 1.31917 | catalog point is the car park |
| punggol_waterway_park | 218 | 103.90746, 1.40941 | 103.905558, 1.409874 | |
| windsor_nature_park | 194 | 103.82118, 1.35662 | 103.822873, 1.357042 | |
| sungei_buloh | 193 | 103.72429, 1.44494 | 103.725839, 1.445727 | keep the catalog point if it's only a visitor-centre marker |
| kranji_racecourse | 177 | 103.76418, 1.42206 | 103.7627, 1.422646 | grandstand (catalog point is inside the track oval) |
| chestnut_nature_park | 159 | 103.78047, 1.3773 | 103.779447, 1.3763 | |
| kusu_island | 153 | 103.8612, 1.22311 | 103.859837, 1.223299 | Da Bo Gong temple |
| coney_island | 143 | 103.92147, 1.40942 | 103.922596, 1.408805 | |
| night_safari | 137 | 103.789, 1.40135 | 103.787902, 1.401911 | |
| upper_seletar_rocket_tower | 133 | 103.80759, 1.40139 | 103.806598, 1.400721 | catalog point is the park, not the tower |
| jurong_lake_gardens | 132 | 103.72727, 1.33456 | 103.727754, 1.335647 | |
| dakota_crescent | 124 | 103.88371, 1.3064 | 103.884816, 1.306289 | surviving conserved blocks |
| reflections_keppel_bay | 124 | 103.81155, 1.26685 | 103.810441, 1.266913 | catalog point is on the clubhouse; anchor is the centre of the 6 towers |
| east_coast_park | 119 | 103.94136, 1.30762 | 103.94174, 1.306623 | Bedok Jetty |
| tuas_nexus | 116 | 103.64598, 1.28398 | 103.645743, 1.28296 | |
| pulau_bukom | 104 | 103.76749, 1.2321 | 103.768144, 1.232775 | |
| kranji_marshes | 88 | 103.73011, 1.41919 | 103.729321, 1.419296 | Raptor Tower at 103.728495, 1.416598 |
| kranji_war_memorial | 82 | 103.75804, 1.41906 | 103.758167, 1.418336 | memorial building |
| st_josephs_church_victoria_st | 71 (under threshold) | 103.8527, 1.2979 | 103.853101, 1.298396 | OSM does map the church (way/155986465); the catalog note is wrong |
| clarke_quay | 75 (borderline) | 103.846, 1.29002 | 103.845436, 1.290385 | centre of the five godown blocks |

Flagged only because of where the anchor was chosen; either point is acceptable:
- south_beach (107 m), expo_mrt (91 m), marina_bay_cruise_centre (75 m), emerald_hill (201 m, Peranakan Place vs the area centroid), jurong_island (463 m), pulau_ubin (455 m), paya_lebar_air_base (186 m), changi_beach_park (95 m), bidadari_park (197 m; the anchor is Alkaff Lake because the park boundary is not in the extract).
- Multi-tower complexes where the catalog point sits on one tower, 46–60 m off (no change needed): mbfc, asia_square, uob_plaza, one_raffles_place, guoco_tower, ioi_central_boulevard, raffles_hotel, parliament_house.

Line items: the catalog points for north_east_line, circle_line, downtown_line, thomson_east_coast_line (Woodlands North terminus, 13.7 km from mid-route), tuas_west_extension and singapore_cable_car (Faber Peak) are label points. Render these from the OSM route relations and ways listed in each record.

Changi: `changi_airport_terminals` (103.98541, 1.35458) sits between T2 and T3. The split records anchor as follows:

| terminal | lon, lat | OSM way |
|---|---|---|
| T1 | 103.990643, 1.36237 | way/26561741 |
| T2 | 103.98971, 1.354632 | way/173010412 |
| T3 | 103.985922, 1.355318 | way/173010413 |
| T4 | 103.983901, 1.338465 | way/409015814 |

`changi_airport_terminals` is now an `area` container that points to these. Its anchor is T2.

## 2. Year and status errors

| id | catalog | evidence | fix |
|---|---|---|---|
| national_gallery | 2015– | City Hall 1929 and Old Supreme Court 1939 stand throughout; 2015 is the gallery conversion and roof canopy | year_from 1929 for the buildings (or a structure_year field); 2015 is an event |
| singapore_art_museum_old | 1867–2017 | SAM left the building in 2019; the building (a National Monument) still stands | year_to blank, status existing (closed as SAM 2019) |
| dakota_crescent | 1958–2021 demolished | the central 6 blocks and Dove Playground were conserved (announced Dec 2017) and are in OSM | status existing (partly demolished c. 2017–21) |
| uob_plaza | 1995 | UOB Plaza One tower completed 1992; 1995 is completion of the complex | year_from 1992 |
| singapore_oceanarium | 2025 | S.E.A. Aquarium opened 22 Nov 2012 (building 2011); 2025 is the rebrand and expansion | year_from 2012, 2025 rename event |
| lian_shan_shuang_lin | 1908 | built 1902–1907 (founded 1898) | year_from 1907 |
| tanjong_pagar_terminal | –(none) | city terminal leases end 2027 (move to Tuas) | year_to 2027 (planned) |
| pasir_panjang_terminal | –(none) | consolidation into Tuas by the 2040s | year_to ~2040 (planned, low confidence) |
| old_national_stadium | –2010 | closed 30 Jun 2007; demolition 2010–11 | keep 2010 if year_to means physical removal |
| tanjong_pagar_railway_station | 1932–2011 closed | the building is conserved and being integrated into Cantonment MRT (CCL6, c. 2026) | keep the model after 2011 |
| bukit_timah_railway_station | 1932–2011 closed | the building stands, restored as a Rail Corridor node | keep the model after 2011 |
| kranji_racecourse | 2000–2024 | last race 5 Oct 2024; structures remain until site handover (~2027) | model until ~2027 |
| golden_mile_complex | under_construction | conservation refurbishment, plus the new 45-storey Aurea tower (late 2029) | status existing (refurbishment); Aurea is a project item |
| palawan_suspension_bridge | blank | no source found (likely 1990s–2000s) | leave blank / low confidence |
| pulau_bukom | "(Shell refinery)" | Shell sold Bukom to CAPGC (Chandra Asri–Glencore) in 2024–25 | rename to "Pulau Bukom (refinery)" |
| rainforest_wild | "Asia and Adventure East" | OSM names it "Rainforest Wild Adventure West"; ASIA opened 12 Mar 2025 | check the name |
| chinese_japanese_gardens | 1975– | closed Apr 2019 – Sep 2024 for rework | optional "under works" state |
| bishan_amk_park | 1988– | the river was naturalised in 2012 | straight concrete canal before 2012, meandering river after |
| science_centre (Jurong East) | – | closes when the new Science Centre opens (~2027, project `new_science_centre`) | year_to ~2027 once confirmed |
| funan | 2019 | the 1985 Funan Centre stood on the site until 2016 | add a pre-2016 massing (see §6) |
| capitol_singapore | 1930 | the 55 m Capitol Piazza / Eden Residences block only dates from ~2015 | stage the parts |
| asia_square / mbfc | 2011 / 2010 | Asia Square Tower 2 2013; MBFC Tower 3 2012, Marina Bay Suites 2013 | stage the parts |
| merlion | 1972 | statue moved ~120 m to its present promontory in 2002 | use the OSM position for 2003+ (correct in spec) |
| the 2026 MRT extensions | – | CCL6, DTL3e and TEL5 (Sungei Bedok) show as active in OSM Nov 2026 | confirm opening status for the 2025/2030 slices |

## 3. Height and fact corrections to items.csv

- reflections_keppel_bay: catalog 178 m. SkyscraperCenter gives 174 m for the 3 tall towers; the other 3 towers are 116 m.
- marina_one: catalog 225 m is unverified. OSM gives 207 m (office towers, crown parts 210 m) and 141 m for the residential towers. Suggest 210 m.
- skyville_dawson: catalog height is blank. CTBUH gives 148 m.
- civilian_war_memorial: catalog 61 m. OSM says 67 m and Wikipedia 70 m; the spec uses ~68 m.
- marina_bay_sands: catalog 207 m is the tip (OSM top of SkyPark). The towers are ~194 m and the SkyPark deck ~191–200 m. The spec gives both.
- guoco_tower: catalog 283.7 m is the roof; OSM tip is 290 m.
- axa_tower: a single cylinder, 234.7 m (demolished 2023); not twin towers.
- golden_mile_complex: Wikipedia's 89 m conflicts with 16 storeys; the spec uses ~58 m (est.).
- supreme_court_new: OSM's 28–30 m on the disc is wrong for a 9-storey building. No published height was found; est. ~60–65 m.
- singapore_land_tower (new item): 191 m as built; Wikipedia's list gives 213 m after the 2024 refurbishment. Verify before modelling after 2024.
- raffles_lighthouse: Wikipedia says the lantern is white; the catalog form_notes say black/red. Verify.

## 4. Duplicates and overlaps (time-exclusive pairs, not errors)

- the_float_marina_bay (2007–2023) → project `ns_square` (same site, 2027).
- axa_tower (1986–2023) → project `skywaters_residences` (same site, 2028).
- pearl_bank_apartments (1976–2020) → one_pearl_bank (2024); same coordinates by design.
- changi_budget_terminal (2006–2012) → changi_t4 (2017); same site.
- jurong_bird_park (1971–2023) → bird_paradise (2023, Mandai); the old site is project `former_jurong_bird_park_jurong_hill`.
- sentosa_musical_fountain (1982–2007) → Songs of the Sea (2007–2014) → wings_of_time (2014). The fountain site now lies under RWS.
- tiger_sky_tower / sentosa_merlion → skyhelix_sentosa (2021, new item) and project `sentosa_sensoryscape` (2022).
- jurong_lake_gardens contains chinese_japanese_gardens (the pagoda belongs to the latter).
- woodlands_checkpoint sits at the S end of johor_causeway; project `woodlands_checkpoint_extension` overlaps it.
- bukit_timah_railway_station is a node of project `rail_corridor`.
- jurong_rock_caverns lies under jurong_island and has nothing visible. Label only, or drop it.
- funan (2019) replaced Funan Centre (1985–2016); capitaspring (2021) replaced the Golden Shoe Car Park (1984–2017).
- upper_seletar_rocket_tower sits inside Upper Seletar Reservoir Park.
- changi_airport_terminals is now superseded by changi_t1–t4. Keep it only as a container or label.

## 5. Too small or obscure for map scale (marker, or exaggerated icon)

- **Tiny objects worth an exaggerated icon:** merlion (8.6 m), raffles_landing_site, cenotaph, toa_payoh_dragon_playground (12 m), botanic_gardens_bandstand (~9 m), upper_seletar_rocket_tower (18 m), raffles_lighthouse (29 m, 14 km offshore), sembawang_hot_spring.
- **Hidden under trees or no 3D form; marker only:** macritchie_treetop_walk, bukit_chandu, bukit_timah_summit (terrain only), sungei_road_market (no structures), padang (flat field plus two clubhouses), fort_canning (model the hill and the Fort Canning Centre barracks; the 13 m gate is a marker).
- **Small buildings (simple extrusion):** house_of_tan_teng_niah, koon_seng_shophouses, haji_lane_kampong_glam, armenian_church, peranakan_museum, indian_heritage_centre, hajjah_fatimah_mosque, changi_chapel_museum, changi_prison_gate, bukit_timah_railway_station, cavenagh_bridge, clifford_pier.
- **Generic blocks of little aerial interest (OSM extrusion is enough):** mustafa_centre, tekka_centre, chinatown_complex, nus_university_cultural_centre, singapore_discovery_centre, tuas_desalination (location unverified).
- **Forest patches with nothing to model:** thomson_nature_park, windsor_nature_park, chestnut_nature_park, rifle_range_nature_park.
- **Demolished and minor:** escape_theme_park, underwater_world, sentosa_musical_fountain, wings_of_time (a set on the beach).
- **Low-rise districts (texture or district treatment, not hero models):** tiong_bahru_estate, chinatown_shophouses, emerald_hill, kampung_lorong_buangkok, boat_quay.

## 6. Missing landmarks

### 6a. Researched additions (full records in the JSONL, `new_item: true`)

| pri | id | name | category | lon, lat | years | height m | class | why |
|---|---|---|---|---|---|---|---|---|
| P1 | `anderson_bridge` | Anderson Bridge | heritage | 103.853001, 1.287283 | 1910– | 12 | bridge | Three white steel arch trusses at the mouth of the Singapore River beside the Fullerton; part of the Singapore River Bridges national monument (2019); visible at map scale |
| P1 | `east_west_line` | East-West MRT Line (EWL) | transport | 103.742294, 1.333108 | 1987– |  | line | Longest MRT line, mostly elevated across Jurong, Clementi, Bedok, Tampines and to Changi Airport; only its 2017 Tuas West Extension is catalogued. |
| P1 | `jurong_town_hall` | Jurong Town Hall (Trade Association Hub) | heritage | 103.741853, 1.328743 | 1974– | 50 | building | National Monument (2015) and symbol of Singapore's industrialisation; ship-like brutalist building with a 50 m clock-tower 'mast' at Jurong Lake District. |
| P1 | `millenia_centennial_towers` | Millenia Singapore (Millenia Tower, Centennial Tower, Conrad Centennial, Millenia Walk) | cbd_tower | 103.860301, 1.292631 | 1996– | 223 | complex | Kevin Roche's Marina Centre office pair (223 m Millenia Tower with pyramid top) plus Philip Johnson's pyramid-roofed Millenia Walk; frames the Marina Centre skyline next to Suntec |
| P1 | `north_south_line` | North-South MRT Line (NSL) | transport | 103.849523, 1.370080 | 1987– |  | line | Singapore's first MRT line; its long elevated viaducts through Ang Mo Kio-Yishun-Woodlands-Jurong are major visible structures (NEL/CCL/DTL/TEL are already catalogued). |
| P1 | `one_raffles_quay` | One Raffles Quay | cbd_tower | 103.852123, 1.281499 | 2006– | 245 | complex | Front-row Marina Bay CBD twin towers (245 m North Tower) in the skyline line-up between Ocean Financial Centre and MBFC |
| P1 | `parkview_square` | Parkview Square | cbd_tower | 103.857562, 1.300207 | 2002– | 144 | hero_building | Art Deco 'Gotham City' tower in dark granite and bronze with statues on the crown; one of the most recognisable buildings in Bugis/Beach Rd |
| P1 | `resorts_world_sentosa` | Resorts World Sentosa (hotels, casino, Forum) | hotel_retail | 103.819561, 1.255479 | 2010– | 64 | complex | The biggest built mass on Sentosa's north shore and Singapore's second integrated resort; missing while its parts (USS, Oceanarium) are catalogued. |
| P1 | `the_gateway` | The Gateway (East and West) | cbd_tower | 103.859110, 1.298589 | 1990– | 150 | complex | I.M. Pei's twin trapezoidal 'knife-edge' towers on Beach Road; look paper-thin from certain angles |
| P1 | `wheelock_place` | Wheelock Place (LANDMARK Orchard from Nov 2026) | hotel_retail | 103.830642, 1.304662 | 1993– | 100 | building | Kisho Kurokawa's Orchard Rd tower with a conical/pyramidal top and a glass cone entrance; renamed LANDMARK Orchard in Nov 2026 |
| P2 | `alexandra_arch_forest_walk` | Alexandra Arch and Forest Walk (Southern Ridges) | leisure | 103.802501, 1.280128 | 2008– |  | bridge | Second Southern Ridges icon after Henderson Waves (catalogued): a leaf-shaped tilted arch bridge plus a 1.3 km elevated steel walkway through the canopy. |
| P2 | `bukit_brown_cemetery` | Bukit Brown Cemetery | heritage | 103.825593, 1.337549 | 1922– |  | area | One of the largest Chinese cemeteries outside China (~100,000 graves) and a heritage flashpoint after Lornie Highway cut through it (2010s). |
| P2 | `bukit_panjang_lrt` | Bukit Panjang LRT (BPLRT) | transport | 103.763095, 1.377918 | 1999– |  | line | Singapore's first LRT (Sengkang and Punggol LRT are catalogued, BPLRT is not); slender fully elevated loop through Bukit Panjang. |
| P2 | `cathay_building` | Cathay Building / The Cathay | heritage | 103.847707, 1.299533 | 1939– | 83.5 | building | Singapore's first skyscraper (1939, 83.5 m to water tower, Frank Brewer); demolished 2003 except its facade, now fronting The Cathay (2006) at Handy Rd/Dhoby Ghaut |
| P2 | `changi_exhibition_centre` | Changi Exhibition Centre | infrastructure | 104.022209, 1.364059 | 2008– | 25 | building | Home of the Singapore Airshow; a large single hall on the Changi East reclamation next to the airfield. |
| P2 | `conference_hall_trade_union_house` | Singapore Conference Hall (and Trade Union House) | heritage | 103.848995, 1.276169 | 1965– | 22 | building | Modernist 1965 hall by Malayan Architects Co-Partnership with a big cantilevered V-roof; national monument 2010; one of few old buildings left on Shenton Way |
| P2 | `elgin_bridge` | Elgin Bridge | heritage | 103.849314, 1.289057 | 1929– | 8 | bridge | 1929 concrete arch bridge linking North and South Bridge Roads; part of the Singapore River Bridges national monument |
| P2 | `esplanade_bridge` | Esplanade Bridge | transport | 103.854110, 1.287986 | 1997– | 8 | bridge | 260 m multi-arch road bridge across the river mouth in front of the Merlion; the foreground of the classic Merlion-MBS view |
| P2 | `fullerton_bay_hotel` | The Fullerton Bay Hotel (with Customs House) | hotel_retail | 103.853528, 1.283277 | 2010– | 25 | building | Glass hotel on the water at Collyer Quay beside Clifford Pier; with Customs House forms the bay edge in front of the CBD |
| P2 | `jubilee_bridge` | Jubilee Bridge | modern_icon | 103.854448, 1.287964 | 2015– | 8 | bridge | SG50 pedestrian bridge (2015) curving alongside Esplanade Bridge on the bay side, linking Merlion Park and the Esplanade |
| P2 | `keppel_bay_bridge` | Keppel Bay Bridge | transport | 103.814048, 1.263988 | 2008– |  | bridge | Singapore's longest cable-stayed bridge (250 m), linking Keppel Island to Reflections at Keppel Bay (catalogued) - a distinctive inclined pylon at the harbour mouth. |
| P2 | `kranji_dam_reservoir` | Kranji Dam and Reservoir | infrastructure | 103.740090, 1.438675 | 1975– |  | area | Large dammed estuary reservoir in the north-west (Kranji Marshes and War Memorial are catalogued); the 648 m dam is a visible straight line on the Johor Strait. |
| P2 | `kranji_radio_masts` | Kranji transmitting station mast field (former BBC Far Eastern Relay Station) | infrastructure | 103.731892, 1.422649 | 1978–2023 |  | area | Field of ~18 tall shortwave antenna towers that dominated the Kranji skyline for 45 years; closed July 2023 with demolition announced - relevant for 2003-2019 snapshots. |
| P2 | `macdonald_house` | MacDonald House | heritage | 103.846146, 1.299219 | 1949– | 40 | building | Red-brick 1949 office block on Orchard Rd (site of the 1965 Konfrontasi bombing); national monument 2002 |
| P2 | `macritchie_reservoir` | MacRitchie Reservoir (and Peirce reservoirs) | nature | 103.824389, 1.345013 | 1868– |  | area | Singapore's oldest reservoir and the heart of the Central Catchment; only the TreeTop Walk is catalogued. Lower and Upper Peirce reservoirs adjoin to the north. |
| P2 | `marina_centre_hotels` | Marina Square and Marina Centre hotels (Pan Pacific, Parkroyal Collection Marina Bay, Mandarin Oriental, Ritz-Carlton Millenia) | hotel_retail | 103.857498, 1.291245 | 1986– | 140 | complex | John Portman's 1986-87 Marina Square mall with its three atrium hotels, plus the 1996 Ritz-Carlton; the large low-rise/mid-rise mass between Esplanade and Suntec |
| P2 | `one_fullerton` | One Fullerton | hotel_retail | 103.853976, 1.285790 | 2000– | 12 | building | Low glass waterfront pavilions along Collyer Quay right behind the Merlion; frames the Merlion park in every aerial view |
| P2 | `pulau_seraya_chimneys` | Pulau Seraya Power Station chimneys (Jurong Island) | infrastructure | 103.726917, 1.278989 | 1988– | 182 | tower_structure | Row of three 182 m chimneys on Jurong Island's east end - the tallest structures in the west, seen from West Coast/Pasir Panjang and the southern islands. |
| P2 | `school_of_the_arts_sota` | School of the Arts (SOTA) | education | 103.848691, 1.299388 | 2010– | 50 | building | WOHA's green-walled arts school at Prinsep St/Zubir Said Dr, a notable tropical-modern building opposite the Cathay |
| P2 | `senoko_power_station_chimney` | Senoko Power Station chimney | infrastructure | 103.797459, 1.464725 | 1976– | 182 | tower_structure | Its 182 m concrete chimney is the tallest structure in northern Singapore and a landmark seen from Woodlands and Johor. |
| P2 | `sentosa_cove` | Sentosa Cove (residential marina) | residential_icon | 103.840500, 1.242500 | 2006– | 50 | area | Only place in Singapore where foreigners may buy landed homes; a reclaimed marina waterfront of villas and low condos on Sentosa's east end - a distinct land shape visible on the map. |
| P2 | `singapore_expo` | Singapore EXPO (Changi) | culture | 103.960060, 1.335105 | 1999– | 30 | complex | Singapore's largest exhibition centre: a 1.2 km row of big-roofed halls beside the catalogued Expo MRT station; large at map scale. |
| P2 | `singapore_land_tower` | Singapore Land Tower | cbd_tower | 103.852019, 1.284714 | 1980– | 213 | building | 1980 Raffles Place tower (190+ m), one of the old CBD skyline anchors beside the Fullerton/Clifford Pier |
| P2 | `skyhelix_sentosa` | SkyHelix Sentosa | leisure | 103.817612, 1.254957 | 2021– | 35 | tower_structure | Sentosa's current vertical attraction on Imbiah hill (successor in role to the demolished Tiger Sky Tower and Sentosa Merlion). |
| P2 | `st_johns_island` | St John's Island | nature | 103.848634, 1.218671 | – |  | area | Largest of the Southern Islands near Lazarus/Kusu (both catalogued); former quarantine station (1874) with colonial barrack buildings and the Marine Aquaculture Centre. |
| P2 | `the_concourse_beach_rd` | The Concourse (Beach Road) | cbd_tower | 103.862646, 1.301075 | 1994– | 175 | complex | Paul Rudolph's 175 m 'tropical skyscraper' with saw-tooth octagonal plan and stepped crown, opposite Nicoll Highway MRT; still standing (no demolition found) |
| P2 | `toa_payoh_lookout_tower` | Toa Payoh Town Park Look-Out Tower | heritage | 103.847597, 1.330765 | 1973– | 27 | tower_structure | URA-conserved 1970s HDB-era icon of Singapore's first satellite town park (pairs with the catalogued Toa Payoh Dragon Playground). |

### 6b. Further candidates (not researched in depth; name, location, note)

| pri | name | lon, lat (OSM or est.) | years | note |
|---|---|---|---|---|
| 2 | Funan Centre (pre-2016 massing) | 103.84995, 1.29131 | 1985–2016 | Predecessor on the `funan` site; boxy 8-storey IT mall. Needed for the 2003–2014 snapshots. |
| 2 | Golden Shoe Car Park | ~103.8501, 1.2842 (CapitaSpring site) | 1984–2017 | Predecessor of CapitaSpring; ~10-storey car park with hawker centre. |
| 2 | Church of Saints Peter and Paul | 103.85129, 1.297893 (way/155986468) | 1870– | Gothic church with spire beside the old SAM. |
| 2 | Sri Thendayuthapani (Chettiar) Temple, Tank Rd | ~103.8429, 1.2939 (est.) | 1859/1984– | Large gopuram and modern hall; Thaipusam endpoint. |
| 2 | Central Sikh Temple, Towner Rd | ~103.8580, 1.3213 (est.) | 1986– | Large white dome; prominent near Boon Keng. |
| 3 | Masjid Malabar, Jalan Sultan | ~103.8617, 1.3043 (est.) | 1963– | Blue-and-gold tiled mosque near Hajjah Fatimah. |
| 3 | Kwan Im Thong Hood Cho Temple, Waterloo St | ~103.8530, 1.3011 (est.) | 1884/1982– | Busiest Chinese temple; small. |
| 3 | Sakya Muni Buddha Gaya (Temple of 1000 Lights) | ~103.8555, 1.3141 (est.) | 1927– | Small; marker. |
| 3 | Maghain Aboth Synagogue | ~103.8504, 1.2975 (est.) | 1878– | Small; marker. |
| 3 | Gedung Kuning | ~103.8593, 1.3022 | 1850s– | Yellow mansion beside the Malay Heritage Centre. |
| 3 | Raffles statue (Empress Place) | ~103.85148, 1.28799 | 1887 (moved 1919) | Dark bronze original, in front of Victoria Theatre. |
| 3 | Lim Bo Seng Memorial / Tan Kim Seng Fountain (Esplanade Park) | ~103.8535, 1.2895 | 1954 / 1882 | Small; markers. |
| 2 | Changi Point Ferry Terminal | 103.9876, 1.390898 (way/174718382) | 1970s– | Bumboat jetty to Pulau Ubin. |
| 2 | Bedok Reservoir | 103.926329, 1.340041 (relation/19910221) | 1986– | Large reservoir park (~2.4 × 1.7 km). Base-map water feature. |
| 2 | Lower and Upper Peirce reservoirs | see `macritchie_reservoir` record | 1910s / 1977– | Base-map water; the dams are the only structures. |
| 2 | Bukit Batok Memorial (Syonan Chureito site) and transmitter towers | ~103.766, 1.347 (est., unverified) | 1942 / 1970s– | Hilltop steps; tall broadcast masts visible from afar. |
| 3 | Faber Peak (Mount Faber summit station) | 103.819462, 1.271215 | 1974– | Covered by `singapore_cable_car` (catalog point). |
| 3 | Changi Airport Skytrain | relation/2313372 | 1990– | Elevated people-mover T1–T3 through Jewel; part of the terminal records. |
| 2 | Former Paya Lebar Airport terminal | ~103.9015, 1.3533 (way/543731772, way/1304768091) | 1955– | Heritage terminal inside the air base; matters for the post-2030s redevelopment. |
| 3 | The Scotts Tower / Scotts Square | 103.8331, 1.3058 (way/1548787688, h 159.4) | 2011/2016– | Orchard skyline filler. |
| 3 | Robinson Tower, Guoco Midtown, Hong Leong Building | CBD / Beach Rd | various | Generic OSM extrusions suffice (OSM has heights). |
| 3 | Tuas Power Station chimneys | ~103.62, 1.29 (unverified) | 1999– | Tall stacks in the far west; see `pulau_seraya_chimneys` and `senoko_power_station_chimney`. |
| 3 | Bukit Timah steel truss rail bridge | ~103.7735, 1.3395 (est.) | 1932– | Part of project `rail_corridor`. |
| 3 | OCBC Arena, OCBC Aquatic Centre, Kallang Wave Mall | Sports Hub | 2014– | Included as a podium/neighbours part in `national_stadium`; split them out if the Sports Hub is a hero model. |
| 3 | Bay East Garden | ~103.871, 1.290 | 2011– | Mostly flat garden; project `bay_east_garden_expansion` exists. |

Not added: Mandai Rainforest Resort, RWS 2.0, the new Science Centre, Aurea and the RTS Link, which are already, or belong as, `kind=project` items.

## 7. Weak spots needing imagery or source checks

- **Positions undetermined (offset null):**
  - Lian Shan Shuang Lin pagoda and Kong Meng San pagoda.
  - Rochor Centre block layout (demolished, no OSM).
  - Goodwood Park Tower Wing (est. +40 m E).
- **Locations low confidence:**
  - tuas_desalination (SingSpring; the plant is not identified in OSM).
  - changi_prison_gate (gate orientation and position).
  - jurong_rock_caverns (underground).
  - old_national_library (demolished 2004–05; needs a 2003 aerial).
  - sentosa_musical_fountain.
  - sentosa_monorail (route reconstructed; no OSM).
- **Heights estimated on iconic items:**
  - ArtScience Museum (~60 m tip; OSM models the petals only to 26 m).
  - Parliament House, National Museum dome, Ngee Ann City (128 m, single source), Singapore Oceanarium.
  - Supreme Court disc.
  - Helix Bridge (~16 m).
  - Gopurams of Sri Mariamman (5 vs 6 tiers disputed) and Sri Veeramakaliamman.
  - Spires of Good Shepherd, St Joseph's and Armenian Church; Hajjah Fatimah minaret.
- **Parts inferred from OSM outlines without imagery:**
  - Changi T1 and T2 pier layout.
  - Ocean Financial Centre crown.
  - Victoria Theatre tower positions.
  - Singapore Flyer support legs; the Float platform position.
- **New items with estimated heights:** RWS hotels, the Marina Centre hotels, Wheelock Place, SOTA, the Conference Hall, Keppel Bay Bridge pylon, Kranji radio masts, Expo halls, MRT viaduct and station styles.
- **Supertree Grove:** OSM gives 36–45 m for the 11 smaller trees, but the published range is 25–50 m. The record carries per-tree OSM positions and heights.
