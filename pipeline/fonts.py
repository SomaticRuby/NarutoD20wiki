import pdfplumber,collections,sys
pdf=pdfplumber.open("/home/claude/src/Naruto d20 Bookmarks.pdf")
sty=collections.Counter(); ex=collections.defaultdict(list)
pages=[int(x) for x in sys.argv[1].split(',')]
for pno in pages:
    words=pdf.pages[pno-1].extract_words(extra_attrs=["fontname","size"],keep_blank_chars=True)
    for w in words:
        k=(round(w["size"],1),w["fontname"].split('+')[-1])
        sty[k]+=len(w["text"])
        if len(ex[k])<4: ex[k].append((pno,w["text"][:45]))
for k,v in sty.most_common(20): print(k,v,ex[k])
