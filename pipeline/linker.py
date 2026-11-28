"""Assign ids, build a name index across the whole book, and add links to all text."""
import json, re, collections

pages = json.load(open("/home/claude/work/pages_merged.json"))
techs = json.load(open("/home/claude/work/tech.json"))

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:70] or "x"

used = set()
def uid(s, suffix=""):
    b = slug(s) + suffix
    u, n = b, 2
    while u in used:
        u = f"{b}-{n}"; n += 1
    used.add(u)
    return u

for t in techs:           # keep the ids already in use on the live site
    s = slug(t["romaji"])[:80] or "x"; b = s; n = 2
    while s in used:
        s = f"{b}-{n}"; n += 1
    used.add(s); t["id"] = s
for p in pages:
    p["id"] = uid(p["title"] if p["level"] != "chapter" else "chapter-" + p["title"])

# ---- technique subtypes: the first parenthesised group of the type line, e.g. "Fuinjutsu (Advanced Seal)"
SUB_FIX = {"Hyoton": "Hyouton"}
SUB_SKIP = re.compile(r"^(requires?|must|subtype varies|varies|mind-affecting|fear)\b", re.I)
def tech_subtypes(t):
    m = re.match(r"^[^(]*\(([^;)]*)", t.get("typeline") or "")
    out = []
    for x in re.split(r",\s*", m.group(1) if m else ""):
        x = SUB_FIX.get(x.strip(), x.strip())
        if x and not SUB_SKIP.match(x) and "(" not in x and len(x) < 30:
            out.append(x)
    return out
_cnt = collections.Counter((t["category"], x) for t in techs if "redirect" not in t for x in tech_subtypes(t))
SUBTYPES = {}      # label -> {id, name, category, techs}
for t in techs:
    if "redirect" in t:
        continue
    t["subtypes"] = []
    for x in tech_subtypes(t):
        if _cnt[(t["category"], x)] < 2 and t["category"] != "Hachimon Tonkou":
            continue
        if t["category"] == "Hachimon Tonkou":
            continue
        label = f"{t['category']}: {x}" if t["category"] == "Training" else x
        if label not in SUBTYPES:
            SUBTYPES[label] = {"id": "subtype-" + slug(label), "name": label, "cats": [], "techs": []}
        st = SUBTYPES[label]
        if t["category"] not in st["cats"]:
            st["cats"].append(t["category"])
        st["techs"].append(t["id"])
        t["subtypes"].append(st["id"])
for st in SUBTYPES.values():
    used.add(st["id"]); st["kind"] = "subtype"

# ---- technique tags: split, normalise, and group (owners of hijutsu/kinjutsu, categories, descriptors)
TAG_FIX = [(r"^Mind Affecting$", "Mind-Affecting"), (r"^Punch or Kick$", "Kick or Punch"),
           (r"^(Hi|Kin)jutsu of [Aa]ll Ninja Villages?$", r"\1jutsu of All Ninja Villages")]
def norm_tag(g):
    g = g.strip()
    for a, b in TAG_FIX:
        g = re.sub(a, b, g)
    return g
GENERIC_OWNER = {"Lost", "Hijutsu of All Ninja Villages", "Kinjutsu of All Ninja Villages"}
def owner_of(g):
    m = re.match(r"^(.+?)(?: Clan)? (Hijutsu|Kinjutsu)$", g)
    if m and m.group(1) not in GENERIC_OWNER and not g.endswith("of All Ninja Villages"):
        return m.group(1)
    return None
TAGS = {}
def tag_group(label, kind, name, note):
    if label not in TAGS:
        TAGS[label] = {"id": uid("tag-" + label), "name": name, "kind": kind, "note": note, "cats": [], "techs": []}
    return TAGS[label]
for t in techs:
    if "redirect" in t:
        continue
    tags = []
    for raw in t["tags"]:
        tags += [norm_tag(x) for x in re.split(r",\s*", raw) if x.strip() and x.strip() != "Varies"]
    t["tags"] = list(dict.fromkeys(tags))
    t["tagrefs"] = {}
    for g in t["tags"]:
        o = owner_of(g)
        if o:
            st = tag_group("owner:" + o, "owner", o, "Hijutsu and kinjutsu")
        elif re.search(r"(Hi|Kin)jutsu", g):
            st = tag_group(g, "category", g, "Technique category")
        else:
            st = tag_group(g, "descriptor", g, "Descriptor")
        if t["id"] not in st["techs"]:
            st["techs"].append(t["id"])
        if t["category"] not in st["cats"]:
            st["cats"].append(t["category"])
        t["tagrefs"][g] = st["id"]
OWNER_BY_NAME = {v["name"]: v for v in TAGS.values() if v["kind"] == "owner"}

def clean(name):
    name = re.sub(r"\s*\[[^\]]*\]", "", name)                 # [Meta-Chakra], [Doujutsu]
    name = re.sub(r"\s*\((Str|Dex|Con|Int|Wis|Cha|None)\)$", "", name)   # skill ability
    name = re.sub(r"\s*\((Ex|Su|Sp)\)$", "", name)
    name = re.sub(r"\s*\(Optional[^)]*\)$", "", name)
    return name.strip(" :")

KIND_BY_CH = {3: "class", 5: "skill", 6: "feat", 9: "class", 11: "bloodline", 12: "creature", 13: "summon",
              15: "epic", 7: "item", 16: "item"}

targets = collections.defaultdict(list)   # name -> [(kind, href, title, priority)]
HREF_CH = {}
CUR_CH = [None]
def add(name, kind, href, title, pri):
    HREF_CH[href] = CUR_CH[0]
    name = clean(name)
    if len(name) < 3 or not re.search(r"[A-Za-z]", name):
        return
    targets[name].append((kind, href, title, pri))
    m = re.match(r"^(.+?) \(([A-Z][^()]+)\)$", name)          # "Sabaku Kyuu (Desert Coffin)" -> also "Sabaku Kyuu"
    if m and len(m.group(1)) >= 6:
        targets[m.group(1)].append((kind, href, title, pri + 1))

CUR_CH[0] = 10
for t in techs:
    add(t["romaji"], "technique", "#" + t["id"], t["name"], 1)

MERGED_ANCHORS, ALIAS, KEY_HREF = set(), {}, {}
D20, D20_SEC, D20_HREFS = collections.defaultdict(dict), [], set()
for p in pages:
    KEY_HREF[p["key"]] = "#" + p["id"]

def anchor(pid, text):
    return f"{pid}--{slug(text)[:40]}"

for p in pages:
    ch = p["chapter"]
    CUR_CH[0] = ch
    kind = KIND_BY_CH.get(ch, "topic")
    if ch == 12 and re.search(r"Feat|Ability Focus|Multiweapon|Awesome Blow|Flyby|Banish|Natural A|Multiattack|Snatch|Wingover", p["title"]) and p["page"] <= 857:
        kind = "feat"
    if ch == 15 and "[Epic]" in p["title"]:
        kind = "feat"
    if ch == 13 and "[Summon]" in p["title"]:
        kind = "feat"
    if ch == 11 and not ("Requirements:" in [b.get("text", "").strip() for b in p["blocks"] if b["t"] == "h"]):
        kind = "topic"
    if p["level"] != "chapter":
        add(p["title"], kind, "#" + p["id"], p["title"], 2)
    elif len(p["title"].split()) > 1:
        add(p["title"], "topic", "#" + p["id"], p["title"], 5)
    for b in p["blocks"]:
        if b["t"] == "h" and b.get("d20sec") and not b.get("merged"):
            a = anchor(p["id"], b["text"]); b["id"] = a
            nm = b.get("skill") or b.get("feat") or b.get("cond") or b["text"]
            k = "skill" if b.get("skill") else "feat" if b.get("feat") else "condition" if b.get("cond") else "rule"
            add(nm, k, "#" + a, f'{nm} ({p["title"]})', 4 if k == "rule" else 3)
            D20[k].setdefault(nm, ("#" + a, b.get("core")))
            D20_SEC.append((b.get("core"), nm, "#" + a))
            D20_HREFS.add("#" + a)
            if b.get("merged_like"):
                MERGED_ANCHORS.add("#" + a)
            continue
        if b["t"] == "h" and b.get("merged") and b.get("d20sec") and b.get("skill"):
            D20_SEC.append((b.get("core"), b["skill"], "#" + anchor(p["id"], b["text"])))
        if b["t"] == "h" and b.get("merged"):
            a = anchor(p["id"], b["text"]); b["id"] = a
            if b.get("was"):
                ALIAS.setdefault(slug(b["was"]), a)
            mk = KIND_BY_CH.get(ch, "topic")
            if ch in (11, 13, 2, 4) or (ch == 5 and "[New Use]" not in b["text"] and "(" not in b["text"]):
                mk = "topic"
            add(b["text"], mk, "#" + a, f'{b["text"]} ({p["title"]})', 2)
            MERGED_ANCHORS.add("#" + a)
            ALIAS.setdefault(slug(b["text"]), a)
            KEY_HREF[b["merged"]["key"]] = "#" + a
            continue
        if b["t"] == "h":
            if b["text"].strip().rstrip(":") in ("Requirements", "Prerequisite", "Benefit", "Special", "Normal"):
                continue
            a = anchor(p["id"], b["text"]); b["id"] = a
            hk = "feat" if (ch == 11 and b.get("ability")) or "[Meta-Chakra]" in b["text"] else \
                 "ability" if ch in (3, 9, 11, 15) else "section"
            add(b["text"], hk, "#" + a, f'{b["text"]} ({p["title"]})', 3)
        if b["t"] == "p" and b["segs"] and "B" in b["segs"][0][0]:
            lab = b["segs"][0][1].strip()
            m = re.match(r"^(.{3,60}?)\s*(\((Ex|Su|Sp)\))?\s*:$", lab)
            if m:
                a = anchor(p["id"], m.group(1)); b["id"] = a
                lk = "ability" if m.group(2) else ("item" if ch in (7, 16) else "term")
                if lk == "term" and ch not in (1, 2, 4, 8, 17):
                    continue   # labels like "Benefit:" or "Check:" in other chapters aren't concepts
                add(m.group(1), lk, "#" + a, f'{m.group(1)} ({p["title"]})', 4)

for t in techs:
    if "redirect" in t:
        t["href_target"] = None

for alias, src in (("Speed rank", "Speed Ranks"), ("Strength rank", "Strength Rank")):
    if src in targets:
        targets[alias] = [(k if k != "term" else "ability", h, t, p) for k, h, t, p in targets[src]]

# ---- matching
STOP = {"Fortify", "Symbiote", "Training", "Puppetry", "Snatch", "Wingover", "Multiattack", "Abilities",
        "Bloodlines", "Combat", "Movement", "Learn", "Chakra", "Creatures", "Missions", "Appendix", "Name",
        "Defense", "Skills", "Feats", "Equipment", "Wealth", "Occupation", "Reputation", "Summary", "Level",
        "Mechanics", "Proficiency", "Summoner", "Transportation", "Major", "Minor", "Traps", "Puppets",
        "Services", "Weapons", "Explosives", "Vehicles", "Accessories", "Containers", "Clothing", "Age",
        "Human", "Monstrous", "Gigantic", "Smallfolk", "Hit Dice", "Initiative", "Speed", "Grapple", "Attack",
        "Saves", "Action Points", "Special Qualities", "Abilities", "Chakra Pool", "Chakra Cost", "Rank Requirements",
        "Creature Type", "Size", "Sustain", "Empower", "Mastery", "Focus", "Damage", "Bonus", "Talent", "Elite",
        "Boss", "Solo", "Minion", "Fear", "Poison", "Disease", "Sneak Attack", "Death Attack", "Evasion",
        "Uncanny Dodge", "Improved Evasion", "Darkvision", "Low-Light Vision", "Scent", "Tremorsense", "Fast Healing",
        "Regeneration", "Blindsight", "Damage Reduction", "Spell Resistance", "Energy Resistance", "Immunity",
        "Paralyzed", "Stunned", "Dazed", "Fatigued", "Exhausted", "Staggered", "Nauseated", "Sickened", "Prone",
        "Blinded", "Deafened", "Entangled", "Frightened", "Panicked", "Shaken", "Helpless", "Unconscious",
        "Dying", "Dead", "Disabled", "Invisible", "Pinned", "Grappling", "Flat-Footed", "Incorporeal",
        "Petrified", "Confused", "Cowering", "Fascinated", "Energy Drained", "Ability Damaged",
        "Ability Drained", "Checked", "Dazzled", "Turned", "Normal", "Special", "Benefit", "Prerequisite"}
SINGLE_OK = {"technique", "bloodline", "summon", "class", "creature"}
COMMON = set(w.lower() for w in """the of and to in a is that for it as with was on be by at this are or from
he his have an they which one you were all we when there can more if no out so what up its about into than
them only other new some could time these two may then do first any like now my such make over our even most
after also made many before must through back years where much your way down should because each just those
people how too little state good very make world still own see men work long get here between both life being
under never day same another know while last might us great old year off come since against go came right used
take three""".split())

def plural_variants(name):
    return [name]

def build_rx(names):
    names = sorted(names, key=len, reverse=True)
    return re.compile(r"(?<![\w'-])(" + "|".join(re.escape(n) for n in names) + r")(?![\w-])")

CORE = set("""Weapon Focus|Weapon Specialization|Greater Weapon Focus|Greater Weapon Specialization|Improved Critical|
Quick Draw|Power Attack|Cleave|Great Cleave|Dodge|Mobility|Spring Attack|Point Blank Shot|Precise Shot|Rapid Shot|Far Shot|
Combat Reflexes|Combat Expertise|Improved Initiative|Iron Will|Lightning Reflexes|Great Fortitude|Alertness|Toughness|Track|
Endurance|Run|Blind-Fight|Two-Weapon Fighting|Improved Two-Weapon Fighting|Combat Martial Arts|Improved Combat Martial Arts|
Advanced Combat Martial Arts|Brawl|Streetfighting|Defensive Martial Arts|Combat Throw|Improved Combat Throw|Unbalance Opponent|
Archaic Weapons Proficiency|Simple Weapons Proficiency|Stealthy|Acrobatic|Athletic|Cautious|Deceptive|Educated|Focused|
Meticulous|Nimble|Studious|Trustworthy|Attentive|Creative|Confident|Builder|Windfall|Dead Aim|Double Tap|Sneak Attack|
Evasion|Uncanny Dodge|Improved Evasion|Bonus Feat|Bonus Feats|Class Skills|Skill Points|Hit Die|Action Points|Talent|Talents|
Starting Feats|Class Features|Class Information|Requirements|Techniques Known|Purchase DC|Challenge Rating|Hit Points|
Special Ability|Base Attack Bonus|Defense Bonus|Reputation Bonus|Improved Feint|Agile Riposte|Quick Reload|Weapon Finesse""".replace("\n", "").split("|"))
GENERIC_KINDS = {"ability", "section", "term", "item"}
general = {}
for name, ts in targets.items():
    if name in STOP or (name in CORE and not any(t[1] in D20_HREFS for t in ts)) or re.search(r"\bDC\b|^\d|Bonus$", name):
        continue
    gen = [t for t in ts if t[0] in GENERIC_KINDS]
    if gen and len(gen) == len(ts):
        pids = {t[1].split("--")[0] for t in gen}
        if len(pids) > 1:
            rules = [t for t in gen if HREF_CH.get(t[1]) in (1, 5)]
            if len({t[1].split("--")[0] for t in rules}) == 1:
                targets[name] = rules        # one definition in the core rules chapters wins
                ts = rules
            else:
                continue                     # defined in several classes/places: ambiguous
    kinds = {k for k, *_ in ts}
    if kinds == {"skill"}:
        continue          # skills link only in skill contexts (ranks/checks/modifiers)
    words = name.split()
    if len(words) == 1 and not (kinds & SINGLE_OK):
        continue
    if len(words) == 1 and name.lower() in COMMON:
        continue
    if not name[0].isupper() and not name[0].isdigit():
        continue
    general[name] = ts
GEN_RX = build_rx(general)

tag_kind = {"f": ("feat",), "t": ("technique",), "a": ("ability", "bloodline", "feat", "class", "section", "term")}
TAG_RX = re.compile(r"([A-Z][\w'’:\- ]{2,60}?(?: \+?\d+| \(\w[^()]{0,25}\))?) \((f|t|a)\)")
skills = {clean(p["title"]): "#" + p["id"] for p in pages if p["chapter"] == 5 and re.search(r"\((Str|Dex|Con|Int|Wis|Cha|None)\)", p["title"])}
for p in pages:
    for b in p["blocks"]:
        if b.get("merged") and p["chapter"] == 5 and re.search(r"\((Str|Dex|Con|Int|Wis|Cha|None)\)", b["text"]):
            skills[clean(b["text"])] = "#" + b["id"]
for nm, (h, _) in D20["skill"].items():
    skills.setdefault(nm, h)
SKILL_RX = re.compile(r"(?<![\w-])(" + "|".join(re.escape(s) for s in sorted(skills, key=len, reverse=True)) +
                      r")(?= (?:\d+ ranks?|ranks?|checks?|skill|\+\d|-\d|\(\d))")

def best(name, kinds=None):
    ts = None
    for v in (name, clean(name), name + "s", name.title(), name.title() + "s"):
        ts = targets.get(v)
        if ts:
            break
    if not ts:
        return None
    if kinds:
        f = [t for t in ts if t[0] in kinds]
        if f:
            ts = f
        else:
            return None
    return sorted(ts, key=lambda t: t[3])[0]

def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower().replace("ryuu", "ryu").replace("jyuuken", "jyuken"))
TECH_N = [(norm(t["romaji"]), t) for t in techs if "redirect" not in t]
def fuzzy(raw, tag):
    """Variant spellings: 'Snake Blood Pact' -> 'Blood Pact'; 'Kamaitachi no Jutsu' -> 'Kamaitachi';
    'Jyuken: Shodan Dachi' -> unique technique containing that text."""
    words = raw.split()
    for k in range(1, len(words)):
        h = best(" ".join(words[k:]), tag_kind[tag])
        if h and len(words) - k >= 2:
            return h
    if tag == "t":
        for c in (raw, re.sub(r" no Jutsu$", "", raw), raw + " no Jutsu"):
            n = norm(c)
            if len(n) < 6:
                continue
            hits = [t for tn, t in TECH_N if tn == n] or [t for tn, t in TECH_N if tn.endswith(n) or n in tn]
            if len({t["id"] for t in hits}) == 1:
                return ("technique", "#" + hits[0]["id"], hits[0]["name"], 1)
    return None

_page_names = {n for n, ts in targets.items() if any(k != "technique" for k, *_ in ts)}
ELEM = [x for x in ("Doton", "Fuuton", "Katon", "Raiton", "Suiton", "Hyouton", "Mokuton") if x in SUBTYPES]
SUB_ANY = [x for x in ELEM if x not in _page_names] + ["Advanced Seal"]
SUB_CTX = [x for x in SUBTYPES if ":" not in x and x not in SUB_ANY]
SUB_RX = re.compile(
    r"(?<![\w-])(?:(" + "|".join(re.escape(x) for x in SUB_ANY) + r")s?(?![\w:-])(?! Proficiency)"
    r"|(" + "|".join(re.escape(x) for x in sorted(SUB_CTX, key=len, reverse=True)) + r")"
    r"(?=(?: (?:ninjutsu|genjutsu|taijutsu|fuinjutsu|chakra control))? (?:techniques?|subtype|jutsu)\b))", re.I)
SUB_BY_LOWER = {k.lower(): v for k, v in SUBTYPES.items()}
_owners = sorted(OWNER_BY_NAME, key=len, reverse=True)
_cats = sorted((v["name"] for v in TAGS.values() if v["kind"] == "category"), key=len, reverse=True)
OWN_RX = re.compile(r"(?<![\w-])(?:(" + "|".join(re.escape(o) for o in _owners) + r")(?: Clan)? (?:Hijutsu|Kinjutsu)s?"
                    r"|(" + "|".join(re.escape(c) for c in _cats) + r"))(?![\w-])")
CAT_BY_NAME = {v["name"]: v for v in TAGS.values() if v["kind"] == "category"}

COND_SKIP = {"Dead", "Stable", "Disabled", "Dying", "Ability Damaged", "Ability Drained", "Invisible"}
COND_HREF = {}
for nm, (h, _) in D20["condition"].items():
    if nm in COND_SKIP:
        continue
    COND_HREF[nm.lower()] = h
COND_RX = re.compile(r"(?<![\w-])(" + "|".join(re.escape(c) for c in sorted(COND_HREF, key=len, reverse=True)) + r")(?![\w-])", re.I)
CITE_RX = re.compile(r"page (\d+) of (?:the |your )?(?:d20 modern )?core rule ?book", re.I)
PHRASE = [(re.compile(r"Awarding Experience Points in chapter 7 of the core rulebook|table 7-8: Experience Points Award of the d20 Modern Core Rulebook", re.I), "Experience Awards"),
          (re.compile(r"equipment chapter of the core rulebook for more details on obtaining licenses", re.I), "Restricted Objects")]
def cite_target(n, before):
    secs = [s for s in D20_SEC if s[0] == n] or [s for s in D20_SEC if s[0] and s[0] < n and n - s[0] <= 2]
    if not secs:
        return None
    sc = lambda sec: sum(w.lower() in before.lower() for w in re.findall(r"[A-Za-z]{5,}", sec[1]))
    pg, nm, h = max(secs, key=sc)
    return h, nm

SELF = [None, None]     # (page href, current merged-section href)
stats = collections.Counter()
unresolved = collections.Counter()

# spelling variants in the book's prerequisite lists, checked by hand
MANUAL = {"Nidan Dachi": "Hyuuga Ryuu: Jyuuken - Nidan Dachi",
          "Epic Technique - Chiyu - Godan Jutsu": "Iryou Ninjutsu: Chiyu - Godan Jutsu",
          "Shinmei Ryu - Raimaken": "Shinmei Ryu - Ken - Raimeiken", "Shinmei Ryu - Zanganken": "Shinmei Ryu - Ken - Zanganken",
          "Shinmei Ryu - Zanmaken": "Shinmei Ryu - Ken - Zanmaken", "Ninpou Wana - Kunai no Waza": "Ninpou: Wana - Kunai Wana",
          "Ninpou Wana - Jou Kunai no Waza": "Ninpou: Wana - Kunai Jouwana", "Ninpou Wana - Shou Kunai no Waza": "Ninpou: Wana - Kunai Shouwana"}
def link_text(text, self_href, seen):
    """Return list of (text, href, title) pieces."""
    spans = []  # (start, end, href, title)
    for m in TAG_RX.finditer(text):
        raw = m.group(1).strip()
        raw = re.sub(r"^(?:[Rr]equires?|and|or|with|[Tt]he)\s+", "", raw)
        raw = re.split(r",\s*| and | or ", raw)[-1].strip()
        kinds = tag_kind[m.group(2)]
        cand = [raw, re.sub(r" \+?\d+$", "", raw), re.sub(r" \([^()]*\)$", "", raw)]
        if m.group(2) == "a":
            cand.append(re.sub(r" \d+$", "", raw))
        hit = None
        for c in cand:
            hit = best(c, kinds) or best(c)
            if hit:
                st = m.start(1) + m.group(1).find(raw)
                spans.append((st, st + len(raw), hit[1], hit[2]))
                stats["tagged-" + m.group(2)] += 1
                break
        if not hit and raw in MANUAL:
            hit = best(MANUAL[raw])
            if hit:
                st = m.start(1) + m.group(1).find(raw)
                spans.append((st, st + len(raw), hit[1], hit[2])); stats["tagged-manual"] += 1
        if not hit:
            hit = fuzzy(raw, m.group(2))
            if hit:
                st = m.start(1) + m.group(1).find(raw)
                spans.append((st, st + len(raw), hit[1], hit[2]))
                stats["tagged-fuzzy-" + m.group(2)] += 1
        if not hit:
            unresolved[f"{raw} ({m.group(2)})"] += 1
    for m in SKILL_RX.finditer(text):
        spans.append((m.start(1), m.end(1), skills[m.group(1)], m.group(1) + " (skill)"))
        stats["skill"] += 1
    for m in SUB_RX.finditer(text):
        g = 1 if m.group(1) else 2
        st = SUB_BY_LOWER.get(m.group(g).lower())
        if st and ("#" + st["id"]) != self_href:
            spans.append((m.start(g), m.end(0) if g == 1 else m.end(g), "#" + st["id"], st["name"] + " techniques"))
            stats["subtype"] += 1
    for m in OWN_RX.finditer(text):
        st = OWNER_BY_NAME.get(m.group(1)) if m.group(1) else CAT_BY_NAME.get(m.group(2))
        if st and ("#" + st["id"]) != self_href:
            spans.append((m.start(), m.end(), "#" + st["id"], st["name"] + " techniques"))
            stats["tag"] += 1
    for m in CITE_RX.finditer(text):
        h = cite_target(int(m.group(1)), text[max(0, m.start() - 80):m.end() + 60])
        if h:
            spans.append((m.start(), m.end(), h[0], h[1] + " (d20 Modern)")); stats["core-cite"] += 1
    for rx, nm in PHRASE:
        for m in rx.finditer(text):
            h = next((s[2] for s in D20_SEC if s[1] == nm), None)
            if h:
                spans.append((m.start(), m.end(), h, nm + " (d20 Modern)")); stats["core-cite"] += 1
    if not (SELF[0] or "").startswith("#conditions"):
        for m in COND_RX.finditer(text):
            h = COND_HREF[m.group(1).lower()]
            if h not in seen and h != SELF[1]:
                spans.append((m.start(), m.end(), h, m.group(1).title() + " (condition)")); stats["condition"] += 1
    for m in GEN_RX.finditer(text):
        hit = best(m.group(1))
        if hit and hit[1] not in seen:
            spans.append((m.start(1), m.end(1), hit[1], hit[2]))
            stats["name-" + hit[0]] += 1
    # resolve overlaps: earliest, then longest
    spans.sort(key=lambda s: (s[0], -(s[1] - s[0])))
    out, pos = [], 0
    for st, en, href, title in spans:
        page_href = SELF[0]
        if st < pos or href in (page_href, SELF[1]) or (href.split("--")[0] == page_href and href not in MERGED_ANCHORS):
            continue
        if href in seen and not text[st:en] in ("",):
            # link each target once per block (tagged/skill refs still link: they're requirements)
            pass
        if st > pos:
            out.append((text[pos:st], None, None))
        out.append((text[st:en], href, title))
        seen.add(href)
        pos = en
    if pos < len(text):
        out.append((text[pos:], None, None))
    return out

def link_segs(segs, self_href):
    seen = set()
    out = []
    for k, (st, txt) in enumerate(segs):
        if st.startswith("L:#"):
            out.append(["", txt, st[2:]]); continue
        if st.startswith("L:"):
            hit = best(st[2:]) or next((("topic", "#" + q["id"]) for q in pages if q["title"] == st[2:]), None)
            if hit and hit[1] != self_href:
                out.append(["", txt, hit[1]]); stats["d20-req"] += 1
            else:
                out.append(["", txt]); unresolved["[[" + st[2:] + "]]"] += 1
            continue
        if k == 0 and "B" in st and txt.strip().endswith(":"):
            out.append([st, txt]); continue      # run-in label of the paragraph itself
        for piece, href, title in link_text(txt, self_href, seen):
            out.append([st, piece, href] if href else [st, piece])
    return out

pages_by_key = {p["key"]: p for p in pages}
CELL_KINDS = {"feat", "class", "technique", "bloodline", "item", "summon", "creature", "epic", "skill"}
for p in pages:
    me = "#" + p["id"]
    SELF[0], SELF[1] = me, None
    for b in p["blocks"]:
        if b["t"] == "h" and b.get("merged"):
            SELF[1] = "#" + b["id"]
        if b["t"] == "index":
            b["links"] = [[pages_by_key[k]["title"], KEY_HREF[k]] for k in b.pop("keys")]
        if b["t"] == "p":
            b["segs"] = link_segs(b["segs"], me)
        elif b["t"] in ("aside", "note"):
            b["segs"] = link_segs([["", b.pop("text")]], me)
        elif b["t"] == "plain":
            for it in b["items"]:
                it["segs"] = link_segs(it["segs"], me)
        elif b["t"] == "table":
            for r in b["rows"]:
                cells = []
                for c in r["c"]:
                    nm = c.strip() if c else ""
                    hit = None
                    if nm and not r["h"] and 3 <= len(nm) < 50:
                        if p["chapter"] in (6, 15):
                            hit = best(nm, ("feat", "epic"))       # the feat lists: names are unambiguous here
                        if not hit and nm not in STOP and nm not in CORE:
                            hit = best(nm)
                    if hit and hit[0] not in CELL_KINDS:
                        hit = None
                    if hit and "#" + hit[1].lstrip("#") != me and hit[1] != me:
                        cells.append([["", c, hit[1]]]); stats["cell-exact"] += 1
                    else:
                        cells.append(link_segs([["B" if r["h"] else "", c]], me) if c else [])
                r["c"] = cells

for t in techs:
    me = "#" + t["id"]
    SELF[0], SELF[1] = me, None
    if "redirect" in t:
        tgt = re.sub(r"^See\s+|\s+technique\.?$|\.$", "", t["redirect"])
        h = best(tgt, ("technique",))
        t["see"] = [tgt, h[1] if h else None]
        continue
    t["req_segs"] = link_segs([["", t["requires"]]], me) if t.get("requires") else []
    lead = (t.get("requires") or "").split(";")[0]
    if t.get("subtypes") and lead and t["req_segs"] and len(t["req_segs"][0]) == 2 and t["req_segs"][0][1].startswith(lead):
        first = t["req_segs"].pop(0)[1]
        pieces, pos = [], 0
        for sid in t["subtypes"]:
            st = next(v for v in SUBTYPES.values() if v["id"] == sid)
            nm = st["name"].split(": ")[-1]
            k = first.find(nm, pos) if nm in first else first.find({"Hyouton": "Hyoton"}.get(nm, nm), pos)
            if k < 0 or k >= len(lead):
                continue
            ln = len(nm) if first.startswith(nm, k) else len({"Hyouton": "Hyoton"}.get(nm, nm))
            if k > pos: pieces.append(["", first[pos:k]])
            pieces.append(["", first[k:k + ln], "#" + sid]); pos = k + ln
        if pos < len(first): pieces.append(["", first[pos:]])
        t["req_segs"] = pieces + t["req_segs"]
    t["body_segs"] = [link_segs([["", p]], me) for p in t["body"]]

# pages centred on one subtype get the list (inline table when short, a link box otherwise)
SUB_PAGES = {"Advanced Seal Proficiency": "Advanced Seal", "Hyouton": "Hyouton", "Mokuton": "Mokuton",
             "Medical Specialist": "Medical", "Shadow Arts": "Shadow"}
for p in pages:
    lab = SUB_PAGES.get(clean(p["title"]))
    if lab and lab in SUBTYPES:
        p["blocks"].append({"t": "subtype", "sub": SUBTYPES[lab]["id"]})
        print("subtype box:", p["title"], "->", lab)
    bl = p["blocks"]
    for i in range(len(bl) - 1, -1, -1):      # merged sections: box at the end of that section
        b = bl[i]
        if b["t"] == "h" and b.get("merged") and SUB_PAGES.get(clean(b["text"])) in SUBTYPES:
            j = next((q for q in range(i + 1, len(bl)) if bl[q]["t"] == "h" and bl[q].get("merged")), len(bl))
            bl.insert(j, {"t": "subtype", "sub": SUBTYPES[SUB_PAGES[clean(b["text"])]]["id"]})
            print("subtype box:", p["title"], "/", b["text"])
def owner_for(title):
    c = clean(title)
    c = re.sub(r"^\"[^\"]*\"\s*", "", c)
    for cand in (c, re.sub(r" Clan$", "", c)):
        if cand in OWNER_BY_NAME:
            return OWNER_BY_NAME[cand]
    return None
for p in pages:
    if p["chapter"] not in (4, 12, 0, 1):
        continue
    bl = p["blocks"]
    st = owner_for(p["title"]) if p["chapter"] == 12 else None
    if st:
        bl.append({"t": "subtype", "sub": st["id"]}); print("tag box:", p["title"], "->", st["name"])
    for i in range(len(bl) - 1, -1, -1):
        b = bl[i]
        if b["t"] == "h" and b.get("merged") and owner_for(b["text"]):
            st = owner_for(b["text"])
            j = next((q for q in range(i + 1, len(bl)) if bl[q]["t"] == "h" and bl[q].get("merged")), len(bl))
            bl.insert(j, {"t": "subtype", "sub": st["id"]}); print("tag box:", p["title"], "/", b["text"], "->", st["name"])
for p in pages:
    if ALIAS.get(p["id"]):
        del ALIAS[p["id"]]
json.dump(ALIAS, open("/home/claude/work/aliases.json", "w"))
json.dump(pages, open("/home/claude/work/pages_linked.json", "w"), ensure_ascii=False)
json.dump(techs, open("/home/claude/work/tech_linked.json", "w"), ensure_ascii=False)
print("links:", sum(stats.values()), dict(stats.most_common()))
print("unresolved tagged refs:", sum(unresolved.values()), len(unresolved))
print(unresolved.most_common(60))
json.dump(list(SUBTYPES.values()) + list(TAGS.values()), open("/home/claude/work/subtypes.json", "w"), ensure_ascii=False)
json.dump(targets, open("/home/claude/work/targets.json", "w"), ensure_ascii=False)
