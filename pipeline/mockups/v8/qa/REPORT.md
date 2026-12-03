# v7 map accuracy audit and v8 QA gate

## 1. The two client crops

**Crop 2 (cranes on a detached square chunk).** This is `v7_island_2003`. The chunk is a 65 ha rectangular plate (rectangularity 0.92) about 650 m off the Pasir Panjang coast, at 103.7856, 1.2631. It is the middle strip of Pasir Panjang Terminal 3/4, which was reclaimed after 2003.
- v6 `prep_v6.py` builds the 2003 land as `today − then_mask.buffer(15) − (today − f03.buffer(30))`.
- The hand-traced `then_mask` covers only two of the three PPT 3/4 strips.
- MP2003 had already zoned the future berths as PORT, so the 2003 footprint `f03` kept the middle strip.
- It survives as an island in 2003. The cranes are generic `vign_port` tokens placed by zoning on any PORT cell.

**Crop 1 (green oval stadium on a brown/blue blob).** This is `v7_island_2003`, item `old_national_stadium`. The blob is the Kallang Basin and the Kallang/Geylang river mouths. The mask treats them as sea, so `slab()` draws cliff walls along the narrow channels, and the brown walls and blue water get crushed together at island scale. The mistake is consistent across eras: Kallang Basin is sea in every era, while Marina Bay, which is filled land, is painted "water" in every era including 2003.

## 2. Root causes, ranked

**R1. Era land is derived, not modelled.** This is the largest source of visible error. MP footprints include planned reclamation, so land appears early. The 3 km "LATE" discs remove whole circles, so land also vanishes wholesale.

| year | drawn km² | SLA km² | error |
|---|---|---|---|
| 2003 | 713.8 | 693.4 | +20.4 |
| 2008 | 717.8 | 710.2 | +7.6 |
| 2014 | 718.1 | 718.9 | −0.8 |
| 2019 | 718.9 | 725.7 | −6.8 |
| 2025 | 730.9 | 744.3 | −13.4 |

The artefacts:
- Detached plates: the PPT strip, Pulau Bukom split in two, Tekong dike arcs, and smaller plates at Tuas, the Second Link and Changi East.
- Holes at Punggol and Seletar.
- About 32 km² missing compared with OSM: Tekong south, Tuas Port, Changi East and Semakau.
- 13 OSM islands less than 20 % drawn, including Pulau Satumu (so the Raffles Lighthouse stands in open sea) and the Sisters' Islands.

**R2. Water semantics are inverted.** 14.2 km² of estuarine reservoirs and Kallang Basin are drawn as sea, while filled Marina Bay is painted water from 2003 on. They should be inland water on land.

**R3. MP zoning is used as ground truth.** MP2025 marks Paya Lebar Air Base as RESERVE, Kranji Racecourse as RESIDENTIAL, Tanjong Pagar terminal as RESERVE since MP2014, and Sembawang Shipyard as RESERVE. 47 reserve patches covering 843 ha have more than 8 % building cover, so reserve hatching appears over built land, Marina South included.

**R4. Icon declutter hides the icons.** Footprints are inflated up to a 450 m radius and collisions are tested with y×1.6. On island views, MBS knocks out the Flyer, Supertrees, Esplanade, Merlion and ArtScience, and tower tokens in front bury MBS itself. Must-show items are also culled or out of frame in the marina, civic, sentosa, changi and tuas views.

**R5. Timeline pins ignore the year.** `island_2003` carries 400 pins, 397 of them dated after 2003. Pins also use the event's own coordinate instead of the linked item's.

**R6. Smaller issues.** The paya_lebar runway is not clipped to the oval, about 12 catalogue coordinates are wrong, and several plan items sit off today's coast.

## 3. items.csv coordinates

Of 353 rows, 181 matched an OSM feature. There are 12 vetted fixes over 75 m in coord_fixes.csv. The largest are changi_t5 (2131 m), tengah_air_base_expansion (1867 m) and toa_payoh_integrated_development (586 m). Seven items need a manual check: tuas_port, tuas_desalination, tanjong_pagar_terminal, sentosa_merlion, changi_control_tower, new_science_centre and marina_one.

## 4. Timeline pins

- 38 of 298 pins fall off their year's land. 12 of these are real errors.
- 62 pins are more than 1 km from their linked items. The real mismatches include:
  - the Jurong Hill/Dakota event linking two sites 19.7 km apart;
  - the 2017 T4 event linking the parent terminals item instead of `changi_t4`;
  - the PPT and Tuas events sitting about 2 km from their items.

## 5. Fixes for v8, in priority order

1. **Build era land from dated sources.** Use `data/coastline/land_YYYY.geojson`, gated by qa_checks.py (SLA ±1.5 %, no detached plates, no holes > 1 ha). Drop the LATE discs.
2. **Treat reservoirs and Kallang Basin as inland water on land.** Draw Marina Bay as open sea before 2008 and as a reservoir from 2008 (the barrage closed that year).
3. **Override MP zoning for known sites:** PLAB = airport, Kranji = sports, Tanjong Pagar and Sembawang = port until their closure years. Hatch RESERVE only where building cover is below 8 %.
4. **Make must-show landmarks immune to culling.** Use real footprints, give them priority over tokens, and keep tokens out of an icon's front cone.
5. **Pin only events dated ≤ the render year, and place each pin at its linked item.** Fix the event-to-item links listed in section 4.
6. **Apply coord_fixes.csv in the v8 catalogue layer** and resolve the 7 manual-check items.
7. **Reframe the tuas and changi views,** and clip the paya_lebar runway to the oval.
8. **Draw the small southern islands from OSM.**
9. **Keep must_show.json growing.**

## 6. Running the gate

```
python mockups/v8/qa/qa_checks.py --root ROOT \
  --render "mockups/v8/out/*.json" \
  --land "data/coastline/land_{year}.geojson" \
  --annotate --out mockups/v8/qa/results_v8
```

The v7 baseline is 294 FAILs across 27 renders; see results_v7/ for the full breakdown.

(Saved by the coordinator from the audit agent's report; the full original text is in the session transcript.)
