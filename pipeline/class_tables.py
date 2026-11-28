"""Re-extract the advanced/prestige class level tables straight from word positions in the PDF (ex/all.jsonl).
The generic table builder mangles these (wrapped 'Special' text, superscript ordinals, tables cut at page breaks),
so each table is rebuilt from its caption: columns come from the header words' positions, a row starts at a level
number, and wrapped lines are appended to the cell they sit under. Used by fixups (replace) and builder_data."""
import json, re, collections

L = [json.loads(l) for l in open("/home/claude/work/ex/all.jsonl")]
BYP = collections.defaultdict(list)
for r in L:
    BYP[r["p"]].append(r)

def words(r):  # glue superscript ordinals onto their number: "1" + "st" -> "1st"
    out = []
    for w in r["w"]:
        if out and w["sz"] <= 8 and re.fullmatch(r"st|nd|rd|th", w["t"]) and re.fullmatch(r"\d+", out[-1]["t"]):
            out[-1] = {**out[-1], "t": out[-1]["t"] + w["t"], "x1": w["x1"]}
        else:
            out.append(dict(w))
    return out

def is_row_start(ws, lim):
    return ws and ws[0]["x0"] < lim and re.fullmatch(r"\d+(st|nd|rd|th)?", ws[0]["t"])

def extract(caption):
    """-> (pdf page, header list, rows list) for the table under `caption`, or None."""
    for p in sorted(BYP):
        lines = BYP[p]
        k = next((i for i, r in enumerate(lines) if " ".join(w["t"] for w in r["w"]) == caption), None)
        if k is not None:
            break
    else:
        return None
    if k + 1 >= len(lines):                      # caption alone at the foot of a page: the table is on the next
        p += 1; lines = BYP[p]; k = -1
    hdr_lines, i = [], k + 1
    while i < len(lines) and not is_row_start(words(lines[i]), 120):
        hdr_lines.append(words(lines[i])); i += 1
    last = hdr_lines[-1]                       # bottom header line: one word per column
    x0s = [w["x0"] for w in last]
    left = x0s[0]
    # columns: [start, end) boundaries a little left of each header word
    bounds = [b - 9 for b in x0s[1:]]
    col = lambda x: sum(1 for b in bounds if x >= b)
    hdr = [[] for _ in x0s]
    for ln in hdr_lines:
        for w in ln:
            hdr[col((w["x0"] + w["x1"]) / 2 if w["t"] not in ("Special",) else w["x0"])].append(w["t"])
    header = [" ".join(h) for h in hdr]
    rows, page, pages_used = [], p, [p]
    def take(lines, start):
        j = start
        while j < len(lines):
            ws = words(lines[j])
            if is_row_start(ws, left + 20):
                cells = [[] for _ in x0s]
                for w in ws: cells[col(w["x0"] if w["x0"] > x0s[min(5, len(x0s) - 1)] - 9 else (w["x0"] + w["x1"]) / 2)].append(w["t"])
                rows.append(cells)
            elif rows and ws and ws[0]["x0"] >= x0s[1] - 9 and len(ws) < 12 and ws[0]["sz"] >= 10 and not ws[0]["st"]:
                for w in ws: rows[-1][col(w["x0"])].append(w["t"])   # wrapped text under its column
            else:
                return j, True
            j += 1
        return j, False
    j, ended = take(lines, i)
    while not ended:                             # table runs off the bottom of the page: continue on the next
        page += 1
        nxt = BYP.get(page, [])
        s = 0
        while s < len(nxt) and not is_row_start(words(nxt[s]), left + 20):
            t = " ".join(w["t"] for w in nxt[s]["w"])
            if s > 4 or not (t.startswith("TABLE") or all(w["st"] == "B" for w in nxt[s]["w"])):
                break
            s += 1
        if s >= len(nxt) or not is_row_start(words(nxt[s]), left + 20):
            break
        pages_used.append(page)
        j, ended = take(nxt, s)
    rows = [[re.sub(r"(\w)- (\w)", r"\1-\2", " ".join(c)) for c in r] for r in rows]
    return pages_used, header, rows

def all_tables():
    caps = []
    for r in L:
        t = " ".join(w["t"] for w in r["w"])
        if re.match(r"TABLE: THE [A-Z' -]+$", t):
            caps.append(t)
    out = {}
    for c in caps:
        res = extract(c)
        if res:
            out[c] = res
    return out

if __name__ == "__main__":
    for c, (pg, h, rows) in all_tables().items():
        lv = [int(re.match(r"\d+", r[0]).group()) for r in rows]
        ok = lv == list(range(1, len(lv) + 1)) and all(len(r) == len(h) for r in rows)
        print(("OK " if ok else "?? ") + c[10:], pg, len(rows), "|", h)
        if not ok or c.endswith(("HUNTER", "MIME", "BEASTLORD")):
            for r in rows: print("     ", r)
