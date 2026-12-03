# Singapore Land Reclamation: Historical Baseline, Targets, Sand, and GIS Data Sources

Research date: 2 December 2026. Every figure below has a source URL. Coordinates in the reclamation table are approximate WGS84 positions that I estimated from geography. No source supplied them, so they are labelled as estimates.

## Q1. Singapore's total land area by year, 1960s to today, and definitional changes

### Takeaway
The official annual series comes from the Singapore Land Authority (SLA) and is republished by SingStat. It shows 581.5 km² for 1960–1966, 719.1 km² in 2015, 735.7 km² in Dec 2024, and **744.3 km² as at end-Dec 2025**. The newest figure is **745.1 km² as at June 2026**. That makes Singapore about 28% larger than in 1965. The method changed in 2002 (approved land lots → land-owned parcels), so pre-2002 and post-2002 values are not strictly comparable. A separate June series starts in 2003 and differs slightly from the December series.

### Cited Findings
- **Full SLA series (as at December, km²)**, pulled via the data.gov.sg API on 2 Dec 2026 — [data.gov.sg, SLA "Total Land Area of Singapore" (d_f74e5ee9575e98ba439bee67e8f9b097)](https://data.gov.sg/datasets/d_f74e5ee9575e98ba439bee67e8f9b097/view). The SingStat-adapted copy has identical values — [data.gov.sg "Land Area (As At December), Annual" (d_0b2c034da121ef8efc71949af1694b4d)](https://data.gov.sg/datasets/d_0b2c034da121ef8efc71949af1694b4d/view):

| Year | km² | Year | km² | Year | km² | Year | km² |
|---|---|---|---|---|---|---|---|
| 1960 | 581.5 | 1977 | 616.3 | 1994 | 646.1 | 2011 | 714.3 |
| 1961 | 581.5 | 1978 | 616.3 | 1995 | 647.5 | 2012 | 715.8 |
| 1962 | 581.5 | 1979 | 617.8 | 1996 | 647.5 | 2013 | 716.5 |
| 1963 | 581.5 | 1980 | 617.8 | 1997 | 647.8 | 2014 | 718.9 |
| 1964 | 581.5 | 1981 | 617.9 | 1998 | 648.1 | 2015 | 719.1 |
| 1965 | 581.5 | 1982 | 618.1 | 1999 | 659.9 | 2016 | 719.7 |
| 1966 | 581.5 | 1983 | 618.1 | 2000 | 682.7 | 2017 | 721.5 |
| 1967 | 583.0 | 1984 | 620.2 | 2001 | 682.3 | 2018 | 724.2 |
| 1968 | 584.3 | 1985 | 620.5 | 2002 | 687.1 | 2019 | 725.7 |
| 1969 | 585.3 | 1986 | 621.7 | 2003 | 693.4 | 2020 | 728.3 |
| 1970 | 586.4 | 1987 | 622.6 | 2004 | 696.2 | 2021 | 733.1 |
| 1971 | 586.4 | 1988 | 625.6 | 2005 | 697.9 | 2022 | 734.3 |
| 1972 | 586.4 | 1989 | 626.4 | 2006 | 699.5 | 2023 | 735.2 |
| 1973 | 586.4 | 1990 | 633.0 | 2007 | 705.1 | 2024 | 735.7 |
| 1974 | 587.6 | 1991 | 639.1 | 2008 | 710.2 | 2025 | 744.3 |
| 1975 | 596.8 | 1992 | 641.0 | 2009 | 710.3 | | |
| 1976 | 602.0 | 1993 | 641.4 | 2010 | 712.4 | | |

- **June-reference series (SingStat table M890621, 2003–2026, km²)**: 2003 692.8; 2004 695.9; 2005 696.9; 2006 698.9; 2007 700.3; 2008 706.9; 2009 710.0; 2010 710.4; 2011 712.7; 2012 715.1; 2013 716.1; 2014 718.3; 2015 719.1; 2016 719.2; 2017 719.9; 2018 722.5; 2019 725.1; 2020 728.0; 2021 728.6; 2022 733.2; 2023 734.4; 2024 735.6; 2025 736.3; **2026 745.1** — [data.gov.sg "Land Area (As At June), Annual" (d_d5472d7368d6547892138f779872bbff)](https://data.gov.sg/datasets/d_d5472d7368d6547892138f779872bbff/view)
- SingStat headline: 745.1 km² as at June 2026 (+1.2% y-o-y, table M890621) and 744.3 km² as at December 2025 (+1.2%, table M890151) — [SingStat Environment latest data](https://www.singstat.gov.sg/find-data/explore-data-themes/society/environment/latest-news-data)
- **Definitional change**, per the dataset footnote: "Prior to 2002, data are based on approved land lots. From 2002 onwards, data are based on land owned parcels." Source: SINGAPORE LAND AUTHORITY, adapted from SingStat TableBuilder M890151 — [data.gov.sg metadata for d_0b2c034da121ef8efc71949af1694b4d](https://data.gov.sg/datasets/d_0b2c034da121ef8efc71949af1694b4d/view); [TableBuilder M890151](https://tablebuilder.singstat.gov.sg/table/TS/M890151)
- SingStat land-area figures are reportedly based on 2.515 m High Water Mark cadastral survey boundaries. This came from a search snippet and I did not see it on a fetched page — [SingStat Environment e-book](https://www.singstat.gov.sg/publications/reference/ebook/society/environment)
- The SLA dataset is under the Singapore Open Data Licence (free for personal and commercial use), was created 20 May 2015, and covers Dec 1960–Dec 2025 — [data.gov.sg dataset page](https://data.gov.sg/datasets/d_f74e5ee9575e98ba439bee67e8f9b097/view)
- **Conflicting baseline:** NLB's BiblioAsia says land area grew "from 58,150 ha (578 sq km) to 71,910 ha (719 sq km)", about 25%, "since reclamation began in 1822". It also says 13,800 ha (138 km²) was reclaimed in 1965–2015 and about 300 ha in the colonial period — [BiblioAsia, "Land From Sand" (Apr–Jun 2017)](https://biblioasia.nlb.gov.sg/vol-13/issue-1/apr-jun-2017/land-from-sand/). A TU Delft thesis repeats 578 → 719 km² and attributes it to SLA — [TU Delft repository, "Singapore's Changing Coastlines"](https://repository.tudelft.nl/record/uuid:71633154-568e-4d3b-a950-c4c0b29bbf2c). The SLA table, by contrast, starts at 581.5 km² in 1960.
- HDB reclaimed 3,869 ha, which BiblioAsia describes as about one-third of the total. JTC and MPA (PSA) did the rest — [BiblioAsia 2017](https://biblioasia.nlb.gov.sg/vol-13/issue-1/apr-jun-2017/land-from-sand/)
- UN-Habitat gave 648 km² growing to 712 km² by 2010 — [UN-Habitat GRHS 2013 Singapore case study](https://unhabitat.org/sites/default/files/2013/06/GRHS.2013.Case_.Study_.Singapore.pdf). TheGlobalEconomy (World Bank-style definition) gives 718 km² for 2023 versus SLA's 735.2. Use the SLA/SingStat figures — [theglobaleconomy.com](https://www.theglobaleconomy.com/Singapore/land_area/)
- A 2026 press piece frames the change as Singapore being "28% bigger than at independence" — [SEAsia, 19 Jun 2026](https://seasia.co/2026/06/19/singapore-is-28-bigger-than-it-was-at-independence-is-it-the-only-one)

### Inferences
- Growth 1965 → 2025 = 744.3 − 581.5 = 162.8 km², or +28.0%. The BiblioAsia figure (138 km² reclaimed 1965–2015) matches the SLA difference for 1965–2015 (719.1 − 581.5 = 137.6 km²). The two sources agree on the increment but not on the starting baseline (578 vs 581.5 km²). The 578 figure is probably an older survey or pre-1960 baseline, but no source explains the 3.5 km² gap.
- Large step changes line up with known projects and are useful anchors for the time slider:
  - 1974–77: +28.7 km² (East Coast phases III–IV; start of Changi Airport fill).
  - 1989–94: +19.7 km² (Marina, Tuas, Changi East start).
  - 1998–2000: +34.6 km² (Jurong Island, Changi East, Tekong phases).
  - 2020–21: +4.8 km² (Tuas Port Phase 1 completed Nov 2021).
  - **2024–25: +8.6 km².** This very probably reflects the ~800 ha Pulau Tekong polder, whose main works finished end-2024 and were announced Sept 2025 (see Q3). No source confirms the attribution.
- Small declines (2000→2001: 682.7 → 682.3) are survey or registration adjustments, not land loss. The step series records when reclaimed land is *registered as land parcels*, which can lag physical reclamation by years. A slider driven by imagery will run ahead of the SLA series.
- For the slider, use the December SLA series for 1960–2025 and the June series only for June 2026. Do not mix the two in one chart without labelling.

### Gaps
- I could not find an official per-year breakdown of which project contributed each increment. SLA does not publish one.
- I could not confirm from a fetched page the exact wording of the 2.515 m High Water Mark basis, or whether SLA ever re-surveyed the whole series.
- No year-by-year pre-1960 series was found. The colonial-era total of ~300 ha comes from BiblioAsia.

## Q2. Official future land area targets and the latest plans (Concept Plan, Land Use Plan 2013, LTPR 2021–22, Master Plan 2025)

### Takeaway
The most-quoted target, ~766 km² by 2030, comes from MND's **2013 Land Use Plan** (76,600 ha needed for a 6.5–6.9 million population, up from ~71,000 ha), not from the 2001 Concept Plan. No newer official national land-area target was found. The 2022 Long-Term Plan Review and the Draft Master Plan 2025 (exhibited 25 Jun–29 Nov 2025) talk about strategies and named reclamation projects but give no total land-area figure. Named future reclamations as of Dec 2026 are Long Island (~800 ha, preparatory works from end-2026), Changi Bay (~900 ha), Northern Tuas Basin (172 ha by 2030), Greater Southern Waterfront (213 ha), and a western island cluster announced at National Day Rally 2026.

### Cited Findings
- **2013 Land Use Plan:** planned for 6.5–6.9 million people by 2030, requiring 76,600 ha of land versus a current supply of ~71,000 ha (≈766 km², my conversion). Up to 700,000 new homes by 2030 — [MND, "A High Quality Living Environment for All Singaporeans: Land Use Plan" (2013)](https://www.mnd.gov.sg/docs/default-source/mnd-documents/publications-documents/land-use-plan.pdf). These figures come from a search snippet of this PDF; I did not fetch the PDF itself.
- BiblioAsia paraphrases the 2013 Land Use Plan as needing "an additional 5,600 ha by 2030", with population rising from 5.7 to 6.5–6.9 million — [BiblioAsia 2017](https://biblioasia.nlb.gov.sg/vol-13/issue-1/apr-jun-2017/land-from-sand/)
- **Concept Plan 2001:** none of the sources I consulted states a land-area target — [URA Past Long Term Plans](https://www.ura.gov.sg/land-planning/long-term-plan/past-long-term-plans/); [BiblioAsia "Planning a Nation: The Concept Plan" (2014)](https://biblioasia.nlb.gov.sg/vol-10/issue-3/oct-dec-2014/singapore-concept-plan/)
- **Long-Term Plan Review (LTPR):** completed in 2022. Long-term plans set strategic directions "for the next 50 years and beyond", and the Master Plan is reviewed every 5 years — [URA Long-Term Plan](https://www.ura.gov.sg/land-planning/long-term-plan/). I found no LTPR land-area target figure.
- **Draft Master Plan 2025:** released 25 June 2025. Covers the next 10–15 years and builds on the 2022 LTPR. Public exhibition ran 25 Jun–29 Nov 2025; objections were due by 23 Jul 2025. It describes Long Island as an integrated East Coast solution (coastal protection, water and flood resilience, new land, recreation). Paya Lebar Air Base relocates "from the 2030s". Changi T5 opens mid-2030s. Tuas Port is complete in the 2040s. No land-supply totals are given — [URA media release pr25-32](https://ura.gov.sg/Corporate/Media-Room/Media-Releases/pr25-32)
- **Long Island:** a plan to reclaim about 800 ha off the East Coast, "about two times the land area of Marina Bay", taking "a few decades" — [URA Long Island page](https://www.ura.gov.sg/land-planning/planning-strategies/urban-resilience/long-island/); [MND speech announcing Long Island](https://mnd.gov.sg/newsroom/speeches/view/speech-by-minister-desmond-lee-at-east-coast-park-habitat-enhancement-event-and-long-island-announcement)
- **Long Island preparatory works (30 June 2026):** HDB is the reclamation agent. Works start end-2026 with seabed obstruction removal, temporary sand bunds and infilling, at least 130 m from the shoreline.
  - Phase 1: ~570 ha west of Bedok Jetty, ~7 km E–W and up to 1 km N–S, starting end-2026.
  - Phase 2: ~155 ha east of Bedok Jetty, starting only after the 2029 SEA Games.
  - Main reclamation follows further technical studies.
  - Source: [URA media release pr26-50](https://www.ura.gov.sg/Corporate/Media-Room/Media-Releases/pr26-50)
  - Wikipedia gives a different date (30 Mar 2026) for URA's announcement that preparatory works would start — [Wikipedia, Land reclamation in Singapore](https://en.wikipedia.org/wiki/Land_reclamation_in_Singapore). Use the URA release.
- **National Day Rally 2026:** PM Lawrence Wong outlined long-term plans to "merge several islands in a cluster south of Jurong Island into one larger western island" (Semakau, Bukom, Pulau Sudong and smaller islands), reclaiming the sea between them as was done for Jurong Island. Still under study; no area or timeline given — [NTU opinion by Prof. Chu Jian, 12 Oct 2026](https://www.ntu.edu.sg/news/detail/singapore-has-an-opportunity-to-redefine-responsible-reclamation--opinion)
- **Other announced projects** (all from [Wikipedia, Land reclamation in Singapore](https://en.wikipedia.org/wiki/Land_reclamation_in_Singapore), a secondary source):
  - Changi Bay ~900 ha (announced 2022 by HDB, ~10 years).
  - Changi Beach Park/Aviation Park 193 ha (announced 2025, cut by ~45 ha to protect a 34 ha seagrass meadow).
  - Northern Tuas Basin ~172 ha (contract to Penta-Ocean 11 Jul 2025, completion Jul 2030).
  - Greater Southern Waterfront 213 ha at the Keppel and Tanjong Pagar terminals (EIA released 8 Apr 2026, ~10 years).
  - Woodlands Checkpoint extension 44 ha (works Q3 2024–2029).
  - East of Pulau Sudong (works 2024, completion 2028).
  - Lorong Halus ~49 ha (JTC proposal 2025).
  - Pedra Branca 0.86 → 7 ha.
- The relocation of the Tanjong Pagar and Pasir Panjang terminals to Tuas frees ~1,000 ha of waterfront land — [URA Optimising Land](https://www.ura.gov.sg/land-planning/planning-strategies/optimising-land/) (search snippet). Also see [HDB EIA executive summary, Keppel and Tanjong Pagar Terminals](https://www.hdb.gov.sg/-/media/about-us/our-role/plan-and-design-towns/planning-with-the-environment-in-mind/Proposed-Land-Reclamation-at-Keppel-and-Tanjong-Pagar-Terminals-ES-Executive-Summary.pdf)

### Inferences
- The 766 km² (2030) target is effectively superseded. Land was already at 745.1 km² in June 2026, and planned projects (Long Island ~8 km², Changi Bay ~9 km², Northern Tuas 1.7 km², GSW 2.1 km², Changi Beach 1.9 km²) total roughly 23 km² more. Most of them finish after 2030. An indicative "future" layer on the slider could show ~770 km² in the 2040s–2060s. That number is my own sum, not an official target, and should be labelled that way.
- The MP2025 GeoJSON layers on data.gov.sg (Land Use Layer updated 27 Mar 2026; see Q5) suggest Master Plan 2025 was finalised or gazetted in early 2026. I did not confirm the gazette date.
- The "Draft" Master Plan 2025 has been superseded by the final Master Plan 2025, for which "Amendment to MP2025" layers already exist (updated Nov 2026).

### Gaps
- I found no official LTPR 2021–22 or MP2025 total land-area target. These documents appear not to publish one.
- I did not find the Concept Plan 1991 or 2001 land-area projections. Commonly repeated figures (e.g., "~730 km² by 2030") remain unverified.
- No total area, timeline or cost was found for the NDR 2026 "western island".
- Changi Bay's 900 ha figure is from Wikipedia only. I did not check HDB's original release.

## Q3. Major historical reclamation episodes with dates, areas and locations

### Takeaway
Post-1965 reclamation came in a few big waves:
- HDB's East Coast scheme (1966–c.1990s, 1,525 ha, seven phases) and Kallang Basin.
- Changi Airport (745 ha from 1975) and Changi East (>2,000 ha, 1992–2004).
- Marina Centre, Marina South and Marina East (~360–660 ha, late 1970s–1992).
- JTC's Jurong and Tuas (>2,000 ha in the 1970s, then 650 ha in the late 1980s, then Tuas View and Tuas Port).
- Jurong Island (3,000 ha, seven islands merged 1993–2003).
- Pulau Tekong (540 ha 1981–85, then a 3,310 ha scheme approved 2000 that includes the ~800 ha polder finished 2024).
- Pulau Semakau landfill (350 ha, 1999).
- The northeast coast at Pasir Ris and Punggol (685 ha, 1985–2001).

### Cited Findings
Main source unless stated otherwise: [BiblioAsia, "Land From Sand: Singapore's Reclamation Story" (NLB, 2017)](https://biblioasia.nlb.gov.sg/vol-13/issue-1/apr-jun-2017/land-from-sand/). The approximate coordinates (WGS84 lat, lon) are **my estimates** of each zone's centroid.

| Episode | Dates | Area | Fill source | Approx. location (estimated coords) |
|---|---|---|---|---|
| Boat Quay (first reclamation) | 1822 | n/a | Hillock near Battery Rd | South bank, Singapore River mouth (~1.287, 103.849) |
| Telok Ayer reclamation | 1879–1897 | 42 acres | Mt Wallich, Mt Palmer | Telok Ayer St / Robinson Rd (~1.280, 103.849) |
| Telok Ayer 2nd (harbour) | 1910–1932 | 88 acres planned; 65 acres by 1910 | n/a | Johnston's Pier to Tanjong Malang (~1.277, 103.847) |
| Kallang Basin (Kallang Airport) | 1932–1936 | 339 acres | n/a | Old Kallang Airport (~1.307, 103.875) |
| Beach Road | from 1932 | 47 acres | n/a | Stamford Rd to Rochor River (~1.298, 103.857) |
| East Coast pilot | 1963 | 48 acres | n/a | Bedok (~1.315, 103.940) |
| East Coast Phases I–II | 1966–1971 | 458 ha | Siglap Plain; hills at Bedok and Tampines | Bedok to Tanjong Rhu (~1.300, 103.910) |
| East Coast Phases III–IV | 1971–1975 | III: 67 ha; IV: 486 ha | same | Tanjong Rhu; Bedok to Tanah Merah Besar (~1.310, 103.960) |
| Telok Ayer Basin (Phase V) | 1974–1977 | 34 ha | n/a | Shenton Way / Marina South edge (~1.275, 103.850) |
| Marina East and Marina South (Phases VI–VII) | from 1979 | part of 660 ha "Marina City" | n/a | Marina South (~1.272, 103.862); Marina East (~1.290, 103.878) |
| **East Coast total** | 1966–c.1990s, 7 phases | **1,525 ha**, S$613 m | | Marine Parade / East Coast Park strip (~1.30, 103.87–103.97) |
| Marina Centre and Marina South | late 1970s–1992 | 360 ha ([Wikipedia](https://en.wikipedia.org/wiki/Land_reclamation_in_Singapore)) | n/a | Telok Ayer Basin removed; river mouth turned into Marina Bay |
| Marina Bay surrounds | 1990–1992 | 38 ha | n/a | Collyer Quay, Marina South |
| Kallang Basin (HDB) | 1963–1971 | ~400 ha | Earth from Toa Payoh | Kallang/Geylang (~1.310, 103.870) |
| Clementi / West Coast | 1976–1978 | 89 ha | Clementi | West Coast Park (~1.295, 103.765) |
| Pasir Ris | 1979–1980 | 44 ha | n/a | Pasir Ris coast (~1.385, 103.950) |
| Punggol | 1983–1986 | 277 ha | n/a | Off Punggol (~1.410, 103.905) |
| Northeast coast (incl. Coney Island/Punggol foreshore 155 ha) | 1985–2001 | 685 ha | Imported, or from Woodlands, Tampines, Pasir Ris, Yishun, Seletar, Zhenghua | Pasir Ris to Seletar (~1.40, 103.88–103.96) |
| Jurong industrial site (JTC) | 1963 | 46 ha | n/a | Jurong (~1.31, 103.71) |
| Jurong and Tuas (JTC) | 1970s | >2,000 ha | n/a | Jurong/Tuas coast (~1.30, 103.64–103.70) |
| Tuas extension (JTC) | late 1980s | 650 ha | n/a | Tuas (~1.29, 103.62) |
| Tanjong Pagar Container Terminal | 1967 (opened 1971) | 23 ha | n/a | Keppel/Tanjong Pagar (~1.265, 103.843) |
| Pasir Panjang (PSA) | 1972–1979 | 61 acres | n/a | Pasir Panjang (~1.275, 103.765) |
| **Changi Airport** | from 1975 | **745 ha**; >52 million m³ of fill ([Wikipedia](https://en.wikipedia.org/wiki/Land_reclamation_in_Singapore)) | Adjoining seabed | Changi (~1.360, 103.990) |
| **Changi East** | 1992–2004 (5 phases) | **>2,000 ha** | n/a | East/southeast of airport (~1.34, 104.01) |
| **Pulau Tekong (1st)** | 1981–1985 | 540 ha | Fill from Changi plus imports from neighbouring countries | Pulau Tekong (~1.41, 104.05) |
| **Pulau Tekong (scheme approved 2000)** | approved 2000 | 3,310 ha | n/a | Tekong and Pulau Ubin side |
| **Jurong Island** | 1993–2003 (4 stages) | **3,000 ha**, S$6 bn | n/a | ~1.265, 103.700. Merged Pulau Merlimau, Ayer Chawan, Ayer Merbau, Seraya, Sakra, Pesek, Pesek Kecil |
| Woodlands and Tuas checkpoints | 1990–1995 | ~30 ha | n/a | Woodlands (~1.445, 103.770); Tuas (~1.348, 103.636) |
| **Pulau Semakau landfill** | commissioned 1999 | 350 ha allotted ([Wikipedia](https://en.wikipedia.org/wiki/Land_reclamation_in_Singapore)) | n/a | Semakau / Sakeng (~1.205, 103.765) |
| **Tuas Port Phase 1** | completed Nov 2021 | 294 ha newly reclaimed, of 414 ha total ([MOT remarks](https://www.mot.gov.sg/news-resources/newsroom/remarks-by-minister-for-transport-mr-s-iswaran-at-the-mpa-25th-anniversary-completion-of-tuas-port-phase-1-reclamation-event/); [MPA](https://www.mpa.gov.sg/media-centre/details/first-phase-of-tuas-port-reclamation-works-completes)) | Dredged seabed and excavated material ([Wikipedia](https://en.wikipedia.org/wiki/Land_reclamation_in_Singapore)) | Tuas South (~1.235, 103.620) |
| Tuas Port total | phases to 2040s | 1,337 ha of land in total ([MOT](https://www.mot.gov.sg/news-resources/newsroom/remarks-by-minister-for-transport-mr-s-iswaran-at-the-mpa-25th-anniversary-completion-of-tuas-port-phase-1-reclamation-event/)) | | Tuas |
| **Pulau Tekong polder** | started Nov 2016; main works done end-2024; announced 8 Sep 2025 | ~800 ha (810 ha originally planned) ([HDB factsheet 2025](https://www.hdb.gov.sg/-/media/hdb-pulse/news/2025/singapores-first-polder-at-pulau-tekong-adds-800-hectares-of-land/Annex-1---Media-Factsheet.pdf); [PUB factsheet 8 Sep 2025](https://www.pub.gov.sg/-/media/PUB/Resources/Press-Releases/2025/08-Sep-2025/Media-Factsheet---Constructing-Singapores-first-Polder.pdf); [Malay Mail 8 Sep 2025](https://www.malaymail.com/news/singapore/2025/09/08/singapore-reclaims-800ha-at-pulau-tekong-in-first-below-sea-level-project-to-cut-sand-use/190428)) | Polder; ~50% sand saving | NW tip of Pulau Tekong (~1.420, 104.030) |

- Tuas Port Phase 2 reclamation start: MOT says March 2018, while MPA's SG Nautilus says 4 July 2019 (reclamation and first caisson) — [MOT](https://www.mot.gov.sg/news-resources/newsroom/remarks-by-minister-for-transport-mr-s-iswaran-at-the-mpa-25th-anniversary-completion-of-tuas-port-phase-1-reclamation-event/); [MPA SG Nautilus Issue 47](https://mpa.gov.sg/staticfile/Cwp/assets/SN/issue47/files/basic-html/page42.html)
- Pasir Panjang Terminal phases 1–2 ran 1993–1999. The final two phases launched Jun 2015 — [BiblioAsia 2017](https://biblioasia.nlb.gov.sg/vol-13/issue-1/apr-jun-2017/land-from-sand/)
- The polder land is for military training, which frees mainland land for housing. The final cost is not yet determined — [Mothership, Sep 2025](https://mothership.sg/2025/09/tekong-reclaim-land/); [MND written answer on Tekong polder](https://www.mnd.gov.sg/newsroom/speeches/view/written-answer-by-ministry-of-national-development-on-policy-framework-to-evaluate-success-of-pulau-tekong-polder-project-and-its-suitability-assessment)

### Inferences
- **Jurong Island dates:** the brief says "1995–2009"; BiblioAsia says 1993–2003 (four stages, 3,000 ha). Wikipedia says the decision to merge the islets came in 1991. JTC is commonly cited as completing the island in 2009 at ~3,200 ha, but I did not verify that this session. Record both and treat 2009 as completion of later extensions.
- The East Coast 1,525 ha total includes Marina East and Marina South (Phases VI–VII). Do not double-count it against the "Marina 360 ha" figure.
- For map polygons, the most defensible approach is to digitise from historical maps and imagery (Q5) and use these areas only as checks.

### Gaps
- **Sentosa Cove:** no sourced area or date found this session. It is commonly described as ~117 ha reclaimed on Sentosa's eastern end in the 1990s–2000s, but that is unverified.
- Changi East: one search snippet called it a "1,080-hectare Changi East development" (T5 site). That is a development footprint, not a reclamation figure, and its source URL was not pinned.
- No project-level polygons exist in official open data. The sources do not supply official coordinates for any episode.

## Q4. Sand sourcing, export bans, and the shift to polders

### Takeaway
Singapore relied mostly on Indonesian sea sand until Indonesia's 2007 ban. More than 90% of imports came from Indonesia that year. Supply then shifted to Cambodia, Vietnam, Myanmar, the Philippines and others, and successive bans followed: Malaysia 1997 (and again 2019), Vietnam 2009, Cambodia 2017. UNEP named Singapore the world's largest sand importer in 2014. Indonesia reopened sea-sand exports with Government Regulation 26/2023 (May 2023), with implementing rules effective around Oct 2024. The polder at Pulau Tekong, started 2016, used about 50% less sand than conventional fill. Singapore does not disclose its current sources.

### Cited Findings
- Bans and sources, from [Wikipedia, Land reclamation in Singapore](https://en.wikipedia.org/wiki/Land_reclamation_in_Singapore), which cites various press sources:
  - Malaysia banned sand exports in 1997.
  - Indonesia banned exports to Singapore in 2007, when more than 90% of Singapore's imported sand came from Indonesia.
  - Vietnam banned exports to Singapore in 2009.
  - Cambodia partially restricted exports in 2009, supplied 25% of imports in 2010, and later became the main source. Imports from Cambodia stopped in Nov 2016 and Cambodia banned exports in 2017; a 2026 report suggests the trade resumed.
  - Singapore imported 14.6 million tons of sand in 2010.
  - UNEP found Singapore was the world's largest sand importer in 2014.
  - The government does not disclose its sand sources.
- Malaysia banned all sea-sand exports in July 2019, and Singapore said it was using less sand — [Bloomberg, 4 Jul 2019](https://www.bloomberg.com/news/articles/2019-07-04/malaysia-bans-all-sea-sand-exports-on-environmental-concern); [Jakarta Post, 3 Jul 2019](https://www.thejakartapost.com/seasia/2019/07/03/in-blow-to-singapores-expansion-malaysia-bans-sea-sand-exports)
- Cambodia's 2017 ban followed pressure from activists — [Eco-Business](https://www.eco-business.com/id/news/spore-urged-stop-cambodian-sand-imports/). Sourcing reportedly expanded to Myanmar, the Philippines and Bangladesh — [Wikipedia, Sand smuggling in Southeast Asia](https://en.wikipedia.org/wiki/Sand_smuggling_in_Southeast_Asia)
- **Indonesia's reopening:** President Joko Widodo signed Government Regulation 26/2023 in May 2023. It replaced the 2003 regulation that had banned sea-sand exports — [The Star, 30 May 2023](https://www.thestar.com.my/aseanplus/aseanplus-news/2023/05/30/return-of-sea-sand-exports-sparks-controversy-in-indonesia); [Jakarta Post opinion, 14 Jun 2023](https://www.thejakartapost.com/opinion/2023/06/14/analysis-ri-lifts-ban-on-sea-sand-exports-raises-environmental-concerns)
- The implementing rules are Trade Minister Regulation 21/2024 and Maritime Affairs and Fisheries Minister Regulation 47/2024, signed 26 Aug 2024 and effective around 8 Oct 2024. The benchmark export price is US$11.49/m³. Riau miners say Singapore is their main market — [Jakarta Post, 11 Sep 2024](https://www.thejakartapost.com/business/2024/09/11/indonesia-to-reopen-sea-sand-exports-in-october.html); [Global Voices, 10 Oct 2024](https://globalvoices.org/2024/10/10/indonesia-lifts-sea-sand-export-ban-angering-activists-and-coastal-communities/); [Indonesia Business Post](https://indonesiabusinesspost.com/1330/business-and-investment/jokowi-reopens-sea-sand-exports-after-a-20-year-ban-drawing-criticism-from-environmentalists)
- Indonesia's maritime ministry says up to 26 small islands in Riau had disappeared by 2009 from abrasion linked to sand mining. Greenpeace Indonesia called the 2023 regulation greenwashing — [Global Voices 2024](https://globalvoices.org/2024/10/10/indonesia-lifts-sea-sand-export-ban-angering-activists-and-coastal-communities/); [SCMP](https://www.scmp.com/week-asia/economics/article/3223564/indonesian-fishermen-activists-fear-loss-marine-life-islands-sea-sand-exports-resume)
- **Pre-2003 Indonesian volume (conflicting units):** one report says ~250 million m³/yr went to Singapore, another ~250 million tonnes/yr over 1976–2002 — [Vietnam+](https://en.vietnamplus.vn/indonesia-resumes-sea-sand-exports-after-banning-for-20-years/253859.vnp); [SCMP](https://www.scmp.com/week-asia/health-environment/article/3280080/indonesias-reversal-sea-sand-export-ban-slammed-threatened-coastal-communities)
- An estimated 600 million tonnes of sand leave Indonesia illegally each year bound for Singapore. This is an unverified NGO/press estimate — [Wikipedia, Sand smuggling in SE Asia](https://en.wikipedia.org/wiki/Sand_smuggling_in_Southeast_Asia)
- **Polder method:** first used from Nov 2016 at the NW tip of Pulau Tekong (810 ha planned). A dyke keeps seawater out of a below-sea-level area, and drains and pumps control water levels, which reduces sand need — [Wikipedia](https://en.wikipedia.org/wiki/Land_reclamation_in_Singapore); [PropertyGuru, Nov 2016](https://www.propertyguru.com.sg/property-management-news/2016/11/140920/new-reclamation-method-to-reduce-reliance-on-sand)
- The polder saved close to 50% of the sand compared with conventional reclamation, per an MND parliamentary answer in Sep 2025 (search snippet) — [MND written answer](https://www.mnd.gov.sg/newsroom/speeches/view/written-answer-by-ministry-of-national-development-on-policy-framework-to-evaluate-success-of-pulau-tekong-polder-project-and-its-suitability-assessment)
- Tuas Port used dredged seabed and excavated earth from construction as fill — [Wikipedia](https://en.wikipedia.org/wiki/Land_reclamation_in_Singapore)
- Prof. Chu Jian (NTU) argues that fill and cement needs are large and recommends reusing excavated material and biocement, citing a biocement pilot at East Coast Park — [NTU op-ed, Oct 2026](https://www.ntu.edu.sg/news/detail/singapore-has-an-opportunity-to-redefine-responsible-reclamation--opinion)
- Long Island preparatory works use temporary sand bunds and sand infilling — [URA pr26-50](https://www.ura.gov.sg/Corporate/Media-Room/Media-Releases/pr26-50)

### Inferences
- Singapore shifted to polders and recycled fill for three reasons: repeated source-country bans that started with Malaysia in 1997, rising cost and political exposure (Indonesia 2007, linked by observers to extradition and border talks per [sg101 / Yahoo](https://sg.finance.yahoo.com/news/singapore-struggles-sand-supply-224400828.html)), and deeper waters at new sites. Indonesia's 2023–24 reopening eases supply. Long Island's preparatory works still rely on sand.

### Gaps
- The often-quoted UNEP figure of ~517 million tonnes imported over 20 years was not verified this session.
- I found no official Singapore import series after 2010 (SingStat or Comtrade HS 2505). The MND written answer on sand imports would not render.
- I could not confirm whether Singapore has bought Indonesian sand since Oct 2024.

## Q5. GIS and geodata sources for drawing past coastlines and land use

### Takeaway
data.gov.sg (Singapore Open Data Licence) offers a strong vector stack: URA Master Plan boundaries "(No Sea)" for **1998, 2008, 2014, 2019 and 2025** as GeoJSON, which give land outlines at five dates; Master Plan land-use layers for **2003, 2008, 2014, 2019 and 2025**; and SLA's current **National Map Line and Polygon**. For earlier coastlines, NUS Libraries' Historical Maps of Singapore (31 georeferenced sets, 1846–2010, including 1950 RAF photo mosaic, 1953, 1958, 1963, 1969, 1971, 1974, 1983 and 2005) and Landsat (from 1973) fill the gap. Bai et al. (2023) already extracted 1973–2020 coastlines from Landsat.

### Cited Findings
**data.gov.sg vector datasets.** All are GeoJSON, IDs as listed in the catalog crawled 2 Dec 2026 ([data.gov.sg](https://data.gov.sg)). View any of them at `https://data.gov.sg/datasets/<id>/view`.

| Dataset | Agency | ID | Last updated |
|---|---|---|---|
| Master Plan 1998 Region / Planning Area / Subzone Boundary (No Sea) | URA | d_47b2f76fe0f169cca490f33fead655ec / d_448eb9464bde22a85d6e9efff8489906 / d_d35b35312e9207ec234fdd15114845d3 | 2025-11 |
| Master Plan 2003 Land Use | URA | d_78c9a05019ea8594a657c192bddcd2d6 | 2026-10 |
| MP08 Land Use | URA | d_7ea297b9bf38956bd553638e5db042cd | 2026-11 |
| Master Plan 2008 Region / Planning Area / Subzone (No Sea) | URA | d_db9b98d7b681a83009baab639605a1ba / d_773f010a4eaae0ce6d81cbe78d251642 / d_c50f318157e6f327c639ad6b18a7bd63 | 2025–26 |
| Master Plan 2014 Land Use | URA | d_6c3e60b98c170edc47024795330c1353 | 2025-11 |
| Master Plan 2014 Region / Planning Area / Subzone (No Sea) | URA | d_159356190eb5995137855711bca63f4f / d_28feff20a3500b31589c8adb057b7199 / d_226cacceceff94f0c8b814962a5307c9 | 2025–26 |
| **Master Plan 2019 Land Use layer** (approved 18 Nov 2019; attributes include land-use description and gross plot ratio; GeoJSON and KML) | URA | d_90d86daa5bfaa371668b84fa5f01424f (collection 1646) | 2026-10 |
| Master Plan 2019 Region / Planning Area / Subzone (No Sea) | URA | d_bf4d24df9129d5a8ff8cf82e20959ee0 / d_4765db0e87b9c86336792efe8a1f7a66 / d_8594ae9ff96d0c708bc2af633048edfb | 2025-12 |
| **Master Plan 2025 Land Use Layer** | URA | d_a8c3546b26712e35021f3a681d0353ae | 2026-03-27 |
| Amendment to Master Plan 2025 Land Use Layer | URA | d_7a03324bed531cdff76a16239b0e84e1 | 2026-11-29 |
| Master Plan 2025 Region / Planning Area Boundary (No Sea) | URA | d_4ce0038f7ac689652350bb91b7fb92ed / d_2cc750190544007400b2cfd5d7f53209 | 2026-02-27 |
| Master Plan 2025 SDCP Waterbody layer | URA | d_7e2ac2f82f751cea2402c1e3e775f702 | 2026-10 |
| **National Map Line** (current coastline and features) | SLA | d_10480c0b59e65663dfae1028ff4aa8bb | 2026-10-25 |
| **National Map Polygon** | SLA | d_29f066d67df3eae91df8a42f443863c8 | 2026-10-22 |
| Coastal and Marine Habitat Map of Singapore 2010/2011 | NParks | d_37d905893542417ee27c2f9153c08330 | 2026-10 |
| Coastal and Marine Habitat Map of Singapore 2018 | NParks | d_18bcfe0a1b8c77f9b4493cef72ffd717 | 2026-10 |
| JTC Estate Name Boundary | JTC | d_0e6c5a63613b812b7240612c5d837a82 | 2026-11 |
| Land Use Allocation, Decennial (CSV, SingStat) | SingStat | d_0ad604387b5b2dd99fbf48d89cb4f416 | 2026-11 |

- The Master Plan 2019 Land Use layer is "Indicative land use polygon layer… extracted from the Master Plan 2019 that was approved on 18 Nov 2019". It is offered as GeoJSON and KML — [data.gov.sg collection 1646](https://data.gov.sg/collections/1646/view); [dataset page](https://data.gov.sg/dataset/master-plan-2019-land-use-layer)
- data.gov.sg datasets carry the Singapore Open Data Licence, free for personal and commercial use — [data.gov.sg SLA dataset page](https://data.gov.sg/datasets/d_f74e5ee9575e98ba439bee67e8f9b097/view). The API (`https://data.gov.sg/api/action/datastore_search?resource_id=<id>` for tabular data, `https://api-production.data.gov.sg/v2/public/api/collections/<id>/metadata` for metadata) worked without a key on 2 Dec 2026.
- **Historical maps (NUS Libraries):** "Historical Maps of Singapore" holds 31 map sets, scanned and georeferenced by the NUS Department of Geography, published 1846–2010. They include:
  - 1950 RAF aerial-photo mosaic.
  - 1953 ~1:25,000, 12 sheets (Federation of Malaya Survey Dept).
  - 1958 1:63,360, georeferenced with SLA and MINDEF permission.
  - 1963 1:63,360 (Far East Land Forces survey).
  - 1969, 1971, 1974 1:50k, 1983, 2005 1:50k.
  - Sources: [libmaps.nus.edu.sg/maps/1953](https://libmaps.nus.edu.sg/maps/1953); [1958](https://libmaps.nus.edu.sg/maps/1958); [1963](https://libmaps.nus.edu.sg/maps/1963); [1950](https://libmaps.nus.edu.sg/maps/1950); [1969](https://libmaps.nus.edu.sg/maps/1969); [1971](https://libmaps.nus.edu.sg/maps/1971); [1974_50k](https://libmaps.nus.edu.sg/maps/1974_50k); [1983](https://libmaps.nus.edu.sg/maps/1983); [2005_50k](https://libmaps.nus.edu.sg/maps/2005_50k); [NUS Libraries announcement 2018](https://nus.edu.sg/nuslibraries/whats-on-listing/news/2018/05/08/introducing-libmaps-nus-edu-sg)
- **National Archives of Singapore:** about 1,300 topographic maps in the NAS map collection — [BiblioAsia, "Lay of the Land: The NAS Map Collection" (2015)](https://biblioasia.nlb.gov.sg/vol-10/issue-4/jan-march-2015/map-collection/). The search did not surface an online georeferenced NAS viewer.
- **Remote-sensing studies:**
  - Bai et al. (2023), *Remote Sensing* 15(9):2415. Landsat 1973–2020 coastline extraction, from a Landsat 1 scene of 17 Oct 1973 to a Landsat 8 scene of 5 Nov 2020, combined with TerraSAR-X InSAR subsidence. Estimates up to 1.24 m inundation by 2050, with Marina Bay most vulnerable. Open access (MDPI, CC BY) — [MDPI](https://www.mdpi.com/2072-4292/15/9/2415/htm); [DOAJ](https://doaj.org/article/1e6eac4054c24e8fb74e221e88af4f93)
  - PLOS ONE (2021), "Development of spontaneous vegetation on reclaimed land in Singapore measured by NDVI". Annual Landsat composites 1988–2015, finding land area grew by 71 km² over that period (search-snippet summary; the full text was blocked by a bot check) — [PMC7842902](https://pmc.ncbi.nlm.nih.gov/articles/PMC7842902)
  - Sengupta et al. (2023), *Earth's Future*. Global Landsat 2000–2020 reclamation mapping for 135 coastal cities, Singapore among them — [Southampton ePrints PDF](https://eprints.soton.ac.uk/475635/1/Earth_s_Future_2023_Sengupta_Mapping_21st_Century_Global_Coastal_Land_Reclamation.pdf)
  - TU Delft thesis "Singapore's Changing Coastlines" — [TU Delft repository](https://repository.tudelft.nl/record/uuid:71633154-568e-4d3b-a950-c4c0b29bbf2c)

### Inferences
- **Recommended slider stack:**
  - 1950 / 1953 / 1958 / 1963 / 1969 / 1971 / 1974 / 1983: NUS georeferenced raster maps as tile overlays, or digitised coastlines from them.
  - 1973 onward: Landsat, or the Bai et al. 2023 coastlines if the authors share vectors.
  - 1998 / 2008 / 2014 / 2019 / 2025: dissolve the URA "(No Sea)" region boundaries into a land outline for each year.
  - Today: SLA National Map Polygon.
  - Future: hand-digitised indicative polygons for Long Island (Phase 1 ~7 km × ≤1 km west of Bedok Jetty), Changi Bay, Northern Tuas Basin and GSW.
- The "(No Sea)" boundaries follow the planning coastline, which may include land planned but not yet reclaimed, or exclude some offshore islets. Validate them against imagery before treating them as as-built coastlines.
- The land-use layers (MP2003 → MP2025) support a land-use time-slider at roughly 5-year steps. Land-use categories changed between plan editions and will need a crosswalk.

### Gaps
- **Not verified this session** (well-known, but no fetch to confirm current licence and terms):
  - The OneMap API (SLA; base maps and themes; free registration).
  - OpenStreetMap (ODbL) coastline extracts (osmdata.openstreetmap.de).
  - Landsat Collection 2 (USGS, public domain) and Sentinel-2 (Copernicus, free and open from 2015) via Google Earth Engine.
  - Google Earth Engine Timelapse (Singapore reclamation is a common demo).
  - The report writer should present these as candidates and confirm terms.
- NUS libmaps terms of use and tile/WMS access could not be confirmed because the announcement page returned empty. Assume reuse needs permission, given the SLA and MINDEF credits on some sheets.
- I found no official SLA historical coastline series (e.g., coastline vectors by decade). SLA appears to publish only the current National Map Line and Polygon openly.
- I found no peer-reviewed study that gives reclaimed area **by decade** for 1973–2020 in a table. Bai et al. extract the coastlines, but their headline figures are about subsidence.
