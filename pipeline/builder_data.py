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
races = [r for r in heads("chapter-nonhuman-heroes") if r["n"] != "Age"]
feats = {}
for p in P:
    if p["c"] == 6 and p["lv"] != "chapter":
        feats.setdefault(re.sub(r"\s*\[.*?\]", "", p["t"]).strip(), "#" + p["id"])
    for b in p["b"]:
        if b.get("feat") and b.get("id"):
            feats.setdefault(b["feat"], "#" + b["id"])
FT = [{"n": n, "h": h} for n, h in sorted(feats.items())]

out = {"skills": SK, "classes": classes, "occupations": occupations, "races": races, "feats": FT}
json.dump(out, open("/home/claude/site/builder.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("builder data:", len(SK), "skills (no link:", missing, ") |", len(classes), "classes,",
      sum("t" in c for c in classes), "with tables |", len(occupations), "occupations |", len(races), "races |", len(FT), "feats")
for c in classes:
    if "t" in c: print("  ", c["n"], "d%d" % c["hd"], c["sp"], "sp |", ", ".join(c["cs"]))
