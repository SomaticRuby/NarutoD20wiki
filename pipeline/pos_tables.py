"""Rebuild a table straight from word positions in the PDF, given the column cut points.
A line with a word in the first column starts a row; a line without one continues the row above, cell by cell."""
import json, re, bisect
from class_tables import BYP

def _join(a, b):
    if not a: return b
    if b == "ss" or a.endswith("-"): return a.rstrip("-") + b
    return a + " " + b

def extract(spans, cuts, group_x=None, stop=None):
    """spans: [(page, top_from, top_to)]; cuts: x boundaries between columns (len = ncols-1).
    group_x: a line with only a first-column word starting left of this x is a group-header row.
    Returns list of (is_group, [cells])."""
    rows = []
    for p, a, b in spans:
        for r in BYP[p]:
            if not (a < r["top"] < b): continue
            ws = r["w"]
            if stop and stop(" ".join(w["t"] for w in ws)): break
            cols = [""] * (len(cuts) + 1)
            for w in ws:
                c = bisect.bisect_right(cuts, w["x0"])
                cols[c] = _join(cols[c], w["t"])
            only_name = cols[0] and not any(cols[1:])
            if cols[0] and (not only_name or group_x is None or ws[0]["x0"] < group_x):
                if only_name and group_x is not None:
                    rows.append((True, cols))
                elif only_name and rows:   # name wrapped onto its own line
                    g, prev = rows[-1]; prev[0] = _join(prev[0], cols[0])
                else:
                    rows.append((False, cols))
            elif rows:
                g, prev = rows[-1]
                rows[-1] = (g, [_join(x, y) for x, y in zip(prev, cols)])
    return [(g, [re.sub(r"\s+", " ", c).strip().replace("Uconsciousness", "Unconsciousness") for c in cols]) for g, cols in rows]
