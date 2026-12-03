# Singapore landmarks and timeline: icon catalogue for an illustrated map

Companion notes to `data/catalog/landmarks.csv` (141 rows). Research date 2026-12-02. Build scripts and intermediate files (geocodes, Wikidata pulls, Overture matches, URL checks) were kept in the session scratchpad. They are not part of the deliverable.

## What is in the catalogue, and how was it built?

### Takeaway
The CSV has 141 deduplicated landmarks: 124 existing, 11 demolished and 6 closed (standing but out of use). Coordinate confidence: 90 high, 48 medium, 3 low. Every row has a coordinate with a confidence flag, at least one source URL, and a concrete `form_notes` description for drawing an icon. Coordinates and lifecycle dates were cross-checked against OpenStreetMap, Wikipedia/Wikidata and recent news. Heights come mainly from the CTBUH-derived Wikipedia tallest-buildings list. The form notes are a designer's brief written from general knowledge of each building. They are not quoted from sources and should be checked against photos.

### Category counts
heritage 24 · leisure 16 · modern_icon 13 · cbd_tower 12 · culture 11 · infrastructure 11 · residential_icon 11 · religious 11 · transport 9 · sport 6 · hotel_retail 6 · nature 6 · civic 3 · education 2

### Method
1. **Candidate list.** About 170 candidates across the six requested groups: modern icons, CBD towers, heritage/civic, culture/leisure/nature, infrastructure, and demolished icons. These were trimmed to 141 by dropping weaker or duplicate items (Resorts World as a whole, Wings of Time, Sentosa monorail, Star Vista, Capital Tower, One Raffles Quay, Cenotaph, Capitol Theatre, Emerald Hill, Haji Lane, Tekka and Mustafa, Sri Srinivasa Perumal, Escape Theme Park, Louis Vuitton Island Maison, F1 pit building, Changi Chapel, Kallang Wave Mall, River Wonders, SOTA, Indian Heritage Centre, Former Ford Factory, Kong Meng San, Raffles' Landing Site, NTU Chinese Heritage Centre, Sentosa Sensoryscape). Some of these were merged into a related row instead: the Japanese Garden into the Chinese Garden row, Kallang Wave and the Sports Hub into National Stadium, and Sensoryscape into the Sentosa Merlion row. Kampung Lorong Buangkok was added.
2. **Deduplication against the land-use corpus.** `data/sites_inventory.csv` (141 sites) covers reclamation and land-use areas. This catalogue includes sites that appear there only where they are also visual landmarks the brief named: Tuas Port, Pasir Panjang Terminal, Semakau Landfill, Tuas Nexus, Jurong Island, Woodlands Checkpoint, Marina Barrage, Kranji Racecourse, Boat Quay and the Mandai parks. In those cases the landmark row describes the built icon, not the land parcel.
3. **Coordinates.** Each candidate was geocoded with OpenStreetMap Nominatim, and a second pass was run with refined queries for misses. These results were compared with Wikipedia/Wikidata coordinates pulled through the MediaWiki and Wikidata APIs.
   - `high`: the OSM object is the named building or POI and agrees with Wikidata within 150 m, or the OSM object is a specifically tagged building (for example `aeroway=tower` for the Changi control tower).
   - `medium`: one source only, or 150-500 m disagreement, or a large site (airport, island, reserve) where the point is just a representative location.
   - `low`: hand-estimated or under 1 km confidence. Three rows: old National Library, Tiger Sky Tower and Sentosa Musical Fountain, all demolished.
4. **Footprints.** Each point was matched to Overture Maps building footprints (`data/overture/buildings_sg.parquet`), and the minimum rotated rectangle was computed. For about 70 building-type landmarks, `footprint_m` carries "OSM/Overture footprint A x B m". This is the main building polygon at the point. For a podium-plus-tower building it may describe the podium, and for a campus only one building. Other footprint text is a qualitative description or a published area (for example 45 ha for Tengeh solar). Uncertain area figures from memory were removed.
5. **Districts.** Points were reverse-geocoded with Nominatim. The URA planning area was parsed from the OSM address hierarchy, and a few island or sea points were assigned by hand. URA's planning-area polygons were not downloaded, so districts near boundaries could be off by one area.
6. **Verification of recent or volatile facts** by web search (see the timeline section below).
7. **URL hygiene.** All cited non-Wikipedia URLs were checked by HTTP. Guessed deep links that returned 404 or failed were removed, including several roots.gov.sg, NParks, architect-site and NEA paths. One official-looking domain (sriveeramakaliamman.com) now redirects to an unrelated gambling site and was removed. One URA link turned out to be about development charges and was removed. Wikipedia links returned HTTP 429 (rate limiting) during the check but were resolved earlier through the Wikipedia API.

### Cited Findings
- Tower heights and floor counts (Guoco 283.7 m/65; One Raffles Place, UOB Plaza One and Republic Plaza 280 m; CapitaSpring 280 m/51; OFC, MBFC T2, CapitaGreen and The Sail 245 m; Asia Square T1 229 m; Swissôtel 226 m/73; Oasia 193 m/27; OCBC Centre 198 m/52; MBS towers 207 m; One Pearl Bank 178 m, 2024) — [Wikipedia: List of tallest buildings in Singapore](https://en.wikipedia.org/wiki/List_of_tallest_buildings_in_Singapore)
- Guoco Tower: Wikidata gives 290 m/64 floors, against 283.7 m/65 in the list. The CSV uses 283.7 m. — [Wikidata via API](https://www.wikidata.org/)
- Changi control tower: about 81 m above mean sea level, opened 1981, shown on the former S$20 note. A separate 68 m ramp control tower near T4 opened in 2017. — [CAAS](https://www.caas.gov.sg/industry/airspace-management-and-aerial-activities/air-traffic-services/air-traffic-management-facilities/); [Changi Airport](https://nowboarding.changiairport.com/discover-changi/things-about-changi-control-tower.html). Overture's height for the matched footprint is 78 m.
- Overture heights broadly agree for Oasia (193 m/27), OFC (242 m), Sky Habitat (133 m/38, used in the CSV because no other source was found) and Raffles Lighthouse (29 m). — Overture Maps buildings layer (local file)

### Inferences
- Form notes describe each landmark as it looks today, or at its last state for demolished and closed rows. For rows with two "eras" (Funan, Pearl Bank, The Float/NS Square, SEA Aquarium/Oceanarium, Science Centre), the note says what replaced it.

### Gaps
- Form-note colours and details are from general knowledge, not from cited photos. Check these against current photos before drawing: People's Park Complex stripe colours, Asia Square facade pattern, Swissôtel facade, Republic Plaza crown, Ocean Financial Centre crown, Our Tampines Hub massing, Kallang/Singapore Indoor Stadium roof, Changi control tower cab shape, Kranji War Memorial geometry, Funan facade, Singapore Oceanarium's new building.
- Heights are blank where no reliable figure was found (Esplanade, ArtScience Museum, SkyVille@Dawson, Indoor Stadium, Supreme Court, National Library, Changi terminals, etc.). The National Library had an Overture height of 90 m, but this was not used.
- Architect attributions for Changi terminals, Funan, Tangs, the old National Library and Parliament House were not verified. They were left blank or flagged.

## Which landmarks changed status recently (2003-2026)?

### Takeaway
The demolished/closed set covers the main post-2003 losses: old National Library (2004), old National Stadium (2010-11), Underwater World (2016), Rochor Centre (2016-18), Tiger Sky Tower (2018), Sentosa Merlion (2019), Pearl Bank (2019-20), Dakota Crescent (partial, 2020-21), AXA Tower (2022-23), The Float (2023), Jurong Bird Park (2023), Golden Mile Complex (closed for refurbishment) and Kranji Racecourse (2024). Several flagship replacements are still under construction at 2026-12-02 and are therefore not separate rows.

### Cited Findings
- Sentosa Merlion: last day of operation 20 October 2019. It was demolished afterwards for the Sentosa Sensoryscape; no exact demolition date was found. — [Mothership](https://mothership.sg/2019/10/sentosa-merlion-last-day); [MTI/METI PQ reply](https://www.meti.gov.sg/newsroom/written-reply-to-pq-on-the-demolition-of-the-sentosa-merlion/)
- Pearl Bank Apartments: S$728m collective sale to CapitaLand (Feb 2018); demolished around early 2020 (Wikidata: 2020-03). Replaced by One Pearl Bank. — [Roots.sg](https://www.roots.gov.sg/places/places-landing/Places/surveyed-sites/Former-Pearl-Bank-Apartments); [Wikipedia](https://en.wikipedia.org/wiki/Pearl_Bank_Apartments)
- Dakota Crescent: demolition began November 2020 and was scheduled to finish in 2H 2021. Six blocks (10, 12, 14, 16, 18, 20) and the dove playground were retained. — [Mothership](https://mothership.sg/2020/11/dakota-crescent-demolition/)
- AXA Tower: closed May 2022 and demolished in 2023. Skywaters Residences (c. 305 m, due 2028) reuses its foundation. — [Wikipedia: List of tallest voluntarily demolished buildings](https://en.wikipedia.org/wiki/List_of_tallest_voluntarily_demolished_buildings); [URA](https://www.ura.gov.sg/news/articles/skywaters-downtown/)
- Underwater World: 1991 to 26 June 2016. Tiger Sky Tower: 7 Feb 2004 to 28 Dec 2018. The operator said the tower would be dismantled and rebuilt abroad, so it was not "demolished" in the strict sense. — [Remember Singapore](https://remembersingapore.org/2016/06/26/sentosa-underwater-world-closure/); [TTG Asia](https://www.ttgasia.com/2018/10/24/sentosas-tiger-sky-tower-to-take-final-spin-on-december-28/)
- Rochor Centre: demolished by May 2018 (Wikidata). Jurong Bird Park: 3 Jan 1971 to 3 Jan 2023. Sentosa Musical Fountain: 11 Jun 1982 to 26 Mar 2007. Old National Stadium: opened July 1973, demolished 2010. — Wikidata via API ([Rochor Centre](https://en.wikipedia.org/wiki/Rochor_Centre), [Jurong Bird Park](https://en.wikipedia.org/wiki/Jurong_Bird_Park))
- Kranji Racecourse: the final race was on 5 October 2024, ending 182 years of racing. The land is to be handed back for housing, with a target of 2027. — [The Star](https://www.thestar.com.my/aseanplus/aseanplus-news/2024/10/05/thousands-gather-to-witness-final-horse-races-at-singapore-turf-club-on-saturday-oct-5); [Fortune](https://fortune.com/asia/2024/10/07/singapore-closes-horse-racing-track-make-way-for-homes)
- The Float @ Marina Bay was dismantled in 2023-2024. NS Square construction began in March 2024, with completion expected in 2027 (originally late 2026). — [MINDEF](https://www.mindef.gov.sg/about-us/community-engagement/ns-square/); [Wikipedia](https://en.wikipedia.org/wiki/NS_Square)
- Golden Mile Complex: S$700m en bloc to Perennial, Far East and Sino Land; conserved; target completion 2029, with a new 45-storey tower (Aurea). — [Perennial](https://perennialholdings.com/properties/singapore/sg-golden-mile-complex.html); [Wikipedia](https://en.wikipedia.org/wiki/The_Golden_Mile,_Singapore)
- People's Park Complex: collective-sale attempts in 2018 and 2023 failed. In November 2023 URA said the complex was being assessed for conservation. The 2026 tender was for the neighbouring People's Park Centre, not the Complex. — [EdgeProp](https://www.edgeprop.sg/property-news/peoples-park-centre-takes-third-stab-collective-sale-148-bil-guide-price)
- S.E.A. Aquarium closed on 30 April 2025. It reopened as the Singapore Oceanarium (official 23 July 2025, public 24 July; three times the size). — [Time Out](https://www.timeout.com/singapore/news/singapore-oceanarium-opens-july-24-with-22-immersive-zones-heres-what-we-loved-071725)
- Rainforest Wild ASIA opened 12 March 2025 (Wikidata). Rainforest Wild Adventure East opened around late May/June 2026, completing the Mandai Wildlife Reserve. — [MTI/METI speech](https://www.meti.gov.sg/newsroom/speech-by-minister-in-charge-of-trade-relations-grace-fu-at-the-opening-of-rainforest-wild-adventure-east/); [Alvinology](https://alvinology.com/2026/06/01/mandai-wildlife-reserve-celebrates-grand-opening-after-decade-long-transformation/)
- The Chinese and Japanese Gardens reopened on 8 September 2024 after closing in May 2019. — [JLD/NParks](https://www.jld.gov.sg/events-and-resources/nparks-completes-jurong-lake-gardens-with-opening-of-rejuvenated-chinese-and-japanese-gardens/)
- Singapore Art Museum's Bras Basah building has been closed since 2017. No reopening date was found; SAM operates at Tanjong Pagar Distripark. — [SAGG](https://sagg.info/singapore-art-museum-will-undergo-major-facelift/); [Roots.sg](https://www.roots.gov.sg/places/places-landing/places/museums/singapore-art-museum)

### Under construction or announced (not separate rows, but candidates for a "future" layer)
- New Science Centre at Jurong Lake District (Zaha Hadid Architects with Architects 61), targeted around end-2027. The current Jurong East centre is in the CSV as existing. — [MOE](https://www.moe.gov.sg/news/press-releases/20221202-new-science-centre-in-jurong-lake-district-to-open-around-2027---an-exciting-destination-for-all-ages-to-encounter-science-and-technology)
- Founders' Memorial at Bay East Garden (Kengo Kuma & Associates with K2LD), groundbreaking 5 June 2024, opening 2028. — [Mothership](https://mothership.sg/2024/06/founders-memorial-construction-begins-2028)
- NS Square (2027), Skywaters Residences (c. 305 m, 2028), Marina Bay Sands Tower 4 (244 m, 2029), Golden Mile refurbishment (2029), Changi Terminal 5 (mid-2030s). — [Wikipedia tallest list](https://en.wikipedia.org/wiki/List_of_tallest_buildings_in_Singapore)
- RTS Link (Woodlands North to Bukit Chagar): on 2 October 2026 LTA said passenger service is now targeted for February 2027, not December 2026. — [LTA](https://www.lta.gov.sg/content/ltagov/en/newsroom/2026/10/news-releases/grantors-informed-rts-link-service-targeted-feb-2027.html)
- Tuas Nexus is in the CSV as `existing` because the structures are built. Operations are phased: PUB says the Tuas Water Reclamation Plant is "operational in 2027", Ramboll says partly operational 2026 and fully 2027, and Eco-Business reported delays. The `opened` field holds "2027" as a planned date. — [PUB](https://info.pub.gov.sg/dtss/phase2/twrp); [Eco-Business](https://www.eco-business.com/news/singapores-world-first-integrated-waste-and-water-treatment-facility-hit-by-construction-delays)
- Other 2026 openings found: IMBA Theatre at Gardens by the Bay (21 April 2026), and a revamped National Museum history gallery (10 October 2026). Wetlands by the Bay with a teamLab museum is planned for 2028. None are separate rows. — [Time Out](https://www.timeout.com/singapore/news/gardens-by-the-bay-is-getting-a-teamlab-flagship-museum-and-major-wetlands-expansion-030426)

### Inferences
- `closed` means the structure stands but the use has ended or is suspended: Golden Mile Complex, Tanjong Pagar and Bukit Timah railway stations, SAM Bras Basah, Jurong Bird Park, Kranji Racecourse. `demolished` means the structure is gone or dismantled.
- The Old Kallang Airport terminal is `existing` (building stands) with `closed`=1955 (end of airport use).

### Gaps
- No exact physical demolition dates were found for the Sentosa Merlion, Rochor Centre (Wikidata says 2018-05), or the old National Library (closed 31 March 2004; demolition 2004-05 from general knowledge, uncited).
- No source was found for the Rainforest Wild ASIA vs "Adventure West/East" naming. OSM now labels the two sections "Rainforest Wild Adventure West/East". The row uses the West point.
- Changi T5, Tuas Port phases and Long Island are not landmark rows. The land-use inventory covers them.

## Coverage gaps and omissions

### Takeaway
The brief's named landmarks are all present. A few were folded into a combined row:
- Sports Hub and Kallang Wave → `national_stadium`
- Changi Airport terminals → one row, plus separate rows for the control tower and Jewel
- Chinese and Japanese Gardens → one row
- Sentosa Sensoryscape → in the Sentosa Merlion note
- Universal Studios / Resorts World Sentosa → `universal_studios` plus `singapore_oceanarium`

Omissions that someone might still expect: NUS (no single iconic building chosen), the Singapore General Hospital Bowyer Block clock tower, Masjid Jamae, St Joseph's Church, Sri Srinivasa Perumal, Capitol Theatre, Cenotaph, Former Ford Factory, Changi Chapel, East Coast Park/Big Splash, Punggol Waterway, Upper Seletar rocket tower, Jurong Hill tower, Seletar Airport, and the 1985 Funan Centre (folded into the Funan row). Escape Theme Park (2000-2011) and the Sentosa Monorail (1982-2005) were dropped as demolished icons of lower recognition.

### Cited Findings
- Escape Theme Park closed 26 November 2011 and the Sentosa Monorail closed 16 March 2005 (Wikidata). These are available as extra demolished rows if wanted. — [Wikidata via API](https://www.wikidata.org/)

### Inferences
- With 141 rows the catalogue is at the upper end of the 100-140 target. Further trims, if needed, could come from the second-tier heritage rows (Armenian Church, Hajjah Fatimah, Goodwood Park, Old Kallang Airport) or the second-tier CBD towers (Asia Square, MBFC).

### Gaps
- Districts come from OSM reverse geocoding, not URA polygons. Points near boundaries (e.g. Pinnacle@Duxton, Old Hill Street, CHIJMES, the Istana) should be checked against the URA planning-area layer if district accuracy matters.
- Official sources (URA, NHB, NLB Infopedia) are under-represented in `source_urls`. Many deep links could not be confirmed live, and NLB Infopedia article IDs were not looked up. Wikipedia and Wikidata are the most common citation. For production use, swap in Infopedia or Roots.sg pages for the heritage rows.
