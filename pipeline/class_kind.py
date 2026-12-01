"""Mark each class page in chapter 9 as an advanced or prestige class, from its own text
("The following information pertains to the X advanced/prestige class"). Adds "ck" to the page.
Runs after link_fixes.py; safe to re-run."""
import json, re
F = "/home/claude/site/pages.json"
P = json.load(open(F))
T = lambda b: b.get("text") or "".join(s[1] for s in b.get("segs", []))
n = {}
for p in P:
    if p["c"] != 9: continue
    txt = " ".join(T(b) for b in p["b"])
    m = re.search(r"pertains to the .{0,60}?\b(advanced|prestige)\b", txt, re.I)
    if not m:
        p.pop("ck", None); continue
    p["ck"] = m.group(1).capitalize() + " class"
    n[p["ck"]] = n.get(p["ck"], 0) + 1
with open(F, "w") as f:
    f.write("[\n" + ",\n".join(json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in P) + "\n]")
print("class kinds:", n)
