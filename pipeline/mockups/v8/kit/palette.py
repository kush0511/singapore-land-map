"""One palette for the whole scene: landmark materials, URA zoning colours, generic-building colours.

A material = base colour (sRGB hex) + facade pattern (0 plain, 1 floor bands, 2 window grid, 3 mullions)
+ ink (0 dark ink outline, 1 blue ink = planned white model).  Everything is cel-shaded by one sun in
Blender, so pick mid-light colours: the shader darkens shadow sides by itself.
"""

MATERIALS = {
    # name            colour     pattern
    "glass":         ("#9CC4E4", 1),   # pale blue curtain wall (floor bands)
    "glass_dark":    ("#5F8DBD", 1),   # deeper blue glass (MBFC, OFC)
    "glass_teal":    ("#8CCBC8", 1),   # green-blue glass (Asia Square, Marina One)
    "glass_clear":   ("#CFE6F2", 3),   # conservatory glass (Flower Dome / Cloud Forest)
    "glass_gold":    ("#D8C08A", 1),   # bronze glass (Republic Plaza tint)
    "white":         ("#F4F2EC", 0),   # white concrete / panels
    "white_panel":   ("#EEF0F0", 1),   # MBS hotel towers (white with fine floor lines)
    "concrete":      ("#D6D2C8", 0),
    "grey":          ("#AEB4BA", 0),
    "granite":       ("#B9A89A", 1),   # UOB / OCBC style stone-clad tower
    "stone":         ("#E8D7B0", 0),   # warm stone / colonial plaster
    "cream":         ("#F3E6C4", 0),
    "brick":         ("#B9574A", 0),
    "terracotta":    ("#C9673F", 0),   # clay roof tiles
    "roof_grey":     ("#7E8790", 0),
    "green_roof":    ("#7CC266", 0),   # planted terraces / roof gardens
    "grass":         ("#93CF6E", 0),
    "tree":          ("#4FA85A", 0),
    "tree_light":    ("#7CC46A", 0),
    "metal":         ("#B4BCC6", 0),   # light steel
    "steel_dark":    ("#56606C", 0),
    "supertree":     ("#8E6487", 0),   # rust-mauve steel trunks
    "supertree_canopy": ("#A07898", 4),
    "gold":          ("#DDAF3E", 0),
    "red":           ("#D2483E", 0),
    "water":         ("#5DB5DA", 0),
    "pool":          ("#59C3E0", 0),
    "deck":          ("#D9CDB4", 0),   # timber / paving decks
    "road":          ("#CFC8BA", 0),
    "durian":        ("#B9BFC4", 5),   # Esplanade sunshade spikes: silver-grey aluminium, fine triangle 'spike' lattice
    "gridshell":     ("#D4E8EE", 4),   # glazed gridshell (conservatories): pale glass + lattice
    "lotus":         ("#F7F5F0", 0),   # ArtScience white FRP
    "merlion":       ("#F1EEE6", 0),
    "dark":          ("#3B4552", 0),
    "planned":       ("#FFFFFF", 0),   # architect's white model (auto-applied to plans; blue ink)
    # thin members: drawn WITHOUT ink outlines (cables, spokes, ties, mesh) - otherwise they turn into black smudges
    "wire":          ("#C3CAD2", 0),
    "wire_white":    ("#F2F2EE", 0),
    "wire_dark":     ("#5E6874", 0),
}
# ink class per material: 0 normal ink, 1 blue ink (planned), 2 no ink (thin members), 3 soft ink (foliage)
INK_CLASS = {"planned": 1, "wire": 2, "wire_white": 2, "wire_dark": 2, "tree": 3, "tree_light": 3}

# URA Master Plan logic (same as v6): ground field tint per class, and roof colour for generic buildings
GROUND = {"res": "#F7D58B", "com": "#9CC3EE", "ind": "#C9B3E6", "port": "#C3CBD6", "airport": "#D3D8DF",
          "civic": "#F3A9B4", "def": "#B9BF92", "reserve": "#FBFAF5", "util": "#D8CFC0", "park": "#9AD07A",
          "sports": "#BEDD7A", "farm": "#DCD58A", "cemetery": "#AFC39C", "water": "#5DB5DA", "road": "#F4EAD3",
          "none": "#F4EAD3"}
ROOF = {"res": "#EE9B2F", "com": "#3E7FD0", "ind": "#8D69C4", "port": "#7E8C9E", "airport": "#AAB4C0",
        "civic": "#D9465A", "def": "#7D8A55", "reserve": "#C9C2B4", "util": "#9C907E", "park": "#5FA548",
        "sports": "#7FAE3E", "farm": "#A79C4C", "cemetery": "#7E9568", "water": "#4C9CC4", "road": "#B8AE9C",
        "none": "#B8AE9C"}
WALL = "#F6F1E7"          # generic walls stay light (roof carries the class)
WALL_TINT = 0.16          # walls take this much of the class roof colour

INK = "#1E2B3C"
BLUE_INK = "#4F7AA8"
SEA, SEA_DEEP, SHALLOW = "#3FA4CC", "#2F8DB8", "#86D2E6"
PAPER = "#F4EAD3"
SIDE_SAND, SIDE_EARTH = "#E7C58A", "#B9794A"
BP_TOP, BP_GRID = "#EAF5FB", "#BBDDF0"     # blueprint ground under planned things


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, t):
    A, B = rgb(a), rgb(b)
    return "#%02X%02X%02X" % tuple(int(round(255 * (x * (1 - t) + y * t))) for x, y in zip(A, B))


def material(name):
    """(rgb 0-1, pattern) for a material name; unknown names that look like hex colours are accepted"""
    if name in MATERIALS:
        c, p = MATERIALS[name]
        return rgb(c), p
    if isinstance(name, str) and ":" in name:          # "#RRGGBB:pattern" (checked first: it also starts with '#')
        c, p = name.split(":", 1)
        return rgb(c), int(p)
    if isinstance(name, str) and name.startswith("#"):
        return rgb(name), 0
    raise KeyError(f"unknown material {name!r}; add it to kit/palette.py MATERIALS or pass '#RRGGBB'")
