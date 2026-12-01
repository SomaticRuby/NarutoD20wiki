"""Insert builder_ui.js / builder_ui.css into site/index.html between markers (re-runnable)."""
import re
P='/home/claude/site/index.html'; s=open(P).read()
js=open('/home/claude/work/builder_ui.js').read()+'\n'+open('/home/claude/work/print_sheet.js').read(); css=open('/home/claude/work/builder_ui.css').read()+'\n'+open('/home/claude/work/print_sheet.css').read()
def put(s,a,b,body,anchor):
    if a in s: return re.sub(re.escape(a)+r'.*?'+re.escape(b), lambda m:a+'\n'+body+b, s, flags=re.S)
    return s.replace(anchor, a+'\n'+body+b+'\n'+anchor, 1)
s=put(s,'/*BUILDER-CSS*/','/*END-BUILDER-CSS*/',css,'.asidebox{')
s=put(s,'/*BUILDER-JS*/','/*END-BUILDER-JS*/',js,'function route(){')
open(P,'w').write(s); print('builder injected', len(js), len(css))
