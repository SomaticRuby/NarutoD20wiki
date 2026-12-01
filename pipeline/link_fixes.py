"""Context fixes for automatic links (runs after export_site.py and table_fixes.py; safe to re-run).

The linker matches names, so a word that is also the name of a page gets linked even when the text means
something else. These rules look at the words around each link:
  1. A link that is part of a longer name ("Greater" + "Weapon Focus", "Sage" + "Trance") moves to that
     longer name when the wiki has a page or section for it.
  2. Links to pages whose names are ordinary words (Sage, Expert, Dragon, Enforcer...) are removed when the
     word is part of a different capitalized name ("Iron Sage", "Trap Expert", "Dragon Flash").
  3. "advanced seal(s)" meaning the physical seal goes to Craft (calligraphy), where they are made; only
     "advanced seal technique/subtype" keeps the Advanced Seal subtype link.
  4. A handful of one-off fixes, listed in ONE_OFF.
"""
import json, re, collections

SITE = "/home/claude/site/"
P = json.load(open(SITE + "pages.json"))
T = json.load(open(SITE + "techniques.json"))
stats = collections.Counter()

# names the wiki has a page, heading or labelled paragraph for
NAMES = {}
def addname(n, h):
    n = re.sub(r"\s*\[.*?\]", "", n).strip().rstrip(":").lower()
    if n: NAMES.setdefault(n, h)
for p in P:
    addname(p["t"], "#" + p["id"])
    for b in p["b"]:
        if not b.get("id"): continue
        if b["t"] == "h": addname(b["text"], "#" + b["id"])
        elif b["t"] == "p":
            m = re.match(r"^([A-Z][\w' -]{2,40}):", "".join(x[1] for x in b.get("segs", [])))
            if m: addname(m.group(1), "#" + b["id"])
for t in T:
    addname(t["romaji"], "#" + t["id"])

# pages named with ordinary words: unlink when the word is part of another capitalized name
GENERIC = {"#sage", "#expert", "#dragon-ryuu", "#enforcer", "#tyrant-kyouryuu", "#monkey-saru", "#spider-gumo",
           "#portfolio-of-prestige-volume-i--classes"}
KEEP_NEXT = {"Champion", "Guardian", "Summon", "Summons", "Clan", "Pact"}
SKIP_PREV = {"The", "A", "An", "One", "This", "That", "Its", "His", "Her", "Their", "Each", "Any", "No", "Of", "All",
             "See", "Use", "With", "For", "In", "On", "By", "As", "Or", "And", "If", "When", "Unlike", "Either", "Requires"}
SEAL_ITEM = "#craft-calligraphy-int"
PERFORM_REQ = "#learning-and-performing-techniques--perform-requirements"
ONE_OFF = [  # (page id or None, link text, old href, new href or None to unlink)
    ("chapter-feats", "Endurance", "#disciplines--endurance", "#chapter-feats--endurance"),
    ("lifestyle-goods-and-services", "Surgery", "#chapter-feats--surgery", None),
    (None, "combat", "#subtype-combat", None),              # "samurai combat techniques": not the Combat subtype
]
WEAPON_PAGES = re.compile(r"^(weapons|weapon-descriptions|archaic-weapons|chapter-equipment)")

CLASS_PAGES = {"#" + p["id"]: p["t"] for p in P if p["c"] in (3, 9) and p["lv"] != "chapter"}
def fits(h, pid, segs):
    """A class's own feature (e.g. the Shinobi Swordsman's Greater Weapon Focus) only fits text about that class."""
    base = h.split("--")[0]
    if "--" not in h or base not in CLASS_PAGES or base == "#" + (pid or ""): return True
    return CLASS_PAGES[base].lower() in "".join(x[1] for x in segs).lower()

def fix(segs, pid):
    out = list(map(list, segs)); i = 0
    while i < len(out):
        s = out[i]
        if len(s) < 3 or not s[2]:
            i += 1; continue
        txt, href = s[1], s[2]
        prev = out[i - 1] if i and (len(out[i - 1]) < 3 or not out[i - 1][2]) else None
        nxt = out[i + 1] if i + 1 < len(out) and (len(out[i + 1]) < 3 or not out[i + 1][2]) else None
        pw = re.search(r"(?:^|[\s(])((?:[A-Z][\w'-]+ ){1,2})$", prev[1]) if prev else None
        nw = re.match(r"^ ([A-Z][\w'-]+)", nxt[1]) if nxt else None
        # 1. longer name
        done = False
        if pw:
            words = pw.group(1).split()
            for k in range(len(words), 0, -1):
                full = " ".join(words[-k:]) + " " + txt
                h = NAMES.get(full.lower())
                if h and h != href and not words[-k] in SKIP_PREV and fits(h, pid, segs):
                    cut = len(" ".join(words[-k:])) + 1
                    prev[1] = prev[1][:-cut]; s[1] = full; s[2] = h; s[3:] = []
                    stats["longer name"] += 1; done = True; break
        if not done and nw:
            full = txt + " " + nw.group(1); h = NAMES.get(full.lower())
            if h and h != href and fits(h, pid, segs):
                nxt[1] = nxt[1][len(nw.group(0)):]; s[1] = full; s[2] = h; s[3:] = []
                stats["longer name"] += 1; done = True
        if done:
            i += 1; continue
        # 2. ordinary-word pages inside another name
        if href in GENERIC:
            inside = (pw and pw.group(1).split()[-1] not in SKIP_PREV) or (nw and nw.group(1) not in KEEP_NEXT) \
                     or (nxt and re.match(r"^ (of the|healer|analysis)\b", nxt[1]))
            if inside:
                del s[2:]; stats["unlinked: part of another name"] += 1
        # 3. advanced seals as objects
        elif href == "#subtype-advanced-seal" and re.match(r"^advanced seals?$", txt, re.I):
            # lowercase means the object; capitalized "Advanced Seals" names the subtype (except in the calligraphy table)
            if (txt[0] == "a" or pid == "craft-calligraphy-int") and not (nxt and re.match(r"^(:| (techniques?|subtype|fuinjutsu)\b)", nxt[1], re.I)):
                s[2] = SEAL_ITEM; s[3:] = ["Advanced seal: made with Craft (calligraphy)"]; stats["advanced seal → item"] += 1
        # 5. "Perform check" for a technique means a check with the technique's own skill, not the Perform (Cha) skill
        elif href.startswith("#chapter-skills--perform-cha") and txt.lower().startswith("perform"):
            before = "".join(x[1] for x in out[:i]); sent = re.split(r"[.!?:]\s", before)[-1]
            skill = pid == "chapter-skills" or re.search(r"Bluff|Diplomacy|Craft \(visual art\)|Knowledge \(art\)", sent) \
                    or (nxt and re.match(r"^ skills?\b", nxt[1]))
            if not skill:
                if pid == "learning-and-performing-techniques": del s[2:]
                else: s[2] = PERFORM_REQ; s[3:] = []
                stats["perform check → technique rules"] += 1
        elif href == "#weapons--critical" and not WEAPON_PAGES.match(pid or ""):
            del s[2:]; stats["unlinked: critical"] += 1
        else:
            for p_id, t, old, new in ONE_OFF:
                if href == old and txt == t and (p_id is None or p_id == pid):
                    if new: s[2] = new; s[3:] = []
                    else: del s[2:]
                    stats["one-off: " + t] += 1
        i += 1
    return [x for x in out if x[1] or len(x) > 2]

for p in P:
    for b in p["b"]:
        if b.get("segs"): b["segs"] = fix(b["segs"], p["id"])
        for r in b.get("rows", []):
            r["c"] = [fix(c, p["id"]) for c in r["c"]]
for t in T:
    if t.get("body"): t["body"] = [fix(para, "tech") for para in t["body"]]

with open(SITE + "pages.json", "w") as f:
    f.write("[\n" + ",\n".join(json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in P) + "\n]")
with open(SITE + "techniques.json", "w") as f:
    f.write("[\n" + ",\n".join(json.dumps(t, ensure_ascii=False, separators=(",", ":")) for t in T) + "\n]")
print("link fixes:", dict(stats))
