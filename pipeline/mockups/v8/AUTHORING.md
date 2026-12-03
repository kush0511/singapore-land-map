# Authoring landmarks for the v8 map

v8 draws the whole map as one 3D scene: island slab, zoning ground, sea and inland water, generic buildings, trees and landmarks. Blender renders it headless with one orthographic camera, one sun and one cel shader, and a Python ink pass adds the outlines. Each landmark is a short Python file that builds geometry in metres. This document covers writing those files.

All paths are relative to the project root (ROOT). Commands run from ROOT. ROOT contains spaces, so quote it.

## 1. Quick start

```bash
# 1. look at the brief (heights, parts, OSM ids, bearing, features)
grep '"id": "raffles_hotel"' data/catalog/landmark_specs_landmarks.jsonl | python3 -m json.tool | less

# 2. OSM is island-wide (the Geofabrik PBF in data/osm/raw/pbf/). Only if you add an Overpass extract, rebuild:
uv run --project mockups/v8 python -I mockups/v8/pipeline/osm_process.py "$PWD"     # writes build/OSM_READY

# 3. write mockups/v8/landmarks/raffles_hotel.py, then iterate on the preview sheet (about 10 s)
uv run --project mockups/v8 python mockups/v8/preview.py raffles_hotel
open mockups/v8/previews/raffles_hotel.png
#    for sites wider than 1.5 km the MAP panel defaults to a 700 m context; pass --width M to override

# 4. check it in the real views (Marina about 15 s, each island view about 30-90 s)
uv run --project mockups/v8 python mockups/v8/render.py v8_marina_now v8_island_2025    # no names = all 27 views

# 5. run the QA gate (writes to mockups/v8/qa_results/, never to mockups/v8/qa/)
#    qa_gate.py imports qa/qa_checks.py unchanged and adds camera azimuth, the SLA + explained-gap area
#    reference (data/coastline/areas.csv) and the coastline agent's extra ALLOW_SPLIT plates
uv run --project mockups/v8 python -I mockups/v8/pipeline/qa_gate.py
```

The preview sheet has five panels:
- HERO: a 3/4 view at true proportions.
- MAP: the real map camera, in context with neighbours and the zoning ground.
- PLAN: the model from above with the real OSM footprints drawn in red.
- Two elevations next to a 12-storey HDB block, with the catalogue height dashed in red.

Read the sheet as an image after every change.

## 2. How an item becomes geometry

`pipeline/catalog.py` resolves each catalogue item. The first step that yields geometry wins.

1. **Spec file**: `mockups/v8/landmarks/<item_id>.py` with `build(k, item)`. Source `spec`.
2. **OSM 3D**: the OSM building under the item point, drawn from its `building:part`s, or from its outline and height when it has no parts. Source `osm`.
3. **Overture**: the Overture footprint under the point. For `complex` and `hero_building` briefs, it takes every Overture building inside the brief's plan rectangle. Source `overture`.
4. **Massing**: a box sized from the brief or `items.csv`. Bridges become a straight deck plus piers. Source `massing`.

Items whose brief `model_class` is `area` or `line`, and AREA categories (district, nature, port, airport, reclamation), get an anchor only. They are drawn by the ground itself and flagged `drawn` in the render JSON.

The catalogue override layer sits in `catalog.load_items`. `items.csv` is never edited. The layer applies these in order:
- coordinate fixes from the table in `data/catalog/landmark_specs_landmarks_issues.md`;
- `mockups/v8/qa/coord_fixes.csv`, which wins where both list an id;
- project site anchors, status and completion year from `landmark_specs_projects.jsonl`;
- new items from `landmark_specs_landmarks.jsonl` (`new_item: true`) and `landmark_specs_projects_missing.jsonl`, skipping `duplicate_of` rows;
- the Changi split (`changi_t1` to `changi_t4`, at their spec anchors).

The brief record for every item is in `item["brief"]` inside `build()`.

Visibility uses the v7 rules: an item shows when `year_from <= year < year_to`. Plans (`planned`, `under_construction`, `announced`, `study`, `on_hold`) are hidden up to 2025 and recoloured to the white-model material automatically. **Never hard-code plan colours.**

## 3. The file format

```python
"""Raffles Hotel (1887, Swan & Maclaren) - one-line description, sources, what is real data and what is estimated."""
ANCHOR = dict(lon=103.85445, lat=1.29486, bearing=0)   # optional; default = catalogue lon/lat, bearing 0
SCALE = {"close": 1.0, "island": 1.0}                  # optional uniform exaggeration per view detail (see 6.3)
LM_XY = {"island": 1.0}                                # optional plan-only enlargement override for the island view
CLEAR = True                                           # remove generic buildings under the footprint (default)
                                                       # or a list of OSM refs to clear as well

def build(k, item):                                    # or build(k, item, year) to switch by view year
    g = k.Group()                                      # (k.year holds it too: an int, "far", or None in previews)
    fp = k.osm_footprint("w23456789")                  # local shapely polygon, metres
    g.add(k.roofed(fp, 14.0, 5.0, "hipped", mat="white", roof="terracotta"))
    return g                                           # a Part, a Group or a list of them
```

**Local frame**: the origin is at the anchor, z = 0 is ground and units are metres. `+y` points along `bearing` (compass degrees, clockwise from north) and `+x` points 90 degrees clockwise of that. With bearing 0, +y is north and +x is east. All `k.osm_*` helpers return geometry already in this frame.

**Heights are true metres.** The view applies one vertical exaggeration to everything (Marina 1.46, island 3.0). Do not pre-exaggerate.

**Ring order no longer matters.** Since round 2, `walls()` (and so `prism`, `roofed` and every solid built on them) checks each ring's orientation and turns faces outward. Clockwise OSM outlines and `buffer()` rings need no `ccw()` wrapper any more; existing wrappers still work.

**Year switches.** A spec that changes over time (the cable car's 2015 Sentosa Line, a phased terminal) can branch on `year`: `def build(k, item, year): ... if year != "far" and year < 2015: ...`. Keep `year_from`/`year_to` in the catalogue for whole-item visibility. A redeveloped item hides its predecessor from its own `year_from` through the catalogue's `replaces` column (plus `REPLACES_EXTRA` in `pipeline/catalog.py`), so do not hide neighbours by hand.

## 4. Kit API (`k`)

Every primitive returns a `Part` (or a `Group` of parts). Transforms chain and return self:

```
.move(dx, dy, dz)  .rotate(deg_ccw)  .turn(bearing_cw)  .rotate_x(deg)  .rotate_y(deg)  .scale(sx, sy=None, sz=None, origin=None)
.mirror_x()  .mirror_y()  .shear_z(kx, ky, z0=0)  .warp(fn(V)->V)  .mat(name)  .named(s)  .copy()  .flip()  .outward()
```

`k.Group(*parts)` has the same methods plus `.add(...)`. `k.merge(parts)` joins parts into one.

### 4.1 2D helpers (shapely polygons, local metres)

| call | notes |
|---|---|
| `k.rect(w, d, cx=0, cy=0)` | w along x, d along y |
| `k.circle(r, n=48, cx, cy, ry=None)`, `k.ellipse(rx, ry, n)`, `k.regular(n, r, start_deg=90)` | |
| `k.ring(poly, n, start_deg)` | resample an outline to n points (for lofts) |
| `k.Polygon`, `k.Point`, `k.shapely`, `k.affinity`, `k.np`, `k.math` | |
| `k.ll(lon, lat)` -> (x, y); `k.poly_ll([(lon, lat), ...])` | geographic to local |
| `k.arc(r, a0, a1, n, cx, cy, z)`, `k.bezier(ctrl, n)`, `k.spline(pts, n, closed)` (Catmull-Rom) | 3D polylines (n, 3) |
| `k.helix(r, length, turns, n, phase_deg, axis)`, `k.helix_along(path, r, pitch, phase_deg)` | |
| `k.offset_curve(pts, d)`, `k.band(pts, w)` (a polygon strip along a curve) | |

### 4.2 Solids

| call | use |
|---|---|
| `k.prism(poly, h, z0=0, mat, roof=None)` | extrude any polygon (holes allowed). `roof` = top material |
| `k.box(w, d, h, cx, cy, z0, mat, roof)` | |
| `k.slab(poly, z, t=1, mat, top)` | a thin plate from z-t to z (decks, canopies, SkyPark) |
| `k.walls(poly, z0, z1, mat)` | walls only; z may be per-vertex arrays |
| `k.tower(poly, h, z0, taper=1, twist=0, steps=12, mat, roof, smooth, bulge)` | tapered or twisted shaft |
| `k.stepped(poly, tiers=[(z_top, inset), ...], mat, roof)` | setback towers, crowns |
| `k.roofed(poly, wall_h, roof_h, shape, z0, mat, roof)` | gabled, hipped, pyramidal, dome, onion, skillion or flat; uses the min rotated rectangle |
| `k.loft(rings, zs, mat, smooth, caps)` | rings of equal point count (use `k.ring`) |
| `k.revolve(profile=[(r, z)...], n, mat, smooth, sx, sy, crease_deg, start_deg, sweep_deg)` | domes, vases, supertree trunks |
| `k.cylinder(r, h, z0, n, mat, ry)`, `k.cone(r0, r1, h, z0, n)`, `k.sphere(r, cx, cy, cz)` | |
| `k.ellipsoid(rx, ry, rz, z0, n, rings, zmin, zmax)`, `k.dome(rx, h, ry, z0, n, rings, power)`, `k.torus(R, r, z0)` | |
| `k.shell_over(poly, h, apex=None, a=2, b=0.5, z0=0, mat, base_h=0)` | a shell over ANY outline (Esplanade, conservatories, Jewel, stadium) |
| `k.shell_z(poly, h, pts, apex, a, b, z0)` | height of that shell at a point or an (n, 2) array, to drape ribs or panels |
| `k.surface(fn(u, v)->xyz, nu, nv, mat, smooth, closed_u, closed_v, thickness)` | free-form petals and canopies |
| `k.sweep(path, section=r or polygon, n, mat, smooth, scale=[...], twist_deg, closed, caps)` | tubes, decks, bodies |
| `k.struts([(p0, p1), ...], r, n, mat)`, `k.beam(p0, p1, w, t)` | trusses, ties, cables |
| `k.array(part, n, dx, dy, dz)`, `k.radial(part, n, start_deg, step_deg, origin)`, `k.along(part, path, n, spacing, orient)` | repetition |

### 4.3 Compound helpers

| call | use |
|---|---|
| `k.terraces(poly, [(z_top, inset), ...], mat, deck="green_roof", trees=per_1000m2)` | sky gardens, terraced podiums |
| `k.trees(points, r=3, h=None, z_base=0)` | round crowns (planted decks, groves) |
| `k.hdb(levels=12, length=60, depth=14)` | a reference HDB slab |
| `k.gridshell(fn, nu, nv, r, skin, rib="wire")` | glazed gridshell (skin plus ribs) |
| `k.wheel(R, hub_h, rim_r, spokes, cabins, cab, width, mat, cabin_mat, bearing_axis)` | observation wheels |
| `k.Part(V, F, mat)` | raw mesh (V (n, 3), F (m, 3)) when nothing else fits |

Promoted from the zone modellers' helpers in round 2 (`kit/extras.py`, `kit/zone_cbd.py`, `kit/zone_east.py`; the `landmarks/_zone_*.py` originals stay importable):

| call | use |
|---|---|
| `k.route(ways, n=160, smooth=True)` | chain OSM ways (any order or direction) into one ordered local polyline |
| `k.resample(P, step)` | even arc-length resampling of a 2D/3D polyline |
| `k.catenary(p0, p1, sag, n)` | sagging cable points between two 3D points (draw with `sweep` or `struts`) |
| `k.deck_on_piers(path3, w, t, mat, top, pier_every, pier_r)` | viaduct or bridge deck along a 3D path, with round piers |
| `k.lattice_mast(h, b0, b1, panels, ...)` | tapered 4-leg lattice pylon with a head frame |
| `k.thick_walls(poly, z0, z1, t, mat)` | walls with real thickness (parapets, open shells). Plain `walls()` is a zero-thickness skin for closing solids |
| `k.hip_roof(poly, z, pitch, max_h, mat)`, `k.colonial(poly, wall_h, ...)` | pitched roof over any outline (courtyards, L and U plans); colonial or shophouse block with eaves |
| `k.wedge(L, D, h_front, h_back, ...)`, `k.raked(poly, fn, ...)`, `k.bowed(poly, bulge, side)` | sloped solids, height-field tops, bowed facades |
| `k.clock_tower(...)`, `k.arch_rib(p0, p1, rise, z0, ...)` | staged towers with caps; parabolic arch ribs |
| `k.profile_shell(poly, zfun, ss, ...)`, `k.lathe_ring(profile, ...)` | shells from a plan and a height profile (Jewel); rings turned from a profile |
| `k.barrel(poly, wall_h, rise, ...)`, `k.leaf(...)`, `k.canopy(poly, h, ...)` | barrel roofs, leaf roofs, flat canopies on columns |
| `k.aircraft(length, span, ...)`, `k.gate_planes(piers, avoid, ...)` | parked aircraft; aircraft placed along terminal piers |

`k.osm_massing` and every `k.osm_parts` row are NaN-safe: an untagged `roof_shape`, `colour` or `material` is `None`, so an untagged roof is flat. `"#RRGGBB:p"` material strings now apply their pattern p. `k.osm_line` also reads relation keys (`"r123"`).

### 4.4 OSM helpers (data/osm/buildings_sg.parquet and named_sg.parquet, island-wide; refs look like `"w123"`, `"n45"` or `"r456"`)

| call | returns |
|---|---|
| `k.osm_footprint(ref)` | local polygon of a building or part |
| `k.osm_parts(ref_or_poly, buffer=1)` | rows with `poly`, `h`, `min_h`, `roof_shape`, `roof_h`, `colour`, `material`, `id` |
| `k.osm_massing(within, mat, roof, default_h, podium, podium_below=60, skip, override)` | the real OSM 3D massing of a site in one call (used for MBFC, Guoco, Marina One) |
| `k.osm_near(radius, x, y, parts)` | rows near a local point |
| `k.osm_line(ref)`, `k.osm_point(ref)`, `k.osm_named(name)` | paths, bridges and points (any named OSM line or point on the island, plus cranes, masts and aircraft stands) |
| `k.osm.named.find(name, kind=None)` | keys of named features whose name contains `name`, optionally of one `kind` (`railway`, `aerialway`, `bridge`, `crane`, `parking_position` ...) |

Fetching data (rarely needed now that the PBF covers the island):
- Edits newer than the PBF: `osm_fetch.py ROOT --around lon,lat,r`, then `osm_process.py ROOT` (Overpass JSON is merged; the PBF wins on duplicates).
- Paths, bridges and named nodes: `osm_fetch.py ROOT --named 'way["name"~"Helix"](s,w,n,e);'`.
- Single objects: `--ids way:1,relation:2`.

The fetcher uses public Overpass mirrors, which are often overloaded and can take minutes per request. Run it with system `python3 -I` (stdlib only). If OSM has nothing, place parts from the brief's `offset_m` (metres east and north of the brief `anchor`; set `ANCHOR` to that anchor) or from `k.ll(lon, lat)`.

### 4.5 Materials (`kit/palette.py`)

`glass`, `glass_dark`, `glass_teal`, `glass_clear`, `glass_gold`, `white`, `white_panel`, `concrete`, `grey`, `granite`, `stone`, `cream`, `brick`, `terracotta`, `roof_grey`, `green_roof`, `grass`, `tree`, `tree_light`, `metal`, `steel_dark`, `supertree`, `supertree_canopy`, `gold`, `red`, `water`, `pool`, `deck`, `road`, `durian`, `gridshell`, `lotus`, `merlion`, `dark`, `planned` (applied automatically), and the thin-member materials `wire`, `wire_white` and `wire_dark`.

You can also pass any `"#RRGGBB"` or `"#RRGGBB:p"`. The pattern p is one of: 0 plain, 1 floor bands, 2 window grid, 3 mullions, 4 diamond lattice, 5 'durian' spikes (a fine, darker triangle lattice; `durian` uses it). Patterns 1–3 draw on walls only.

Ink class follows from the material:
- `wire*` draws no outline. Use it for every member thinner than about 2 m: spokes, cables, ties, helices, railings.
- `tree*` draws a soft outline.
- `planned` draws a blue outline.
- Everything else draws the normal ink.

## 5. Example patterns (all in `landmarks/`)

| file | technique |
|---|---|
| `marina_bay_sands.py` | an extruded (v, z) cross-section stood up with `rotate_x(90)` for the leaning legs; the SkyPark from its OSM outline; podium from OSM parts with a height cap |
| `artscience_museum.py` | `k.surface` petals in a radial layout |
| `esplanade.py`, `flower_dome.py`, `cloud_forest.py`, `national_stadium.py` | `k.shell_over` on OSM outlines; ribs and panels draped with `k.shell_z` |
| `supertree_grove.py` | `revolve` trunks with canopy funnels; positions from the brief; Skyway from OSM |
| `helix_bridge.py` | route from OSM ways, `k.spline`, `sweep` deck, `helix_along` in `wire_white` |
| `singapore_flyer.py` | `k.wheel` turned to the OSM-derived plane bearing; `LM_XY` island override |
| `merlion.py` | a small statue with `SCALE = {"close": 3.0}` |
| `mbfc.py`, `guoco_tower.py`, `marina_one.py` | `k.osm_massing` (the quickest route for towers that are mapped well in OSM) |
| `capitaspring.py`, `uob_plaza.py`, `republic_plaza.py` | OSM base plus hand-built crowns and voids |

## 6. Style rules

### 6.1 2.5D style rules (the client's "2.5-D" look)

- **The camera is fixed.** It is orthographic, looks along bearing 335 degrees (NNW, `views.AZIM`), and sits at 40 to 42 degrees elevation. Since round 2 the camera is no longer due north, so faces that point SSE are the ones the reader sees. Never model for another viewpoint. Check the MAP panel, not only the HERO panel.
- **The silhouette comes first.** Ask what makes this building recognisable from the south at 40 degrees, and model that cleanly. Skip interior detail, small balconies and anything under about 2 m in the close-up (about 20 m on the island).
- **Shading is flat.** The renderer bands light into 2–3 tones from one fixed sun in the south-west, with crisp cast shadows. There is no specular, reflection, AO, depth of field or GI, and nothing to tune per landmark. Colour comes only from materials: pick flat, light, slightly warm colours from the palette. Avoid near-black, except `dark` for small accents.
- **Facades are a few flat stripes** (patterns 1–3), never modelled windows. The stripe spacing is fixed per view, so do not scale it.
- **Ink sits on silhouettes and major creases** (the normal angle between faces is more than about 37 degrees). Avoid curved surfaces that are faceted coarsely enough to pick up crease ink. Use `smooth=True` and enough segments (domes n ≥ 48, rings ≥ 12). Thin members must be `wire*`.
- **Keep the mesh closed and facing outward.** Run `.outward()` on lofts and sweeps if the shading looks inverted (dark lit faces).

### 6.2 Truth and level of detail

- **Heights are true** (tip or roof as in the brief). The preview's elevation panel shows the catalogue height dashed in red; your model top must match it within a few metres. The view's vertical exaggeration applies to everything equally.
- **Use real footprints.** Take outlines from OSM (`osm_footprint`, `osm_parts`) or from brief offsets. Check them in the PLAN panel against the red OSM lines. Do not inflate footprints to make a building "read".
- **Level of detail by view:**
  - Close-ups (5 km wide, about 2 m/px): podium, tower, crown, sky gardens and a roof feature.
  - Island (56 km wide, about 23 m/px): only the silhouette survives.
  - One model serves both views. Keep part counts sensible: under about 50 k triangles for a hero landmark.
- **Generic city**: the renderer draws OSM and Overture buildings itself and clears them under your footprint. Use `CLEAR` to clear extra outlines. Do not model neighbours.

### 6.3 Exaggeration (the only allowed cheats)

- `SCALE = {"close": f}` applies a uniform scale (plan and height) only to small icons that would otherwise vanish: statues, gates, kiosks. Use f = 2–3 for icons smaller than about 15 m. Never use it on buildings that stand next to others whose heights the reader compares.
- The island view enlarges landmark plans; heights stay on the view's x3 scale. Every landmark gets `lm_xy` = 1.6 and the island's must-show list gets `lm_xy_must` = 2.6. Precedence: the view's `lm_xy_extra` (per id; the Gardens domes use 2.6) > your `LM_XY = {"island": f}` > `lm_xy_must` > `lm_xy`. Use `LM_XY` 1.0 when a wide object (a site, a wheel, a long bridge) would hide neighbours or overshoot a shore.
- On the island, bridges and causeways are always drawn as true-length land strips at least 3 px wide. They are never enlarged and never use a spec deck. Thin tall things (chimneys, masts) narrower than 3 px after enlargement are dropped, unless they are must-show; then they are widened to 3 px.
- Personality vignettes (`pipeline/vignettes.py`) are not landmarks. Ships sail the Singapore Strait, planes stand on real OSM aircraft stands, and quay cranes sit on real OSM crane points inside port zoning near the water. They carry no anchors.
- `must_show.json` (QA) lists the landmarks that must be anchored and drawn in each view. They are never culled. If a must-show item has no spec, it still draws via OSM, Overture or massing, so check that the fallback looks acceptable.

### 6.4 Colours

- Glass towers use `glass`, `glass_dark`, `glass_teal` or `glass_gold`.
- White architecture uses `white` or `white_panel`.
- Colonial buildings use `stone` or `cream` walls with `terracotta` or `roof_grey` roofs.
- Greenery uses `green_roof`, `grass` and `tree*`.
- Roofs of generic buildings follow URA zoning colours. Landmarks should not borrow those colours unless they really are that colour.
- If the brief or OSM gives a real colour (`colour`, `roof:colour`), you may use it as hex. Lighten very dark colours by about 20 % so they keep their ink outline.

## 7. Checklist before you hand a landmark in

- [ ] The docstring says what it is, which parts come from data (OSM ids, brief) and which are estimates.
- [ ] The preview sheet has been read as an image:
  - HERO and MAP are recognisable;
  - in PLAN the model sits on the red OSM footprint;
  - the elevation top matches the catalogue height line (or the brief's corrected height).
- [ ] No black smudges: thin members use `wire*`, and curved surfaces are smooth.
- [ ] Heights are true; any `SCALE` or `LM_XY` is justified in a comment.
- [ ] `year_from` and `year_to` from the catalogue are respected (nothing hard-coded). Plans render white automatically. In views before 2025 the renderer also removes today's generic OSM/Overture buildings inside your brief rectangle until your `year_from`, so do not clear them by hand.
- [ ] `render.py v8_marina_now v8_island_2025` (and your district board) still runs, the landmark looks right in both renders (crop and zoom), and `qa_checks.py` shows no new FAIL for your item.
- [ ] No files were written under `mockups/v8/qa/`, `data/catalog/items.csv`, or anything in `mockups/v6/` or `mockups/v7/`.

## 8. Reference: views, files and render outputs

- Views live in `mockups/v8/views.py`. Every map view, and the preview MAP panel, looks along compass bearing 335 degrees (`azim` = -25). A due-north camera sees the MBS tower row (bearing 24.5) almost end-on. At -25 the camera meets the row at about 50 degrees, so the three towers and the SkyPark read in 3/4, and the island's WSW-ENE axis still fits 16:9. The render JSON records `camera.azim_deg` and `clip_oval_3414.azim_deg`.
  - 27 views, all written as `renders/v8_<view>.png/.jpg/.json` (2400 x 1350, JPG q85):
    - `v8_island_<era>` for 2003, 2008, 2014, 2019, 2025, 2030 and `far` (2040s-50s): 68 km wide, 40 degrees, z-exaggeration 3.5, landmark plans x1.9, must-show x3.2. The frame holds all of Tekong plus sea, and keeps the menu (top left), key (top right) and card (bottom right) corners open.
    - `v8_<district>_now` (2025) and `v8_<district>_future` (`far`) for marina, civic, sentosa, jld, kallang, paya_lebar, changi, tuas, punggol and mandai: oval boards at v7's centre, width and height scale. Sentosa, changi (with Tekong) and tuas are reframed so every must-show item is on the board.
    - Each view carries `era`, `master_plan` (MP2003 to MP2025; 2030 and `far` use MP2025), `district` and `label`.
    - The round-2 names (`marina_2025`, `island_2025`, ...) still work as aliases.
  - Island generic buildings are generalised in the v6 manner. In each ~50 px cell that holds at least 5 blocks of 30 m+, the 3 tallest blocks (at least 11 px apart) become white slabs (at least 12.5 x 5 px) or point blocks (at least 7.5 px) with their zoning roof colour, so an estate reads as a small slab cluster. Commercial towers of 120 m+ are kept densely with glass walls, which builds the CBD cluster. Big sheds keep their real footprint, and low-rise is left to the zoning ground.
  - Island focal points: compact must-show landmarks and CBD towers get crisp ink, and compact must-show landmarks stand on a cream plinth about 1.2 px high. Big many-part sites keep soft ink.
  - On oval boards every landmark part is clipped to the board (`clip_part_convex`), so runways, bridges and new-town towers never overhang it.
  - Add a view by copying an entry.
- The land mask for a year comes from `data/coastline/land_YYYY.geojson`, using the newest file at or before that year (another agent maintains these).
  - Islets missing from the mask come from `mockups/v8/qa/ref/osm_land_2026.geojson`, read only.
  - Inland water comes from the coastline agent's `inland_water_YYYY.geojson` (reservoirs, Marina Reservoir, polder ponds, wide rivers). It is recessed water on land with banks, never sea.
  - Views after 2025 (and `"far"`) add future reclamation from `mockups/design-kit/future_shapes.geojson`, drawn only as (future shape - current land mask) as white blueprint ground, so existing land is never drawn twice. A shape counts from the first year of its label; a decade label ('2030s-2050s') counts from mid-decade, so Long Island and Western Island appear only in `far`. Long Island's reservoir stays water.
  - Johor is a flat ghost at sea level from the SLA map in `data/coastline/raw/sla`: pale green-grey, no slab, no ink, no zoning, fading to nothing within `JOHOR_DEPTH` (4 km) of Singapore's coast. On the island view the ink pass mixes it over the sea gradient (`ink.finish(ghost=...)`); on boards the colour is pre-mixed with the board water.
  - Views before 2025 drop today's generic buildings on land that the Master Plan of that year had as reserve, farm, park, water or sea and that later became a built class (`data/derived/change_*.geojson`). This is a proxy, because the Master Plan zones some estates before they are built.
- Zoning comes from the MP layers, with known fixes in `pipeline/scene.py: ZONE_FIX`:
  - PLAB = airport; Kranji = sports; Tanjong Pagar and Sembawang = port.
  - Reserve hatching appears only where Overture building cover is below 8 %.
- Timeline and board:
  - `board/build_timeline.py` writes `build/events.json`: the 320 events of timeline_v2 plus one entry per plan in the resolved catalogue (undated plans go under '2040s-50s, date not announced'). Each pin sits at the event's primary linked item; other linked items more than 750 m away become `related`. `LINK_FIX` holds the links the QA audit flagged.
  - Every render JSON has `events`: event id -> [x%, y%] for pinned events dated up to the render year.
  - `board/build_board.py <out.dc.html>` packs events and anchors into the client board.
- Landmark library: `library/build_library.py` makes contact sheets of the preview HERO and MAP panels, grouped by category and tagged spec or auto.
- QA gate extras: on the 2025 mask, land in the OSM 2026 coastline but not in the mask is a WARN ('post-2025 fill per OSM 2026'), not a FAIL.
- Outputs:
  - `mockups/v8/renders/<view>.png/.jpg/.json`. The JSON follows the QA schema: `camera.lon_lat_centre`, `m_per_px`, `elev_deg`, `oy` and `clip_oval_3414`, and `items` maps id to `[x%, ground y%, top y%, drawn]`.
  - Previews go to `mockups/v8/previews/<id>.png`.
  - Work files go to `mockups/v8/build/`.
