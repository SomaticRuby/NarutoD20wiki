"""Parse Naruto d20 Chapter 10 (Techniques) plain text into structured JSON."""
import re, json, sys

src, out = sys.argv[1], sys.argv[2]
raw = open(src, encoding="utf-8", errors="ignore").read()

# Clean page artifacts: form feeds, bare page numbers.
cut = raw.find("\nTechniques Index")
if cut > 0 and src.endswith("ch10.txt"):   # core book: the technique list ends at its index
    raw = raw[:cut]
# source typos (missing closing parentheses) that break block detection
for a, b in [("7 ranks (DC 20;", "7 ranks (DC 20);"), ("full-round action (see text;", "full-round action (see text);")]:
    raw = raw.replace(a, b)
lines = []
for ln in raw.split("\n"):
    ln = ln.replace("\f", "").rstrip()
    if re.fullmatch(r"\s*\d{1,4}\s*", ln):
        ln = ""
    lines.append(ln)

CATS = re.compile(r"^(Ninjutsu|Taijutsu|Genjutsu|Fuinjutsu|Chakra Control|Training|Hachimon Tonkou|Doujutsu|Spirit|Senjutsu)\b")
RANK = re.compile(r"^Rank:\s*\d+")
LABELS = ("Empower", "Mastery", "Expendable Components:", "Material Focus:", "Material Component",
          "XP Cost:", "Special:", "Note:", "Focus:", "Sustain", "Combination")

# Find headers: walk back from each Rank: line to its type line (CATS word),
# then above that (skipping page-break blanks) to the name line(s).
headers = []  # (start_idx, type_idx, rank_idx)
def prev_nonblank(j):
    while j >= 0 and not lines[j]:
        j -= 1
    return j
for i, ln in enumerate(lines):
    if not RANK.match(ln):
        continue
    j, ty = i - 1, None
    for _ in range(4):
        j = prev_nonblank(j)
        if j < 0:
            break
        if CATS.match(lines[j]):
            ty = j
            break
        j -= 1
    if ty is None:
        print("NO TYPE LINE before line", i + 1, file=sys.stderr)
        continue
    # a wrapped type line can start its 2nd line with a category word: climb to the real start
    pj = prev_nonblank(ty - 1)
    while pj >= 0 and CATS.match(lines[pj]) and lines[pj].count("(") > lines[pj].count(")"):
        ty = pj
        pj = prev_nonblank(ty - 1)
    # name: climb from the line above the type line until parentheses balance
    k = prev_nonblank(ty - 1)
    top = k
    def bal(a, b):
        txt = " ".join(lines[a:b + 1])
        return txt.count("(") - txt.count(")")
    for _ in range(3):
        if bal(top, k) >= 0 and not lines[top].lstrip().startswith(")"):
            if bal(top, k) == 0:
                break
            # more "(" than ")": source typo, keep as is
            break
        nj = prev_nonblank(top - 1)
        if nj < 0:
            break
        top = nj
    headers.append((top, ty, i))

# Redirect entries: "Name" followed by "See ... technique."
redirects = []
for i in range(1, len(lines) - 1):
    if lines[i - 1] or not lines[i] or len(lines[i]) >= 110 or lines[i].endswith("."):
        continue
    nx = i + 1
    while nx < len(lines) and not lines[nx]:
        nx += 1
    if nx < len(lines) and re.match(r"^See .*technique\.?$", lines[nx]) and lines[i].count("(") == lines[i].count(")"):
        redirects.append(i)

starts = sorted([h[0] for h in headers] + redirects)
# supplement books: a technique's text also ends at the next section heading or technique list
STOP = re.compile(r"^(SECTION|SUBSECTION|APPENDIX) [IVX]+:|^.*Techniques (List|Index)$|^.*Record Sheet$|^New (Summon )?Feats$")
stops = [i for i, l in enumerate(lines) if STOP.match(l.strip())]
hdr = {h[0]: h for h in headers}

def paragraphs(block):
    paras, cur = [], []
    prev = ""
    for ln in block:
        s = ln.strip()
        if not s:
            continue
        new = False
        if not cur:
            new = True
        elif s.startswith("-") or s.startswith(LABELS):
            new = True
        elif re.search(r"[.:!?)]$", prev) and len(prev) < 76:
            new = True
        if new and cur:
            paras.append(" ".join(cur))
            cur = []
        cur.append(s)
        prev = s
    if cur:
        paras.append(" ".join(cur))
    # fix hyphenated wraps like "one- half"
    return [re.sub(r"(\w)- (?!(?:and|or|nor|in|to|the|a|an|of|but)\b)(\w)", r"\1-\2", p) for p in paras]

def split_name(name):
    m = re.match(r"^(.*?)\s*\(([^()]*)\)\s*$", name)
    return (m.group(1).strip(), m.group(2).strip()) if m else (name.strip(), "")

techs = []
for k, s in enumerate(starts):
    end = starts[k + 1] if k + 1 < len(starts) else len(lines)
    end = min([end] + [x for x in stops if x > s])
    if s in hdr:
        _, ty, r = hdr[s]
        name = " ".join(l.strip() for l in lines[s:ty] if l.strip())
        typeline = " ".join(l.strip() for l in lines[ty:r] if l.strip())
        typeline = re.sub(r"^(\w[\w ]*?) \](?=[^\[\]]*\]$)", r"\1 [", typeline)  # source typo "]X]"
        # stat block: runs until a line ending in "." or ";" whose next line is not more stats
        KEYS = r"(Learn DC|Perform requirements|Time|Components|Range|Targets?|Area|Effect|Duration|Saving Throws?|Chakra Resistance|Chakra Cost)"
        def statlike(l):
            return bool(l) and (l[0].islower() or l[0].isdigit() or l[0] in "(;+-/," or re.match(r"^[^.]{0,90}?\b" + KEYS + r"\s*:", l) is not None)
        stat, i = [], r
        while i < end and len(stat) < 10:
            if lines[i]:
                stat.append(lines[i].strip())
                js = " ".join(stat)
                if re.search(r"[.;]$", stat[-1]) and js.count("(") <= js.count(")"):
                    nx = i + 1
                    while nx < end and not lines[nx]:
                        nx += 1
                    if nx >= end or not statlike(lines[nx].strip()):
                        i += 1
                        break
            i += 1
        statstr = re.sub(r"(\w)- (?!(?:and|or|nor|in|to|the|a|an|of|but)\b)(\w)", r"\1-\2", " ".join(stat))
        fields = {}
        statstr = re.sub(r"(?<=[\w)])\s+(?=(?:Target|Targets|Area|Effect|Duration|Components|Range|Time|Saving Throws|Chakra Resistance|Chakra Cost|Perform requirements|Learn DC):)", "; ", statstr)
        statstr = re.sub(r"\.\s+(?=" + KEYS + r":)", "; ", statstr)
        parts, depth, cur = [], 0, ""
        for ch in statstr.rstrip("."):
            depth += (ch == "(") - (ch == ")")
            if ch == ";" and depth <= 0:
                parts.append(cur); cur = ""
            else:
                cur += ch
        parts.append(cur)
        lastk = None
        for part in parts:
            m = re.match(r"^\s*([A-Z][\w ,/]{0,40}):(.*)$", part, re.S)
            if m:
                lastk = m.group(1).strip()
                fields[lastk] = m.group(2).strip()
            elif lastk and part.strip():  # never drop text: glue to previous field
                fields[lastk] += "; " + part.strip()
        body = paragraphs(lines[i:end])
        if fields:
            lk = list(fields)[-1]
            m = re.match(r"^(.{0,60}?[\d)])\s+([A-Z][a-z]+ .{30,})$", fields[lk])
            if m:
                fields[lk] = m.group(1)
                body = paragraphs([m.group(2)]) + body
        for kk in list(fields):
            fields[kk] = re.sub(r"^" + re.escape(kk) + r":\s*", "", fields[kk])  # "Duration: Duration: X"
        cat = re.split(r"[\(\[]", typeline)[0].strip()
        tags = re.findall(r"\[([^\]]+)\]", typeline)
        req = re.findall(r"\(([^()]*(?:\([^()]*\)[^()]*)*)\)", typeline.split("[")[0])
        rank_m = re.match(r"(\d+)\s*\(([^)]*)\)", fields.get("Rank", ""))
        rom, eng = split_name(name)
        techs.append({
            "name": name, "romaji": rom, "english": eng, "typeline": typeline,
            "category": cat, "tags": tags, "requires": "; ".join(req),
            "rank": int(rank_m.group(1)) if rank_m else None,
            "class": rank_m.group(2) if rank_m else "",
            "fields": fields, "body": body,
        })
    else:
        name = lines[s].strip()
        see = next(l.strip() for l in lines[s + 1:end] if l.strip())
        rom, eng = split_name(name)
        techs.append({"name": name, "romaji": rom, "english": eng, "redirect": see})

FIX = {
  "Iwagakure no Jutsu (Rock Concealment Technique": "Iwagakure no Jutsu (Rock Concealment Technique)",
}
TYPEFIX = {
  "Chakra Control (Spirit; Requires Satori (10 feet) (a); [Muramasa Hijutsu]": "Chakra Control (Spirit; Requires Satori (10 feet) (a)) [Muramasa Hijutsu]",
  "Genjutsu (Doujutsu; [Death, Mind-Affecting, Kinjutsu of All Ninja Villages]": "Genjutsu (Doujutsu) [Death, Mind-Affecting, Kinjutsu of All Ninja Villages]",
}
for t in techs:
    if t["name"] in FIX:
        t["name"] = FIX[t["name"]]
        t["romaji"], t["english"] = split_name(t["name"])
    if t.get("typeline") in TYPEFIX:
        tl = t["typeline"] = TYPEFIX[t["typeline"]]
        t["tags"] = re.findall(r"\[([^\]]+)\]", tl)
        t["requires"] = "; ".join(re.findall(r"\(([^()]*(?:\([^()]*\)[^()]*)*)\)", tl.split("[")[0]))
json.dump(techs, open(out, "w"), ensure_ascii=False)
full = [t for t in techs if "redirect" not in t]
print(len(techs), "entries;", len(full), "full;", len(techs) - len(full), "redirects")
