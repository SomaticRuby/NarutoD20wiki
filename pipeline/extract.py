"""Extract pages into styled lines: python3 extract.py FIRST LAST OUT.jsonl"""
import pdfplumber, json, sys

first, last, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
pdf = pdfplumber.open("/home/claude/src/Naruto d20 Bookmarks.pdf")
with open(out, "w") as f:
    for pno in range(first, last + 1):
        page = pdf.pages[pno - 1]
        words = page.extract_words(extra_attrs=["fontname", "size"], keep_blank_chars=False,
                                   x_tolerance=1.5, y_tolerance=2)
        rows = []
        for w in sorted(words, key=lambda w: (round(w["top"]), w["x0"])):
            fn = w["fontname"].split("+")[-1]
            st = ("B" if "Bold" in fn else "") + ("I" if "Italic" in fn else "")
            ww = {"x0": round(w["x0"], 1), "x1": round(w["x1"], 1), "t": w["text"],
                  "sz": round(w["size"], 1), "st": st}
            # same row if vertical centers within 3pt
            if rows and abs(rows[-1]["top"] - w["top"]) < 3:
                rows[-1]["w"].append(ww)
            else:
                rows.append({"top": round(w["top"], 1), "w": [ww]})
        for r in rows:
            r["w"].sort(key=lambda w: w["x0"])
            f.write(json.dumps({"p": pno, **r}, ensure_ascii=False) + "\n")
