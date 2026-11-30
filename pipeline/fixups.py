"""Hand fixes for tables the PDF extraction got wrong, checked against the PDF pages.
Runs after merge.py, before integrate.py."""
import json, re

PATH = "/home/claude/work/pages_merged.json"
pages = json.load(open(PATH))
row = lambda *c, h=False: {"h": h, "c": list(c)}

def merge_wrapped(rows):
    """Rows whose number cells are empty continue the row above (two-column mission tables)."""
    out = []
    for r in rows:
        c = r["c"]
        if out and not r["h"] and len(c) == 4 and not c[0].strip() and not c[2].strip():
            p = out[-1]["c"]
            p[1] = (p[1] + " " + c[1]).strip(); p[3] = (p[3] + " " + c[3]).strip()
        else:
            out.append(r)
    return out

q = next(p for p in pages if p["title"] == "Quests and Events")
bl = q["blocks"]
tables = [i for i, b in enumerate(bl) if b["t"] == "table"]

# 1. mission cost table (p. 973)
i = next(i for i in tables if bl[i]["rows"][0]["c"][:2] == ["Mission Rank", "Cost"])
bl[i]["rows"] = [row("Mission Rank", "Cost", h=True), row("D-Rank*", "13"), row("C-Rank*", "16"), row("B-Rank*", "25"), row("A-Rank*", "30"),
                 row("Additional time", "", h=True), row("Per day**", "0.5"), row("Per week", "+2"), row("Per month", "+4"),
                 row("Per additional ninja", "+2")]
bl.insert(i + 1, {"t": "note", "text": "* These modifiers do not stack; they act as a base price for each mission. Choose one of the four. "
                                      "** Round up when the time comes to make the total."})

# 2. D-Rank missions: the right-hand roll range got glued into the left-hand text
def find_table(first_cells):
    return next(k for k, b in enumerate(bl) if b["t"] == "table" and b["rows"][0]["c"][:len(first_cells)] == first_cells)
i = find_table(["D%", "Mission D%", "Mission"])
new = [row("D%", "Mission", "D%", "Mission", h=True)]
for r in bl[i]["rows"][1:]:
    a, mid, right = r["c"]
    m = re.match(r"^(.*?)\s*(\d{1,2}-\d{1,3})\s*(.*)$", mid)
    new.append(row(a, (m.group(1) + " " + m.group(3)).strip(), m.group(2), right))
bl[i]["rows"] = new

# 3. C-Rank and A-Rank: join wrapped lines
for k, b in enumerate(bl):
    if b["t"] == "table" and b["rows"][0]["c"] == ["D20", "Mission", "D20", "Mission"]:
        b["rows"] = merge_wrapped(b["rows"])

# 4. B-Rank: missions 17-20 were split into a stray table under the A-Rank heading
bt = next(b for b in bl if b["t"] == "table" and b["rows"][0]["c"] == ["D20", "Mission", "D20", "Mission"]
          and any(r["c"][0] == "7" and r["c"][2] == "" for r in b["rows"]))
si = next(k for k, b in enumerate(bl) if b["t"] == "table" and b["rows"][0]["c"] == ["17", ""])
right = {"17": "The client's heir is dying, and the only cure available can only be found in enemy territory; retrieve it in time before all is lost",
         "18": "A long thought extinct animal has been spotted in the wilds; retrieve it before the many others hunting party do",
         "19": "A man needs to have his brother incapacitated so that he alone can inherit his father's business",
         "20": "Assassinate the child of a prominent political figure and make it pass as an accident."}
stray = " ".join(r["c"][1] for r in bl[si]["rows"])
assert all(v.split()[0] in stray for v in right.values()), stray
for r in bt["rows"]:
    if r["c"][0] in ("7", "8", "9", "10"):
        n = str(int(r["c"][0]) + 10); r["c"][2], r["c"][3] = n, right[n]
del bl[si]

# 5. Advanced/prestige class level tables: rebuilt from word positions in the PDF (class_tables.py),
#    because wrapped "Special" text and page breaks scrambled the columns. Continuation fragments are dropped.
import class_tables
LVL = re.compile(r"^\d+(st|nd|rd|th)$")
replaced = []
for cap, (pgs, hdr, rows) in class_tables.all_tables().items():
    name = cap[len("TABLE: THE "):].title().replace("'S", "'s")
    pg = next((q for q in pages if q["title"].lower() == name.lower()), None)
    if not pg: print("no page for", name); continue
    b = pg["blocks"]
    k = next((k for k, x in enumerate(b) if x["t"] == "table" and x["rows"] and (x["rows"][0]["c"][:2] == ["Level", "Base Attack Bonus"]
                                                   or (x["rows"][0]["c"][0] == "1st" and len(x["rows"][0]["c"]) >= 7))), None)
    if k is None: print("no table on", name); continue
    b[k]["rows"] = [row(*hdr, h=True)] + [row(*r) for r in rows]
    def stray(x):   # leftover pieces of the old table: level-row tables, or level rows flattened into paragraphs
        if x["t"] == "table" and x["rows"] and isinstance(x["rows"][0]["c"][0], str):
            return bool(LVL.match(x["rows"][0]["c"][0].strip()))
        if x["t"] == "p" and len(x["segs"]) == 1:
            return bool(re.match(r"^\d+(st|nd|rd|th) [+\-−–]\d", x["segs"][0][1]))
        return False
    while k + 1 < len(b) and stray(b[k + 1]):
        del b[k + 1]
    replaced.append(name)
print("class tables rebuilt:", len(replaced))

# 6. Hand-checked tables (PDF pages 12, 15, 41, 989, 795)
def tables_where(pred):
    for q in pages:
        for k, x in enumerate(q["blocks"]):
            if x["t"] == "table" and x["rows"] and pred(x["rows"][0]["c"]):
                yield q, k, x
ORD = lambda n: f"{n}{'st' if n == 1 else 'nd' if n == 2 else 'rd' if n == 3 else 'th'}"
# Chakra bonus by Con score and level: rebuilt; values follow Con modifier x level (book misprints 80 as 70 at 20-21/16th)
for q, k, x in list(tables_where(lambda h: h[0] == "Ability Score" and any("10th11th" in c for c in h))):
    rows = [row("Con score", *[ORD(n) for n in range(1, 21)], h=True), row("11 or less", *["—"] * 20)]
    for m in range(1, 16):
        lo = 10 + 2 * m
        rows.append(row(f"{lo}-{lo + 1}", *[str(m * n) for n in range(1, 21)]))
    x["rows"] = rows
    q["blocks"].insert(k + 1, {"t": "note", "text": "Bonus chakra by Constitution score (rows) and character level or Hit Dice (columns). "
                                                     "The printed book shows 70 for a score of 20-21 at 16th level; the rule (Con modifier × level) gives 80, used here."})
# Chakra Nature: the two "against" columns were merged
for q, k, x in tables_where(lambda h: h[:2] == ["Chakra Nature", "Weak Strong against² against²"]):
    new = [row("Chakra Nature", "Weak against²", "Strong against²", "Descriptor", h=True)]
    for r in x["rows"][1:]:
        a, b = r["c"][1].split(" ", 1)
        new.append(row(r["c"][0], a, b, r["c"][2]))
    x["rows"] = new
# Nonhuman Heroes: skill points per level, "3+Int | modifier" split
for q, k, x in tables_where(lambda h: h[:2] == ["Class Basic Classes", ""]):
    new = [row("Class", "Skill points: Human", "Skill points: Shinobi races", h=True)]
    for r in x["rows"][1:]:
        c = r["c"]
        if c[1] == "": new.append(row(c[0], "", "", h=True))
        else: new.append(row(c[0], c[1] + " modifier", c[3] + " modifier"))
    x["rows"] = new
# Epic chakra signatures
for q, k, x in tables_where(lambda h: h[0] == "Source" and "Epic Chakra Legendary" in h):
    x["rows"] = [row("Source", "Legendary", "Godlike", h=True), row("Chakra Signature (Chakra Pool)", "150-299", "300 or higher")]
# Satetsu weapon size: "Hardness and | Hit Points" is one column
for q, k, x in tables_where(lambda h: h[:3] == ["Weapon Size", "Damage", "Satetsu"]):
    hdr = [c for c in x["rows"][0]["c"] if c]
    for r in x["rows"][1:]:
        c = [v for v in r["c"]]
        r["c"] = c[:3] + [" ".join(v for v in c[3:] if v)]
    x["rows"][0]["c"] = ["Weapon Size", "Damage", "Satetsu", "Hardness and Hit Points"]

# Snake speeds: "20 20" | "ft., climb 20 ft., swim ft." (two speeds interleaved)
for q, k, x in tables_where(lambda h: h[-2:] == ["", "Speed"] and h[:2] == ["Rank", "Size"]):
    if not all(re.fullmatch(r"\d+ \d+", r["c"][-2]) for r in x["rows"][1:]): continue
    for r in x["rows"][1:]:
        a, b = r["c"][-2].split()
        r["c"] = r["c"][:-2] + [f"{a} " + r["c"][-1].replace("swim ft.", f"swim {b} ft.")]
    x["rows"][0]["c"] = x["rows"][0]["c"][:-2] + ["Speed"]

# Hivemind Champion (stat line wrapped into a second header row)
for q, k, x in list(tables_where(lambda h: h[:5] == ["Rank", "Size", "Hit Dice", "", "(hp)"] and h[5:] == [""] * (len(h) - 5))):
    r1, r2 = x["rows"][1]["c"], x["rows"][3]["c"]
    x["rows"] = [row("Rank", "Size", "Hit Dice (hp)", "Str", "Dex", "Con", "Int", "Wis", "Cha", "Bonus Feat", "Speed", h=True),
                 row(r1[0], r1[1], f"{r1[2]} {r1[3]} {r1[4]}", *r2[5:11], "Improved Natural Attack (sting)", f"{r2[13]} {r2[14]}")]

# 7. Generic: values split across an empty-header column ("40 | ft.", "2d12+10 | (21 | hp)")
import colrepair
n_rep = 0
for q in pages:
    for x in q["blocks"]:
        if x["t"] == "table":
            x["rows"], log = colrepair.repair(x["rows"])
            n_rep += bool(log)
print("split-column tables repaired:", n_rep)
# after the generic pass: Hivemind Champion defense line wrapped over three cells
for q, k, x in list(tables_where(lambda h: h == ["Rank", "Initiative", "", "Defense", "", "Special Abilities"])):
    for r in x["rows"][1:]:
        c = r["c"]; r["c"] = [c[0], c[1], " ".join(v for v in c[2:5] if v), c[5]]
    x["rows"][0]["c"] = ["Rank", "Initiative", "Defense", "Special Abilities"]


# 8. Seal tier lines ("Minor (Lv 6) DC 16   Epic (Lv 21) DC 42") came out as 2-3 row headerless table fragments,
#    often missing values. Replace each with one line rebuilt from the PDF, matched in reading order.
TIER = r"(?:Minor|Lesser|Least|Superior|Greater|Epic|Advanced|Legendary)"
_tier = re.compile(TIER + r" \(Lv \d+\)")
_L = class_tables.L
runs, prev = [], None
for idx, r in enumerate(_L):
    t = " ".join(w["t"] for w in r["w"])
    if _tier.match(t):
        if prev == idx - 1: runs[-1].append(t)
        else: runs.append([t])
        prev = idx
used, n_seal = 0, 0
for q in pages:
    b = q["blocks"]
    for k, x in enumerate(b):
        if x["t"] != "table" or not x["rows"] or not all(isinstance(c, str) for r in x["rows"] for c in r["c"]): continue
        c0 = x["rows"][0]["c"][0]
        if not _tier.fullmatch(c0): continue
        firsts = [r["c"][0] for r in x["rows"]]
        j = next((j for j in range(used, len(runs)) if all(any(ln.startswith(f) for ln in runs[j]) for f in firsts if f)), None)
        if j is None: print("seal line not found:", q["title"], firsts); continue
        used = j + 1
        items = re.findall(r"(" + TIER + r" \(Lv (\d+)\)\s+(?:[+\-]\d+ )?DC \d+)", " ".join(runs[j]))
        items = sorted(items, key=lambda m: int(m[1]))
        b[k] = {"t": "p", "segs": [["", " · ".join(m[0] for m in items)]]}
        n_seal += 1
print("seal tier lines rebuilt:", n_seal)

# 9. Book p. 1103-1106: Table 16-2 (Movement and Distance) sat in a side column beside the Peacemaker stat blocks and
#    was shuffled into them. Rebuild the table on the Movement page and repair the Commander and Recruit stat blocks.
law = next(q for q in pages if q["title"].startswith("Shinobi and the Law"))
mov = next(q for q in pages if q["title"] == "Movement")
lb = law["blocks"]
txt = lambda x: "".join(s[1] for s in x.get("segs", []))
ci = next(k for k, x in enumerate(lb) if x["t"] == "p" and txt(x).startswith("Peacemaker Commander"))
lb[ci]["segs"] = [s for s in lb[ci]["segs"] if "TABLE 16-2" not in s[1]]
assert txt(lb[ci]).rstrip().endswith("Str 16,") and txt(lb[ci + 2]).startswith("Dex 13, Con 14")
lb[ci]["segs"][-1][1] = lb[ci]["segs"][-1][1].rstrip() + " " + txt(lb[ci + 2])
del lb[ci + 1:ci + 3]
ri = next(k for k, x in enumerate(lb) if x["t"] == "h" and x["text"].startswith("Peacemaker Recruit"))
body = txt(lb[ri + 1]).replace(" One Day (Overland)", "").replace("+2 Walk 12 miles 16 miles 24 miles 32 miles armor)", "+2 armor)")
end = next(k for k in range(ri + 2, len(lb)) if lb[k]["t"] == "p" and txt(lb[k]).startswith("+1, Will +0"))
body = (body.rstrip() + " " + txt(lb[end])).replace("  ", " ")
assert "Walk" not in body and "Ref +1, Will +0" in body, body
lb[ri:end + 1] = [{"t": "p", "segs": [["B", lb[ri]["text"]], ["", " " + body.strip()]]}]
F = lambda *v: [f"{x} ft." for x in v]
M = lambda *v: [f"{x} miles" if x != "—" else "—" for x in v]
t162 = [row("", "Speed 15 feet", "20 feet", "30 feet", "40 feet", h=True),
        row("One Round (Tactical)¹", "", "", "", "", h=True),
        row("Walk", *F(15, 20, 30, 40)), row("Hustle", *F(30, 40, 60, 80)), row("Land Hop", *F(45, 60, 90, 120)),
        row("Run (x3)", *F(45, 60, 90, 120)), row("Run (x4)", *F(60, 80, 120, 160)), row("Run (x5)", *F(75, 100, 150, 200)),
        row("One Minute (Local)", "", "", "", "", h=True),
        row("Walk", *F(150, 200, 300, 400)), row("Hustle", *F(300, 400, 600, 800)), row("Land Hop", *F(450, 600, 900, "1,200")),
        row("Run (x3)", *F(450, 600, 900, "1,200")), row("Run (x4)", *F(600, 800, "1,200", "1,600")), row("Run (x5)", *F(750, "1,000", "1,500", "2,000")),
        row("One Hour (Overland)", "", "", "", "", h=True),
        row("Walk", *M("1-1/2", 2, 3, 4)), row("Hustle", *M(3, 4, 6, 8)), row("Land Hop", *M("4-1/2", 6, 9, 12)), row("Run", *["—"] * 4),
        row("One Day (Overland)", "", "", "", "", h=True),
        row("Walk", *M(12, 16, 24, 32)), row("Hustle", *["—"] * 4), row("Land Hop", *["—"] * 4), row("Run", *["—"] * 4)]
mb = mov["blocks"]
mi = next(k for k, x in enumerate(mb) if x["t"] == "p" and txt(x).startswith("Modes of Movement"))
mb[mi + 1:mi + 1] = [{"t": "caption", "text": "TABLE 16-2: MOVEMENT AND DISTANCE"}, {"t": "table", "rows": t162},
                     {"t": "note", "text": "1 Tactical movement is often measured in squares on the battle grid rather than feet."}]
# Table 16-3: its caption and the paragraph beside it were swept into a junk table
ji = next(k for k, x in enumerate(mb) if x["t"] == "table" and x["rows"][0]["c"][:2] == ["Characters", "covering"])
assert txt(mb[ji + 1]).startswith("overland movement.")
mb[ji + 1]["segs"][0][1] = "Characters covering long distances cross-country use " + mb[ji + 1]["segs"][0][1]
del mb[ji]
ti = next(k for k, x in enumerate(mb) if x["t"] == "table" and x["rows"][0]["c"][0] == "Terrain")
mb[ti]["rows"][0]["c"] = ["Terrain", "Highway", "Road or Trail", "Trackless"]
mb.insert(ti, {"t": "caption", "text": "TABLE 16-3: TERRAIN AND OVERLAND MOVEMENT"})
print("movement tables fixed")

# 10. Skills chapter tables
import pos_tables
# Craft (chemical) poisons, book p. 81: Name/Type and Initial/Secondary columns were merged
for q, k, x in list(tables_where(lambda h: h[:2] == ["Name Type", "Save DC"])):
    rows = pos_tables.extract([(81, 425, 698)], [160, 196, 218, 280, 345, 385, 425, 450, 476])
    x["rows"] = [row("Name", "Type", "Save DC", "Initial Damage", "Secondary Damage", "Purchase DC", "Material Cost", "Craft DC", "Time", "Restriction", h=True)] \
              + [row(*c) for g, c in rows]
# Craft (pharmaceutical) shinobi drugs, book p. 84-85: XP/Prep. Time and damage columns were merged
for q, k, x in list(tables_where(lambda h: h[:3] == ["Name", "Material Cost", "XP Cost"])):
    rows = pos_tables.extract([(84, 310, 720), (85, 60, 252)], [214, 252, 283, 310, 345, 373, 395, 445, 487], group_x=93)
    x["rows"] = [row("Name", "Material Cost", "XP Cost", "Prep. Time", "Brewing Time", "Craft DC", "Save DC", "Initial Damage", "Secondary Damage", "Res", h=True)] \
              + [row(*c, h=g) if not g else row(c[0], *[""] * 9, h=True) for g, c in rows]
# Jump: two side-by-side halves of the High Jump table were merged into one
for q, k, x in list(tables_where(lambda h: h[:2] == ["High Jump", "Height DC¹"])):
    x["rows"] = [row("High jump height", "DC¹", h=True)] + [row(f"{n} foot" if n == 1 else f"{n} feet", str(2 + 2 * n)) for n in range(1, 9)]
# Two-column DC tables (Treat Injury, Tumble): wrapped text became extra half-empty rows
for q in pages:
    for x in q["blocks"]:
        if x["t"] != "table" or len(x["rows"][0]["c"]) != 2 or not all(isinstance(c, str) for r in x["rows"] for c in r["c"]): continue
        out = []
        for r in x["rows"]:
            a, b = r["c"]
            if out and not r["h"] and not out[-1]["h"]:
                pa, pb = out[-1]["c"]
                if a and not b and a[0].islower() and pb:            # "Unconscious, sedated," / "paralyzed or dead"
                    out[-1]["c"][0] = pa + " " + a; continue
                if not a and b and pa:                                 # Tumble: task text wrapped with empty DC
                    out[-1]["c"][1] = pb + " " + b; continue
            out.append(r)
        x["rows"] = out

# 11. Equipment chapter tables
eq = lambda t: next(q for q in pages if q["title"] == t and q["chapter"] == 7)
def tbl(q, pred):
    return next(x for x in q["blocks"] if x["t"] == "table" and x["rows"] and pred([c if isinstance(c, str) else "" for c in x["rows"][0]["c"]]))
# General Equipment: section name "Books and Reference" was glued into the first header cell
x = tbl(eq("General Equipment"), lambda h: h[0].startswith("Object Books"))
x["rows"][0]["c"] = ["Object", "Size", "Weight", "Purchase DC", "Restriction"]
x["rows"].insert(1, row("Books and Reference", "", "", "", "", h=True))
# Weapons by size: a stray first row held "Creature Size"
x = tbl(eq("Weapons"), lambda h: h[5:7] == ["Creature", "Size"])
del x["rows"][0]
x["rows"][0]["c"][0] = "Example weapon (damage) by creature size"
# Weapons: name and damage share the first column; section headings spread over cells
x = tbl(eq("Weapons"), lambda h: h[:2] == ["Weapon Damage", "Critical"])
DMG = re.compile(r"^(.*?)\s+((?:\d+d\d+|\d+)\*?(?:/\d+d\d+\*?)?|—|\*|Special|Varies)$")
new = [row("Weapon", "Damage", "Critical", "Damage Type", "Range Increment", "Weight", "Size", "Purchase DC", "Restriction", h=True)]
for r in x["rows"][1:]:
    c = r["c"]
    if r["h"] or not any(c[1:]):
        new.append(row(" ".join(v for v in c if v), *[""] * 8, h=True)); continue
    m = DMG.match(c[0])
    name, dmg = (m.group(1), m.group(2)) if m else (c[0], "")
    new.append(row(name, dmg, *c[1:]))
x["rows"] = new
# Explosives: Damage Type / Burst Radius / Reflex DC were merged into one column (book p. 155)
x = tbl(eq("Explosives"), lambda h: h[0] == "Explosive")
rows = pos_tables.extract([(155, 458, 612)], [175, 215, 252, 284, 320, 365, 402, 432, 476], group_x=93)
x["rows"] = [row("Explosive", "Damage", "Damage Type", "Burst Radius", "Reflex DC", "Range Increment", "Weight", "Size", "Purchase DC", "Restriction", h=True)] \
          + [row(c[0], *[""] * 9, h=True) if g else row(*c) for g, c in rows]
# Armors: header words split across columns, section row split, wrapped armor name
x = tbl(eq("Armors"), lambda h: h[:2] == ["Armor", "Type"])
x["rows"][0]["c"] = ["Armor", "Type", "Armor Bonus", "Nonprof. Bonus", "Maximum Dex Bonus", "Armor Penalty", "Speed (30 feet)", "Weight", "Purchase DC", "Restriction"]
out = []
for r in x["rows"]:
    c = r["c"]
    if c[:2] == ["Enhancement", "Seals"] and not any(c[2:]):
        out.append(row("Enhancement Seals", *[""] * 9, h=True)); continue
    if out and not r["h"] and c[0] and c[0][0].islower() and not any(c[1:]):
        out[-1]["c"][0] += " " + c[0]; continue
    out.append(r)
x["rows"] = out
# Vehicles: "265 | (26)" speed and "+1 | (Lic)" restriction split into unlabeled columns
for q in pages:
    for x in q["blocks"]:
        if x["t"] == "table" and x["rows"] and x["rows"][0]["c"][5:8] == ["Man", "", "Top Speed"]:
            for r in x["rows"]:
                c = r["c"]
                if r["h"] and c[0] and not any(c[1:]):
                    r["c"] = c[:13]; continue
                r["c"] = c[:6] + [" ".join(v for v in c[6:8] if v)] + c[8:13] + [" ".join(v for v in c[13:15] if v)]
            x["rows"][0]["c"] = x["rows"][0]["c"][:6] + ["Top Speed"] + x["rows"][0]["c"][7:12] + ["Restriction"]

# 12. Shinobi Skills (book p. 22-26): sidebar text spliced into the intro, Chakra Signature table merged with the
#     paragraph beside it, and the two side-by-side halves of the tenketsu table.
ss = next(q for q in pages if q["title"] == "Shinobi Skills")
sb = ss["blocks"]
assert txt(sb[1]).endswith("described in at the rate specified in the monster") and sb[2]["t"] == "aside"
sb[1]["segs"] = [["", "Although they may not often come into play, these are also critical elements of the Naruto d20 system, "
                      "and are described in detail below."]]
sb[2]["text"] = sb[2]["text"].rstrip() + " at the rate specified in the monster entry. See Friends and Foes - Special Qualities for details."
assert sb[3]["t"] == "table" and sb[3]["rows"][0]["c"][:2] == ["detail", "below."]
del sb[3]
si = next(k for k, x in enumerate(sb) if x["t"] == "table" and x["rows"][0]["c"] == ["", "Source's Strength"])
lead = " ".join(r["c"][0] for r in sb[si]["rows"][1:])            # "Chakra Signature: The source of this Chakra comes ..."
assert lead.startswith("Chakra Signature:") and sb[si + 1]["t"] == "p"
sig = {"t": "table", "rows": [row("Source", "Faint", "Moderate", "Strong", "Overwhelming", h=True),
                              row("Chakra Activity", "5 or less", "6-15", "16-25", "26 or higher"),
                              row("Chakra Signature", "10 or less", "11 to 50", "51 to 99", "100 or higher")]}
body = sb[si + 1]["segs"]
sb[si:si + 2] = [{"t": "caption", "text": "SOURCE'S STRENGTH"}, sig,
                 {"t": "p", "segs": [["I", "Chakra Signature:"], ["", " " + lead[len("Chakra Signature:"):].strip() + " " + body[0][1]]] + body[1:]}]
ti = next(k for k, x in enumerate(sb) if x["t"] == "table" and x["rows"][0]["c"][:1] == ["Tenketsu Damage"] and len(x["rows"][0]["c"]) == 8)
t = sb[ti]["rows"]
left = [r["c"][:4] for r in t[1:] if r["c"][0]]
right = [r["c"][4:] for r in t[1:] if r["c"][4]]
sb[ti]["rows"] = [row(*t[0]["c"][:4], h=True)] + [row(*c) for c in left + right]

json.dump(pages, open(PATH, "w"), ensure_ascii=False)
print("fixups applied")
