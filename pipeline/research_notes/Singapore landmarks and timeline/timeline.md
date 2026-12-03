# Dated chronology of Singapore's physical and land changes, 2003 to 2 December 2026

Output: `data/catalog/timeline.csv` (253 events, 2003-01-18 to end-2027). Rebuild with `python3 -I scripts/build_timeline.py "<ROOT>"`. The script holds every event, with its source list, as data, and it checks that titles are no longer than 60 characters, that dates are well formed, and that every row has a source.

## How was the event list built, and what does it contain?

### Takeaway
The list merges four inputs: the project's existing reclamation and land-use corpus, this project's own Master Plan GIS change analysis, about 30 targeted web searches to verify 2026 items and doubtful dates, and well-documented openings and closures cited to Wikipedia or official pages. It has 253 events in 10 categories. Every row has at least one source URL, a coordinate with a confidence tag, and a magnitude where one is published.

### Cited Findings
- **Counts by category:** transport 41, announcement 38, nature 36, zoning_plan 27, reclamation 24, demolition_closure 24, port_airport 20, landmark_open 20, housing 15, utility 8. `utility` is a tenth category added for water, sewer and underground infrastructure (desalination, DTSS, Jurong Rock Caverns, service reservoirs, floating solar), which fitted none of the nine briefed categories. — data/catalog/timeline.csv
- **Counts by year:** 2003: 5, 2004: 4, 2005: 6, 2006: 4, 2007: 7, 2008: 10, 2009: 6, 2010: 6, 2011: 7, 2012: 6, 2013: 10, 2014: 11, 2015: 11, 2016: 10, 2017: 10, 2018: 9, 2019: 19, 2020: 9, 2021: 13, 2022: 9, 2023: 9, 2024: 11, 2025: 24, 2026: 29, 2027 (scheduled only): 8.
- **Date precision:** 162 events have a day, 69 a month and 22 a year only. Year-only and month-only dates sort to the end of their period.
- **Coordinate confidence:** `high` 46 (station or building point), `medium` 107 (landmark or site estimate), `low` 57 (line midpoint or broad area), `gis` 21 (centroid of a change patch in `data/derived/change_*.geojson`, or a GIS-sourced site), `national` 22 (national-level event placed at the island centroid 103.8198, 1.3521; the map should list these without a pin).
- **Master Plan editions and gazette dates:**
  - MP2008 was gazetted on 5 Dec 2008. — [URA circular dc08-27](https://www.ura.gov.sg/guidelines/archived-circulars/dc08-27/)
  - MP2014 was gazetted on 6 Jun 2014, together with 75 conserved buildings. — [PropertyGuru](https://www.propertyguru.com.sg/property-management-news/2014/6/42653/ura-gazettes-master-plan-2014)
  - MP2019 was gazetted on 27 Nov 2019. — [URA dc19-20](https://www.ura.gov.sg/Corporate/Guidelines/Circulars/dc19-20)
  - The MP2025 draft came out on 25 Jun 2025 and the plan was gazetted on 1 Dec 2025. — [URA pr25-32](https://www.ura.gov.sg/news/media/pr25-32/); [URA pr25-64](https://www.ura.gov.sg/news/media/pr25-64/)
  - There was no standalone "Concept Plan 2011". The 2013 Land Use Plan (76,600 ha by 2030) and the 2022 Long-Term Plan Review fill that role. — [MND Land Use Plan](https://www.mnd.gov.sg/docs/default-source/mnd-documents/publications-documents/land-use-plan.pdf); [URA pr22-25](https://www.ura.gov.sg/news/media/pr22-25/)
- **GIS zoning events, dated to the gazette of the later edition:**
  - MP2008: 279 ha of new Changi East land.
  - MP2014: 568 ha of Tengah Reserve rezoned Residential; about 1,064 ha zoned for Tuas Port; 263 ha of city-terminal port land rezoned Reserve; 530 ha of Changi East rezoned Defence.
  - MP2019: 224 ha for the Tengah Air Base expansion; 141 ha of the former Raffles Country Club rezoned Transport; 146 ha of Northern Tuas Basin sea zoned Industrial.
  - MP2025: Paya Lebar Air Base rezoned to Reserve (688 ha); Changi Bay sea zoned Reserve (958 ha); Kranji racecourse rezoned Residential (114 ha); Changi East Industrial Zone (189 ha); Seletar (92 ha); Sentosa (110 ha); and the Reserve land bank refilled (+939 ha).
  - Source for all of these: data/derived/change_2003_2008/2008_2014/2014_2019/2019_2025.geojson; data/derived/area_by_group.csv
- **2026 events verified by search:**
  - Circle Line Stage 6 opened on 12 Jul 2026 after a 4 Jul preview. — [LTA](https://www.lta.gov.sg/content/ltagov/en/newsroom/2026/5/news-releases/circle-line-stage-6-to-open-for-public-preview-on-4-july-2026.html); [MustShareNews](https://mustsharenews.com/circle-line-complete-12-july/)
  - TEL5 and DTL3e open on 26 Dec 2026, which is still in the future. — [LTA, Nov 2026](https://www.lta.gov.sg/content/ltagov/en/newsroom/2026/11/news-releases/tel5-dtl3e-passenger-service-26-dec-2026.html)
  - RTS Link service was moved to Feb 2027. — [LTA, Oct 2026](https://www.lta.gov.sg/content/ltagov/en/newsroom/2026/10/news-releases/grantors-informed-rts-link-service-targeted-feb-2027.html)
  - Rainforest Wild Adventure East soft-opened on 20 May 2026, and the Mandai grand opening was on 29 May 2026. — [Mothership](https://mothership.sg/2026/05/rainforest-wild-aventure-east-opening/); [MTI speech](https://www.mti.gov.sg/newsroom/speech-by-minister-in-charge-of-trade-relations-grace-fu-at-the-opening-of-rainforest-wild-adventure-east/)
  - The Mandai Executive Golf Course tenancy ends on 31 Dec 2026, a date reconfirmed in an Aug 2026 reply. — [MCCY](https://www.mccy.gov.sg/about-us/news-and-resources/plans-for-mandai-executive-golf-course/)
  - The other 2026 items (NDR 2026, Long Island, Tuas Phase 2, the Maju and Gillman forests, Pasir Ris N3, the Lim Chu Kang swap, the Changi runway, the CRL3 gazette) come from corpus notes with primary URLs.
- **Corrections to the brief, found during verification:**
  - **Tengah's first homes were handed over on 29 Aug 2023, not in 2022.** In 2022 HDB launched more Tengah projects; it did not hand over keys. — [Mothership, Oct 2023](https://mothership.sg/2023/10/15-minute-walk-main-road-tengah); [Wikipedia Tengah](https://en.wikipedia.org/wiki/Tengah,_Singapore)
  - Changi T2's expansion was finished when T2 fully reopened on 1 Nov 2023. Nothing was completed in 2025. — [CAG](https://changi-airport.mynewsdesk.com/pressreleases/refreshed-changi-airport-terminal-2-fully-reopens-3283210)
  - The Science Centre relocation was first announced on 4 Apr 2008 with the Jurong Lake District blueprint. Ground was broken on 1 Nov 2023 and the target opening is end-2027. — [Wikipedia](https://en.wikipedia.org/wiki/Science_Centre_Singapore); [MOE 2023](https://www.moe.gov.sg/news/press-releases/20231101-groundbreaking-ceremony-for-new-science-centre)
  - The Rail Corridor opened in stages: to walkers in 2011, Central section in Mar 2021, Bukit Timah station on 1 Jul 2022 and North section on 10 Feb 2023 (more than 21 km continuous). No 2015 or 2024 "opening" was found. — [NParks 2021](https://www.nparks.gov.sg/news/2021/3/rail-corridor-central-reopens-to-bring-nature-heritage-and-recreation-closer-to-singaporeans); [NParks 2023](https://www.nparks.gov.sg/news/2023/2/rail-corridor-north-opens-to-public)
  - The Seletar Airport terminal opened on 19 Nov 2018. — [Seletar/CAG release](https://changi-airport.mynewsdesk.com/pressreleases/seletar-airport-commences-operations-at-new-passenger-terminal-2799565)
  - Rochor Centre demolition ran from 26 Jun 2018 to Apr 2019. — [LTA](https://lta.gov.sg/content/ltagov/en/newsroom/2018/6/2/demolition-of-rochor-centre-to-begin-on-26-june-2018.html)
  - Lornie Highway (Bukit Brown) opened southbound on 28 Oct 2018 and northbound on 19 Apr 2019. — [LTA](https://lta.gov.sg/content/ltagov/en/newsroom/2018/10/2/new-southbound-lornie-highway-to-open-on-28-october-2018.html); [Yahoo](https://sg.news.yahoo.com/northbound-lanes-lornie-highway-open-19-april-010233358.html)
  - SLA gazetted the acquisition of Raffles Country Club (143 ha) on 4 Jan 2017, and the club handed over its land by 31 Jul 2018. — [SLA](https://sla.gov.sg/articles/press-releases/2017/raffles-country-club-site-identified-for-the-kuala-lumpur-singapore-high-speed-rail-cross-island-mrt-lines-western-depot-and-other-transport-related-needs)
  - The Founders' Memorial broke ground in Jun 2024 and opens in 2028, outside this window. — [Mothership](https://mothership.sg/2024/06/founders-memorial-construction-begins-2028)
  - The first Greater Southern Waterfront BTO was Berlayar Residences (about 870 flats) in Oct 2025. — [99.co](https://www.99.co/singapore/insider/first-bto-greater-southern-waterfront-october-2025/)
  - No Marina South BTO launch was found in the Feb, Jun or Nov 2026 exercises. — [HDB Feb 2026](https://www.hdb.gov.sg/about-us/news-and-publications/press-releases/hdb-launches-9012-flats-in-february-2026-bto-and-sbf-exercises)

### Inferences
- 2019, 2025 and 2026 are the densest years because they combine a Master Plan gazette or major National Day Rally with many openings. The map menu will cluster there, so grouping by year with a category filter may be needed.
- Announcements (38) almost equal transport openings. That matches the corpus finding that Singapore's land story is now driven by plans that run years ahead of physical change. Showing "announced" and "completed" as separate events is deliberate. Pairs include the Tekong polder (2016 → 2025), Tuas Phase 1 (2015 → 2021) and Kranji (2023 → 2024 → 2027).

### Gaps
- The housing category is thin (15). Precise dates were not collected for the Punggol and Sengkang estate milestones, the Bidadari first-BTO month (Sep 2015 is a medium-confidence estimate), the first Mount Pleasant or Turf City launches, or Prime Location Housing beyond its Nov 2021 debut.
- No dated events were found for the North–South Corridor construction start, the start of Cross Island Line Phase 1 construction, Jurong Region Line groundbreaking, the Changi Airport Terminal 1 expansion, the opening of Rainforest Wild (West), DTSS2 completion or land release, Keppel Distripark closure, Pulau Brani reclamation works, Tanah Merah ferry terminal changes, or the Woodlands Checkpoint extension's operational milestones.
- The Tanjong Pagar Terminal's exact last-container date was not found. Sources only agree that core work moved to Pasir Panjang around 2017 and that the city leases end in 2027. No 2026 report of a final vessel call at Keppel or Brani was found.
- Some Master Plan amendments of 2026 are on URA's list (for example R4-13Nov26) but were not reviewed individually.
- Landmark buildings are covered only where they mark a land change or an iconic opening. Another agent catalogues landmarks in full.

## How reliable are the dates, places and magnitudes?

### Takeaway
Dates for rail openings, Master Plan gazettes and 2026 items are high-confidence. About 96 events rely on a single Wikipedia page, mostly well-known pre-2020 openings. These should be spot-checked against LTA, NLB Infopedia or agency pages before publishing.

### Cited Findings
- Year-only dates (22) are used where only the year is sourced. Examples are MP2003 (the NAS map record is dated 1 Dec 2003, but no gazette date was found), Changi East reclamation completion (2004), Tuas View completion (2008), Guoco Tower (2016), Keppel Club's lease end (2021) and Northern Tuas Basin's start (2025). — [URA Previous Master Plans](https://www.ura.gov.sg/Corporate/Planning/Master-Plan/Previous-Master-Plans); [Surbana Jurong](https://surbanajurong.com/sector/tuas-view-reclamation/)
- The sources conflict on:
  - Tuas Phase 2 start: Mar 2018 (MOT/Boskalis) versus Jul 2019 (MPA). The file uses Mar 2018. — [Boskalis](https://boskalis.com/press/press-releases-and-company-news/boskalis-receives-eur-300-million-letter-of-award-for-singapore-finger-pier-3-development)
  - Changi three-runway civil operations: northern summer (late Mar) 2027 versus Q4 2027. The file uses "2027". — [Malay Mail](https://www.malaymail.com/news/singapore/2026/09/29/singapore-air-force-begins-using-new-changi-runway-as-paya-lebar-move-looms/236938)
  - Kranji racecourse area: 120 or 130 ha, against 114 ha in GIS. — [EdgeProp](https://www.edgeprop.sg/property-news/pm-wong-singapores-north-set-revival-new-housing-rts-link-and-shipyard-makeover)
  - Kranji Marshes opening: 1 Feb 2016 per Wikipedia, while the NParks release is dated Jan 2016. — [NParks](https://www.nparks.gov.sg/news/2016/1/enhancing-biodiversity-in-the-new-kranji-marshes)
  - Semakau Phase II: completed 11 Jul 2015, with operations reported from Aug 2015. — [NLB Infopedia](https://eresources.nlb.gov.sg/infopedia/articles/SIP_1008_2010-03-22.html)
- The end-2025 land-area jump (+8.6 km²) is attributed to the Tekong polder only by the research team. No source confirms the link, and the summary says so. — [data.gov.sg SLA](https://data.gov.sg/datasets/d_f74e5ee9575e98ba439bee67e8f9b097/view)

### Inferences
- `low` and `medium` coordinates are researcher estimates. Before publishing, snap them to OneMap or Master Plan polygons, or to LTA station points for transport. For multi-station line openings, the point is a midpoint of the new section. A line geometry would be more honest.
- Magnitudes mix units (ha, km, stations, homes, berths, million pax/yr, km2). The `unit` column must be shown alongside the number, and items should not be summed across units.
- Events marked "(scheduled)" or "(target)" on or after 2 Dec 2026 should be styled as future/planned. That covers TEL5/DTL3e on 26 Dec 2026, Mandai Executive's closure, the Lim Chu Kang leases, and the eight 2027 items.

### Gaps
- These were not verified individually this session and are cited to Wikipedia or a single secondary source:
  - Changi Naval Base opening (21 May 2004)
  - Sentosa Monorail closure (16 Mar 2005)
  - Tuas desalination plant month (Sep 2005)
  - Southern Ridges opening month (May 2008)
  - Dairy Farm Nature Park year and area
  - Windsor Nature Park area (75 ha)
  - Sisters' Islands Marine Park month (Jul 2014)
  - Coney Island Park opening (22 Oct 2015)
  - Singapore Oceanarium opening (22 Jul 2025)
  - Keppel Marina East desalination year (2020)
  - Tengeh floating solar date (14 Jul 2021)
  - Old National Library closure (31 Mar 2004)
  - Jurong East HSR terminus announcement month (May 2015)
  - Lim Chu Kang agri-food plan year (2020)
- Wikipedia article titles were built from known names. A few, such as "National Stadium, Singapore (1973)" and "Sungei Road Thieves' Market", were not fetched and may redirect or need correcting.
