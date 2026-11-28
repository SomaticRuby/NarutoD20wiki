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

json.dump(pages, open(PATH, "w"), ensure_ascii=False)
print("fixups applied")
