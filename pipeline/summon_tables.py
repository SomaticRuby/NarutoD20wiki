"""Summon stat tables ("TABLE: X SUMMONS BY RANK" / "TABLE: X SUMMON ABILITIES BY RANK") rebuilt from the
PDF's layout text (pdftotext -layout), keyed by caption. Rows start with a rank word; indented lines continue a cell."""
import re, subprocess
RANKS = r"(Protector|Guardian|Noble|Champion|Celestial|Paragon|Elite|Epic|Legendary|Hero|Base)"
SPEED = re.compile(r"((?:\d+ ft\.|(?:fly|swim|climb|burrow)\b).*)$")
DEF = re.compile(r"^(\S+)\s+([+\-–]\d+)\s+(\d+,? touch \d+, flat-footed \d+(?: \([^)]*\)?)?)\s*(.*)$")

def tables(pdf):
    L = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout.split("\n")
    out, i = {}, 0
    while i < len(L):
        cap = L[i].strip()
        m = re.match(r"TABLE: (.*) (SUMMONS|SUMMON ABILITIES) BY RANK$", cap)
        if not m:
            i += 1; continue
        hdr = L[i + 1]; abil = m.group(2) == "SUMMON ABILITIES"
        cols = [hdr.index(h) for h in (["Rank", "Initiative", "Defense", "Special Abilities"] if abil else ["Rank", "Bonus Feat", "Speed"]) if h in hdr]
        rows, j = [], i + 2
        while j < len(L) and L[j].strip() and not L[j].strip().startswith("TABLE:"):
            ln = L[j]
            if re.match(r"^\s{0,3}" + RANKS + r"\b", ln):
                s = re.sub(r"\s+", " ", ln.strip())
                if abil:
                    d = DEF.match(s)
                    if not d: rows.append(None); break
                    rows.append(list(d.groups()))
                else:
                    sp = SPEED.search(s)
                    head, speed = (s[:sp.start()].strip(), sp.group(1)) if sp else (s, "")
                    w = head.split(" ")
                    # rank size "XdY+Z (N hp)" str dex con int wis cha  bonus-feat...
                    k = next(n for n, x in enumerate(w) if x.startswith("(") and x != w[0])  # "(13" of "(13 hp)"
                    rows.append([w[0], w[1], " ".join(w[2:k + 2])] + w[k + 2:k + 8] + [" ".join(w[k + 8:]) or "—", speed])
            elif rows and rows[-1]:
                x = len(ln) - len(ln.lstrip()); t = re.sub(r"\s+", " ", ln.strip())
                col = len(rows[-1]) - 1
                if abil and "(" in rows[-1][2] and ")" not in rows[-1][2]:
                    col = 2                         # unfinished Defense parenthesis
                elif not abil and cols and x < cols[-1] - 4:
                    col = len(rows[-1]) - 2         # wrapped bonus feat
                rows[-1][col] = (rows[-1][col] + " " + t).strip()
            j += 1
        hd = ["Rank", "Initiative", "Defense", "Special Abilities"] if abil else ["Rank", "Size", "Hit Dice (hp)", "Str", "Dex", "Con", "Int", "Wis", "Cha", "Bonus Feat", "Speed"]
        if rows and all(r and len(r) == len(hd) for r in rows):
            out[cap] = [{"h": True, "c": hd}] + [{"h": False, "c": [c.replace(" )", ")") for c in r]} for r in rows]
        else:
            out.setdefault("_failed", []).append(cap)
        i = j
    return out

if __name__ == "__main__":
    import sys
    T = tables(sys.argv[1])
    print(len(T) - ("_failed" in T), "tables; failed:", T.get("_failed"))
    for k in list(T)[:3] + [k for k in T if "SPIDER" in k or "SNAKE" in k][:4]:
        if k != "_failed":
            print(k); [print("  ", r["c"]) for r in T[k]]
