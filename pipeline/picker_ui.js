// ---- Browse pickers: a searchable window with summaries, categories and prerequisite checks,
// used by the character builder and the NPC builder instead of long drop-down lists.
const PK={};
function sectionOf(h){ // blocks under a '#page' or '#page--anchor' link
  h=(h||'').replace(/^#/,''); const p=P.find(p=>p.id===h); if(p) return p.b;
  for(const p of P){ const i=p.b.findIndex(b=>b.id===h); if(i<0) continue; const a=p.b[i];
    if(a.t!=='h'){ // an anchor on a paragraph (a talent or ability written inline as "Name: text"): that paragraph plus its own Prerequisite/Special lines
      const out=[a], TX=b=>b.text||(b.segs||[]).map(s=>s[1]).join('');
      for(const b of p.b.slice(i+1)){ if(b.t==='h'||(b.t==='p'&&/^[A-Z][\w' /–-]{2,40}:/.test(TX(b))&&!/^(Prerequisites?|Special|Normal|Note):/.test(TX(b)))) break; out.push(b); }
      return out; }
    const lv=a.lvl||9, out=[];
    for(const b of p.b.slice(i+1)){ if(b.t==='h'&&(b.lvl||9)<=lv) break; out.push(b); } return out; }
  return [];
}
function blocksHTML(bl){ return bl.map(b=>b.t==='p'?para(b):b.t==='table'?tableHTML(b):b.t==='msrd'?msrdHTML(b):b.t==='h'?`<h5>${esc(NU(b.text))}</h5>`:
  b.t==='note'?`<div class="note">${segsHTML(b.segs)}</div>`:b.t==='aside'?`<div class="asidebox">${segsHTML(b.segs)}</div>`:'').join(''); }
// prerequisite check. ctx = {score(a), bab, level, ranks(name), feats:Set(lowercase), hasLevel}
const AB_N={str:'str',strength:'str',dex:'dex',dexterity:'dex',con:'con',constitution:'con',int:'int',intelligence:'int',wis:'wis',wisdom:'wis',cha:'cha',charisma:'cha'};
function preCheck(pre,ctx){
  if(!pre) return [];
  return pre.split(/,\s*|;\s*|\s+and\s+(?=[A-Z])/).map(s=>s.trim().replace(/\.$/,'')).filter(Boolean).map(t=>{
    let m, ok=null;
    if(m=t.match(/^(Str|Dex|Con|Int|Wis|Cha)\w*\s+(\d+)/i)){ const v=ctx.score(AB_N[m[1].toLowerCase()]); ok=v==null?null:v>=+m[2]; }
    else if(m=t.match(/base attack bonus\s*\+?(\d+)/i)) ok=ctx.bab>=+m[1];
    else if(/1st level only/i.test(t)) ok=ctx.level<=1;
    else if(m=t.match(/(?:character level|^level)\s*(\d+)|^(\d+)(?:st|nd|rd|th)[- ]level/i)) ok=ctx.level>=+(m[1]||m[2]);
    else if(m=t.match(/^(.+?)\s+(\d+)\s+ranks?$/i)){ const r=ctx.ranks(m[1]); ok=r==null?null:r>=+m[2]; }
    else if(BD.ft[t.toLowerCase()]) ok=ctx.feats.has(t.toLowerCase());
    else if(m=t.match(/^(.+?)\s*\((.+)\)$/)) { if(BD.ft[m[1].toLowerCase()]) ok=[...ctx.feats].some(f=>f.startsWith(m[1].toLowerCase())); }
    return {t,ok};
  });
}
function charCtx(c){ const D=calc(c);
  return {score:a=>{ const s=c.abil[a]; const v=s&&(s.t!==''&&s.t!=null?s.t:s.s); return v===''||v==null?null:+v; },
    bab:D.bab, level:D.level, feats:new Set(c.feats.map(f=>f.toLowerCase())),
    ranks:n=>{ n=n.toLowerCase().replace(/\s*\(.*\)$/,''); const k=BD.skills.find(s=>s.n.toLowerCase()===n); if(!k) return null; return Math.max(0,...c.skills.filter(s=>s.n===k.n).map(s=>+s.r||0)); } }; }
function npcCtx(n){ const R=npcCalc(n);
  return {score:a=>R.ab[a]&&!R.ab[a].none?R.ab[a].s:null, bab:R.bab, level:R.HD||0, feats:new Set(n.feats.map(f=>f.toLowerCase())),
    ranks:x=>{ x=x.toLowerCase().replace(/\s*\(.*\)$/,''); const k=BD.skills.find(s=>s.n.toLowerCase()===x); if(!k) return null; return Math.max(0,...n.skills.filter(s=>s.n===k.n).map(s=>+s.r||0)); } }; }

function techFullHTML(t){ // the technique's whole entry: requirements, every stat line, and its full text
  const stats=Object.entries(t.fields||{}).map(([k,v])=>`<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join('');
  const body=(t.body||[]).map(s=>{ const tx=segText(s); return /^-/.test(tx)?`<p class="li">• ${segsHTML(s).replace(/^-\s*/,'')}</p>`:`<p>${segsHTML(s)}</p>`; }).join('');
  return `${t.req&&t.req.length?`<div class="req">${segsHTML(t.req)}</div>`:''}<dl class="stats">${stats}</dl>${body}<p class="small"><a class="x" href="#${t.id}">Open the technique's page →</a></p>`; }
// ---- item lists
function featItems(){ return BD.feats.map(f=>({n:f.n,key:f.n,s:f.s,pre:f.pre,cats:f.th,src:f.src,tags:f.tag||[],h:f.h})); }
function techItems(){ const segT=x=>Array.isArray(x)?x.map(s=>s[1]).join(''):String(x||'');
  return T.filter(t=>!t.see).map(t=>{ const f=t.fields||{}; const b=(t.body||[]).map(segT).find(x=>x.trim().length>20)||'';
    return {n:t.romaji,sub:t.english||'',key:t.id,s:shortTxt(b,180),cats:[t.category||'Other'],rank:parseInt(t.rank)||0,
      facts:[['Rank',f.Rank||t.rank],['Chakra',f['Chakra Cost']],['Time',f.Time],['Learn DC',f['Learn DC']],['Perform',f['Perform requirements']]].filter(x=>x[1]),
      line:t.typeline||'',h:'#'+t.id,tech:t}; }); }
function occFacts(o){ return [o.age?['Age',o.age+'+']:null,o.sk?['Class skills',`choose ${o.nsk||1} of ${o.sk.length}`]:null,
  o.feats?['Bonus feat',o.feats.length===1?o.feats[0]:`choose 1 of ${o.feats.length}`]:null,o.w?['Wealth','+'+o.w]:null,o.rep?['Reputation','+'+o.rep]:null].filter(Boolean); }
function listItems(arr,cat){ return arr.map(o=>({n:o.n,key:o.n,s:o.s||'',facts:o.f||(o.sk||o.feats?occFacts(o):[]),cats:[cat(o)],src:o.src,h:o.h})); }
function shortTxt(t,n){ t=(t||'').replace(/\s+/g,' ').trim(); const m=t.match(new RegExp('^(.{30,'+n+'}?[.!?])(\\s|$)')); return m?m[1]:t.length<=n?t:t.slice(0,n).replace(/\s\S*$/,'')+'…'; }

// ---- the window
function openPicker(o){ // {title, items, ctx?, have?:Set(keys), onPick(item), note?, ranks?}
  PK.o=o; PK.q=''; PK.cat=''; PK.ok=false; PK.open=null; PK.lim=60; PK.rk=0;
  const cats=[...new Set(o.items.flatMap(i=>i.cats||[]))].sort((a,b)=>a==='Other'?1:b==='Other'?-1:a.localeCompare(b));
  const cnt=c=>o.items.filter(i=>(i.cats||[]).includes(c)).length;
  let box=document.getElementById('pkBox'); if(!box){ box=document.createElement('div'); box.id='pkBox'; document.body.appendChild(box); }
  box.innerHTML=`<div class="pkback"></div><div class="pkwin" role="dialog" aria-label="${esc(o.title)}">
    <div class="pkhead"><b>${esc(o.title)}</b><button class="cmini" id="pkX" aria-label="Close">✕</button></div>
    ${o.note?`<p class="muted small pknote">${o.note}</p>`:''}
    <div class="pkbar"><input id="pkQ" type="search" placeholder="Search names and descriptions…" autocomplete="off">
      ${o.ctx||o.check?`<label class="pkok"><input type="checkbox" id="pkOk"> Only ones I qualify for</label>`:''}
      ${o.ranks?`<label class="pkok">Max rank <select id="pkRk"><option value="0">any</option>${[1,2,3,4,5,6,7,8,9,10].map(r=>`<option>${r}</option>`).join('')}</select></label>`:''}</div>
    <div class="pkchips"><button class="pkchip on" data-cat="">All <small>${o.items.length}</small></button>${cats.map(c=>`<button class="pkchip" data-cat="${esc(c)}">${esc(c)} <small>${cnt(c)}</small></button>`).join('')}</div>
    <div class="pklist" id="pkList"></div></div>`;
  box.style.display='block'; document.body.classList.add('pkopen');
  const q=box.querySelector('#pkQ'); q.focus();
  q.oninput=()=>{ PK.q=q.value.trim().toLowerCase(); PK.lim=60; pkDraw(); };
  const ok=box.querySelector('#pkOk'); if(ok) ok.onchange=()=>{ PK.ok=ok.checked; pkDraw(); };
  const rk=box.querySelector('#pkRk'); if(rk) rk.onchange=()=>{ PK.rk=+rk.value; pkDraw(); };
  box.onclick=e=>{ const t=e.target;
    if(t.classList.contains('pkback')||t.id==='pkX') return closePicker();
    const ch=t.closest('.pkchip'); if(ch){ PK.cat=ch.dataset.cat; box.querySelectorAll('.pkchip').forEach(x=>x.classList.toggle('on',x===ch)); PK.lim=60; return pkDraw(); }
    const ad=t.closest('[data-pkadd]'); if(ad){ const it=PK.vis[+ad.dataset.pkadd]; o.onPick(it); if(o.have&&!it.rep) o.have.add(it.key);
      if(o.ctx) o.ctx=o.refresh?o.refresh():o.ctx; ad.textContent='Added ✓'; if((o.repeat||it.rep)&&o.items===PK.o.items){ setTimeout(()=>{ ad.textContent=(o.verb||'Add')+' another'; },700); } else ad.disabled=true; if(o.check&&PK.o===o&&document.getElementById('pkBox').innerHTML) pkDraw(); return; }
    const dt=t.closest('[data-pkmore]'); if(dt){ const i=+dt.dataset.pkmore; const card=dt.closest('.pkcard'); const d=card.querySelector('.pkfull');
      if(d.innerHTML){ d.innerHTML=''; dt.textContent='Full rules ▾'; } else { const it=PK.vis[i]; d.innerHTML=(it.tech?techFullHTML(it.tech):blocksHTML(sectionOf(it.h)))||'<p class="muted">No further text.</p>'; dt.textContent='Hide rules ▴'; } return; }
    if(t.id==='pkMore'){ PK.lim+=80; return pkDraw(); }
    const a=t.closest('a[href^="#"]'); if(a) closePicker(); };
  document.addEventListener('keydown',pkKey);
  pkDraw();
}
function pkKey(e){ if(e.key==='Escape') closePicker(); }
function closePicker(){ const b=document.getElementById('pkBox'); if(b){ b.style.display='none'; b.innerHTML=''; } document.body.classList.remove('pkopen'); document.removeEventListener('keydown',pkKey); if(PK.o&&PK.o.onClose) PK.o.onClose(); }
function pkDraw(){ const o=PK.o, words=PK.q.split(/\s+/).filter(Boolean);
  let v=o.items.filter(i=>(!PK.cat||(i.cats||[]).includes(PK.cat))&&(!PK.rk||!i.rank||i.rank<=PK.rk));
  if(words.length){ v=v.map(i=>{ const nm=(i.n+' '+(i.sub||'')).toLowerCase(), all=(nm+' '+(i.s||'')+' '+(i.pre||'')+' '+(i.cats||[]).join(' ')+' '+(i.line||'')).toLowerCase();
      if(!words.every(w=>all.includes(w))) return null; return [words.every(w=>nm.includes(w))?(nm.startsWith(words[0])?0:1):2,i]; }).filter(Boolean)
      .sort((a,b)=>a[0]-b[0]||a[1].n.length-b[1].n.length||a[1].n.localeCompare(b[1].n)).map(x=>x[1]); }
  const chk=i=>o.check?o.check(i):o.ctx?preCheck(i.pre,o.ctx):[];
  if(PK.ok) v=v.filter(i=>chk(i).every(c=>c.ok!==false));
  PK.vis=v.slice(0,PK.lim);
  const card=(i,k)=>{ const cs=chk(i), have=o.have&&o.have.has(i.key), bad=cs.some(c=>c.ok===false);
    return `<div class="pkcard${bad?' pkbad':''}"><div class="pkt"><span class="pkn">${esc(i.n)}${i.sub?` <small>${esc(i.sub)}</small>`:''}</span>
      ${(i.cats||[]).map(c=>`<span class="pkcat">${esc(c)}</span>`).join('')}${(i.tags||[]).map(c=>`<span class="pkcat pktag">${esc(c)}</span>`).join('')}
      ${i.src&&i.src!=='Core rulebook'?`<span class="pksrc">${esc(i.src)}</span>`:''}
      <span class="pkact"><button class="cmini" data-pkmore="${k}">Full rules ▾</button> <button class="cbtn pkadd" data-pkadd="${k}"${have&&!o.repeat?' disabled':''}>${have&&!o.repeat?'Added ✓':o.verb||'Add'}</button></span></div>
      ${i.line?`<div class="muted small">${esc(i.line)}</div>`:''}
      <div class="pks">${esc(i.s||'')}</div>
      ${i.facts&&i.facts.length?`<div class="pkfacts">${i.facts.map(([a,b])=>`<span><b>${esc(a)}</b> ${esc(b)}</span>`).join('')}</div>`:''}
      ${i.pre?`<div class="pkpre"><b>Requires</b> ${cs.length?cs.map(c=>`<span class="pq ${c.ok===true?'ok':c.ok===false?'no':'unk'}" title="${c.ok===true?'You meet this':c.ok===false?'You don\'t meet this yet':'Check this yourself'}">${c.ok===true?'✓ ':c.ok===false?'✗ ':''}${esc(c.t)}</span>`).join(''):esc(i.pre)}</div>`:''}
      <div class="pkfull"></div></div>`; };
  document.getElementById('pkList').innerHTML=(v.length?'':`<p class="muted">Nothing matches. Try fewer words${PK.ok?', or untick “Only ones I qualify for”':''}.</p>`)
    +PK.vis.map(card).join('')+(v.length>PK.lim?`<button class="cbtn" id="pkMore">Show more (${v.length-PK.lim} left)</button>`:'');
}

// ---- hooks for the two builders
function pickFeat(target){ // target: 'char' or 'npc'
  const isC=target==='char', obj=isC?SH.c:NP.n;
  openPicker({title:'Browse feats', items:featItems(), repeat:true, ctx:isC?charCtx(obj):npcCtx(obj), refresh:()=>isC?charCtx(obj):npcCtx(obj), have:new Set(obj.feats),
    note:'Each feat shows what it does in one line. <span class="pq ok">✓</span> means you meet that requirement, <span class="pq no">✗</span> means you don\'t yet, and grey ones (class features, ages and so on) you check yourself. Open <i>Full rules</i> for the complete text.',
    onPick:i=>{ obj.feats.push(i.n); }, onClose:()=>{ if(isC){ drawSheet(); persist(); } else { npcDraw(); npcPersist(); } }});
}
function pickTech(target){ const isC=target==='char', obj=isC?SH.c:NP.n;
  const have=new Set(isC?obj.techs.map(x=>x.id):obj.techs);
  openPicker({title:'Browse techniques', items:techItems(), ranks:true, have,
    note:'Pick a type to narrow the list, and use <i>Max rank</i> to hide techniques above your level. Each card shows the rank, chakra cost, and the Learn and Perform numbers.',
    onPick:i=>{ if(isC){ if(!obj.techs.some(x=>x.id===i.key)) obj.techs.push({id:i.key,m:0}); } else if(!obj.techs.includes(i.key)) obj.techs.push(i.key); },
    onClose:()=>{ if(isC){ drawSheet(); persist(); } else { npcDraw(); npcPersist(); } }});
}
function pickOne(kind,target){ const isC=target==='char', obj=isC?SH.c:NP.n;
  const arr=kind==='race'?BD.races:BD.occupations;
  const cat=kind==='race'?(o=>/^Human/.test(o.n)?'Human':'Nonhuman'):(o=>/Clan/.test(o.n)?'Shinobi clans':'Starting occupations');
  openPicker({title:kind==='race'?'Choose a race':'Choose a starting occupation', items:listItems(arr,cat), verb:'Choose', have:new Set([obj[kind==='race'?'race':'occupation']]),
    note:kind==='race'?'Your race sets ability adjustments, size and speed.':'Your occupation gives a few extra class skills, a feat or bonus, and sometimes a prerequisite such as age.',
    onPick:i=>{ obj[kind==='race'?'race':'occupation']=i.n; closePicker(); }, onClose:()=>{ if(isC){ drawSheet(); persist(); } else { npcDraw(); npcPersist(); } }});
}
document.addEventListener('click',e=>{ const b=e.target.closest('[data-pick]'); if(!b) return; e.preventDefault();
  const [k,t]=b.dataset.pick.split(':'); if(k==='weapon') pickWeapon(+t); else if(k==='armor') pickArmor(); else if(k==='gear') pickGear(); else if(k==='talent') pickTalent(t); else if(k==='feat') pickFeat(t); else if(k==='tech') pickTech(t); else pickOne(k,t); });
function pickTalent(cid){ const c=SH.c, cl=BD.cls[cid]; if(!cl||!cl.tal) return;
  const mine=()=>c.tal.filter(t=>t.c===cid).map(t=>cl.tal.find(x=>x.n===t.n)).filter(Boolean);
  const k=c.classes.find(x=>x.c===cid)||{c:cid,lv:0}, allow=talentsAllowed(k);
  openPicker({title:`${cl.n} talents`, items:cl.tal.map(t=>({n:t.n,key:t.n,rep:t.rep,s:t.s+(t.rep?' (Can be taken more than once.)':''),pre:t.pre,cats:[t.tr+' tree'],h:t.h})), have:new Set(c.tal.filter(t=>t.c===cid&&!(cl.tal.find(x=>x.n===t.n)||{}).rep).map(t=>t.n)),
    check:i=>talCheck(cl,i.pre,mine()),
    note:'Talents come in trees. Most trees must be taken in order: the ✓ and ✗ show whether you have the talents each one needs. Talents that change numbers on your sheet are added for you.',
    onPick:i=>{ if(!(cl.tal.find(x=>x.n===i.n)||{}).rep&&c.tal.some(t=>t.c===cid&&t.n===i.n)) return; c.tal.push({c:cid,n:i.n}); if(c.tal.filter(t=>t.c===cid).length>=allow) closePicker(); }, onClose:()=>{ drawSheet(); persist(); }});
}
// ---- equipment
const eqFacts=(x,keys)=>keys.map(([k,l,f])=>x[k]?[l,f?f(x[k]):x[k]]:null).filter(Boolean);
const WKEYS=[['dmg','Damage'],['crit','Critical'],['dt','Type'],['rng','Range',v=>/\d$/.test(v)?v+' ft.':v],['burst','Burst'],['ref','Reflex DC'],['wt','Weight'],['sz','Size'],['dc','Purchase DC'],['res','Restriction']];
const AKEYS=[['bon','Armor bonus'],['np','Nonproficient'],['maxdex','Max Dex'],['pen','Penalty'],['spd','Speed',v=>v+' ft.'],['wt','Weight'],['dc','Purchase DC'],['res','Restriction']];
const GKEYS=[['sz','Size'],['wt','Weight'],['dc','Purchase DC'],['res','Restriction']];
function pickWeapon(i){ const c=SH.c;
  openPicker({title:'Choose a weapon', items:BD.eq.w.map((w,k)=>({n:w.n,key:w.cat+'|'+w.n,s:w.s||'',facts:eqFacts(w,WKEYS),cats:[w.cat],h:w.h,_w:w})), verb:'Choose',
    note:'Picking a weapon fills in its stats and works out its attack bonus (with −4 if you lack the proficiency feat for its group, and +1 for a matching Weapon Focus). You can still edit any field afterwards.',
    onPick:it=>{ const w=it._w; const rng=/\d$/.test(w.rng)?w.rng+' ft.':w.rng;
      c.weapons[i]=Object.assign({},{name:w.n,cat:w.cat,h:w.h,dmg:w.dmg,crit:w.crit,range:rng,weight:w.wt,type:w.dt,size:w.sz,
        props:[w.burst?'burst '+w.burst:'',w.ref?'Reflex DC '+w.ref:'',w.res&&w.res!=='—'?'restriction '+w.res:''].filter(Boolean).join(', '),
        k:w.cat==='Explosives'||(/\d/.test(w.rng)&&/bow|blowgun|shuriken|needle|throwing|crossbow|spear/i.test(w.n))?'ranged':'melee', am:(c.weapons[i]||{}).am||0});
      closePicker(); }, onClose:()=>{ drawSheet(); persist(); }});
}
function pickArmor(){ const c=SH.c;
  openPicker({title:'Choose armor', items:BD.eq.a.map(a=>({n:a.n,key:a.n,s:a.s||'',facts:eqFacts(a,AKEYS),cats:[a.cat+' armor'],tags:[a.type],src:a.src,h:a.h,_a:a})), verb:'Wear',
    note:'Armor fills in your Defense equipment bonus, Max Dex, armor penalty and speed. Without the Armor Proficiency feat for its weight you get the smaller nonproficient bonus; the sheet switches automatically when you add the feat.',
    onPick:it=>{ const a=it._a; c.armor={name:a.n,cat:a.cat,h:a.h,bon:n0(a.bon),np:n0(a.np),type:a.cat+' / '+a.type,equip:n0(a.bon),pen:n0(a.pen),maxdex:n0(a.maxdex),speed:a.spd,weight:a.wt,size:'',props:a.res&&a.res!=='—'?'restriction '+a.res:''};
      closePicker(); }, onClose:()=>{ drawSheet(); persist(); }});
}
function pickGear(){ const c=SH.c;
  openPicker({title:'Browse gear', items:[...BD.eq.g.map(g=>({n:g.n,key:g.n,s:g.s||'',facts:eqFacts(g,GKEYS),cats:[g.cat],h:g.h,_g:g})),
      ...BD.eq.w.filter(w=>w.cat==='Explosives').map(w=>({n:w.n,key:w.n,s:w.s||'',facts:eqFacts(w,WKEYS),cats:['Explosives'],h:w.h,_g:w}))], repeat:true,
    note:'Each item is added to your gear list with its weight. Add the same item again for more of it.',
    onPick:it=>{ const g=it._g; c.gear.push({item:g.n,wt:g.wt&&/\d/.test(g.wt)?g.wt:'',h:g.h}); }, onClose:()=>{ drawSheet(); persist(); }});
}
// one-line summary of a chosen feat, occupation or race (for the sheets)
function featSum(f){ const m=BD.ft[f.toLowerCase()]||BD.ft[f.toLowerCase().replace(/\s*\(.*\)$/,'')]; return m&&m.s?`<small class="fsum">${esc(m.s)}</small>`:''; }
