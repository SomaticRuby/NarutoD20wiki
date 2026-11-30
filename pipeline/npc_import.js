// ---- importing statblocks: presets from the book (presets.json) and pasted text
let PRESETS=null;
const presetsLoad=()=>PRESETS?Promise.resolve(PRESETS):fetch('presets.json').then(r=>r.json()).then(d=>PRESETS=d);
const sNum=s=>{ const m=String(s||'').replace(/[–−]/g,'-').match(/[+-]?\d+/); return m?parseInt(m[0],10):null; };
function splitTop(s,sep){ // split on a separator regex, ignoring separators inside brackets
  const out=[]; let depth=0, cur='';
  for(let i=0;i<s.length;i++){ const c=s[i];
    if(c==='('||c==='[') depth++; else if((c===')'||c===']')&&depth) depth--;
    if(!depth){ const m=s.slice(i).match(sep); if(m&&m.index===0){ out.push(cur); cur=''; i+=m[0].length-1; continue; } }
    cur+=c; }
  out.push(cur); return out.map(x=>x.trim()).filter(Boolean); }
const NATURAL=/\b(bite|bites|claw|claws|slam|slams|gore|tail|tails|tentacle|tentacles|sting|stings|hoof|hooves|wing|wings|talon|talons|tongue|horn|horns|rake|pincer|pincers|spine|spines|tail slap|swarm|touch)\b/i;
function classFromName(nm){
  nm=nm.trim(); const low=nm.toLowerCase(), ord=/ordinary/.test(low), base=low.replace(/\s*(ordinary|hero)\s*$/,'').trim();
  const cl=BD.classes.find(c=>c.n.toLowerCase()===low)||BD.classes.find(c=>c.n.toLowerCase()===base+' hero')||BD.classes.find(c=>c.n.toLowerCase()===base);
  return {cl,ord,name:nm};
}
function parseClasses(s){ // "Fast Hero 4/Dedicated Hero 1/Byakugan 1", "Dedicated Ordinary/Tough Ordinary 3/3"
  s=s.replace(/\(ECL[^)]*\)/gi,'').replace(/\(\d+ power units?\)/gi,'').trim(); if(!s) return [];
  let pairs=[]; const m=s.match(/^([^\d]+?)\s+([\d/]+)$/);
  if(m&&m[1].includes('/')&&m[2].includes('/')){ const ns=m[1].split('/'), ls=m[2].split('/'); if(ns.length===ls.length) pairs=ns.map((x,i)=>[x,+ls[i]]); }
  if(!pairs.length) for(const part of s.split('/')){ const q=part.trim().match(/^(.*?)\s+(\d+)$/); if(!q) return null; pairs.push([q[1],+q[2]]); }
  return pairs.map(([nm,lv])=>{ const {cl,ord,name}=classFromName(nm); return cl&&cl.t?{c:cl.id,lv,ord}:{c:'',name,lv,ord}; });
}
function parseSizeType(s,n){
  s=s.replace(/^(\w+)-siz(e|ed)\b/i,'$1');
  const w=s.match(/^(\w+)\s*(.*)$/); if(!w) return;
  const size=SIZES.find(x=>x[0].toLowerCase()===w[1].toLowerCase()); if(size){ n.size=size[0]; s=w[2]; }
  const sub=(s.match(/\(([^)]*)\)/)||[])[1]||''; const rest=s.replace(/\([^)]*\)/,'').trim();
  const t=Object.keys(CTYPES).sort((a,b)=>b.length-a.length).find(k=>rest.toLowerCase().includes(k.toLowerCase()));
  if(t){ n.ctype=t; n.subtype=sub; }
  else if(/human/i.test(rest)){ n.ctype='Humanoid'; n.subtype=sub||'Human'; }
  else { n.ctype='Humanoid'; n.subtype=[rest,sub].filter(Boolean).join(', '); }
}
function parseDamage(s){ // "1d8+3 lethal" -> {dice:'1d8',mod:3,note:'lethal'}
  s=s.trim(); if(!s||/weapon/i.test(s)) return {dice:'',mod:0,note:''};
  const m=s.replace(/[–−]/g,'-').match(/^(\d+d\d+|\d+)\s*([+-]\s*\d+)?\s*(.*)$/);
  if(!m) return {dice:'',mod:0,note:s};
  return {dice:m[1],mod:m[2]?parseInt(m[2].replace(/\s/g,''),10):0,note:m[3].replace(/^,\s*/,'').trim()};
}
function parseAttacks(s){ // full or single attack line -> [{name,kind,dice,n,book:{bonus,mod}}]
  const out=[]; let tail='';
  s=s.replace(/\.$/,''); const sc=splitTop(s,/^;\s*/); s=sc[0]||''; tail=sc.slice(1).join('; ');
  const groups=splitTop(s,/^\s+or\s+/);
  if(groups.length>1&&groups.some(g=>splitTop(g,/^(\s+and\s+|,\s+)/).length>1)){ s=groups[0]; tail=['or '+groups.slice(1).join(' or '),tail].filter(Boolean).join('; '); }
  for(const piece of splitTop(s,/^(\s+or\s+|\s+and\s+|,\s+(?=[+–-]?\d|\w))/)){
    let m=piece.match(/^([+–-]\d+)(?:\/[+–-]\d+)*\s*(melee or ranged|melee and ranged|melee|ranged)?\s*(?:touch\s*)?\((.*)\)\s*$/i), a=null;
    if(m){ const inner=m[3], k=inner.lastIndexOf(','); let dmg=inner, name='';
      if(k>0){ dmg=inner.slice(0,k); name=inner.slice(k+1).trim(); }
      const d=parseDamage(dmg); let cnt=1; const c=name.match(/^(\d+)\s+(.*)$/); if(c){ cnt=+c[1]; name=c[2]; }
      a={name,ranged:/ranged/i.test(m[2]||'')&&!/melee/i.test(m[2]||''),dice:d.dice,note:d.note,n:cnt,bonus:sNum(m[1]),mod:d.mod};
    } else if((m=piece.match(/^(?:(\d+)\s+)?(.+?)\s+([+–-]\d+)(?:\/[+–-]\d+)*\s*(melee|ranged)?\s*(?:touch\s*)?\((.*)\)\s*$/i))){
      const d=parseDamage(m[5]); a={name:m[2],ranged:/ranged/i.test(m[4]||''),dice:d.dice,note:d.note,n:m[1]?+m[1]:1,bonus:sNum(m[3]),mod:d.mod};
    }
    else if((m=piece.match(/^(?:(\d+)\s+)?([a-z][\w' -]*?)\s*\((\d+d\d+[^)]*)\)\s*$/i))){ const d=parseDamage(m[3]); a={name:m[2],ranged:false,dice:d.dice,note:d.note,n:m[1]?+m[1]:1,bonus:null,mod:d.mod,auto:true}; }
    if(a) out.push(a); else if(piece.trim()) out.push({raw:piece.trim()});
  }
  if(tail) out.push({raw:tail.replace(/^see /,'See ')});
  const nat=out.filter(a=>!a.raw&&!a.ranged&&NATURAL.test(a.name)), top=Math.max(...nat.filter(a=>a.bonus!=null).map(a=>a.bonus));
  return out.map(a=>a.raw?a:{...a,kind:a.ranged?'ranged':NATURAL.test(a.name)?(nat.length>1&&a.bonus!=null&&a.bonus<top?'secondary':'natural'):'melee'});
}
function parseSkills(s){ return splitTop(s.replace(/\.$/,''),/^,\s*/).map(x=>{
  const m=x.match(/^(.+?)\s+([+–-]\d+)\s*(?:\((\d+)\))?\s*(.*)$/); if(!m) return null;
  let nm=m[1].trim(), sub='', ex=m[4]; const p=nm.match(/^(.*?)\s*\((.*)\)$/); if(p){ nm=p[1]; if(/^[+–-]\d/.test(p[2])) ex=[p[2],ex].filter(Boolean).join(' '); else sub=p[2]; }
  const meta=BD.skills.find(k=>k.n.toLowerCase()===nm.toLowerCase())||(/^read/i.test(nm)?BD.sk['Read/Write Language']:/^speak/i.test(nm)?BD.sk['Speak Language']:null);
  return {n:meta?meta.n:nm,sub,r:m[3]!=null?+m[3]:'',book:sNum(m[2]),extra:ex}; }).filter(Boolean); }
function parseFeats(s){ return splitTop(s.replace(/\.$/,''),/^,\s*/).map(f=>f.replace(/\s+B$/,'').replace(/\s*\((?:f|b)\)$/i,'').trim()).filter(Boolean)
  .map(f=>{ const m=BD.ft[f.toLowerCase()]; return m?m.n:f; }); }
function parseTechs(s,notes){ const ids=[], miss=[];
  for(const grp of s.split(';')){ const m=grp.match(/^[^-–(]*(?:\([^)]*\))?\s*[-–]\s*(.*)$/)||grp.match(/^\s*(.*)$/);
    for(let nm of splitTop(m[1].replace(/\.$/,''),/^,\s*/)){ nm=nm.replace(/\s*\([^)]*\)\s*$/,'').trim(); if(!nm||/^none$/i.test(nm)) continue;
      const t=techByName(nm); if(t){ if(!ids.includes(t.id)) ids.push(t.id); } else miss.push(nm); } }
  if(miss.length) notes.push('Techniques not found in the wiki: '+miss.join(', ')+'.');
  return ids; }

function parseStatblock(text){
  const lines=text.replace(/\r/g,'').split('\n').map(l=>l.trim()).filter(Boolean);
  if(!lines.length) throw new Error('empty');
  const n=blankNpc('npc'); n.classes=[]; n.attacks=[]; n.speed=''; n.abil=Object.fromEntries(ABL.map(a=>[a,'10']));
  const notes=[], talents=[], book={}; let atkTxt='', fullTxt='', hdTxt='';
  const setAbil=s=>{ for(const m of s.matchAll(/\b(Str|Dex|Con|Int|Wis|Cha)\s+(—|-|–|\d+)/g)) n.abil[m[1].toLowerCase()]=/\d/.test(m[2])?m[2]:'—'; };
  const field=(k,v)=>{ // one "key value" entry, shared by both formats
    switch(k){
      case 'hd': hdTxt=v; break;
      case 'hp': book.hp=sNum(v); { const h=v.match(/\(([^)]*d[^)]*)\)/); if(h&&!hdTxt) hdTxt=h[1]; } break;
      case 'chakra': case 'cp': book.cp=sNum(v); break;
      case 'init': book.init=sNum(v); break;
      case 'rep': book.rep=sNum(v); break;
      case 'spd': n.speed=v.replace(/^Spd\s+/i,'').replace(/\.$/,''); break;
      case 'def': { book.def=sNum(v); const par=(v.match(/\(([^()]*)\)\s*$/)||[])[1]||'';
        const head=v.replace(/\([^()]*\)\s*$/,''); const extra=head.split(',').slice(1).map(x=>x.trim()).filter(x=>x&&!/^(touch|flat-footed)/i.test(x));
        if(extra.length) n.defNote=extra.join(', ');
        const other=[]; for(const p of par.split(',')){ const v2=sNum(p), lab=p.replace(/^[^a-z]*/i,'').trim().toLowerCase(); if(v2==null) continue;
          if(/natural/.test(lab)) n.natural=v2; else if(/armor|equipment|shield/.test(lab)) n.equip=(n.equip||0)+v2; else if(!/^(dex|size|class)/.test(lab)) other.push(lab); }
        if(other.length) n.defMiscLbl=other.join(', '); } break;
      case 'bab': book.bab=sNum(v); break;
      case 'grap': book.grap=sNum(v); break;
      case 'atk': atkTxt=v; break;
      case 'full': fullTxt=v; break;
      case 'fs': n.fs=v.replace(/\.$/,''); break;
      case 'reach': n.reach=v.replace(/\.$/,''); break;
      case 'sq': n.sq=[n.sq,v.replace(/\.$/,'')].filter(Boolean).join(', '); break;
      case 'sa': n.sa=[n.sa,v.replace(/\.$/,'')].filter(Boolean).join(', '); break;
      case 'al': n.al=v; break;
      case 'ap': book.ap=sNum(v); break;
      case 'wealth': n.wealth=String(sNum(v)??''); break;
      case 'fort': book.fort=sNum(v); break; case 'ref': book.ref=sNum(v); break; case 'will': book.will=sNum(v); break;
    } };
  const B=lines[0].match(/^(.+?)\s*\(CR\s*([\d/½]+)\)\s*$/);
  if(B){ // Creatures Compendium format, one entry per line (the PDF sometimes runs two entries onto one line: split them again)
    n.name=B[1]; n.cr=B[2];
    const KEYS=/\s+(?=(?:hp \d|chakra \d|Init [+–-]?\d|Def \d|DR \d|Immune |Resist [a-z]|CrR \d|Weaknesses |Fort [+–-]?\d|Base Atk|(?<!Base |Full )Atk |Full Atk|Space \d|Special Attacks|Special Qualities|Str (?:\d+|—|-), Dex|Skills [A-Z]|Feats [A-Z]|Habits |Advancement |Level Adjustment|Possessions ))/;
    const blines=lines.slice(1).flatMap(l=>l.split(KEYS)).map(l=>l.trim().replace(/;$/,'')).filter(Boolean);
    for(const ln of blines){
      const kv=ln.match(/^(Base Atk|Special Attacks|Special Qualities|Level Adjustment|Spell-like Abilities|hp|chakra|CrR|DR|[A-Z][a-z]+)\b\s*(.*)$/);
      const key=kv?kv[1]:'', rest=kv?kv[2]:ln;
      if(!kv){ notes.push(ln); continue; }
      if(/^(Fine|Diminutive|Tiny|Small|Medium|Large|Huge|Gargantuan|Colossal)$/.test(key)){ const [st,al]=ln.split(/;\s*AL\s+/); parseSizeType(st,n); if(al) n.al=al; continue; }
      if(key==='Fort'){ for(const m of ln.matchAll(/(Fort|Ref|Will)\s*([+–-]?\d+)/g)) field(m[1].toLowerCase(),m[2]); const sv=ln.split(';').slice(1).join(';').trim(); if(sv) notes.push('Saves: '+sv); continue; }
      if(key==='Full'){ field('full',rest.replace(/^Atk\s*/,'')); continue; }
      if(['hp','chakra','Init','Def','DR','Base Atk','Space','Resist','CrR','Immune','Weaknesses'].includes(key)){
        for(const part of splitTop(ln,/^;\s*/)){ const q=part.match(/^(hp|chakra|Init|Rep|Spd|Def|DR|Resist|CrR|Immune|Weaknesses|Fort|Ref|Will|Base Atk|Grp|Space|Reach)\s+(.*)$/i); if(!q){ notes.push(part); continue; }
          const k=q[1].toLowerCase();
          if(['dr','resist','crr','immune','weaknesses'].includes(k)) field('sq',`${q[1]} ${q[2]}`);
          else if(k==='base atk') field('bab',q[2]); else if(k==='grp') field('grap',q[2]); else if(k==='space') field('fs',q[2]);
          else field(k==='def'?'def':k,q[2]); }
        continue; }
      if(key==='Atk'){ field('atk',rest); continue; }
      if(key==='Special Attacks'){ field('sa',rest); continue; }
      if(key==='Special Qualities'){ field('sq',rest); continue; }
      if(key==='Skills'){ n._skills=parseSkills(rest); continue; }
      if(key==='Feats'){ n.feats=parseFeats(rest); continue; }
      if(key==='Str'){ setAbil(ln); continue; }
      if(key==='Possessions'||key==='Equipment'){ n.equipment=rest; continue; }
      notes.push(ln);
    }
  } else { // core format: "[Name: ][classes; ]CR n; type; HD …" then labelled paragraphs
    let i=lines.findIndex(l=>/\bCR\s*[\d/½]+\s*;/.test(l)); if(i<0) throw new Error('no CR');
    const main=lines[i]; if(i>0) n.name=lines[i-1];
    const cut=main.search(/\bCR\s*[\d/½]+\s*;/); let pre=main.slice(0,cut).trim(); const after=main.slice(cut);
    const colon=pre.match(/^(.*?):\s*(.*)$/);
    if(colon){ n.name=colon[1].trim(); pre=colon[2]; }
    pre=pre.replace(/;\s*$/,'').trim();
    let cls=pre?parseClasses(pre):[];
    const nameCls=(n.name.match(/\(([^()]*\d[^()]*)\)\s*$/)||[])[1];
    if(!cls.length&&nameCls){ const c=parseClasses(nameCls); if(c&&c.length){ cls=c; n.name=n.name.replace(/\s*\([^()]*\)\s*$/,''); } }
    if(cls===null){ notes.push('Classes as printed: '+pre); cls=[]; }
    n.classes=cls;
    const fields=splitTop(after,/^;\s*/); let typed=false;
    for(const f of fields){
      const q=f.match(/^(CR|HD|hp|Mas|Init|Spd|Defense|BAB|Grap|Atk|Full Atk|FS|Reach|SQ|SA|AL|SV|AP|CP|Rep|Wealth|Learn:?|Str)\b\s*(.*)$/);
      if(!q){ if(!typed){ parseSizeType(f,n); typed=true; } else notes.push(f); continue; }
      const k=q[1], v=q[2];
      if(k==='CR') n.cr=v.trim();
      else if(k==='SV'){ for(const m of v.matchAll(/(Fort|Ref|Will)\s*([+–-]?\d+)/g)) field(m[1].toLowerCase(),m[2]); }
      else if(k==='Str') setAbil(f);
      else if(k==='Defense') field('def',v);
      else if(k==='Full Atk') field('full',v);
      else if(!['Mas','Learn','Learn:'].includes(k)) field(k.toLowerCase(),v);
    }
    for(const ln of lines.slice(i+1)){
      const m=ln.match(/^([^:]{2,60}):\s*(.*)$/); if(!m){ notes.push(ln); continue; }
      const k=m[1].trim(), v=m[2].trim();
      if(/^Skills$/i.test(k)) n._skills=parseSkills(v);
      else if(/^Feats$/i.test(k)) n.feats=parseFeats(v);
      else if(/^Occupation$/i.test(k)) n.occupation=v;
      else if(/^Talents?\b/i.test(k)) talents.push(`${k.replace(/^Talents?\s*/i,'').replace(/^\((.*)\)$/,'$1')||'Talents'}: ${v}`);
      else if(/^Techniques Known/i.test(k)) n.techs=parseTechs(v,notes);
      else if(/^(Equipment|Possessions)$/i.test(k)) n.equipment=v;
      else if(/^Special Attacks?$/i.test(k)) field('sa',v);
      else notes.push(ln);
    }
  }
  if(!n.name) n.name='Imported NPC';
  if(!n.speed) n.speed='30 ft.';
  n.talents=talents.join('\n');
  // hit dice: class levels first, the rest are racial dice
  const dice=[...hdTxt.matchAll(/(\d+|½)d(\d+)/g)].reduce((t,m)=>t+(m[1]==='½'?0:+m[1]),0);
  const L=n.classes.reduce((t,c)=>t+n0(c.lv),0); n.hd=Math.max(0,dice-L);
  if(!n.classes.length&&!n.hd&&dice===0&&/½d/.test(hdTxt)) n.hd=0;
  // attacks
  const atks=parseAttacks(fullTxt||atkTxt);
  n.attacks=atks.filter(a=>!a.raw).map(a=>({name:a.name,kind:a.kind,dice:a.dice,n:a.n,ab:'',sm:'',am:0,dm:0,note:[a.auto?'automatic hit':'',a.note].filter(Boolean).join(', '),_b:a.bonus,_m:a.mod}));
  const raw=atks.filter(a=>a.raw).map(a=>a.raw); if(raw.length) notes.push('Attacks as printed: '+raw.join('; '));
  n.skills=(n._skills||[]).map(s=>({n:s.n,sub:s.sub,r:s.r,m:'',_b:s.book,_x:s.extra})); delete n._skills;
  // keep the book's numbers: put the difference from the builder's maths into the misc boxes
  let R=npcCalc(n);
  if(book.bab!=null) n.babMisc=book.bab-R.bab;
  if(book.hp!=null) n.hpMisc=book.hp-R.hpCalc;
  R=npcCalc(n);
  if(book.def!=null) n.defMisc=book.def-R.def;
  if(book.init!=null) n.initMisc=book.init-R.init;
  if(book.grap!=null&&R.grap!=null) n.grapMisc=book.grap-R.grap;
  for(const k of ['fort','ref','will']) if(book[k]!=null) n.saveMisc[k]=book[k]-R.saves[k];
  if(book.cp!=null) n.cpMisc=book.cp-(R.cpCalc-n0(n.cpMisc));
  if(book.rep!=null) n.repMisc=book.rep-R.rep;
  if(book.ap!=null&&book.ap!==R.apCalc) n.ap=String(book.ap);
  R=npcCalc(n);
  n.attacks.forEach((a,i)=>{ if(a._b!=null) a.am=a._b-R.atk[i].bonus; if(a.dice) a.dm=(a._m||0)-R.atk[i].sb; delete a._b; delete a._m; });
  R=npcCalc(n);
  n.skills.forEach((s,i)=>{ if(s._b!=null) s.m=String(s._b-R.sk[i].tot); if(s._x) s.x=s._x.replace(/^\((.*)\)$/,'$1'); delete s._b; delete s._x; });
  for(const k of ['babMisc','hpMisc','defMisc','initMisc','grapMisc','cpMisc','repMisc']) n[k]=n0(n[k]);
  n.notes=notes.join('\n');
  n.imported=true;
  return n;
}

function importPanel(){
  return `<div class="sharebox" id="npImp"><b>Start from a statblock</b>
    <p>Pick a creature or NPC from the books, or paste a statblock (the core book's one-paragraph style or the Creatures Compendium's line-by-line style). The book's numbers are kept as printed; any feats you add afterwards change them.</p>
    <div class="impbar"><input id="impQ" placeholder="Search by name, type or book…"><select id="impSrc"><option value="">All books</option></select></div>
    <ul class="clist implist" id="impList"><li class="muted">Loading…</li></ul>
    <details><summary>Paste a statblock instead</summary><textarea id="impTxt" rows="7" placeholder="Name&#10;Medium animal; AL none&#10;hp 13 (2d8+4) …"></textarea><button class="cbtn" id="impGo">Import</button> <span class="muted small" id="impMsg"></span></details>
    <button class="cmini" id="impClose">Close</button></div>`;
}
function openFromNpc(n){ saveNpc(n); location.hash='npc/'+n.id; }
async function showImport(){
  const box=$('#impBox'); box.innerHTML=importPanel();
  $('#impClose').onclick=()=>box.innerHTML='';
  $('#impGo').onclick=()=>{ try{ const n=parseStatblock($('#impTxt').value); openFromNpc(n); }catch(e){ $('#impMsg').textContent='Could not read that statblock: it needs at least a CR and hit points.'; } };
  const P=await presetsLoad();
  const srcs=[...new Set(P.map(x=>x.src))].sort(); $('#impSrc').innerHTML+=srcs.map(s=>`<option>${esc(s)}</option>`).join('');
  const typeOf=x=>{ const l=x.t.split('\n')[1]||''; return x.f==='B'?l.split(';')[0]:(l.match(/CR [^;]*;\s*([^;]*)/)||[])[1]||''; };
  const draw=()=>{ const q=$('#impQ').value.trim().toLowerCase(), s=$('#impSrc').value;
    const L=P.map((x,i)=>({x,i,ty:typeOf(x)})).filter(({x,ty})=>(!s||x.src===s)&&(!q||(x.n+' '+ty+' '+x.src).toLowerCase().includes(q)));
    $('#impList').innerHTML=L.slice(0,300).map(({x,i,ty})=>`<li><a class="x" href="#" data-imp="${i}"><b>${esc(x.n)}</b></a><span>CR ${esc(x.cr)} · ${esc(ty)} · ${esc(x.src)}</span><a class="cmini" href="#${esc(x.pid)}" target="_blank" rel="noopener">Book page</a></li>`).join('')||'<li class="muted">No matches.</li>'; };
  $('#impQ').oninput=draw; $('#impSrc').onchange=draw; draw(); $('#impQ').focus();
  $('#impList').onclick=e=>{ const a=e.target.closest('[data-imp]'); if(!a) return; e.preventDefault(); const x=P[+a.dataset.imp];
    try{ const n=parseStatblock(x.t); n.from={pid:x.pid,src:x.src,name:x.n}; const ab=typeof abilitiesFor==='function'?abilitiesFor(x.pid,x.n):[]; if(ab.length) n.notes=[ab.join('\n'),n.notes].filter(Boolean).join('\n'); openFromNpc(n); }catch(err){ a.closest('li').insertAdjacentHTML('beforeend','<span class="muted small">Could not read this one.</span>'); } };
}
