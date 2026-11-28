import json
pages=json.load(open('/home/claude/work/pages_linked.json')); techs=json.load(open('/home/claude/work/tech_linked.json'))
subs=json.load(open('/home/claude/work/subtypes.json'))
outp=[{"id":p['id'],"c":p['chapter'],"t":p['title'],"pg":p['page'],"lv":p['level'],
       "b":[{k:v for k,v in b.items() if k!='ability'} for b in p['blocks']]} for p in pages]
outt=[]
for t in techs:
    d={"id":t['id'],"name":t['name'],"romaji":t['romaji'],"english":t['english']}
    if 'redirect' in t: d['see']=t['see']
    else:
        d.update(category=t['category'],tags=t['tags'],rank=t['rank'],cls=t['class'],fields=t['fields'],
                 req=t['req_segs'],body=t['body_segs'],typeline=t['typeline'],sub=t.get('subtypes',[]),tref=t.get('tagrefs',{}))
    outt.append(d)
def dump(path,arr):
    with open(path,'w') as f: f.write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in arr)+'\n]\n')
dump('/home/claude/site/pages.json',outp); dump('/home/claude/site/techniques.json',outt); dump('/home/claude/site/subtypes.json',subs)
import shutil; shutil.copy('/home/claude/work/aliases.json','/home/claude/site/aliases.json')
print(len(outp),len(outt),len(subs))
