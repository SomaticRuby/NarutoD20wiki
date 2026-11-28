"""Generic repair for tables where one value was split across two columns by the PDF layout,
leaving a column with an empty header ("40" | "ft.", "2d12+10" | "(21" | "hp)", "" "4" | "hr.").
Each empty-header column is merged into the neighbour its data belongs with."""
import re
CONT = re.compile(r"^([a-z(\)]|ft\.|hr|hp|min|rd|lb|sq|×|x\b|to\b|DC\b|or\b|and\b|%)")
NUM = re.compile(r"^[+\-−–]?\d[\d,./+\-]*$")

def _join(a, b):
    return (a + " " + b).strip() if a and b else (a or b)

def repair(rows):
    if not rows or not rows[0]["h"] or any(not isinstance(c, str) for r in rows for c in r["c"]):
        return rows, None
    hdr = rows[0]["c"]
    if any(re.search(r"\d(st|nd|rd|th)\d", h) for h in hdr): return rows, None   # hand-fixed elsewhere
    data = [r for r in rows[1:] if not r["h"] and len(r["c"]) == len(hdr)]
    if len(data) != len(rows) - 1 or not any(h == "" or h.startswith("(") for h in hdr[1:]):
        return rows, None
    cols = [[r["c"][j] for r in rows] for j in range(len(hdr))]   # column-major incl. header
    j, log = 1, []
    while j < len(cols):
        h = cols[j][0]; vals = [v for v in cols[j][1:] if v]
        if h.startswith("(") and cols[j-1][0]:                      # "(hp)" header fragment
            d = "L"
        elif h == "":
            if not vals:
                d = "drop"
            else:
                right = [v for v in cols[j+1][1:] if v] if j + 1 < len(cols) else []
                left_ok = sum(bool(CONT.match(v)) for v in vals) / len(vals)
                right = [v for v in cols[j+1][1:] if v] if j + 1 < len(cols) else []
                right_cont = sum(bool(CONT.match(v)) for v in right) / len(right) if right else 0
                lv = [v for v in cols[j-1][1:] if v]
                comma = sum(v.endswith(",") for v in lv) / len(lv) if lv else 0
                nr = len(cols[j]) - 1
                pairs = [(v, cols[j+1][i+1]) for i, v in enumerate(cols[j][1:]) if v] if j + 1 < len(cols) else []
                pair_cont = sum(bool(CONT.match(b)) for a, b in pairs) / len(pairs) if pairs else 0
                abil = right and all(v in ("Str", "Dex", "Con", "Int", "Wis", "Cha") for v in right)
                if left_ok >= .6 or comma >= .5: d = "L"
                elif sum(v.endswith(",") for v in vals) / len(vals) >= .5 or abil or pair_cont >= .8: d = "R"
                elif len(vals) <= nr / 3: d = "L"
                elif right_cont >= .6 and sum(bool(NUM.match(v)) for v in vals) / len(vals) >= .6: d = "R"
                else: d = None
        else:
            d = None
        if d == "drop":
            del cols[j]; log.append("drop"); continue
        if d == "L":
            cols[j-1] = [_join(a, b) for a, b in zip(cols[j-1], cols[j])]; del cols[j]; log.append("L:" + h); continue
        if d == "R":
            cols[j+1] = [_join(a, b) for a, b in zip(cols[j], cols[j+1])]; del cols[j]; log.append("R"); continue
        j += 1
    if not log:
        return rows, None
    out = [{"h": r["h"], "c": [cols[k][i] for k in range(len(cols))]} for i, r in enumerate(rows)]
    return out, log
