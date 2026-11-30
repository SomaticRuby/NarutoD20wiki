"""Turn styled lines (ex/all.jsonl) into wiki pages (pages.json)."""
import json, re, collections

CHAPTERS = [  # (num, title, first, last)
    (0, "Introduction", 8, 10), (1, "Basic Game Mechanics", 11, 40), (2, "Nonhuman Heroes", 41, 48),
    (3, "Basic Classes", 49, 70), (4, "Starting Occupations", 71, 77), (5, "Skills", 78, 100),
    (6, "Feats", 101, 132), (7, "Equipment", 133, 171), (8, "Ninja Ranks", 172, 173),
    (9, "Advanced and Prestige Classes", 174, 249), (10, "Techniques", 250, 270), (11, "Bloodlines and Templates", 756, 835),
    (12, "Friends and Foes", 836, 925), (13, "Summoning", 926, 972), (14, "Quests and Events", 973, 988),
    (15, "Epics", 989, 1035), (16, "Ninja Tools", 1036, 1094), (17, "Game Mastering", 1095, 1111),
]
import sys
sys.path.insert(0, "/home/claude/work")
from columns import layout, flag_tables
import os
_SUPP = json.load(open(os.environ["SUPP"])) if os.environ.get("SUPP") else None   # supplement mode (supp_build.py)
if _SUPP:
    CHAPTERS = [tuple(c) for c in _SUPP["chapters"]]
_raw = [json.loads(l) for l in open(_SUPP["raw"] if _SUPP else "/home/claude/work/ex/all.jsonl")]
GLUE = {"ProficiencyFuinjutsu": ("Proficiency", "Fuinjutsu"), "Penetration\u2014": ("Penetration", "\u2014"),
        "WeightPurchase": ("Weight", "Purchase")}
for r in _raw:
    nw = []
    for w in r["w"]:
        if w["t"] in GLUE:
            a, b = GLUE[w["t"]]
            # the PDF placed the second word at a column edge; estimate where the first word ends
            split = 160.0 if w["x0"] < 160 < w["x1"] else (w["x1"] - (w["x1"] - w["x0"]) * len(b) / len(w["t"]))
            nw.append({**w, "t": a, "x1": min(split - 4, w["x1"])})
            nw.append({**w, "t": b, "x0": split})
        else:
            nw.append(w)
    r["w"] = nw
_bypage = collections.OrderedDict()
for r in _raw:
    _bypage.setdefault(r["p"], []).append(r)
rows = []
for p, prs in _bypage.items():
    rows.extend(flag_tables(layout(prs)))

def text_of(ws):
    out = ""
    for w in ws:
        if out and w["sz"] <= 7.5 and re.fullmatch(r"st|nd|rd|th", w["t"]):
            out += w["t"]           # superscript ordinal: 1st
        else:
            out += (" " if out else "") + w["t"]
    return out

def segs_of(ws):
    """Inline runs [(style, text)] merging same-style words."""
    segs = []
    for w in ws:
        st = w["st"]
        t = w["t"]
        sup = w["sz"] <= 7.5 and re.fullmatch(r"st|nd|rd|th", t)
        if segs and (segs[-1][0] == st or sup):
            segs[-1][1] += ("" if sup or re.match(r"^[,.;:!?)\]]", t) else " ") + t
        else:
            if segs and not re.match(r"^[,.;:!?)\]]", t):
                t = " " + t
            segs.append([st, t])
    return segs

def kind(r):
    ws = r["w"]
    szs = [w["sz"] for w in ws if not (w["sz"] <= 7.5)]
    mx = max(szs) if szs else ws[0]["sz"]
    allb = all("B" in w["st"] for w in ws)
    txt = text_of(ws)
    if mx >= 15.5 and allb:
        return "chapter"
    if allb and mx >= 12 and ws[0]["sz"] >= 12 and not txt.startswith("TABLE"):
        return "h%d" % {14: 1, 13: 2}.get(int(mx), 3) if mx >= 13 else "h3"
    if txt.startswith("TABLE") and "B" in ws[0]["st"] and ws[0]["sz"] <= 11:
        return "caption"
    if "B" in ws[0]["st"] and ws[0]["sz"] >= 13:
        return "runin"          # "Academy Student : Fresh out of ..." style heading
    if mx <= 11 and not (mx < 9.5 and "B" not in ws[0]["st"]):
        return "table"
    if mx < 9.5:
        return "note"
    if r.get("tab"):
        return "table"
    return "body"

pages = []
for num, ctitle, a, b in CHAPTERS:
    crows = [r for r in rows if a <= r["p"] <= b]
    if num == 10 and not _SUPP:   # the technique rules end where the first technique entry begins (p. 270)
        stop = next(k for k, r in enumerate(crows) if r["p"] == 270 and text_of(r["w"]).startswith("Advanced Seal: Bakudan"))
        crows = crows[:stop]
    for r in crows:
        r["k"] = kind(r)
    # merge multi-line headings (unbalanced parens or tiny gap, same kind)
    merged = []
    for r in crows:
        if merged and r["k"] == merged[-1]["k"] and r["k"] in ("h1", "h2", "h3", "chapter") \
                and r["p"] == merged[-1]["p"] and r["top"] - merged[-1]["top"] < 18:
            prevt = text_of(merged[-1]["w"])
            if prevt.count("(") > prevt.count(")") or not re.search(r"[)\]:.]$", prevt) and len(prevt) > 45:
                merged[-1]["w"] = merged[-1]["w"] + r["w"]
                continue
        merged.append(r)
    crows = merged

    # decide which headings start pages
    bloodline_rows, in_bl, demote = set(), False, set()
    if num == 11:
        for i, r in enumerate(crows):
            t = text_of(r["w"])
            if r["k"] == "h1" and t.startswith("Templates"):
                in_bl = False
            if r["k"] == "h2":
                end = next((q for q in range(i + 1, len(crows)) if crows[q]["k"] in ("h1", "h2", "h3")
                            and not text_of(crows[q]["w"]).startswith("Requirements")), len(crows))
                j = next((q for q in range(i + 1, min(end, i + 60))
                          if text_of(crows[q]["w"]).startswith("Requirements")), None)
                if j or "[Doujutsu]" in t:
                    bloodline_rows.add(i); in_bl = True
                elif in_bl:
                    demote.add(i)
    def starts_page(i, r):
        k, t = r["k"], text_of(r["w"])
        if k == "chapter":
            return True
        if num == 5 and k == "h3" and re.search(r"\((Str|Dex|Con|Int|Wis|Cha|None)\)", t):
            return True
        if i in demote:
            return False
        if num in (6, 15) and k == "h3" and i + 1 < len(crows) \
                and re.match(r"(Prerequisites?|Benefit)s?:", text_of(crows[i + 1]["w"])):
            return True             # a feat whose heading was printed a size smaller
        if num == 11 and k == "h3" and "[Doujutsu]" in t:
            return True
        if num == 12 and r["p"] >= 860:
            ahead = " ".join(text_of(x["w"]) for x in crows[i + 1:i + 4])
            if k == "h3":
                return bool(re.search(r"\bCR\s*\d", ahead))
            if k == "h2" and re.search(r"(^| )Rank: \d", ahead):
                demote.add(i)       # a character's signature technique: section of that character
                return False
        return k in ("h1", "h2", "runin")

    cur = None
    para = None
    last_row = None
    for i, r in enumerate(crows):
        k = r["k"]
        t = text_of(r["w"])
        if k in ("chapter", "h1", "h2", "h3", "runin") and starts_page(i, r):
            title = t
            rest = None
            if k == "runin":
                bold = [w for w in r["w"] if "B" in w["st"]]
                title = text_of(bold).rstrip(" :")
                rest = segs_of([w for w in r["w"] if "B" not in w["st"]])
            if k == "chapter":
                title = ctitle if (num or _SUPP) else "Introduction"
            cur = {"chapter": num, "title": re.sub(r"\s+", " ", title).strip(), "level": k, "blocks": [],
                   "page": r["p"]}
            pages.append(cur)
            para = None
            if rest:
                para = {"t": "p", "segs": rest}
                cur["blocks"].append(para)
            last_row = r
            continue
        if cur is None:
            continue
        if k in ("h1", "h2", "h3", "runin"):
            if k == "runin":
                bold = [w for w in r["w"] if "B" in w["st"]]
                cur["blocks"].append({"t": "h", "lvl": 3, "text": text_of(bold).rstrip(" :")})
                para = {"t": "p", "segs": segs_of([w for w in r["w"] if "B" not in w["st"]])}
                cur["blocks"].append(para)
            else:
                cur["blocks"].append({"t": "h", "lvl": {"h1": 2, "h2": 2, "h3": 3}[k], "text": t,
                                      "ability": i in demote})
                para = None
            last_row = r
            continue
        if k == "caption":
            cur["blocks"].append({"t": "caption", "text": t})
            para = None
            last_row = r
            continue
        if k in ("table", "note"):
            blk = cur["blocks"][-1] if cur["blocks"] else None
            if k == "table":
                if not (blk and blk["t"] == "table" and last_row and last_row["k"] == "table"
                        and (r["p"] != last_row["p"] or r["top"] - last_row["top"] < 40)):
                    blk = {"t": "table", "rows": []}
                    cur["blocks"].append(blk)
                blk["rows"].append(r["w"])
            else:
                if blk and blk["t"] == "note" and last_row and last_row["k"] == "note" and r["top"] - last_row["top"] < 14:
                    blk["text"] += " " + t
                else:
                    cur["blocks"].append({"t": "note", "text": t})
            para = None
            last_row = r
            continue
        # body text: continue paragraph or start a new one
        new = True
        if para is not None and last_row is not None and last_row["k"] in ("body", "runin"):
            if r["p"] == last_row["p"]:
                gap = r["top"] - last_row["top"]
                new = gap > 20 or gap < 0
            else:
                new = last_row["w"][-1]["x1"] < 470  # previous page ended with a short line
            prev_txt = text_of(last_row["w"])
            if "B" in r["w"][0]["st"] and r["w"][0]["sz"] >= 12 and not all("B" in w["st"] for w in r["w"]) \
                    and (re.search(r"[.:!?)]$", prev_txt) or last_row["w"][-1]["x1"] < 430):
                new = True   # run-in label like "Benefit:" starts a paragraph
            if r["w"][0]["x0"] > 100 and r["w"][0]["x0"] < 115 and r["w"][0]["t"] in ("-", "•"):
                new = True
            if r["w"][0]["t"] in ("-", "•") or re.match(r"^-\S", r["w"][0]["t"]):
                new = True
        if new:
            para = {"t": "p", "segs": segs_of(r["w"])}
            cur["blocks"].append(para)
        else:
            s2 = segs_of(r["w"])
            last = para["segs"][-1]
            # de-hyphenate line-wrapped words, keep suspended hyphens ("Strength- and")
            if last[1].endswith("-") and not re.match(r"(and|or|nor|to|in|the|a|of|but)\b", s2[0][1].strip()):
                pass_join = ""
            else:
                pass_join = " "
            if s2[0][0] == last[0]:
                last[1] += pass_join + s2[0][1].lstrip()
                para["segs"].extend(s2[1:])
            else:
                s2[0][1] = pass_join + s2[0][1].lstrip()
                para["segs"].extend(s2)
        last_row = r

# tables: infer columns from data-row cells, match headers by overlap
def join_cell(x, y):
    if not x or not y:
        return (x + " " + y).strip()
    if x.endswith("-") and not re.match(r"(and|or|to)\b", y):
        return x + y
    return x + " " + y

def merge_wrapped(out):
    data = [r for r in out if not r["h"]]
    if len(data) < 4 or len(out[0]["c"]) < 2:
        return out
    first_ok = sum(1 for r in data if r["c"][0]) / len(data) >= 0.6
    num = re.compile(r"^[+\-\u2212]?\d")
    lastlen = [len(r["c"][-1]) for r in data if r["c"][-1]]
    prose_last = bool(lastlen) and sum(lastlen) / len(lastlen) >= 25
    full2 = sum(1 for r in data if all(r["c"])) / len(data)
    res = []
    for r in out:
        prev = res[-1] if res else None
        c = r["c"]
        cont = False
        if prev and not r["h"] and not prev["h"] and len(c) >= 2:
            if first_ok and not c[0] and any(c):
                cont = True
            elif prose_last and c[-1] and prev["c"][-1] and not re.match(r"[A-Z]", c[-1]) \
                    and re.search(r"\b(is|are|to|the|a|an|and|or|of|for|with|by|his|her|their|as|at|on|in|from|that|than|be)$", prev["c"][-1]):
                cont = True   # the whole row wrapped: last cell continues an unfinished sentence
            elif c[0] and c[-1] and not any(c[1:-1]) and re.match(r"[a-z]", c[-1]) \
                    and prev["c"][-1] and not re.search(r"[.!?)]$", prev["c"][-1]):
                cont = True   # both the name and the last cell wrapped onto this line
            elif prose_last and len(c) >= 3 and c[0] and not c[-1] and prev["c"][-1] and re.match(r"[A-Za-z(]", c[0]) \
                    and not any(num.match(x) for x in c if x) and sum(1 for x in c if x) < sum(1 for x in prev["c"] if x):
                cont = True
            elif len(c) == 2 and c[0] and not c[1] and all(prev["c"]) and full2 >= 0.85 \
                    and not num.match(c[0]) and " " not in c[0].strip() and not re.search(r"[):¹²³]$", prev["c"][0]):
                cont = True   # two-column table where only the name wrapped ("Academy / Student")
        if cont:
            prev["c"] = [join_cell(a, b) for a, b in zip(prev["c"], c)]
        else:
            res.append(r)
    return res

def build_table(rws):
    cellrows = []
    for ws in rws:
        cells = []
        for w in ws:
            sup = w["sz"] <= 7.5 and re.fullmatch(r"st|nd|rd|th", w["t"])
            if cells and (w["x0"] - cells[-1]["x1"] < 6 or sup):
                cells[-1]["ws"].append(w); cells[-1]["x1"] = max(cells[-1]["x1"], w["x1"])
            else:
                cells.append({"x0": w["x0"], "x1": w["x1"], "ws": [w]})
        head = all("B" in w["st"] for c in cells for w in c["ws"])
        cellrows.append((head, cells))
    # projection profile over words of multi-cell data rows: whitespace strips = column boundaries
    prof_rows = [cs for h, cs in cellrows if not h and len(cs) >= 2] or [cs for h, cs in cellrows if len(cs) >= 2] \
        or [cs for h, cs in cellrows]
    ivs = sorted((w["x0"], w["x1"]) for cs in prof_rows for c in cs for w in c["ws"]
                 if not (w["sz"] <= 7.5 and re.fullmatch(r"st|nd|rd|th", w["t"])))
    spans = []
    for x0, x1 in ivs:
        if spans and x0 <= spans[-1][1] + 2.5:
            spans[-1][1] = max(spans[-1][1], x1)
        else:
            spans.append([x0, x1])
    def occ(k):
        return {ri for ri, cs in enumerate(prof_rows) for c in cs for w in c["ws"]
                if w["x0"] < spans[k][1] and w["x1"] > spans[k][0]}
    k = 1
    while k < len(spans):
        if spans[k][0] - spans[k - 1][1] < 9 and occ(k) <= occ(k - 1) and len(occ(k)) < len(occ(k - 1)):
            spans[k - 1][1] = spans[k][1]; del spans[k]
        else:
            k += 1
    # aligned start edges: x where many rows begin a cell (catches columns that touch in the profile)
    from collections import Counter
    data = [cs for h, cs in cellrows if not h]
    ec = Counter(round(c["x0"]) // 3 for cs in data for c in cs)
    edges = []
    for k, n in sorted(ec.items()):
        n2 = n + ec.get(k - 1, 0) + ec.get(k + 1, 0)
        if n2 >= max(3, 0.3 * len(data)) and not any(abs(k - e) <= 2 for e in edges):
            edges.append(k)
    edges = [e * 3 for e in edges]
    heads = [cs for h, cs in cellrows if h]
    if len(data) >= 4 and len(spans) <= 2 and len(edges) > len(spans) and heads and len(heads[0]) == len(edges):
        bounds = edges[1:] + [10 ** 6]
        spans = [[e, b - 3] for e, b in zip(edges, bounds)]
        def col_of(c):
            return max([0] + [k for k, e in enumerate(edges) if c["x0"] >= e - 3])
    else:
      def col_of(c):
        ov = [max(0, min(c["x1"], s1) - max(c["x0"], s0)) for s0, s1 in spans]
        if max(ov) > 0:
            return ov.index(max(ov))
        mid = (c["x0"] + c["x1"]) / 2
        return min(range(len(spans)), key=lambda k: abs((spans[k][0] + spans[k][1]) / 2 - mid))
    out = []
    for head, cs in cellrows:
        row = [[] for _ in spans]
        for c in cs:
            for w in c["ws"]:
                if w["sz"] <= 7.5 and re.fullmatch(r"st|nd|rd|th", w["t"]) and any(row):
                    last = max(k for k in range(len(row)) if row[k])
                    row[last].append(w); continue
                row[col_of({"x0": w["x0"], "x1": w["x1"]})].append(w)
        row = [text_of(ws) for ws in row]
        filled = sum(1 for x in row if x)
        if not head and out and not out[-1]["h"] and not row[0] and filled <= max(1, len(row) // 3) and len(row) >= 3:
            out[-1]["c"] = [join_cell(x, y) for x, y in zip(out[-1]["c"], row)]   # wrapped cell text
            continue
        if head and out and out[-1]["h"] and len(out) == sum(1 for r in out if r["h"]):
            out[-1]["c"] = [(x + " " + y).strip() for x, y in zip(out[-1]["c"], row)]   # stacked header lines
        else:
            out.append({"h": head, "c": row})
    out = merge_wrapped(out)
    keep = [j for j in range(len(spans)) if any(r["c"][j] for r in out)]
    for r in out:
        r["c"] = [r["c"][j] for j in keep]
    return out

def is_prose_rows(rws):
    words = [w["t"] for ws in rws for w in ws]
    return words and sum(bool(re.search(r"[A-Za-z]{2,}", t)) for t in words) / len(words) > 0.7 \
        and len(words) / len(rws) >= 3

for pg in pages:
    for blk in pg["blocks"]:
        if blk["t"] == "table":
            raw = blk.pop("rows")
            blk["rows"] = build_table(raw)
            if blk["rows"] and max(len(r["c"]) for r in blk["rows"]) == 1 and is_prose_rows(raw):
                txt = " ".join(text_of(ws) for ws in raw)
                txt = re.sub(r"(\w)- (?!(?:and|or|nor|to|in|the|a|of|but)\b)(\w)", r"\1-\2", txt)
                blk.clear(); blk.update({"t": "aside", "text": txt})
        if blk["t"] == "p":
            blk["segs"] = [[s, re.sub(r"\s+", " ", t)] for s, t in blk["segs"]]

# a sentence interrupted by a table/sidebar (page break or float): rejoin it, move the table after
for pg in pages:
    bl = pg["blocks"]
    i = 0
    while i < len(bl) - 2:
        a = bl[i]
        if a["t"] == "p":
            j = i + 1
            while j < len(bl) and bl[j]["t"] in ("table", "aside", "caption", "note"):
                j += 1
            if j > i + 1 and j < len(bl) and bl[j]["t"] == "p":
                at = "".join(t for _, t in a["segs"]).strip()
                ct = "".join(t for _, t in bl[j]["segs"]).strip()
                if at and ct and not re.search(r"[.:!?)]$", at) and ct[0].islower():
                    a["segs"] = a["segs"] + [[st, (" " + t.lstrip()) if k == 0 else t]
                                             for k, (st, t) in enumerate(bl[j]["segs"])]
                    del bl[j]
                    continue
        i += 1

json.dump(pages, open(_SUPP["out"] if _SUPP else "/home/claude/work/pages.json", "w"), ensure_ascii=False)
c = collections.Counter(p["chapter"] for p in pages)
print(len(pages), "pages", dict(c))
