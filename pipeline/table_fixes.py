"""Repairs to Friends and Foes tables in site/pages.json (run after export_site.py, before npc_presets.py). Re-runnable."""
import json, re
S = '/home/claude/site/'
P = json.load(open(S + 'pages.json'))
T = lambda b: b.get('text') or ''.join(x[1] for x in b.get('segs', []))
cell = lambda s, st='': [[st, s]]
ctext = lambda c: ''.join(x[1] for x in c)
log = []

# 1. NPC class tables (Enforcer, Marksman, Expert): "Will Save" and "Special" were read as one column
for p in P:
    for b in p['b']:
        if b['t'] != 'table': continue
        hdr = [ctext(c) for c in b['rows'][0]['c']]
        if 'Will Save Special' not in hdr: continue
        k = hdr.index('Will Save Special')
        for i, r in enumerate(b['rows']):
            c = r['c']
            if i == 0:
                c[k:k + 1] = [cell('Will Save', 'B'), cell('Special', 'B')]
            else:
                m = re.match(r'^\s*([+–-]\d+)\s*(.*)$', ctext(c[k]))
                c[k:k + 1] = [cell(m.group(1)), cell(m.group(2))] if m else [c[k], cell('')]
        log.append('split Will/Special in ' + p['t'])

# 2. Animal companion speed table: the two header lines were read as two broken rows
for p in P:
    for b in p['b']:
        if b['t'] == 'table' and b['rows'] and len(b['rows'][0]['c']) == 6 and ctext(b['rows'][0]['c'][2]) == 'Speed':
            b['rows'] = [{'h': True, 'c': [cell(x, 'B') for x in ['Companion (level adjustment)', 'Tiny', 'Small', 'Medium', 'Large', 'Huge']]}] + b['rows'][2:]
            log.append('fixed companion speed header')
    for b in p['b']:
        if b['t'] == 'caption' and b['text'] == 'TABLE 12-1: ANIMAL COMPANION SPEED BY SIZE':
            b['text'] = 'TABLE 12-1: ANIMAL COMPANION SPEED BY SIZE (FEET)'

# 3. Animal Companions were glued onto the Thunder God Avatar page: give them their own page
moved = {}
i = next((i for i, x in enumerate(P) if x['id'] == 'thunder-god-avatar'), None)
if i is not None:
    p = P[i]
    k = next((k for k, b in enumerate(p['b']) if b['t'] == 'h' and b['text'].startswith('Animal Companions')), None)
    if k is not None:
        nid = 'animal-companions-moujuu-aishou'
        blocks = p['b'][k + 1:]; p['b'] = p['b'][:k]
        moved['#thunder-god-avatar--animal-companions-moujuu-aishou'] = '#' + nid
        for b in blocks:
            if b.get('id', '').startswith('thunder-god-avatar--'):
                new = nid + '--' + b['id'][len('thunder-god-avatar--'):]
                moved['#' + b['id']] = '#' + new; b['id'] = new
        P.insert(i + 1, {'id': nid, 'c': p['c'], 't': 'Animal Companions (Moujuu Aishou)', 'pg': p.get('pg'), 'lv': p.get('lv'), 'b': blocks, **({'src': p['src']} if p.get('src') else {})})
        log.append(f'moved {len(blocks)} blocks to {nid}')

# 4. Monsters by CR: one run-on paragraph -> a table with links to each creature
names = {}
def addname(n, href):
    n = n.lower().strip()
    if n and n not in names: names[n] = href
for pass12 in (True, False):  # Friends and Foes first, then anywhere else in the book
    for p in P:
        if (p['c'] == 12) != pass12: continue
        for b in p['b']:
            if b['t'] == 'h':
                m = re.match(r'^(.+?)\s*\(CR', b['text'])
                if m: addname(m.group(1).split(',')[0], '#' + b['id'])
        if pass12 or p.get('src') == 'Creatures Compendium':
            base = re.sub(r'\s*\(Creatures Compendium\)', '', p['t'])
            addname(base, '#' + p['id'])
            if base.endswith('s'): addname(base[:-1], '#' + p['id'])
def link(n):
    key = n.lower().strip()
    for k in (key, re.sub(r'^(giant|wild|common|advanced|gloomwrought|glutton|demon) ', '', key), key + 's'):
        if k in names: return names[k]
    return None
for p in P:
    if p['id'] != 'monsters-by-cr': continue
    for j, b in enumerate(p['b']):
        if b['t'] != 'aside' or not T(b).startswith('CR '): continue
        parts = re.split(r'(?:^|\s)CR (\d+/\d+|\d+)\s+', T(b))
        rows = [{'h': True, 'c': [cell('CR', 'B'), cell('Creatures', 'B')]}]
        for cr, lst in zip(parts[1::2], parts[2::2]):
            segs = []
            for n, item in enumerate(re.split(r',\s*(?![^()]*\))', lst.strip().replace('soldiuer', 'soldier'))):
                if n: segs.append(['', ', '])
                h = link(re.sub(r'\s*\(.*\)$', '', item))
                disp = item[:1].upper() + item[1:]
                segs.append(['', disp, h] if h else ['', disp])
            rows.append({'h': False, 'c': [cell(cr), segs]})
        p['b'][j] = {'t': 'table', 'rows': rows}
        log.append(f'Monsters by CR: {len(rows) - 1} rows')

open(S + 'pages.json', 'w').write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in P) + '\n]')
if moved:
    for f in ('pages.json', 'techniques.json', 'glossary.json', 'aliases.json', 'subtypes.json'):
        s = open(S + f).read(); n = 0
        for a, z in moved.items():
            n += s.count('"' + a + '"'); s = s.replace('"' + a + '"', '"' + z + '"')
        open(S + f, 'w').write(s)
        if n: log.append(f'{f}: {n} links updated')
print('\n'.join(log) or 'nothing to do')
