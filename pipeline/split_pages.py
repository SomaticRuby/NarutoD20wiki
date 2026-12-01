"""Split pages that hold two classes. Portfolio of Prestige I prints the Grand Scholar advanced class
straight after the Berserker, so the extraction put it on the Berserker page. Runs right after
export_site.py; safe to re-run."""
import json, re
SITE = "/home/claude/site/"
SPLITS = [  # (page id, heading id where the second class starts, new page id, title, book page)
    ("berserker", "berserker--grand-scholar", "grand-scholar", "Grand Scholar", 8),
]
P = json.load(open(SITE + "pages.json")); T = json.load(open(SITE + "techniques.json"))
remap = {}
for pid, hid, nid, title, pg in SPLITS:
    if any(p["id"] == nid for p in P): continue
    i = next(k for k, p in enumerate(P) if p["id"] == pid); p = P[i]
    j = next(k for k, b in enumerate(p["b"]) if b.get("id") == hid)
    moved, p["b"] = p["b"][j + 1:], p["b"][:j]
    remap["#" + hid] = "#" + nid
    for b in moved:
        if b.get("id", "").startswith(pid + "--"):
            new = nid + "--" + b["id"][len(pid) + 2:]; remap["#" + b["id"]] = "#" + new; b["id"] = new
    np = {"id": nid, "c": p["c"], "t": title, "pg": pg, "lv": p["lv"], "b": moved}
    if p.get("src"): np["src"] = p["src"]
    P.insert(i + 1, np)
    # anchors that now exist on both pages (Class Information, Hit Die...) keep the first class's meaning
    keep = {b["id"] for b in p["b"] if b.get("id")}
    for k in list(remap):
        if k[1:] in keep: del remap[k]
    remap["#" + hid] = "#" + nid
def fix(o):
    if isinstance(o, list):
        if len(o) >= 3 and isinstance(o[0], str) and isinstance(o[2], str) and o[2] in remap: o[2] = remap[o[2]]
        for x in o: fix(x)
    elif isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and v in remap and k in ("h", "see", "href"): o[k] = remap[v]
            else: fix(v)
fix(P); fix(T)
def dump(path, items):
    with open(path, "w") as f: f.write("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in items) + "\n]")
dump(SITE + "pages.json", P); dump(SITE + "techniques.json", T)
print("split pages:", [s[2] for s in SPLITS], "| links remapped:", len(remap))
