"""Collect every statblock in the wiki into site/presets.json for the NPC builder's "From the book" picker.
Two formats: the core book's one-paragraph block ("Strong Hero 2; CR 2; Medium Humanoid ...", followed by
Skills:/Feats:/... paragraphs) and the Creatures Compendium's line-per-entry block under a "Name (CR n)" heading.
The text is kept as printed; the builder parses it (the same parser reads pasted statblocks)."""
import json, re

P = json.load(open("/home/claude/site/pages.json"))
T = lambda b: "".join(s[1] for s in b.get("segs", []))
A_START = re.compile(r"^(?:(?P<name>[^;:]{1,90}?):\s*)?(?:[^;]{0,160};\s*)?CR [\d/½]+;")
A_FOLLOW = re.compile(r"^(Occupation|Skills|Feats|Talents?(?: \([^)]*\))?|Techniques Known|Equipment|Possessions|Special Attacks?|Special Qualities|Languages?)\b[^:]{0,40}:")
B_HEAD = re.compile(r"^(?P<name>.+?)\s*\(CR (?P<cr>[\d/½]+)\)\s*$")
GENERIC = re.compile(r"^(Combat|Creatures?|Statistics|.*Characters:?)$", re.I)

out, seen = [], set()
def add(name, cr, p, text, fmt):
    name = re.sub(r"\s+", " ", name).strip(" :")
    if name.count('"') % 2: name = '"' + name if not name.startswith('"') else name + '"'
    key = (name.lower(), text[:120])
    if not name or key in seen: return
    seen.add(key)
    out.append({"n": name, "cr": cr, "src": p.get("src") or "Core rulebook", "pid": p["id"], "f": fmt, "t": text})

for p in P:
    bl, head = p["b"], None
    i = 0
    while i < len(bl):
        b = bl[i]
        if b["t"] == "h":
            m = B_HEAD.match(b["text"])
            if m and i + 1 < len(bl) and bl[i + 1]["t"] == "p" and re.search(r"\bAL\b", T(bl[i + 1])):
                lines, j = [], i + 1
                while j < len(bl) and bl[j]["t"] == "p":
                    lines.append(T(bl[j])); j += 1
                add(m.group("name"), m.group("cr"), p, "\n".join([b["text"]] + lines), "B")
                i = j; continue
            head = b["text"]
        elif b["t"] == "p":
            t = T(b)
            m = A_START.match(t)
            if m and re.search(r";\s*HD ", t) and re.search(r"\bhp \d", t):
                name = m.group("name")
                if not name or re.fullmatch(r"[A-Za-z' ]+ \d+(/[A-Za-z' ]+ \d+)*", name.strip()):
                    name = head if head and not GENERIC.match(head) else p["t"]
                j = i + 1
                # the PDF sometimes breaks one statblock line into two paragraphs
                while j < len(bl) and bl[j]["t"] == "p" and not t.rstrip().endswith(".") and not A_FOLLOW.match(T(bl[j])) \
                        and not A_START.match(T(bl[j])) and re.match(r"^[-–+\d]|^(?:Atk|Full Atk|FS|Reach|SQ|AL|SV|AP|CP|Rep|Str|Dex|Con|Int|Wis|Cha|Init|Spd|Defense|BAB|Grap|hp|Mas)\b", T(bl[j])):
                    t = t.rstrip() + " " + T(bl[j]).lstrip(); j += 1
                lines = [t]
                while j < len(bl) and bl[j]["t"] == "p" and A_FOLLOW.match(T(bl[j])):
                    lines.append(T(bl[j])); j += 1
                cr = re.search(r"CR ([\d/½]+)", t).group(1)
                add(name, cr, p, "\n".join([name] + lines), "A")
                i = j; continue
        i += 1

out.sort(key=lambda x: x["n"].lower())
json.dump(out, open("/home/claude/site/presets.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("presets:", len(out), "| A", sum(x["f"] == "A" for x in out), "| B", sum(x["f"] == "B" for x in out))
