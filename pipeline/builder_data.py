"""Data for the character builder (site/builder.json): class level tables, class skills, the skill list, feats,
occupations and races, each with a link to its wiki entry. Runs after export_site.py (reads site/pages.json)."""
import json, re, sys
sys.path.insert(0, "/home/claude/work")
import d20m_content2 as C2

P = json.load(open("/home/claude/site/pages.json"))
T = lambda b: "".join(s[1] for s in b.get("segs", []))
cell = lambda c: "".join(x[1] for x in c) if isinstance(c, list) else (c or "")
def num(s):
    """First signed number in a cell: "+7/+2" (iterative attacks) -> 7, "–1" -> -1."""
    m = re.search(r"-?\d+", s.replace("–", "-").replace("−", "-"))
    return int(m.group()) if m else 0

# ---- skills (d20 Modern skills + Naruto d20's shinobi skills)
ARMOR = {"Balance", "Climb", "Escape Artist", "Hide", "Jump", "Move Silently", "Swim", "Tumble"}
SUBS = {"Craft", "Knowledge", "Perform", "Profession", "Read/Write Language", "Speak Language"}
skills = [(n, a, bool(tr)) for n, a, tr, *_ in C2.SKILLS] + [("Chakra Control", "Wis", True), ("Fuinjutsu", "Int", True),
          ("Genjutsu", "Cha", True), ("Ninjutsu", "Int", True), ("Taijutsu", "Str", True), ("Sign Language", "None", False)]
href = {}
for p in P:
    for b in p["b"]:
        if b["t"] == "h" and b.get("skill") and b.get("id"):
            href.setdefault(b["skill"], "#" + b["id"])
    nm = re.sub(r"\s*\((Str|Dex|Con|Int|Wis|Cha|None)\)|\s*\[New Use\]", "", p["t"]).strip()
    if p["c"] == 5 and nm in {s[0] for s in skills}:
        href[nm] = "#" + p["id"]
SK = [{"n": n, "ab": a, "tr": tr, "arm": n in ARMOR, "sub": n in SUBS, "h": href.get(n, "#chapter-skills")} for n, a, tr in sorted(skills)]
missing = [s["n"] for s in SK if s["h"] == "#chapter-skills"]

# ---- classes: the six basic classes are complete; other classes are listed by name (stats typed in by the player)
skill_names = sorted((s["n"] for s in SK), key=len, reverse=True)
classes = []
for p in P:
    tbls = [b for b in p["b"] if b["t"] == "table" and b["rows"] and cell(b["rows"][0]["c"][0]).strip() == "Level"
            and any("Attack" in cell(c) for c in b["rows"][0]["c"])]
    if p["c"] not in (3, 9, 11) or not tbls:
        continue
    c = {"id": p["id"], "n": p["t"]}
    hdr = [cell(x).lower() for x in tbls[0]["rows"][0]["c"]]
    col = lambda *ks: next((i for i, h in enumerate(hdr) if all(k in h for k in ks)), None)
    ix = [col("attack"), col("fort"), col("ref"), col("will"), col("defense"), col("reputation"), col("special")]
    rows = [[cell(x) for x in r["c"]] for r in tbls[0]["rows"][1:] if not r.get("h")]
    rows = [r for r in rows if re.match(r"\d+(st|nd|rd|th)", r[0].strip())]
    ok = None not in ix[:4] and rows and len(rows) in (3, 5, 7, 10) and all(len(r) == len(hdr) for r in rows)
    if ok:
        c["t"] = [[num(r[ix[0]]), num(r[ix[1]]), num(r[ix[2]]), num(r[ix[3]]), num(r[ix[4]]) if ix[4] is not None else 0,
                   num(r[ix[5]]) if ix[5] is not None else 0, r[ix[6]] if ix[6] is not None else ""] for r in rows]
    for b in p["b"]:
        t = T(b)
        m = re.search(r"gains? 1d(\d+) hit points per level", t)
        if m and "hd" not in c: c["hd"] = int(m.group(1))
        m = re.match(r"Skill Points at Each Level:?\s*(\d+) \+ Int", t)
        if m and "sp" not in c: c["sp"] = int(m.group(1))
        if "cs" not in c and ("class skills" in t and "key ability" in t or t.startswith(f"The {p['t']}'s class skills")):
            c["cs"] = sorted({n for n in skill_names if re.search(re.escape(n) + r"\b", t)})
            if not c["cs"]: c["cs_next"] = True                      # the list is in the next paragraph
        elif c.pop("cs_next", False):
            c["cs"] = sorted({n for n in skill_names if re.search(re.escape(n) + r"\b", t)})
    if p["c"] == 3:
        assert len(c.get("t", [])) == 10 and all(k in c for k in ("hd", "sp", "cs")), (p["t"], c.keys())
    if not all(k in c for k in ("t", "hd", "sp", "cs")):
        print("  incomplete class data:", p["t"], [k for k in ("t", "hd", "sp", "cs") if k not in c])
        c = {"id": p["id"], "n": p["t"]}
    classes.append(c)

def heads(pid, lvl=2):
    p = next(p for p in P if p["id"] == pid)
    return [{"n": b["text"], "h": "#" + b["id"]} for b in p["b"] if b["t"] == "h" and b.get("lvl") == lvl and b.get("id")]

occupations = heads("chapter-starting-occupations") + heads("shinobi-clans-and-occupations")
# Aburame's occupation sits under its own "Aburame Clan" heading, with the entry on a "(Occupation)" sub-heading
_ab = next(b for b in next(p for p in P if p["id"] == "shinobi-clans-and-occupations")["b"] if b.get("id") == "shinobi-clans-and-occupations--aburame-clan-occupation")
occupations = [o for o in occupations if o["n"] != "Aburame Clan"]
occupations.insert([o["n"] for o in occupations].index("Dattoumaru Clan"), {"n": "Aburame Clan", "h": "#" + _ab["id"]})
races = [r for r in heads("chapter-nonhuman-heroes") if r["n"] != "Age"]
feats = {}
for p in P:
    if p["c"] == 6 and p["lv"] != "chapter":
        feats.setdefault(re.sub(r"\s*\[.*?\]", "", p["t"]).strip(), "#" + p["id"])
    for b in p["b"]:
        if b.get("feat") and b.get("id"):
            feats.setdefault(b["feat"], "#" + b["id"])
FT = [{"n": n, "h": h} for n, h in sorted(feats.items())]

# ---- descriptions for the pickers: summary, prerequisites, category, source
TX = lambda b: b.get("text") or "".join(x[1] for x in b.get("segs", []))
BYID = {p["id"]: p for p in P}
def section(h):
    """(title, blocks, page) for a '#page' or '#page--anchor' link."""
    h = h.lstrip("#")
    if h in BYID: p = BYID[h]; return p["t"], p["b"], p
    for p in P:
        for i, b in enumerate(p["b"]):
            if b.get("id") == h:
                out = []
                for b2 in p["b"][i + 1:]:
                    if b2["t"] == "h" and b2.get("lvl", 9) <= b.get("lvl", 9): break
                    out.append(b2)
                return b.get("text", ""), out, p
    return "", [], None
def short(t, n=170):
    t = re.sub(r"\s+", " ", t).strip()
    m = re.match(r"^(.{30,%d}?[.!?])(\s|$)" % n, t)
    if m: return m.group(1)
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"
# the core book's feat summary table
FTAB = {}
fp = next(p for p in P if p["t"] == "Feats" and p["c"] == 6)
cat = "General"
for b in fp["b"]:
    if b["t"] != "table": continue
    for r in b["rows"]:
        c = ["".join(x[1] for x in cc).strip() for cc in r["c"]]
        if c[1:] == ["Prerequisite", "Benefits"]: cat = c[0].replace(" Feats", ""); continue
        if len(c) >= 3 and c[0]: FTAB[c[0].lower()] = {"pre": c[1], "sum": c[2], "tcat": cat}
THEMES = [
    ("Epic", r"\[epic\]"),
    ("Bloodline", r"bloodline|byakugan|sharingan|rinnegan|\bclan\b|kekkei|hijutsu"),
    ("Meta-chakra", r"meta-chakra"),
    ("Item creation", r"item creation|\bcraft\b|mastercraft|crafting"),
    ("Proficiency", r"proficiency"),
    ("Puppets", r"puppet"),
    ("Summoning & animals", r"summon|blood pact|familiar|animal|moujuu|companion"),
    ("Chakra & techniques", r"chakra|technique|jutsu|\bseal|genjutsu|ninjutsu|taijutsu|fuinjutsu|learn check|genin|chuunin|jounin|hand seal"),
    ("Combat", r"attack|damage|defense|weapon|martial|critical|initiative|grapple|opportunity|charge|armor|dodge|shield|sneak|fight|melee|ranged|unarmed|trip|disarm|feint"),
    ("Skills", r"\bchecks?\b|\bskill"),
    ("Toughness & saves", r"hit points|saving throw|\bsaves?\b|fortitude|reflex|will save|toughness|massive damage"),
]
for ft in FT:
    t, bl, p = section(ft["h"])
    paras = [TX(b) for b in bl if b["t"] in ("p", "note")]
    tab = FTAB.get(ft["n"].lower(), {})
    pre = tab.get("pre", "")
    if not pre:
        for x in paras:
            m = re.match(r"^Prerequisites?:\s*(.*)", x)
            if m: pre = m.group(1).strip().rstrip("."); break
    s = tab.get("sum", "")
    if not s:
        ben = next((x for x in paras if x.startswith("Benefit")), "")
        s = short(re.sub(r"^Benefits?:\s*", "", ben)) if ben else short(next((x for x in paras if not re.match(r"^(Prerequisites?|Normal|Special):", x)), ""))
    tags = re.findall(r"\[([^\]]+)\]", t + " " + (p["t"] if p else ""))
    blob = " ".join([ft["n"], t, s, pre, tab.get("tcat", ""), " ".join(tags)]).lower()
    th = [n for n, rx in THEMES if re.search(rx, blob)]
    if tab.get("tcat") in ("Item Creation", "Meta-Chakra"):
        th = [{"Item Creation": "Item creation", "Meta-Chakra": "Meta-chakra"}[tab["tcat"]]] + [x for x in th if x not in ("Item creation", "Meta-chakra")]
    ft.update({"s": s, "pre": "" if pre in ("—", "-", "None", "none") else pre, "th": th[:3] or ["Other"],
               "src": (p.get("src") if p else None) or "Core rulebook"})
    if tags: ft["tag"] = sorted(set(tags))
# occupations and races: a summary and the key facts
for o in occupations:
    if o.get("s"): continue
    t, bl, p = section(o["h"]); paras = [TX(b) for b in bl if b["t"] == "p"]
    o["s"] = short(next((x for x in paras if not re.match(r"^[A-Z][\w ()/']{1,40}:", x)), "").lstrip(": "), 200)
    for x in paras:
        m = re.match(r"^(Prerequisites?|Skills|Bonus Feats?|Reputation Bonus|Wealth Bonus Increase|Allegiance|Special)\s*:\s*(.*)", x)
        if m: o.setdefault("f", []).append([m.group(1), short(m.group(2), 220)])
    o["src"] = (p.get("src") if p else None) or "Core rulebook"
# ---- class talents (basic classes) and class abilities by level (all classes)
def split_top(t):
    out, d, cur = [], 0, ""
    for ch in t:
        if ch == "(": d += 1
        if ch == ")": d -= 1
        if ch == "," and d == 0: out.append(cur); cur = ""
        else: cur += ch
    return out + [cur]
def fnorm(x):
    x = re.sub(r"\s*\((Ex|Su|Sp)\)", "", x)
    x = re.sub(r"\s*([+−–-]\d.*|\d+/(day|encounter).*|\d+d\d+.*|\b\d+$|\bX$)", "", x.strip())
    return x.strip().lower()
for c in classes:
    p = BYID.get(c["id"])
    if not p or "t" not in c: continue
    bl = p["b"]
    # anchors on the class page for its abilities
    anchors = {}
    for i, b in enumerate(bl):
        if not b.get("id"): continue
        if b["t"] == "h":
            nxt = next((TX(x) for x in bl[i + 1:i + 3] if x["t"] == "p"), "")
            anchors.setdefault(fnorm(b["text"]), ["#" + b["id"], short(nxt, 200)])
        elif b["t"] == "p":
            m = re.match(r"^([A-Z][\w' /()–-]{2,50}?):\s*(.*)", TX(b))
            if m and not m.group(1).startswith("Prerequisite"): anchors.setdefault(fnorm(m.group(1)), ["#" + b["id"], short(m.group(2), 200)])
    feats_by_lv = []
    for lv, row in enumerate(c["t"], 1):
        for f in [x.strip() for x in split_top(str(row[6] or "")) if x.strip() and x.strip() not in ("—", "-")]:
            if re.match(r"^(talent|bonus feat)$", f, re.I): continue
            k = fnorm(f); k2 = re.sub(r"\s*\(.*\)$", "", k).strip()
            a2 = anchors.get(k) or anchors.get(k2) or anchors.get(k2 + "s") or anchors.get(k2.rstrip("s")) \
                 or next((v for kk, v in anchors.items() if len(k2) > 5 and (kk.startswith(k2) or k2.startswith(kk) and len(kk) > 5)), None)
            feats_by_lv.append([lv, f] + (a2 or []))
    if feats_by_lv: c["ab"] = feats_by_lv
    # talent trees
    start = next((i for i, b in enumerate(bl) if b.get("id") == c["id"] + "--talents"), None)
    if start is None: continue
    tal, tree = [], None
    for b in bl[start + 1:]:
        t = TX(b)
        if b["t"] == "h":
            if "Talent Tree" in b["text"]: tree = b["text"].replace(" Talent Tree", ""); continue
            break
        if b["t"] != "p" or not tree: continue
        m = re.match(r"^(Prerequisites?):\s*(.*)", t)
        if m and tal: tal[-1]["pre"] = m.group(2).strip().rstrip("."); continue
        m = re.match(r"^([A-Z][\w' /–-]{2,40}?):\s*(.*)", t)
        if m and m.group(1) != "Optional Rule" and b.get("id"):
            body = m.group(2); pre = ""
            mi = re.search(r"\s*Prerequisites?:\s*(.*)$", body)
            if mi: pre = mi.group(1).strip().rstrip("."); body = body[:mi.start()]
            sm = short(body, 240)
            if re.search(r"following|listed below", sm):   # e.g. Savant: "Select one of the skills listed in the following paragraph." -> use the sentences that say what it does
                rest = re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", body).strip())[1:]
                sm = ""
                for x in rest:
                    if len(sm) + len(x) > 240: break
                    sm = (sm + " " + x).strip()
                sm = sm or short(body, 240)
            tal.append({"n": m.group(1), "tr": tree, "s": sm, "pre": pre, "h": "#" + b["id"]})
            if re.search(r"(multiple times|more than once|several times)(?! (per|a|each|in) )", body, re.I): tal[-1]["rep"] = 1   # the book lets you take it again
        elif tal and tal[-1]["tr"] == tree and not m:
            if re.search(r"(multiple times|more than once|several times)(?! (per|a|each|in) )", t, re.I): tal[-1]["rep"] = 1
    if tal: c["tal"] = tal

# ---- occupations: what the builder applies (class-skill choices, bonus feat, wealth and reputation)
SKN = sorted(skill_names, key=len, reverse=True)
def split_top(t):
    out, d, cur = [], 0, ""
    for ch in t:
        if ch == "(": d += 1
        if ch == ")": d -= 1
        if ch == "," and d == 0: out.append(cur); cur = ""
        else: cur += ch
    return out + [cur]
def skill_list(t):
    res = []
    for x in split_top(t):
        x = re.sub(r"^\s*(and|or)\s+|\.$", "", x.strip()).strip().rstrip(".")
        if x not in skill_names and not x.startswith(("Craft", "Knowledge")) and " and " in x and "(" not in x:
            res += [y.strip() for y in x.split(" and ")]; continue
        m = re.match(r"^(.+?)\s*\((.+)\)$", x)
        if m:
            for sub in re.split(r",\s*|\s+or\s+", m.group(2)):
                sub = re.sub(r"^(or|and)\s+", "", sub.strip())
                if sub: res.append(f"{m.group(1)} ({sub})")
        elif x: res.append(x)
    return res
NUMW = {"one": 1, "two": 2, "three": 3, "four": 4, "1": 1, "2": 2, "3": 3, "4": 4}
def occ_parse(o, paras):
    for x in paras:
        m = re.match(r"^([A-Z][\w -]{1,40}):\s*(.*)", x)
        if not m: continue
        k, v = m.group(1), m.group(2).strip()
        if k == "Prerequisite": 
            a = re.search(r"Age (\d+)", v); o["age"] = int(a.group(1)) if a else None
        elif k == "Skills":
            n = re.search(r"Select any (\w+) skills?", v); lst = v.split(":", 1)[1] if ":" in v else ""
            o["nsk"] = NUMW.get(n.group(1).lower(), 2) if n else 2; o["sk"] = skill_list(lst)
        elif k in ("Feat", "Bonus Feat"):
            m2 = re.search(r"gains the (.+?) feat", v)
            if m2: o["feats"] = [m2.group(1)]
            else:
                lst = v.split(":", 1)[1] if ":" in v else v
                o["feats"] = [re.sub(r"^\s*(and|or)\s+", "", f).strip().rstrip(".") for f in split_top(re.sub(r",?\s+(?:and|or)\s+(?=[^,]*$)", ", ", lst)) if f.strip()]
            o["free"] = True
        elif k == "Pre-Selected Feat":
            o["feats"] = re.findall(r"(\w+ Adept)", v); o["free"] = False; o.setdefault("x", []).append([k, v])
        elif k == "Pre-Selected Skills":
            o["psk"] = [[a.strip(), int(b)] for a, b in re.findall(r"(?:and )?([A-Z][\w ()]+?) (\d+) ranks", v)]; o.setdefault("x", []).append([k, v])
        elif k.startswith("Wealth Bonus"):
            o["w"] = int(re.search(r"[+-]?\d+", v).group())
        elif k.startswith("Reputation Bonus"):
            o["rep"] = int(re.search(r"[+-]?\d+", v).group())
        else:
            o.setdefault("x", []).append([k, v])
FTN = {f["n"].lower(): f["n"] for f in FT}
def featname(n):
    n = re.sub(r"^either\s+", "", n.strip())
    base, par = re.match(r"^(.*?)(\s*\(.*\))?$", n).groups()
    for v in (base, base.replace("Weapon ", "Weapons "), base.replace("Weapons ", "Weapon ")):
        if v.lower() in FTN: return FTN[v.lower()] + (par or "")
    return n
# the Samurai occupation sits inside Ninja Technician's section in the book
occupations.insert([o["n"] for o in occupations].index("Ninja Technician") + 1, {"n": "Samurai", "h": "#chapter-starting-occupations--samurai"})
for o in occupations:
    o.pop("f", None)
    if o["n"] == "Samurai":
        fp = next(p for p in P if p["id"] == "chapter-starting-occupations")
        i = next(i for i, b in enumerate(fp["b"]) if b.get("id") == "chapter-starting-occupations--samurai")
        bl = []
        for b in fp["b"][i:]:
            if b["t"] == "h": break
            bl.append(b)
        p = fp
    else:
        t, bl, p = section(o["h"])
    paras = [TX(b) for b in bl if b["t"] == "p"]
    if o["n"] == "Ninja Technician": paras = paras[:next(i for i, x in enumerate(paras) if x.startswith("Samurai:"))]
    if o["n"] == "Samurai": o["s"] = short(paras[0].split(":", 1)[1].strip(), 200); paras = paras[1:]
    elif not o.get("s"): o["s"] = short(paras[0], 200)
    o["src"] = (p.get("src") if p else None) or "Core rulebook"
    occ_parse(o, paras)
    if o.get("feats"):
        fl = []
        for f in o["feats"]:
            m = re.match(r"^(.+) \((.+) or (.+)\)$", f)
            fl += [f"{m.group(1)} ({m.group(2)})", f"{m.group(1)} ({m.group(3)})"] if m else [f]
        o["feats"] = [featname(f) for f in fl]
    bad = [x for x in o.get("sk", []) if re.sub(r" \(.*", "", x) not in skill_names]
    if bad: print("  occupation skill not found:", o["n"], bad)

# ---- races: numbers the builder applies
ABW = {"str": "str", "strength": "str", "strengh": "str", "dex": "dex", "dexterity": "dex", "con": "con", "constitution": "con",
       "int": "int", "intelligence": "int", "wis": "wis", "wisdom": "wis", "cha": "cha", "charisma": "cha"}
for r in races:
    t, bl, p = section(r["h"]); paras = [TX(b) for b in bl if b["t"] == "p"]
    r["x"] = []
    for x in paras:
        m = re.match(r"^([A-Z][\w /()-]{1,40}):\s*(.*)", x)
        if not m: continue
        k, v = m.group(1), m.group(2)
        if k == "Ability Modifiers":
            r["ab"] = {ABW[w.lower()]: int(n.replace("–", "-").replace("−", "-")) for n, w in re.findall(r"([+\-–−]\d+)\s+(\w+)", v)}
        elif k == "Size":
            sz = v.split(".")[0].strip(); r["size"] = sz
            r["sz"] = {"Small": 1, "Medium": 0, "Large": -1, "Tiny": 2, "Huge": -2}.get(sz, 0)
        elif k == "Base Speed":
            r["spd"] = int(re.match(r"(\d+)", v).group(1))
        elif k == "Natural Armor":
            r["nat"] = int(re.search(r"\+(\d+) natural armor", v).group(1))
        elif k == "Skill Bonus":
            r["skb"] = [[sk.strip(), int(n)] for n, lst in re.findall(r"\+(\d+) racial bonus (?:to|on) ([^.]+?) checks", v) for sk in re.split(r",\s*|\s+and\s+", lst) for n in [n]]
        elif k == "Bonus Feat":
            r["bf"] = [[featname(x) for x in re.split(r"\s+or\s+", f)] for f in re.findall(r"receive (.+?) as a bonus feat", v)]
            if r["n"] == "Human": r["bf"] = []          # the book: already built into the basic classes
        elif k == "Level Adjustment":
            r["la"] = int(re.search(r"[+-]?\d+", v).group())
        if k not in ("Size", "Ability Modifiers", "Base Speed"): r["x"].append([k, short(v, 260)])
    bad = [s2 for s2, _ in r.get("skb", []) if s2 not in skill_names]
    if bad: print("  race skill not found:", r["n"], bad)

for r in races:
    t, bl, p = section(r["h"]); paras = [TX(b) for b in bl if b["t"] == "p"]
    r["s"] = short(next((x for x in paras if not re.match(r"^[A-Z][\w ()/'-]{1,40}:", x)), ""), 200)
    for x in paras:
        m = re.match(r"^(Size|Ability Modifiers|Base Speed|Level Adjustment)\s*:\s*(.*)", x)
        if m: r.setdefault("f", []).append([m.group(1), short(m.group(2), 120)])
for c in classes:
    t, bl, p = section("#" + c["id"]); paras = [TX(b) for b in bl if b["t"] == "p"]
    c["s"] = short(next((x for x in paras if len(x) > 60 and not re.match(r"^[A-Z][\w ()/'-]{1,40}:", x)), ""), 220)

# ---- equipment: weapons, armor, explosives, gear and drugs from the Equipment chapter's tables
def cells(r): return ["".join(x[1] for x in c).strip() for c in r["c"]]
def clink(r): return next((x[2] for x in (r["c"][0] if r["c"] else []) if len(x) > 2), "")
def eslug(t): return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", t.lower())).strip("-")
def clean(n): return re.sub(r"\s*[¹²³*]+", "", n).strip()
def anchor(pages, name):
    base = eslug(re.sub(r"\(.*?\)", "", clean(name)))
    if not base: return ""
    for pid in pages:
        ids = [b["id"] for b in BYID[pid]["b"] if b.get("id")]
        for cand in (base, base.rstrip("s"), "-".join(reversed(base.split("-")))):
            for i in ids:
                if i == pid + "--" + cand: return "#" + i
        for i in ids:
            suf = i.split("--", 1)[-1]
            if len(base) > 4 and (suf.startswith(base[:max(6, len(base) - 2)]) or base.startswith(suf) and len(suf) > 5): return "#" + i
    return ""
def asum(h):
    if not h: return ""
    t, bl, p = section(h)
    b = next((b for b in (BYID[h[1:].split("--")[0]]["b"] if h[1:].split("--")[0] in BYID else []) if b.get("id") == h[1:]), None)
    txt = TX(b) if b and b["t"] == "p" else next((TX(x) for x in bl if x["t"] == "p"), "")
    txt = re.sub(r"^[A-Z][\w ,'()/-]{1,50}:\s*", "", txt)
    return short(txt, 200)
def tab(pid, idx): return BYID[pid]["b"][idx]["rows"]
EQ = {"w": [], "a": [], "g": []}
def nd(x): return "" if x in ("—", "-", "") else x
# weapons
cat = None
for r in tab("weapons", 16)[1:]:
    c = cells(r)
    if r["h"]:
        cat = re.sub(r"\s*\(.*", "", c[0]); continue
    if not cat or cat == "Enhancement Seals" or c[1] in ("—",) and c[2] == "—" and not re.search(r"\d", c[4]): 
        if cat and cat != "Enhancement Seals":   # ammunition rows: gear
            if not any(g["n"] == clean(c[0]) for g in EQ["g"]):
                EQ["g"].append({"n": clean(c[0]), "cat": "Ammunition", "sz": nd(c[6]), "wt": nd(c[5]), "dc": nd(c[7]), "res": nd(c[8]), "h": "#weapons", "s": ""})
        continue
    h = clink(r) or anchor(["weapon-descriptions"], c[0].replace("gantlet", "gauntlet"))
    EQ["w"].append({"n": clean(c[0]), "cat": cat, "dmg": c[1], "crit": c[2], "dt": nd(c[3]), "rng": nd(c[4]), "wt": nd(c[5]), "sz": nd(c[6]),
                    "dc": nd(c[7]), "res": nd(c[8]), "h": h, "s": asum(h)})
# explosives (thrown or placed): weapons list, category Explosives
grp = None
for r in tab("explosives", 10)[1:]:
    c = cells(r)
    if r["h"]: grp = c[0]; continue
    n = clean(c[0])
    if grp == "Paper Bombs" and n in ("Lesser", "Superior", "Greater"): n = "Paper bomb, " + n.lower()
    if n in ("High-powered", "Poisoned"): n = "Smoke bomb, " + n.lower()
    h = clink(r) or anchor(["explosives"], n.replace("Paper bomb, ", "paper bomb ").split(",")[0] if "Paper" in n else (n.split(", ")[1] + " smoke bomb" if "Smoke bomb, " in n else n))
    EQ["w"].append({"n": n, "cat": "Explosives", "dmg": c[1], "crit": "", "dt": nd(c[2]), "rng": nd(c[5]), "wt": nd(c[6]), "sz": nd(c[7]),
                    "dc": nd(c[8]), "res": nd(c[9]), "burst": nd(c[3]), "ref": nd(c[4]), "h": h, "s": asum(h)})
# armor
def addarmor(rows, pid, src):
    cat = None
    for r in rows[1:]:
        c = cells(r)
        if r["h"] or not any(c[1:]): cat = c[0].title().replace(" Armor", "") if c[0] != "Enhancement Seals" else None; continue
        if not cat: continue
        dc, res = (c[8], c[9]) if len(c) > 9 else (re.sub(r"\s*\(.*", "", c[8]), (re.search(r"\((.*)\)", c[8]) or [None, ""])[1])
        h = clink(r) or anchor([pid], c[0]) or ("#" + pid)
        EQ["a"].append({"n": clean(c[0]), "cat": cat, "type": c[1], "bon": c[2], "np": c[3], "maxdex": c[4], "pen": c[5].replace("–", "-"),
                        "spd": re.sub(r"\D", "", c[6]), "wt": nd(c[7]), "dc": nd(dc), "res": nd(res), "h": h, "s": asum(h) if h != "#" + pid else "", "src": src})
addarmor(tab("armors", 11), "armors", "")
addarmor(tab("new-armor", 1), "new-armor", "New Armor")
# gear and drugs: a row with empty cells is a parent; the unlinked rows under it are its sizes or grades
def addgear(rows, pid_pages, statcols, fallback_cat=None):
    cat, parent = fallback_cat, None
    for r in rows[1:]:
        c = cells(r)
        if r["h"]: cat = c[0]; parent = None; continue
        lk = clink(r)
        if not any(c[1:]): parent = (clean(c[0]), lk or anchor(pid_pages, c[0])); continue
        if lk or c[0] in ("Sealed Item",): parent = None
        n = clean(c[0]); h = lk
        if parent and not lk: n = parent[0] + " (" + n + ")"; h = parent[1]
        h = h or anchor(pid_pages, n)
        it = {"n": n, "cat": cat, "h": h, "s": asum(h)}
        it.update({k: nd(c[i]) for k, i in statcols.items()})
        EQ["g"].append(it)
addgear(tab("general-equipment", 8), ["books-and-references", "containers", "clothing", "ninja-tools", "accessories", "services"], {"sz": 1, "wt": 2, "dc": 3, "res": 4})
addgear(tab("shinobi-drugs", 2), ["shinobi-drugs"], {"dc": 1, "res": 2}, "Shinobi Drugs")
for k in EQ: print("equipment", k, len(EQ[k]), "linked", sum(1 for x in EQ[k] if x.get("h")))

out = {"skills": SK, "classes": classes, "occupations": occupations, "races": races, "feats": FT, "eq": EQ}
json.dump(out, open("/home/claude/site/builder.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("builder data:", len(SK), "skills (no link:", missing, ") |", len(classes), "classes,",
      sum("t" in c for c in classes), "with tables |", len(occupations), "occupations |", len(races), "races |", len(FT), "feats")
for c in classes:
    if "t" in c: print("  ", c["n"], "d%d" % c["hd"], c["sp"], "sp |", ", ".join(c["cs"]))
