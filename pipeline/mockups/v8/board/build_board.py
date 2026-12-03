"""Pack events + v8 render anchors into the client board (MovingDay8.dc.html).

Routing (as v7, on v8 views; a pin only appears on a render whose year >= the event year):
  past events before 2025      -> the first island era at or after the year (2003/2008/2014/2019/2025)
  2025                         -> the district 'now' board whose anchor sits nearest its centre, else island 2025
  2026 and later (incl. plans) -> the district 'future' board, else island 2030 (<= 2030) / island 2040s-50s
Each event's pin is the render JSON's 'events' anchor (placed at the linked item's resolved coordinate by
board/build_timeline.py). Image srcs stay '{{IMG:v8_<view>}}' placeholders.

usage: uv run --project mockups/v8 python -I mockups/v8/board/build_board.py <out.dc.html>
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V8 = HERE.parent
R = V8 / "renders"
sys.path.insert(0, str(V8))
from views import VIEWS  # noqa: E402

EV = json.loads((V8 / "build" / "events.json").read_text())
NAMES = [n for n in VIEWS if (R / f"{n}.json").exists()]
J = {n: json.loads((R / f"{n}.json").read_text()) for n in NAMES}
DIST = []
for n in NAMES:
    d = VIEWS[n].get("district")
    if d and d not in DIST:
        DIST.append(d)


def era_label(n):
    v = VIEWS[n]
    e = v["era"]
    if v.get("district"):
        return "today (2025)" if e == 2025 else "future (plans to the 2050s)"
    return {2030: "2030", "far": "2040s–50s"}.get(e, str(e))


def district_for(e, suffix):
    best, bd = None, 1e9
    for d in DIST:
        n = f"v8_{d}_{suffix}"
        a = J.get(n, {}).get("events", {}).get(e["id"])
        if a:
            dd = (a[0] - 50) ** 2 + (a[1] - 50) ** 2
            if dd < bd:
                best, bd = n, dd
    return best


def route(e):
    y = e["y"]
    if y < 2025:
        # the first island era at or after the event (a pin may only sit on a render whose year >= the event's:
        # v7's 'latest era <= year' would leave 2004-07, 2009-13 ... events without a pin)
        yy = min(v for v in (2003, 2008, 2014, 2019, 2025) if v >= y)
        return f"v8_island_{yy}"
    if y == 2025:
        return district_for(e, "now") or "v8_island_2025"
    return district_for(e, "future") or ("v8_island_2030" if y <= 2030 else "v8_island_far")


def main(out):
    rows = []
    for e in EV:
        n = route(e)
        a = J[n].get("events", {}).get(e["id"])
        rows.append([e["y"], e["yl"], e["d"], e["c"], e["t"], e["s"], e["p"], e["f"], NAMES.index(n),
                     a[0] if a else None, a[1] if a else None])
    renders = [[n, VIEWS[n].get("label") or "Whole island", era_label(n), J[n].get("master_plan") or "MP2025"]
               for n in NAMES]
    data = "const EVD = " + json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + ";\n    const RND = " + \
           json.dumps(renders, ensure_ascii=False, separators=(",", ":")) + ";\n    const IMG = {" + \
           ",".join(f"'{n}':'{{{{IMG:{n}}}}}'" for n in NAMES) + "};"
    tpl = (HERE / "board_template.dc.html").read_text()
    assert "/*DATA*/" in tpl
    html = tpl.replace("/*DATA*/", data)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(html)
    use = {}
    for r_ in rows:
        use[NAMES[r_[8]]] = use.get(NAMES[r_[8]], 0) + 1
    print("bytes", len(html.encode()), "events", len(rows), "with pin", sum(r_[9] is not None for r_ in rows),
          "renders", len(NAMES))
    print(json.dumps(use))


if __name__ == "__main__":
    main(sys.argv[1])
