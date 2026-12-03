"""Download OSM buildings + 3D building parts for Singapore from the Overpass API, tile by tile.

Raw responses go to ROOT/data/osm/raw/tile_<i>_<j>.json (one file per tile; existing files are skipped, so the
command can be re-run to resume).  Polite: one request at a time, pause between tiles, back off on 429/5xx,
generic User-Agent.

usage: python3 -I mockups/v8/pipeline/osm_fetch.py <ROOT>     (stdlib only; any Python 3 whose CA store validates the mirrors)
       ... osm_fetch.py <ROOT> --ids way:123,relation:456   (fetch single objects into raw/ids_<hash>.json)
       ... osm_fetch.py <ROOT> --around LON,LAT[,RADIUS_M]   (buildings + parts around one landmark, default 400 m,
           into raw/around_<lon>_<lat>.json - use this before modelling a landmark outside the fetched tiles)
       ... osm_fetch.py <ROOT> --named '<overpass statements>'  (paths/bridges/outlines into raw/named/, used by
           Kit.osm_line / osm_point / osm_named)
"""
import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(sys.argv[1])
RAW = ROOT / "data" / "osm" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
ENDPOINTS = ["https://maps.mail.ru/osm/tools/overpass/api/interpreter", "https://overpass-api.de/api/interpreter",
             "https://overpass.kumi.systems/api/interpreter"]
UA = "illustrated-map-renderer/0.8 (research prototype)"
BBOX = (103.59, 1.15, 104.10, 1.48)        # w s e n
DLON, DLAT = 0.085, 0.066

Q = """[out:json][timeout:300];
(
  way["building"]({s},{w},{n},{e});
  relation["building"]({s},{w},{n},{e});
  way["building:part"]({s},{w},{n},{e});
  relation["building:part"]({s},{w},{n},{e});
  way["man_made"~"tower|bridge"]({s},{w},{n},{e});
);
out tags geom;"""


def post(query, attempts=12):
    data = urllib.parse.urlencode({"data": query}).encode()
    for attempt in range(attempts):
        ep = ENDPOINTS[attempt % len(ENDPOINTS)]
        try:
            req = urllib.request.Request(ep, data=data, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=400) as r:
                return r.read()
        except Exception as ex:  # noqa: BLE001
            wait = 20 * (attempt + 1)
            print(f"  {ep}: {ex}; retry in {wait}s", flush=True)
            time.sleep(wait)
    raise RuntimeError("overpass failed")


def tiles():
    """quarter tiles (0.0425 x 0.033 deg); a quarter is skipped if its full-size parent tile is already on disk"""
    for i, j, (s, w, n, e) in big_tiles():
        if (RAW / f"tile_{i}_{j}.json").exists():
            continue
        hl, hw = (n - s) / 2, (e - w) / 2
        for a in range(2):
            for b in range(2):
                yield f"{i}_{j}_{a}{b}", "", (s + b * hl, w + a * hw, s + (b + 1) * hl, w + (a + 1) * hw)


def big_tiles():
    w0, s0, e0, n0 = BBOX
    i = 0
    lon = w0
    while lon < e0 - 1e-9:
        j, lat = 0, s0
        while lat < n0 - 1e-9:
            yield i, j, (lat, lon, min(lat + DLAT, n0), min(lon + DLON, e0))
            lat += DLAT
            j += 1
        lon += DLON
        i += 1


def fetch_tile(name, bb, depth):
    """fetch one tile; if every mirror keeps failing, split it in four (dense CBD tiles time out)"""
    s, w, n, e = bb
    out = RAW / f"{name}.json"
    if out.exists() and out.stat().st_size > 50:
        return
    if depth == 0 and any(RAW.glob(f"{name}_*.json")):
        pass
    t0 = time.time()
    try:
        raw = post(Q.format(s=s, w=w, n=n, e=e), attempts=4 if depth < 3 else 12)
        js = json.loads(raw)
        if js.get("remark") and "error" in js["remark"].lower():
            raise RuntimeError(js["remark"][:200])
    except Exception as ex:  # noqa: BLE001
        if depth >= 3:
            print(f"{name}: giving up ({ex})", flush=True)
            return
        print(f"{name}: {ex} -> splitting", flush=True)
        hl, hw = (n - s) / 2, (e - w) / 2
        for a in range(2):
            for b in range(2):
                fetch_tile(f"{name}_{a}{b}", (s + b * hl, w + a * hw, s + (b + 1) * hl, w + (a + 1) * hw), depth + 1)
        return
    out.write_bytes(raw)
    print(f"{name} ({s:.4f},{w:.4f}) {len(js.get('elements', []))} elements {time.time() - t0:.0f}s", flush=True)
    time.sleep(4)


def main():
    if "--named" in sys.argv:
        # free Overpass statements for non-building features, e.g.
        #   --named 'way["name"~"Helix"](1.28,103.85,1.29,103.87); node["name"="Merlion"](1.27,103.80,1.30,103.87);'
        body = sys.argv[sys.argv.index("--named") + 1]
        q = f"[out:json][timeout:120];\n(\n{body}\n);\nout tags geom;"
        d = RAW / "named"
        d.mkdir(exist_ok=True)
        out = d / f"q_{hashlib.md5(body.encode()).hexdigest()[:10]}.json"
        out.write_bytes(post(q))
        print(out, len(json.loads(out.read_text()).get("elements", [])), "elements")
        return
    if "--around" in sys.argv:
        v = [float(x) for x in sys.argv[sys.argv.index("--around") + 1].split(",")]
        lon, lat, r = v[0], v[1], (v[2] if len(v) > 2 else 400.0)
        dlat, dlon = r / 110574.0, r / 111320.0
        fetch_tile(f"around_{lon:.4f}_{lat:.4f}", (lat - dlat, lon - dlon, lat + dlat, lon + dlon), 3)
        return
    if "--ids" in sys.argv:
        ids = sys.argv[sys.argv.index("--ids") + 1].split(",")
        body = "\n".join(f"  {t}({n});" for t, n in (s.split(":") for s in ids))
        q = f"[out:json][timeout:120];\n(\n{body}\n);\nout tags geom;"
        out = RAW / f"ids_{hashlib.md5(','.join(sorted(ids)).encode()).hexdigest()[:10]}.json"
        out.write_bytes(post(q))
        print(out)
        return
    # CBD first (so Marina Bay can be built while the rest arrives), then outward
    order = sorted(tiles(), key=lambda t: ((t[2][1] + t[2][3]) / 2 - 103.855) ** 2 + ((t[2][0] + t[2][2]) / 2 - 1.285) ** 2)
    for i, j, bb in order:
        name = f"tile_{i}{'_' + str(j) if j != '' else ''}"
        fetch_tile(name, bb, 0)
    print("done")


if __name__ == "__main__":
    main()
