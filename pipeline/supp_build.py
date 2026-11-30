"""Build wiki pages from the supplement books (ex/supp/*.jsonl) with build.py in supplement mode -> supp/pages_supp.json.

Each book is split at its SECTION headings; every section is built as a "chapter" of the wiki chapter it belongs to.
Rows get a synthetic page number (book, section, page) so build.py's same-page logic still works; it is decoded after.
Pages that are technique entries are dropped (techniques go to tech.json via supp_tech.py)."""
import json, re, subprocess, os, sys
W = "/home/claude/work"
BOOKS = [  # (file, short name, {section title prefix: wiki chapter})  -- None = skip
    ("Portfolio_of_Prestige_Volume_I", "Portfolio of Prestige I", {"FOREWORD": None, "CLASSES": 9, "FEATS": 6, "ARTIFACTS": 16, "TECHNIQUES": 10}),
    ("Portfolio_of_Prestige_Volume_III", "Portfolio of Prestige III", {"FOREWORD": None, "CLASSES": 9, "FEATS": 6, "ARTIFACTS": 16, "TECHNIQUES": 10, "TINKERER": 16}),
    ("Portfolio_of_Prestige_Volume_IV", "Portfolio of Prestige IV", {"FOREWORD": None, "CLASSES": 9, "FEATS": 6, "ARTIFACTS": 16, "TECHNIQUES": 10}),
    ("Way_of_the_Master", "Way of the Master", {"THE WAY": 10, "ENHANCEMENT": 16, "THE EXALTED": 9, "THE PRESSURE": 10, "ICONIC": 12}),
    ("Sages_Handbook", "Sage's Handbook", {"BASICS": 10, "NEW SKILLS": 5, "NEW FEATS": 6, "SAGE'S ARTIFACTS": 16, "PRESTIGE": 9,
                                           "SENJUTSU TECH": 10, "SUMMONING": 13, "ICONIC": 12}),
    ("Playwrights_Primer", "Playwright's Primer", {"THE PUPPET SHOW": 16, "THEATRICAL": 16, "THE CAST": 9, "THE PUPPET THEATER": 10,
                                                   "TOOLS": 16, "THE CREW": 12}),
    ("Relics_Repository", "Relics Repository", {"": 16}),
    ("Conjurers_Codex_Limited_Edition", "Conjurer's Codex", {"NEW FEATS": 6, "ARTIFACTS": 16, "SUMMONER": 10, "NEW BLOOD": 13, "SPECIAL": 13}),
    ("Conjurers_Codex_-_Demon_Clown", "Conjurer's Codex: Demon Clown", {"": 13}),
    ("GMs_Helper", "GM's Helper", {"FOREWORD": None, "NEW TECHNIQUES": 10, "VARIANT": 10, "ARTIFACTS": 16, "OPTIONAL": 17}),
    ("Creatures_Compendium", "Creatures Compendium", {"FOREWORD": None, "CREATURE BASICS": 12, "CREATURE TYPES": 12, "NEW CREATURES": 12,
                                                     "CREATURE TEMPLATES": 11, "EPIC": 15, "MONSTROUS": 2, "ITEMS": 16, "NPC": 12,
                                                     "SUMMONING": 13, "MONSTERS BY CR": 12}),
]
SEC = re.compile(r"^(SECTION [IVX]+|APPENDIX [IVX]+|INDEX|FOREWORD)\b")

def title_case(s):
    small = {"and", "of", "the", "a", "an", "to", "in", "for", "on", "by"}
    s = re.sub(r"^(SECTION|APPENDIX) [IVX]+:\s*|^INDEX:\s*", "", s)
    out = [w.capitalize() if (i == 0 or w.lower() not in small) else w.lower() for i, w in enumerate(s.lower().split())]
    return " ".join(out).replace("Creatues", "Creatures").replace("Sage's", "Sage's")

def build_book(bi, fname, short, cmap):
    rows = [json.loads(l) for l in open(f"{W}/ex/supp/{fname}.jsonl")]
    secs, cur = [], None
    for r in rows:
        w = r["w"]; t = " ".join(x["t"] for x in w)
        if max(x["sz"] for x in w) >= 15.5 and all("B" in x["st"] for x in w) and SEC.match(t):
            cur = {"title": t, "rows": []}; secs.append(cur)
        if cur is not None:
            cur["rows"].append(r)
    chapters, raw = [], []
    for si, s in enumerate(secs):
        up = re.sub(r"^(SECTION|APPENDIX) [IVX]+:\s*|^INDEX:\s*", "", s["title"])
        ch = next((v for k, v in cmap.items() if up.startswith(k)), "missing")
        assert ch != "missing", (fname, up)
        if ch is None:
            continue
        base = (bi * 100 + si) * 1000
        for r in s["rows"]:
            raw.append({**r, "p": base + r["p"]})
        chapters.append([ch, title_case(s["title"]), base, base + 999])
    cfg = {"chapters": chapters, "raw": f"{W}/supp/raw_{bi}.jsonl", "out": f"{W}/supp/pages_{bi}.json"}
    with open(cfg["raw"], "w") as f:
        for r in raw:
            f.write(json.dumps(r) + "\n")
    json.dump(cfg, open(f"{W}/supp/cfg_{bi}.json", "w"))
    subprocess.run([sys.executable, f"{W}/build.py"], env={**os.environ, "SUPP": f"{W}/supp/cfg_{bi}.json"}, check=True)
    pages = json.load(open(cfg["out"]))
    for p in pages:
        p["src"] = short
        p["page"] = p["page"] % 1000
        p["sec"] = next(c[1] for c in chapters if c[2] <= (p.get("_syn") or 0) <= c[3]) if p.get("_syn") else None
    return pages

if __name__ == "__main__":
    allp = []
    for bi, (fname, short, cmap) in enumerate(BOOKS):
        pg = build_book(bi, fname, short, cmap)
        print(f"{short}: {len(pg)} pages")
        allp += pg
    json.dump(allp, open(f"{W}/supp/pages_raw.json", "w"), ensure_ascii=False)
