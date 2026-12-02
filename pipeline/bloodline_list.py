"""Add an "Options" table to the Advanced Bloodline feat page, listing every bloodline the feat can be taken for
(each one links to its own page). Names come from each bloodline page's own "Feats: Advanced Bloodline (...)" line.
Runs after class_kind.py; safe to re-run."""
import json
F = "/home/claude/site/pages.json"
P = json.load(open(F))
# (page id, name used in the feat, clan or origin as the book's text says, anything else the feat line requires)
OPT = [
 ("byakugan-doujutsu","Byakugan","Hyuuga clan",""),
 ("child-of-the-wild","Child of the Wild","Hunters; ANBU and hunter-nin",""),
 ("dairiki","Dairiki","Hidden Village of Stone (first Tsuchikage)",""),
 ("doukagan-doujutsu","Doukagan","Fujiwara clan",""),
 ("fortify","Fortify","Ishimaru clan",""),
 ("gumoshin","Gumoshin","Gumoshin clan","The book's feat line spells it “Gumoushin”"),
 ("hiraishin","Hiraishin","Dattoumaru clan",""),
 ("hyouma","Hyouma","Himashin clan",""),
 ("kamitora","Kamitora","Soushi clan","Craft Sealed Item"),
 ("katsugan-doujutsu","Katsugan","ANBU and hunter-nin",""),
 ("keirigan-doujutsu","Keirigan","",""),
 ("koimeigan-doujutsu","Koimeigan","",""),
 ("kyuushou-kousei","Kyuushou Kousei","",""),
 ("medusa-eye-doujutsu","Medusa Eye","",""),
 ("red-eyes","Red Eyes","Mibu clan","Or True Red Eyes"),
 ("reikyou","Reikyou","Imagawa clan","Improved Chakra Pool"),
 ("satori-optional-bloodline","Satori","Optional bloodline",""),
 ("sharingan-eye-doujutsu","Sharingan Eye","Uchiha clan",""),
 ("shikotsu-myaku","Shikotsu Myaku","Kaguya clan","Toughness"),
 ("symbiote","Symbiote","Aburame clan (insect symbiosis)",""),
]
ids = {p["id"] for p in P}
assert all(o[0] in ids for o in OPT), [o[0] for o in OPT if o[0] not in ids]
pg = next(p for p in P if p["id"] == "advanced-bloodline-bloodline")
pg["b"] = [b for b in pg["b"] if b.get("gen") != "bloodline-list"]
H = "advanced-bloodline-bloodline--options"
cell = lambda s, link=None: [["", s, link]] if link else [["", s]]
rows = [{"h": True, "c": [[["B", "Bloodline"]], [["B", "Clan or origin"]], [["B", "Also required by the feat"]]]}]
for pid, name, clan, extra in OPT:
    rows.append({"h": False, "c": [cell(name, "#" + pid), cell(clan or "—"), cell(extra or "—")]})
pg["b"] += [
 {"t": "h", "text": "Bloodlines you can choose", "lvl": 3, "id": H, "gen": "bloodline-list"},
 {"t": "p", "segs": [["", f"Taking the feat means choosing one of these {len(OPT)} bloodlines; click a name for its levels, abilities and prerequisites. The Aburame clan's occupation lets you take Symbiote, and several other clan occupations offer their own bloodline as a starting feat."]], "gen": "bloodline-list"},
 {"t": "table", "rows": rows, "gen": "bloodline-list"},
 {"t": "p", "segs": [["I", "Remember that you can only have one bloodline feat, and it normally has to be taken at 1st level."]], "gen": "bloodline-list"},
]
with open(F, "w") as f:
    f.write("[\n" + ",\n".join(json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in P) + "\n]")
print("bloodline options:", len(OPT))
