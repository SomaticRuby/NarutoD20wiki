// ---- race trait cards and statblock cards: render-time layouts for runs of book paragraphs
const SIZE_WORDS=/^(Fine|Diminutive|Tiny|Small|Medium|Medium-size|Large|Huge|Gargantuan|Colossal)\b/;
const ABL6=[['str','Str'],['dex','Dex'],['con','Con'],['int','Int'],['wis','Wis'],['cha','Cha']];
function sliceSegs(segs,a,b){ const out=[]; let pos=0;
  for(const s of segs||[]){ const len=s[1].length, st=Math.max(a,pos), en=Math.min(b,pos+len);
    if(en>st) out.push([s[0],s[1].slice(st-pos,en-pos),...s.slice(2)]); pos+=len; }
  return out; }
function tidySegs(segs,strip=/[\s;,.]+$/){ // trim leading space and trailing punctuation
  segs=segs.map(s=>[...s]); while(segs.length&&!segs[0][1].trim()) segs.shift();
  if(segs.length) segs[0][1]=segs[0][1].replace(/^\s+/,'');
  while(segs.length&&!segs[segs.length-1][1].replace(strip,'')) segs.pop();
  if(segs.length){ const l=segs[segs.length-1]; l[1]=l[1].replace(strip,''); }
  return segs; }
const plainSegs=segs=>(segs||[]).map(s=>[s[0]&&s[0].replace('B',''),...s.slice(1)]);
const sv=s=>s.replace(/[–−]/g,'-');
function ablParse(t){ const o={};
  for(const m of t.matchAll(/([+–−-]\s?\d+)\s+(Str|Dex|Con|Int|Wis|Cha)[a-z]*/g)) o[m[2].toLowerCase()]=parseInt(sv(m[1]).replace(/\s/,''),10);
  for(const m of t.matchAll(/\b(Str|Dex|Con|Int|Wis|Cha)[a-z]*\s+([+–−-]\d+)/g)) if(o[m[1].toLowerCase()]==null) o[m[1].toLowerCase()]=parseInt(sv(m[2]),10);
  return o; }
const sgnN=v=>v>0?'+'+v:v<0?'–'+(-v):'0';

// ---------- race trait cards
const TRAIT_RE=/^\s*([A-Z][A-Za-z'’\-/ ]{1,40}?(?:\s*\((?:Ex|Su|Sp)\))?)\s*:\s/;
function traitOf(b){ if(b.t!=='p'||!b.segs||!b.segs.length) return null;
  const t=segText(b.segs), m=t.match(TRAIT_RE); if(!m) return null;
  if(!(b.segs[0][0]||'').includes('B')) return null;
  return {k:m[1].trim(), segs:tidySegs(sliceSegs(b.segs,m[0].length,t.length),/\s+$/), text:t.slice(m[0].length).trim()}; }
function raceRun(blocks,i){ // consecutive "Label: text" paragraphs that describe a playable race or template
  const items=[]; let j=i;
  while(j<blocks.length){ const tr=traitOf(blocks[j]); if(!tr) break; items.push(tr); j++; }
  if(items.length<4) return null;
  const get=k=>items.find(x=>x.k.toLowerCase()===k);
  const size=get('size'), ab=get('ability modifiers')||get('ability modifier');
  const sizeOk=size&&SIZE_WORDS.test(size.text), abl=ab?ablParse(ab.text):{};
  const sig=['elemental affinity','free language skills','other languages','level adjustment'].filter(get).length;
  if(!sizeOk&&!Object.keys(abl).length&&!(get('base speed')&&/^\d/.test(get('base speed').text)&&sig>=2)) return null;
  if(!get('base speed')&&!get('level adjustment')&&!get('type')&&!sizeOk) return null;
  return {items,next:j,abl,size:sizeOk?size:null}; }
function firstSentence(t){ const m=t.match(/^(.*?\.)(\s+|$)/); return m?m[1].replace(/\.$/,''):t.replace(/\.$/,''); }
function raceCardHTML(r){
  const used=new Set(), it=k=>{ const x=r.items.find(x=>x.k.toLowerCase()===k); if(x) used.add(x); return x; };
  const tiles=[];
  const tile=(lab,val,title)=>tiles.push(`<div class="rctile"${title?` title="${esc(title)}"`:''}><span>${lab}</span><b>${esc(val)}</b></div>`);
  const type=it('type'); let typeRest='';
  if(type){ const f=firstSentence(type.text); tile('Type',f); typeRest=type.text.slice(f.length).replace(/^\.\s*/,''); }
  if(r.size){ used.add(r.size); tile('Size',r.size.text.match(SIZE_WORDS)[1].replace('-size',''),r.size.text); }
  const spd=it('base speed'); let spdRest='';
  if(spd){ const s1=firstSentence(spd.text); tile('Speed',s1.replace(/\bfeet\b/,'ft.')); spdRest=spd.text.slice(s1.length).replace(/^\.\s*/,''); }
  const na=it('natural armor'); if(na){ const m=na.text.match(/([+–-]\d+) natural armor/); if(m) tile('Natural armor',sv(m[1]).replace('-','–')); else used.delete(na); }
  const la=it('level adjustment'); if(la) tile('Level adjustment',la.text.replace(/\.$/,''));
  const cr=it('challenge rating'); if(cr) tile('Challenge rating',cr.text.replace(/\.$/,''));
  const ab=it('ability modifiers')||it('ability modifier');
  let abl='';
  if(ab&&Object.keys(r.abl).length){
    abl=`<div class="rcabl">${ABL6.map(([k,l])=>{ const v=r.abl[k]; return `<div class="${v>0?'up':v<0?'down':'zero'}"><span>${l}</span><b>${v==null?'—':sgnN(v)}</b></div>`; }).join('')}</div>`;
    const leftover=ab.text.replace(/([+–−-]\s?\d+)\s+(Str|Dex|Con|Int|Wis|Cha)[a-z]*|\b(Str|Dex|Con|Int|Wis|Cha)[a-z]*\s+([+–−-]\d+)/g,'').replace(/[\s,.;]+/g,' ').trim();
    if(leftover.length>3) used.delete(ab);
  }
  const lang=['elemental affinity','free language skills','other languages','languages','automatic languages','bonus languages'].map(it).filter(Boolean);
  const rest=r.items.filter(x=>!used.has(x));
  const dd=x=>segsHTML(x.segs);
  let traits=rest.map(x=>`<dt>${esc(x.k)}</dt><dd>${dd(x)}</dd>`).join('');
  if(spdRest) traits=`<dt>Speed</dt><dd>${esc(spdRest)}</dd>`+traits;
  if(typeRest) traits=`<dt>Type</dt><dd>${esc(typeRest)}</dd>`+traits;
  const langH=lang.length?`<div class="rclang">${lang.map(x=>`<span><i>${esc(x.k)}:</i> ${dd(x)}</span>`).join('')}</div>`:'';
  return `<div class="racecard"><div class="rctiles">${tiles.join('')}</div>${abl}${traits?`<dl class="rctraits">${traits}</dl>`:''}${langH}</div>`;
}
function raceTable(x){ // comparison table for pages with several race cards
  const rows=[]; let head=null;
  for(let i=0;i<x.b.length;i++){ const b=x.b[i];
    if(b.t==='h'){ head=b; continue; }
    const r=raceRun(x.b,i); if(!r){ continue; }
    const g=k=>(r.items.find(y=>y.k.toLowerCase()===k)||{}).text||'';
    rows.push({name:head?head.text:'',id:head&&head.id,size:r.size?r.size.text.match(SIZE_WORDS)[1].replace('-size',''):'',spd:g('base speed').replace(/\.$/,'').replace(/\bfeet\b/g,'ft.').replace(/\.\s+.*?(swim|climb|fly|burrow)[^0-9]*(\d+ ft)/i,', $1 $2'),abl:r.abl,la:g('level adjustment').replace(/\.$/,'')||'—',type:firstSentence(g('type'))});
    i=r.next-1; }
  if(rows.length<3) return '';
  const showType=rows.some(r=>r.type);
  return `<details class="rcomp" open><summary>Compare all ${rows.length} at a glance</summary><div class="tbl"><table><tr><th>Name</th>${showType?'<th>Type</th>':''}<th>Size</th><th>Speed</th><th>Ability modifiers</th><th>Level adj.</th></tr>${rows.map(r=>`<tr><td>${r.id?`<a class="x" href="#${esc(r.id)}" data-jump="${esc(r.id)}">${esc(NU(r.name))}</a>`:esc(r.name)}</td>${showType?`<td>${esc(r.type)}</td>`:''}<td>${esc(r.size||'Medium')}</td><td>${esc(r.spd)||'—'}</td><td class="rcabls">${ABL6.filter(([k])=>r.abl[k]).map(([k,l])=>`<span class="${r.abl[k]>0?'up':'down'}">${l} ${sgnN(r.abl[k])}</span>`).join(' ')||'<span class="muted">none</span>'}</td><td>${esc(r.la)}</td></tr>`).join('')}</table></div></details>`;
}

// ---------- statblock cards
const SB_KEYS=['hp','chakra','HD','Mas','Init','Rep','Spd','Def','Defense','DR','Immune','Resist','CrR','Weaknesses','Fort','SV','Base Atk','BAB','Grp','Grap','Full Atk','Atk','Space','FS','Reach','Special Attacks','SA','Special Qualities','SQ','AL','AP','CP','Wealth','Str','Skills','Feats','Habits','Advancement','Level Adjustment','Possessions','Equipment','Languages','Occupation','Talents?(?: \\([^)]*\\))?','Techniques Known','Bonus Feats?','Allegiances?','Action Points','Reputation','Learn','Special Attack','Treasure'];
const SB_KEY_RE=new RegExp('^('+SB_KEYS.slice().sort((a,b)=>b.length-a.length).join('|')+')(?=[\\s:]|$):?\\s*');
const SB_SPLIT=/\s+(?=(?:hp \d|chakra \d|Init [+–-]?\d|Def \d|DR \d|Immune |Resist [a-z]|CrR \d|Weaknesses |Fort [+–-]?\d|Base Atk|(?<!Base |Full )Atk |Full Atk|Space \d|Special Attacks|Special Qualities|Str (?:\d+|—|-), Dex|Skills [A-Z]|Feats [A-Z]|Habits |Advancement |Level Adjustment|Possessions ))/g;
const SB_SECT={hp:'d',chakra:'d',CP:'d',HD:'d',Mas:'d',Def:'d',Defense:'d',DR:'d',Immune:'d',Resist:'d',CrR:'d',Weaknesses:'d',Saves:'d',
  Init:'o',Spd:'o','Base Atk':'o',BAB:'o',Grp:'o',Grap:'o',Atk:'o','Full Atk':'o',Space:'o',FS:'o',Reach:'o','Special Attacks':'o',SA:'o','Special Attack':'o',Treasure:'g',
  Rep:'s',AP:'s',AL:'s',Abilities:'s','Special Qualities':'s',SQ:'s',Skills:'s',Feats:'s','Bonus Feats':'s',Occupation:'s',Talent:'s','Techniques Known':'s',Wealth:'s',Languages:'s',Allegiance:'s',Learn:'s',
  Possessions:'g',Equipment:'g',Habits:'e',Advancement:'e','Level Adjustment':'e'};
const SB_LABEL={HD:'Hit dice',hp:'hp',chakra:'Chakra',CP:'Chakra',Mas:'Massive damage',Def:'Defense',Defense:'Defense',DR:'Damage reduction',CrR:'Chakra resistance',
  Init:'Initiative',Spd:'Speed','Base Atk':'Base attack',BAB:'Base attack',Grp:'Grapple',Grap:'Grapple',Atk:'Attack','Full Atk':'Full attack',FS:'Space',
  SA:'Special attacks','Special Attack':'Special attack','Special Attacks':'Special attacks',SQ:'Special qualities','Special Qualities':'Special qualities',AL:'Allegiance',AP:'Action points',Rep:'Reputation',
  'Level Adjustment':'Level adjustment','Techniques Known':'Techniques known'};
function fieldsFromSegs(segs,out){ // split one paragraph's segments into [key, valueSegs] fields
  const t=segText(segs); const cuts=[0];
  // top-level semicolons and the run-together key boundaries
  let depth=0; for(let i=0;i<t.length;i++){ const c=t[i]; if(c==='(') depth++; else if(c===')'&&depth) depth--; else if(c===';'&&!depth) cuts.push(i+1); }
  for(const m of t.matchAll(SB_SPLIT)) cuts.push(m.index+m[0].length);
  const cs=[...new Set(cuts)].sort((a,b)=>a-b); cs.push(t.length);
  // pieces without a key of their own continue the field before them (e.g. "Habits forests; solitary")
  const spans=[];
  for(let i=0;i<cs.length-1;i++){ let a=cs[i], b=cs[i+1]; const piece=t.slice(a,b); a+=piece.length-piece.trimStart().length;
    if(a>=b) continue; const p=t.slice(a,b);
    if(spans.length&&!SB_KEY_RE.test(p)&&!/^(Str|Fort)\b/.test(p)) spans[spans.length-1][1]=b; else spans.push([a,b]); }
  for(let [a,b] of spans){
    const p=t.slice(a,b).replace(/[\s;,.]+$/,''); if(!p) continue;
    let m=p.match(SB_KEY_RE), key=m?m[1]:'', vs=a+(m?m[0].length:0);
    if(m&&!p.slice(m[0].length).trim()) continue;
    if(/^Talents?/.test(key)) key='Talent'+(key.match(/\(([^)]*)\)/)?' ('+key.match(/\(([^)]*)\)/)[1]+')':'');
    if(/^Bonus Feats?$/.test(key)) key='Bonus Feats';
    if(key==='Fort'||key==='SV'){ key='Saves'; if(!/^SV/.test(p)) vs=a; }
    if(key==='Str'){ key='Abilities'; vs=a; }
    out.push({k:key, text:t.slice(vs,a+p.length), segs:tidySegs(sliceSegs(segs,vs,a+p.length))});
  } }
function statFromBlocks(blocks,i){ // returns {kind,name,cr,head,fields,next} or null
  const b=blocks[i];
  if(b.t==='h'){ const m=b.text.match(/^(.+?)\s*\(CR\s*([\d/½]+)\)\s*$/); if(!m) return null;
    const ps=[]; let j=i+1; while(j<blocks.length&&blocks[j].t==='p') ps.push(blocks[j++]);
    const all=ps.map(p=>segText(p.segs)).join('\n'); if(!/\bhp \d/.test(all)||!/\b(Def|Atk) /.test(all)||ps.length<3) return null;
    const fields=[]; let typeLine='';
    ps.forEach((p,k)=>{ const t=segText(p.segs);
      if(k===0&&!SB_KEY_RE.test(t)){ const [ty,...rest]=t.split(/;\s*/); typeLine=ty; const off=ty.length; const tail=t.slice(off).replace(/^;\s*/,''); if(tail) fieldsFromSegs(sliceSegs(p.segs,t.length-tail.length,t.length),fields); }
      else fieldsFromSegs(p.segs,fields); });
    return {name:m[1],cr:m[2],type:typeLine,fields,next:j,id:b.id,hlvl:b.lvl}; }
  if(b.t==='p'){ let t=segText(b.segs), segs0=b.segs, k0=i+1;
    // the PDF sometimes breaks one statblock line into two paragraphs: stitch them back
    if(/\bCR [\d/½]+;/.test(t)) while(k0<blocks.length&&blocks[k0].t==='p'&&!/\.\s*$/.test(t)){ const nt=segText(blocks[k0].segs);
      if(!/^[-–+\d]|^(?:Atk|Full Atk|FS|Reach|SQ|SA|AL|SV|AP|CP|Rep|Str|Dex|Con|Int|Wis|Cha|Init|Spd|Defense|BAB|Grap|hp|Mas)\b/.test(nt)) break;
      segs0=[...segs0,['',' '],...blocks[k0].segs]; t=t+' '+nt; k0++; }
    const cm=t.match(/^(?:([^;:]{1,90}?):\s*)?([^;]{0,160};\s*)?CR ([\d/½]+);\s*/);
    if(!cm||!/;\s*HD /.test(t)||!/\bhp \d/.test(t)) return null;
    const name=cm[1]||'', cls=(cm[2]||'').replace(/;\s*$/,''), cr=cm[3]; let type='';
    const fields=[]; if(cls) fields.push({k:'Classes',text:cls,segs:tidySegs(sliceSegs(segs0,(cm[1]?cm[0].indexOf(cm[2]):0),(cm[1]?cm[0].indexOf(cm[2]):0)+cls.length))});
    fieldsFromSegs(sliceSegs(segs0,cm[0].length,t.length),fields);
    const ti=fields.findIndex(x=>!x.k); if(ti>=0&&ti<=1){ type=fields[ti].text; fields.splice(ti,1); }
    let j=k0;
    while(j<blocks.length&&blocks[j].t==='p'){ const tt=segText(blocks[j].segs);
      if(!/^(Occupation|Skills|Feats|Talents?(?: \([^)]*\))?|Techniques Known|Equipment|Possessions|Special Attacks?|Special Qualities|Languages?|Bonus Feats?|Allegiances?|Wealth)\b[^:]{0,40}:/.test(tt)) break;
      fieldsFromSegs(blocks[j].segs,fields); j++; }
    return {name,cr,type,fields,next:j,core:true}; }
  return null; }
function abilBoxes(text){ const o={}; for(const m of text.matchAll(/\b(Str|Dex|Con|Int|Wis|Cha)\s+(—|-|–|\d+)/g)) o[m[1].toLowerCase()]=m[2];
  return `<div class="sbabl">${ABL6.map(([k,l])=>{ const v=o[k]; const n=v&&/\d/.test(v)?+v:null; const mod=n==null?'':sgnN(Math.floor((n-10)/2));
    return `<div><span>${l}</span><b>${v==null?'?':/\d/.test(v)?v:'—'}</b><i>${mod}</i></div>`; }).join('')}</div>`; }
function statCardHTML(s,pageTitle,lastHead,abil){
  const F={}; for(const f of s.fields){ (F[f.k]=F[f.k]||[]).push(f); }
  const val=k=>(F[k]||[]).map(f=>segsHTML(f.segs)).join('; ');
  const txt=k=>(F[k]||[]).map(f=>f.text).join('; ');
  const pill=(lab,k,alt)=>{ const t=txt(k)||txt(alt||''); if(!t) return ''; const m=k==='Spd'?t.match(/^\d+ ft/):t.match(/^[+–-]?\d+/); return `<div class="sbpill"><span>${lab}</span><b>${esc(m?m[0]:t.split(/[ ,(]/)[0])}</b></div>`; };
  const pills=[pill('hp','hp'),pill('Defense','Def','Defense'),pill('Init','Init'),pill('Speed','Spd'),pill('Base atk','Base Atk','BAB'),pill('Chakra','chakra','CP')].join('');
  const sect={d:[],o:[],s:[],g:[],e:[]}, other=[];
  for(const f of s.fields){ if(f.k==='Classes') continue; const sc=SB_SECT[f.k]||(/^Talent/.test(f.k)?'s':null);
    if(f.k==='Abilities'){ sect.s.unshift({abl:f.text}); continue; }
    const row={k:f.k,h:segsHTML(f.segs)}; if(sc) sect[sc].push(row); else other.push({k:f.k||'',h:segsHTML(f.segs)}); }
  // merge duplicate keys within a section
  const rowsHTML=rows=>rows.map(r=>r.abl?abilBoxes(r.abl):`<div class="sbrow">${r.k?`<b>${esc(SB_LABEL[r.k]||r.k)}</b> `:''}${r.h}</div>`).join('');
  const sec=(t,rows)=>rows.length?`<div class="sbsec"><div class="sbh">${t}</div>${rowsHTML(rows)}</div>`:'';
  const name=s.name||lastHead||pageTitle;
  const cls=F.Classes?`<div class="sbcls">${val('Classes')}</div>`:'';
  return `<div class="statcard"${s.id?` id="${esc(s.id)}"`:''}><div class="sbtop"><span class="sbname">${esc(NU(name))}</span><span class="sbcr">CR ${esc(s.cr)}</span></div>
    <div class="sbtype">${esc(s.type||'')}${F.AL?` · <i>Allegiance:</i> ${val('AL')}`:''}</div>${cls}
    <div class="sbpills">${pills}</div>
    ${sec('Defense',sect.d)}${sec('Offense',sect.o)}${sec('Statistics',sect.s.filter(r=>r.k!=='AL'))}${sec('Gear',sect.g)}${sec('Ecology',sect.e)}${other.length?sec('Other',other):''}${abil&&abil.length?`<div class="sbsec"><div class="sbh">Special abilities</div>${abil.map(b=>`<p class="sbab${isAbil(b)?'':' cont'}">${segsHTML(b.segs)}</p>`).join('')}</div>`:''}
    <div class="sbfoot"><button class="cmini" data-sbnpc="${esc(name)}" title="Copy this statblock into the NPC builder, where you can add feats and change it">Open in the NPC builder</button></div></div>`;
}
// ---------- creature abilities ("Improved Grab (Ex): …") move into the statblock card they belong to
const ABIL_RE=/^\s*([A-Z][A-Za-z'’\-/ ,]{1,50}?)\s*(?:\((?:Ex|Su|Sp)\))?\s*:\s/;
const NOT_ABIL=/^(Type|Size|Ability Modifiers?|Base Speed|Level Adjustment|Challenge Rating|Elemental Affinity|Free Language Skills|Other Languages|Racial Hit Dice|Racial Skills|Racial Feats|Requirements|Prerequisites?|Occupation|Feats|Talents?|Techniques(?: Known)?|Equipment|Possessions|Note|Advancement)$/i;
function isAbil(b){ if(!b||b.t!=='p'||!b.segs||!b.segs.length||!(b.segs[0][0]||'').includes('B')) return false;
  const t=segText(b.segs), m=t.match(ABIL_RE); if(!m||/\bCR [\d/½—-]+;/.test(t)) return false;
  if(/\((Ex|Su|Sp)\)\s*:/.test(t.slice(0,m[0].length+2))) return true;
  return !NOT_ABIL.test(m[1].trim()); }
function abilityPlan(x){
  const B=x.b, stats=[];
  for(let i=0;i<B.length;i++){ const s=statFromBlocks(B,i); if(s){ stats.push({start:i,end:s.next}); i=s.next-1; } }
  if(!stats.length) return null;
  const take=new Set(), give={}; let prevEnd=0, group=[];
  const runAfter=from=>{ const out=[]; let j=from;
    while(j<B.length){ if(isAbil(B[j])){ out.push(j); j++; continue; }
      if(out.length&&B[j].t==='p'&&isAbil(B[j+1])&&!statFromBlocks(B,j)){ out.push(j); j++; continue; } break; }
    return out; };
  stats.forEach((s,k)=>{
    // abilities written before the statblock, after the last heading that isn't another statblock
    let lastHead=-1, sawHead=false; const win=[];
    for(let j=prevEnd;j<s.start;j++){ const b=B[j];
      if(b.t==='h'){ lastHead=j; sawHead=true; win.length=0; continue; }
      const r=raceRun(B,j); if(r){ j=r.next-1; win.length=0; continue; }
      if(isAbil(b)) win.push(j);
      else if(win.length&&b.t==='p'&&(isAbil(B[j+1])||j+1===s.start)) win.push(j); }
    if(win.length) group=win; else if(sawHead) group=[];
    const after=runAfter(s.end);
    give[s.start]=[...group,...after]; group.forEach(j=>take.add(j)); after.forEach(j=>take.add(j));
    prevEnd=after.length?after[after.length-1]+1:s.end;
    if(after.length&&!win.length) group=[];
  });
  return {take,give};
}
function abilitiesFor(pid,name){ // ability text for one statblock, for the NPC builder's notes
  const x=(typeof P!=='undefined'&&P||[]).find(p=>p.id===pid); if(!x) return [];
  const pl=abilityPlan(x); if(!pl) return [];
  const norm=s=>String(s||'').toLowerCase().replace(/[^a-z0-9]/g,''); let head=x.t, best=null;
  for(let j=0;j<x.b.length;j++){ const b=x.b[j]; const s=statFromBlocks(x.b,j);
    if(s){ const nm=s.name||head; if(!best||norm(nm)===norm(name)) best={j,hit:norm(nm)===norm(name)}; if(best.hit) break; j=s.next-1; continue; }
    if(b.t==='h') head=b.text; }
  return best?(pl.give[best.j]||[]).map(j=>segText(x.b[j].segs).trim()):[]; }
function blockGroup(x,i,ctx){ // called by showPage for each block; returns {html,next} when a run is replaced
  const b=x.b[i];
  if(i===0&&!ctx.didTable){ ctx.didTable=true; const t=raceTable(x); if(t) ctx.pre=t; }
  if(i===0&&!ctx.plan){ ctx.plan=abilityPlan(x)||{take:new Set(),give:{}}; }
  if(ctx.plan.take.has(i)) return {html:'',next:i+1};
  const card=s=>{ const ab=(ctx.plan.give[i]||[]).map(j=>x.b[j]); return statCardHTML(s,x.t,ctx.head,ab); };
  if(b.t==='h'){ const s=statFromBlocks(x.b,i); if(s) return {html:card(s),next:s.next,raw:s}; ctx.head=b.text;
    if(ctx.pre&&(raceRun(x.b,i+1)||raceRun(x.b,i+2))){ const p=ctx.pre; ctx.pre=''; return {pre:p}; } return null; }
  if(b.t==='p'){
    const s=statFromBlocks(x.b,i); if(s) return {html:card(s),next:s.next,raw:s};
    const r=raceRun(x.b,i); if(r) return {html:raceCardHTML(r),next:r.next};
  }
  return null; }

document.addEventListener('click',e=>{ const a=e.target.closest('[data-sbnpc]'); if(!a) return; e.preventDefault();
  const pid=(location.hash.slice(1).split('/')[0]||'').split('#')[0], nm=a.dataset.sbnpc;
  Promise.all([presetsLoad(),bdLoad()]).then(([P])=>{ const norm=s=>s.toLowerCase().replace(/[^a-z0-9]/g,'');
    const x=P.find(p=>p.pid===pid&&norm(p.n)===norm(nm))||P.find(p=>norm(p.n)===norm(nm))||P.find(p=>p.pid===pid);
    if(!x){ location.hash='npcs'; return; }
    try{ const n=parseStatblock(x.t); n.from={pid:x.pid,src:x.src,name:x.n};
      const ab=abilitiesFor(x.pid,x.n); if(ab.length) n.notes=[ab.join('\n'),n.notes].filter(Boolean).join('\n');
      openFromNpc(n); }catch(err){ location.hash='npcs'; } }); });
