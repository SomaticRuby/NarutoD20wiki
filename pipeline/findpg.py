import json,sys,collections
L=[json.loads(l) for l in open('/home/claude/work/ex/all.jsonl')]
pages=collections.defaultdict(str)
for r in L: pages[r['p']]+=' '.join(w['t'] for w in r['w'])+'\n'
def find(s, near=None):
    hits=[p for p,t in pages.items() if s in t]
    return hits
if __name__=='__main__':
    for s in sys.argv[1:]: print(s,'->',find(s)[:10])
