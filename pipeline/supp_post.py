"""Clean up the supplement pages (supp/pages_raw.json) -> supp/pages_supp.json.
Feats, occupations, classes and creatures go to the chapter they belong in; technique entries are removed
(they live in tech.json); stray sub-headings are folded back into their page; each book gets an overview page."""
import json, re, collections
W = "/home/claude/work"
P = json.load(open(f"{W}/supp/pages_raw.json"))
FULL = {"Portfolio of Prestige I": "Portfolio of Prestige — Volume I", "Portfolio of Prestige III": "Portfolio of Prestige — Volume III",
        "Portfolio of Prestige IV": "Portfolio of Prestige — Volume IV", "Way of the Master": "Way of the Master",
        "Sage's Handbook": "Sage's Handbook", "Playwright's Primer": "Playwright's Primer", "Relics Repository": "Relics Repository",
        "Conjurer's Codex": "Conjurer's Codex (Limited Edition)", "Conjurer's Codex: Demon Clown": "Conjurer's Codex: Demon Clown",
        "Creatures Compendium": "Creatures Compendium", "GM's Helper": "Gamemaster's Helper — Volume I"}
SOURCEBOOK_CH = 19
txt = lambda b: "".join(s[1] for s in b["segs"]) if b["t"] == "p" else b.get("text", "")
size = lambda p: sum(len(json.dumps(b)) for b in p["blocks"])
TECH = re.compile(r"^(Ninjutsu|Taijutsu|Genjutsu|Fuinjutsu|Chakra Control|Training|Senjutsu|Hachimon Tonkou|Doujutsu|Spirit)\s*(\(|\[|$)")

def first_ps(p, n=3):
    return [txt(b) for b in p["blocks"] if b["t"] == "p"][:n]

def tidy_title(t):
    t = re.sub(r"^SUBSECTION [IVX]+(?:[–-][A-Z])?:\s*", "", t)
    if t.isupper():
        small = {"and", "of", "the", "a", "an", "to", "in", "for", "on", "by"}
        t = " ".join(w.capitalize() if i == 0 or w.lower() not in small else w.lower() for i, w in enumerate(t.lower().split()))
    return {"Npc Classes": "NPC Classes", "Monsters by Cr": "Monsters by CR"}.get(t, t)

def fold(into, p, lvl=3):
    into["blocks"].append({"t": "h", "lvl": lvl, "text": p["title"]})
    into["blocks"].extend(p["blocks"])

out, techs_dropped = [], []
for p in P:
    p["title"] = tidy_title(p["title"])
    prev = out[-1] if out else None
    fp = first_ps(p)
    if fp and TECH.match(fp[0]) and p["chapter"] in (10, 16) and ("(" in p["title"] + "".join(fp[:1]) or any(s.startswith("Rank:") for s in fp[1:3])):
        techs_dropped.append(p["title"]); continue                      # technique entry -> tech.json
    if prev and prev["src"] == p["src"] and (p["title"] == "Combat" or re.match(r"Rank \d+ Techniques:?$", p["title"])):
        fold(prev, p); continue
    if prev and prev["src"] == p["src"] and p["title"] == prev["title"]:  # item set: description page + item page
        prev["blocks"].extend(p["blocks"]); continue
    out.append(p)

# split pages at headings: animal groups, iconic characters
def split(p, test):
    res, cur = [p], p
    for b in list(p["blocks"]):
        if b["t"] == "h" and test(b):
            cur = {**{k: v for k, v in p.items() if k != "blocks"}, "title": b["text"].rstrip(":"), "level": "h2", "blocks": []}
            res.append(cur); continue
        if cur is not p:
            cur["blocks"].append(b)
    p["blocks"] = p["blocks"][:next((k for k, b in enumerate(p["blocks"]) if b["t"] == "h" and test(b)), len(p["blocks"]))]
    return res
o2 = []
for p in out:
    if p["src"] == "Creatures Compendium" and p["title"] == "Animals and Vermins":
        o2 += split(p, lambda b: b["lvl"] == 3 and "(CR" not in b["text"] and b["text"] not in ("Combat",) and not b["text"].startswith("Skills"))
    elif p["title"] == "Iconic Characters":
        o2 += split(p, lambda b: b["lvl"] == 2)
    else:
        o2.append(p)
out = o2

# hand fixes ---------------------------------------------------------------------------------------------------
def group(src, new_title, first, last, chapter=None, keep_first_title=True):
    """Fold the pages from `first` to `last` (titles, same book) into one page called new_title."""
    i = next(k for k, p in enumerate(out) if p["src"] == src and p["title"] == first)
    j = next(k for k, p in enumerate(out) if k >= i and p["src"] == src and p["title"] == last)
    host = {**{k: v for k, v in out[i].items() if k not in ("blocks", "kind")}, "title": new_title, "level": "h1", "blocks": []}
    if chapter: host["chapter"] = chapter
    for p in out[i:j + 1]:
        if p is out[i] and p["title"] == new_title: host["blocks"].extend(p["blocks"])
        else: fold(host, p, 2)
    out[i:j + 1] = [host]
group("Portfolio of Prestige III", "Tinkerer's Secrets: Gadgets", "Name", "Ultimate Gadgets")
group("Creatures Compendium", "New Uses for Skills (Creatures Compendium)", "Knowledge", "Languages and Language Groups")
group("GM's Helper", "Collaboration Techniques", "Collaboration Techniques", "Collaboration: Summoning")
group("GM's Helper", "Quick-Time Events", "Quick-Time Events", "Example Scripted Quick-Time Event")
_idx = [p for p in out if p["src"] == "GM's Helper" and p["title"] == "Techniques Index"]
if len(_idx) == 2: _idx[0]["title"], _idx[1]["title"] = "New Techniques Index (GM's Helper)", "Variant Techniques Index (GM's Helper)"
for p in out:
    if p["title"] == "Altenative Shinobi Drugs": p["title"] = "Alternative Shinobi Drugs"
for p in out:
    if p["src"] == "Portfolio of Prestige III" and p["title"].startswith("Golem"): p["chapter"] = 13
    if p["src"] == "Sage's Handbook" and p["title"] == "Basics": p["title"] = "Senjutsu (Sage Arts)"
# feats printed inside an intro page ("Summon Feats" in the Sage's Handbook): give each its own page
o3 = []
for p in out:
    hs = [k for k, b in enumerate(p["blocks"]) if b["t"] == "h" and re.search(r"\[[^\]]+\]$", b["text"])
          and k + 1 < len(p["blocks"]) and txt(p["blocks"][k + 1]).startswith("Prerequisite")]
    if not hs:
        o3.append(p); continue
    o3.append({**p, "blocks": p["blocks"][:hs[0]]})
    for a, b in zip(hs, hs[1:] + [len(p["blocks"])]):
        o3.append({**{k: v for k, v in p.items() if k != "blocks"}, "title": p["blocks"][a]["text"], "level": "h2", "blocks": p["blocks"][a + 1:b]})
out = o3

# chapter by content
for p in out:
    fp = first_ps(p)
    if re.search(r"\[[^\]]*Summon[^\]]*\]$", p["title"]) or fp and fp[0].startswith("Prerequisite") and any(s.startswith("Benefit") for s in fp[1:]) or \
            (len(fp) > 1 and fp[1].startswith("Prerequisite") and "Benefit" in " ".join(fp[2:3])):
        p["chapter"] = 13 if re.search(r"\[[^\]]*Summon", p["title"]) else (15 if "[Epic" in p["title"] else 6)
        p["kind"] = "feat"
    elif any(re.match(r"Prerequisite: Age \d", s) for s in fp):
        p["chapter"] = 4; p["kind"] = "occupation"
    elif any(b["t"] == "h" and b["text"].rstrip(":") == "Requirements" for b in p["blocks"][:4]):
        p["chapter"] = 9; p["kind"] = "class"

# summon stat tables: rebuilt from the PDF's layout text by caption (summon_tables.py)
import sys; sys.path.insert(0, W); import summon_tables
ST = {s: summon_tables.tables(f"/home/claude/src/supp/{fn}.pdf") for s, fn in
      [("Conjurer's Codex", "Conjurers_Codex_Limited_Edition"), ("Conjurer's Codex: Demon Clown", "Conjurers_Codex_-_Demon_Clown"),
       ("Portfolio of Prestige III", "Portfolio_of_Prestige_Volume_III")]}
n_sum = 0
for p in out:
    T = ST.get(p["src"], {})
    for k, b in enumerate(p["blocks"]):
        if b["t"] == "caption" and b["text"].strip() in T:
            nxt = next((m for m in range(k + 1, min(k + 3, len(p["blocks"]))) if p["blocks"][m]["t"] == "table"), None)
            if nxt is None: print("no table after", b["text"]); continue
            p["blocks"][nxt] = {"t": "table", "rows": [dict(r, c=list(r["c"])) for r in T[b["text"].strip()]]}
            n_sum += 1
print("summon tables rebuilt:", n_sum, "of", sum(len(v) - ("_failed" in v) for v in ST.values()))
# values split across two columns by the PDF layout ("30" | "ft., climb 30 ft.", "17," | "touch 10, ..."): same pass as fixups.py §7
import sys; sys.path.insert(0, W); import colrepair
nrep = 0
for p in out:
    for b in p["blocks"]:
        if b["t"] == "table":
            b["rows"], log = colrepair.repair(b["rows"])
            nrep += bool(log)
print("colrepair:", nrep, "tables")
for p in out:   # "Bonus" | "Feat" header printed on two baselines: one column
    for b in p["blocks"]:
        if b["t"] == "table" and b["rows"] and all(isinstance(c, str) for r in b["rows"] for c in r["c"]):
            h = b["rows"][0]["c"]
            for j in range(len(h) - 1):
                if h[j] == "Bonus" and h[j + 1] == "Feat" and all(len(r["c"]) == len(h) for r in b["rows"]):
                    for r in b["rows"]:
                        r["c"][j:j + 2] = [(r["c"][j] + " " + r["c"][j + 1]).strip() if r["c"][j + 1] != "—" or not r["c"][j] else r["c"][j]]
                    break

# seal tier lines ("Minor (Lv 3) +1 DC 13   Greater (Lv 12) +3 DC 32") came out as headerless table fragments:
# rebuild each from the book's own lines, matched in reading order (as fixups.py §8 does for the core book)
FILES = {"Portfolio of Prestige I": "Portfolio_of_Prestige_Volume_I", "Portfolio of Prestige III": "Portfolio_of_Prestige_Volume_III",
         "Portfolio of Prestige IV": "Portfolio_of_Prestige_Volume_IV", "Way of the Master": "Way_of_the_Master", "Sage's Handbook": "Sages_Handbook",
         "Playwright's Primer": "Playwrights_Primer", "Relics Repository": "Relics_Repository", "Conjurer's Codex": "Conjurers_Codex_Limited_Edition",
         "Conjurer's Codex: Demon Clown": "Conjurers_Codex_-_Demon_Clown", "Creatures Compendium": "Creatures_Compendium", "GM's Helper": "GMs_Helper"}
TIER = r"(?:Minor|Lesser|Least|Superior|Greater|Epic|Advanced|Legendary)"
_tier = re.compile(TIER + r" \(Lv \d+\)")
runs_by, used_by, n_seal = {}, collections.Counter(), 0
for src, fn in FILES.items():
    runs, prev = [], None
    for idx, l in enumerate(open(f"{W}/ex/supp/{fn}.jsonl")):
        t = " ".join(w["t"] for w in json.loads(l)["w"]).replace("G reater", "Greater")
        if _tier.match(t):
            if prev == idx - 1: runs[-1].append(t)
            else: runs.append([t])
            prev = idx
    runs_by[src] = runs
for p in out:
    for k, x in enumerate(p["blocks"]):
        if x["t"] != "table" or not x["rows"] or not all(isinstance(c, str) for r in x["rows"] for c in r["c"]): continue
        for r in x["rows"]: r["c"] = [c.replace("G reater", "Greater") for c in r["c"]]
        if not _tier.fullmatch(x["rows"][0]["c"][0]): continue
        firsts = [r["c"][0] for r in x["rows"]]
        runs = runs_by[p["src"]]
        j = next((j for j in range(used_by[p["src"]], len(runs)) if all(any(ln.startswith(f) for ln in runs[j]) for f in firsts if f)), None)
        if j is None: print("seal line not found:", p["title"], firsts); continue
        used_by[p["src"]] = j + 1
        items = re.findall(r"(" + TIER + r" \(Lv (\d+)\)\s+(?:[+\-]\d+ )?DC \d+)", " ".join(runs[j]))
        p["blocks"][k] = {"t": "p", "segs": [["", " · ".join(m[0] for m in sorted(items, key=lambda m: int(m[1])))]]}
        n_seal += 1
print("seal tier lines rebuilt:", n_seal)
# GM's Helper table repairs
def _gm_tables(title):
    p = next((p for p in out if p["src"] == "GM's Helper" and p["title"] == title), None)
    return [b for b in p["blocks"] if b["t"] == "table"] if p else []
for b in _gm_tables("Alternative Shinobi Drugs"):
    r = b["rows"]
    if len(r[0]["c"]) == 4 and r[0]["c"][0] == "D%":   # two d% tables printed side by side
        b["rows"] = [{"h": True, "c": ["D%", "Drawback¹"]}] + [{"h": False, "c": x["c"][:2]} for x in r[1:]] + [{"h": False, "c": x["c"][2:]} for x in r[1:]]
    else:                                              # a group name wrapped onto two cells
        for x in r:
            if x["c"][1] == "Drug" and not any(x["c"][2:]): x["c"][:2] = [x["c"][0] + " Drug", ""]
for b in _gm_tables("Reality Manipulation"):           # rows that wrap onto the next line
    rows = []
    for x in b["rows"]:
        c = x["c"]
        if rows and not x["h"] and c[0][:1].islower() and not any(c[1:]):
            rows[-1]["c"][0] += " " + c[0]
        else: rows.append(x)
    b["rows"] = rows
    for x in rows: x["c"] = [s.replace("mintues", "minutes") for s in x["c"]]

# Wild Technician surge table: two d20 tables printed side by side (wild_surge.py)
import wild_surge
wt = next(p for p in out if p["title"] == "Wild Technician")
i = next(k for k, b in enumerate(wt["blocks"]) if b["t"] == "table" and b["rows"][0]["c"][:2] == ["1D20", "Wild Surge"])
j = next(k for k in range(i, len(wt["blocks"])) if wt["blocks"][k]["t"] == "note")
rows, note = wild_surge.table()
wt["blocks"][i:j + 1] = [{"t": "caption", "text": "WILD SURGE (ROLL 1D20)"}, {"t": "table", "rows": rows}, {"t": "note", "text": note}]
# hand-fixed tables (checked against pdftotext -layout of the book pages)
def tbl_where(title, pred):
    p = next(p for p in out if p["title"] == title)
    return next(b for b in p["blocks"] if b["t"] == "table" and pred(b["rows"]))
R = lambda *c, h=False: {"h": h, "c": list(c)}
# Units (Creatures Compendium p. 102): header words interleaved, "10 | HD", "10 | attacks" split
u = tbl_where("Units", lambda rs: rs[0]["c"][:2] == ["Size", ""])
u["rows"] = [R("Size", "Hit Dice", "Number of Attacks", "Space/ Reach", "Grapple Bonus", "Base Attack Bonus (A)", "Base Attack Bonus (B)",
               "Base Attack Bonus (C)", "Good Saves", "Poor Saves", "CR", h=True),
             R("Gargantuan", "10 HD", "10 attacks", "20 ft./5 ft.", "+12", "+7", "+10", "+5", "+7", "+3", "+4"),
             R("Colossal", "20 HD", "15 attacks", "30 ft./5 ft.", "+16", "+15", "+20", "+10", "+12", "+6", "+8")]
# New Armor (Creatures Compendium p. 116): "30 | ft." and "10 | lb." split, armor groups as section rows
na = tbl_where("New Armor", lambda rs: rs[0]["c"][0].startswith("Armor"))
rows = [R("Armor", "Type", "Armor Bonus", "Nonproficient Bonus", "Max Dex Bonus", "Armor Penalty", "Speed (30 ft.)", "Weight",
          "Purchase DC (Restriction)", h=True), R("Light armor", *[""] * 8)]
for r in na["rows"][1:]:
    c = r["c"]
    if c[0] and not any(c[1:]):
        rows.append(R(c[0], *[""] * 8)); continue
    assert len(c) == 11, c
    rows.append(R(c[0], c[1], c[2], c[3], c[4], c[5], (c[6] + " " + c[7]).strip(), (c[8] + " " + c[9]).strip(), c[10]))
na["rows"] = rows
# Light Tank Puppet (Playwright's Primer p. 28): vehicle and cannon stat lines
pc = next(p for p in out if p["title"] == "Puppet Cores")
for b in pc["blocks"]:
    if b["t"] == "table" and b["rows"][0]["c"][:3] == ["", "", "Crew"]:
        b["rows"] = [R("Vehicle", "Crew", "Pass", "Cargo", "Init", "Maneuver", "Top Speed", "Defense", "Hardness", "Hit Points", "Size", h=True),
                     R("Light Tank Puppet", "2", "0", "500 lb.", "-3", "-3", "90 (9)", "8", "15", "55", "Huge")]
    elif b["t"] == "table" and b["rows"][0]["c"][:3] == ["", "", "Damage"]:
        c = b["rows"][1]["c"]
        b["rows"] = [R("Weapon", "Damage", "Critical", "Type", "Range Increment", "Rate of Fire", "Magazine", "Size", h=True),
                     R("Light Tank Cannon", *c[2:])]
# class tables printed without a header row (Exalted One, Sage): add the standard one
HDR = ["Level", "Base Attack Bonus", "Fort Save", "Ref Save", "Will Save", "Special", "Defense Bonus", "Reputation Bonus"]
for p in out:
    for b in p["blocks"]:
        if b["t"] == "table" and b["rows"] and b["rows"][0]["c"] and b["rows"][0]["c"][0] == "1st" and len(b["rows"][0]["c"]) == 8:
            b["rows"].insert(0, {"h": True, "c": list(HDR)}); p.setdefault("fixed", []).append("class header")
# section pages: small ones go to the book overview, larger ones become ordinary pages
books = collections.OrderedDict()
final = []
for p in out:
    bk = books.setdefault(p["src"], {"chapter": SOURCEBOOK_CH, "title": FULL[p["src"]], "level": "h1", "blocks": [], "page": p["page"],
                                     "src": p["src"], "kind": "book"})
    small = size(p) < 700 or (p["level"] in ("chapter", "h1") and size(p) < 1200 and not p.get("kind"))
    if p["level"] == "chapter" or (small and p["level"] == "h1"):
        bk["blocks"].append({"t": "h", "lvl": 2, "text": p["title"]})
        if small:
            bk["blocks"].extend(b for b in p["blocks"] if b["t"] != "h")
            continue
    if p["level"] == "chapter":
        p["level"] = "h1"
    final.append(p)
    bk["blocks"].append({"t": "p", "segs": [["", "• "], ["", p["title"]]], "toc": p["title"]})

# titles: disambiguate against the core book and each other
core = {q["title"] for q in json.load(open(f"{W}/pages.json"))}
cnt = collections.Counter(p["title"] for p in final)
for p in final:
    if p["title"] in core or cnt[p["title"]] > 1:
        old = p["title"]; p["title"] = f"{old} ({p['src']})"
        for bk in books.values():
            for b in bk["blocks"]:
                if b.get("toc") == old and bk["src"] == p["src"]:
                    b["toc"] = p["title"]; b["segs"][1][1] = p["title"]
TFILE = {"Portfolio of Prestige I": "Portfolio_of_Prestige_Volume_I", "Portfolio of Prestige III": "Portfolio_of_Prestige_Volume_III",
         "Portfolio of Prestige IV": "Portfolio_of_Prestige_Volume_IV", "Way of the Master": "Way_of_the_Master", "Sage's Handbook": "Sages_Handbook",
         "Playwright's Primer": "Playwrights_Primer", "Relics Repository": "Relics_Repository", "Conjurer's Codex": "Conjurers_Codex_Limited_Edition", "GM's Helper": "GMs_Helper"}
for src, bk in books.items():
    if src in TFILE:
        ts = json.load(open(f"{W}/supp/tech_{TFILE[src]}.json"))
        if ts:
            bk["blocks"].append({"t": "h", "lvl": 2, "text": "Techniques in this book"})
            bk["blocks"] += [{"t": "p", "segs": [["", "• "], ["", t["romaji"]]]} for t in sorted(ts, key=lambda t: (t.get("rank") or 0, t["romaji"]))]
res = list(books.values()) + final
json.dump(res, open(f"{W}/supp/pages_supp.json", "w"), ensure_ascii=False)
print(len(res), "pages;", len(techs_dropped), "technique entries removed")
print(collections.Counter(p["chapter"] for p in res))
