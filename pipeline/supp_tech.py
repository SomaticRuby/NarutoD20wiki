"""tech.json = core techniques (tech_core.json) + supplement techniques (supp/tech_<book>.json), each tagged with its source."""
import json
W = "/home/claude/work"
BOOKS = [("Portfolio_of_Prestige_Volume_I", "Portfolio of Prestige I"), ("Portfolio_of_Prestige_Volume_III", "Portfolio of Prestige III"),
         ("Portfolio_of_Prestige_Volume_IV", "Portfolio of Prestige IV"), ("Way_of_the_Master", "Way of the Master"),
         ("Sages_Handbook", "Sage's Handbook"), ("Playwrights_Primer", "Playwright's Primer"), ("Relics_Repository", "Relics Repository"),
         ("Conjurers_Codex_Limited_Edition", "Conjurer's Codex"), ("GMs_Helper", "GM's Helper")]
core = json.load(open(f"{W}/tech_core.json"))
names = {t["name"] for t in core}
out = list(core)
for f, src in BOOKS:
    for t in json.load(open(f"{W}/supp/tech_{f}.json")):
        if t["name"] in names:
            print("skip duplicate", t["name"]); continue
        t["src"] = src; names.add(t["name"]); out.append(t)
json.dump(out, open(f"{W}/tech.json", "w"), ensure_ascii=False)
print(len(out) - len(core), "supplement techniques")
