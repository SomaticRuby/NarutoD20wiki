// ---- character builder: #characters (my characters + party), #sheet/<id> (edit), #party/<id> (read-only), #c=<code> (shared)
let BD=null;
const bdLoad=()=>BD?Promise.resolve(BD):fetch('builder.json').then(r=>r.json()).then(d=>{BD=d;BD.cls=Object.fromEntries(d.classes.map(c=>[c.id,c]));BD.clsByName=Object.fromEntries(d.classes.map(c=>[c.n.toLowerCase(),c]));BD.sk=Object.fromEntries(d.skills.map(s=>[s.n,s]));BD.ft=Object.fromEntries(d.feats.map(f=>[f.n.toLowerCase(),f]));return d;});
const LS={get(k,d){try{const v=localStorage.getItem(k);return v?JSON.parse(v):d;}catch(e){return d;}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v));return true;}catch(e){return false;}}};
const MYK='nd20.chars', PTK='nd20.party';
const ABL=['str','dex','con','int','wis','cha'], AB3={str:'Str',dex:'Dex',con:'Con',int:'Int',wis:'Wis',cha:'Cha'};
const ABFULL={str:'Strength',dex:'Dexterity',con:'Constitution',int:'Intelligence',wis:'Wisdom',cha:'Charisma'};
const TTYPES=[['Chakra Control','wis'],['Fuinjutsu','int'],['Genjutsu','cha'],['Ninjutsu','int'],['Taijutsu','str']];
const n0=v=>{const x=parseInt(v,10);return isNaN(x)?0:x;};
const sgn=v=>(v>=0?'+':'')+v;

function blankChar(){
  return {v:1,id:'c'+Date.now().toString(36)+Math.random().toString(36).slice(2,6),name:'',player:'',campaign:'',xp:'',occupation:'',race:'',
    age:'',gender:'',height:'',weight:'',eyes:'',hair:'',skin:'',
    abil:Object.fromEntries(ABL.map(a=>[a,{s:10,t:''}])),classes:[{c:'strong-hero',lv:1}],
    hp:{max:'',cur:''},chakra:{cur:'',misc:0,res:'',resMisc:0},def:{equip:0,misc1:0,misc2:0},size:0,initMisc:0,speedMisc:0,nat:{p:'',s:[]},
    saves:{fort:0,ref:0,will:0},atk:{melee:0,ranged:0},repMisc:0,ap:'',wealth:'',
    weapons:[{},{},{}],armor:{},skills:[],feats:[],special:'',talents:'',techs:[],gear:[],load:'',allegiances:'',languages:'',notes:'',
    learnMisc:{},dcMisc:{},fail:{mob:'',conc:'',seals:''},occ:{n:'',sk:[],feat:''},rf:{n:'',feat:''},tal:[]};
}
function normChar(c){
  if(c&&c.speedMisc==null&&c.speed!=null&&n0(c.speed)&&n0(c.speed)!==30) c.speedMisc=n0(c.speed)-30;
  const b=blankChar(); c=Object.assign(b,c||{});
  for(const a of ABL) c.abil[a]=Object.assign({s:10,t:''},c.abil[a]||{});
  for(const k of ['hp','chakra','def','saves','atk','armor','learnMisc','dcMisc','fail','occ','rf','nat']) c[k]=Object.assign({},b[k],c[k]||{});
  if(!Array.isArray(c.occ.sk)) c.occ.sk=[];
  for(const k of ['weapons','classes','skills','feats','techs','gear','tal']) if(!Array.isArray(c[k])) c[k]=b[k];
  while(c.weapons.length<3) c.weapons.push({});
  if(BD){ // one row per skill (sub-skills such as Craft may have several rows)
    const have=new Set(c.skills.map(s=>s.n));
    for(const s of BD.skills) if(!have.has(s.n)) c.skills.push({n:s.n,sub:'',r:'',m:''});
    const order=Object.fromEntries(BD.skills.map((s,i)=>[s.n,i]));
    c.skills.sort((a,b)=>(order[a.n]??999)-(order[b.n]??999)||(a.sub||'').localeCompare(b.sub||''));
  }
  return c;
}
function compactChar(c){ // smaller files and links: drop untouched skill rows and empty weapon slots
  const o=JSON.parse(JSON.stringify(c));
  o.skills=o.skills.filter(s=>s.r!==''&&s.r!=null&&+s.r||s.m!==''&&+s.m||s.sub||s.cs!=null);
  o.weapons=o.weapons.filter(w=>Object.values(w).some(v=>v!==''&&v!=null));
  return o;
}

// ---- rules: everything the sheet works out for you
// ---- feats that change numbers on the sheet (fixed bonuses checked against the book's text)
const FEAT_NUM={ // name: {sv:{fort:2}, init, chakra, reserve, rep, sk:{skill:amt}, dc:{type:1}}
  'great fortitude':{sv:{fort:2}}, 'lightning reflexes':{sv:{ref:2}}, 'iron will':{sv:{will:2}},
  'improved initiative':{init:4}, 'epic speed':{speed:30}, 'improved chakra pool':{chakra:3,reserve:1}, 'renown':{rep:3}, 'low profile':{rep:-3},
  'windfall':{sk:{'Profession':1}}, 'harmony':{sk:{'Chakra Control':1},dc:{'Chakra Control':1}},
  'ninjutsu adept':{sk:{'Ninjutsu':2},dc:{'Ninjutsu':1}}, 'genjutsu adept':{sk:{'Genjutsu':2},dc:{'Genjutsu':1}},
  'taijutsu adept':{sk:{'Taijutsu':2},dc:{'Taijutsu':1}}, 'fuinjutsu adept':{sk:{'Fuinjutsu':2},dc:{'Fuinjutsu':1}} };
const FEAT_HAND={ // applied by hand: what to do
  'toughness':'+3 hit points each time: include them in your Hit points total.',
  'windfall':'+3 Wealth bonus each time: add it to your Wealth bonus.',
  'genin':'+1 Wealth and +1 on one skill you choose: type it in that skill\'s Misc.',
  'chuunin':'+3 Wealth and +2 on one skill you choose: type it in that skill\'s Misc.',
  'jounin':'Wealth and a skill bonus you choose (see the feat): type them in Wealth and that skill\'s Misc.',
  'educated':'+2 on two Knowledge skills you choose: type +2 in their Misc.',
  'builder':'+2 on two Craft skills you choose: type +2 in their Misc.',
  'creative':'+2 on two of Craft (visual art), Craft (writing), Perform: type +2 in their Misc.',
  'genius ninja':'+2 Learn checks for one technique type you choose: write the type in brackets, e.g. Genius Ninja (Ninjutsu), and it is added.',
  'weapon focus':'+1 attack with one weapon: add it to that weapon\'s attack bonus.',
  'brawl':'+1 to hit with unarmed attacks: add it to your unarmed attack.', 'improved brawl':'+2 to hit with unarmed attacks: add it to your unarmed attack.',
  'dodge':'+1 Defense against one chosen opponent only, so it isn\'t added to Defense.', 'defensive martial arts':'+1 Defense against melee attacks only.',
  'point blank shot':'+1 attack and damage within 30 feet only.', 'combat expertise':'Trade attack for Defense when you choose to.' };
const raceOf=c=>BD.races.find(o=>o.n.toLowerCase()===(c.race||'').trim().toLowerCase())||null;
const occOf=c=>BD.occupations.find(o=>o.n.toLowerCase()===(c.occupation||'').trim().toLowerCase())||null;
// ---- elemental chakra natures (Chakra chapter, Elemental Chakra Nature)
const NATURES={Earth:{sub:'doton',w:'Lightning',s:'Water',d:'Earth'},Fire:{sub:'katon',w:'Water',s:'Wind',d:'Fire'},Lightning:{sub:'raiton',w:'Wind',s:'Earth',d:'Electricity'},
  Water:{sub:'suiton',w:'Earth',s:'Fire',d:'Water'},Wind:{sub:'fuuton',w:'Fire',s:'Lightning',d:'Wind'},Ice:{sub:'hyouton',sp:1,d:'Cold'},Wood:{sub:'mokuton',sp:1,d:'Wood'}};
const NAT_SUB=Object.fromEntries(Object.entries(NATURES).map(([n,v])=>['subtype-'+v.sub,n]));
const natLearn=L=>L>=21?5:L>=16?4:L>=11?3:L>=6?2:L>=1?1:0, natRes=L=>L>=20?15:L>=15?10:L>=10?5:0, natSec=L=>(L>=11)+(L>=16)+(L>=21);
const natKnown=c=>new Set([c.nat.p,...(c.nat.s||[])].filter(Boolean));
const raceAffinity=r=>{ const v=r&&(r.x||[]).find(([k])=>k==='Elemental Affinity'); const m=v&&v[1].match(/^(Earth|Fire|Lightning|Water|Wind)\b/); return m?m[1]:''; };
function natureHTML(c,ro){ const L=calc(c).level, p=c.nat.p, N=NATURES[p], known=natKnown(c), ra=raceAffinity(raceOf(c));
  const sub=n=>{ const v=NATURES[n]; return `<a class="x" href="#subtype-${v.sub}">${v.sub[0].toUpperCase()+v.sub.slice(1)}</a>`; };
  let info='';
  if(N){ const lb=natLearn(L), er=natRes(L);
    info=`<li><b>${esc(p)} affinity:</b> +${lb} on Learn checks for ${sub(p)} techniques${N.s?` · ${er?`${esc(NATURES[N.s].d.toLowerCase())} resistance ${er}`:`${esc(NATURES[N.s].d.toLowerCase())} resistance from 10th level`}`:''}${N.w?` · −2 on saves against chakra-based ${esc(NATURES[N.w].d.toLowerCase())} attacks`:''}</li>`; }
  const all=[...known]; if(all.length) info+=`<li><b>You can learn and perform:</b> ${all.map(sub).join(', ')} techniques.</li>`;
  return `<div class="natbox"><h5>Chakra natures <span class="muted small">${esc(String(1+natSec(L)))} by your level: an affinity at 1st, more at 11th, 16th and 21st</span></h5>
    <div class="natrow"><label class="small">Primary affinity ${ro?`<b>${esc(p||'—')}</b>`:`<select data-k="nat.p"><option value="">Choose…</option>${Object.keys(NATURES).map(n=>`<option${p===n?' selected':''}>${n}</option>`).join('')}</select>`}</label>
    <span class="small">Other natures: ${Object.keys(NATURES).filter(n=>n!==p).map(n=>ro?(c.nat.s.includes(n)?`<span class="pkcat">${n}</span> `:''):`<button class="pkchip${c.nat.s.includes(n)?' on':''}" data-nat="${n}" aria-pressed="${c.nat.s.includes(n)}">${n}</button>`).join('')}</span></div>
    ${ra?`<p class="small muted">Your race's affinity is ${esc(ra)}.</p>`:''}
    ${info?`<ul class="small natinfo">${info}</ul>`:''}
    <p class="muted small">See <a class="x" href="#chakra--elemental-chakra-nature">Elemental Chakra Nature</a>. Ice and Wood come only from special feats or bloodlines (Hyouton, Mokuton).</p></div>`; }
function syncOrigin(c){ // a new race or occupation clears the choices made for the old one
  if(c.occ.n!==(c.occupation||'')) c.occ={n:c.occupation||'',sk:[],feat:''};
  if(c.rf.n!==(c.race||'')){ c.rf={n:c.race||'',feat:''}; const ra=raceAffinity(raceOf(c)); if(ra&&!c.nat.p) c.nat.p=ra; } }
function bonusFeats(c){ // feats from race and occupation that don't count against your feat allowance
  const out=[], r=raceOf(c), o=occOf(c);
  for(const opts of (r&&r.bf)||[]){ const f=opts.length===1?opts[0]:(opts.includes(c.rf.feat)?c.rf.feat:''); if(f) out.push([f,'race']); }
  if(o&&o.free&&o.feats){ const f=o.feats.length===1?o.feats[0]:(o.feats.includes(c.occ.feat)?c.occ.feat:''); if(f) out.push([f,'occupation']); }
  return out; }
function occSkill(c,s){ // is this skill row one of the occupation's chosen class skills?
  return c.occ.sk.some(x=>{ const m=x.match(/^(.+?) \((.+)\)$/); return m?s.n===m[1]&&(s.sub||'').trim().toLowerCase()===m[2].toLowerCase():s.n===x; }); }
// ---- talents (basic classes): numbers they change, checked against the book's text. Bonuses that grow
// ("increases to +2") are written as the step each talent adds; the tree's order makes them add up.
const TAL_NUM={'strong-hero|taijutsu':{sk:{Taijutsu:1}},'strong-hero|improved taijutsu':{sk:{Taijutsu:1}},'strong-hero|advanced taijutsu':{sk:{Taijutsu:1},learn:{Taijutsu:2}},
  'tough-hero|endurance':{chakra:5},'tough-hero|improved endurance':{chakra:5},'tough-hero|advanced endurance':{chakra:5},
  'fast-hero|increased speed':{speed:5},'fast-hero|improved increased speed':{speed:5},'fast-hero|advanced increased speed':{speed:5},
  'smart-hero|ninjutsu':{reserve:2},'smart-hero|improved ninjutsu':{reserve:2},'smart-hero|advanced ninjutsu':{reserve:2,learn:{Ninjutsu:2}},
  'dedicated-hero|chakra control':{sk:{'Chakra Control':1},reserve:2},'dedicated-hero|improved chakra control':{sk:{'Chakra Control':2},reserve:2},
  'dedicated-hero|advanced chakra control':{sk:{'Chakra Control':2},reserve:2,learn:{'Chakra Control':2}},'dedicated-hero|healing knack':{sk:{'Treat Injury':2}},
  'charismatic-hero|genjutsu':{reserve:2},'charismatic-hero|improved genjutsu':{reserve:2},'charismatic-hero|advanced genjutsu':{reserve:2,learn:{Genjutsu:2}}};
const TAL_HAND={'strong-hero|melee smash':'+1 melee damage: add it to your melee weapons\' damage.','strong-hero|improved melee smash':'another +1 melee damage.','strong-hero|advanced melee smash':'another +1 melee damage.',
  'strong-hero|taijutsu':'+1 on unarmed attack rolls (the Taijutsu skill bonus is added for you).','strong-hero|improved taijutsu':'unarmed attack bonus rises to +2.','strong-hero|advanced taijutsu':'unarmed attack bonus rises to +3.',
  'tough-hero|robust':'+1 hit point per Tough level: include it in your hit points.',
  'smart-hero|ninjutsu':'+1 on Ninjutsu checks to perform and +2 to identify techniques (situational, so not added to the skill).',
  'charismatic-hero|genjutsu':'+1 on Genjutsu checks to perform and +2 to identify (situational, so not added to the skill).'};
const SAVANT_OK=['Computer Use','Craft','Decipher Script','Demolitions','Disable Device','Forgery','Investigate','Knowledge','Navigate','Repair','Research','Search'];
const talKey=(cid,n)=>cid+'|'+n.toLowerCase();
const talNeedsSkill=t=>/^(savant|skill emphasis)$/i.test(t.n);
function talentsAllowed(k){ const cl=BD.cls[k.c]; if(!cl||!cl.t) return 0; return cl.t.slice(0,Math.max(0,Math.min(20,n0(k.lv)))).reduce((s,r)=>s+(String(r[6]||'').toLowerCase().match(/talent/g)||[]).length,0); }
function talCheck(cl,pre,chosen){ // chosen: talents already taken in this class (objects from cl.tal)
  if(!pre) return [];
  const names=new Set(chosen.map(t=>t.n.toLowerCase())), trees=new Set(chosen.map(t=>t.tr.toLowerCase())), out=[];
  pre=pre.replace(/one (other )?talent from (either )?the (.+?talent tree)/ig,(m,o,e,list)=>{ const opts=list.replace(/talent tree/ig,'').split(/,\s*|\s+or\s+/).map(x=>x.trim().toLowerCase()).filter(Boolean);
    out.push({t:m,ok:opts.some(x=>trees.has(x)||names.has(x))}); return ''; });
  for(let t of pre.split(/,\s*|\s+plus\s+/).map(x=>x.trim()).filter(Boolean)){
    const m=t.match(/^either (.+) or (.+)$/i);
    if(m) out.push({t,ok:names.has(m[1].toLowerCase())||names.has(m[2].toLowerCase())});
    else if(cl.tal.some(x=>x.n.toLowerCase()===t.toLowerCase())) out.push({t,ok:names.has(t.toLowerCase())});
    else out.push({t,ok:null}); }
  return out; }
function skillLabels(c,filter){ return [...new Set(c.skills.filter(s=>!filter||filter(s.n)).map(s=>s.n+(s.sub?` (${s.sub})`:'')))]; }
// ---- equipment chosen from the wiki's tables
const allFeats=c=>[...c.feats,...bonusFeats(c).map(x=>x[0])].map(f=>f.toLowerCase().trim());
const hasFeat=(c,re)=>allFeats(c).some(f=>re.test(f));
function weaponProf(c,w){ // true, false, or null when the sheet can't tell
  const cat=(w.cat||'').toLowerCase();
  if(cat.startsWith('ninja')) return hasFeat(c,/^nin weapons? proficiency/);
  if(cat.startsWith('archaic')) return /non-proficient/i.test(w.name||'')?true:hasFeat(c,/^archaic weapons? proficiency/);
  if(cat.startsWith('simple')) return hasFeat(c,/^simple weapons? proficiency/);
  if(cat.startsWith('exotic')) return w.range&&/shuriken/i.test(w.name)?null:hasFeat(c,/^exotic melee weapons? proficiency/);
  return null; }
function armorProf(c,a){ const cat=(a.cat||'').toLowerCase(); if(!cat) return null;
  const fs=allFeats(c).filter(f=>f.startsWith('armor proficiency')); if(!fs.length) return false;
  return fs.some(f=>!/\(/.test(f)||f.includes(cat)); }
const wbase=n=>(n||'').toLowerCase().replace(/\s*\(.*?\)/g,'').replace(/,.*$/,'').trim();
const STR_RANGED_NO=/bow|crossbow|blowgun|hankyuu|daikyuu/i;
function weaponCalc(c,D,w){ if(!w.cat) return null; const r={k:w.k||'melee'}, parts=[];
  r.base=r.k==='ranged'?D.ranged:D.melee; const p=weaponProf(c,w); r.prof=p;
  let tot=r.base; if(p===false){ tot-=4; parts.push('−4 not proficient'); }
  const nb=wbase(w.name); if(nb&&allFeats(c).some(f=>{ const m=f.match(/^weapon focus \((.+)\)$/); return m&&(nb.startsWith(wbase(m[1]))||wbase(m[1]).startsWith(nb)); })){ tot+=1; parts.push('+1 Weapon Focus'); }
  if(D.armorNP&&D.armorNP<0){ tot+=D.armorNP; parts.push(`${D.armorNP} armor (not proficient)`); }
  tot+=n0(w.am); r.tot=tot; r.parts=parts;
  r.str=(r.k==='melee'||(r.k==='ranged'&&w.range&&!STR_RANGED_NO.test(w.name||'')&&w.cat!=='Explosives'))?D.mods.str:null;
  return r; }
function featFx(c){
  const fx={sv:{fort:[],ref:[],will:[]},init:[],speed:[],chakra:[],reserve:[],rep:[],sk:{},dc:{},learn:{},hand:[]};
  const add=(arr,amt,f)=>arr.push([amt,f]);
  for(const raw of [...c.feats,...bonusFeats(c).map(x=>x[0])]){ const f=raw.toLowerCase().trim(), base=f.replace(/\s*\(.*\)$/,''), nm=(BD.ft[base]||{}).n||raw;
    const e=FEAT_NUM[base];
    if(e){ for(const k in e.sv||{}) add(fx.sv[k],e.sv[k],nm); for(const k of ['init','speed','chakra','reserve','rep']) if(e[k]) add(fx[k],e[k],nm);
      for(const k in e.sk||{}) add(fx.sk[k]=fx.sk[k]||[],e.sk[k],nm); for(const k in e.dc||{}) add(fx.dc[k]=fx.dc[k]||[],e.dc[k],nm); }
    for(const s of (typeof SKILL_FEATS!=='undefined'&&SKILL_FEATS[base])||[]) add(fx.sk[s]=fx.sk[s]||[],2,nm);
    if(base==='genius ninja'){ const m=raw.match(/\((.+)\)/); const t=m&&TTYPES.find(([t])=>t.toLowerCase()===m[1].trim().toLowerCase());
      if(t){ add(fx.learn[t[0]]=fx.learn[t[0]]||[],2,nm+' ('+t[0]+')'); continue; } }
    if(FEAT_HAND[base]&&!fx.hand.some(h=>h[0]===nm)) fx.hand.push([nm,FEAT_HAND[base]]);
  }
  fx.sum=a=>(a||[]).reduce((s,x)=>s+x[0],0);
  return fx;
}
function calc(c){
  const D={ab:{},level:0,bab:0,fort:0,ref:0,will:0,cdef:0,rep:0,sp:0,cs:new Set(),notes:[]};
  syncOrigin(c); const RACE=D.race=raceOf(c), OCC=D.occ=occOf(c); D.nonhuman=!!RACE&&RACE.n!=='Human';
  for(const a of ABL){ const r=(RACE&&RACE.ab&&RACE.ab[a])||0, s=n0(c.abil[a].s)+r, t=c.abil[a].t; const eff=t===''||t==null?s:n0(t);
    D.ab[a]={s,r,m:Math.floor((s-10)/2),tm:t===''||t==null?null:Math.floor((n0(t)-10)/2),e:Math.floor((eff-10)/2)}; }
  const M=a=>D.ab[a].e; const FX=D.fx=featFx(c), S=FX.sum;
  D.sizeR=RACE?RACE.sz||0:0; D.size=D.sizeR+n0(c.size); D.nat=RACE?RACE.nat||0:0;
  if(RACE){ const rn='race: '+RACE.n;
    for(const [k,n] of RACE.skb||[]) (FX.sk[k]=FX.sk[k]||[]).push([n,rn]);
    if(D.sizeR) (FX.sk.Hide=FX.sk.Hide||[]).push([4*D.sizeR,rn+' size']); }
  if(OCC&&OCC.rep) FX.rep.push([OCC.rep,'occupation']);
  for(const t of c.tal){ const cl=BD.cls[t.c]; if(!cl||!c.classes.some(k=>k.c===t.c)) continue; const e=TAL_NUM[talKey(t.c,t.n)], tn='talent: '+t.n;
    if(e){ for(const k in e.sk||{}) (FX.sk[k]=FX.sk[k]||[]).push([e.sk[k],tn]); for(const k of ['chakra','reserve','speed']) if(e[k]) FX[k].push([e[k],tn]);
      for(const k in e.learn||{}) (FX.learn[k]=FX.learn[k]||[]).push([e.learn[k],tn]); }
    if(talNeedsSkill(t)&&t.x){ const m=t.x.match(/^(.+?) \((.+)\)$/), key=m?m[1]+' ('+m[2].trim().toLowerCase()+')':t.x;
      const amt=/savant/i.test(t.n)?n0((c.classes.find(k=>k.c===t.c)||{}).lv):3; (FX.sk[key]=FX.sk[key]||[]).push([amt,tn]); }
    const hnd=TAL_HAND[talKey(t.c,t.n)]; if(hnd) FX.hand.push([t.n+' (talent)',hnd]); }
  c.classes.forEach((k,i)=>{ const lv=Math.max(0,Math.min(20,n0(k.lv))); if(!lv) return; D.level+=lv;
    const cl=BD.cls[k.c];
    if(cl&&cl.t){ const row=cl.t[Math.min(lv,cl.t.length)-1]; D.bab+=row[0]; D.fort+=row[1]; D.ref+=row[2]; D.will+=row[3]; D.cdef+=row[4]; D.rep+=row[5];
      cl.cs.forEach(s=>D.cs.add(s)); var per=cl.sp;
    for(const row of cl.t.slice(0,lv)){ const sp=String(row[6]||'').toLowerCase(); D.featCls=(D.featCls||0)+(sp.match(/bonus feat/g)||[]).length; D.talents=(D.talents||0)+(sp.match(/talent/g)||[]).length; } }
    else { D.bab+=n0(k.bab); D.fort+=n0(k.fort); D.ref+=n0(k.ref); D.will+=n0(k.will); D.cdef+=n0(k.def); D.rep+=n0(k.rep); var per=n0(k.sp);
      (k.cs||'').split(',').map(s=>s.trim()).filter(Boolean).forEach(s=>D.cs.add(s)); }
    const each=Math.max(1,per-(D.nonhuman?1:0)+M('int'));   // nonhuman races: 1 fewer per level (Table 2-1)
    D.sp+= i===0 ? each*4+each*(lv-1) : each*lv;          // first class taken: skill points ×4 at 1st level
  });
  const L=D.level;
  D.babStr=[D.bab]; for(let b=D.bab-5;b>0&&D.babStr.length<4;b-=5) D.babStr.push(b); D.babStr=D.babStr.map(sgn).join('/');
  D.chakra=L?2*L+2+Math.max(0,M('con'))*L+n0(c.chakra.misc)+S(FX.chakra):0;   // 2 per level, doubled at 1st, + Con modifier per level
  D.reserve=2*L+n0(c.chakra.resMisc)+(L?S(FX.reserve):0);
  const maxdex=c.armor.maxdex===''||c.armor.maxdex==null?null:n0(c.armor.maxdex);
  D.dexDef=maxdex==null?M('dex'):Math.min(M('dex'),maxdex);
  { const ap=c.armor&&c.armor.cat?armorProf(c,c.armor):null; D.armorP=ap; D.armorNP=ap===false?Math.min(0,n0(c.armor.pen)):0; }
  D.armorAuto=!!(c.armor&&c.armor.cat&&c.armor.bon!=null); D.equip=D.armorAuto?(D.armorP===false?n0(c.armor.np):n0(c.armor.bon)):n0(c.def.equip);
  D.def=10+D.cdef+D.equip+D.dexDef+D.size+D.nat+n0(c.def.misc1)+n0(c.def.misc2);
  D.touch=D.def-D.equip-D.nat;
  D.flat=D.def-Math.max(0,D.dexDef);
  D.init=M('dex')+n0(c.initMisc)+S(FX.init);
  for(const k of c.classes){ const cl=BD.cls[k.c]; if(!cl||!cl.ab) continue; let best=0;
    for(const [l,n] of cl.ab){ if(l>n0(k.lv)) continue; const m=n.match(/increased? speed \((\d+) feet\)/i); if(m) best=Math.max(best,+m[1]); else if(cl.id==='skirmisher'&&/^increased speed$/i.test(n)) best=Math.max(best,10); }
    if(best) FX.speed.push([best,cl.n+' class ability']); }
  { const asp=n0(c.armor&&c.armor.speed); if(asp>0&&asp<30) FX.speed.push([asp-30,'armor']); }
  D.speedBase=(RACE&&RACE.spd)||30; D.speed=D.speedBase+S(FX.speed)+n0(c.speedMisc);
  D.saves={fort:D.fort+M('con')+n0(c.saves.fort)+S(FX.sv.fort),ref:D.ref+M('dex')+n0(c.saves.ref)+S(FX.sv.ref),will:D.will+M('wis')+n0(c.saves.will)+S(FX.sv.will)};
  D.melee=D.bab+M('str')+D.size+n0(c.atk.melee); D.ranged=D.bab+M('dex')+D.size+n0(c.atk.ranged);
  D.mods={str:M('str')};
  D.wpn=c.weapons.map(w=>weaponCalc(c,D,w));
  D.featGen=D.level?1+Math.floor(D.level/3)-(D.nonhuman?1:0):0; D.featCls=D.featCls||0; D.talents=D.talents||0;
  D.repTot=D.rep+n0(c.repMisc)+S(FX.rep);
  D.maxR=L+3; D.maxX=(L+3)/2;
  D.spent=0; D.sk=c.skills.map(s=>{ const meta=BD.sk[s.n]||{ab:'None'}; const occ=occSkill(c,s), clsSk=D.cs.has(s.n), cls=s.cs!=null?!!s.cs:clsSk||occ;
    const ofl=occ&&clsSk?[[1,'occupation']]:[];
    const r=+s.r||0; D.spent+=cls?r:r*2; const am=meta.ab==='None'?0:M(meta.ab.toLowerCase());
    const pen=meta.arm?Math.min(0,n0(c.armor.pen)):0;
    const fl=[...(FX.sk[s.n]||[]),...(s.sub?FX.sk[s.n+' ('+s.sub.trim().toLowerCase()+')']||[]:[]),...ofl], fb=S(fl);
    return {cls,am,pen,fb,fl,tot:r+am+n0(s.m)+pen+fb,untr:meta.tr&&!r,over:r>(cls?D.maxR:D.maxX)}; });
  D.learn=Object.fromEntries(TTYPES.map(([t,a])=>[t,L+M(a)+n0(c.learnMisc[t])+S(FX.learn[t])]));
  D.dc=Object.fromEntries(TTYPES.map(([t,a])=>[t,M(a)+n0(c.dcMisc[t])+S(FX.dc[t])]));
  return D;
}

// ---- storage, files, share codes
const myChars=()=>LS.get(MYK,{}), party=()=>LS.get(PTK,{});
function saveMine(c){ const m=myChars(); m[c.id]=compactChar(c); m[c.id].saved=Date.now(); return LS.set(MYK,m); }
const b64u=b=>{let s='';for(const x of b)s+=String.fromCharCode(x);return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');};
const unb64u=s=>Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')),ch=>ch.charCodeAt(0));
async function encodeChar(c){ const s=JSON.stringify(compactChar(c));
  try{ const buf=await new Response(new Blob([s]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer(); return 'z'+b64u(new Uint8Array(buf)); }
  catch(e){ return 'j'+b64u(new TextEncoder().encode(s)); } }
async function decodeChar(code){ code=String(code).trim().replace(/^[\s\S]*#c=/,'').replace(/\s+/g,'');
  const kind=code[0], bytes=unb64u(code.slice(1));
  const s=kind==='z'?await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text():new TextDecoder().decode(bytes);
  const o=JSON.parse(s); if(!o||o.v!==1||!o.id) throw new Error('not a character'); return o; }
function withTimeout(p,ms){ return Promise.race([p,new Promise(r=>setTimeout(()=>r(null),ms))]); }
async function saveFile(name,text){
  try{ if(window.claude&&typeof claude.use==='function'){ const d=await withTimeout(claude.use('downloads'),4000);
      if(d){ try{ await d.save({filename:name,data:text}); return 'saved'; }catch(e){ if(e&&e.code==='declined') return 'declined'; } } } }catch(e){}
  try{ const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([text],{type:'application/json'})); a.download=name; document.body.append(a); a.click(); a.remove(); return 'saved'; }
  catch(e){ return 'failed'; } }
async function copyText(t,ta){ try{ await navigator.clipboard.writeText(t); return true; }catch(e){ if(ta){ ta.select(); try{ return document.execCommand('copy'); }catch(e2){} } return false; } }
const fileName=c=>(c.name||'character').replace(/[^\w\- ]+/g,'').trim().replace(/\s+/g,'-').toLowerCase()+'.naruto-d20.json';

// ---- #characters
function showCharacters(msg){
  document.title='Characters — Naruto d20 Wiki';
  const mine=Object.values(myChars()).sort((a,b)=>(b.saved||0)-(a.saved||0)), pt=Object.values(party()).sort((a,b)=>(a.c.name||'').localeCompare(b.c.name||''));
  const line=c=>{ const lv=(c.classes||[]).map(k=>`${(BD.cls[k.c]||{}).n||k.name||'?'} ${n0(k.lv)}`).join(' / '); return `${esc(lv)}${c.occupation?' · '+esc(c.occupation):''}`; };
  $('#view').innerHTML=`<div class="crumb">Character Builder · see also <a href="#character-creation">Character Creation</a></div><h2>Characters</h2>
  ${msg?`<div class="cmsg">${esc(msg)}</div>`:''}
  <p>Build a character with a sheet that does the maths for you. Characters are kept in this browser. To show your sheet to your group, use <b>Share</b> on the sheet and post the link or code in your group chat; teammates who open it can add it to their <b>party</b>. Save a file now and then as a backup. New to this? Read <a class="x" href="#character-creation">Character Creation</a> first.</p>
  <div class="cbtns"><button class="cbtn pri" id="cNew">+ New character</button><label class="cbtn">Open a character file<input type="file" id="cFile" accept=".json,application/json" hidden></label></div>
  <h3>My characters</h3>${mine.length?`<ul class="clist">${mine.map(c=>`<li><a class="x" href="#sheet/${esc(c.id)}"><b>${esc(c.name||'Unnamed character')}</b></a><span>${line(c)}</span><button class="cmini" data-dup="${esc(c.id)}">Copy</button><button class="cmini" data-del="${esc(c.id)}">Delete</button></li>`).join('')}</ul>`:'<p class="muted">None yet.</p>'}
  <h3>My party</h3>${pt.length?`<ul class="clist">${pt.map(({c,added})=>`<li><a class="x" href="#party/${esc(c.id)}"><b>${esc(c.name||'Unnamed character')}</b></a><span>${c.player?'played by '+esc(c.player)+' · ':''}${line(c)}</span><span class="muted">added ${new Date(added).toLocaleDateString()}</span><button class="cmini" data-unparty="${esc(c.id)}">Remove</button></li>`).join('')}</ul>`:'<p class="muted">No teammates yet. Open a teammate\'s share link, or paste their share code below.</p>'}
  <h3>Open a shared character</h3>
  <div class="cpaste"><textarea id="cCode" rows="2" placeholder="Paste a share link or share code"></textarea><button class="cbtn" id="cOpen">Open</button></div>`;
  $('#cNew').onclick=()=>{ const c=normChar(blankChar()); saveMine(c); location.hash='sheet/'+c.id; };
  $('#cFile').onchange=async e=>{ const f=e.target.files[0]; if(!f) return;
    try{ const o=JSON.parse(await f.text()); if(!o||o.v!==1||!o.id) throw 0; const m=myChars();
      if(m[o.id]&&!confirm(`Replace your saved copy of "${o.name||'this character'}" with the file?`)) return;
      saveMine(normChar(o)); location.hash='sheet/'+o.id; }
    catch(err){ showCharacters('That file is not a Naruto d20 character file.'); } };
  $('#cOpen').onclick=()=>{ const v=$('#cCode').value.trim(); if(v) location.hash='c='+v.replace(/^[\s\S]*#c=/,'').replace(/\s+/g,''); };
  $('#view').querySelectorAll('[data-del]').forEach(b=>b.onclick=()=>{ const m=myChars(), c=m[b.dataset.del]; if(confirm(`Delete "${c.name||'Unnamed character'}" from this browser? This can't be undone unless you saved a file.`)){ delete m[b.dataset.del]; LS.set(MYK,m); showCharacters(); } });
  $('#view').querySelectorAll('[data-dup]').forEach(b=>b.onclick=()=>{ const c=normChar(JSON.parse(JSON.stringify(myChars()[b.dataset.dup]))); c.id=blankChar().id; c.name=(c.name||'Unnamed')+' (copy)'; saveMine(c); showCharacters(); });
  $('#view').querySelectorAll('[data-unparty]').forEach(b=>b.onclick=()=>{ const p=party(); delete p[b.dataset.unparty]; LS.set(PTK,p); showCharacters(); });
}

// ---- the sheet
let SH=null; // {c, ro, src}
function inp(path,val,o={}){ const v=val==null?'':val;
  if(SH.ro) return `<span class="ro${o.cls?' '+o.cls:''}">${esc(v)||'&nbsp;'}</span>`;
  if(o.area) return `<textarea data-k="${path}" rows="${o.rows||4}" ${o.ph?`placeholder="${esc(o.ph)}"`:''}>${esc(v)}</textarea>`;
  const cl=[o.cls,o.num?'num':''].filter(Boolean).join(' ');
  return `<input data-k="${path}" value="${esc(v)}"${o.num?' inputmode="numeric"':''}${cl?` class="${cl}"`:''}${o.list?` list="${o.list}"`:''}${o.ph?` placeholder="${esc(o.ph)}"`:''}>`; }
const out=(k,cls)=>`<output data-o="${k}"${cls?` class="${cls}"`:''}></output>`;
const lab=(t,h)=>h?`<a class="x" href="${h}">${t}</a>`:t;
function getP(o,p){ return p.split('.').reduce((x,k)=>x==null?x:x[k],o); }
function setP(o,p,v){ const ks=p.split('.'); let x=o; for(const k of ks.slice(0,-1)){ if(x[k]==null) x[k]={}; x=x[k]; } x[ks.at(-1)]=v; }
function techOf(id){ const r=byId[id]; return r&&r.k==='t'?r.x:null; }
function techByName(n){ n=n.trim().toLowerCase(); return T.find(t=>!t.see&&(t.romaji.toLowerCase()===n||t.name.toLowerCase()===n)); }

function talentsHTML(c,ro){ let h='';
  for(const k of c.classes){ const cl=BD.cls[k.c]; if(!cl) continue; const lv=Math.max(0,Math.min(20,n0(k.lv)));
    if(cl.tal){ const allow=talentsAllowed(k), mine=c.tal.map((t,i)=>[t,i]).filter(([t])=>t.c===cl.id);
      h+=`<div class="talbox"><h5>${esc(cl.n)} talents <span class="muted small">${mine.length} of ${allow} chosen (one at 1st, 3rd, 5th, 7th and 9th level)</span></h5><ul class="tlist">${mine.map(([t,i])=>{ const d=cl.tal.find(x=>x.n===t.n)||{};
        const sel=talNeedsSkill(t)?(ro?` <b>${esc(t.x||'—')}</b>`:` <select data-k="tal.${i}.x"><option value="">Choose a skill…</option>${skillLabels(c,/savant/i.test(t.n)?n=>SAVANT_OK.includes(n):null).map(s=>`<option${t.x===s?' selected':''}>${esc(s)}</option>`).join('')}</select>`):'';
        return `<li><a class="x" href="${d.h||'#'+cl.id}">${esc(t.n)}</a> <span class="pkcat">${esc(d.tr||'')}</span>${sel}${ro?'':` <button class="cmini" data-rmtal="${i}">×</button>`}<small class="fsum">${esc(d.s||'')}</small></li>`; }).join('')||'<li class="muted">None chosen yet.</li>'}</ul>
        ${ro||mine.length>=allow?'':`<button class="cbtn" data-pick="talent:${cl.id}">Choose a talent…</button>`}</div>`; }
    const ab=(cl.ab||[]).filter(a=>a[0]<=lv);
    if(ab.length) h+=`<div class="talbox"><h5>${esc(cl.n)} class abilities <span class="muted small">through level ${lv}, added for you</span></h5><ul class="tlist">${ab.map(([l,n,href,s])=>`<li><span class="lvtag">Lv ${l}</span> ${href?`<a class="x" href="${href}">${esc(n)}</a>`:esc(n)}${s?`<small class="fsum">${esc(s)}</small>`:''}</li>`).join('')}</ul></div>`; }
  return h; }
function originHTML(c,ro){ syncOrigin(c); const r=raceOf(c), o=occOf(c); if(!r&&!o) return '';
  const fn=f=>{ const m=BD.ft[f.toLowerCase()]||BD.ft[f.toLowerCase().replace(/\s*\(.*\)$/,'')]; return m&&m.s?m.s:''; };
  let h='<div class="origin">';
  if(r){ const ab=Object.entries(r.ab||{}).map(([a,n])=>`${sgn(n)} ${AB3[a]}`).join(', ');
    const applied=[ab, r.sz?`${r.size}: ${sgn(r.sz)} Defense and attacks, ${sgn(4*r.sz)} Hide`:'', r.nat?`+${r.nat} natural armor`:'',
      ...(r.skb||[]).map(([k,n])=>`+${n} ${k}`)].filter(Boolean);
    const choose=(r.bf||[]).filter(x=>x.length>1);
    h+=`<div class="oblk"><b>${esc(r.n)}</b> <span class="muted small">race</span>${applied.length?`<div class="small">Added for you: ${esc(applied.join(' · '))}</div>`:''}
      ${(r.bf||[]).filter(x=>x.length===1).map(x=>`<div class="small">Bonus feat: ${esc(x[0])}</div>`).join('')}
      ${choose.map(opts=>`<label class="small">Bonus feat (choose one) ${ro?esc(c.rf.feat||'—'):`<select data-k="rf.feat"><option value="">Choose…</option>${opts.map(f=>`<option${c.rf.feat===f?' selected':''} title="${esc(fn(f))}">${esc(f)}</option>`).join('')}</select>`}</label>`).join('')}
      ${r.n!=='Human'?`<div class="small">As a nonhuman race: 1 fewer skill point per class level (4 fewer at 1st level) and one fewer feat at 1st level, applied for you (see <a class="x" href="#chapter-nonhuman-heroes">Table 2-1</a>).</div>`:''}
      ${r.n==='Human'?`<div class="small">No extra skill points or feat are added: the book says the Human bonus skill points, bonus feat and Simple Weapons Proficiency are already built into the basic classes (see <a class="x" href="${r.h}">Human</a>).</div>`:''}
      ${r.la?`<div class="small">Level adjustment +${r.la}: you need experience as if you were ${r.la} level${r.la>1?'s':''} higher.</div>`:''}
      ${r.x&&r.x.length?`<details class="small"><summary>Other race traits</summary>${r.x.filter(([k])=>!/^(Bonus Feat|Skill Bonus|Natural Armor|Level Adjustment)$/.test(k)).map(([k,v])=>`<div><b>${esc(k)}:</b> ${esc(v)}</div>`).join('')}</details>`:''}</div>`; }
  if(o){ h+=`<div class="oblk"><b>${esc(o.n)}</b> <span class="muted small">occupation${o.age?` · age ${o.age}+`:''}</span>`;
    if(o.sk&&o.sk.length){ const n=o.nsk||1, k=c.occ.sk.length;
      h+=`<div class="small">Class skills: choose ${n} (${k} chosen). If you pick one that is already a class skill, you get +1 on it instead.</div><div class="occsk">${o.sk.map(s=>{ const on=c.occ.sk.includes(s);
        return ro?(on?`<span class="pkchip on">${esc(s)}</span>`:''):`<button class="pkchip${on?' on':''}" data-occsk="${esc(s)}"${!on&&k>=n?' disabled':''}>${esc(s)}</button>`; }).join('')}</div>`; }
    if(o.feats&&o.feats.length){
      if(o.free&&o.feats.length===1) h+=`<div class="small">Bonus feat: ${esc(o.feats[0])}</div>`;
      else if(o.free) h+=`<label class="small">Bonus feat (choose one) ${ro?esc(c.occ.feat||'—'):`<select data-k="occ.feat"><option value="">Choose…</option>${o.feats.map(f=>`<option${c.occ.feat===f?' selected':''} title="${esc(fn(f))}">${esc(f)}</option>`).join('')}</select>`}</label>${c.occ.feat&&fn(c.occ.feat)?`<small class="fsum">${esc(fn(c.occ.feat))}</small>`:''}`;
      else h+=`<div class="small">Must take one of these as a 1st-level feat: ${o.feats.map(f=>c.feats.includes(f)?`<b>${esc(f)} ✓</b>`:ro?esc(f):`<button class="cmini" data-addfeat="${esc(f)}">+ ${esc(f)}</button>`).join(' ')}</div>`; }
    const nums=[o.w?`+${o.w} Wealth (add to your starting Wealth)`:'',o.rep?`+${o.rep} Reputation (added for you)`:''].filter(Boolean);
    if(nums.length) h+=`<div class="small">${nums.join(' · ')}</div>`;
    if(o.x&&o.x.length) h+=`<details class="small"><summary>Other occupation details</summary>${o.x.map(([k,v])=>`<div><b>${esc(k)}:</b> ${esc(v)}</div>`).join('')}</details>`;
    h+='</div>'; }
  return h+'</div>'; }
function checklist(c,D){
  const L=D.level, items=[], add=(k,t)=>items.push([k,t]), r=D.race, o=D.occ;
  if(ABL.every(a=>n0(c.abil[a].s)===10)) add('todo','Set your six ability scores (before racial adjustments).');
  if(!c.race) add('todo','Choose a race.'); else if(!r) add('warn',`“${esc(c.race)}” isn't a race the builder knows, so nothing is added for it.`);
  if(!c.occupation) add('todo','Choose a starting occupation.'); else if(!o) add('warn',`“${esc(c.occupation)}” isn't an occupation the builder knows, so nothing is added for it.`);
  if(r) for(const opts of r.bf||[]) if(opts.length>1&&!opts.includes(c.rf.feat)) add('todo','Choose your race\'s bonus feat.');
  if(o){
    if(o.sk&&c.occ.sk.length<(o.nsk||1)) add('todo',`Choose ${(o.nsk||1)-c.occ.sk.length} more class skill${(o.nsk||1)-c.occ.sk.length>1?'s':''} from your occupation.`);
    if(o.free&&o.feats&&o.feats.length>1&&!o.feats.includes(c.occ.feat)) add('todo','Choose your occupation\'s bonus feat.');
    if(!o.free&&o.feats&&!o.feats.some(f=>c.feats.includes(f))) add('warn',`${esc(o.n)} must take ${o.feats.map(esc).join(' or ')} at 1st level.`);
    for(const [k,n] of o.psk||[]){ const m=k.match(/^(.+?) \((.+)\)$/); const rk=Math.max(0,...c.skills.filter(s=>m?s.n===m[1]&&(s.sub||'').toLowerCase()===m[2].toLowerCase():s.n===k).map(s=>n0(s.r)));
      if(rk<n) add('warn',`${esc(o.n)} needs ${n} ranks in ${esc(k)} (you have ${rk}).`); }
    if(o.age&&c.age!==''&&!isNaN(+c.age)&&+c.age<o.age) add('warn',`${esc(o.n)} requires age ${o.age} or older.`); }
  if(L){ const allow=D.featGen+D.featCls, have=c.feats.length;
    if(have<allow) add('todo',`Choose ${allow-have} more feat${allow-have>1?'s':''}: you get ${D.featGen} for your level${D.nonhuman?' (one fewer at 1st level for a nonhuman race)':''}${D.featCls?` and ${D.featCls} bonus feat${D.featCls>1?'s':''} from your class${c.classes.length>1?'es':''}`:''}. Bonus feats from race and occupation are extra.`);
    else if(have>allow) add('warn',`You have ${have-allow} more feat${have-allow>1?'s':''} than your level allows (${D.featGen} for your level${D.featCls?` + ${D.featCls} class bonus feat${D.featCls>1?'s':''}`:''}). Some class bonus feats must come from the class's own list.`);
    for(const k of c.classes){ const cl=BD.cls[k.c]; if(!cl||!cl.tal) continue; const allow=talentsAllowed(k), mine=c.tal.filter(t=>t.c===cl.id);
      if(mine.length<allow) add('todo',`Choose ${allow-mine.length} more ${esc(cl.n)} talent${allow-mine.length>1?'s':''}.`);
      else if(mine.length>allow) add('warn',`You have ${mine.length-allow} more ${esc(cl.n)} talent${mine.length-allow>1?'s':''} than your ${esc(cl.n)} level allows.`);
      const seen=new Set(); mine.forEach(t=>{ const d=cl.tal.find(x=>x.n===t.n), key=d&&d.rep?t.n+'|'+(t.x||''):t.n;
        if(seen.has(key)) add('warn',d&&d.rep&&t.x?`${esc(t.n)} is chosen twice for ${esc(t.x)}; each time it must apply to something different.`:`${esc(t.n)} is chosen twice.`); if(!(d&&d.rep&&!t.x)) seen.add(key); });
      mine.forEach((t,i)=>{ const d=cl.tal.find(x=>x.n===t.n); if(!d) return; const bad=talCheck(cl,d.pre,mine.filter((_,j)=>j!==i).map(x=>cl.tal.find(y=>y.n===x.n)).filter(Boolean)).filter(x=>x.ok===false).map(x=>x.t);
        if(bad.length) add('warn',`${esc(t.n)} needs ${esc(bad.join(', '))}.`); if(talNeedsSkill(t)&&!t.x) add('todo',`Choose the skill for ${esc(t.n)}.`); }); }
    if(D.armorP===false) add('warn',`You aren't proficient with ${esc(c.armor.cat.toLowerCase())} armor: its smaller nonproficient bonus is used and its armor penalty applies to your attacks. Take the Armor Proficiency (${esc(c.armor.cat.toLowerCase())}) feat.`);
    c.weapons.forEach((w,i)=>{ const r=D.wpn[i]; if(r&&r.prof===false) add('info',`You aren't proficient with ${esc(w.name)} (${esc(w.cat)}): −4 to attack is included.`); });
    if(c.tal.some(t=>!c.classes.some(k=>k.c===t.c))) add('warn','Some talents belong to a class you no longer have; remove them.');
    const left=D.sp-D.spent; if(left>0) add('todo',`Spend ${left} more skill point${left>1?'s':''}.`); else if(left<0) add('warn',`You've spent ${-left} skill point${left<-1?'s':''} too many.`);
    const over=c.skills.filter((s,i)=>D.sk[i].over).map(s=>s.n+(s.sub?` (${s.sub})`:'')); if(over.length) add('warn',`Too many ranks in ${esc(over.join(', '))}: the most is ${D.maxR} for class skills and ${D.maxX} for others.`);
    if(c.hp.max===''||c.hp.max==null){ const cl0=BD.cls[(c.classes[0]||{}).c]; add('todo',`Fill in your hit points${cl0&&cl0.hd?` (1st level: ${cl0.hd} + Con modifier ${sgn(D.ab.con.e)})`:''}.`); }
    const inc=Math.floor(L/4); if(inc) add('info',`You've earned ${inc} ability score increase${inc>1?'s':''} (+1 at 4th level and every 4 levels after). Add ${inc>1?'them':'it'} to your scores if you haven't.`);
    if(typeof preCheck==='function'){ const ctx=charCtx(c); for(const f of c.feats){ const m=BD.ft[f.toLowerCase()]||BD.ft[f.toLowerCase().replace(/\s*\(.*\)$/,'')]; if(!m||!m.pre) continue;
      const bad=preCheck(m.pre,ctx).filter(x=>x.ok===false).map(x=>x.t); if(bad.length) add('warn',`${esc(m.n)} needs ${esc(bad.join(', '))}.`); } }
    const gen=new Set([...c.feats,...bonusFeats(c).map(x=>x[0])].map(f=>(f.match(/^Genius Ninja \((.+)\)$/i)||[])[1]).filter(Boolean).map(x=>x.toLowerCase()));
    for(const x of c.techs){ const t=techOf(x.id); if(!t) continue; const rk=parseInt(t.rank)||0, lim=L+(gen.has((t.category||'').toLowerCase())?1:0);
      if(rk>lim) add('warn',`${esc(t.romaji)} is rank ${rk}; you can learn techniques up to rank ${lim} at your level.`); }
    { const ra=raceAffinity(r), known=natKnown(c), sec=(c.nat.s||[]).length, allow=natSec(L);
      if(!c.nat.p) add('todo',`Choose your elemental affinity (your primary chakra nature)${ra?`: your race gives ${esc(ra)}`:''}.`);
      if(sec>allow) add('info',`You've marked ${sec} other nature${sec>1?'s':''}; your level gives ${allow} (at 11th, 16th and 21st level). Fine if a feat, bloodline or class ability gave ${sec-allow>1?'them':'it'}.`);
      else if(sec<allow) add('todo',`Choose ${allow-sec} more chakra nature${allow-sec>1?'s':''} (gained at 11th, 16th and 21st level).`);
      for(const x of c.techs){ const t=techOf(x.id); if(!t) continue; const need=(t.sub||[]).map(s=>NAT_SUB[s]).filter(Boolean);
        if(need.length&&!need.some(n=>known.has(n))) add('warn',`${esc(t.romaji)} needs the ${esc(need.join(' or ').toLowerCase())} chakra nature to learn and perform.`); } }
    if(r&&r.la) add('info',`${esc(r.n)} has a level adjustment of +${r.la}: you need experience as if you were ${r.la} level${r.la>1?'s':''} higher.`);
    if(D.sizeR&&n0(c.size)===D.sizeR) add('warn',`Your race's size modifier is now added for you; set “other size” under Defense back to 0 so it isn't counted twice.`); }
  else add('todo','Pick a class and level.');
  return items; }
function sheetHTML(){
  const c=SH.c, ro=SH.ro;
  const clsOpts=k=>`<option value="">Other class (type its numbers)</option>`+BD.classes.map(x=>`<option value="${x.id}"${x.id===k.c?' selected':''}>${esc(x.n)}${x.t?'':' *'}</option>`).join('');
  const classRows=c.classes.map((k,i)=>{ const cl=BD.cls[k.c]; const custom=!cl||!cl.t;
    return `<div class="crow">${ro?`<span class="ro">${cl?lab(esc(cl.n),'#'+cl.id):esc(k.name||'Class')}</span>`:`<select data-k="classes.${i}.c">${clsOpts(k)}</select>`}
      ${!cl&&!ro?inp(`classes.${i}.name`,k.name,{ph:'Class name'}):''}
      <label>Level ${inp(`classes.${i}.lv`,k.lv,{num:1})}</label>
      ${custom?`<span class="cust">${['bab:Base attack','fort:Fort','ref:Ref','will:Will','def:Defense','rep:Reputation','sp:Skill pts/level'].map(s=>{const [f,l]=s.split(':');return `<label>${l} ${inp(`classes.${i}.${f}`,k[f],{num:1})}</label>`;}).join('')}<label class="wide">Class skills ${inp(`classes.${i}.cs`,k.cs,{ph:'Climb, Jump, …'})}</label>${cl?`<span class="muted">Type this class's totals for your level from <a class="x" href="#${cl.id}">its table</a>.</span>`:''}</span>`:''}
      ${!ro&&c.classes.length>1?`<button class="cmini" data-rmclass="${i}">Remove</button>`:''}${cl&&cl.s?`<small class="fsum csum">${esc(cl.s)}</small>`:''}</div>`; }).join('');
  const abilRows=ABL.map(a=>`<tr><th>${AB3[a].toUpperCase()}<small>${ABFULL[a]}</small></th><td>${inp(`abil.${a}.s`,c.abil[a].s,{num:1})}</td><td>${out('ra.'+a)}</td><td>${out('m.'+a,'big')}</td><td>${inp(`abil.${a}.t`,c.abil[a].t,{num:1})}</td><td>${out('tm.'+a)}</td></tr>`).join('');
  const saveRow=(k,nm,a)=>`<tr><th>${nm}<small>${ABFULL[a]}</small></th><td>${out('sv.'+k,'big')}${out('fx.sv.'+k,'fxb')}</td><td>= ${out('bs.'+k)}</td><td>+ ${out('sa.'+k)}</td><td>+ ${inp('saves.'+k,c.saves[k],{num:1})}</td></tr>`;
  const skillRows=c.skills.map((s,i)=>{ const meta=BD.sk[s.n]||{ab:'None',h:'#chapter-skills'};
    return `<tr data-i="${i}"><td class="cs">${ro?`<span data-o="sk.${i}.cls"></span>`:`<input type="checkbox" data-cs="${i}" title="Class skill (ticked automatically from your classes; click to override)">`}</td>
      <td class="sn">${lab(esc(s.n),meta.h)}${meta.tr?'<span class="tr" title="Trained only: needs at least 1 rank">●</span>':''}${meta.arm?'<span class="tr" title="Armor penalty applies">*</span>':''}${meta.sub?` (${inp(`skills.${i}.sub`,s.sub,{cls:'subin',ph:'specialty'})})${ro?'':` <button class="cmini" data-addsk="${i}" title="Add another ${esc(s.n)} row">+</button>`}`:''}</td>
      <td class="ab">${meta.ab}</td><td>${out(`sk.${i}.tot`,'big')}${out(`sk.${i}.fx`,'fxb')}</td><td>${inp(`skills.${i}.r`,s.r,{num:1})}</td><td>${out(`sk.${i}.am`)}</td><td>${inp(`skills.${i}.m`,s.m,{num:1})}</td></tr>`; }).join('');
  const wpn=(w,i)=>`<div class="wpn"><div class="whd">${w.h?`<a class="x" href="${w.h}">${esc(w.name)} rules ↗</a>`:''}${w.cat?`<span class="pkcat">${esc(w.cat)}</span>`:''}${ro?'':`<button class="cmini" data-pick="weapon:${i}">${w.name?'Change':'Choose'} weapon…</button>${c.weapons.length>1?` <button class="cmini" data-rmwpn="${i}">Remove</button>`:''}`}</div><div class="g6">${[['name','Weapon','w2'],['atk','Total attack bonus'],['dmg','Damage'],['crit','Critical'],['range','Range'],['weight','Weight'],['type','Type'],['size','Size'],['props','Special properties','w2']].map(([f,l,cl])=>`<label${cl?` class="${cl}"`:''}>${l}${f==='atk'&&w.cat?`<span class="watk">${out(`wa.${i}`,'big')} ${ro?esc(w.k||'melee'):`<select data-k="weapons.${i}.k"><option value="melee"${w.k!=='ranged'?' selected':''}>melee</option><option value="ranged"${w.k==='ranged'?' selected':''}>ranged</option></select>`} + ${inp(`weapons.${i}.am`,w.am,{num:1,cls:'wt'})}<small>misc</small></span>${out(`wn.${i}`,'fxb')}`:inp(`weapons.${i}.${f}`,w[f])}${f==='dmg'&&w.cat?out(`wd.${i}`,'fxb'):''}</label>`).join('')}</div></div>`;
  const ar=c.armor;
  const featList=c.feats.map((f,i)=>{ const m=BD.ft[f.toLowerCase()]||BD.ft[f.toLowerCase().replace(/\s*\(.*\)$/,'')]; return `<li>${m?`<a class="x" href="${m.h}">${esc(f)}</a>`:esc(f)}${ro?'':` <button class="cmini" data-rmfeat="${i}">×</button>`}${featSum(f)}</li>`; }).join('');
  const techRows=c.techs.map((x,i)=>{ const t=techOf(x.id); const f=t?t.fields||{}:{};
    return `<tr><td>${t?`<a class="x" href="#${t.id}">${esc(t.romaji)}</a><small>${esc(t.english||'')}</small>`:esc(x.id)}</td><td>${t?esc(t.category):''}</td><td>${t?esc(f.Rank||t.rank):''}</td><td>${esc(f['Chakra Cost']||'')}</td><td>${esc(f.Time||'')}</td><td>${esc(f['Perform requirements']||'')}</td>
      <td>${ro?esc(['—','1','2','3','4','5'][n0(x.m)]):`<select data-k="techs.${i}.m">${[0,1,2,3,4,5].map(m=>`<option value="${m}"${n0(x.m)===m?' selected':''}>${m?m+(m===5?' (mastered)':''):'—'}</option>`).join('')}</select>`}</td>${ro?'':`<td><button class="cmini" data-rmtech="${i}">×</button></td>`}</tr>`; }).join('');
  const gear=c.gear.map((g,i)=>`<div class="grow">${g.h?`<a class="x glink" href="${g.h}" title="Read the rules">↗</a>`:''}${inp(`gear.${i}.item`,g.item,{ph:'Item'})}${inp(`gear.${i}.wt`,g.wt,{ph:'Wt.',cls:'wt'})}${ro?'':`<button class="cmini" data-rmgear="${i}">×</button>`}</div>`).join('');
  const occ=BD.occupations.find(o=>o.n.toLowerCase()===(c.occupation||'').toLowerCase()), race=BD.races.find(o=>o.n.toLowerCase()===(c.race||'').toLowerCase());
  return `${ro?'':`<section class="sbox ckbox"><h4>Checklist <span class="muted small">what's left to do</span></h4><div data-ck></div></section>`}
  <datalist id="dlOcc">${BD.occupations.map(o=>`<option value="${esc(o.n)}">`).join('')}</datalist>
  <datalist id="dlRace">${BD.races.map(o=>`<option value="${esc(o.n)}">`).join('')}</datalist>
  <section class="sbox"><h4>Character</h4><div class="g4">
    <label class="w2">Character name${inp('name',c.name)}</label><label>Player${inp('player',c.player)}</label><label>Campaign${inp('campaign',c.campaign)}</label>
    <label><span class="lhd">Occupation ${occ?`<a class="x" href="${occ.h}" title="Read the rules">↗</a>`:''}${ro?'':`<button class="cmini pkinl" data-pick="occupation:char">Browse</button>`}</span>${inp('occupation',c.occupation,{list:'dlOcc'})}${occ&&occ.s?`<small class="fsum">${esc(occ.s)}</small>`:''}</label><label><span class="lhd">Race ${race?`<a class="x" href="${race.h}" title="Read the rules">↗</a>`:''}${ro?'':`<button class="cmini pkinl" data-pick="race:char">Browse</button>`}</span>${inp('race',c.race,{list:'dlRace'})}${race&&race.s?`<small class="fsum">${esc(race.s)}</small>`:''}</label>
    <label>Experience points${inp('xp',c.xp,{num:1})}</label><label>Character level ${out('level','big')}</label></div>
    <div class="g7">${['age','gender','height','weight','eyes','hair','skin'].map(f=>`<label>${f[0].toUpperCase()+f.slice(1)}${inp(f,c[f])}</label>`).join('')}</div>
    ${originHTML(c,ro)}
    <h5>Classes and levels</h5>${classRows}${ro?'':`<button class="cmini" id="addClass">+ Add a class</button>
    <p class="muted small">For a class that isn't in the list, pick <i>Other class</i> and type its numbers from its table.</p>`}</section>
  <div class="scols">
  <section class="sbox"><h4>Abilities</h4><table class="st abil"><tr><td></td><th>Score</th><th title="Added by your race">Race</th><th>Modifier</th><th>Temp score</th><th>Temp mod</th></tr>${abilRows}</table>
    <p class="muted small">Type your score before racial adjustments; the race column is added for you. Modifier = (score + race − 10) ÷ 2, rounded down. A temporary score, if filled in, is used instead everywhere else.</p></section>
  <section class="sbox"><h4>Vitals</h4><div class="g3">
    <label>Hit points (total)${inp('hp.max',c.hp.max,{num:1})}</label><label>Current HP${inp('hp.cur',c.hp.cur,{num:1})}</label><span class="hint" data-o="hphint"></span>
    <label>Chakra pool ${out('chakra','big')}${out('fx.chakra','fxb')}</label><label>Current chakra${inp('chakra.cur',c.chakra.cur,{num:1})}</label><label>Bonus chakra${inp('chakra.misc',c.chakra.misc,{num:1})}</label>
    <label>Chakra reserve ${out('reserve','big')}${out('fx.reserve','fxb')}</label><label>Current reserve${inp('chakra.res',c.chakra.res,{num:1})}</label><label>Bonus reserve${inp('chakra.resMisc',c.chakra.resMisc,{num:1})}</label></div>
    <p class="muted small"><a class="x" href="#chakra">Chakra</a>: pool = 2 per level, doubled at 1st level, + Con modifier × level; reserve = 2 per level.</p>
    ${natureHTML(c,ro)}</section>
  </div>
  <section class="sbox"><h4>Defense, initiative and attacks</h4>
    <div class="eq"><b>Defense</b> ${out('def','big')} = 10 + ${out('cdef')}<small>class</small> + ${c.armor&&c.armor.cat&&c.armor.bon!=null?`${out('equip')}<small>equipment (${esc(c.armor.name)})</small>`:`${inp('def.equip',c.def.equip,{num:1})}<small>equipment</small>`} + ${out('dexdef')}<small>Dex</small> + ${out('szr')}<small>size</small> + ${out('natr')}<small>natural</small> + ${inp('size',c.size,{num:1})}<small>other size</small> + ${inp('def.misc1',c.def.misc1,{num:1})}<small>misc</small> + ${inp('def.misc2',c.def.misc2,{num:1})}<small>misc</small></div>
    <div class="eq"><b>Touch</b> ${out('touch','big')}<small>no equipment or natural armor</small> &nbsp;&nbsp; <b>Flat-footed</b> ${out('flat','big')}<small>no Dex bonus</small></div>
    <div class="eq"><b>Initiative</b> ${out('init','big')}${out('fx.init','fxb')} = ${out('m.dex')}<small>Dex</small> + ${inp('initMisc',c.initMisc,{num:1})}<small>misc</small> &nbsp; <b>Base attack</b> ${out('bab','big')} &nbsp; </div>
    <div class="eq"><b>Speed</b> ${out('speed','big')}<small>ft.</small>${out('fx.speed','fxb')} = ${out('spdb')}<small>base (race)</small> + ${inp('speedMisc',c.speedMisc,{num:1})}<small>misc</small></div>
    <div class="eq"><b>Melee</b> ${out('melee','big')} = ${out('bab1')}<small>base attack</small> + ${out('m.str')}<small>Str</small> + ${out('sz1')}<small>size</small> + ${inp('atk.melee',c.atk.melee,{num:1})}<small>misc</small></div>
    <div class="eq"><b>Ranged</b> ${out('ranged','big')} = ${out('bab2')}<small>base attack</small> + ${out('m.dex')}<small>Dex</small> + ${out('sz2')}<small>size</small> + ${inp('atk.ranged',c.atk.ranged,{num:1})}<small>misc</small></div>
    <table class="st saves"><tr><td></td><th>Total</th><th>Base</th><th>Ability</th><th>Misc</th></tr>${saveRow('fort','Fortitude','con')}${saveRow('ref','Reflex','dex')}${saveRow('will','Will','wis')}</table>
    <div class="g4"><label>Reputation ${out('rep','big')}${out('fx.rep','fxb')}</label><label>Reputation misc${inp('repMisc',c.repMisc,{num:1})}</label><label>Action points${inp('ap',c.ap,{num:1})}</label><label>Wealth bonus${inp('wealth',c.wealth,{num:1})}${occ&&occ.w?`<small class="fsum">Starting Wealth includes +${occ.w} from ${esc(occ.n)}</small>`:''}</label></div></section>
  <section class="sbox"><h4>Skills <span class="muted small" data-o="sphint"></span></h4>
    <div class="tw"><table class="st skills"><tr><th title="Class skill">Class</th><th>Skill</th><th>Key</th><th>Total</th><th>Ranks</th><th>Ability</th><th>Misc</th></tr>${skillRows}</table></div>
    <p class="muted small">● trained only (needs 1 rank). * armor penalty applies. A class skill costs 1 skill point per rank (max ${'<output data-o="maxr"></output>'}); any other costs 2 points per rank (max <output data-o="maxx"></output>). See <a class="x" href="#chapter-skills">Skills</a>.</p></section>
  <section class="sbox"><h4>Weapons and armor</h4>${c.weapons.map(wpn).join('')}${ro?'':'<button class="cmini" id="addWpn">+ Add a weapon</button>'}
    <div class="wpn"><div class="whd">${ar.h?`<a class="x" href="${ar.h}">${esc(ar.name)} rules ↗</a>`:''}${ar.cat?`<span class="pkcat">${esc(ar.cat)} armor</span>`:''}${ro?'':`<button class="cmini" data-pick="armor:0">${ar.name?'Change':'Choose'} armor…</button>${ar.name?' <button class="cmini" data-rmarmor="1">Take off</button>':''}`}</div><div class="g6">${[['name','Armor','w2'],['type','Type'],['equip','Equipment bonus'],['pen','Armor penalty'],['maxdex','Max Dex'],['speed','Speed'],['weight','Weight'],['size','Size'],['props','Special properties','w2']].map(([f,l,cl])=>`<label${cl?` class="${cl}"`:''}>${l}${inp('armor.'+f,ar[f],{num:['pen','maxdex'].includes(f)})}</label>`).join('')}</div>
    <p class="muted small">Choosing armor fills in its equipment bonus under Defense (the nonproficient bonus if you lack the Armor Proficiency feat). Max Dex caps the Dexterity bonus to Defense; the armor penalty applies to skills marked * and, without proficiency, to attack rolls. A weapon chosen from the list works out its own attack bonus.</p></div></section>
  <section class="sbox"><h4>Feats, talents and special abilities</h4>
    <ul class="flist">${featList||(bonusFeats(c).length?'':'<li class="muted">No feats yet.</li>')}${bonusFeats(c).map(([f,w])=>{ const m=BD.ft[f.toLowerCase()]||BD.ft[f.toLowerCase().replace(/\s*\(.*\)$/,'')]; return `<li class="bonusf">${m?`<a class="x" href="${m.h}">${esc(f)}</a>`:esc(f)} <span class="pkcat">bonus feat from ${w}</span>${featSum(f)}</li>`; }).join('')}</ul><div class="fxbox" data-fxlist></div>
    ${ro?'':`<datalist id="dlFeat">${BD.feats.map(f=>`<option value="${esc(f.n)}">`).join('')}</datalist><div class="addrow"><button class="cbtn pkopen-btn" data-pick="feat:char">Browse feats…</button><input id="featIn" list="dlFeat" placeholder="…or type a feat name"><button class="cmini" id="addFeat">Add</button></div>`}
    ${talentsHTML(c,ro)}
    <div class="g2"><label>Other notes on talents and abilities${inp('talents',c.talents,{area:1})}</label><label>Special abilities${inp('special',c.special,{area:1})}</label></div></section>
  <section class="sbox"><h4>Techniques</h4>
    ${c.techs.length?`<div class="tw"><table class="st techs"><tr><th>Technique</th><th>Type</th><th>Rank</th><th>Chakra</th><th>Time</th><th>Perform</th><th>Mastery</th>${ro?'':'<th></th>'}</tr>${techRows}</table></div>`:'<p class="muted">No techniques yet.</p>'}
    ${ro?'':`<datalist id="dlTech">${T.filter(t=>!t.see).map(t=>`<option value="${esc(t.romaji)}">${esc(t.english||'')}</option>`).join('')}</datalist><div class="addrow"><button class="cbtn pkopen-btn" data-pick="tech:char">Browse techniques…</button><input id="techIn" list="dlTech" placeholder="…or type a technique name"><button class="cmini" id="addTech">Add</button></div>`}
    <table class="st small2"><tr><td></td>${TTYPES.map(([t])=>`<th>${t}</th>`).join('')}</tr>
      <tr><th>Learn bonus</th>${TTYPES.map(([t])=>`<td>${out('lb.'+t,'big')}</td>`).join('')}</tr><tr><th>misc</th>${TTYPES.map(([t])=>`<td>${inp('learnMisc.'+t,c.learnMisc[t],{num:1})}</td>`).join('')}</tr>
      <tr><th>Save DC modifier</th>${TTYPES.map(([t])=>`<td>${out('dc.'+t,'big')}</td>`).join('')}</tr><tr><th>misc</th>${TTYPES.map(([t])=>`<td>${inp('dcMisc.'+t,c.dcMisc[t],{num:1})}</td>`).join('')}</tr></table>
    <p class="muted small">Learn check = 1d20 + character level + the type's ability modifier (<a class="x" href="#learning-and-performing-techniques">Learning and Performing Techniques</a>). A technique's save DC = 10 + its rank + the save DC modifier.</p>
    <div class="g3"><label>Technique failure: mobility %${inp('fail.mob',c.fail.mob,{num:1})}</label><label>Concentration %${inp('fail.conc',c.fail.conc,{num:1})}</label><label>Hand/half seals %${inp('fail.seals',c.fail.seals,{num:1})}</label></div></section>
  <div class="scols">
  <section class="sbox"><h4>Gear</h4>${gear}${ro?'':'<button class="cbtn" data-pick="gear:0">Browse gear…</button> <button class="cmini" id="addGear">+ Add your own item</button>'}<p class="small">Total carried: <output data-o="carry"></output> lb. <span class="muted">(weapons, armor and gear with a weight)</span></p><label>Carrying capacity / loads${inp('load',c.load)}</label></section>
  <section class="sbox"><h4>Allegiances, languages and notes</h4><label>Allegiances${inp('allegiances',c.allegiances,{area:1,rows:2})}</label><label>Languages${inp('languages',c.languages,{area:1,rows:2})}</label><label>Notes${inp('notes',c.notes,{area:1,rows:5})}</label></section>
  </div>`;
}
function refresh(){ // recompute every derived number on the sheet
  const c=SH.c, D=calc(c), set=(k,v)=>{ SH.el.querySelectorAll(`[data-o="${CSS.escape(k)}"]`).forEach(o=>o.textContent=v); };
  for(const a of ABL){ set('ra.'+a,D.ab[a].r?sgn(D.ab[a].r):''); set('m.'+a,sgn(D.ab[a].m)); set('tm.'+a,D.ab[a].tm==null?'':sgn(D.ab[a].tm)); }
  set('level',D.level); set('chakra',D.chakra); set('reserve',D.reserve);
  const cl0=BD.cls[(c.classes[0]||{}).c]; set('hphint',cl0&&cl0.hd?`1st level: ${cl0.hd} + Con modifier (${sgn(D.ab.con.e)}). Each later level: roll the class's Hit Die + Con modifier.`:'');
  set('def',D.def); set('cdef',sgn(D.cdef)); set('dexdef',sgn(D.dexDef)); set('touch',D.touch); set('flat',D.flat);
  set('init',sgn(D.init)); set('speed',D.speed); set('spdb',D.speedBase); set('bab',D.babStr); set('bab1',sgn(D.bab)); set('bab2',sgn(D.bab)); set('sz1',sgn(D.size)); set('sz2',sgn(D.size)); set('szr',sgn(D.sizeR)); set('natr',sgn(D.nat));
  set('equip',sgn(D.equip)); set('melee',sgn(D.melee)); set('ranged',sgn(D.ranged));
  D.wpn.forEach((r,i)=>{ if(!r) return; set('wa.'+i,sgn(r.tot)); set('wn.'+i,(r.parts.length?r.parts.join(', '):'')+(r.prof===null?(r.parts.length?'; ':'')+'check proficiency yourself':''));
    set('wd.'+i,r.str?`${sgn(r.str)} Str to damage`:''); });
  { const lb=v=>{ const m=String(v||'').replace(/,/g,'').match(/[\d.]+/); return m?parseFloat(m[0]):0; };
    const tot=c.weapons.reduce((s,w)=>s+lb(w.weight),0)+lb(c.armor.weight)+c.gear.reduce((s,g)=>s+lb(g.wt)*(n0(g.q)||1),0); set('carry',Math.round(tot*10)/10); }
  for(const k of ['fort','ref','will']){ set('sv.'+k,sgn(D.saves[k])); set('bs.'+k,sgn(D[k])); set('sa.'+k,sgn(D.ab[{fort:'con',ref:'dex',will:'wis'}[k]].e)); }
  set('rep',sgn(D.repTot)); set('maxr',D.maxR); set('maxx',D.maxX);
  const left=D.sp-D.spent; set('sphint',`· skill points: ${D.spent} of ${D.sp} spent${left<0?` (${-left} over!)`:left?` (${left} left)`:''}`);
  D.sk.forEach((s,i)=>{ set(`sk.${i}.tot`,s.untr?'—':sgn(s.tot)); set(`sk.${i}.am`,sgn(s.am)); set(`sk.${i}.cls`,s.cls?'✓':'');
    const row=SH.el.querySelector(`tr[data-i="${i}"]`); if(row){ row.classList.toggle('over',s.over); row.classList.toggle('iscs',s.cls); const cb=row.querySelector('[data-cs]'); if(cb) cb.checked=s.cls; } });
  for(const [t] of TTYPES){ set('lb.'+t,sgn(D.learn[t])); set('dc.'+t,sgn(D.dc[t])); }
  const ck=SH.el.querySelector('[data-ck]'); if(ck){ const it=checklist(c,D);
    ck.innerHTML=it.length?`<ul class="cklist">${it.map(([k,t])=>`<li class="ck-${k}">${{todo:'○',warn:'⚠',info:'ℹ'}[k]} ${t}</li>`).join('')}</ul>`:'<p class="ck-ok">✓ Everything the builder can check is done.</p>'; }
  // where feat bonuses went
  const FX=D.fx, agg=a=>{ const m=new Map(); (a||[]).forEach(([n,f])=>m.set(f,(m.get(f)||0)+n)); return [...m].map(([f,n])=>[n,f]); }, tag=a=>a&&a.length?agg(a).map(([n,f])=>`${sgn(n)} ${f}`).join(', '):'';
  D.sk.forEach((s,i)=>set(`sk.${i}.fx`,s.fb?`incl. ${tag(s.fl)}`:''));
  for(const k of ['fort','ref','will']) set('fx.sv.'+k,FX.sv[k].length?`incl. ${tag(FX.sv[k])}`:'');
  for(const k of ['init','speed','chakra','reserve','rep']) set('fx.'+k,FX[k].length?`incl. ${tag(FX[k])}`:'');
  const box=SH.el.querySelector('[data-fxlist]'); if(box){
    const auto=[]; const seen=new Set();
    const note=(arr,what)=>agg(arr).forEach(([n,f])=>auto.push(`${sgn(n)} ${what} <i>(${esc(f)})</i>`));
    note(FX.sv.fort,'Fortitude'); note(FX.sv.ref,'Reflex'); note(FX.sv.will,'Will'); note(FX.init,'Initiative'); note(FX.speed,'ft. speed'); note(FX.chakra,'chakra pool'); note(FX.reserve,'chakra reserve'); note(FX.rep,'Reputation');
    for(const k in FX.sk) note(FX.sk[k],k); for(const k in FX.dc) note(FX.dc[k],k+' save DC'); for(const k in FX.learn) note(FX.learn[k],k+' Learn checks');
    box.innerHTML=(auto.length?`<p class="small"><b>Added to the sheet automatically:</b> ${auto.join(' · ')}</p>`:'')
      +(FX.hand.length?`<p class="small"><b>Add these yourself:</b></p><ul class="small fxhand">${FX.hand.map(([n,t])=>`<li><b>${esc(n)}</b>: ${esc(t)}</li>`).join('')}</ul>`:'')
      +(c.feats.length?`<p class="muted small">Other feats give options or situational bonuses that you apply in play.</p>`:''); }
}
let saveT=null;
function persist(){ if(SH.ro) return; clearTimeout(saveT); saveT=setTimeout(()=>{ const ok=saveMine(SH.c); const s=SH.el.parentNode&&SH.el.parentNode.querySelector('#sStat'); if(s) s.textContent=ok?'Saved in this browser':'Could not save in this browser: download a file to keep your work'; },400); }
function drawSheet(){ SH.el.innerHTML=sheetHTML(); refresh(); }
function openSheet(c,{ro=false,src='mine'}={}){
  SH={c:normChar(c),ro,src};
  const c2=SH.c, inParty=!!party()[c2.id], isMine=!!myChars()[c2.id];
  document.title=`${c2.name||'Character'} — Naruto d20 Wiki`;
  const tools=ro?`${src==='code'?(isMine?`<span class="muted">This is one of your characters. <a class="x" href="#sheet/${esc(c2.id)}">Open your copy</a></span>`:`<button class="cbtn pri" id="sParty">${inParty?'Update in my party':'Add to my party'}</button>`):''}
      ${!isMine?`<button class="cbtn" id="sCopy">Make an editable copy</button>`:''}<button class="cbtn" id="sShare">Share</button><button class="cbtn" data-print>Print</button>`
    :`<button class="cbtn" id="sShare">Share</button><button class="cbtn" id="sDl">Save a file</button><button class="cbtn" data-print>Print</button><span class="muted small" id="sStat">Saved in this browser</span>`;
  $('#view').classList.add('wide');
  $('#view').innerHTML=`<div class="crumb"><a href="#characters">Characters</a> · ${ro?(src==='party'?'party':'shared character'):'my character'}</div>
    <h2>${esc(c2.name||'Unnamed character')}</h2><div class="stools">${tools}</div><div id="shareBox"></div><form class="sheet${ro?' ro':''}" autocomplete="off" onsubmit="return false"></form><div id="cprint" class="cprint" aria-hidden="true"></div>`;
  SH.el=$('#view .sheet'); drawSheet(); try{ $('#cprint').innerHTML=printSheet(SH.c); }catch(err){} // also loads the sheet images ahead of printing
  const v=$('#view');
  if($('#sShare')) $('#sShare').onclick=()=>showShare();
  if($('#sDl')) $('#sDl').onclick=async()=>{ const r=await saveFile(fileName(SH.c),JSON.stringify(compactChar(SH.c),null,1)); $('#sStat').textContent=r==='saved'?'File saved':r==='declined'?'Download cancelled':'Your browser blocked the download'; };
  if($('#sParty')) $('#sParty').onclick=()=>{ const p=party(); p[c2.id]={c:compactChar(SH.c),added:Date.now()}; LS.set(PTK,p); $('#sParty').textContent='In your party ✓'; $('#sParty').disabled=true; };
  if($('#sCopy')) $('#sCopy').onclick=()=>{ const c=normChar(JSON.parse(JSON.stringify(SH.c))); c.id=blankChar().id; saveMine(c); location.hash='sheet/'+c.id; };
  if(ro) return;
  SH.el.addEventListener('input',e=>{ const k=e.target.dataset.k; if(!k) return; setP(SH.c,k,e.target.value);
    if(k==='name') v.querySelector('h2').textContent=e.target.value||'Unnamed character';
    if(/^classes\.\d+\.c$/.test(k)) drawSheet(); else refresh(); persist(); });
  SH.el.addEventListener('change',e=>{ const t=e.target;
    if(t.dataset.cs!=null){ const s=SH.c.skills[+t.dataset.cs], auto=calc(SH.c).cs.has(s.n); s.cs=t.checked===auto?null:t.checked; refresh(); persist(); }
    else if(t.dataset.k&&t.tagName==='SELECT'){ setP(SH.c,t.dataset.k,t.value); drawSheet(); persist(); }
    else if(t.dataset.k&&(t.dataset.k==='occupation'||t.dataset.k==='race')){ drawSheet(); persist(); } });
  SH.el.addEventListener('click',e=>{ const b=e.target.closest('button'); if(!b) return; const c=SH.c, d=b.dataset;
    if(b.id==='addClass') c.classes.push({c:'',lv:1});
    else if(d.rmclass!=null) c.classes.splice(+d.rmclass,1);
    else if(b.id==='addWpn') c.weapons.push({});
    else if(d.rmwpn!=null) c.weapons.splice(+d.rmwpn,1);
    else if(d.rmarmor!=null){ c.armor={}; }
    else if(b.id==='addGear') c.gear.push({});
    else if(d.rmgear!=null) c.gear.splice(+d.rmgear,1);
    else if(d.addsk!=null){ const s=c.skills[+d.addsk]; c.skills.splice(+d.addsk+1,0,{n:s.n,sub:'',r:'',m:''}); }
    else if(b.id==='addFeat'){ const f=$('#featIn').value.trim(); if(!f) return; const m=BD.ft[f.toLowerCase()]; c.feats.push(m?m.n:f); }
    else if(d.rmfeat!=null) c.feats.splice(+d.rmfeat,1);
    else if(d.rmtal!=null) c.tal.splice(+d.rmtal,1);
    else if(d.nat!=null){ const s=c.nat.s, j=s.indexOf(d.nat); if(j>=0) s.splice(j,1); else s.push(d.nat); }
    else if(d.occsk!=null){ const i=c.occ.sk.indexOf(d.occsk); if(i>=0) c.occ.sk.splice(i,1); else c.occ.sk.push(d.occsk); }
    else if(d.addfeat!=null){ if(!c.feats.includes(d.addfeat)) c.feats.push(d.addfeat); }
    else if(b.id==='addTech'){ const t=techByName($('#techIn').value); if(!t){ $('#techIn').classList.add('bad'); return; } if(!c.techs.some(x=>x.id===t.id)) c.techs.push({id:t.id,m:0}); }
    else if(d.rmtech!=null) c.techs.splice(+d.rmtech,1);
    else return;
    drawSheet(); persist(); });
  SH.el.addEventListener('keydown',e=>{ if(e.key==='Enter'&&(e.target.id==='featIn'||e.target.id==='techIn')){ e.preventDefault(); $(e.target.id==='featIn'?'#addFeat':'#addTech').click(); } });
}
async function showShare(){
  const box=$('#shareBox'); const code=await encodeChar(SH.c); const link=location.href.split('#')[0]+'#c='+code;
  box.innerHTML=`<div class="sharebox"><b>Share ${esc(SH.c.name||'this character')}</b>
    <p>Post the link in your group chat. Anyone who opens it sees this sheet and can add it to their party. If the link doesn't open the wiki for them, send the code instead: they paste it into <i>Characters → Open a shared character</i>. A link shows the sheet as it is now, so share a new one after you level up.</p>
    <label>Link<textarea readonly rows="2" id="shLink">${esc(link)}</textarea></label><button class="cbtn" data-copy="shLink">Copy link</button>
    <label>Code<textarea readonly rows="2" id="shCode">${esc(code)}</textarea></label><button class="cbtn" data-copy="shCode">Copy code</button> <button class="cbtn" id="shClose">Close</button></div>`;
  box.querySelectorAll('[data-copy]').forEach(b=>b.onclick=async()=>{ const ta=$('#'+b.dataset.copy); b.textContent=await copyText(ta.value,ta)?'Copied ✓':'Select and copy it'; });
  $('#shClose').onclick=()=>box.innerHTML='';
}
async function routeCharacters(h){
  $('#view').innerHTML='<p class="muted">Loading…</p>'; await bdLoad();
  if(h==='characters') return showCharacters();
  if(h.startsWith('sheet/')){ const c=myChars()[h.slice(6)]; return c?openSheet(c):showCharacters('That character is not saved in this browser.'); }
  if(h.startsWith('party/')){ const p=party()[h.slice(6)]; return p?openSheet(p.c,{ro:true,src:'party'}):showCharacters('That character is not in your party.'); }
  if(h.startsWith('c=')){ try{ openSheet(await decodeChar(h.slice(2)),{ro:true,src:'code'}); }catch(e){ showCharacters('That share link or code could not be read. Check it was copied in full.'); } }
}
