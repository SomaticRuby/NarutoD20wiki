"""Scan every table on the site for signs of bad PDF extraction. Writes table_audit.json and prints a summary.
Each finding: page id, table index on the page, the problems, and the table's header row."""
import json, re, collections, sys

P = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/site/pages.json"))
cell = lambda c: "".join(x[1] for x in c) if isinstance(c, list) else (c or "")
ORD = r"\d+(?:st|nd|rd|th)"

def problems(rows, prev_tbl_cols):
    out = []
    hdr = [cell(c).strip() for c in rows[0]["c"]] if rows and rows[0]["h"] else None
    data = [[cell(c).strip() for c in r["c"]] for r in rows if not r["h"]]
    widths = collections.Counter(len(r) for r in data)
    modal = widths.most_common(1)[0][0] if widths else 0
    if hdr is not None:
        if any(re.search(f"(?:{ORD}){{2,}}", h) for h in hdr):
            out.append("header cells run together (ordinals merged)")
        if hdr and sum(1 for h in hdr if not h) and sum(1 for h in hdr if not h) >= 1 and len(hdr) > 2:
            out.append(f"{sum(1 for h in hdr if not h)} empty header cell(s)")
        if modal and len(hdr) != modal:
            out.append(f"header has {len(hdr)} columns, most rows have {modal}")
        multi = [h for h in hdr if len(h.split()) >= 4 and re.search(r"\b(\w+) \1\b|Bonus Bonus|Save Save", h)]
        if multi:
            out.append("header words from two columns merged: " + "; ".join(multi))
        if hdr and re.match(r"^\(", hdr[-1] or "x"):
            out.append("header ends with a stray fragment")
    if len(widths) > 1:
        odd = sum(n for w, n in widths.items() if w != modal)
        if odd:
            out.append(f"{odd} of {len(data)} rows have a different number of cells")
    if data:
        empty = sum(1 for r in data for c in r if not c)
        tot = sum(len(r) for r in data)
        if tot and empty / tot > 0.25 and len(data) > 1:
            out.append(f"{round(100 * empty / tot)}% of cells empty")
        long = [c for r in data for c in r if len(c) > 160]
        if long:
            out.append(f"{len(long)} very long cell(s): paragraph text may have been swept in")
    if len(data) <= 1:
        out.append("only %d data row(s): possibly a fragment of a table split by a page break" % len(data))
    # a column of levels should run 1st, 2nd, 3rd ... without gaps
    if hdr and hdr[0] == "Level" and data:
        lv = [int(m.group(1)) for r in data if (m := re.match(r"(\d+)", r[0] or ""))]
        if lv and lv != list(range(lv[0], lv[0] + len(lv))):
            out.append("level column out of sequence: " + ",".join(map(str, lv)))
    return out, hdr

found = []
n = 0
for p in P:
    ti = 0
    for b in p["b"]:
        if b["t"] != "table":
            continue
        n += 1
        pr, hdr = problems(b["rows"], None)
        if pr:
            found.append({"page": p["id"], "title": p["t"], "pg": p["pg"], "i": ti, "problems": pr,
                          "header": hdr, "rows": len(b["rows"])})
        ti += 1
json.dump(found, open("/home/claude/work/table_audit.json", "w"), indent=1, ensure_ascii=False)
kinds = collections.Counter(re.sub(r"\d+", "N", x.split(":")[0]) for f in found for x in f["problems"])
print(f"{n} tables, {len(found)} with possible problems")
for k, v in kinds.most_common():
    print(f"  {v:4d}  {k}")
