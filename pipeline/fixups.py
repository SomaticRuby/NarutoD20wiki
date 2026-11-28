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

json.dump(pages, open(PATH, "w"), ensure_ascii=False)
print("fixups applied")
