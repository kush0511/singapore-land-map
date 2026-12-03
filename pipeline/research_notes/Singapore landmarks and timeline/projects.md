# Singapore landmarks and timeline: project catalogue

Status as of 2 December 2026. Companion to `data/catalog/projects.csv` (150 rows).

## How was the catalogue built, and what does it contain?

### Takeaway
150 projects: buildings, districts, landmarks and infrastructure announced, under construction or completed from 2023 onwards, with horizons running into the 2050s. Each row has coordinates with a confidence level, dates, an agency, a designer where one has been chosen, and `form_notes` for drawing an icon. Reclamation is taken from the existing `sites_inventory.csv` and linked by `sites_inventory_id` (78 rows) rather than researched again.

### Cited Findings
- Method. Five parallel researchers each covered one zone: central/south (GSW, Sentosa, Kallang, culture), east/north-east, west, north, and island-wide rail, health, education and policy announcements. Each wrote JSON Lines rows with source URLs. The coordinator merged them, removed 21 duplicates (for example the CRL, RTS, EGH and T5 rows that two zones both produced), joined their source lists, and added 8 rows to fill gaps: HarbourFront Centre, the Mount Faber node, the city-terminals waterfront, the Rail Corridor, the former Jurong Country Club/HSR land, Tuas Port Phases 3–4, Pasir Ris N3 and Nicoll/Tanjong Rhu.
- Type counts: housing 26, transport 20, infrastructure 17, mixed_use 14, nature 13, landmark 11, district 10, health 9, culture 8, sport 6, airport 5, reclamation 4, education 3, civic 2, port 2.
- Status counts: under_construction 59, planned 41, completed_recently 25, announced 25.
- Coordinates: 31 high, 50 medium, 69 low. 38 rows were moved to OpenStreetMap Nominatim matches, each name-checked by hand and tagged "(OSM Nominatim)" in `coord_confidence`. Matches that were wrong (for example "SUSS", which returned the Clementi campus, and "Mandai Mangrove", which returned a zoo exhibit) were rejected. Other rows use the researchers' estimates or `sites_inventory` centroids.
- Policy coverage was checked against the named items in NDR 2024 ([Mothership](https://mothership.sg/2024/08/ndr-2024-summary)), NDR 2025 ([Mothership](https://mothership.sg/2025/08/ndr-2025-summary/)), NDR 2026 ([gov.sg](https://www.gov.sg/ndr2026/future-ready/); [Mothership](https://mothership.sg/2026/08/ndr-2026-summary/)), the Draft Master Plan 2025 ([URA pr25-32](https://www.ura.gov.sg/news/media/pr25-32/)) and the gazetted MP2025 of 1 Dec 2025 ([URA pr25-64](https://www.ura.gov.sg/news/media/pr25-64/)).
- Long-Term Plan Review: the latest is still the 2021–22 LTPR ("Space for Our Dreams", exhibition 6 Jun–27 Aug 2022). URA describes MP2025 as building on it. No 2024–26 LTPR was found ([URA LTPR](https://www.ura.gov.sg/land-planning/long-term-plan/); [URA pr22-25](https://www.ura.gov.sg/news/media/pr22-25/)).

### Inferences
- `completion` is free text because sources give ranges and phrases such as "mid-2030s" or "progressively from 2028". A timeline should parse the first year and draw the rest as a range bar. Rows with an empty completion (mostly announced or planned) should sit in an undated "future" lane.
- Several rows share a site by design: an umbrella plus its parts, such as Bayshore estate and its BTOs, Tengah and its centres, Mandai, Sentosa and Kallang. Draw the umbrella as a district outline and the parts as icons.

### Gaps
- Coordinates were not checked against site polygons. Low-confidence rows (all rail lines, the Sentosa master-plan items, Changi East parts, Tekong, Western Island, Long Island, Marina East, Sports School, SCIS/SUSS) need checking before precise placement.

## What changed after mid-2026 that moves items on the timeline?

### Takeaway
Most late-2026 news is slippage: the RTS Link, the North-South Corridor and JRL Stage 1 all moved later. A handful of items opened: CCL6, Mandai's final park, two Jurong Island power plants and the RSAF's new Changi runway. Two new sets of icons arrived, the Greater Sentosa master plan (July 2026) and the NDR 2026 islands.

### Cited Findings
- RTS Link: Woodlands North station was completed on 4 Sep 2026. Passenger service moved from end-2026 to about end-February 2027, subject to safety certification ([Mothership](https://mothership.sg/2026/10/rts-delay/); [NST](https://www.nst.com.my/amp/news/nation/2026/10/1546266/johor-singapore-rts-link-passenger-service-start-february-2027)).
- North-South Corridor moved from 2027 to 2029, its second delay ([Mothership](https://mothership.sg/2026/10/jeffrey-siow-on-north-south-corridor-delay/)).
- JRL Stage 1 moved to about mid-2028. CRL Phase 3 starts construction in 2027 for the late 2030s. A JS2A Tengah infill station is due in the mid-2030s. Seletar Line, Tengah Line and JRL West Coast Extension studies start in 2026 ([LTA factsheet, Mar 2026](https://www.lta.gov.sg/content/ltagov/en/newsroom/2026/3/news-releases/next-phase-of-rail-development.html)).
- Circle Line Stage 6 began passenger service on 12 Jul 2026 ([LTA](https://www.lta.gov.sg/content/ltagov/en/newsroom/2026/5/news-releases/circle-line-stage-6-to-open-for-public-preview-on-4-july-2026.html)). TEL Stage 5 and the DTL3 extension open on 26 Dec 2026 ([LTA](https://www.lta.gov.sg/content/ltagov/en/newsroom/2026/11/news-releases/tel5-dtl3e-passenger-service-26-dec-2026.html)).
- Mandai: Rainforest Wild Adventure East soft-opened on 20 May 2026, and the reserve's grand opening was 29 May 2026 ([Mothership](https://mothership.sg/2026/05/rainforest-wild-aventure-east-opening/)).
- Greater Sentosa Master Plan (3 Jul 2026): Sentosa and Pulau Brani to be merged over 20 years. Named items are the Imbiah Canopy, the Sensorium, Brani West attractions, the Island Heart hub with a people mover, and an islet-hopping boardwalk. No designers have been named ([SDC](https://www.sentosa.gov.sg/resources/sentosa-development-corporation-s-bold-vision-for-greater-sentosa--plans-for-new-icons--reimagined-beaches-and-game-changing-attractions-envisioned-to-redefine-how-singaporeans-play--relax--and-bond/); [Mothership](https://mothership.sg/2026/07/greater-sentosa-new-attractions/)).
- NDR 2026 (23 Aug): the New Western Island, a Tekong expansion with about 500 ha of civilian land, a study of undersea tunnels to Tekong, Downtown South on Brani reaffirmed, and a Singapore Chinese Heritage Gallery at the Conference Hall by 2031 ([gov.sg](https://www.gov.sg/ndr2026/future-ready/); [Mothership](https://mothership.sg/2026/08/chinese-heritage-gallery-public-shape-content/)).
- Jurong Island: Keppel Sakra Cogen began commercial operation in May 2026 ([SolarQuarter](https://solarquarter.com/2026/06/05/keppel-ltd-launches-singapores-first-hydrogen-compatible-power-plant-with-600-mw-capacity/)), and Sembcorp's 600 MW plant in October 2026 ([Enerdata](https://www.enerdata.net/publications/daily-energy-news/sembcorp-brings-600-mw-hydrogen-ready-ccgt-plant-online-singapore.html)).
- The RSAF has used its new runway at Changi Air Base (East) since September 2026. The old runway is closed until April 2027 for conversion to Changi's third civil runway ([Malay Mail](https://www.malaymail.com/news/singapore/2026/09/29/singapore-air-force-begins-using-new-changi-runway-as-paya-lebar-move-looms/236938)).
- Eastern General Hospital is still "progressively from 2029" ([MOH, 4 Nov 2026](https://www.moh.gov.sg/newsroom/update-on-construction-progress-and-completion-timeline--and-interim-healthcare-initiatives-for-eastern-general-hospital-campus/)).
- MBS IR2: Woh Hup became main contractor in March 2026; completion is around mid-2030 and opening early 2031 ([AGB](https://agbrief.com/news/singapore/21/03/2026/las-vegas-sands-appoints-woh-hup-to-lead-marina-bay-sands-expansion-project/)).
- JLD: the Town Hall Link white site, the first parcel cut from the failed master-developer site, closed its tender on 17 Nov 2026. No award had been found by 2 Dec ([URA pr26-53](https://www.ura.gov.sg/news/media/pr26-53/)). Marina Gardens Lane in Marina South was awarded on 26 Oct 2026 ([URA pr26-74](https://www.ura.gov.sg/news/media/pr26-74/)).
- Woodlands North Coast business district was renamed Woodlands Gateway (up to 35 ha, phase 1 around 2030) ([JTC](https://www.jtc.gov.sg/about-jtc/news-and-stories/press-releases/jtc-to-masterplan-and-develop-new-woodlands-gateway-district)).
- HarbourFront Centre closes in the second half of 2026 to be replaced by a 33-storey tower with an elevated park, due in the first half of 2031 ([99.co](https://www.99.co/singapore/insider/harbourfront-centre-redevelopment/)).

### Inferences
- The slider should show announced dates and current dates as separate events, as the reclamation report does. The RTS Link, the NSC, JRL, Founders' Memorial (2025 → 2027 → end-2028), the SGH Elective Care Centre (2025 → 2027) and Bukit Batok Hillside Nature Park (2024 → 2028+) have all slipped.

### Gaps
- Not confirmed: whether Tuas Nexus Phase 1 and Changi NEWater Factory 3 (both targeted around 2025–26) are operating, and whether Parc Point (Tengah) opened in early 2026. All three appear only in secondary sources.

## What do the designs look like (form_notes)?

### Takeaway
Only 20 rows name a designer, and 54 say outright that no design is published, with a suggested neutral icon. The flagship designed projects are listed below. Every other row's form_notes should be read as an illustrator's brief, not a description of a building.

### Cited Findings
- Founders' Memorial, by Kengo Kuma & Associates with K2LD: "less a building than a garden", with a central Founders' Path, walkable memorial slopes rising out of the landscape, paths and canopies running into Bay East Garden, two buildings on a common basement, an amphitheatre and a skyline viewing gallery; 13,750 m² ([KKAA](https://kkaa.co.jp/en/project/singapore-founders-memorial/)). Opening is end-2028 according to the official site; RLB says 2027. The word "Tembusu" in the brief does not appear in any source read, and roof materials and colours are not described in text.
- New Science Centre, by Zaha Hadid Architects with Architects 61, not DP Architects: five interlocking boxes at different angles over parkland, framed "monocle" windows onto the lake, rooftop gardens with solar panels, an observatory, ground broken 1 Nov 2023, opening around end-2027 ([MOE](https://www.moe.gov.sg/news/press-releases/20231101-groundbreaking-ceremony-for-new-science-centre)).
- Changi T5, by KPF and Heatherwick Studio with Architects 61: overlapping curved "roof leaves" at different heights with skylights between them, vertical gardens, and an MRT station whose columns are shaped like rain trees ([Designboom](https://www.designboom.com/architecture/singapore-changi-airport-terminal-5-heatherwick-studio-kpf-kohn-pedersen-fox-architects61-05-15-2025/)).
- Golden Mile: the conserved stepped-terrace brutalist slab plus the new 45-storey Aurea tower ([EdgeProp](https://edgeprop.sg/property-news/perennial-holdings-and-far-east-organization-unveil-golden-mile-singapore-and-will-launch-strata)).
- Punggol Digital District: WOHA lead architect, Henning Larsen landscape (continuous green roofs, rain gardens, the "digital canyon") ([Henning Larsen](https://henninglarsen.com/projects/punggol-digital-district)).
- Toa Payoh Integrated Development: MKPL with Populous. The programme is known (a 10,000-seat stadium and a 5,000-seat hall), but no source describes the massing ([Populous](https://populous.com/toa-payoh-integrated-development-revealed)).
- MBS IR2: Populous for the arena; the tower architect is unconfirmed (reported as Safdie). Woodlands Health Campus: SAA Architects. Mandai Rainforest Resort: WOW Architects.

### Inferences
- Icons that rest on text-verified forms: Founders' Memorial (topography only), Science Centre, T5, Golden Mile, Kallang hubs (large roofs over courts and pitches) and Pearl's Hill (a 60+ storey BTO). PDD, IR2 and the Founders' Memorial materials draw on remembered renders and are flagged as such in their rows.

### Gaps
- No design published: Pasir Panjang Power District, Sembawang Shipyard (only the SIA/SIP concept ideas), Kranji, Defu/PLAB (only the NUS and SIA+SIP concepts), Marina East, Bay East Garden expansion, Eastern General Hospital (contractor Obayashi-Santarli, architect not found), the new Kallang arena, the Sports School, every Greater Sentosa item, and all the Tekong and Western Island items.

## What is missing or uncertain?

### Takeaway
The main gaps are a handful of brief items that turned out not to exist as projects, and pre-2023 water plants that were left out on purpose. Numbers that conflict between sources are kept blank or flagged in `description`.

### Cited Findings
- No new National Library building plan was found. NLB's HQ is still the 2005 Victoria Street building ([NLB Infopedia](https://eresources.nlb.gov.sg/infopedia/articles/SIP_1834_2011-08-31.html)). There is therefore no row; the arts rows are SAM Bras Basah (no reopening date), the Chinese Heritage Gallery and Grange House.
- No new Botanic Gardens extension after Gallop (8 ha, opened 2019–21) was found ([NParks](https://nparks.gov.sg/news/2021/3/conserved-houses-and-nature-playgarden-at-gallop-extension-of-the--singapore-botanic-gardens-open)), so there is no row.
- People's Park Complex: URA was assessing it for conservation (Nov 2023), and no 2026 sale was found. The 2026 tender (guide price S$1.48b) is for the neighbouring People's Park Centre, with no outcome found ([EdgeProp](https://www.edgeprop.sg/property-news/peoples-park-centre-takes-third-stab-collective-sale-148-bil-guide-price)). There is no row for either.
- Desalination: all five plants predate 2023. PUB tendered a feasibility study for a sixth (dual-mode) plant in late 2025, with no site ([Mothership](https://mothership.sg/2025/12/desalination-plant-singapore-feasibility/)). The water rows are Tuas Nexus, DTSS2, Changi WRP Phase 3 with NEWater 3, and the Kranji WRP redevelopment.
- The Singapore Sports School move to Kallang does exist (NDR 2024). The site comes from a single report and no date has been given.
- Former HSR land: 67 ha of the former Jurong Country Club, 12 ha of it once reserved for the HSR terminus, zoned White with no published plan ([99.co](https://www.99.co/singapore/insider/high-speed-rail-hsr-potential-land-use/)).

### Inferences
- The figures that conflict between sources are listed in `description`: Kranji (120, 124 or 130 ha; about 14,000 homes, with one headline saying up to 30,000), Keppel Club (9,000 vs 10,000 homes), Turf City (15,000–20,000), the civil 3RS date (CAG's "mid-2020s" vs 2027 vs one 2030 claim), Founders' Memorial (2027 vs end-2028), Woodlands Health beds (1,000 vs 1,800) and PLAB homes. The 150,000 figure for PLAB comes from 2013 media only and is left blank.

### Gaps
- Not covered: Coney Island and Punggol Northshore, Changi Business Park and Aviation Park, the Sport-in-Precinct sites, the integrated community hubs at Woodlands, Yio Chu Kang and Sengkang, Yishun and Pasir Ris rejuvenation, and the MP2025 conservation listings. None were researched for timing.
- Not found: Toa Payoh ID massing, a Kranji masterplan consultant, a Sembawang homes or area figure, and the new Kranji WRP site. Two form notes rest on unverified details (Bird Paradise aviary masts, the NSC viaduct/tunnel split).
