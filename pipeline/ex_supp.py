"""Extract styled words from each supplement PDF -> ex/supp/<book>.jsonl (same record format as ex/all.jsonl)."""
import pdfplumber, json, sys, os, glob
os.makedirs("/home/claude/work/ex/supp", exist_ok=True)
for path in sorted(glob.glob("/home/claude/src/supp/*.pdf")):
    name = os.path.basename(path)[:-4]
    out = f"/home/claude/work/ex/supp/{name}.jsonl"
    if os.path.exists(out): continue
    pdf = pdfplumber.open(path)
    with open(out, "w") as f:
        for pno, page in enumerate(pdf.pages, 1):
            words = page.extract_words(extra_attrs=["fontname", "size"], x_tolerance=1.5, y_tolerance=2)
            rows = []
            for w in sorted(words, key=lambda w: (round(w["top"]), w["x0"])):
                fn = w["fontname"].split("+")[-1]
                st = ("B" if "Bold" in fn or "Black" in fn else "") + ("I" if "Italic" in fn or "Oblique" in fn else "")
                ww = {"x0": round(w["x0"], 1), "x1": round(w["x1"], 1), "t": w["text"], "sz": round(w["size"], 1), "st": st, "fn": fn}
                if rows and abs(rows[-1]["top"] - w["top"]) < 2.5:
                    rows[-1]["w"].append(ww)
                else:
                    rows.append({"p": pno, "top": round(w["top"], 1), "w": [ww]})
            for r in rows:
                r["w"].sort(key=lambda w: w["x0"])
                f.write(json.dumps(r) + "\n")
        print(name, len(pdf.pages), "pages", "w", page.width)
