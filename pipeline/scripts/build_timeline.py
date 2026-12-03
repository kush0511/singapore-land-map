#!/usr/bin/env python3
"""Build ROOT/data/catalog/timeline.csv: dated physical/land-change events in Singapore, 2003-2027."""
import csv, re, sys
from collections import Counter
from urllib.parse import quote

ROOT = sys.argv[1]

def W(t):
    return "https://en.wikipedia.org/wiki/" + quote(t.replace(" ", "_"), safe="_(),")

# ---- frequently used sources -------------------------------------------------
SURB = "https://surbanajurong.com/sector/tuas-view-reclamation/"
BIBLIO = "https://biblioasia.nlb.gov.sg/vol-13/issue-1/apr-jun-2017/land-from-sand/"
SLA_DS = "https://data.gov.sg/datasets/d_f74e5ee9575e98ba439bee67e8f9b097/view"
NLB_ITLOS = "https://eresources.nlb.gov.sg/infopedia/articles/SIP_1009_2010-05-14.html"
MPA_P1 = "https://mpa.gov.sg/docs/mpalibraries/media-releases/2023/media-release-and-annex_tuas-port-phase-1-awards"
MOT_P1 = "https://www.mot.gov.sg/news-resources/newsroom/remarks-by-minister-for-transport-mr-s-iswaran-at-the-mpa-25th-anniversary-completion-of-tuas-port-phase-1-reclamation-event/"
MPA_CAISSON = "https://www.mpa.gov.sg/media-centre/details/final-caisson-installed-for-tuas-terminal-phase-1"
BOSK = "https://boskalis.com/press/press-releases-and-company-news/boskalis-receives-eur-300-million-letter-of-award-for-singapore-finger-pier-3-development"
BAIRD = "https://www.bairdmaritime.com/shipping/ports/tuas-port-northern-berth-reclamation"
MPA_AR25 = "https://www.mpa.gov.sg/api/media/f520f5e0-28b0-49bc-8785-86134fadfbc8/MPA-AR2025.pdf"
SHIPGAZ = "https://www.shippingazette.com/news/9261100000268"
MAGZ_NTB = "https://www.magzter.com/stories/newspaper/The-Straits-Times/JTC-TO-RECLAIM-172HA-IN-TUAS-FOR-INDUSTRIAL-USE-AND-BETTER-PORT-LINKS"
PMN48 = "https://www.mpa.gov.sg/api/media/867de683-9523-4b32-a0f6-8a624adbfba6/pn48-26.pdf"
PUB_TEK = "https://www.pub.gov.sg/Resources/News-Room/PressReleases/2025/09/Tekong-Polder"
MALAY_TEK = "https://www.malaymail.com/news/singapore/2025/09/08/singapore-reclaims-800ha-at-pulau-tekong-in-first-below-sea-level-project-to-cut-sand-use/190428"
DUTCH = "https://www.dutchwatersector.com/news/singapore-to-adopt-dutch-polder-concept-as-new-land-reclamation-method-at-pulau-tekong"
CNA_TEK = "https://www.channelnewsasia.com/singapore/pulau-tekong-expanded-saf-training-mindef-4971616"
PMO_NDR26 = "https://www.pmo.gov.sg/newsroom/ndr2026/"
MS_NDR26 = "https://mothership.sg/2026/08/ndr-2026-summary/"
STAR_TEK = "https://www.thestar.com.my/aseanplus/aseanplus-news/2026/08/24/singapore-studying-plans-to-link-pulau-tekong-to-mainland-via-undersea-tunnels"
YAHOO_WI = "https://sg.news.yahoo.com/ndr-2026-pore-merge-several-130612053.html"
METI = "https://www.meti.gov.sg/newsroom/oral-reply-to-pq-on-proportion-of-vacant-industrial-land-on-jurong-island-and-tapping-this-space-before-land-reclamation-for-new-western-island/"
URA_LI = "https://www.ura.gov.sg/land-planning/planning-strategies/urban-resilience/long-island/"
URA_PR2650 = "https://www.ura.gov.sg/news/media/pr26-50/"
MS_LI = "https://mothership.sg/2026/06/long-island-preparatory-works/"
HDB_GSW_ES = "https://www.hdb.gov.sg/-/media/about-us/our-role/plan-and-design-towns/planning-with-the-environment-in-mind/Proposed-Land-Reclamation-at-Keppel-and-Tanjong-Pagar-Terminals-ES-Executive-Summary.pdf"
MS_WCP = "https://mothership.sg/2024/03/jtc-reclaim-land-woodlands-checkpoint/"
N99_WCP = "https://www.99.co/singapore/insider/jtc-44ha-land-reclamation-woodlands-checkpoint/"
CAG_CE = "https://www.changiairport.com/en/corporate/about-us/future-developments/changi-east.html"
AVW_T5 = "https://aviationweek.com/air-transport/airports-networks/changi-airport-starts-work-terminal-5"
MALAY_RWY = "https://www.malaymail.com/news/singapore/2026/09/29/singapore-air-force-begins-using-new-changi-runway-as-paya-lebar-move-looms/236938"
MOT_3RS = "https://www.mot.gov.sg/news-resources/newsroom/written-reply-to-parliamentary-question-on-update-on-expected-completion-date-for-third-runway-at-changi-airport-and-impact-on-passenger-and-flight-handling-capacities/"
MINDEF26 = "https://www.mindef.gov.sg/news-and-events/latest-releases/14jan26-pq/"
SLA_TAB = "https://sla.gov.sg/articles/press-releases/2017/tengah-air-base-to-be-expanded-to-free-up-paya-lebar-air-base-for-future-development"
MND_TAB = "https://www.mnd.gov.sg/newsroom/press-releases/view/tengah-air-base-to-be-expanded-to-free-up-paya-lebar-air-base-for-future-development"
NEA_CCK = "https://www.nea.gov.sg/our-services/after-death/choa-chu-kang-exhumation-programme"
NEA_P9 = "https://www.nea.gov.sg/docs/default-source/our-services/after-death/notice-of-exhumation-for-cck-phase-9.pdf"
URA_PLAB = "https://www.ura.gov.sg/land-planning/master-plan/master-plan-2025/regional-plans/east/paya-lebar-air-base/"
YAHOO_PLAB = "https://sg.finance.yahoo.com/news/relocation-paya-lebar-air-free-071633589.html"
URA_2225 = "https://www.ura.gov.sg/news/media/pr22-25/"
URA_2532 = "https://www.ura.gov.sg/news/media/pr25-32/"
URA_2564 = "https://www.ura.gov.sg/news/media/pr25-64/"
MALAY_DMP = "https://www.malaymail.com/news/singapore/2025/06/27/singapore-to-build-80000-new-homes-across-10-sites-under-ura-draft-master-plan-2025/181866"
N99_DMP = "https://www.99.co/singapore/insider/ura-draft-master-plan-2025/"
URA_SEMB = "https://www.ura.gov.sg/land-planning/master-plan/master-plan-2025/regional-plans/north/sembawang-shipyard/"
EDGE_NDR25 = "https://www.edgeprop.sg/property-news/pm-wong-singapores-north-set-revival-new-housing-rts-link-and-shipyard-makeover"
TOC_GOLF = "https://www.theonlinecitizen.com/2025/07/07/four-golf-courses-to-close-by-2035-as-singapore-reclaims-land-for-housing-and-national-needs"
MLAW_GOLF = "https://www.mlaw.gov.sg/updates-on-the-use-of-golf-course-sites-with-leases-expiring-in-the-next-10-years/"
MCCY_MEGC = "https://www.mccy.gov.sg/about-us/news-and-resources/plans-for-mandai-executive-golf-course/"
BLOOM_MBGC = "https://www.bloomberg.com/news/articles/2024-06-30/singapore-has-only-one-public-golf-course-left-as-marina-bay-site-closes"
MND_LUP = "https://www.mnd.gov.sg/docs/default-source/mnd-documents/publications-documents/land-use-plan.pdf"
URA_DC0827 = "https://www.ura.gov.sg/guidelines/archived-circulars/dc08-27/"
URA_DC1920 = "https://www.ura.gov.sg/Corporate/Guidelines/Circulars/dc19-20"
PG_MP14 = "https://www.propertyguru.com.sg/property-management-news/2014/6/42653/ura-gazettes-master-plan-2014"
URA_PREV = "https://www.ura.gov.sg/Corporate/Planning/Master-Plan/Previous-Master-Plans"
DGS_MP03 = "https://data.gov.sg/datasets/d_78c9a05019ea8594a657c192bddcd2d6/view"
DGS_MP08 = "https://data.gov.sg/datasets/d_70c30cbe7e5cc1286e7ed9fdea27ce28/view"
DGS_MP14 = "https://data.gov.sg/datasets/d_6c3e60b98c170edc47024795330c1353/view"
DGS_MP19 = "https://data.gov.sg/datasets/d_90d86daa5bfaa371668b84fa5f01424f/view"
DGS_MP25 = "https://data.gov.sg/datasets/d_7a03324bed531cdff76a16239b0e84e1/view"
LTA_CCL6 = "https://www.lta.gov.sg/content/ltagov/en/newsroom/2026/5/news-releases/circle-line-stage-6-to-open-for-public-preview-on-4-july-2026.html"
MSN_CCL6 = "https://mustsharenews.com/circle-line-complete-12-july/"
LTA_TEL5 = "https://www.lta.gov.sg/content/ltagov/en/newsroom/2026/11/news-releases/tel5-dtl3e-passenger-service-26-dec-2026.html"
LTA_RTS = "https://www.lta.gov.sg/content/ltagov/en/newsroom/2026/10/news-releases/grantors-informed-rts-link-service-targeted-feb-2027.html"
STAR_RTS = "https://www.thestar.com.my/news/nation/2026/10/02/jb-singapore-rts-link-to-commence-operations-in-february-2027"
LTA_RAIL26 = "https://www.lta.gov.sg/content/ltagov/en/newsroom/2026/3/news-releases/next-phase-of-rail-development.html"
SLA_CRL3 = "https://www.sla.gov.sg/news/press-release/cross-island-line-phase-3-to-connect-jurong-lake-district-to-gul-circle-with-four-new-stations/"
LTA_RAIL23 = "https://www.lta.gov.sg/content/ltagov/en/newsroom/2023/12/news-releases/the-rail-report-construction-in-full-swing-for-jrl-crl.html"
MS_RWA = "https://mothership.sg/2026/05/rainforest-wild-aventure-east-opening/"
MTI_RWA = "https://www.mti.gov.sg/newsroom/speech-by-minister-in-charge-of-trade-relations-grace-fu-at-the-opening-of-rainforest-wild-adventure-east/"
MOE_SC22 = "https://www.moe.gov.sg/news/press-releases/20221202-new-science-centre-in-jurong-lake-district-to-open-around-2027---an-exciting-destination-for-all-ages-to-encounter-science-and-technology"
MOE_SC23 = "https://www.moe.gov.sg/news/press-releases/20231101-groundbreaking-ceremony-for-new-science-centre"
MS_SC23 = "https://mothership.sg/2023/11/new-science-centre/"
JLD_TL = "https://jld.gov.sg/opportunity/timeline"
MS_FM = "https://mothership.sg/2024/06/founders-memorial-construction-begins-2028"
NP_RC21 = "https://www.nparks.gov.sg/news/2021/3/rail-corridor-central-reopens-to-bring-nature-heritage-and-recreation-closer-to-singaporeans"
URA_RC21 = "https://www.ura.gov.sg/news/media/pr21-05/"
NP_BTRS = "https://nparks.gov.sg/news/2022/6/new-bukit-timah-railway-station-community-node-welcomes-visitors--with-restored-railway-heritage-features-and-lush-gardens"
NP_RCN = "https://www.nparks.gov.sg/news/2023/2/rail-corridor-north-opens-to-public"
PMO_PPT = "https://www.pmo.gov.sg/Newsroom/transcript-speech-prime-minister-lee-hsien-loong-opening-pasir-panjang-terminal-phases-3"
MPA_PPT12 = "https://www.mpa.gov.sg/media-centre/details/speech-by-mr-lui-tuck-yew-minister-for-transport-at-unveiling-the-future---the-launch-of-pasir-panjang-terminal-phases-3-and-4-on-1-october-2012-6-10pm-at-psa-auditorium"
MPA_FUT = "https://mpa.gov.sg/maritime-singapore/port-of-the-future"
PSA_TUAS = "https://www.globalpsa.com/psa-new-chapter-tuas-port-singapore/"
MPA_TERM = "https://www.mpa.gov.sg/port-marine-ops/operations/port-infrastructure/terminals"
MOT_TPT = "https://www.mot.gov.sg/news-resources/newsroom/speech-by-minister-khaw-boon-wan-at-psa-s-commemorative-event-for-tanjong-pagar-terminal/"
LTA_LORNIE = "https://lta.gov.sg/content/ltagov/en/newsroom/2018/10/2/new-southbound-lornie-highway-to-open-on-28-october-2018.html"
YAHOO_LORNIE = "https://sg.news.yahoo.com/northbound-lanes-lornie-highway-open-19-april-010233358.html"
PG_BB = "https://www.propertyguru.com.sg/property-management-news/2013/8/42561/bukit-brown-graves-to-make-way-for-new-road-in-q4-2"
SCMP_BB = "https://www.scmp.com/news/asia/southeast-asia/article/2180501/singapore-digs-graves-build-new-motorways-including-bukit"
NP_JLG = "https://nparks.gov.sg/news/2024/9/nparks-completes-jurong-lake-gardens-with-opening-of-rejuvenated-chinese-and-japanese-gardens"
CAG_T2 = "https://changi-airport.mynewsdesk.com/pressreleases/refreshed-changi-airport-terminal-2-fully-reopens-3283210"
SLA_RCC = "https://sla.gov.sg/articles/press-releases/2017/raffles-country-club-site-identified-for-the-kuala-lumpur-singapore-high-speed-rail-cross-island-mrt-lines-western-depot-and-other-transport-related-needs"
STAR_RCC = "https://www.thestar.com.my/business/business-news/2017/01/05/raffles-country-club-to-make-way-for-hsr-project"
N99_GSWBTO = "https://www.99.co/singapore/insider/first-bto-greater-southern-waterfront-october-2025/"
EDGE_BERL = "https://www.edgeprop.sg/property-news/berlayar-estate-former-keppel-club-site-see-7000-hdb-flats-first-bto-launch-october"
MS_KEPPEL25 = "https://mothership.sg/2025/09/10000-new-homes-to-be-built-at-former-keppel-golf-course-site-with-green-spaces-waterfront-views/"
EDGE_KEPPEL22 = "https://edgeprop.sg/property-news/hdb-build-6000-flats-keppel-club-site-greater-souther-waterfront"
HDB_LAKEVIEW = "https://www.hdb.gov.sg/hdb-pulse/news/2026/hdb-to-launch-three-bto-projects-at-lakeview-and-shunfu-from-june-2026"
NP_BIDA = "https://nparks.gov.sg/news/2024/9/opening-of-bidadari-park-and-alkaff-lake-marks-another-milestone-in-realising-the-vision-for-bidadari-estate"
NP_KM = "https://www.nparks.gov.sg/news/2016/1/enhancing-biodiversity-in-the-new-kranji-marshes"
NP_SBWR14 = "https://nparks.gov.sg/news/2014/12/sungei-buloh-wetland-reserves-31-hectare-extension-opens-to-the-public"
NP_MM18 = "https://nparks.gov.sg/news/2018/10/mandai-mangrove-and-mudflat-will-be-conserved-as-a-nature-park"
NP_SBNPN = "https://www.nparks.gov.sg/news/2020/8/new-sungei-buloh-nature-park-network-to-expand-singapore%E2%80%99s-natural-capital-along-our-northern-coasts-as-part-of-efforts-to-make-singapore-a-city-in-nature"
NP_RR = "https://nparks.gov.sg/news/2022/11/nparks-opens-singapores-newest-nature-park-rifle-range-nature-park-to-conserve-our-natural-heritage-and-provide-more-opportunities-for-nature-recreation"
NP_TNP = "https://nparks.gov.sg/news/2019/10/nparks-opens-thomson-nature-park,-singapore%e2%80%99s-seventh-nature-park,-rich-in-both-natural-and-cultural-heritage"
NP_CNP = "https://www.nparks.gov.sg/news/2017/2/nparks-opens-northern-portion-of-chestnut-nature-park"
NP_WNP = "https://nparks.gov.sg/news/2017/4/nparks-opens-windsor-nature-park"
NCMP26 = "https://www.nparks.gov.sg/docs/default-source/resources/2026/nature-conservation-masterplan.pdf"
SEL_T = "https://changi-airport.mynewsdesk.com/pressreleases/seletar-airport-commences-operations-at-new-passenger-terminal-2799565"
NLB_SEMAKAU = "https://eresources.nlb.gov.sg/infopedia/articles/SIP_1008_2010-03-22.html"
MSE_SEMAKAU = "https://www.mse.gov.sg/latest-news/written-reply-to-parliamentary-question-on-new-western-island-and-semakau-landfill/"
LTA_ROCHOR = "https://lta.gov.sg/content/ltagov/en/newsroom/2018/6/2/demolition-of-rochor-centre-to-begin-on-26-june-2018.html"
SKY_PB = "https://www.skyscrapercenter.com/building/pearl-bank-apartments/14788"
PG_GMC = "https://www.propertyguru.com.sg/property-management-news/2021/10/201785/golden-mile-complex-now-a-conserved-building"
MS_TENGAH23 = "https://mothership.sg/2023/10/15-minute-walk-main-road-tengah"
JTC_SIT = "https://www.jtc.gov.sg/about-jtc/news-and-stories/press-releases/pdd-sit-officially-opens-punggol-campus"
PMO_PDD = "https://www.pmo.gov.sg/newsroom/dpm-teo-chee-hean-launch-punggol-digital-district-pdd-masterplan-and-exhibition/"
PUB_CP25 = "https://www.pub.gov.sg/Resources/News-Room/PressReleases/2025/03/Urgency-to-Strengthen-Coastal-Defences"
PUB_CB25 = "https://www.pub.gov.sg/Resources/News-Room/PressReleases/2025/08/Coastal-Barriers"
AG_CPLAW = "https://www.allenandgledhill.com/sg/publication/articles/32626/coastal-protection-and-other-amendments-bill-to-safeguard-singapore-s-coastline-against-rising-sea-levels-and-extreme-weather-events-passed"
MSE_CPBILL = "https://www.mse.gov.sg/latest-news/introduction-of-coastal-protection-bill-/"
PUB_CODE26 = "https://www.pub.gov.sg/Resources/News-Room/PressReleases/2026/06/New-Code-of-Practice-on-Coastal-Protection-to-strengthen-Singapore-coastal-resilience"
PUB_BIDA = "https://pub.gov.sg/Resources/News-Room/PressReleases/2024/06/Bidadari-Underground-Service-Reservoir"
PUB_TENGAH = "https://www.pub.gov.sg/Resources/News-Room/PressReleases/2026/06/PUB-completes-construction-of-Tengah-Service-Reservoir"
JTC_JRC = "https://www.jtc.gov.sg/jurongisland/jrc"
ST_LCK = "https://www.straitstimes.com/singapore/environment/farmland-south-of-lim-chu-kang-to-be-zoned-for-defence-land-further-north-to-be-used-for-agriculture"
WS_LCK = "https://wildshores.blogspot.com/2026/05/plans-will-relocate-food-farms-to-wrap.html"
BRIT_30 = "https://britcham.org.sg/news/singapore-drops-30-30-farming-goal-sets-revised-targets-fibre-and-protein-2035"
MS_MAJU = "https://mothership.sg/2026/07/hdb-sunset-way-maju-forest-plans-not-final/"
AJ_MAJU = "https://www.aljazeera.com/news/2026/8/28/singapores-plans-to-clear-forest-for-homes-lead-to-rare-public-protests"
MSN_MAJU = "https://mustsharenews.com/gillman-barracks-maju-forest/"
CNA_PR = "https://www.channelnewsasia.com/singapore/hdb-pasir-ris-new-neighbourhood-plans-feedback-6573751"
MS_DOVER21 = "https://mothership.sg/2021/07/dover-forest-new-nature-park"
MS_DOVER22 = "https://mothership.sg/2022/10/ulu-pandan-bto-dover-3000"
MND_CF = "https://www.mnd.gov.sg/newsroom/parliament-matters/q-as/view/written-answer-by-ministry-of-national-development-on-whether-there-will-be-a-review-of-the-status-of-clementi-forest-and-other-forests-earmarked-for-potential-development"
MTI_KRANJI = "https://www.mti.gov.sg/-/media/MTI/Newsroom/Press-Releases/2021/02/Annex---Factsheet-on-development-works-at-Kranji-(1).pdf"
MS_KRANJI = "https://mothership.sg/2021/02/kranji-woodland"
MS_TENGAHF = "https://mothership.sg/2019/01/nature-society-tengah-forest-town"
NP_UBIN = "https://nparks.gov.sg/docs/default-source/resources/2023/handbook-habitat-restoration-chapter20.pdf"
HDB_MTP = "https://www.hdb.gov.sg/about-us/news-and-publications/press-releases/23112021-New-Public-Housing-Mount-Pleasant-Area"
URA_2340 = "https://www.ura.gov.sg/Corporate/Media-Room/Media-Releases/pr23-40"
BLOOM_SAND = "https://www.bloomberg.com/news/articles/2019-07-04/malaysia-bans-all-sea-sand-exports-on-environmental-concern"
TTG_SB = "https://www.ttgasia.com/2019/09/26/master-plan-to-reshape-singapores-sentosa-brani-islands-revealed/"
EDGE_KRANJI = "https://www.edgeprop.sg/property-news/singapore-turf-club-closure-could-field-30000-new-homes"
GREENPLAN = "https://www.greenplan.gov.sg/"
MS_TONGKANG = None
GIS1925 = "file:data/derived/change_2019_2025.geojson"
GIS1419 = "file:data/derived/change_2014_2019.geojson"
GIS0814 = "file:data/derived/change_2008_2014.geojson"
GIS0308 = "file:data/derived/change_2003_2008.geojson"
GISAREA = "file:data/derived/area_by_group.csv"
CHUA26 = "https://iopscience.iop.org/article/10.1088/2515-7620/ae60cd"

NAT = (103.8198, 1.3521)  # national-level events placed at island centroid

# (date, category, title, summary, place, lon, lat, coord_conf, magnitude, unit, links, [sources])
E = []
def ev(*a):
    E.append(a)

# ============================ 2003 ============================
ev("2003-01-18","transport","Sengkang LRT East Loop opens",
   "The first Sengkang LRT loop began service, feeding the North East Line's Sengkang hub.",
   "Sengkang",103.8952,1.3917,"medium",5,"stations","sengkang_lrt",[W("Sengkang LRT line")])
ev("2003-06-20","transport","North East Line opens",
   "Singapore's first fully automated heavy-rail line opened from HarbourFront to Punggol.",
   "HarbourFront to Punggol",103.8733,1.3501,"low",20,"km","north_east_line",[W("North East MRT line")])
ev("2003-09-04","reclamation","Malaysia takes Tekong and Tuas reclamation to ITLOS",
   "Malaysia sought provisional measures at the Law of the Sea tribunal against Singapore's reclamation at Pulau Tekong and Tuas.",
   "Pulau Tekong and Tuas",104.05,1.405,"low","","","tekong_reclamation_2000_scheme",[NLB_ITLOS])
ev("2003","zoning_plan","Master Plan 2003 gazetted",
   "URA's Master Plan 2003 set the zoning baseline for this timeline, with about 77,401 ha of zoned footprint and 12,082 ha held as Reserve.",
   "Singapore (national)",*NAT,"national",77401,"ha","mp2003",[URA_PREV,DGS_MP03,GISAREA])
ev("2003-12-31","reclamation","Land area stands at 693.4 km² (SLA)",
   "SLA's registered land area was 693.4 km² at end-2003, the starting point for the 2003-2026 growth shown on this timeline.",
   "Singapore (national)",*NAT,"national",693.4,"km2","",[SLA_DS])

# ============================ 2004 ============================
ev("2004-03-31","demolition_closure","Old National Library at Stamford Road closes",
   "The red-brick National Library closed after 44 years and was demolished for the Fort Canning Tunnel despite public protest.",
   "Stamford Road",103.8496,1.2967,"medium","","","national_library_stamford_road",[W("Old National Library Building")])
ev("2004-04-20","transport","Nicoll Highway collapses during Circle Line works",
   "A cut-and-cover tunnel for the Circle Line caved in, killing four workers and forcing a realignment of the line and Nicoll Highway.",
   "Nicoll Highway",103.8655,1.3005,"medium","","","circle_line",[W("Nicoll Highway collapse")])
ev("2004-05-21","port_airport","Changi Naval Base opens on Changi East land",
   "The navy's main base opened on land reclaimed at Changi East, freeing waterfront at Brani for the port.",
   "Changi East",104.0105,1.3215,"medium","","","changi_naval_base",[W("Changi Naval Base")])
ev("2004","reclamation","Changi East reclamation completed",
   "The last of five reclamation phases (1992-2004) finished, adding more than 2,000 ha later used for the airport's third runway, T5 and the naval base.",
   "Changi East",104.01,1.34,"medium",2000,"ha","changi_east_reclamation",[BIBLIO])

# ============================ 2005 ============================
ev("2005-01-29","transport","Punggol LRT East Loop and Sengkang West Loop open",
   "LRT service reached Punggol new town's eastern half and Sengkang's western half, the start of Punggol 21 rail access.",
   "Punggol and Sengkang",103.9025,1.4052,"medium","","","punggol_lrt|sengkang_lrt",[W("Punggol LRT line"),W("Sengkang LRT line")])
ev("2005-03-16","demolition_closure","Sentosa Monorail closes",
   "The 1982 Sentosa monorail stopped running and was later dismantled, making way for the Sentosa Express.",
   "Sentosa",103.8255,1.2545,"low","","","sentosa_monorail",[W("Sentosa Monorail")])
ev("2005-04-26","reclamation","Singapore and Malaysia settle Johor Strait case",
   "A settlement agreement ended the ITLOS reclamation dispute and set up joint monitoring of the Johor Strait.",
   "Johor Strait",104.05,1.405,"low","","","tekong_reclamation_2000_scheme",[NLB_ITLOS])
ev("2005-07-22","landmark_open","New National Library opens at Victoria Street",
   "The 16-storey National Library Building replaced the demolished Stamford Road library.",
   "Victoria Street",103.8543,1.2977,"high","","","national_library_victoria_street",[W("National Library, Singapore")])
ev("2005-09","utility","First desalination plant opens at Tuas",
   "SingSpring's Tuas plant began producing desalinated water, Singapore's 'fourth national tap'.",
   "Tuas",103.63,1.30,"low",30,"mgd","tuas_desalination",[W("Water supply and sanitation in Singapore")])
ev("2005","nature","Mangrove restoration begins at Chek Jawa",
   "NParks started active mangrove restoration at an abandoned prawn pond on Pulau Ubin, the start of Ubin's habitat restoration work.",
   "Pulau Ubin (Chek Jawa)",103.99,1.41,"medium","","","pulau_ubin_mangroves",[NP_UBIN])

# ============================ 2006 ============================
ev("2006-01-15","transport","Buangkok MRT station opens",
   "The North East Line's Buangkok station opened after standing unused since 2003.",
   "Buangkok",103.8930,1.3829,"high",1,"stations","north_east_line",[W("Buangkok MRT station")])
ev("2006-03-26","port_airport","Changi Budget Terminal opens",
   "A low-cost terminal opened at Changi for budget carriers; it closed in 2012 to make room for T4.",
   "Changi Airport",103.9880,1.3380,"medium","","","changi_budget_terminal",[W("Changi Airport")])
ev("2006","demolition_closure","Bidadari Cemetery exhumation completed",
   "Exhumation of the Bidadari cemeteries, begun in 2001, finished, clearing about 93 ha that later became an HDB estate and park.",
   "Bidadari",103.8700,1.3350,"medium",93,"ha","bidadari_estate",[W("Bidadari Cemetery")])
ev("2006-10-07","landmark_open","VivoCity opens at HarbourFront",
   "Singapore's then-largest mall opened on the HarbourFront waterfront opposite Sentosa.",
   "HarbourFront",103.8222,1.2643,"high","","","vivocity",[W("VivoCity")])

# ============================ 2007 ============================
ev("2007-01-15","transport","Sentosa Express opens",
   "A 2.1 km monorail from VivoCity across to Sentosa began service.",
   "HarbourFront to Sentosa",103.8240,1.2580,"medium",2.1,"km","sentosa_express",[W("Sentosa Express")])
ev("2007-02","reclamation","Indonesia bans sand exports to Singapore",
   "Indonesia, which had supplied over 90% of Singapore's imported sand, banned exports, pushing reclamation toward new methods.",
   "Singapore (national)",*NAT,"national","","","",[W("Land reclamation in Singapore")])
ev("2007-06-30","demolition_closure","Old National Stadium closes",
   "The 1973 National Stadium at Kallang held its last event before redevelopment into the Sports Hub.",
   "Kallang",103.8743,1.3043,"high","","","old_national_stadium|singapore_sports_hub",[W("National Stadium, Singapore (1973)")])
ev("2007-07","nature","Chek Jawa boardwalk opens",
   "A 1.1 km boardwalk opened at Chek Jawa, the Ubin wetland spared from reclamation in 2001.",
   "Pulau Ubin (Chek Jawa)",103.9915,1.4090,"medium",1.1,"km","chek_jawa",[W("Chek Jawa")])
ev("2007-08-19","announcement","NDR: Punggol 21-plus and Punggol Waterway",
   "The National Day Rally relaunched Punggol new town with a 4 km waterway and waterfront housing.",
   "Punggol",103.9050,1.4050,"medium","","","punggol_waterway|punggol_new_town",[W("Punggol Waterway Park")])
ev("2007-11-15","transport","Farmway Sengkang LRT station opens",
   "A previously unopened station on the Sengkang West Loop began service.",
   "Sengkang",103.8898,1.3972,"high",1,"stations","sengkang_lrt",[W("Farmway LRT station")])
ev("2007-12-31","reclamation","Land area passes 700 km²",
   "SLA's registered land area reached 705.1 km² at end-2007, up 5.6 km² in a year.",
   "Singapore (national)",*NAT,"national",705.1,"km2","",[SLA_DS])

# ============================ 2008 ============================
ev("2008-01-09","port_airport","Changi Airport Terminal 3 opens",
   "T3 opened with capacity for 22 million passengers a year.",
   "Changi Airport",103.9864,1.3557,"high",22,"million pax/yr","changi_t3",[W("Changi Airport")])
ev("2008-02-11","landmark_open","Singapore Flyer opens",
   "The 165 m observation wheel at Marina Centre began public rides; it was officially opened on 15 April 2008.",
   "Marina Centre",103.8631,1.2893,"high",165,"m","singapore_flyer",[W("Singapore Flyer")])
ev("2008-04-04","zoning_plan","Jurong Lake District and Science Centre move announced",
   "URA unveiled the Jurong Lake District blueprint and plans to relocate the Science Centre beside Chinese Garden MRT.",
   "Jurong Lake District",103.7370,1.3340,"medium",410,"ha","jurong_lake_district|science_centre_jld",[W("Science Centre Singapore"),JLD_TL])
ev("2008-05","nature","Southern Ridges and Henderson Waves open",
   "A 10 km chain of parks and bridges linked Mount Faber, Telok Blangah Hill and Kent Ridge.",
   "Southern Ridges",103.8159,1.2757,"medium",10,"km","southern_ridges|henderson_waves",[W("Southern Ridges"),W("Henderson Waves")])
ev("2008","utility","Deep Tunnel Sewerage System Phase 1 completed",
   "The 48 km DTSS Phase 1 tunnel and Changi Water Reclamation Plant replaced older eastern plants, releasing land.",
   "Changi",103.9750,1.3220,"low",48,"km","dtss1",[W("Deep Tunnel Sewerage System")])
ev("2008-09-20","transport","Kallang-Paya Lebar Expressway fully opens",
   "The 12 km KPE, mostly underground, opened end to end between the ECP and TPE.",
   "Kallang to Paya Lebar",103.8890,1.3300,"low",12,"km","kpe",[W("Kallang–Paya Lebar Expressway")])
ev("2008-11-01","landmark_open","Marina Barrage opens, creating Marina Reservoir",
   "A dam across the Marina Channel turned Marina Bay into a freshwater reservoir draining one-sixth of Singapore; it was officially opened on 31 October 2008.",
   "Marina Channel",103.8712,1.2807,"high",10000,"ha catchment","marina_barrage|marina_reservoir_barrage",[W("Marina Barrage")])
ev("2008-12-05","zoning_plan","Master Plan 2008 gazetted",
   "MP2008 was gazetted on 5 December 2008, bringing in the Jurong Lake District and Marina Bay plans.",
   "Singapore (national)",*NAT,"national",77663,"ha","mp2008",[URA_DC0827,DGS_MP08])
ev("2008-12","zoning_plan","MP2008 zones 279 ha of new Changi East land",
   "GIS comparison shows two patches (146 and 133 ha) of newly reclaimed Changi East land entering the plan as Reserve.",
   "Changi East",104.0500,1.3496,"gis",279,"ha","changi_east_reclamation",[GIS0308,DGS_MP08])
ev("2008","reclamation","Tuas View reclamation completed",
   "The 2000-2008 Tuas View scheme added about 1,908 ha of industrial land, Tuas's largest single reclamation.",
   "Tuas View",103.6150,1.3100,"low",1908,"ha","tuas_view_reclamation",[SURB])

# ============================ 2009 ============================
ev("2009-02-28","transport","East-West Line extended to Joo Koon",
   "The Boon Lay Extension added Pioneer and Joo Koon stations.",
   "Pioneer and Joo Koon",103.6780,1.3277,"medium",2,"stations","east_west_line",[W("East–West MRT line")])
ev("2009-05-28","transport","Circle Line Stage 3 opens (Bartley to Marymount)",
   "The first Circle Line section opened with six stations.",
   "Bartley to Marymount",103.8640,1.3517,"low",6,"stations","circle_line",[W("Circle MRT line")])
ev("2009-07-21","landmark_open","ION Orchard opens",
   "The 218 m ION Orchard mall and tower opened over Orchard MRT station.",
   "Orchard Road",103.8319,1.3040,"high","","","ion_orchard",[W("ION Orchard")])
ev("2009-09-25","reclamation","Jurong Island reclamation completed",
   "Seven islets of about 991 ha were merged into a 3,000 ha petrochemical island, about 20 years ahead of schedule.",
   "Jurong Island",103.7000,1.2650,"medium",3000,"ha","jurong_island",[ "https://www.mti.gov.sg/newsroom/mr-lim-hng-kiang-at-the-jurong-island-reclamation-completion-ceremony--25-sep-09/"])
ev("2009-12","housing","Pinnacle@Duxton completed",
   "HDB's seven 50-storey towers with 1,848 flats and sky bridges were handed over at Cantonment Road.",
   "Tanjong Pagar",103.8413,1.2775,"high",1848,"homes","pinnacle_duxton",[W("The Pinnacle@Duxton")])
ev("2009","nature","Dairy Farm Nature Park opens",
   "A 63 ha nature park opened on the western flank of Bukit Timah Nature Reserve.",
   "Dairy Farm",103.7740,1.3640,"medium",63,"ha","dairy_farm_nature_park",[W("Dairy Farm Nature Park")])

# ============================ 2010 ============================
ev("2010-02-14","landmark_open","Resorts World Sentosa opens",
   "The 49 ha integrated resort on Sentosa opened its casino, the first of its attractions.",
   "Sentosa",103.8205,1.2540,"high",49,"ha","resorts_world_sentosa",[W("Resorts World Sentosa")])
ev("2010-03-18","landmark_open","Universal Studios Singapore opens",
   "Southeast Asia's first Universal theme park soft-opened within Resorts World Sentosa.",
   "Sentosa",103.8238,1.2540,"high",20,"ha","universal_studios_singapore",[W("Universal Studios Singapore")])
ev("2010-04-17","transport","Circle Line Stages 1-2 open (Dhoby Ghaut to Bartley)",
   "Eleven more Circle Line stations opened through Kallang and Paya Lebar.",
   "Dhoby Ghaut to Bartley",103.8820,1.3060,"low",11,"stations","circle_line",[W("Circle MRT line")])
ev("2010-04-24","landmark_open","Helix Bridge opens",
   "A 280 m double-helix pedestrian bridge opened across the Marina Bay basin.",
   "Marina Bay",103.8603,1.2876,"high",280,"m","helix_bridge",[W("Helix Bridge")])
ev("2010-04-27","landmark_open","Marina Bay Sands opens",
   "The integrated resort opened on Marina South reclaimed land; its SkyPark followed on 23 June 2010.",
   "Marina South",103.8607,1.2834,"high",15.5,"ha","marina_bay_sands",[W("Marina Bay Sands")])
ev("2010","demolition_closure","Old National Stadium demolished",
   "Demolition of the Kallang stadium began in 2010 to clear the site for the Sports Hub.",
   "Kallang",103.8743,1.3043,"high","","","old_national_stadium|singapore_sports_hub",[W("National Stadium, Singapore (1973)")])

# ============================ 2011 ============================
ev("2011-06-20","transport","Woodleigh MRT station opens",
   "The North East Line's Woodleigh station opened ahead of the Bidadari estate.",
   "Woodleigh",103.8709,1.3393,"high",1,"stations","north_east_line|bidadari_estate",[W("Woodleigh MRT station")])
ev("2011-06-30","demolition_closure","KTM trains leave Tanjong Pagar railway station",
   "The last train left Tanjong Pagar; from 1 July 2011 KTM terminated at Woodlands and the railway land returned to Singapore.",
   "Tanjong Pagar railway station",103.8378,1.2753,"high",24,"km of rail corridor","tanjong_pagar_railway_station|rail_corridor",[W("Tanjong Pagar railway station")])
ev("2011-07-01","demolition_closure","Bukit Timah railway station closes",
   "The station closed with the end of KTM service south of Woodlands; tracks were lifted later in 2011.",
   "Bukit Timah",103.7727,1.3404,"high","","","rail_corridor",[W("Bukit Timah railway station")])
ev("2011-07","nature","Former railway land opens as Green Corridor",
   "After the tracks were removed, the 24 km former KTM line was opened to walkers, the start of the Rail Corridor.",
   "Rail Corridor",103.7775,1.3369,"low",24,"km","rail_corridor",[W("Rail Corridor (Singapore)")])
ev("2011-07","nature","Punggol and Serangoon reservoirs completed",
   "Two estuary reservoirs dammed in the north-east, with Marina, raised water catchment from half to two-thirds of land.",
   "Punggol / Serangoon",103.9100,1.3950,"medium","","","punggol_reservoir|serangoon_reservoir",["https://biblioasia.nlb.gov.sg/vol-14/issue-1/apr-jun-2018/four-taps-sg-water/"])
ev("2011-10-08","transport","Circle Line Stages 4-5 open (Marymount to HarbourFront)",
   "The western arc of the Circle Line opened with 16 stations.",
   "Marymount to HarbourFront",103.7900,1.3050,"low",16,"stations","circle_line",[W("Circle MRT line")])
ev("2011-10-23","nature","Punggol Waterway opens",
   "A 4.2 km man-made waterway linking Punggol and Serangoon reservoirs opened through the new town.",
   "Punggol",103.9050,1.4050,"medium",4.2,"km","punggol_waterway",[W("Punggol Waterway Park")])

# ============================ 2012 ============================
ev("2012-01-14","transport","Circle Line extension to Marina Bay opens",
   "Bayfront and Marina Bay stations opened on the Circle Line extension.",
   "Marina Bay",103.8590,1.2820,"medium",2,"stations","circle_line",[W("Circle MRT line")])
ev("2012-03","nature","Bishan-Ang Mo Kio Park river naturalised",
   "A 2.7 km concrete canal was turned into a meandering river in a 62 ha park, a flagship ABC Waters project.",
   "Bishan",103.8440,1.3627,"medium",62,"ha","bishan_amk_park",[W("Bishan-Ang Mo Kio Park")])
ev("2012-05-26","port_airport","Marina Bay Cruise Centre opens",
   "A cruise terminal able to berth the largest cruise ships opened at Marina South.",
   "Marina South",103.8638,1.2701,"high","","","marina_bay_cruise_centre",[W("Marina Bay Cruise Centre Singapore")])
ev("2012-06-29","landmark_open","Gardens by the Bay opens",
   "The 54 ha Bay South garden with its conservatories and Supertrees opened on reclaimed Marina South land.",
   "Marina South",103.8636,1.2816,"high",54,"ha","gardens_by_the_bay",[W("Gardens by the Bay")])
ev("2012-09-25","demolition_closure","Changi Budget Terminal closes",
   "The budget terminal closed after six years and was demolished to make way for Terminal 4.",
   "Changi Airport",103.9880,1.3380,"medium","","","changi_budget_terminal|changi_t4",[W("Changi Airport")])
ev("2012-10-01","announcement","Port to consolidate at Tuas announced",
   "The government announced that container operations would move to a new Tuas mega-port as city terminal leases expire in 2027.",
   "Tuas / city terminals",103.6200,1.2400,"low","","","tuas_port_overall|greater_southern_waterfront",[MPA_PPT12])

# ============================ 2013 ============================
ev("2013-01-01","transport","Cheng Lim Sengkang LRT station opens",
   "Another long-dormant Sengkang LRT station began service as housing around it filled in.",
   "Sengkang",103.8936,1.3962,"high",1,"stations","sengkang_lrt",[W("Cheng Lim LRT station")])
ev("2013-01","zoning_plan","Land Use Plan targets 76,600 ha by 2030",
   "MND's Land Use Plan, published with the Population White Paper, set a 2030 land target of 76,600 ha, up from about 71,000 ha in 2010.",
   "Singapore (national)",*NAT,"national",76600,"ha","",[MND_LUP])
ev("2013-01-17","announcement","Cross Island and Jurong Region lines announced",
   "The 2013 Land Transport Master Plan added the Cross Island and Jurong Region lines to the rail plan.",
   "Singapore (national)",103.7900,1.3600,"low","","","cross_island_line|jurong_region_line",[W("Cross Island MRT line"),W("Jurong Region MRT line")])
ev("2013-04-03","landmark_open","River Safari opens at Mandai",
   "A river-themed wildlife park opened beside the Singapore Zoo.",
   "Mandai",103.7900,1.4036,"medium","","","river_wonders|mandai_wildlife_reserve",[W("River Wonders")])
ev("2013-08-18","announcement","Paya Lebar Air Base relocation announced",
   "PM Lee announced the air base would move from the 2030s, freeing about 800 ha and lifting height limits in the north-east.",
   "Paya Lebar Air Base",103.9107,1.3577,"gis",800,"ha","paya_lebar_air_base",[YAHOO_PLAB])
ev("2013-08-18","announcement","Southern Waterfront City announced",
   "The same Rally said the city port would move to Tuas, opening the southern waterfront for a new city district.",
   "Tanjong Pagar to Pasir Panjang",103.8200,1.2700,"low",1000,"ha port land","greater_southern_waterfront",[W("Greater Southern Waterfront")])
ev("2013-08-18","announcement","Changi East and Terminal 5 plans announced",
   "Plans for Terminal 5 and a three-runway system on the 1,080 ha Changi East site were announced; land preparation began in 2014.",
   "Changi East",104.0000,1.3450,"medium",1080,"ha","changi_east_t5_3rs",[CAG_CE])
ev("2013","demolition_closure","Bukit Brown graves exhumed for new road",
   "Exhumation of about 3,700-4,150 graves began from late 2013 for the Lornie Highway, continuing past Qing Ming 2014.",
   "Bukit Brown",103.8200,1.3360,"medium",4153,"graves","bukit_brown_lornie_highway",[PG_BB,SCMP_BB])
ev("2013-12-22","transport","Downtown Line Stage 1 opens",
   "Six stations from Bugis to Chinatown opened through Marina Bay.",
   "Bugis to Chinatown",103.8540,1.2880,"low",6,"stations","downtown_line",[W("Downtown MRT line")])
ev("2013-12-29","transport","Marina Coastal Expressway opens",
   "A 5 km expressway, including Singapore's first undersea road tunnel, opened under Marina South.",
   "Marina South",103.8580,1.2720,"medium",5,"km","mce",[W("Marina Coastal Expressway")])

# ============================ 2014 ============================
ev("2014-06-06","zoning_plan","Master Plan 2014 gazetted",
   "MP2014 was gazetted along with 75 newly conserved buildings proposed in the Draft Master Plan 2013.",
   "Singapore (national)",*NAT,"national",78195,"ha","mp2014",[PG_MP14,DGS_MP14])
ev("2014-06","zoning_plan","MP2014 rezones 568 ha of Tengah to residential",
   "GIS comparison shows the largest MP2008-to-MP2014 change: 568 ha of Reserve at Tengah zoned for the new town.",
   "Tengah",103.7339,1.3647,"gis",568,"ha","tengah_forest_new_town",[GIS0814,DGS_MP14])
ev("2014-06","zoning_plan","MP2014 zones about 1,064 ha for Tuas Port",
   "GIS shows industrial land and sea at Tuas (patches of 360, 287, 266 and 151 ha) zoned Port in MP2014.",
   "Tuas",103.6300,1.2400,"gis",1064,"ha","tuas_port_overall",[GIS0814,DGS_MP14])
ev("2014-06","zoning_plan","MP2014 moves city terminals into Reserve",
   "GIS shows 263 ha of Tanjong Pagar and Keppel port land rezoned to Reserve ahead of the 2027 port exit.",
   "Tanjong Pagar / Keppel",103.8369,1.2644,"gis",263,"ha","tanjong_pagar_terminal|keppel_terminal|greater_southern_waterfront",[GIS0814,DGS_MP14])
ev("2014-06","zoning_plan","MP2014 zones 530 ha at Changi East for defence",
   "GIS shows 530 ha of Changi East Reserve land zoned Special Use (defence) in MP2014.",
   "Changi East",104.0140,1.3351,"gis",530,"ha","changi_air_base_east",[GIS0814,DGS_MP14])
ev("2014-06-29","transport","Punggol LRT West Loop opens",
   "Three stations on the Punggol West Loop began service.",
   "Punggol",103.8980,1.4060,"medium",3,"stations","punggol_lrt",[W("Punggol LRT line")])
ev("2014-06-30","landmark_open","New National Stadium and Sports Hub open",
   "The 55,000-seat domed stadium opened in the 35 ha Sports Hub on the old stadium site.",
   "Kallang",103.8743,1.3043,"high",35,"ha","singapore_sports_hub|national_stadium",[W("Singapore Sports Hub")])
ev("2014-07","nature","Sisters' Islands Marine Park designated",
   "Singapore's first marine park, about 40 ha around the Sisters' Islands and nearby reefs, was established.",
   "Sisters' Islands",103.8330,1.2130,"medium",40,"ha","sisters_islands_marine_park",[NCMP26,W("Sisters' Islands Marine Park")])
ev("2014-09-02","utility","Jurong Rock Caverns open",
   "Underground oil storage about 130 m under Jurong Island opened, saving about 60 ha of surface land.",
   "Jurong Island (Banyan Basin)",103.6800,1.2600,"low",60,"ha saved","jurong_rock_caverns",[JTC_JRC])
ev("2014-11-23","transport","Marina South Pier MRT station opens",
   "The North-South Line was extended one station to Marina South Pier.",
   "Marina South",103.8630,1.2712,"high",1,"stations","north_south_line",[W("Marina South Pier MRT station")])
ev("2014-12-06","nature","Sungei Buloh Wetland Reserve extension opens",
   "A 31 ha extension opened, completing phase two of the reserve's master plan.",
   "Sungei Buloh",103.7270,1.4460,"medium",31,"ha","sungei_buloh_network",[NP_SBWR14])

# ============================ 2015 ============================
ev("2015-02-28","reclamation","Tuas Port Phase 1 reclamation begins",
   "Work began on 294 ha of new land behind a 221-caisson seawall, the first stage of the Tuas mega-port.",
   "Tuas",103.6301,1.2498,"medium",294,"ha","tuas_port_phase1",[MPA_P1,MOT_P1])
ev("2015-05","announcement","Jurong East chosen as HSR terminus",
   "Jurong East was named the Singapore terminus of the planned Kuala Lumpur-Singapore high-speed rail.",
   "Jurong Lake District",103.7310,1.3340,"low","","","jurong_country_club|kl_singapore_hsr",[W("Kuala Lumpur–Singapore high-speed rail")])
ev("2015-06-23","port_airport","Pasir Panjang Terminal Phases 3-4 open",
   "PM Lee opened the S$3.5 billion expansion, planned for 15 mega-ship berths.",
   "Pasir Panjang",103.7750,1.2750,"medium",15,"berths","pasir_panjang_terminal",[PMO_PPT])
ev("2015-06-27","transport","Kupang Sengkang LRT station opens",
   "A further Sengkang West Loop station began service.",
   "Sengkang",103.8814,1.3982,"high",1,"stations","sengkang_lrt",[W("Kupang LRT station")])
ev("2015-07-04","nature","Botanic Gardens inscribed as UNESCO World Heritage",
   "The Singapore Botanic Gardens became the country's first World Heritage Site.",
   "Tanglin",103.8159,1.3138,"high",82,"ha","singapore_botanic_gardens",[W("Singapore Botanic Gardens")])
ev("2015-07-11","utility","Semakau Landfill Phase II completed",
   "A new single-cell landfill phase opened on the offshore landfill, extending its life to about 2035.",
   "Pulau Semakau",103.7650,1.2050,"low","","","semakau_landfill",[NLB_SEMAKAU,"https://www.nea.gov.sg/docs/default-source/e-services-forms-docs/forms/semakau-brochure.pdf"])
ev("2015-09","housing","Bidadari's first BTO flats launched",
   "HDB launched the first flats in the Bidadari estate on the former cemetery land.",
   "Bidadari",103.8730,1.3370,"medium","","","bidadari_estate",[W("Bidadari Park"),W("Bidadari Cemetery")])
ev("2015-10-22","nature","Coney Island Park opens",
   "A rustic 50 ha park opened on the reclaimed island off Punggol.",
   "Coney Island",103.9210,1.4085,"medium",50,"ha","coney_island",[W("Coney Island, Singapore")])
ev("2015-11-24","landmark_open","National Gallery Singapore opens",
   "The former Supreme Court and City Hall reopened as the National Gallery.",
   "Civic District",103.8516,1.2903,"high","","","national_gallery_singapore",[W("National Gallery Singapore")])
ev("2015","housing","SkyVille and SkyTerrace at Dawson completed",
   "HDB's Dawson flagship high-rise projects in Queenstown were completed.",
   "Queenstown (Dawson)",103.8090,1.2948,"medium","","","skyville_dawson",[W("SkyVille @ Dawson")])
ev("2015-12-27","transport","Downtown Line Stage 2 opens",
   "Twelve stations from Bukit Panjang to Rochor opened along the Bukit Timah corridor.",
   "Bukit Panjang to Rochor",103.7950,1.3300,"low",12,"stations","downtown_line",[W("Downtown MRT line")])

# ============================ 2016 ============================
ev("2016-02-01","nature","Kranji Marshes opens",
   "A 56.8 ha freshwater marsh opened as part of the Sungei Buloh master plan's third phase.",
   "Kranji",103.7330,1.4330,"medium",56.8,"ha","kranji_marshes|sungei_buloh_network",[NP_KM,W("Kranji Marshes")])
ev("2016-02-29","transport","Sam Kee Punggol LRT station opens",
   "A Punggol West Loop station opened as new flats were completed.",
   "Punggol",103.9049,1.4097,"high",1,"stations","punggol_lrt",[W("Sam Kee LRT station")])
ev("2016-06-26","demolition_closure","Underwater World Sentosa closes",
   "The 1991 oceanarium on Sentosa closed for good and was later demolished.",
   "Sentosa",103.8137,1.2577,"medium","","","underwater_world_singapore",[W("Underwater World Singapore")])
ev("2016","announcement","Jurong Country Club acquired for HSR",
   "The government acquired the golf club's land for the planned high-speed rail terminus.",
   "Jurong",103.7310,1.3340,"low","","","jurong_country_club",["https://www.99.co/singapore/insider/golf-courses-redeveloped-housing/"])
ev("2016-09","housing","Tengah new town plans unveiled",
   "HDB revealed plans for Tengah, a 'forest town' of about 42,000 homes on 700 ha of mostly secondary forest.",
   "Tengah",103.7350,1.3540,"medium",42000,"homes","tengah_forest_new_town",[W("Tengah, Singapore")])
ev("2016-11","reclamation","Pulau Tekong polder project announced",
   "HDB announced it would reclaim about 810 ha off Tekong using a Dutch-style polder below sea level.",
   "Pulau Tekong (north-west)",104.0200,1.4150,"medium",810,"ha","tekong_polder",[DUTCH])
ev("2016-12","nature","Chestnut Nature Park opens (south)",
   "The southern part of the 81 ha nature park buffering the Central Catchment opened; the northern part followed in February 2017.",
   "Chestnut Avenue",103.7770,1.3750,"medium",81,"ha","chestnut_nature_park",[NP_CNP])
ev("2016-12","demolition_closure","Dakota Crescent residents relocated",
   "Residents left one of Singapore's oldest public housing estates; some blocks were later conserved.",
   "Dakota Crescent",103.8869,1.3083,"medium","","","dakota_crescent",[W("Dakota Crescent")])
ev("2016-12-29","transport","Punggol Point LRT station opens",
   "Another Punggol West Loop station opened near the northern shore.",
   "Punggol",103.9067,1.4168,"high",1,"stations","punggol_lrt",[W("Punggol Point LRT station")])
ev("2016","landmark_open","Guoco Tower completed as tallest building",
   "The 290 m tower at Tanjong Pagar became Singapore's tallest building.",
   "Tanjong Pagar",103.8455,1.2767,"high",290,"m","guoco_tower",[W("Guoco Tower")])

# ============================ 2017 ============================
ev("2017-01-04","announcement","Raffles Country Club acquired for rail",
   "SLA gazetted acquisition of the 143 ha golf club for the HSR and a Cross Island Line depot.",
   "Tuas (Raffles Country Club)",103.6518,1.3380,"gis",143,"ha","raffles_country_club",[SLA_RCC,STAR_RCC])
ev("2017-03-31","transport","Samudera Punggol LRT station opens",
   "The Punggol West Loop gained Samudera station.",
   "Punggol",103.9022,1.4159,"high",1,"stations","punggol_lrt",[W("Samudera LRT station")])
ev("2017-04","nature","Windsor Nature Park opens",
   "Singapore's sixth nature park opened as a buffer to the Central Catchment Nature Reserve.",
   "Venus Drive",103.8260,1.3600,"medium",75,"ha","windsor_nature_park",[NP_WNP])
ev("2017-06-18","transport","Tuas West Extension opens",
   "Four East-West Line stations from Gul Circle to Tuas Link opened.",
   "Tuas",103.6370,1.3404,"medium",4,"stations","east_west_line",[W("East–West MRT line")])
ev("2017-07","announcement","Tengah Air Base expansion announced",
   "The base would grow by over 106 ha, including 100 ha of Choa Chu Kang Cemetery and farms, to free Paya Lebar.",
   "Tengah Air Base",103.6967,1.4004,"gis",106,"ha","tengah_air_base_expansion|cck_cemetery_tengah",[SLA_TAB,MND_TAB])
ev("2017-07-10","demolition_closure","Sungei Road Thieves' Market closes",
   "Singapore's oldest flea market closed so its land could be used for housing.",
   "Sungei Road",103.8560,1.3047,"medium","","","sungei_road",[W("Sungei Road Thieves' Market")])
ev("2017-10-21","transport","Downtown Line Stage 3 opens",
   "Sixteen stations from Fort Canning to Expo opened, completing the Downtown Line.",
   "Fort Canning to Expo",103.9100,1.3300,"low",16,"stations","downtown_line",[W("Downtown MRT line")])
ev("2017-10-31","port_airport","Changi Airport Terminal 4 opens",
   "T4 opened on the Budget Terminal site with capacity for 16 million passengers a year.",
   "Changi Airport",103.9830,1.3380,"high",16,"million pax/yr","changi_t4",[W("Changi Airport")])
ev("2017","housing","Kampung Admiralty completed",
   "HDB's first integrated block of senior flats, clinic and community space opened in Woodlands.",
   "Woodlands (Admiralty)",103.8007,1.4395,"high","","","kampung_admiralty",[W("Kampung Admiralty")])
ev("2017","port_airport","Tanjong Pagar Terminal's core work moves to Pasir Panjang",
   "PSA marked the shift of Tanjong Pagar's main container work to Pasir Panjang; the terminal lease runs to 2027.",
   "Tanjong Pagar",103.8440,1.2680,"medium","","","tanjong_pagar_terminal",[MOT_TPT])

# ============================ 2018 ============================
ev("2018-01","announcement","Punggol Digital District unveiled",
   "Plans were launched for a digital-industry district with a new SIT campus beside Punggol's waterfront.",
   "Punggol",103.9105,1.4115,"medium","","","punggol_digital_district",[PMO_PDD])
ev("2018-03","reclamation","Tuas Port Phase 2 reclamation begins",
   "Following a February 2018 award, reclamation began on 387 ha behind 9.1 km of caisson walls.",
   "Tuas",103.6372,1.2338,"medium",387,"ha","tuas_port_phase2",[BOSK,BAIRD])
ev("2018-05","announcement","Jurong Region Line alignment unveiled",
   "LTA set out the route and stations of the Jurong Region Line serving Tengah, Jurong and NTU.",
   "Jurong",103.7200,1.3450,"low","","","jurong_region_line",[W("Jurong Region MRT line")])
ev("2018-06-26","demolition_closure","Rochor Centre demolition begins",
   "The colourful 1977 HDB complex was demolished for the North-South Corridor; work finished in April 2019.",
   "Rochor",103.8565,1.3034,"high","","","rochor_centre|north_south_corridor",[LTA_ROCHOR,W("Rochor Centre")])
ev("2018-07-31","demolition_closure","Raffles Country Club hands over its land",
   "The two-course club closed and returned its Tuas site to SLA.",
   "Tuas (Raffles Country Club)",103.6518,1.3380,"gis",143,"ha","raffles_country_club",["https://www.99.co/singapore/insider/raffles-country-club-acquisition/"])
ev("2018-10","nature","Mandai Mangrove and Mudflat to become nature park",
   "NParks said the 72.8 ha mangrove and mudflat next to Sungei Buloh would be conserved.",
   "Mandai",103.7650,1.4450,"medium",72.8,"ha","mandai_mangrove_mudflat_np",[NP_MM18])
ev("2018-10-28","transport","Lornie Highway opens through Bukit Brown",
   "The southbound highway cut through the edge of Bukit Brown cemetery opened; northbound lanes followed on 19 April 2019.",
   "Bukit Brown",103.8200,1.3360,"medium","","","bukit_brown_lornie_highway",[LTA_LORNIE,YAHOO_LORNIE])
ev("2018-11","housing","Tengah's first BTO flats launched",
   "HDB launched Plantation Acres, the first project in Tengah new town.",
   "Tengah",103.7350,1.3540,"medium","","","tengah_forest_new_town",[W("Tengah, Singapore")])
ev("2018-11-19","port_airport","Seletar Airport passenger terminal opens",
   "A new terminal opened at Seletar and turboprop flights moved there from Changi in December.",
   "Seletar",103.8679,1.4174,"high","","","seletar_airport",[SEL_T])

# ============================ 2019 ============================
ev("2019-01-13","demolition_closure","Ten Mile Junction LRT station closes",
   "The Bukit Panjang LRT dropped its Ten Mile Junction branch station.",
   "Bukit Panjang",103.7613,1.3802,"high",1,"stations","bukit_panjang_lrt",[W("Ten Mile Junction LRT station")])
ev("2019-01","nature","Tengah forest clearance reaches about 150 ha",
   "Nature Society said about 150 ha of Tengah's 700 ha forest had been cleared for the new town.",
   "Tengah",103.7350,1.3540,"medium",150,"ha","tengah_forest_new_town",[MS_TENGAHF])
ev("2019-03-27","zoning_plan","Draft Master Plan 2019 exhibited",
   "URA unveiled the draft plan, including about 1,000 ha of new parks and park connectors over 10-15 years.",
   "Singapore (national)",*NAT,"national",1000,"ha new parks","mp2019",[URA_DC1920,W("Urban planning in Singapore")])
ev("2019-03","announcement","'30 by 30' food production goal set",
   "Singapore set a goal of producing 30% of its food by 2030, driving the Lim Chu Kang agri-food plan.",
   "Lim Chu Kang",103.7050,1.4300,"low",30,"% food target","lim_chu_kang_agrifood",[BRIT_30])
ev("2019-04-13","nature","Jurong Lake Gardens: Lakeside Garden opens",
   "The first garden of the new national gardens in Jurong Lake District opened.",
   "Jurong Lake",103.7270,1.3380,"medium",53,"ha","jurong_lake_gardens",[NP_JLG,W("Jurong Lake Gardens")])
ev("2019-04-17","landmark_open","Jewel Changi Airport opens",
   "The glass-domed complex with the 40 m Rain Vortex opened on the former T1 car park.",
   "Changi Airport",103.9894,1.3602,"high",40,"m waterfall","jewel_changi",[W("Jewel Changi Airport")])
ev("2019-04","reclamation","Final Tuas Phase 1 caisson installed",
   "The last of 221 caissons, each about 15,000 tonnes, closed the Tuas Phase 1 seawall.",
   "Tuas",103.6301,1.2498,"medium",221,"caissons","tuas_port_phase1",[MPA_CAISSON])
ev("2019-07-04","reclamation","Malaysia bans sea sand exports",
   "Malaysia banned all sea-sand exports, tightening supply for Singapore's reclamation.",
   "Singapore (national)",*NAT,"national","","","",[BLOOM_SAND])
ev("2019-08-18","announcement","NDR 2019: coastal defences and East Coast islands",
   "PM Lee said sea-level defences could cost S$100 billion over a century, including possible new islands off East Coast (later Long Island).",
   "East Coast",103.9100,1.2970,"low","","","long_island",[W("Long Island (Singapore)")])
ev("2019-08-18","announcement","Greater Southern Waterfront plan detailed",
   "The Rally set out a 2,000 ha, 30 km waterfront from Pasir Panjang to Marina East once the port moves.",
   "Greater Southern Waterfront",103.8200,1.2700,"low",2000,"ha","greater_southern_waterfront",[W("Greater Southern Waterfront")])
ev("2019-09-25","announcement","Sentosa-Brani Master Plan unveiled",
   "Pulau Brani's 120 ha port island was folded into plans for an enlarged Sentosa leisure destination.",
   "Sentosa / Pulau Brani",103.8334,1.2602,"medium",120,"ha","pulau_brani_terminal",[TTG_SB])
ev("2019-10-11","nature","Thomson Nature Park opens",
   "Singapore's seventh nature park opened on 50 ha of former Hainan village land.",
   "Upper Thomson",103.8180,1.3850,"medium",50,"ha","thomson_nature_park",[NP_TNP])
ev("2019-10-20","demolition_closure","Sentosa Merlion closes for demolition",
   "The 37 m Sentosa Merlion closed and was demolished for the Sentosa Sensoryscape link.",
   "Sentosa",103.8172,1.2547,"medium",37,"m","sentosa_merlion",[W("Merlion")])
ev("2019-11-02","transport","Canberra MRT station opens",
   "An infill North-South Line station opened in Sembawang.",
   "Sembawang",103.8297,1.4431,"high",1,"stations","north_south_line",[W("Canberra MRT station")])
ev("2019-11-27","zoning_plan","Master Plan 2019 gazetted",
   "MP2019 was gazetted; Reserve land fell to 9,338 ha, its lowest in the five editions.",
   "Singapore (national)",*NAT,"national",78481,"ha","mp2019",[URA_DC1920,DGS_MP19])
ev("2019-11","zoning_plan","MP2019 gives 224 ha to Tengah Air Base",
   "GIS shows 146 ha of park and open space plus 78 ha of Choa Chu Kang Cemetery rezoned to defence.",
   "Tengah Air Base",103.6967,1.4004,"gis",224,"ha","tengah_air_base_expansion|cck_cemetery_tengah",[GIS1419,DGS_MP19])
ev("2019-11","zoning_plan","MP2019 zones Raffles CC golf land for transport",
   "GIS shows 141 ha of the former golf club rezoned to transport for the rail depot.",
   "Tuas (Raffles Country Club)",103.6518,1.3380,"gis",141,"ha","raffles_country_club",[GIS1419,DGS_MP19])
ev("2019-11","zoning_plan","MP2019 zones Northern Tuas Basin sea as industrial",
   "GIS shows 146 ha of sea in the Northern Tuas Basin newly zoned for industry, ahead of JTC's reclamation.",
   "Northern Tuas Basin",103.6450,1.3107,"gis",146,"ha","northern_tuas_basin",[GIS1419,DGS_MP19])
ev("2019-12-04","announcement","Cross Island Line to tunnel under nature reserve",
   "LTA chose the direct alignment under the Central Catchment Nature Reserve over a longer skirting route.",
   "Central Catchment Nature Reserve",103.8100,1.3600,"low","","","cross_island_line",[W("Cross Island MRT line")])

# ============================ 2020 ============================
ev("2020-01-31","transport","Thomson-East Coast Line Stage 1 opens",
   "Three stations from Woodlands North to Woodlands South opened.",
   "Woodlands",103.7860,1.4480,"medium",3,"stations","thomson_east_coast_line",[W("Thomson–East Coast MRT line")])
ev("2020-04","announcement","PUB becomes coastal protection agency",
   "PUB took on national responsibility for coastal protection against rising seas.",
   "Singapore (national)",*NAT,"national","","","",[MSE_CPBILL])
ev("2020-04","nature","OneMillionTrees movement launched",
   "NParks launched a drive to plant one million trees by 2030; over 870,000 were planted by April 2026.",
   "Singapore (national)",*NAT,"national",1000000,"trees","",[NCMP26])
ev("2020-05","port_airport","Changi T2 shut for expansion; T5 work paused",
   "Changi closed T2 for upgrading and suspended Terminal 5 construction during the pandemic.",
   "Changi Airport",103.9894,1.3554,"medium","","","changi_t2|changi_east_t5_3rs",[CAG_T2,CAG_CE])
ev("2020","utility","Keppel Marina East desalination plant opens",
   "A dual-mode plant able to treat seawater or reservoir water opened at Marina East.",
   "Marina East",103.8790,1.2930,"medium","","","marina_east_desalination",[W("Keppel Marina East Desalination Plant")])
ev("2020-07-30","announcement","RTS Link agreement signed",
   "Singapore and Malaysia signed the agreement for a 4 km rail shuttle from Woodlands North to Bukit Chagar.",
   "Woodlands North",103.7860,1.4490,"medium",4,"km","rts_link_woodlands",[W("Johor Bahru–Singapore Rapid Transit System")])
ev("2020-08","nature","Sungei Buloh Nature Park Network announced",
   "NParks grouped Sungei Buloh, Kranji Marshes and the planned Mandai mangrove park into a northern nature network.",
   "Sungei Buloh / Kranji",103.7300,1.4400,"medium","","","sungei_buloh_network",[NP_SBNPN])
ev("2020","demolition_closure","Pearl Bank Apartments demolished",
   "The 1976 horseshoe-shaped tower, sold en bloc, was demolished despite conservation calls.",
   "Outram (Pearl's Hill)",103.8386,1.2818,"high","","","pearl_bank",[SKY_PB])
ev("2020","announcement","Lim Chu Kang agri-food plan announced",
   "A 390 ha high-tech farming cluster was planned for Lim Chu Kang; development due in 2024 was later delayed.",
   "Lim Chu Kang",103.7050,1.4300,"low",390,"ha","lim_chu_kang_agrifood",[WS_LCK])

# ============================ 2021 ============================
ev("2021-01-01","announcement","KL-Singapore high-speed rail terminated",
   "The HSR agreement lapsed; the Jurong Country Club site was folded into Jurong Lake District plans.",
   "Jurong Lake District",103.7310,1.3340,"low","","","kl_singapore_hsr|jurong_country_club",[W("Kuala Lumpur–Singapore high-speed rail")])
ev("2021-01","nature","Kranji woodland cleared without approval",
   "A JTC contractor cleared about 4.5 ha, and later at least 2.8 ha more, of woodland at Kranji without NParks approval.",
   "Kranji",103.7550,1.4250,"medium",7.3,"ha","kranji_woodland_afip",[MTI_KRANJI,MS_KRANJI])
ev("2021-01","nature","Clementi Forest: 'no immediate need' to develop",
   "MND said the 85 ha forest stays zoned residential but has no immediate need for development.",
   "Clementi",103.7760,1.3360,"medium",85,"ha","clementi_forest",[MND_CF])
ev("2021-02-10","announcement","Singapore Green Plan 2030 launched",
   "The plan set targets including 1,000 ha more green space and a million more trees by 2030.",
   "Singapore (national)",*NAT,"national",1000,"ha","",[GREENPLAN])
ev("2021-03","nature","Rail Corridor (Central) reopens",
   "A refurbished 4 km stretch between the two conserved truss bridges reopened.",
   "Bukit Timah",103.7775,1.3369,"medium",4,"km","rail_corridor",[NP_RC21,URA_RC21])
ev("2021-07","nature","Dover Forest west half kept as nature park",
   "After public feedback, the more biodiverse western half of the 33 ha forest was kept; the east went to housing.",
   "Ulu Pandan",103.7730,1.3110,"medium",33,"ha","dover_forest",[MS_DOVER21])
ev("2021-07-14","utility","Tengeh Reservoir floating solar farm opens",
   "One of the world's largest inland floating solar farms (60 MWp) opened on 45 ha of the reservoir.",
   "Tengeh Reservoir",103.6600,1.3430,"medium",45,"ha","tengeh_floating_solar",[W("Tengeh Reservoir")])
ev("2021-08-28","transport","Thomson-East Coast Line Stage 2 opens",
   "Six stations from Springleaf to Caldecott opened.",
   "Springleaf to Caldecott",103.8280,1.3700,"low",6,"stations","thomson_east_coast_line",[W("Thomson–East Coast MRT line")])
ev("2021-10-22","zoning_plan","Golden Mile Complex gazetted for conservation",
   "The 1973 Beach Road block became the first large strata-titled modernist building conserved.",
   "Beach Road",103.8641,1.3029,"high","","","golden_mile_complex",[PG_GMC])
ev("2021-11","housing","Mount Pleasant public housing plan announced",
   "HDB announced about 5,000 flats on the former Old Police Academy site at Mount Pleasant.",
   "Mount Pleasant",103.8360,1.3260,"medium",5000,"homes","mount_pleasant",[HDB_MTP])
ev("2021-11","housing","First Prime Location Public Housing launched",
   "HDB's new model for central flats, with tighter resale rules, debuted with a Rochor project.",
   "Rochor",103.8570,1.3020,"low","","","prime_location_housing",[W("Public housing in Singapore")])
ev("2021-11-30","reclamation","Tuas Port Phase 1 reclamation completed",
   "294 ha of new land (414 ha including soil improvement) was finished, almost two years after the early-2020 target.",
   "Tuas",103.6301,1.2498,"medium",294,"ha","tuas_port_phase1",[MPA_P1,MOT_P1])
ev("2021","demolition_closure","Keppel Club leaves Telok Blangah",
   "The golf club's lease on the 48 ha site ended, freeing it for Greater Southern Waterfront housing.",
   "Telok Blangah",103.8120,1.2720,"medium",48,"ha","keppel_club_telok_blangah",[N99_DMP])

# ============================ 2022 ============================
ev("2022-04","housing","Keppel Club site: 6,000 HDB flats planned",
   "HDB said the former golf course would hold about 6,000 flats, the first GSW homes; the figure later rose.",
   "Telok Blangah",103.8120,1.2720,"medium",6000,"homes","keppel_club_telok_blangah",[EDGE_KEPPEL22])
ev("2022-05","port_airport","Changi Terminal 5 work to resume",
   "After a two-year pause, the government decided to resume T5 with a redesigned, more resilient terminal.",
   "Changi East",104.0000,1.3450,"medium","","","changi_east_t5_3rs",[CAG_CE])
ev("2022-06-06","zoning_plan","Long-Term Plan Review exhibition opens",
   "URA's 'Space for Our Dreams' exhibition set the 50-year frame: Paya Lebar's 800 ha, the GSW and coastal islands.",
   "Singapore (national)",*NAT,"national",800,"ha (PLAB)","ltpr_2022",[URA_2225])
ev("2022-07-01","nature","Bukit Timah Railway Station reopens",
   "The conserved station reopened as a Rail Corridor community node with gardens.",
   "Bukit Timah",103.7727,1.3404,"high","","","rail_corridor",[NP_BTRS])
ev("2022-09-01","port_airport","Tuas Port officially opened",
   "PSA's Tuas Port opened with three berths, the first step of consolidating all container work at Tuas.",
   "Tuas",103.6197,1.2381,"medium",3,"berths","tuas_port_overall",[MPA_TERM,PSA_TUAS])
ev("2022-10","housing","Dover Forest east: 3,000 BTO flats launched",
   "HDB launched about 3,000 flats in three projects on the eastern half of Dover Forest.",
   "Ulu Pandan",103.7770,1.3110,"medium",3000,"homes","dover_forest",[MS_DOVER22])
ev("2022-11","nature","Rifle Range Nature Park opens",
   "A 66 ha park on a former quarry site opened, completing the Central Nature Park Network.",
   "Rifle Range Road",103.7840,1.3380,"medium",66,"ha","rifle_range_nature_park",[NP_RR])
ev("2022-11-13","transport","Thomson-East Coast Line Stage 3 opens",
   "The line was extended from Stevens through Orchard and the CBD to Gardens by the Bay.",
   "Stevens to Gardens by the Bay",103.8400,1.2900,"low","","","thomson_east_coast_line",[W("Thomson–East Coast MRT line")])
ev("2022-12-02","announcement","New Science Centre to open around 2027",
   "MOE said the Zaha Hadid-designed Science Centre in Jurong Lake District would open around 2027.",
   "Jurong Lake District",103.7326,1.3424,"medium","","","science_centre_jld",[MOE_SC22])

# ============================ 2023 ============================
ev("2023-01-03","demolition_closure","Jurong Bird Park closes",
   "The 1971 bird park closed as its birds moved to Mandai; the Jurong Hill site awaits redevelopment.",
   "Jurong Hill",103.7068,1.3180,"medium","","","jurong_bird_park_hill",[W("Jurong Bird Park")])
ev("2023-02-10","nature","Rail Corridor (North) opens",
   "The northern stretch opened, giving more than 21 km of continuous trail from Kranji to Spooner Road.",
   "Rail Corridor (North)",103.7650,1.3900,"low",21,"km","rail_corridor",[NP_RCN])
ev("2023-05-08","landmark_open","Bird Paradise opens at Mandai",
   "The replacement for Jurong Bird Park opened within the Mandai Wildlife Reserve.",
   "Mandai",103.7880,1.4075,"medium",17,"ha","bird_paradise|mandai_wildlife_reserve",[W("Bird Paradise")])
ev("2023-06-05","announcement","Kranji racecourse closure announced",
   "The government said horse racing would end and the Turf Club would return its land for housing.",
   "Kranji",103.7648,1.4224,"gis",120,"ha","kranji_racecourse",[EDGE_KRANJI])
ev("2023-08-29","housing","First Tengah residents collect keys",
   "Buyers at Plantation Acres and Plantation Grange, 2,333 flats, began collecting keys in Singapore's newest town.",
   "Tengah",103.7350,1.3540,"medium",2333,"homes","tengah_forest_new_town",[MS_TENGAH23,W("Tengah, Singapore")])
ev("2023-11-01","announcement","New Science Centre breaks ground",
   "Construction began on the 55,000 m² Science Centre next to Chinese Garden MRT, targeted for end-2027.",
   "Jurong Lake District",103.7326,1.3424,"medium","","","science_centre_jld",[MOE_SC23,MS_SC23])
ev("2023-11-01","port_airport","Changi Terminal 2 fully reopens",
   "The expanded T2 reopened with capacity raised from 23 to 28 million passengers a year.",
   "Changi Airport",103.9894,1.3554,"high",28,"million pax/yr","changi_t2",[CAG_T2])
ev("2023-11","announcement","Long Island plan announced",
   "The government unveiled an 800 ha reclaimed 'Long Island' off East Coast with a new reservoir and coastal defence.",
   "East Coast",103.9100,1.3000,"low",800,"ha","long_island",[URA_LI,PUB_CP25])
ev("2023-11","housing","New central housing districts unveiled",
   "URA named Marina South, Pearl's Hill, Turf City, the Keppel Club site and Mount Pleasant as new central housing areas.",
   "City centre fringe",103.8400,1.2900,"low","","","marina_south_housing|pearls_hill|bukit_timah_turf_city",[URA_2340])

# ============================ 2024 ============================
ev("2024-03","reclamation","Woodlands Checkpoint 44 ha reclamation set",
   "JTC said it would reclaim 44 ha (cut from 66.6 ha studied) for a fivefold checkpoint expansion, from 3Q2024 to 2029.",
   "Woodlands Checkpoint",103.7690,1.4450,"medium",44,"ha","woodlands_checkpoint_extension",[MS_WCP,N99_WCP])
ev("2024-06","announcement","Founders' Memorial construction begins",
   "Work began on the memorial at Bay East Garden, due to open in 2028.",
   "Bay East Garden",103.8710,1.2885,"medium","","","founders_memorial",[MS_FM])
ev("2024-06","utility","Bidadari Underground Service Reservoir opens",
   "PUB put the estate's water storage underground, freeing surface land.",
   "Bidadari",103.8700,1.3350,"medium","","","bidadari_underground_reservoir",[PUB_BIDA])
ev("2024-06-23","transport","Thomson-East Coast Line Stage 4 opens",
   "Seven stations from Tanjong Rhu to Bayshore opened along the east coast.",
   "Tanjong Rhu to Bayshore",103.9000,1.3000,"low",7,"stations","thomson_east_coast_line",[W("Thomson–East Coast MRT line")])
ev("2024-06-30","demolition_closure","Marina Bay Golf Course closes",
   "Singapore's last 18-hole public golf course closed; part of the site goes to Bay East Garden and the Founders' Memorial area.",
   "Marina East",103.8760,1.2900,"medium","","","marina_bay_golf_course",[BLOOM_MBGC])
ev("2024-07","nature","Lazarus and Kusu earmarked as second marine park",
   "NParks began engagement on a second marine park around Lazarus Island and Kusu reefs.",
   "Lazarus / Kusu islands",103.8550,1.2250,"low","","","lazarus_kusu_marine_park",[NCMP26])
ev("2024-08-15","transport","Teck Lee LRT station opens",
   "The last unopened Punggol LRT station began service, next to the Punggol Digital District.",
   "Punggol",103.9064,1.4128,"high",1,"stations","punggol_lrt|punggol_digital_district",[W("Teck Lee LRT station")])
ev("2024-09-03","nature","Bidadari Park and Alkaff Lake open",
   "A 13 ha park with a stormwater lake opened in the former cemetery estate.",
   "Bidadari",103.8700,1.3380,"medium",13,"ha","bidadari_estate",[NP_BIDA])
ev("2024-09-08","nature","Jurong Lake Gardens completed",
   "The rebuilt Chinese and Japanese Gardens reopened, completing the 90 ha national gardens.",
   "Jurong Lake",103.7290,1.3380,"medium",90,"ha","jurong_lake_gardens",[NP_JLG])
ev("2024-10-05","demolition_closure","Kranji racecourse holds last race",
   "The Singapore Turf Club ran its final race after 182 years of racing in Singapore.",
   "Kranji",103.7648,1.4224,"gis",120,"ha","kranji_racecourse",[EDGE_NDR25,W("Kranji Racecourse")])
ev("2024-12-10","transport","Punggol Coast MRT station opens",
   "The North East Line was extended one station to Punggol Coast.",
   "Punggol",103.9105,1.4155,"high",1,"stations","north_east_line|punggol_digital_district",[W("Punggol Coast MRT station")])

# ============================ 2025 ============================
ev("2025-02-28","transport","Hume MRT station opens",
   "A Downtown Line infill station opened at Hume, near the Rail Corridor.",
   "Hillview / Hume",103.7690,1.3543,"high",1,"stations","downtown_line",[W("Hume MRT station")])
ev("2025-03-03","announcement","Pulau Tekong expansion for SAF announced",
   "The defence minister said more land would be reclaimed at Tekong for army training.",
   "Pulau Tekong (south)",104.0500,1.3900,"low","","","tekong_south_reclamation",[CNA_TEK])
ev("2025-05-14","port_airport","Changi Terminal 5 breaks ground",
   "Construction began on T5, which is to handle about 50 million passengers a year from the mid-2030s.",
   "Changi East",104.0000,1.3450,"medium",50,"million pax/yr","changi_east_t5_3rs",[AVW_T5])
ev("2025-05","zoning_plan","Jurong Hill Tower and Dakota blocks conserved",
   "Five sites were conserved, including Jurong Hill Tower, former SIT blocks at Dakota Crescent and the Turf City grandstands.",
   "Jurong Hill / Dakota Crescent",103.7068,1.3180,"low",5,"sites","jurong_bird_park_hill|dakota_crescent",[URA_2532])
ev("2025-06-25","zoning_plan","Draft Master Plan 2025 unveiled",
   "URA's draft plan named more than 10 new housing areas for at least 80,000 homes, including Kranji and Defu.",
   "Singapore (national)",*NAT,"national",80000,"homes","mp2025",[URA_2532,MALAY_DMP])
ev("2025-07-07","announcement","Golf course leases: 16 courses cut to 12",
   "MinLaw said Mandai Executive, Warren, Orchid and a Tanah Merah course would close by 2035, mostly for housing.",
   "Singapore (national)",*NAT,"national",400,"ha golf land by 2030","orchid_country_club|warren_golf_country_club|mandai_executive_golf|tanah_merah_garden_course",[MLAW_GOLF,TOC_GOLF])
ev("2025-07-22","landmark_open","Singapore Oceanarium opens on Sentosa",
   "The successor to the S.E.A. Aquarium opened at Resorts World Sentosa.",
   "Sentosa",103.8185,1.2585,"medium","","","singapore_oceanarium",[W("Singapore Oceanarium")])
ev("2025-08-17","announcement","NDR 2025: Sembawang Shipyard and Kranji towns",
   "PM Wong unveiled a waterfront town at Sembawang Shipyard after 2028 and about 14,000 homes on the Kranji racecourse.",
   "Sembawang / Kranji",103.8239,1.4641,"medium",14000,"homes (Kranji)","sembawang_shipyard|kranji_racecourse",[EDGE_NDR25,URA_SEMB])
ev("2025-08-30","announcement","Coastal barriers proposed for GSW and Changi",
   "PUB recommended three tidal barriers linking Sentosa, Brani and the mainland, and bunds and gates at Changi.",
   "Greater Southern Waterfront / Changi",103.8300,1.2580,"low",3,"barriers","gsw_coastal_barriers_east|gsw_coastal_barrier_west|changi_beach_park_coastal",[PUB_CB25])
ev("2025-09","housing","Berlayar estate to have about 10,000 homes",
   "The former Keppel Club site was named Berlayar and its planned homes raised to about 10,000.",
   "Telok Blangah",103.8120,1.2720,"medium",10000,"homes","keppel_club_telok_blangah",[MS_KEPPEL25])
ev("2025-09-08","reclamation","Pulau Tekong polder completed",
   "Singapore's first land below sea level, about 800 ha behind a 10 km dike, was completed about three years late.",
   "Pulau Tekong (north-west)",104.0200,1.4150,"medium",800,"ha","tekong_polder",[PUB_TEK,MALAY_TEK])
ev("2025-09-16","landmark_open","SIT Punggol campus opens",
   "The university campus at the heart of the Punggol Digital District officially opened.",
   "Punggol",103.9105,1.4115,"medium","","","punggol_digital_district",[JTC_SIT])
ev("2025-10","housing","First GSW BTO: Berlayar Residences",
   "About 870 flats on the former Keppel Club site were the first public homes launched in the Greater Southern Waterfront.",
   "Telok Blangah",103.8120,1.2720,"medium",870,"homes","keppel_club_telok_blangah|greater_southern_waterfront",[N99_GSWBTO,EDGE_BERL])
ev("2025-11-04","announcement","'30 by 30' food goal dropped",
   "The government replaced the 2030 target with 2035 goals of 20% fibre and 30% protein.",
   "Lim Chu Kang",103.7050,1.4300,"low","","","lim_chu_kang_agrifood",[BRIT_30])
ev("2025","reclamation","Northern Tuas Basin reclamation begins",
   "JTC started reclaiming about 172 ha of industrial land at Tuas, slated to finish around 2029.",
   "Northern Tuas Basin",103.6430,1.3060,"high",172,"ha","northern_tuas_basin",[MAGZ_NTB,PMN48])
ev("2025-12-01","zoning_plan","Master Plan 2025 gazetted",
   "MP2025 was gazetted, and the zoned footprint grew to 79,689 ha, up 2,288 ha since MP2003.",
   "Singapore (national)",*NAT,"national",79689,"ha","mp2025",[URA_2564,DGS_MP25])
ev("2025-12-01","zoning_plan","MP2025 rezones Paya Lebar Air Base to Reserve",
   "GIS shows 688 ha of the air base moved from Special Use to Reserve, the clearest planning signal in the data.",
   "Paya Lebar Air Base",103.9107,1.3577,"gis",688,"ha","paya_lebar_air_base|defu_plab_phase1",[GIS1925,URA_PLAB])
ev("2025-12-01","zoning_plan","MP2025 zones 958 ha of Changi Bay sea",
   "The largest MP2019-to-MP2025 change: 958 ha of sea south of Changi East zoned Reserve for future reclamation.",
   "Changi Bay",104.0385,1.3453,"gis",958,"ha","changi_bay_reclamation",[GIS1925,DGS_MP25])
ev("2025-12-01","zoning_plan","MP2025 zones Kranji racecourse for housing",
   "GIS shows 114 ha of the racecourse rezoned from sports to residential.",
   "Kranji",103.7648,1.4224,"gis",114,"ha","kranji_racecourse",[GIS1925,DGS_MP25])
ev("2025-12-01","zoning_plan","MP2025 zones Changi East Industrial Zone",
   "GIS shows 189 ha of sea at Changi East zoned industrial for the airport cargo and industry cluster.",
   "Changi East",104.0191,1.3703,"gis",189,"ha","changi_east_industrial_zone",[GIS1925,DGS_MP25])
ev("2025-12-01","zoning_plan","MP2025 releases Reserve land at Seletar",
   "GIS shows 92 ha of Reserve near Seletar zoned industrial.",
   "Seletar",103.8794,1.4060,"gis",92,"ha","seletar_reserve_to_industrial",[GIS1925,DGS_MP25])
ev("2025-12-01","zoning_plan","MP2025 zones 110 ha on Sentosa for recreation",
   "GIS shows 110 ha of Reserve at Sentosa/Brani rezoned to sports and recreation under the Greater Sentosa plan.",
   "Sentosa / Pulau Brani",103.8330,1.2592,"gis",110,"ha","pulau_brani_terminal",[GIS1925,DGS_MP25])
ev("2025-12-01","zoning_plan","MP2025 refills the Reserve land bank",
   "Reserve land rose by 939 ha to 10,277 ha after falling 2,744 ha between 2003 and 2019, as Paya Lebar and Changi Bay were added.",
   "Singapore (national)",*NAT,"national",939,"ha","",[GISAREA])
ev("2025-12-31","reclamation","Land area reaches 744.3 km²",
   "SLA's registered land rose 8.6 km² in 2025, the biggest yearly gain since 2008; the research team links it to Tekong but no source confirms that.",
   "Singapore (national)",*NAT,"national",744.3,"km2","tekong_polder",[SLA_DS])

# ============================ 2026 ============================
ev("2026-01-14","port_airport","Pulau Sudong contingency runway lengthened",
   "MINDEF told Parliament the offshore runway had been extended as part of preparing for Paya Lebar's move.",
   "Pulau Sudong",103.7200,1.2100,"low","","","pulau_sudong_runway|paya_lebar_air_base",[MINDEF26])
ev("2026-03-04","announcement","LTA sets next rail openings",
   "LTA put JRL Stage 1 at mid-2028, CRL Phase 1 at 2030, and CRL Phase 2 with the Punggol extension at 2032.",
   "Singapore (national)",*NAT,"national","","","jurong_region_line|cross_island_line",[LTA_RAIL26])
ev("2026-03-06","announcement","Coastal protection law passed",
   "Parliament let PUB gazette a continuous line of coastal defence and require approval for coastal works.",
   "Singapore (national)",*NAT,"national","","","",[AG_CPLAW,MSE_CPBILL])
ev("2026-03","port_airport","First Tuas Phase 2 berths handed to PSA",
   "MPA handed over berths B7 and B8, the first reclaimed land of Phase 2; reclamation was close to 80% done.",
   "Tuas",103.6372,1.2338,"medium",2,"berths","tuas_port_phase2",[MPA_AR25])
ev("2026-03-17","reclamation","Keppel and Tanjong Pagar reclamation studied",
   "An HDB environmental study covered reclamation at the vacated city terminals to link them with Marina Bay.",
   "Keppel / Tanjong Pagar terminals",103.8350,1.2650,"low","","","gsw_keppel_tanjong_pagar_reclamation",[HDB_GSW_ES])
ev("2026-03-30","reclamation","Long Island preparatory works announced",
   "URA announced phased works to clear seabed obstructions and bring in material, which it said were not reclamation.",
   "East Coast",103.9100,1.2970,"low","","","long_island_prep_phase1",[URA_LI])
ev("2026-05-25","nature","Lim Chu Kang land swap: farms north, defence south",
   "Southern Lim Chu Kang farmland goes to defence and defence land in the north to farming, wrapping around Sungei Buloh.",
   "Lim Chu Kang",103.7050,1.4300,"low","","","lim_chu_kang_south_to_defence|lim_chu_kang_north_to_farms",[ST_LCK,WS_LCK])
ev("2026-05-29","landmark_open","Mandai Wildlife Reserve fully opens",
   "Rainforest Wild Adventure East opened (soft-opened 20 May), completing the Mandai Wildlife Reserve.",
   "Mandai",103.7900,1.4050,"medium",63.94,"ha","mandai_wildlife_reserve",[MS_RWA,MTI_RWA])
ev("2026-06","utility","Tengah Service Reservoir completed",
   "PUB finished the service reservoir that supplies Tengah new town.",
   "Tengah",103.7300,1.3600,"low","","","tengah_service_reservoir",[PUB_TENGAH])
ev("2026-06","announcement","Coastal protection code of practice published",
   "PUB issued a code for coastal works, effective from 2028.",
   "Singapore (national)",*NAT,"national","","","",[PUB_CODE26])
ev("2026-06","housing","Lakeview and Shunfu get first new BTOs in decades",
   "HDB launched projects in older central estates as part of a 6,952-flat June exercise.",
   "Lakeview / Shunfu",103.8380,1.3530,"low","","","",[HDB_LAKEVIEW])
ev("2026-06-30","reclamation","Long Island prep footprints set: 570 + 155 ha",
   "URA appointed HDB and set Phase 1 (570 ha west of Bedok Jetty) and Phase 2 (155 ha, after the 2029 SEA Games).",
   "East Coast Park",103.9100,1.2970,"low",725,"ha","long_island_prep_phase1|long_island_prep_phase2",[URA_PR2650,MS_LI])
ev("2026-07-10","nature","HDB plans housing on Maju and Gillman forests",
   "HDB proposed clearing parts of 23 ha Maju Forest and 20 ha Gillman Barracks forest for about 11,000 homes.",
   "Clementi (Maju) / Gillman",103.7660,1.3280,"medium",43,"ha","maju_forest|gillman_barracks_forest",[MS_MAJU,AJ_MAJU])
ev("2026-07-12","transport","Circle Line closes its loop",
   "Keppel, Cantonment and Prince Edward Road stations opened, joining HarbourFront and Marina Bay into a 39 km loop.",
   "Keppel to Prince Edward Road",103.8380,1.2715,"medium",3,"stations","circle_line",[LTA_CCL6,MSN_CCL6])
ev("2026-07","transport","Cross Island Line Phase 3 alignment gazetted",
   "Four new stations from Jurong Lake District to Gul Circle were gazetted; construction starts in 2027.",
   "Jurong to Gul Circle",103.7000,1.3300,"low",4,"stations","cross_island_line_phase3",[SLA_CRL3])
ev("2026-08-01","demolition_closure","Choa Chu Kang cemetery Phase 9 exhumations begin",
   "NEA began hoarding blocks for the ninth phase of exhumations linked to the Tengah Air Base expansion.",
   "Choa Chu Kang Cemetery",103.6930,1.3810,"medium","","","cck_cemetery_tengah",[NEA_P9,NEA_CCK])
ev("2026-08-16","nature","Hong Lim Park rally for Maju Forest",
   "More than 2,000 people (organiser count) rallied against the forest clearance plans; petitions passed 60,000 signatures.",
   "Hong Lim Park",103.8465,1.2856,"high",2000,"attendees","maju_forest",[AJ_MAJU])
ev("2026-08-23","announcement","NDR 2026: Western Island merger proposed",
   "PM Wong proposed merging Semakau, Bukom, Sudong and smaller islands over coming decades for industry, power and defence.",
   "Southern Islands",103.7400,1.2100,"low","","","new_western_island",[MS_NDR26,YAHOO_WI,METI])
ev("2026-08-23","announcement","NDR 2026: southern Tekong reclamation",
   "More reclamation at southern Tekong would leave about 500 ha for civilian use; undersea tunnels to the mainland are being studied.",
   "Pulau Tekong (south)",104.0500,1.3900,"low",500,"ha","tekong_south_reclamation",[PMO_NDR26,STAR_TEK])
ev("2026-09","port_airport","RSAF begins using Changi East 4 km runway",
   "The air force started operating from the lengthened runway, a step toward Paya Lebar's relocation.",
   "Changi East",104.0152,1.3360,"medium",4,"km","changi_air_base_east|paya_lebar_air_base",[MALAY_RWY])
ev("2026-10-02","transport","RTS Link opening pushed to February 2027",
   "Both governments said tests end by 31 December 2026 and passenger service is targeted for February 2027.",
   "Woodlands North",103.7860,1.4490,"medium","","","rts_link_woodlands",[LTA_RTS,STAR_RTS])
ev("2026-10-28","nature","Maju and Gillman plans revised",
   "After about 9,500 submissions, retention rose to 45% at Maju and 60% at Gillman and about 1,200 homes were cut.",
   "Clementi (Maju) / Gillman",103.7660,1.3280,"medium",22,"ha retained","maju_forest|gillman_barracks_forest",[MSN_MAJU])
ev("2026-11-17","reclamation","Long Island Phase 1 start moved to January 2027",
   "URA said preparatory infilling would begin progressively from January 2027, not end-2026.",
   "East Coast Park",103.9100,1.2970,"low",570,"ha","long_island_prep_phase1",[URA_LI])
ev("2026-11-20","port_airport","PSA breaks ground on Tuas Phase 2 terminal",
   "PSA began building the Phase 2 terminal, with operations from 2028 and all 21 berths by the mid-2030s.",
   "Tuas",103.6372,1.2338,"medium",21,"berths","tuas_port_phase2",[SHIPGAZ])
ev("2026-11-23","nature","Pasir Ris coastal forest housing plan",
   "HDB proposed developing about 20 ha of a 36 ha coastal study area at Pasir Ris; feedback closes 20 December.",
   "Pasir Ris",103.9650,1.3810,"medium",20,"ha","pasir_ris_neighbourhood_3",[CNA_PR])
ev("2026-11-27","reclamation","Tuas Phase 2 northern berths reclaimed",
   "Reclamation of the northern berths of Tuas Port Phase 2 was reported complete; southern berths continue.",
   "Tuas",103.6372,1.2338,"medium",387,"ha (phase total)","tuas_port_phase2",[BAIRD])
ev("2026-12-26","transport","TEL Stage 5 and DTL3 extension open (scheduled)",
   "Bedok South, Sungei Bedok and Xilin stations are scheduled to open, linking the TEL and DTL in the east.",
   "Bedok",103.9580,1.3220,"medium",3,"stations","thomson_east_coast_line|downtown_line",[LTA_TEL5])
ev("2026-12-31","demolition_closure","Mandai Executive Golf Course closes (scheduled)",
   "The 9-hole public course's tenancy ends; MOE will build an outdoor adventure learning centre.",
   "Mandai",103.7960,1.4110,"low","","","mandai_executive_golf",[MCCY_MEGC,MLAW_GOLF])
ev("2026-12","announcement","First Lim Chu Kang farm leases expire (scheduled)",
   "Bollywood Farms and Gan Aquarium leases end in December 2026 under the southern Lim Chu Kang land swap.",
   "Lim Chu Kang (south)",103.7000,1.4150,"low","","","lim_chu_kang_south_to_defence",[ST_LCK])

# ============================ 2027 (clearly scheduled only) ============================
ev("2027-01","reclamation","Long Island Phase 1 infilling starts (scheduled)",
   "Sand bunds and infill over about 570 ha west of Bedok Jetty are due to begin progressively.",
   "East Coast Park",103.9100,1.2970,"low",570,"ha","long_island_prep_phase1",[URA_LI,URA_PR2650])
ev("2027-02","transport","RTS Link passenger service (target)",
   "The cross-border shuttle is targeted to open, subject to safety certification.",
   "Woodlands North",103.7860,1.4490,"medium",4,"km","rts_link_woodlands",[LTA_RTS])
ev("2027-03","demolition_closure","Kranji racecourse land returned (scheduled)",
   "The Turf Club is to hand back the site by March 2027 for a new housing estate.",
   "Kranji",103.7648,1.4224,"gis",120,"ha","kranji_racecourse",[EDGE_NDR25])
ev("2027","port_airport","Changi three-runway system enters civil use (scheduled)",
   "Civil operations on the lengthened third runway are due in 2027; reports differ between March and Q4.",
   "Changi East",104.0152,1.3360,"medium",3,"runways","changi_east_t5_3rs",[MALAY_RWY,MOT_3RS])
ev("2027","port_airport","PSA Supply Chain Hub completes (scheduled)",
   "Master Plan 2025 lists the Tuas logistics hub for completion in 2027.",
   "Tuas",103.6400,1.3000,"low","","","psa_supply_chain_hub",[URA_2532])
ev("2027","transport","Cross Island Line Phase 3 construction starts (scheduled)",
   "Construction of the Jurong Lake District-Gul Circle extension is due to begin.",
   "Jurong to Gul Circle",103.7000,1.3300,"low","","","cross_island_line_phase3",[LTA_RAIL26])
ev("2027-12","port_airport","City container terminals move to Tuas (scheduled)",
   "PSA's Tanjong Pagar, Keppel and Brani terminals are to move to Tuas as their leases expire in 2027.",
   "Tanjong Pagar / Keppel / Brani",103.8350,1.2650,"medium","","","tanjong_pagar_terminal|keppel_terminal|pulau_brani_terminal|greater_southern_waterfront",[MPA_FUT])
ev("2027-12","landmark_open","New Science Centre opens (target)",
   "The Science Centre's new home in Jurong Lake District is targeted for end-2027.",
   "Jurong Lake District",103.7326,1.3424,"medium","","","science_centre_jld",[MS_SC23,MOE_SC22])

# ---- build ---------------------------------------------------------------------
def slug(s):
    s = s.lower().replace("&", "and")
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return "_".join(s.split("_")[:7])

rows, seen = [], set()
for (date, cat, title, summary, place, lon, lat, conf, mag, unit, links, srcs) in E:
    assert len(title) <= 60, (len(title), title)
    assert re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", date), date
    year = int(date[:4])
    assert 2003 <= year <= 2027, date
    srcs = [s for s in srcs if s]
    assert srcs, title
    base = f"{year}_{slug(title)}"
    i, sid = 2, base
    while sid in seen:
        sid = f"{base}_{i}"; i += 1
    seen.add(sid)
    rows.append(dict(id=sid, date=date, year=year, category=cat, title=title, summary=summary,
                     place=place, lon=lon, lat=lat, coord_confidence=conf,
                     magnitude=mag, unit=unit, links=links, source_urls=" | ".join(srcs)))

def sortkey(r):
    d = r["date"]
    # year-only and month-only dates sort at the end of their period
    pad = d + ("-12-31" if len(d) == 4 else "-31" if len(d) == 7 else "")
    return (pad, r["category"], r["title"])
rows.sort(key=sortkey)

cols = ["id","date","year","category","title","summary","place","lon","lat","coord_confidence","magnitude","unit","links","source_urls"]
out = f"{ROOT}/data/catalog/timeline.csv"
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_MINIMAL)
    w.writeheader(); w.writerows(rows)

print("events:", len(rows))
print("by category:", dict(sorted(Counter(r["category"] for r in rows).items(), key=lambda x:-x[1])))
print("by year:", dict(sorted(Counter(r["year"] for r in rows).items())))
print("date precision:", Counter("day" if len(r["date"])==10 else "month" if len(r["date"])==7 else "year" for r in rows))
print("coord_conf:", Counter(r["coord_confidence"] for r in rows))
