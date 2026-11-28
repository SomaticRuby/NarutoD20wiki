"""Consolidate pages that are really sections of one topic, and turn header-only pages into index pages.

Runs after build.py (pages.json) and before linker.py. Each absorbed page becomes a level-2 section of its
new parent, tagged with "merged" so the linker can keep its link targets and old URL working."""
import json, re

pages = json.load(open("/home/claude/work/pages.json"))
for k, p in enumerate(pages):
    p["key"] = k

def size(p):
    return sum(len(json.dumps(b)) for b in p["blocks"])

def find(title, ch, after=None, exact=True):
    for p in pages:
        if p["chapter"] != ch or (after is not None and p["key"] <= after):
            continue
        if (p["title"] == title) if exact else p["title"].startswith(title):
            return p
    raise KeyError((title, ch))

def following(p, stop=None, ch_only=True):
    """Pages after p in book order, up to (not including) the page titled `stop` or the chapter end."""
    out = []
    for q in pages[p["key"] + 1:]:
        if q["chapter"] != p["chapter"] or (stop and q["title"] == stop) or ("gone" in q):
            if ("gone" in q):
                continue
            break
        out.append(q)
    return out

def absorb(parent, kids):
    for q in kids:
        if ("gone" in q) or q is parent:
            continue
        parent["blocks"].append({"t": "h", "lvl": 2, "text": q["title"], "merged": {"key": q["key"], "ch": q["chapter"]}})
        for b in q["blocks"]:
            if b["t"] == "h":
                b = {**b, "lvl": 3}
            parent["blocks"].append(b)
        q["gone"] = parent["key"]
        # anything previously merged into q now lives in parent
        for r in pages:
            if r.get("gone") == q["key"]:
                r["gone"] = parent["key"]

def index(stub, kids):
    kids = [q for q in kids if not ("gone" in q)]
    if kids:
        stub["blocks"].append({"t": "index", "keys": [q["key"] for q in kids]})

def until_level(p, levels):
    """Following pages until the next page whose level is in `levels` (same chapter)."""
    out = []
    for q in pages[p["key"] + 1:]:
        if q["chapter"] != p["chapter"]:
            break
        if ("gone" in q):
            continue
        if q["level"] in levels:
            break
        out.append(q)
    return out

# ---- 0 Introduction: one page
intro = find("Introduction", 0)
absorb(intro, following(intro))

# ---- 1 Basic Game Mechanics
chakra = find("Chakra", 1)
absorb(chakra, following(chakra, stop="Basic Game Mechanics"))
bgm_ch = [p for p in pages if p["chapter"] == 1 and p["level"] == "chapter"][0]
bgm_h1 = find("Basic Game Mechanics", 1, after=bgm_ch["key"])
absorb(bgm_ch, [bgm_h1] + [find(t, 1) for t in ("Energy Damage", "Learn", "Actions", "Combat")])
var = find("Variants", 1)
absorb(var, following(var, stop="Character Creation"))

# ---- 2 Nonhuman Heroes: the races are short variants of one idea
nh = find("Nonhuman Heroes", 2)
absorb(nh, following(nh))

# ---- 4 Starting Occupations
so = find("Starting Occupations", 4)
absorb(so, following(so, stop="Shinobi Clans and Occupations"))
clans = find("Shinobi Clans and Occupations", 4)
absorb(clans, following(clans))

# ---- 5 Skills: the one-paragraph "[New Use]" notes join the chapter page; tactics join their intro
sk = find("Skills", 5)
absorb(sk, [p for p in pages if p["chapter"] == 5 and p["level"] == "h3" and "[New Use]" in p["title"] and size(p) < 1000])
tac = find("Individual and Group Tactics", 5)
absorb(tac, following(tac))

# ---- 11 Bloodlines: the general rules are one page
blc = find("Bloodlines and Templates", 11)
absorb(blc, [find("Bloodlines", 11), find("Bloodline Levels", 11)] +
       [p for p in pages if p["chapter"] == 11 and p["title"] == "Bloodlines" and p["level"] == "h2"])
index(find("Bloodline Classes", 11), until_level(find("Bloodline Classes", 11), ("h1", "chapter")))

# ---- 12 Friends and Foes: character variants join the character; group headers list their members
for v in [p for p in pages if p["chapter"] == 12 and p["title"].endswith("(Shouten no Jutsu)")]:
    base = find(v["title"].replace(" (Shouten no Jutsu)", ""), 12)
    absorb(base, [v])
for t, stops in (("Monster Feats", ("h1", "chapter")), ("Creatures", ("h1", "chapter"))):
    index(find(t, 12), until_level(find(t, 12), stops))
for p in [p for p in pages if p["chapter"] == 12 and p["level"] == "h2" and not ("gone" in p) and size(p) < 700]:
    kids = until_level(p, ("h1", "h2", "chapter"))
    if kids and all(q["level"] == "h3" for q in kids):
        index(p, kids)

# ---- 13 Summoning
summ = find("Summary", 13)
absorb(summ, following(summ, stop="Mechanics"))
mech = find("Mechanics", 13)
absorb(mech, following(mech, stop="Summon Feats"))
absorb(find("Summoning", 13), [summ])
for t in ("Summon Feats", "Summon Multiclass Feats", "Blood Pacts"):
    index(find(t, 13), until_level(find(t, 13), ("h1", "chapter")))

# ---- 14 Quests and Events: three pages, one per idea
qe = find("Quests and Events", 14)
absorb(qe, [find("Missions", 14), find("Hiring Ninjas", 14)])
pf = find("Pass or Fail!", 14)
absorb(pf, following(pf, stop="Jounin Examination (Original idea by TokehGeko)"))
je = find("Jounin Examination (Original idea by TokehGeko)", 14)
absorb(je, following(je))

# ---- 15 Epics
disc = find("Disciplines", 15)
absorb(disc, following(disc))
for t in ("Epic Classes", "Epic Feats", "Epic Class Progressions"):
    index(find(t, 15), until_level(find(t, 15), ("h1", "chapter")))

# ---- 16 Ninja Tools
absorb(find("Relics and Artifact", 16), [find("Minor", 16), find("Major", 16)])
absorb(find("Puppets", 16), [find("Puppet Types", 16), find("Puppeteer Combat", 16)])
absorb(find("Enhancement Seals", 16), [find("Enhancement Seal Mechanics", 16), find("Crafting a Seal", 16)])

# ---- chapter 10: the technique rules (the techniques themselves come from parse_tech.py)
htw = find("Technique Descriptions", 10)
absorb(htw, [find(t, 10) for t in ("Name", "Requirements", "[Descriptor]", "Rank (Complexity Rating)", "Time", "Components",
                                     "Range", "Target", "Effect", "Area", "Duration", "Saving Throw", "Chakra Resistance",
                                     "Chakra Cost", "Descriptive Text")])
htw["title"] = "How Techniques Work"
find("Technique Type (Subtype, Requirements)", 10)["title"] = "Technique Types and Subtypes"
lrn = find("Learn DC", 10)
absorb(lrn, [find("Perform requirements", 10)])
lrn["title"] = "Learning and Performing Techniques"
tch = next(p for p in pages if p["chapter"] == 10 and p["level"] == "chapter")
index(tch, [htw, find("Technique Types and Subtypes", 10), lrn])

# ---- empty chapter landing pages list their chapter
for p in pages:
    if p["level"] == "chapter" and not ("gone" in p) and not p["blocks"]:
        index(p, [q for q in pages if q["chapter"] == p["chapter"] and q is not p and not ("gone" in q)])

kept = [p for p in pages if not ("gone" in p)]
moved = {p["key"]: p["gone"] for p in pages if ("gone" in p)}
json.dump(kept, open("/home/claude/work/pages_merged.json", "w"), ensure_ascii=False)
json.dump(moved, open("/home/claude/work/moved.json", "w"))
print(f"pages: {len(pages)} -> {len(kept)}  (merged {len(moved)})")
import collections
print(sorted(collections.Counter(p["chapter"] for p in kept).items()))
print("largest:", sorted(((size(p), p["title"]) for p in kept), reverse=True)[:6])
