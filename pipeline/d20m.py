"""Add the 'd20 Modern Rules' reference chapter (chapter 18) to pages_merged.json.

Runs after merge.py and before linker.py. Content lives in d20m_content*.py (our own summaries of the
d20 Modern Core Rulebook, with its page numbers). [[Title]] / [[Title|label]] become link requests that
linker.py resolves; each section carries a Naruto d20 status box."""
import json, re, sys
sys.path.insert(0, "/home/claude/work")
import d20m_content1 as C1, d20m_content2 as C2, d20m_content3 as C3, d20m_content4 as C4

CH = 18
pages = json.load(open("/home/claude/work/pages_merged.json"))
pages = [p for p in pages if p["chapter"] != CH]            # idempotent
key = max(p["key"] for p in pages) + 1

def segs(text):
    """Text with **bold** and [[link]] markup -> segments. Link requests use style 'L:<target>'."""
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

def para(text):
    return {"t": "p", "segs": segs(text)}

def box(st, note):
    return {"t": "d20", "st": st, "segs": segs(note or "")}

def section(s, lvl=2):
    bl = [{"t": "h", "lvl": lvl, "text": s["t"], "core": s["pg"], "d20sec": True}]
    bl += [para(t) for t in s["b"]]
    if s.get("tbl"):
        rows = [{"h": True, "c": s["tbl"][0]}] + [{"h": False, "c": r} for r in s["tbl"][1:]]
        bl.append({"t": "table", "rows": rows})
    bl.append(box(s["st"], s["n"]))
    return bl

new = []
def page(title, blocks, level="h1", pg=None):
    global key
    p = {"title": title, "chapter": CH, "page": pg if pg else 1200 + len(new), "level": level, "blocks": blocks, "key": key, "d20m": True}
    key += 1
    new.append(p)
    return p

landing = page("d20 Modern Rules", [
    para("Naruto d20 is built on the **d20 Modern Roleplaying Game**, and its own book says the d20 Modern Core Rulebook is the only other book you need. "
         "It explains what it changes, but for everything else (most skills, many feats, combat, conditions, wealth and hazards) it relies on the core rules."),
    para("This chapter summarizes those core rules in short form, with the page of the d20 Modern Core Rulebook where each is found, so you can look up the full text. "
         "Each summary ends with a box saying how Naruto d20 treats that rule:"),
    {"t": "legend"},
    para("Wherever the rest of this wiki mentions one of these rules, such as a core feat, a combat maneuver, a condition or a citation of a core rulebook page, it links here. "
         "These are summaries for quick reference, not the official text; when the exact wording matters, check the core rulebook."),
], level="chapter")

def simple_page(P):
    bl = [para(P["intro"])]
    for s in P["s"]:
        bl += section(s)
    return page(P["t"], bl)

for P in C1.PAGES:
    simple_page(P)

# skills
bl = [para(C2.SKILL_INTRO)] + section(C2.SKILL_BASICS)
for name, ab, trained, pg, summ, st, nar in C2.SKILLS:
    tags = f"Key ability: {ab}" + ("; trained only" if trained else "")
    bl.append({"t": "h", "lvl": 2, "text": f"{name} ({ab})", "core": pg, "d20sec": True, "skill": name})
    bl.append({"t": "p", "segs": [["I", tags + ". "], ["", summ]]})
    if nar and re.search(r"\((Str|Dex|Con|Int|Wis|Cha|None)\)( \[New Use\])?$", nar):
        what = "adds new uses for this skill" if "[New Use]" in nar else "changes this skill"
        bl.append(box("mod", f"Naruto d20 {what}: see [[{nar}|{name} in Naruto d20]]."))
    elif nar:
        bl.append(box(st, nar))
    else:
        bl.append(box("same", "Used as written; Naruto d20 doesn't change this skill."))
page("Skills (d20 Modern)", bl)

# feats
bl = [para(C3.FEAT_INTRO)]
for name, pre, summ in C3.FEATS:
    bl.append({"t": "h", "lvl": 2, "text": name, "core": None, "d20sec": True, "feat": name})
    if pre and pre != "—":
        bl.append({"t": "p", "segs": [["B", "Prerequisites:"], ["", " " + pre]]})
    bl.append(para(summ))
    if name in C3.FEAT_REPLACED:
        bl.append(box("repl", f"Naruto d20 has its own version of this feat, which replaces this one: see [[{C3.FEAT_REPLACED[name]}]]."))
feat_page = page("Feats (d20 Modern)", bl)

for P in C4.PAGES[:3]:
    simple_page(P)

bl = [para(C4.CONDITIONS_INTRO)]
for name, pg, summ, st, nar in C4.CONDITIONS:
    bl.append({"t": "h", "lvl": 2, "text": name, "core": pg, "d20sec": True, "cond": name})
    bl.append(para(summ))
    if st != "same":
        bl.append(box(st, nar))
bl.append({"t": "h", "lvl": 2, "text": "Conditions added by Naruto d20", "d20sec": True})
bl.append(para("Naruto d20 adds dazzled, fascinated, invisible, sickened and staggered, and rewrites paralyzed and dying. These are defined in [[Combat|Naruto d20's combat rules]]."))
page("Conditions", bl)

simple_page(C4.PAGES[3])

# feat page numbers: from the OCR index of the core rulebook
fidx = {}
for p in range(80, 92):
    for l in open(f"/home/claude/d20m/txt/p{p:03d}.txt"):
        l = l.strip()
        for name, *_ in C3.FEATS:
            nm = "Armor Proficiency (light)" if name == "Armor Proficiency" else name
            if name not in fidx and l == nm:
                fidx[name] = p - 1
fidx.update({"Acrobatic": 79, "Advanced Combat Martial Arts": 79, "Agile Riposte": 79, "Alertness": 79, "Dead Aim": 81,
             "Far Shot": 83, "Frightful Presence": 83, "Improved Initiative": 85, "Improved Trip": 85})   # headings the OCR missed
for b in feat_page["blocks"]:
    if b.get("feat"):
        b["core"] = fidx.get(b["feat"])
missing = [n for n, *_ in C3.FEATS if n not in fidx]

landing["blocks"].append({"t": "index", "keys": [p["key"] for p in new if p is not landing]})
pages += new
json.dump(pages, open("/home/claude/work/pages_merged.json", "w"), ensure_ascii=False)
print("d20 Modern pages:", len(new), "sections:", sum(1 for p in new for b in p["blocks"] if b.get("d20sec")),
      "feat pages missing:", missing)
