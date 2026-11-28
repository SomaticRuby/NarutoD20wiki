"""Official d20 Modern System Reference Document (MSRD) text, Open Game Content under the OGL 1.0a.
Source: Markdown copy of the MSRD (github.com/esemwy/srd-d20modern-md), kept in ./msrd/.
apply(pages) adds a collapsible "msrd" block after the summary of each core-rule section, condition, skill and feat."""
import os, re

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "msrd")
F = {"legal": "1msrdlegal", "basics": "2msrdbasics", "abil": "3msrdabilityscores", "alleg": "4msrdallegiances", "rep": "6msrdreputation",
     "wealth": "7msrdwealth", "def": "8msrddefense", "saves": "9msrdsavingthrows", "ap": "10msrdactionpoints",
     "death": "11msrddeathdyinghealing", "cond": "12msrdconditionsummary", "env": "13msrdenvironmentandhazards",
     "classes": "14msrdbasicclasses", "feats": "18msrdfeats", "skills": "19msrdskillsoverview", "sk1": "20msrdskillsiI",
     "sk2": "21msrdskillsiiII", "equip": "23msrdequipmentbasics", "combat": "27msrdcombat"}
CHAPTER = {"basics": "The Basics", "abil": "Ability Scores", "alleg": "Allegiances", "rep": "Reputation", "wealth": "Wealth",
           "def": "Defense", "saves": "Saving Throws", "ap": "Action Points", "death": "Death, Dying, and Healing",
           "cond": "Condition Summary", "env": "Environment and Hazards", "classes": "Basic Classes", "feats": "Feats",
           "skills": "Skill Basics", "sk1": "Skills", "sk2": "Skills", "equip": "Equipment Basics", "combat": "Combat"}

FIXES = [("\\.", "."), ("\\[", "["), ("\\]", "]"), ("\\*", "*"), ("\\_", "_"), (" ¥ ", " × ")]

_cache = {}
def lines(key):
    if key not in _cache:
        txt = open(os.path.join(DIR, F[key] + ".md"), encoding="utf-8").read()
        L = [l.rstrip() for l in txt.splitlines() if not l.startswith("> This material is Open Game Content")]
        _cache[key] = L
    return _cache[key]

def hlevel(l):
    m = re.match(r"(#+)\s+(.*)", l)
    return (len(m.group(1)), m.group(2).strip()) if m else (0, None)

def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

def section(key, title, sub=True, prefix=False, keep_head=False):
    """Lines of the section headed `title` (case-insensitive). sub=False stops at the next heading of any level.
    prefix=True matches headings that start with the title (skills: 'Balance (Dex) Armor Penalty')."""
    L = lines(key)
    for i, l in enumerate(L):
        lv, t = hlevel(l)
        if lv and (norm(t) == norm(title) or (prefix and (norm(t) + " ").startswith(norm(title) + " "))):
            out = [l] if keep_head else []
            for l2 in L[i + 1:]:
                lv2, _ = hlevel(l2)
                if lv2 and (not sub or lv2 <= lv):
                    break
                out.append(l2)
            return out
    raise KeyError(f"MSRD {key}: no heading {title!r}")

def para(key, start):
    """A single paragraph that begins with `start` (for rules with no heading of their own)."""
    for l in lines(key):
        if l.startswith(start):
            return [l]
    raise KeyError(f"MSRD {key}: no paragraph {start!r}")

def H(key, title, **kw):  # include the heading line itself
    return section(key, title, keep_head=True, **kw)

# ---- structured blocks the site can render: {"h"}, {"p"}, {"ul"}, {"ol"}, {"tbl"}
_words = None
KEEP_HYPHEN = {"off-hand", "hand-held", "auto-fire", "non-proficient", "ultra-high"}
def dehyphenate(l):
    """join words split by a line-break hyphen in the original PDF ("Dex-terity" → "Dexterity"): only when the joined word
    appears elsewhere in the MSRD and the hyphenated form is not a real compound."""
    global _words
    if _words is None:
        import glob
        _words = {w.lower() for f in glob.glob(os.path.join(DIR, "*.md")) for w in re.findall(r"[A-Za-z]+", open(f, encoding="utf-8").read())}
    return re.sub(r"\b([A-Za-z]+)-([a-z]+)\b",
                  lambda m: m.group(1) + m.group(2) if (m.group(1) + m.group(2)).lower() in _words and m.group(0).lower() not in KEEP_HYPHEN else m.group(0), l)

def fix(l):
    for a, b in FIXES:
        l = l.replace(a, b)
    return dehyphenate(l)

def parse(L):
    L = ["\0" + fix(l[1:]) if l.startswith("\\*") else fix(l) for l in L]   # "\* note" is a table footnote, not a list item
    out, i = [], 0
    while i < len(L):
        l = L[i]
        if l.startswith("\0"):
            out.append({"p": l[1:]}); i += 1; continue
        if not l.strip():
            i += 1; continue
        lv, t = hlevel(l)
        if lv:
            out.append({"h": t.title() if t.isupper() else t}); i += 1; continue
        if l.startswith("|"):
            rows = []
            while i < len(L) and L[i].startswith("|"):
                r = L[i]
                cells = [c.strip() for c in r.strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) or c == "" for c in cells):
                    rows.append(cells)
                i += 1
            out.append({"tbl": rows}); continue
        m = re.match(r"\s*[*-]\s+(.*)", l)
        if m:
            items = []
            while i < len(L) and re.match(r"\s*[*-]\s+", L[i]):
                items.append(re.sub(r"\s*[*-]\s+", "", L[i], 1)); i += 1
            out.append({"ul": items}); continue
        out.append({"p": l}); i += 1
    # drop trailing/leading empty headings (a heading with nothing after it)
    while out and "h" in out[-1]:
        out.pop()
    return out

# ---- which official passages go with which wiki section (title on the wiki → passages)
S = section
MAP = {
 "The Basic Roll": [S("basics", "BASIC TASK RESOLUTION SYSTEM"), S("basics", "DICE NOTATION")],
 "Ability Scores": [S("abil", "ABILITY SCORES", sub=False), H("abil", "Ability Modifiers")],
 "Checks, Saves and Opposed Rolls": [H("skills", "Skill Checks"), H("skills", "Opposed Checks"), H("skills", "Ability Checks"),
                                     H("saves", "SAVING THROWS")],
 "Taking 10, Taking 20 and Aid Another": [H("skills", "Taking 10"), H("skills", "Taking 20"), H("skills", "Aiding Another")],
 "Classes": [S("classes", "Basic Class Descriptions")],
 "Multiclassing": [S("classes", "Multiclass Characters")],
 "Action Points": [S("ap", "ACTION POINTS")],
 "Reputation": [S("rep", "REPUTATION")],
 "Allegiances": [S("alleg", "ALLEGIANCES")],
 # combat
 "Combat Statistics": [S("combat", "COMBAT", sub=False), H("combat", "Attack Roll"), H("combat", "Attack Bonus"), H("combat", "Damage"),
                       H("combat", "Multiplying Damage"), H("def", "DEFENSE"), H("combat", "Hit Points"), H("combat", "Speed"),
                       H("combat", "Saving Throws")],
 "The Combat Round": [S("combat", "Actions in Combat"), H("combat", "Action Types"), H("combat", "Attack Actions"),
                      H("combat", "Move Actions"), H("combat", "Full-Round Actions"), H("combat", "Miscellaneous Actions"),
                      H("combat", "Use Feat, Skill, or Talent")],
 "Initiative and Surprise": [H("combat", "Initiative"), H("combat", "Surprise")],
 "Attacks of Opportunity": [S("combat", "Attacks of Opportunity")],
 "Movement, Size and Reach": [S("combat", "Movement and Position")],
 "Running": [S("combat", "Run")],
 "Delay and Ready": [S("combat", "Special Initiative Actions")],
 "Cover": [S("combat", "Cover"), H("combat", "Degree of Cover"), H("combat", "Cover Defense Bonus"),
           H("combat", "Cover Reflex Save Bonus"), H("combat", "Striking the Cover Instead of a Missed Target")],
 "Concealment": [S("combat", "Concealment"), H("combat", "Degree of Concealment"), H("combat", "Concealment Miss Chance")],
 "Flanking and Other Modifiers": [S("combat", "Flanking"), H("combat", "Favorable and Unfavorable Conditions")],
 "Helpless Defenders and Coup de Grace": [S("combat", "Helpless Defenders")],
 "Charge": [S("combat", "Charge")],
 "Fighting Defensively and Total Defense": [para("combat", "Fighting Defensively: A character can choose to fight defensively while making a melee"),
                                            para("combat", "Fighting Defensively: A character can choose to fight defensively when taking a full"),
                                            H("combat", "Total Defense")],
 "Two-Weapon Fighting": [para("combat", "Attacking with Two Weapons"), para("combat", "Double Weapons")],
 "Unarmed Attacks": [S("combat", "Unarmed Attacks")],
 "Aid Another": [S("combat", "Aid Another")],
 "Bull Rush and Overrun": [H("combat", "Bull Rush"), H("combat", "Overrun")],
 "Trip": [S("combat", "Trip")],
 "Disarm": [S("combat", "Disarm"), H("combat", "Grabbing Objects", sub=False)],
 "Grapple": [S("combat", "Grapple")],
 "Feint": [para("sk1", "**Feinting in Combat:**")],
 "Attacking Objects": [S("combat", "Attack an Object")],
 "Critical Hits": [S("combat", "Critical Hits")],
 "Thrown and Splash Weapons": [H("combat", "Grenades and Explosives"), H("combat", "Splash Weapons")],
 # injury
 "Hit Points and Effects of Damage": [S("death", "Injury and Death", sub=False), H("death", "Effects of Hit Point Damage")],
 "Massive Damage": [S("death", "Massive Damage")],
 "Nonlethal Damage": [S("death", "Nonlethal Damage")],
 "Disabled": [S("death", "Disabled (0 Hit Points)")],
 "Dying and Stabilizing": [S("death", "Dying (–1 to –9 Hit Points)"), H("death", "Dead (–10 hit points or lower)"),
                           H("death", "Stable Characters and Recovery")],
 "Healing": [S("death", "Healing"), H("death", "Natural Healing"), H("death", "Healing Ability Damage"),
             H("death", "Temporary Hit Points"), H("death", "Increases in Constitution Score and Current Hit Points")],
 # hazards
 "Heat and Cold": [S("env", "Heat and Cold")], "Catching on Fire": [S("env", "Catching on Fire")],
 "Starvation and Thirst": [S("env", "Starvation and Thirst")], "Suffocation and Drowning": [S("env", "Suffocation and Drowning")],
 "Smoke": [S("env", "Smoke")], "Strangulation": [S("env", "Strangulation")],
 "Falling": [S("env", "Falling"), H("env", "Falling Objects")], "Poison": [S("env", "Poison")], "Disease": [S("env", "Disease")],
 "Acid and Electricity": [H("env", "Acid"), H("env", "Electricity")],
 "Ability Score Loss": [S("abil", "Changing Ability Scores")],
 # skills, feats, equipment
 "How Skills Work": [S("skills", "SKILL BASICS")],
 "Standard Feats": [S("feats", "Feat Descriptions")],
 "Wealth and Buying Equipment": [S("wealth", "WEALTH", sub=False), H("wealth", "Wealth Bonus"), H("wealth", "Purchasing Equipment"),
                                 H("wealth", "Shopping and Time"), H("wealth", "Taking 10 and Taking 20"), H("wealth", "Try Again?"),
                                 H("wealth", "Aid Another"), H("wealth", "Selling Stuff")],
 "The Wealth Check": [S("wealth", "The Wealth Check")],
 "Starting Wealth": [S("wealth", "Wealth and the Starting Hero")],
 "Losing Wealth": [S("wealth", "Losing Wealth"), H("wealth", "Wealth Bonus of +0")],
 "Regaining Wealth and Wealth Awards": [S("wealth", "Regaining Wealth"), H("wealth", "Wealth Awards")],
 "Restricted Objects and Licenses": [S("equip", "Restricted Objects")],
 "Mastercraft Items": [S("equip", "Mastercraft Objects")],
 "Carrying Capacity": [S("equip", "Carrying Capacity")],
}
for k, v in list(MAP.items()):
    MAP[k] = sum(v, [])

def block(md, src, open_=False):
    b = parse(md)
    return ({"t": "msrd", "src": src, "md": b, **({"open": True} if open_ else {})}) if b else None

def skill_lines(name):
    for key in ("sk1", "sk2"):
        try:
            return section(key, name, prefix=True), key
        except KeyError:
            pass
    return None, None

def feat_lines(name):
    try:
        return section("feats", name)
    except KeyError:
        nm = {"Armor Proficiency": "Armor Proficiency (light)"}.get(name)
        if nm:
            return sum((H("feats", f"Armor Proficiency ({w})") for w in ("light", "medium", "heavy")), [])
    return None

def insert_after_summary(bl, i, blk):
    """put blk after the heading at i and the paragraphs that follow it, before the next heading or 'sub' label."""
    j = i + 1
    while j < len(bl) and bl[j]["t"] not in ("h", "sub", "msrd"):
        j += 1
    bl.insert(j, blk)

def apply(pages, skill_names):
    done, missing = set(), []
    for p in pages:
        bl = p["blocks"]
        i = 0
        while i < len(bl):
            b = bl[i]
            if b["t"] == "h" and b.get("d20sec"):
                blk = None
                if b.get("feat"):
                    L = feat_lines(b["feat"])
                    blk = L and block(L, f"Feats › {b['feat']}")
                elif b.get("skill"):
                    L, key = skill_lines(b["skill"])
                    blk = L and block(L, f"Skills › {b['skill']}")
                elif b.get("cond"):
                    try:
                        blk = block(section("cond", b["cond"]), f"Condition Summary › {b['cond']}")
                    except KeyError:
                        missing.append(b["cond"])
                elif b["text"] in MAP:
                    blk = block(MAP[b["text"]], b["text"])
                    done.add(b["text"])
                if blk:
                    insert_after_summary(bl, i, blk)
                elif b.get("feat") or b.get("skill"):
                    missing.append(b.get("feat") or b.get("skill"))
            i += 1
        # skills that have a page of their own: the summary is the page's first paragraph
        nm = re.sub(r"\s*\((Str|Dex|Con|Int|Wis|Cha|None)\)|\s*\[New Use\]", "", p["title"]).strip()
        if p.get("core") and nm in skill_names:
            L, key = skill_lines(nm)
            if L:
                bl.insert(1, block(L, f"Skills › {nm}"))
            else:
                missing.append(nm)
    unused = set(MAP) - done
    return done, unused, missing
