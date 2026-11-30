"""Add the supplement pages (supp/pages_supp.json) to pages_merged.json. Runs after integrate.py, before linker.py.
Feats in chapter 6 are slotted in alphabetically among the core feats; everything else follows the core pages of its chapter."""
import json, re
W = "/home/claude/work"
PATH = f"{W}/pages_merged.json"
pages = [p for p in json.load(open(PATH)) if not p.get("src")]
supp = json.load(open(f"{W}/supp/pages_supp.json"))
key = max(p["key"] for p in pages) + 1
for p in supp:
    p["key"] = key; key += 1
    p.pop("sec", None); p.pop("_syn", None)
sortkey = lambda t: re.sub(r"[^a-z0-9 ]", "", t.lower())
feats = [p for p in supp if p["chapter"] == 6 and p.get("kind") == "feat"]
rest = [p for p in supp if p not in feats]
for f in feats:
    idx = [k for k, p in enumerate(pages) if p["chapter"] == 6 and p["level"] != "chapter"]
    at = next((k for k in idx if sortkey(pages[k]["title"]) > sortkey(f["title"])), idx[-1] + 1)
    pages.insert(at, f)
pages += rest
json.dump(pages, open(PATH, "w"), ensure_ascii=False)
print(len(supp), "supplement pages added")
