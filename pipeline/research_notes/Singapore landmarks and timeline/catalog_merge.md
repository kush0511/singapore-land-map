# Catalogue merge: items.csv and timeline_v2.csv

Merge date 2026-12-02. Inputs: `data/catalog/landmarks.csv` (141), `data/catalog/projects.csv` (150), `data/catalog/timeline.csv` (253). Outputs: `data/catalog/items.csv` (350 items) and `data/catalog/timeline_v2.csv` (320 events). The three input files are unchanged.

Rebuild: `uv run -q --python 3.12 --with pandas python -I scripts/catalog_merge/build.py "<ROOT>"`. The folder also holds `new_items.py` (the 67 added rows) and the cached Wikipedia/Wikidata (`wp.json`) and OSM Nominatim (`nom.json`, `nom2.json`) lookups, so a rebuild needs no network.

## What is in items.csv?

### Takeaway
There are 350 items, one per thing that should get its own map icon: 206 `landmark` and 144 `project`. The count is 141 landmarks plus 150 projects, minus 8 duplicates, plus 67 new rows. Every row has coordinates, a confidence flag, `form_notes` and at least one source URL.

### Counts
- **By kind and status**
  - landmark: existing 177, demolished 14, completed_recently 7, closed 6, under_construction 2
  - project: under_construction 58, planned 40, announced 25, completed_recently 21
- **By category.** The two input vocabularies are kept as they were, so the column mixes landmark-style and project-style categories.
  - Landmark rows: heritage 37, religious 15, leisure 19, culture 13, modern_icon 13, cbd_tower 13, residential_icon 12, hotel_retail 10, nature 23, transport 22, infrastructure 16, sport 6, education 4, civic 3
  - Project rows: housing 26, transport 20, infrastructure 16, mixed_use 14, nature 12, landmark 12, district 10, health 9, sport 6, airport 5, culture 4, reclamation 4, education 3, civic 2, port 1
- **Coordinate confidence** (first word of `coord_confidence`): high 137, medium 133, low 80.

### Conventions
- **`year_from`** is the first year an item should appear on the map.
  - Landmarks use the year they opened. A historic decade such as "1860s" maps to the decade's start year, and the summary says so.
  - Projects use the expected completion year. For a range, the first year is used. A decade uses mid-decade: "2030s" becomes 2035, and "early/mid/late 2030s" become 2031/2035/2038. Each converted value is noted in `summary` as `[year_from … parsed from completion '…']`.
  - `year_from` is blank for 46 rows: undated plans ("decades", "after 2028 (no date)", no completion given) and four natural features (Pulau Ubin, Bukit Timah summit, Palawan bridge, Lazarus Island).
  - Override: `rail_corridor` uses 2011, when the former KTM line first opened to walkers. Its project completion range, 2023-2027, covers the upgrading works.
- **`year_to`** is filled only for `demolished` and `closed` items. It stays blank for buildings that still stand, even where a use ended. Example: the Old Kallang Airport terminal stopped being an airport in 1955, which the summary records.
- **`status`.** `completed_recently` now means the same thing for both kinds: standing and opened in 2023 or later. Seven landmark-kind rows are `completed_recently`: Bird Paradise, the Oceanarium, Rainforest Wild, Bidadari Park, Tekong polder, One Pearl Bank and IOI Central Boulevard.
- **`replaces`** holds item ids only, and only where the successor stands on the predecessor's site:
  - kranji_racecourse_estate → kranji_racecourse
  - former_jurong_bird_park_jurong_hill → jurong_bird_park
  - national_stadium → old_national_stadium
  - sentosa_sensoryscape → sentosa_merlion
  - ns_square → the_float_marina_bay
  - skywaters_residences → axa_tower
  - one_pearl_bank → pearl_bank_apartments
  - city_terminals_waterfront → tanjong_pagar_terminal
  - paya_lebar_air_base_new_town → paya_lebar_air_base
  - sentosa_island_heart_people_mover → sentosa_express
  - north_south_corridor → rochor_centre

  The projects file's free-text "replaces" (the previous site use) is kept at the end of `summary` as "Site before: …".
- **`source_urls`** are separated with ` | `, as in the timeline. `summary` holds the landmark's `why_iconic` or the project's `description`.
- **Umbrella and part rows** are kept, as the projects notes intended. Examples: the Mandai rejuvenation alongside the Zoo, Bird Paradise and other parks; Punggol Digital District alongside the SIT campus; Tengah Forest Town alongside its centres; Jurong Lake District alongside its sites. Draw an umbrella as an outline or label and its parts as icons.

## Which records were deduplicated?
Eight project rows were folded into the matching landmark row. The landmark id was kept, sources were combined, and the project's description was appended to `summary` after "Project record (…)":

| project id | kept as | resulting status |
|---|---|---|
| bird_paradise | bird_paradise | completed_recently (2023) |
| singapore_oceanarium | singapore_oceanarium | completed_recently (2025) |
| tuas_nexus | tuas_nexus | under_construction, year_from 2027. PUB says it will be "operational in 2027"; no source found saying it operates now. |
| golden_mile_singapore | golden_mile_complex | under_construction (conserved; reopens 2029-30 with the Aurea tower); year_from 1973, year_to blank |
| rainforest_wild_adventure | rainforest_wild | completed_recently (2025) |
| jurong_lake_gardens_chinese_japanese | chinese_japanese_gardens | existing (1975; reopened 2024) |
| tuas_port | tuas_port | existing (2021). Later phases are separate rows. |
| singapore_art_museum_bras_basah | singapore_art_museum_old | closed 2017; redevelopment has no date |

These were deliberately kept separate: kranji_racecourse and kranji_racecourse_estate (linked by `replaces`); science_centre and new_science_centre (different sites); changi_airport_terminals and changi_t2_expansion; sentosa_merlion and sentosa_sensoryscape; woodlands_checkpoint and woodlands_checkpoint_extension; jurong_bird_park and former_jurong_bird_park_jurong_hill.

## What was added?

### Takeaway
67 new rows: 65 landmark-kind and 2 projects (NS Square and Skywaters). Coordinates come from OSM Nominatim and Wikipedia/Wikidata.
- `high`: an OSM object for the named feature that agrees with Wikidata/Wikipedia within 150 m.
- `medium`: one source only, or a representative point.
- `low`: an estimate.

The text after the confidence word in `coord_confidence` records the source and the distance between the two sources.

### Requested omissions (all 16 added)
- **NUS.** Represented by the University Cultural Centre (opened 5 Sep 2000), chosen over Yusof Ishak House as the more recognisable building. No architect was found.
- **Other requested rows:**
  - SGH Bowyer Block clock tower (1926)
  - Masjid Jamae (1830s)
  - St Joseph's Church, Victoria St (1912)
  - Sri Srinivasa Perumal Temple (1855; gopuram 1966)
  - Capitol Theatre / Capitol Singapore (1930)
  - The Cenotaph (1922)
  - Former Ford Factory (1941)
  - Changi Chapel and Museum (2001)
  - East Coast Park, with the point at Bedok Jetty
  - Punggol Waterway Park (2011)
  - Seletar Airport (1928) and its 2018 terminal
  - Jurong Hill Lookout Tower (c. 1970; the hill has been closed for works since Oct 2023)
  - Upper Seletar "rocket" tower (c. 1969, unverified)
  - Escape Theme Park (2000 to 26 Nov 2011, site absorbed by Wild Wild Wet)
  - Sentosa Monorail (1982 to 2005)

### Other omissions found
- **Islands and parks:** Sisters' Islands, Lazarus Island, Labrador Nature Reserve, Changi Beach Park, Jurong Lake Gardens (Lakeside, 2019)
- **History and heritage:** Reflections at Bukit Chandu, Singapore Discovery Centre, Raffles' Landing Site, Emerald Hill, Old Changi Prison gate, Kong Meng San monastery, NTU Chinese Heritage Centre
- **Districts, markets and shops:** Haji Lane (Kampong Glam), Tekka Centre, Chinatown Complex, Ngee Ann City, Mustafa Centre, Indian Heritage Centre (2015)
- **Marina Bay:** NS Square (2027), Skywaters Residences (305 m, 2028, on the AXA Tower site), IOI Central Boulevard Towers (2024, 237.9 m)
- **Other:** One Pearl Bank (2024), Wings of Time (2014, still running in 2026), Sembawang Hot Spring Park (2020)

The brief also listed Kusu Island, the Gardens by the Bay domes, Clarke Quay, Tangs and ION. These were already in landmarks.csv.

### Things the timeline referred to that had no item
- **Transport and port:** Marina Bay Cruise Centre, Changi Budget Terminal (2006-2012), Sentosa Express, Paya Lebar Air Base, the Tanjong Pagar/Keppel city container terminals (1972)
- **Parks:** River Wonders, Dairy Farm, Bishan-Ang Mo Kio Park, Coney Island, Kranji Marshes, Thomson, Windsor, Chestnut, Rifle Range, Bidadari Park
- **Infrastructure and defence:** SingSpring desalination plant, Changi Naval Base, Jurong Rock Caverns, Tekong polder
- **Rail lines,** drawn as lines with a representative point: NEL, CCL, DTL, TEL, Sengkang LRT, Punggol LRT, EWL Tuas West Extension
- **Lost places:** Sungei Road Thieves' Market

## How well do timeline links resolve now?

### Takeaway
Before the merge, 57 of the 241 timeline rows that had links contained at least one id found in landmarks.csv or projects.csv. That was 60 of 290 link tokens; the brief quoted 39, which was probably counted before the last landmarks update. After the merge, 202 of the 231 place-based original events link to at least one item (87%). Counting the 67 added events, 269 of 298 pinned events are linked (90%).

### How links were rebuilt
- **Order of precedence.** A per-event override was applied first. Otherwise each old link token was mapped to an item id, for example `universal_studios_singapore` → `universal_studios`, `changi_east_t5_3rs` → `changi_t5;changi_3rs`, `gardens_by_the_bay` → the three Gardens rows.
- **Fuzzy pass.** A name-token and proximity check (under 600 m, sharing a distinctive name word with the title) added two links: Botanic Gardens UNESCO → bandstand, and Pearl Bank demolition → One Pearl Bank.
  - A looser first version matched generic place words such as "Sentosa", "Marina" or "Tengah" and gave many false links. Those words are now excluded.
  - Every link in the final file was reviewed by hand.
- **`links` and `item_ids`.** Both hold the same semicolon-separated item ids.
- **`site_ids`** is an extra column. It keeps the old tokens that point into `data/sites_inventory.csv`, so the reclamation and land-use cross-references survive.
- **`pin`.** 0 for the 22 national events at the island centroid, whose links are left empty; 1 otherwise.
- **`added_in_merge`.** 1 marks the new events.

### Lifecycle events added (67)
- Every item with `year_from` or `year_to` in 2003-2027 now has a linked event in that year, with two exceptions:
  - `sit_punggol_campus` (year_from 2024) is matched by the existing 2025 opening event.
  - `sembawang_north_housing` and `tengah_brickland_district` have only decade-level dates ("2020s"), so a dated event would invent precision. They were skipped.
- **65 generated events.** Each reuses the item's coordinates and source URLs.
  - Dates are year-only unless sourced: Wikidata or item notes for Tiger Sky Tower, Sentosa Musical Fountain, Escape, Indian Heritage Centre, Rainforest Wild and Sembawang Hot Spring; projects notes for Keppel Sakra (May 2026) and Sembcorp (Oct 2026).
  - Future completions are titled "(target)".
  - Parc Point (Tengah) is recorded as opened in 1Q 2026, per HDB and a site report found by search.
- **2 manual events:** the old Changi Prison demolition (2004, gate kept) and the Capitol Theatre reopening (2015).

## Verification of post-mid-2026 facts
These were checked by web search on 2026-12-02:
- Tuas Nexus: still "operational in 2027" (PUB).
- NS Square: completion planned for 2027. No 2026 progress report was found.
- Skywaters: 2028, 305 m and 63 floors. CTBUH lists 299.7 m.
- IOI Central Boulevard: completed 2024.
- Wings of Time: still operating in 2026, per ticket listings only.
- Parc Point: opened 1Q 2026.

The other 2026 dates come from the projects and timeline notes, which were verified when those files were built.

## Remaining gaps
- **29 place-based events still have no item.** They are land-use or road events with no icon-worthy object:
  - Reclamation (7): Tekong/Tuas ITLOS case (2003, 2005), Changi East reclamation (2004) and its MP2008 zoning, Tuas View, Northern Tuas Basin (two events), Changi Bay sea zoning
  - Land deals and policy (12): Raffles Country Club (three events), Lim Chu Kang (five events), GSW/Changi coastal barriers, Mandai Executive Golf closure, Prime Location Housing launch (2021), Lakeview/Shunfu BTOs
  - Roads (4): KPE, MCE, Bukit Brown/Lornie (two events)
  - Rail and air (5): EWL Joo Koon extension (2009), Marina South Pier station, Ten Mile Junction closure, Canberra station, Pulau Sudong runway

  Adding the EWL/NSL, Bukit Panjang LRT, KPE/MCE and Lornie Highway as line items would close the transport ones.
- **Changi terminals.** T1-T4 remain one row (`changi_airport_terminals`, 1981). The T3 (2008) and T4 (2017) openings link to it, so the map cannot show T3 or T4 appearing in their own years without splitting the row.
- **Unverified facts in the new rows.** Each is flagged in its `summary`:
  - construction years for the Upper Seletar rocket tower (c. 1969) and Jurong Hill tower (c. 1970)
  - Labrador Battery dates
  - opening years for East Coast Park and Changi Beach Park (both "1970s")
  - Haji Lane and Emerald Hill dates (c. 1900)
  - St Joseph's Church (1912) and the NTU Chinese Heritage Centre (1955)
  - architects for UCC and One Pearl Bank (left blank)
- **Form notes.** The new rows' form notes are written from general knowledge, like the landmark notes. Check them against photos, especially UCC, Marina Bay Cruise Centre roof, Wings of Time set, Singapore Discovery Centre and IOI Central Boulevard.
- **Low-confidence coordinates for new rows:** Sentosa Monorail, SingSpring (placed on Tuas South Avenue 1), Jurong Rock Caverns (underground), and the rail lines (NEL, CCL, DTL, TEL, Punggol LRT), which should be drawn from line geometry rather than as points. Overpass queries timed out, so a footprint-level check against OSM polygons was not done.
- **Districts.** Districts for the new rows were assigned by hand. The project rows keep their mixed district labels, such as "Southern Islands (Sentosa)" or "Tengah / Western Water Catchment". The planning-area normalisation flagged in the landmarks notes is still to do.
- **Not added.** These were considered and left out to stay near the 320-360 target:
  - SMU campus (2005)
  - Khoo Teck Puat Hospital
  - Bukit Panjang LRT
  - East-West and North-South lines
  - Gardens by the Bay as a whole (the three Gardens rows stand in)
  - Resorts World Sentosa as a whole (Universal Studios and the Oceanarium stand in)
  - Marina Bay Golf Course and Keppel Club (linked through their successors)
