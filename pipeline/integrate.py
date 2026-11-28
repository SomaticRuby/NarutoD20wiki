"""Weave the d20 Modern core rules into the Naruto d20 pages (runs after merge.py, before linker.py).

New chapter-1 pages: How to Play, Combat, Combat Maneuvers and Modifiers, Injury, Death and Healing, Conditions,
Hazards and the Environment (Naruto's own Actions / Combat / condition rules are moved into them). Core skill text
goes into each skill's entry, standard feats into the Feats page and its table, wealth rules into Equipment, and
experience awards into Game Mastering. Headings that carry a core rule get "d20sec" (and "core" = d20 Modern page)."""
import json, re, sys
sys.path.insert(0, "/home/claude/work")
import core_rules as R, d20m_content2 as C2, d20m_content3 as C3, d20m_content4 as C4

PATH = "/home/claude/work/pages_merged.json"
pages = [p for p in json.load(open(PATH)) if p["chapter"] != 18]
key = max(p["key"] for p in pages) + 1
by_key = {p["key"]: p for p in pages}
by_title = {p["title"]: p for p in pages}
def pg(title, ch):
    return next(p for p in pages if p["title"] == title and p["chapter"] == ch)
KEYS = {4: pg("Basic Game Mechanics", 1)["key"], 5: pg("Chakra", 1)["key"], 64: pg("Skills", 5)["key"],
        246: pg("Equipment", 7)["key"], 631: pg("Game Mastering", 17)["key"]}
by_key = {**by_key, **{k: by_key[v] for k, v in KEYS.items()}}

def segs(text):
    out = []
    for part in re.split(r"(\*\*[^*]+\*\*|\[\[[^\]]+\]\])", text):
        if not part:
            continue
        if part.startswith("**"):
            out.append(["B", part[2:-2]])
        elif part.startswith("[["):
            tgt, _, lab = part[2:-2].partition("|")
            out.append(["L:" + tgt, lab or tgt])
        else:
            out.append(["", part])
    return out
para = lambda t: {"t": "p", "segs": segs(t)}

def section(s, lvl=2, **flags):
    bl = [{"t": "h", "lvl": lvl, "text": s["t"], "core": s.get("pg"), "d20sec": True, **flags}]
    bl += [para(t) for t in s["b"]]
    if s.get("tbl"):
        bl.append({"t": "table", "rows": [{"h": True, "c": s["tbl"][0]}] + [{"h": False, "c": r} for r in s["tbl"][1:]]})
    return bl

def new_page(title, pg, blocks, ch=1):
    global key
    p = {"title": title, "chapter": ch, "page": pg, "level": "h1", "blocks": blocks, "key": key, "core_page": True}
    key += 1
    pages.append(p)
    return p

def text_of(b):
    return b.get("text") or "".join(s[1] for s in b.get("segs", []))

# ---- 1. take Naruto's Actions and Combat sections out of Basic Game Mechanics
bgm = by_key[4]
bl = bgm["blocks"]
def cut(title):
    i = next(i for i, b in enumerate(bl) if b["t"] == "h" and b.get("merged") and b["text"] == title)
    j = next((k for k in range(i + 1, len(bl)) if bl[k]["t"] == "h" and bl[k].get("merged")), len(bl))
    part = bl[i:j]; del bl[i:j]
    return part
actions = cut("Actions")
combat = cut("Combat")
combat[0]["text"] = "Other Combat Rules"
combat[0]["was"] = "Combat"
moved = {}
keep = []
grab = None
for b in combat:
    t = text_of(b)
    if b["t"] == "aside" and t.startswith("Optional Rule: Heroic characters running"):
        moved["optional"] = b; continue
    m = re.match(r"\s*(Massive Damage Threshold|New Conditions|Dying|Fascinated|Invisible|Paralyzed|Sickened|Staggered)\b", t)
    if b["t"] == "p" and m:
        grab = m.group(1)
        if grab == "New Conditions":                      # "...: Dazzled: text" -> Dazzled
            grab = "Dazzled"
            b = {"t": "p", "segs": [s for s in b["segs"][3:]]}
        elif grab != "Massive Damage Threshold":
            b = {"t": "p", "segs": b["segs"][1:]}           # the heading carries the name now
        b["segs"][0][1] = b["segs"][0][1].lstrip()
        moved[grab] = [b]; continue
    if grab == "Paralyzed" and t.startswith("A winged creature"):
        moved["Paralyzed"].append(b); continue
    grab = None
    keep.append(b)
combat = keep
assert {"optional", "Massive Damage Threshold", "Dazzled", "Dying", "Fascinated", "Invisible", "Paralyzed", "Sickened", "Staggered"} <= set(moved), moved.keys()

# ---- 2. new chapter-1 pages
blocks = [para(R.HOW_INTRO)]
for s in R.HOW:
    blocks += section(s)
new_page("How to Play", 10.5, blocks)

blocks = [para(R.COMBAT_INTRO)]
for s in R.COMBAT_A: blocks += section(s)
blocks += actions
for s in R.COMBAT_B: blocks += section(s)
blocks.append(moved["optional"])
for s in R.COMBAT_C: blocks += section(s)
blocks += combat
new_page("Combat", 11.2, blocks)

blocks = [para(R.MAN_INTRO)]
for s in R.MAN: blocks += section(s)
new_page("Combat Maneuvers and Modifiers", 11.3, blocks)

blocks = [para(R.INJ_INTRO)]
for s in R.INJ:
    if s["t"] == "Massive Damage":
        s = dict(s, b=["A single devastating blow can drop a character no matter how many hit points it has left. In Naruto d20 this works as follows:"])
        blocks += section(s) + moved["Massive Damage Threshold"]
    elif s["t"] == "Dying and Stabilizing":
        blocks += section(s) + [{"t": "p", "segs": [["B", "Naruto d20:"], ["", " "]] + moved["Dying"][0]["segs"]}]
    else:
        blocks += section(s)
new_page("Injury, Death and Healing", 11.4, blocks)

conds = {}
for name, pg, summ, st, nar in C4.CONDITIONS:
    if name == "Paralyzed":
        continue                                            # Naruto d20 rewrites it
    b = section({"t": name, "pg": pg, "b": [summ]}, cond=name)
    if name == "Dying":
        b += [{"t": "p", "segs": [["B", "Naruto d20:"], ["", " "]] + moved["Dying"][0]["segs"]}]
    conds[name] = b
for name in ("Dazzled", "Fascinated", "Invisible", "Paralyzed", "Sickened", "Staggered"):
    conds[name] = [{"t": "h", "lvl": 2, "text": name, "d20sec": True, "cond": name, "naruto": True}] + moved[name]
blocks = [para(R.COND_INTRO)]
for name in sorted(conds):
    blocks += conds[name]
new_page("Conditions", 11.5, blocks)

blocks = [para(R.HAZ_INTRO)]
for s in R.HAZ: blocks += section(s)
new_page("Hazards and the Environment", 11.6, blocks)

# ---- 3. wealth into Equipment, experience awards into Game Mastering
eq = by_key[246]
eq["blocks"] += [{"t": "h", "lvl": 2, "text": "Wealth and Buying Equipment", "core": 90, "d20sec": True}, para(R.WEALTH_INTRO)]
for s in R.WEALTH:
    eq["blocks"] += section(s, lvl=3)
gm = by_key[631]
gm["blocks"][1:1] = section(R.XP_AWARDS, lvl=3)

# ---- 4. skills: core description at the top of every skill entry
skp = by_key[64]
clean = lambda s: re.sub(r"\s*\((Str|Dex|Con|Int|Wis|Cha|None)\)|\s*\[New Use\]", "", s).strip()
def core_lines(name, ab, trained, pg, summ):
    tag = "Trained only. " if trained else ""
    return [{"t": "p", "segs": [["I", tag]] + segs(R.SKILL_OVERRIDE.get(name, summ)) if tag else segs(R.SKILL_OVERRIDE.get(name, summ))},
            {"t": "sub", "text": "Naruto d20 additions"}]
placed = []
for name, ab, trained, pg, summ, st, nar in C2.SKILLS:
    if not nar or not re.search(r"\((Str|Dex|Con|Int|Wis|Cha|None)\)( \[New Use\])?$", nar):
        continue
    done = False
    for i, b in enumerate(skp["blocks"]):                  # merged section on the Skills page
        if b["t"] == "h" and b.get("merged") and clean(b["text"]) == name:
            b["core"] = pg; b["d20sec"] = True; b["skill"] = name
            skp["blocks"][i + 1:i + 1] = core_lines(name, ab, trained, pg, summ); done = True; break
    if not done:
        p = next((p for p in pages if p["chapter"] == 5 and clean(p["title"]) == name), None)
        if p:
            p["blocks"][0:0] = core_lines(name, ab, trained, pg, summ); p["core"] = pg; done = True
    if done:
        placed.append(name)
    else:
        print("skill not placed:", name, nar)
# skills with no Naruto entry: new sections, in alphabetical order among the Skills page's sections
for name, ab, trained, pg, summ, st, nar in C2.SKILLS:
    if name in placed:
        continue
    bl = skp["blocks"]
    new = [{"t": "h", "lvl": 2, "text": f"{name} ({ab})", "core": pg, "d20sec": True, "skill": name, "merged_like": True},
           {"t": "p", "segs": ([["I", "Trained only. "]] if trained else []) + segs(R.SKILL_OVERRIDE.get(name, summ))}]
    pos = next((i for i, b in enumerate(bl) if b["t"] == "h" and (b.get("merged") or b.get("merged_like")) and clean(b["text"]) > name), len(bl))
    bl[pos:pos] = new
# "How Skills Work" + a table of every skill, at the top of the Skills page
rows = [{"h": True, "c": ["Skill", "Key ability", "Trained only"]}]
allsk = [(n, a, tr) for n, a, tr, *_ in C2.SKILLS] + [("Chakra Control", "Wis", True), ("Fuinjutsu", "Int", True),
         ("Genjutsu", "Cha", True), ("Ninjutsu", "Int", True), ("Taijutsu", "Str", True), ("Sign Language", "None", False)]
for n, a, tr in sorted(allsk):
    rows.append({"h": False, "c": [n, a, "Yes" if tr else "No"]})
skp["blocks"][0:0] = section(R.SKILL_BASICS) + [{"t": "h", "lvl": 2, "text": "List of Skills", "d20sec": True},
                                               {"t": "table", "rows": rows}]

# ---- 5. standard feats into the Feats page and its summary table
fp = by_title["Feats"]
tbl = next(b for b in fp["blocks"] if b["t"] == "table")
have = {r["c"][0] for r in tbl["rows"]}
nar_feats = {re.sub(r"\s*\[.*?\]", "", p["title"]) for p in pages if p["chapter"] == 6}
end = next(i for i, r in enumerate(tbl["rows"]) if i and r["h"])           # end of the General Feats block
fidx = {}
for p_ in range(80, 92):
    for l in open(f"/home/claude/d20m/txt/p{p_:03d}.txt"):
        for name, *_ in C3.FEATS:
            nm = "Armor Proficiency (light)" if name == "Armor Proficiency" else name
            if l.strip() == nm:
                fidx[name] = p_ - 1          # last match: the description follows the summary table
fidx.update({"Acrobatic": 79, "Advanced Combat Martial Arts": 79, "Agile Riposte": 79, "Alertness": 79, "Dead Aim": 81,
             "Far Shot": 83, "Frightful Presence": 83, "Improved Initiative": 85, "Improved Trip": 85,
             "Low Profile": 85, "Medical Expert": 85, "Meticulous": 85, "Nimble": 86})
feat_blocks = [{"t": "h", "lvl": 2, "text": R.FEAT_SECTION[0], "core": 78, "d20sec": True}, para(R.FEAT_SECTION[1])]
general = tbl["rows"][1:end]
for name, pre, summ in C3.FEATS:
    if name in C3.FEAT_REPLACED or name in nar_feats:
        continue
    feat_blocks.append({"t": "h", "lvl": 3, "text": name, "core": fidx.get(name), "d20sec": True, "feat": name})
    if pre and pre != "—":
        feat_blocks.append({"t": "p", "segs": [["B", "Prerequisites:"]] + segs(" " + pre)})
    feat_blocks.append(para(summ))
    if name not in have:
        first = re.split(r"(?<=[.!?])\s", summ)[0]
        general.append({"h": False, "c": [name, "" if pre in ("—", None) else re.sub(r"\[\[([^|\]]+\|)?([^\]]+)\]\]", r"\2", pre), first]})
general.sort(key=lambda r: r["c"][0].lower())
tbl["rows"][1:end] = general
fp["blocks"] += feat_blocks
fp["blocks"].insert(1, para("The table below lists every feat: the Naruto d20 feats, each with its own page, and the standard feats every character can also take, described under [[Standard Feats]] at the end of this page."))

# put the new pages in reading order: How to Play first in chapter 1, the combat pages right after Chakra
newp = [p for p in pages if p.get("core_page")]
pages = [p for p in pages if not p.get("core_page")]
i = pages.index(by_key[4]); pages[i:i] = newp[:1]
i = pages.index(by_key[5]) + 1; pages[i:i] = newp[1:]
import msrd
new_page("Open Game License", None, [
    para("Some text on this wiki is reproduced from the **d20 Modern System Reference Document (MSRD)**, published by Wizards of the Coast under the Open Game License. "
         "That text appears only inside the boxes labelled **Official d20 Modern rules text**, and all of it is Open Game Content. "
         "Everything else on this wiki (the summaries, Naruto d20's own rules, and the Naruto setting) is not Open Game Content; the Naruto setting and its names are the property of their owners."),
    para("The MSRD text is taken from a Markdown copy of the document (github.com/esemwy/srd-d20modern-md), with obvious typing errors corrected. As the license requires, its full text follows."),
    msrd.block(msrd.lines("legal"), "Legal Information", open_=True)], ch=0)
_done, _unused, _missing = msrd.apply(pages, {n for n, *_ in C2.SKILLS})
print("MSRD boxes:", sum(b["t"] == "msrd" for p in pages for b in p["blocks"]), "| map unused:", sorted(_unused), "| no MSRD text:", _missing)
import plain_terms
for (title, ch), lines in plain_terms.PLAIN.items():
    p = next(q for q in pages if q["title"] == title and q["chapter"] == ch)
    items = [{"li": l.startswith("- "), "segs": segs(l[2:] if l.startswith("- ") else l)} for l in lines]
    p["blocks"].insert(0, {"t": "plain", "items": items})
print("plain-terms boxes:", len(plain_terms.PLAIN))
json.dump(pages, open(PATH, "w"), ensure_ascii=False)
print("integrated: pages", len(pages), "| skills with core text:", len(placed), "| feats in table:", len(general))
