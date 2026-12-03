"""Merge landmarks.csv + projects.csv (+ new items) into items.csv and rebuild timeline links -> timeline_v2.csv.
Usage: uv run -q --python 3.12 --with pandas python -I build.py "<ROOT>"
"""
import json, math, re, sys, os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from new_items import NEW  # noqa: E402

ROOT = sys.argv[1]
CAT = os.path.join(ROOT, "data", "catalog")
L = pd.read_csv(os.path.join(CAT, "landmarks.csv"), dtype=str).fillna("")
P = pd.read_csv(os.path.join(CAT, "projects.csv"), dtype=str).fillna("")
T = pd.read_csv(os.path.join(CAT, "timeline.csv"), dtype=str).fillna("")
S = pd.read_csv(os.path.join(ROOT, "data", "sites_inventory.csv"), dtype=str).fillna("")
NOM = json.load(open(os.path.join(HERE, "nom.json")))
NOM2 = json.load(open(os.path.join(HERE, "nom2.json")))
WP = json.load(open(os.path.join(HERE, "wp.json")))

COLS = ["id", "name", "kind", "category", "status", "lon", "lat", "coord_confidence", "year_from", "year_to",
        "height_m", "floors", "footprint_m", "area_ha", "homes", "designer", "form_notes", "summary", "district",
        "replaces", "source_urls"]
CENTROID = (103.8198, 1.3521)


def hav(lat1, lon1, lat2, lon2):
    R = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def urls(*vals):
    out = []
    for v in vals:
        if isinstance(v, (list, tuple)):
            parts = list(v)
        else:
            parts = re.split(r"[\s;|]+", v or "")
        for u in parts:
            u = u.strip()
            if u.startswith("http") and u not in out:
                out.append(u)
    return " | ".join(out)


# ---------- year parsing ----------
def hist_year(s):
    """Landmark 'opened'/'closed' text -> first year (decades -> decade start)."""
    s = (s or "").strip()
    if not s:
        return "", ""
    m = re.match(r"^(\d{4})$", s)
    if m:
        return int(m.group(1)), ""
    m = re.search(r"(\d{4})", s)
    if m:
        return int(m.group(1)), f"year_from from '{s}' (first year / decade start)"
    return "", f"unparsed '{s}'"


def future_year(s):
    """Project 'completion' text -> first expected year, plus a note when it was not a plain year."""
    s0 = (s or "").strip()
    s = s0.lower()
    if not s:
        return "", ""
    if re.fullmatch(r"\d{4}", s):
        return int(s), ""
    if s in ("decades",) or "no date" in s:
        return "", f"completion '{s0}' has no year; year_from left blank"
    m = re.search(r"(early|mid|late)?-?\s*(\d{3})0s", s)
    m4 = re.search(r"(\d{4})(?!s)", s)
    # whichever comes first in the string wins (ranges -> first year)
    cand = []
    if m:
        q, dec = m.group(1), int(m.group(2)) * 10
        y = dec + {"early": 1, "mid": 5, "late": 8, None: 5}[q]
        cand.append((m.start(), y))
    if m4:
        cand.append((m4.start(), int(m4.group(1))))
    if not cand:
        return "", f"unparsed completion '{s0}'"
    y = sorted(cand)[0][1]
    return y, f"year_from {y} parsed from completion '{s0}'" + (" (decade -> mid-decade convention)" if m and sorted(cand)[0][0] == m.start() else "")


def conf_word(c):
    c = (c or "").lower()
    for w in ("high", "medium", "low"):
        if c.startswith(w):
            return w
    return c or "low"


# ---------- landmarks ----------
items = {}
order = []


def put(rec):
    assert rec["id"] not in items, rec["id"]
    items[rec["id"]] = rec
    order.append(rec["id"])


for r in L.itertuples(index=False):
    yf, nf = hist_year(r.opened)
    yt = ""
    if r.status in ("demolished", "closed"):
        yt, _ = hist_year(r.closed)
    summ = r.why_iconic
    if r.status == "existing" and r.closed:
        summ += f" (Use ended {r.closed}; structure still stands.)"
    if nf:
        summ += f" [{nf}]"
    put(dict(id=r.id, name=r.name, kind="landmark", category=r.category, status=r.status, lon=r.lon, lat=r.lat,
             coord_confidence=r.coord_confidence, year_from=yf, year_to=yt, height_m=r.height_m, floors=r.floors,
             footprint_m=r.footprint_m, area_ha="", homes="", designer=r.architect, form_notes=r.form_notes,
             summary=summ, district=r.district, replaces="", source_urls=urls(r.source_urls)))

# ---------- dedupe map: project id -> landmark id ----------
MERGE = {
    "bird_paradise": "bird_paradise",
    "singapore_oceanarium": "singapore_oceanarium",
    "tuas_nexus": "tuas_nexus",
    "golden_mile_singapore": "golden_mile_complex",
    "rainforest_wild_adventure": "rainforest_wild",
    "jurong_lake_gardens_chinese_japanese": "chinese_japanese_gardens",
    "tuas_port": "tuas_port",
    "singapore_art_museum_bras_basah": "singapore_art_museum_old",
}
# status after merge (None = keep landmark status)
MERGE_STATUS = {"tuas_nexus": "under_construction", "golden_mile_complex": "under_construction"}
MERGE_YEAR_FROM = {"tuas_nexus": 2027}

# replaces: free text stays in summary; id links where the successor sits on the predecessor's site
REPLACES = {
    "kranji_racecourse_estate": ["kranji_racecourse"],
    "former_jurong_bird_park_jurong_hill": ["jurong_bird_park"],
    "national_stadium": ["old_national_stadium"],
    "sentosa_sensoryscape": ["sentosa_merlion"],
    "city_terminals_waterfront": ["tanjong_pagar_terminal"],
    "paya_lebar_air_base_new_town": ["paya_lebar_air_base"],
    "sentosa_island_heart_people_mover": ["sentosa_express"],
    "north_south_corridor": ["rochor_centre"],
    "changi_t5": [],
}

merged_log = []
for r in P.itertuples(index=False):
    yf, note = future_year(r.completion)
    summ = r.description
    if r.replaces:
        summ += f" Site before: {r.replaces}."
    if note:
        summ += f" [{note}]"
    if r.id in MERGE:
        lid = MERGE[r.id]
        it = items[lid]
        merged_log.append((r.id, lid))
        it["summary"] = (it["summary"] + " | Project record (" + r.id + "): " + summ).strip()
        it["source_urls"] = urls(it["source_urls"], r.source_urls)
        for f_it, f_p in (("area_ha", r.area_ha), ("homes", r.homes)):
            if not it[f_it] and f_p:
                it[f_it] = f_p
        if not it["designer"] and r.designer:
            it["designer"] = r.designer
        if lid in MERGE_STATUS:
            it["status"] = MERGE_STATUS[lid]
        if lid in MERGE_YEAR_FROM:
            it["year_from"] = MERGE_YEAR_FROM[lid]
        if lid == "golden_mile_complex":
            it["year_to"] = ""  # building conserved; reopens c. 2029-30 as Golden Mile Singapore
            it["form_notes"] += " | After works (2029-30): " + r.form_notes
        continue
    put(dict(id=r.id, name=r.name, kind="project", category=r.type, status=r.status, lon=r.lon, lat=r.lat,
             coord_confidence=r.coord_confidence, year_from=yf, year_to="", height_m="", floors="", footprint_m="",
             area_ha=r.area_ha, homes=r.homes, designer=r.designer, form_notes=r.form_notes, summary=summ,
             district=r.district, replaces="", source_urls=urls(r.source_urls)))

# ---------- new items ----------
ALIAS = {"changi_prison_gate": "changi_prison"}
for n in NEW:
    key = ALIAS.get(n["id"], n["id"])
    c = n["coord"]
    osm = (NOM.get(key) or [None])[0]
    wp = WP.get(key, {})
    wpc = None
    if wp.get("lat"):
        wpc = (wp["lat"], wp["lon"])
    elif wp.get("wd", {}).get("P625"):
        wpc = tuple(wp["wd"]["P625"][0])
    if c == "osm2":
        osm = (NOM2.get(key) or [None])[0]
        c = "osm"
    if c == "osm":
        lat, lon = osm["lat"], osm["lon"]
        if wpc and hav(lat, lon, *wpc) <= 150:
            conf = "high"
        else:
            conf = "medium"
        note = f"OSM Nominatim {osm['osm']}" + (f"; Wikidata/Wikipedia {hav(lat, lon, *wpc):.0f} m away" if wpc else "")
    elif c == "wp":
        lat, lon = wpc
        conf = "medium"
        note = "Wikipedia/Wikidata coordinate"
        if osm:
            d = hav(lat, lon, osm["lat"], osm["lon"])
            note += f"; OSM hit {d:.0f} m away"
            if d <= 150:
                conf = "high"
    else:
        lat, lon, conf, note = c
    rec = dict(id=n["id"], name=n["name"], kind=n.get("kind", "landmark"), category=n["category"], status=n["status"],
               lon=f"{lon:.5f}", lat=f"{lat:.5f}", coord_confidence=f"{conf} ({note})", year_from=n.get("year_from", ""),
               year_to=n.get("year_to", ""), height_m=n.get("height_m", ""), floors=n.get("floors", ""),
               footprint_m=n.get("footprint_m", ""), area_ha=n.get("area_ha", ""), homes="",
               designer=n.get("designer", ""), form_notes=n["form_notes"], summary=n["summary"],
               district=n["district"], replaces=";".join(n.get("replaces", [])), source_urls=urls(n["source_urls"]))
    put(rec)

for k, v in REPLACES.items():
    if v:
        items[k]["replaces"] = ";".join(v)
for k, it in items.items():
    for rid in [x for x in it["replaces"].split(";") if x]:
        assert rid in items, (k, rid)

# recent completions -> one consistent definition across kinds
for it in items.values():
    if it["status"] == "existing" and str(it["year_from"]).isdigit() and int(it["year_from"]) >= 2023:
        it["status"] = "completed_recently"

items["rail_corridor"]["year_from"] = 2011
items["rail_corridor"]["summary"] += " [year_from set to 2011, when the former KTM line first opened to walkers; the project completion range '2023-2027' covers the upgrading works]"

IT = pd.DataFrame([items[i] for i in order], columns=COLS)
IT.to_csv(os.path.join(CAT, "items.csv"), index=False)
json.dump(merged_log, open(os.path.join(HERE, "merged_log.json"), "w"))

# ---------- timeline links ----------
TOK = {
    "bidadari_estate": ["bidadari_park"], "bidadari_underground_reservoir": ["bidadari_park"],
    "bishan_amk_park": ["bishan_amk_park"], "cck_cemetery_tengah": ["tengah_air_base_expansion"],
    "changi_air_base_east": ["changi_air_base_east_new_runway"], "changi_beach_park_coastal": ["changi_beach_park"],
    "changi_budget_terminal": ["changi_budget_terminal"], "changi_east_t5_3rs": ["changi_t5", "changi_3rs"],
    "changi_naval_base": ["changi_naval_base"], "changi_t2": ["changi_t2_expansion", "changi_airport_terminals"],
    "changi_t3": ["changi_airport_terminals"], "changi_t4": ["changi_airport_terminals"], "chek_jawa": ["pulau_ubin"],
    "chestnut_nature_park": ["chestnut_nature_park"], "circle_line": ["circle_line"], "coney_island": ["coney_island"],
    "cross_island_line": ["cross_island_line_phase1"], "dairy_farm_nature_park": ["dairy_farm_nature_park"],
    "defu_plab_phase1": ["defu_neighbourhood"], "dover_forest": ["dover_forest_ulu_pandan_bto"],
    "downtown_line": ["downtown_line"], "dtss1": ["changi_wrp_phase3_newater3"],
    "east_west_line": [], "gardens_by_the_bay": ["supertree_grove", "flower_dome", "cloud_forest"],
    "gillman_barracks_forest": ["gillman_barracks_housing"], "greater_southern_waterfront": ["city_terminals_waterfront"],
    "gsw_keppel_tanjong_pagar_reclamation": ["city_terminals_waterfront"], "jurong_bird_park_hill": ["jurong_bird_park"],
    "jurong_country_club": ["jld_former_hsr_jurong_country_club"], "jurong_lake_gardens": ["jurong_lake_gardens"],
    "jurong_rock_caverns": ["jurong_rock_caverns"], "keppel_club_telok_blangah": ["berlayar_estate_keppel_club"],
    "keppel_terminal": ["tanjong_pagar_terminal"], "kl_singapore_hsr": ["jld_former_hsr_jurong_country_club"],
    "kranji_marshes": ["kranji_marshes"], "kranji_woodland_afip": ["agri_food_innovation_park"],
    "lazarus_kusu_marine_park": ["lazarus_island", "kusu_island"], "long_island": ["long_island_east_coast"],
    "long_island_prep_phase1": ["long_island_east_coast"], "long_island_prep_phase2": ["long_island_east_coast"],
    "maju_forest": ["maju_forest_sunset_way"], "mandai_wildlife_reserve": ["mandai_wildlife_reserve_rejuvenation"],
    "marina_bay_cruise_centre": ["marina_bay_cruise_centre"], "marina_bay_golf_course": ["bay_east_garden_expansion"],
    "marina_east_desalination": ["keppel_marina_east_desal"], "marina_reservoir_barrage": ["marina_barrage"],
    "mount_pleasant": ["mount_pleasant_housing"], "national_gallery_singapore": ["national_gallery"],
    "national_library_stamford_road": ["old_national_library"],
    "national_library_victoria_street": ["national_library_victoria_st"], "north_east_line": ["north_east_line"],
    "paya_lebar_air_base": ["paya_lebar_air_base"], "pearl_bank": ["pearl_bank_apartments"],
    "pearls_hill": ["pearls_hill_housing"], "psa_supply_chain_hub": ["psa_supply_chain_hub_tuas"],
    "pulau_brani_terminal": ["greater_sentosa_master_plan"], "pulau_ubin_mangroves": ["pulau_ubin"],
    "punggol_lrt": ["punggol_lrt"], "punggol_new_town": ["punggol_waterway_park"],
    "punggol_reservoir": ["punggol_waterway_park"], "serangoon_reservoir": [], "punggol_waterway": ["punggol_waterway_park"],
    "resorts_world_sentosa": ["universal_studios"], "river_wonders": ["river_wonders"],
    "rifle_range_nature_park": ["rifle_range_nature_park"], "rts_link_woodlands": ["rts_link_woodlands_north"],
    "science_centre_jld": ["new_science_centre"], "seletar_airport": ["seletar_airport"],
    "sembawang_shipyard": ["sembawang_shipyard_redevelopment"], "sengkang_lrt": ["sengkang_lrt"],
    "sentosa_express": ["sentosa_express"], "sentosa_monorail": ["sentosa_monorail"],
    "singapore_botanic_gardens": ["botanic_gardens"], "singapore_sports_hub": ["national_stadium"],
    "sisters_islands_marine_park": ["sisters_islands"], "southern_ridges": ["henderson_waves"],
    "sungei_buloh_network": ["sungei_buloh"], "sungei_road": ["sungei_road_market"],
    "tanjong_pagar_terminal": ["tanjong_pagar_terminal"], "tekong_polder": ["tekong_polder"],
    "tekong_south_reclamation": ["tekong_south_civilian"], "tengah_forest_new_town": ["tengah_forest_town"],
    "tengah_service_reservoir": ["tengah_forest_town"], "thomson_east_coast_line": ["thomson_east_coast_line"],
    "thomson_nature_park": ["thomson_nature_park"], "tuas_desalination": ["tuas_desalination"],
    "tuas_port_overall": ["tuas_port"], "tuas_port_phase1": ["tuas_port"],
    "tuas_port_phase2": ["tuas_port_phase2_finger3", "tuas_port"], "underwater_world_singapore": ["underwater_world"],
    "universal_studios_singapore": ["universal_studios"], "windsor_nature_park": ["windsor_nature_park"],
    "seletar_reserve_to_industrial": ["seletar_aerospace_expansion"],
}
# per-event overrides (full replacement of the link list)
OVR = {
    "2004_old_national_library_at_stamford_road_closes": ["old_national_library"],
    "2005_new_national_library_opens_at_victoria_street": ["national_library_victoria_st"],
    "2010_universal_studios_singapore_opens": ["universal_studios"],
    "2007_ndr_punggol_21_plus_and_punggol_waterway": ["punggol_waterway_park"],
    "2007_old_national_stadium_closes": ["old_national_stadium"],
    "2008_jurong_lake_district_and_science_centre_move": ["jurong_lake_district", "new_science_centre", "science_centre"],
    "2008_southern_ridges_and_henderson_waves_open": ["henderson_waves"],
    "2010_old_national_stadium_demolished": ["old_national_stadium"],
    "2011_bukit_timah_railway_station_closes": ["bukit_timah_railway_station", "rail_corridor"],
    "2011_woodleigh_mrt_station_opens": ["north_east_line"],
    "2012_changi_budget_terminal_closes": ["changi_budget_terminal"],
    "2012_port_to_consolidate_at_tuas_announced": ["tuas_port", "city_terminals_waterfront"],
    "2013_cross_island_and_jurong_region_lines_announced": ["cross_island_line_phase1", "jurong_region_line"],
    "2013_changi_east_and_terminal_5_plans_announced": ["changi_t5", "changi_3rs", "changi_east_industrial_zone"],
    "2013_river_safari_opens_at_mandai": ["river_wonders"],
    "2013_paya_lebar_air_base_relocation_announced": ["paya_lebar_air_base", "paya_lebar_air_base_new_town"],
    "2014_new_national_stadium_and_sports_hub_open": ["national_stadium"],
    "2014_mp2014_moves_city_terminals_into_reserve": ["tanjong_pagar_terminal", "city_terminals_waterfront"],
    "2014_mp2014_zones_530_ha_at_changi_east": ["changi_air_base_east_new_runway"],
    "2015_sengkang_lrt": None,
    "2016_kranji_marshes_opens": ["kranji_marshes"],
    "2016_dakota_crescent_residents_relocated": ["dakota_crescent"],
    "2017_tuas_west_extension_opens": ["tuas_west_extension"],
    "2017_tengah_air_base_expansion_announced": ["tengah_air_base_expansion"],
    "2018_rochor_centre_demolition_begins": ["rochor_centre", "north_south_corridor"],
    "2019_mp2019_gives_224_ha_to_tengah_air": ["tengah_air_base_expansion"],
    "2019_ten_mile_junction_lrt_station_closes": [],
    "2019_jurong_lake_gardens_lakeside_garden_opens": ["jurong_lake_gardens"],
    "2019_ndr_2019_coastal_defences_and_east_coast": ["long_island_east_coast"],
    "2019_sentosa_brani_master_plan_unveiled": ["greater_sentosa_master_plan"],
    "2020_changi_t2_shut_for_expansion_t5_work": ["changi_t2_expansion", "changi_t5"],
    "2021_kl_singapore_high_speed_rail_terminated": ["jld_former_hsr_jurong_country_club"],
    "2022_changi_terminal_5_work_to_resume": ["changi_t5"],
    "2022_new_science_centre_to_open_around_2027": ["new_science_centre"],
    "2023_jurong_bird_park_closes": ["jurong_bird_park"],
    "2023_bird_paradise_opens_at_mandai": ["bird_paradise"],
    "2023_kranji_racecourse_closure_announced": ["kranji_racecourse", "kranji_racecourse_estate"],
    "2023_new_science_centre_breaks_ground": ["new_science_centre"],
    "2023_changi_terminal_2_fully_reopens": ["changi_t2_expansion", "changi_airport_terminals"],
    "2024_jurong_lake_gardens_completed": ["chinese_japanese_gardens", "jurong_lake_gardens"],
    "2024_teck_lee_lrt_station_opens": ["punggol_lrt", "punggol_digital_district"],
    "2024_punggol_coast_mrt_station_opens": ["north_east_line", "punggol_digital_district"],
    "2024_kranji_racecourse_holds_last_race": ["kranji_racecourse"],
    "2025_changi_terminal_5_breaks_ground": ["changi_t5"],
    "2025_jurong_hill_tower_and_dakota_blocks_conserved": ["jurong_hill_lookout_tower", "dakota_crescent"],
    "2025_sit_punggol_campus_opens": ["sit_punggol_campus", "punggol_digital_district"],
    "2025_ndr_2025_sembawang_shipyard_and_kranji_towns": ["sembawang_shipyard_redevelopment", "kranji_racecourse_estate"],
    "2025_coastal_barriers_proposed_for_gsw_and_changi": [],
    "2025_mp2025_rezones_paya_lebar_air_base_to": ["paya_lebar_air_base", "paya_lebar_air_base_new_town", "defu_neighbourhood"],
    "2025_mp2025_zones_kranji_racecourse_for_housing": ["kranji_racecourse", "kranji_racecourse_estate"],
    "2025_hume_mrt_station_opens": ["downtown_line"],
    "2026_mandai_wildlife_reserve_fully_opens": ["mandai_wildlife_reserve_rejuvenation", "rainforest_wild"],
    "2026_circle_line_closes_its_loop": ["circle_line_stage6", "circle_line"],
    "2026_tel_stage_5_and_dtl3_extension_open": ["tel5_dtl3e_sungei_bedok", "thomson_east_coast_line", "downtown_line"],
    "2026_rsaf_begins_using_changi_east_4_km": ["changi_air_base_east_new_runway", "changi_3rs", "paya_lebar_air_base"],
    "2026_choa_chu_kang_cemetery_phase_9_exhumations": ["tengah_air_base_expansion"],
    "2026_hong_lim_park_rally_for_maju_forest": ["maju_forest_sunset_way"],
    "2026_pulau_sudong_contingency_runway_lengthened": [],
    "2027_kranji_racecourse_land_returned_scheduled": ["kranji_racecourse", "kranji_racecourse_estate"],
    "2027_new_science_centre_opens_target": ["new_science_centre"],
    "2027_changi_three_runway_system_enters_civil_use": ["changi_3rs"],
    "2027_city_container_terminals_move_to_tuas_scheduled": ["tanjong_pagar_terminal", "city_terminals_waterfront", "tuas_port"],
    "2027_cross_island_line_phase_3_construction_starts": ["cross_island_line_phase3"],
    "2026_cross_island_line_phase_3_alignment_gazetted": ["cross_island_line_phase3"],
    "2015_jurong_east_chosen_as_hsr_terminus": ["jld_former_hsr_jurong_country_club"],
    "2016_jurong_country_club_acquired_for_hsr": ["jld_former_hsr_jurong_country_club"],
    "2018_punggol_digital_district_unveiled": ["punggol_digital_district"],
    "2023_new_central_housing_districts_unveiled": ["marina_south_housing", "pearls_hill_housing", "bukit_timah_turf_city"],
    "2021_golden_mile_complex_gazetted_for_conservation": ["golden_mile_complex"],
    "2024_founders_memorial_construction_begins": ["founders_memorial"],
    "2024_marina_bay_golf_course_closes": ["bay_east_garden_expansion"],
    "2024_woodlands_checkpoint_44_ha_reclamation_set": ["woodlands_checkpoint_extension", "woodlands_checkpoint"],
}

STOP = set("the of and a an to in at on for opens open opened completed complete closes closed begins first new "
           "singapore station mrt lrt line park plan announced phase s is by from with as stage".split())


GENERIC = set("""marina bay south east west north sentosa tengah punggol changi airport island islands jurong tower keppel
bukit timah outram rochor woodlands housing town hill gardens garden southern waterfront greater centre center railway terminal
seletar street victoria harbourfront world pagar tanjong kallang mandai kranji pasir ris sungei road bridge district estate
complex river lake nature national building hub integrated development redevelopment master old former expansion extension
lakeside reservoir east coast sengkang bedok tampines orchard downtown core resort""".split())


def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2}


itlist = list(items.values())
before_rows = sum(any(t in set(L.id) | set(P.id) for t in v.split("|")) for v in T.links if v)
before_tok = [t for v in T.links if v for t in v.split("|")]
tok_hit_before = sum(t in set(L.id) | set(P.id) for t in before_tok)
site_ids = set(S.id)

rows = []
fuzzy_added = []
for r in T.to_dict("records"):
    toks = [t for t in r["links"].split("|") if t]
    national = r["coord_confidence"] == "national" or (abs(float(r["lon"]) - CENTROID[0]) < 1e-4 and abs(float(r["lat"]) - CENTROID[1]) < 1e-4)
    if r["id"] in OVR and OVR[r["id"]] is not None:
        ids = list(OVR[r["id"]])
    else:
        ids = []
        for t in toks:
            if t in items:
                ids.append(t)
            for x in TOK.get(t, []):
                ids.append(x)
    # fuzzy: name-token overlap with title AND within 600 m
    if not national:
        lat, lon = float(r["lat"]), float(r["lon"])
        tw = words(r["title"] + " " + r["place"])
        for it in itlist:
            try:
                d = hav(lat, lon, float(it["lat"]), float(it["lon"]))
            except ValueError:
                continue
            if d < 600 and it["id"] not in ids:
                nw = words(it["name"]) - GENERIC
                ov = (tw - GENERIC) & nw
                if ov and len(ov) / max(1, len(nw)) >= 0.5 and r["id"] not in OVR:
                    ids.append(it["id"])
                    fuzzy_added.append((r["id"], it["id"], round(d), sorted(ov)))
    if national:
        ids = []
    ids = list(dict.fromkeys(ids))
    for i in ids:
        assert i in items, (r["id"], i)
    r2 = dict(r)
    r2["site_ids"] = ";".join(t for t in toks if t in site_ids)
    r2["links"] = ";".join(ids)
    r2["item_ids"] = ";".join(ids)
    r2["pin"] = 0 if national else 1
    r2["added"] = ""
    rows.append(r2)

# ---------- missing lifecycle events ----------
KNOWN_DATES = {  # item id -> {year: date} for added events, only where sourced in item rows / Wikidata
    "thomson_nature_park": {2019: "2019-10-12"}, "windsor_nature_park": {2017: "2017-04-22"},
    "changi_naval_base": {2004: "2004-05-21"}, "jurong_rock_caverns": {2014: "2014-09-02"},
    "indian_heritage_centre": {2015: "2015-05-07"}, "escape_theme_park": {2011: "2011-11-26"},
    "sembawang_hot_spring": {2020: "2020-01-04"}, "tuas_desalination": {2005: "2005-09-13"},
    "ns_square": {}, "rifle_range_nature_park": {2022: "2022-11-12"},
    "the_float_marina_bay": {}, "tiger_sky_tower": {2004: "2004-02-07", 2018: "2018-12-28"},
    "sentosa_musical_fountain": {2007: "2007-03-26"}, "underwater_world": {2016: "2016-06-26"},
    "singapore_oceanarium": {2025: "2025-07-24"}, "rainforest_wild": {2025: "2025-03-12"},
    "dakota_crescent": {}, "keppel_sakra_cogen": {2026: "2026-05"}, "sembcorp_jurong_island_ccgt": {2026: "2026-10"},
}


def slug(s):
    s = re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")
    return "_".join(s.split("_")[:8])


def short(name):
    n = re.sub(r"\s*\(.*?\)", "", name).strip()
    return n


linked = {}
for r in rows:
    for i in r["item_ids"].split(";"):
        if i:
            linked.setdefault(i, set()).add(int(r["year"]))

CATMAP_L = {"transport": "transport", "nature": "nature", "infrastructure": "utility", "residential_icon": "housing"}
CATMAP_P = {"transport": "transport", "housing": "housing", "airport": "port_airport", "port": "port_airport",
            "infrastructure": "utility", "nature": "nature", "reclamation": "reclamation"}
PORTISH = {"tuas_port", "pasir_panjang_terminal", "tanjong_pagar_terminal", "marina_bay_cruise_centre",
           "changi_budget_terminal", "changi_naval_base", "seletar_airport", "changi_airport_terminals"}
added = []
skipped = []
TITLE_OVR = {("escape_theme_park", "year_to"): "Escape Theme Park closes",
             ("sentosa_musical_fountain", "year_to"): "Sentosa Musical Fountain closes",
             ("tiger_sky_tower", "year_to"): "Tiger Sky Tower closes and is dismantled",
             ("dakota_crescent", "year_to"): "Dakota Crescent demolition ends (six blocks kept)",
             ("tengah_parc_point", "year_from"): "Parc Point neighbourhood centre opens in Tengah"}
EXTRA_SRC = {"tengah_parc_point": ["https://www.hdb.gov.sg/hdb-pulse/news/2025/supermarket-food-court-and-wellness-trail-to-open-at-tengahs-newest-neighbourhood-centre-in-1q-2026",
                                   "https://www.littledayout.com/parc-point-tengah-food-shops/"]}
SHORT = {"grange_house_orchard": "Grange House live venue", "cgh_capacity_expansion": "CGH bed expansion",
         "sgh_outram_campus": "SGH Elective Care Centre", "lentor_hills_estate": "Lentor Hills estate",
         "changi_wrp_phase3_newater3": "Changi WRP Phase 3 / NEWater 3", "dtss_phase2": "DTSS Phase 2",
         "ytl_powerseraya_h2_ccgt": "YTL PowerSeraya H2-ready plant", "mandai_rainforest_resort": "Mandai Rainforest Resort",
         "minion_land_uss": "Minion Land at Universal Studios", "pasir_ris_town_centre_ith": "Pasir Ris Town Centre hub",
         "shaw_tower_redevelopment": "New Shaw Tower", "the_kallang_precinct_refresh": "The Kallang precinct refresh",
         "jurong_gateway_hub_ith": "Jurong Gateway Hub (ITH)", "bulim_square_jid": "Bulim Square (JID)",
         "keppel_sakra_cogen": "Keppel Sakra Cogen plant", "sembcorp_jurong_island_ccgt": "Sembcorp 600 MW H2-ready plant",
         "tengah_parc_point": "Parc Point (Tengah)", "tuas_port_phase2_finger3": "Tuas Port Finger 3 berths", "east_coast_integrated_depot": "East Coast Integrated Depot",
         "buddha_tooth_relic": "Buddha Tooth Relic Temple", "parkroyal_on_pickering": "Parkroyal Pickering",
         "supreme_court_new": "New Supreme Court building", "lasalle": "LASALLE McNally campus", "ntu_the_hive": "NTU The Hive",
         "macritchie_treetop_walk": "MacRitchie TreeTop Walk", "woodlands_health_campus": "Woodlands Health Campus",
         "tampines_north_polyclinic": "Tampines North Polyclinic", "singapore_art_museum_old": "SAM Bras Basah building"}
for it in itlist:
    for which in ("year_from", "year_to"):
        y = it[which]
        if not str(y).isdigit():
            continue
        y = int(y)
        if not (2003 <= y <= 2027):
            continue
        have = linked.get(it["id"], set())
        if y in have or (which == "year_from" and (y - 1 in have or y + 1 in have) and it["id"] in ("sit_punggol_campus",)):
            continue
        if which == "year_from" and "decade" in it["summary"] and it["kind"] == "project":
            skipped.append((it["id"], y)); continue
        future = it["status"] in ("under_construction", "planned", "announced") and which == "year_from"
        nm = SHORT.get(it["id"], short(it["name"]))
        if which == "year_to":
            verb = {"demolished": "demolished", "closed": "closes"}.get(it["status"], "closes")
            if it["id"] == "the_float_marina_bay":
                verb = "dismantled"
            title = f"{nm} {verb}"
            cat = "demolition_closure"
        else:
            if future and y < 2026:
                title = f"{nm}: first phase completes (progressive)"
            elif future:
                title = f"{nm} due for completion (target)"
            elif it["kind"] == "project" or it["category"] in ("residential_icon", "cbd_tower"):
                title = f"{nm} completed"
            else:
                title = f"{nm} opens"
            cat = CATMAP_P.get(it["category"]) if it["kind"] == "project" else CATMAP_L.get(it["category"])
            cat = cat or "landmark_open"
            if it["id"] in PORTISH:
                cat = "port_airport"
        title = TITLE_OVR.get((it["id"], which), title)
        if len(title) > 60:
            nm2 = nm[: 60 - (len(title) - len(nm)) - 1].rstrip() + "…"
            title = title.replace(nm, nm2)
        date = KNOWN_DATES.get(it["id"], {}).get(y, str(y))
        first = re.split(r"(?<=[.!?])\s", it["summary"].split(" | ")[0])[0][:220]
        if which == "year_to":
            summ = f"{it['name']}: {('demolished' if it['status']=='demolished' else 'closed')} in {y}. {first}"
        elif future:
            summ = f"{it['name']} is scheduled to be completed around {y} (status at 2 Dec 2026: {it['status'].replace('_', ' ')}). {first}"
        else:
            summ = f"{it['name']} opened/completed in {y}. {first}"
        mag, unit = "", ""
        if it["homes"]:
            mag, unit = it["homes"], "homes"
        elif it["height_m"] and it["category"] in ("cbd_tower", "residential_icon", "modern_icon", "mixed_use"):
            mag, unit = it["height_m"], "m tall"
        elif it["area_ha"]:
            mag, unit = it["area_ha"], "ha"
        eid = f"{y}_{slug(title)}"
        k = 2
        while any(r["id"] == eid for r in rows):
            eid = f"{y}_{slug(title)}_{k}"; k += 1
        rows.append(dict(id=eid, date=date, year=str(y), category=cat, title=title, summary=summ, place=nm,
                         lon=it["lon"], lat=it["lat"], coord_confidence=conf_word(it["coord_confidence"]),
                         magnitude=mag, unit=unit, links=it["id"], source_urls=urls(it["source_urls"], EXTRA_SRC.get(it["id"], [])), site_ids="",
                         item_ids=it["id"], pin=1, added="1"))
        linked.setdefault(it["id"], set()).add(y)
        added.append((eid, it["id"], which))


MANUAL = [
    dict(id="2004_old_changi_prison_demolished_gate_kept", date="2004", year="2004", category="demolition_closure",
         title="Old Changi Prison demolished; gate and turrets kept",
         summary="The 1936 Changi Prison, a WWII POW camp, was demolished in 2004 for the new Changi Prison Complex; the entrance gate, two turrets and a wall section were kept and later gazetted as a national monument.",
         item="changi_prison_gate"),
    dict(id="2015_capitol_theatre_reopens_as_capitol_singapore", date="2015", year="2015", category="landmark_open",
         title="Capitol Theatre reopens in Capitol Singapore",
         summary="The restored 1930 Capitol Theatre reopened in 2015 as part of the Capitol Singapore redevelopment (with Capitol Building and Stamford House), after closing in 1998.",
         item="capitol_singapore"),
]
for m in MANUAL:
    it = items[m.pop("item")]
    rows.append(dict(m, place=short(it["name"]), lon=it["lon"], lat=it["lat"], coord_confidence=conf_word(it["coord_confidence"]),
                     magnitude="", unit="", links=it["id"], source_urls=it["source_urls"], site_ids="", item_ids=it["id"], pin=1, added="1"))
    added.append((m["id"], it["id"], "manual"))


def sortkey(r):
    d = r["date"]
    pad = d + ("-12-32" if len(d) == 4 else "-32" if len(d) == 7 else "")
    return (pad, r["id"])


rows.sort(key=sortkey)
TV = pd.DataFrame(rows)
TV["added_in_merge"] = TV.pop("added")
cols = list(T.columns) + ["item_ids", "pin", "site_ids", "added_in_merge"]
TV[cols].to_csv(os.path.join(CAT, "timeline_v2.csv"), index=False)

# ---------- report ----------
after_rows_orig = sum(1 for r in rows if not r["added"] and r["item_ids"])
pinned_orig = sum(1 for r in rows if not r["added"] and r["pin"] == 1)
stats = dict(items=len(IT), by_kind=IT.kind.value_counts().to_dict(), by_status=IT.status.value_counts().to_dict(),
             by_category=IT.category.value_counts().to_dict(), merged=merged_log,
             timeline_rows=len(TV), added_events=len(added),
             orig_rows=len(T), orig_rows_with_links=int((T.links != "").sum()),
             before_rows_resolving=before_rows, before_tokens=len(before_tok), before_tokens_resolving=tok_hit_before,
             after_orig_rows_with_item=after_rows_orig, orig_pinned=pinned_orig,
             orig_national=sum(1 for r in rows if not r["added"] and r["pin"] == 0),
             fuzzy_added=fuzzy_added)
json.dump(stats, open(os.path.join(HERE, "stats.json"), "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in stats.items() if k not in ("fuzzy_added",)}, indent=1, default=str))
print("FUZZY:", *fuzzy_added, sep="\n  ")
print("ADDED:", *added, sep="\n  ")
print("SKIPPED (decade-only year):", skipped)
for r in rows:
    if not r["added"] and r["item_ids"]:
        print("LINK", r["id"], "=>", r["item_ids"])
for r in rows:
    if r["added"]:
        print("NEWEV", r["date"], r["category"], "|", r["title"])
print("UNLINKED pinned original events:")
for r in rows:
    if not r["added"] and r["pin"] == 1 and not r["item_ids"]:
        print("  ", r["id"], "|", r["place"], "|", r["links"] if False else "", r["site_ids"])
