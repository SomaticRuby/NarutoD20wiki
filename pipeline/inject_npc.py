"""Insert npc_ui.js / npc_ui.css into site/index.html between markers (re-runnable)."""
import re
P='/home/claude/site/index.html'; s=open(P).read()
js=open('/home/claude/work/npc_ui.js').read()+'\n'+open('/home/claude/work/npc_import.js').read()+'\n'+open('/home/claude/work/blocks_ui.js').read()+'\n'+open('/home/claude/work/picker_ui.js').read(); css=open('/home/claude/work/npc_ui.css').read()+open('/home/claude/work/blocks_ui.css').read()+open('/home/claude/work/picker_ui.css').read()
def put(s,a,b,body,anchor):
    if a in s: return re.sub(re.escape(a)+r'.*?'+re.escape(b), lambda m:a+'\n'+body+b, s, flags=re.S)
    return s.replace(anchor, a+'\n'+body+b+'\n'+anchor, 1)
s=put(s,'/*NPC-CSS*/','/*END-NPC-CSS*/',css,'.asidebox{')
s=put(s,'/*NPC-JS*/','/*END-NPC-JS*/',js,'function route(){')
open(P,'w').write(s); print('npc builder injected', len(js), len(css))
