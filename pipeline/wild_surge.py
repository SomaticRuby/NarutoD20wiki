"""Wild Technician surge table (Portfolio of Prestige IV p. 16-17): two d20 tables printed side by side.
Split each layout line into the left and right table by the expected next roll number."""
import re, subprocess
def table():
    L = subprocess.run(["pdftotext", "-layout", "-f", "17", "-l", "18", "/home/claude/src/supp/Portfolio_of_Prestige_Volume_IV.pdf", "-"],
                       capture_output=True, text=True).stdout.split("\n")
    s = next(i for i, l in enumerate(L) if l.strip().startswith("1D20 Wild Surge"))
    e = next(i for i, l in enumerate(L) if i > s and l.strip().startswith("¹"))
    note = re.sub(r"\s+", " ", L[e].strip())
    split = L[s].index("1D20", 5)
    left, right, nl, nr = {}, {}, 0, 0
    for ln in L[s + 1:e]:
        if not ln.strip():
            continue
        m = re.match(r"^\s*(\d{1,2})\s", ln)
        if m and int(m.group(1)) == nl + 1:
            nl += 1; ln = ln[:m.start(1)] + " " * len(m.group(1)) + ln[m.end(1):]
        # right part: the expected next right-hand roll number, or text past the column edge after a wide gap
        r = re.search(r"(?<=\s)(%d)\s+(?=\S)" % (nr + 1), ln[split - 8:])
        if r:
            cut = split - 8 + r.start(1); nr += 1
            lt, rt = ln[:cut], ln[cut + len(r.group(1)):]
        else:
            gaps = [g for g in re.finditer(r"\s{3,}(?=\S)", ln) if g.start() > 6 and g.end() >= split - 12]
            cut = gaps[0].end() if gaps else len(ln)
            lt, rt = ln[:cut], ln[cut:]
        for d, n, t in ((left, nl, lt), (right, nr, rt)):
            t = re.sub(r"\s+", " ", t).strip()
            if t and n:
                d[n] = (d.get(n, "") + " " + t).strip()
    rows = [{"h": True, "c": ["1d20", "Wild Surge", "Contained Surge"]}]
    for n in range(1, 21):
        rows.append({"h": False, "c": [str(n), re.sub(r"(\w)- (\w)", r"\1-\2", left.get(n, "")), re.sub(r"(\w)- (\w)", r"\1-\2", right.get(n, ""))]})
    return rows, note
if __name__ == "__main__":
    rows, note = table()
    for r in rows: print(r["c"])
    print(note)
