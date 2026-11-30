// ---- NPC builder: #npcs (list), #npc/<id> (edit). Statblocks in the book's format, copied as text or printed as cards.
const NPK='nd20.npcs';
const SIZES=[ // name, attack/Defense modifier, grapple modifier, fighting space, reach
  ['Fine',8,-16,'1/2 ft. by 1/2 ft.','0 ft.'],['Diminutive',4,-12,'1 ft. by 1 ft.','0 ft.'],['Tiny',2,-8,'2 1/2 ft. by 2 1/2 ft.','0 ft.'],
  ['Small',1,-4,'5 ft. by 5 ft.','5 ft.'],['Medium',0,0,'5 ft. by 5 ft.','5 ft.'],['Large',-1,4,'10 ft. by 10 ft.','10 ft.'],
  ['Huge',-2,8,'15 ft. by 15 ft.','15 ft.'],['Gargantuan',-4,12,'20 ft. by 20 ft.','20 ft.'],['Colossal',-8,16,'30 ft. by 30 ft.','30 ft.']];
const SZ=Object.fromEntries(SIZES.map(s=>[s[0],s]));
// creature types (Creatures Compendium): hit die, BAB per HD, good saves, skill points per HD
const CTYPES={'Aberration':[8,.75,'w',2],'Animal':[8,.75,'fr',2],'Construct':[10,.75,'',2],'Dragon':[12,1,'frw',6],'Elemental':[8,.75,'f',2],
  'Fey':[6,.5,'w',6],'Giant':[8,.75,'f',2],'Humanoid':[8,.75,'r',2],'Magical Beast':[10,1,'fr',2],'Monstrous Humanoid':[8,1,'rw',2],
  'Ooze':[10,.75,'',2],'Outsider':[8,1,'frw',8],'Plant':[8,.75,'f',2],'Undead':[12,.5,'w',4],'Vermin':[8,.75,'f',2]};
const ROLES={normal:['Normal',0,0],minion:['Minion',0,0],elite:['Elite',1,0],boss:['Boss',2,1],solo:['Solo',3,2]}; // Defense luck, save luck
const ROLE_HREF={minion:'minion-subtype',elite:'elite-subtype',boss:'boss-subtype',solo:'solo-subtype'};
const TECH_SKILL={'Ninjutsu':'Ninjutsu','Genjutsu':'Genjutsu','Taijutsu':'Taijutsu','Fuinjutsu':'Fuinjutsu','Chakra Control':'Chakra Control','Training':'Taijutsu','Hachimon Tonkou':'Taijutsu','Senjutsu':'Chakra Control'};
const TECH_LABEL={'Chakra Control':'Control'};
const SKILL_FEATS={'acrobatic':['Jump','Tumble'],'alertness':['Listen','Spot'],'animal affinity':['Handle Animal','Ride'],'athletic':['Climb','Swim'],'attentive':['Investigate','Sense Motive'],
  'cautious':['Demolitions','Disable Device'],'confident':['Gamble','Intimidate'],'deceptive':['Bluff','Disguise'],'focused':['Balance','Concentration'],'gearhead':['Computer Use','Repair'],
  'guide':['Navigate','Survival'],'medical expert':['Craft (pharmaceutical)','Treat Injury'],'meticulous':['Forgery','Search'],'nimble':['Escape Artist','Sleight of Hand'],'stealthy':['Hide','Move Silently'],
  'studious':['Decipher Script','Research'],'trustworthy':['Diplomacy','Gather Information'],'vehicle expert':['Drive','Pilot']};

function blankNpc(kind){
  const cr=kind==='creature';
  return {v:1,id:'n'+Date.now().toString(36)+Math.random().toString(36).slice(2,6),name:'',desc:'',role:'normal',cr:'',
    size:'Medium',ctype:cr?'Magical Beast':'Humanoid',subtype:cr?'':'Human',hd:cr?2:0,good:null,
    classes:cr?[]:[{c:'strong-hero',lv:1,ord:false}],
    abil:Object.fromEntries(ABL.map(a=>[a,cr&&a==='int'?'2':'10'])),
    hpOver:'',hpMisc:0,babMisc:0,sa:'',natural:0,equip:0,maxdex:'',defMisc:0,defMiscLbl:'',defNote:'',initMisc:0,speed:'30 ft.',fs:'',reach:'',grapMisc:0,
    attacks:[cr?{name:'bite',kind:'natural',dice:'1d6',n:1,ab:'',sm:'',am:0,dm:0,note:''}:{name:'unarmed',kind:'melee',dice:'1d3',n:1,ab:'',sm:'',am:0,dm:0,note:'nonlethal'}],
    sq:'',al:'',saveMisc:{fort:0,ref:0,will:0},ap:'',cpOver:'',cpMisc:0,repMisc:0,wealth:'',
    occupation:'',skills:[],feats:[],talents:'',techs:[],equipment:'',notes:''};
}
function normNpc(n){ const b=blankNpc(); n=Object.assign(b,n||{});
  n.abil=Object.assign({},b.abil,n.abil||{}); n.saveMisc=Object.assign({},b.saveMisc,n.saveMisc||{});
  for(const k of ['classes','attacks','skills','feats','techs']) if(!Array.isArray(n[k])) n[k]=[];
  return n; }
const myNpcs=()=>LS.get(NPK,{});
function saveNpc(n){ const m=myNpcs(); n.saved=Date.now(); m[n.id]=n; return LS.set(NPK,m); }

// ---- rules
const noAb=v=>v==null||/^\s*[-–—]\s*$/.test(String(v));
const avgHp=(n,d)=>Math.floor(n*(d+1)/2);
function signed(v){ return v<0?'–'+(-v):'+'+v; }
function npcCalc(n){
  const R={ab:{},notes:[]}, role=ROLES[n.role]?n.role:'normal';
  for(const a of ABL){ const none=noAb(n.abil[a]); const s=n0(n.abil[a]); R.ab[a]={none,s,m:none?0:Math.floor((s-10)/2)}; }
  const M=a=>R.ab[a].m;
  const ct=CTYPES[n.ctype]||CTYPES.Humanoid, H=Math.max(0,n0(n.hd));
  const good=n.good||{f:ct[2].includes('f'),r:ct[2].includes('r'),w:ct[2].includes('w')};
  R.good=good; R.ct=ct; R.H=H;
  const gs=h=>h?2+Math.floor(h/2):0, ps=h=>Math.floor(h/3);
  let bab=Math.floor(H*ct[1]), fort=good.f?gs(H):ps(H), ref=good.r?gs(H):ps(H), will=good.w?gs(H):ps(H), cdef=0, rep=0;
  const segs=[]; if(H) segs.push({n:H,d:ct[0],racial:true});
  let Lh=0, Lo=0; const cs=new Set(); R.cls=[];
  n.classes.forEach(k=>{ const lv=Math.max(0,Math.min(30,n0(k.lv))); if(!lv) return; const cl=BD.cls[k.c];
    let row, d, sp, name;
    if(cl&&cl.t){ row=cl.t[Math.min(lv,cl.t.length)-1]; d=cl.hd; sp=cl.sp; name=cl.n; cl.cs.forEach(s=>cs.add(s)); }
    else { row=[n0(k.bab),n0(k.fort),n0(k.ref),n0(k.will),n0(k.def),n0(k.rep)]; d=n0(k.hdie)||8; sp=n0(k.sp); name=k.name||'Class'; }
    bab+=row[0]; fort+=row[1]; ref+=row[2]; will+=row[3]; cdef+=row[4]; rep+=row[5];
    if(k.ord){ Lo+=lv; name=name.replace(/ Hero$/,'')+' Ordinary'; } else Lh+=lv;
    segs.push({n:lv,d,sp}); R.cls.push(`${name} ${lv}`); });
  const L=Lh+Lo, HD=H+L; R.L=L; R.HD=HD; R.Lh=Lh; R.Lo=Lo; R.cs=cs;
  const feats=n.feats.map(f=>f.toLowerCase().trim()), has=f=>feats.includes(f.toLowerCase()), count=f=>feats.filter(x=>x===f.toLowerCase()).length;
  bab+=n0(n.babMisc);
  // hit points
  const con=R.ab.con.none?0:M('con'), tough=count('toughness');
  let hp=0; const hdTxt=[];
  segs.forEach((s,i)=>{ let base;
    if(role==='minion') base=s.n;
    else if(role==='elite') base=s.n*s.d;
    else if(role==='boss') base=2*s.n*s.d;
    else if(role==='solo') base=4*s.n*s.d;
    else base=(i===0&&!s.racial)?s.d+avgHp(s.n-1,s.d):avgHp(s.n,s.d);   // heroes: full hit die at 1st level
    const c=role==='minion'?0:con*s.n; hp+=base+c;
    hdTxt.push(`${s.n}d${s.d}${c?(c>0?'+':'')+c:''}`); });
  if(role==='minion') hp+=con;
  const tEach={minion:1,boss:5,solo:10}[role]||3; if(tough){ hp+=tough*tEach; hdTxt.push(String(tough*tEach)); }
  R.hpCalc=Math.max(1,hp)+n0(n.hpMisc); R.hp=n.hpOver!==''&&n.hpOver!=null?n0(n.hpOver):R.hpCalc; R.hdTxt=hdTxt.join(' plus ')||'—';
  // defense
  const sz=SZ[n.size]||SZ.Medium; R.sz=sz;
  const dexDef=n.maxdex===''||n.maxdex==null?M('dex'):Math.min(M('dex'),n0(n.maxdex));
  const luck=ROLES[role][1];
  const parts=[[dexDef,'dex'],[cdef,'class'],[sz[1],'size'],[n0(n.natural)+count('improved natural armor'),'natural'],[n0(n.equip),'armor'],[luck,'luck'],[n0(n.defMisc),n.defMiscLbl||'misc']];
  R.def=10+parts.reduce((t,[v])=>t+v,0);
  R.defParts=parts.filter(([v,l])=>v||l==='dex').map(([v,l])=>`${signed(v)} ${l}`).join(', ');
  R.touch=R.def-n0(n.natural)-count('improved natural armor')-n0(n.equip); R.flat=R.def-Math.max(0,dexDef);
  R.init=M('dex')+n0(n.initMisc)+(has('improved initiative')?4:0);
  R.bab=bab; R.grap=R.ab.str.none?null:bab+M('str')+sz[2]+n0(n.grapMisc);
  const sl=ROLES[role][2];
  R.saves={fort:fort+con+sl+n0(n.saveMisc.fort)+(has('great fortitude')?2:0),ref:ref+M('dex')+sl+n0(n.saveMisc.ref)+(has('lightning reflexes')?2:0),
    will:will+M('wis')+sl+n0(n.saveMisc.will)+(has('iron will')?2:0)};
  // attacks
  const iter=b=>{ const a=[b]; for(let x=b-5;x>0&&a.length<4;x-=5) a.push(x); return a; };
  const wf=feats.map(f=>(f.match(/^weapon focus \((.+)\)$/)||[])[1]).filter(Boolean);
  R.atk=n.attacks.map(a=>{ const kind=a.kind||'melee', ranged=kind==='ranged';
    const anm=(a.name||'').toLowerCase().trim(), focus=anm&&wf.some(w=>anm.includes(w)||w.includes(anm.replace(/s$/,'')))?1:0;
    const abil=a.ab||(ranged||has('weapon finesse')&&kind!=='ranged'&&/finesse|light/i.test(a.note||'')?'dex':'str');
    const bonus=bab+(R.ab[abil]?M(abil):0)+sz[1]+n0(a.am)+focus-(kind==='secondary'?5:0);
    const smul=a.sm!==''&&a.sm!=null?+a.sm:(ranged?0:kind==='secondary'?.5:1);
    const sb=R.ab.str.none?0:Math.floor(M('str')*smul); const db=sb+n0(a.dm);
    const dice=(a.dice||'').trim();
    const dmg=dice?dice+(db?(db>0?'+':'–')+Math.abs(db):''):(db?String(db):'by weapon');
    const cnt=Math.max(1,n0(a.n)||1), nm=(a.name||'').trim();
    const inner=`${dmg}${a.note?' '+a.note:''}${nm?', '+(cnt>1&&(kind==='natural'||kind==='secondary')?cnt+' '+nm:nm):''}`;
    const word=ranged?'ranged':'melee';
    const natural=kind==='natural'||kind==='secondary';
    return {kind,natural,bonus,sb,single:`${signed(bonus)} ${word} (${dmg}${a.note?' '+a.note:''}${nm?', '+nm:''})`,
      full:`${natural?signed(bonus):iter(bonus).map(signed).join('/')} ${word} (${inner})`}; });
  const weap=R.atk.filter(a=>!a.natural), nat=R.atk.filter(a=>a.natural);
  R.atkLine=R.atk.map(a=>a.single).join(' or ');
  const natFull=nat.map(a=>a.full).join(' and ');
  R.fullLine=[...weap.map(a=>a.full),natFull].filter(Boolean).join(' or ');
  // action points, chakra, reputation, learn
  R.apCalc=Lh?5+Math.floor(Lh/2):0; R.ap=n.ap!==''&&n.ap!=null?n0(n.ap):R.apCalc;
  const conB=R.ab.con.none?0:Math.max(0,M('con')), Hn=H+Lo;
  let cp=0;
  if(!R.ab.con.none){
    if(Lh) cp+=2*Lh+2+conB*Lh;
    if(Hn) cp+=Math.floor((2*Hn+(Lh?0:2)+conB*H)/2);
    if(has('improved chakra pool')) R.notes.push('Improved Chakra Pool is not added automatically: type its bonus in “Bonus chakra”.');
  }
  R.cpCalc=cp+n0(n.cpMisc); R.cp=n.cpOver!==''&&n.cpOver!=null?n0(n.cpOver):R.cpCalc;
  R.rep=rep+n0(n.repMisc)+3*count('renown'); R.learn=HD;
  // skills
  const spPer=s=>Math.max(1,s+M('int'));
  let budget=0; segs.forEach((s,i)=>{ const per=s.racial?(R.ab.int.none?0:spPer(ct[3])):spPer(s.sp); budget+=i===0?per*(s.n+3):per*s.n; });
  R.spBudget=budget; R.spSpent=0; R.maxRanks=HD+3;
  R.sk=n.skills.map(s=>{ const meta=BD.sk[s.n]||{ab:'None'}; const r=n0(s.r); const cross=L&&!H&&!cs.has(s.n); const fb=2*[...new Set(feats)].filter(f=>(SKILL_FEATS[f]||[]).includes(s.n)).length;
    R.spSpent+=cross?r*2:r; const am=meta.ab==='None'?0:M(meta.ab.toLowerCase());
    return {tot:r+am+n0(s.m)+fb,r,cross,fb,over:r>(cross?R.maxRanks/2:R.maxRanks)}; });
  R.featBudget=HD?1+Math.floor(HD/3):0;
  // CR
  R.crCalc=H?'':Lh?String(Lh+Lo):Lo?(Lo>1?String(Lo-1):'1/2'):'';
  R.cr=(n.cr||'').trim()||R.crCalc||'—';
  return R;
}

// ---- statblock text, in the order the book prints it
function npcType(n){ const sub=[n.subtype,ROLES[n.role]&&n.role!=='normal'?ROLES[n.role][0]:''].filter(x=>x&&x.trim()).join(', ');
  return `${n.size} ${n.ctype}${sub?` (${sub})`:''}`; }
function techGroups(n,R){ const g={};
  for(const id of n.techs){ const t=techOf(id); if(!t) continue; const sk=TECH_SKILL[t.category]||t.category||'Other'; (g[sk]=g[sk]||[]).push(t.romaji); }
  return Object.entries(g).map(([sk,list])=>{ const i=n.skills.findIndex(s=>s.n===sk); const b=i>=0?` (${signed(R.sk[i].tot)})`:'';
    return `${TECH_LABEL[sk]||sk}${b} – ${list.join(', ')}`; }); }
function npcParts(n){ const R=npcCalc(n), A=R.ab;
  const fs=(n.fs||'').trim()||R.sz[3], reach=(n.reach||'').trim()||R.sz[4];
  const line=[...(R.cls.length?[R.cls.join('/')]:[]),`CR ${R.cr}`,npcType(n),`HD ${R.hdTxt}`,`hp ${R.hp}`,`Init ${signed(R.init)}`,`Spd ${n.speed||'30 ft.'}`,
    `Defense ${R.def}${n.defNote?', '+n.defNote:''} (${R.defParts}), Touch ${R.touch}, Flat-Footed ${R.flat}`,`BAB ${signed(R.bab)}`,`Grap ${R.grap==null?'—':signed(R.grap)}`,
    ...(R.atkLine?[`Atk ${R.atkLine}`,`Full Atk ${R.fullLine}`]:[]),`FS ${fs}`,`Reach ${reach}`,...(n.sa?[`SA ${n.sa}`]:[]),
    ...([n.sq,n.role==='minion'?'half damage (minion)':''].filter(Boolean).length?[`SQ ${[n.sq,n.role==='minion'?'half damage (minion)':''].filter(Boolean).join(', ')}`]:[]),
    `AL ${n.al||'none'}`,`SV Fort ${signed(R.saves.fort)}, Ref ${signed(R.saves.ref)}, Will ${signed(R.saves.will)}`,`AP ${R.ap}`,`CP ${R.cp}`,`Rep ${signed(R.rep)}`,
    ...(n.wealth!==''&&n.wealth!=null?[`Wealth ${signed(n0(n.wealth))}`]:[]),...(R.L||n.techs.length?[`Learn ${signed(R.learn)}`]:[]),
    ABL.map(a=>`${AB3[a]} ${A[a].none?'—':A[a].s}`).join(', ')];
  const extra=[];
  if(n.occupation) extra.push(['Occupation',n.occupation]);
  const sk=n.skills.map((s,i)=>s.n?`${s.n}${s.sub?` (${s.sub})`:''} ${signed(R.sk[i].tot)}${s.x?` (${s.x})`:''}${s.r===''&&n.imported?'':` (${R.sk[i].r})`}`:'').filter(Boolean);
  if(sk.length) extra.push(['Skills',sk.join(', ')]);
  if(n.feats.length) extra.push(['Feats',n.feats.join(', ')]);
  if(n.talents) extra.push(['Talents',n.talents]);
  const tg=techGroups(n,R); if(tg.length) extra.push(['Techniques Known',tg.join('; ')]);
  if(n.equipment) extra.push(['Equipment',n.equipment]);
  return {R,line,extra};
}
function npcText(n,md){ const {line,extra}=npcParts(n); const b=s=>md?`**${s}**`:s;
  return [b(n.name||'Unnamed NPC'),...(n.desc?[md?`*${n.desc}*`:n.desc]:[]),line.join('; ')+'.',...extra.map(([k,v])=>`${b(k+':')} ${v}${/[.!?]$/.test(v)?'':'.'}`),...(n.notes?['',n.notes]:[])].join('\n'); }
function npcCard(n){ const {R,line,extra}=npcParts(n);
  const ln=line.map(s=>{ const m=s.match(/^(CR|HD|hp|Init|Spd|Defense|BAB|Grap|Atk|Full Atk|FS|Reach|SA|SQ|AL|SV|AP|CP|Rep|Wealth|Learn) (.*)$/s);
    return m?`<b>${m[1]}</b> ${esc(m[2])}`:esc(s); });
  const head=R.cls.length?ln.shift():'', cr=ln.shift(), type=ln.shift();
  return `<div class="npccard"><div class="nchead"><span class="ncname">${esc(n.name||'Unnamed NPC')}</span><span class="nccr">${cr}</span></div>
    <div class="nctype">${head?head+' · ':''}${type}</div>${n.desc?`<p class="ncdesc">${esc(n.desc)}</p>`:''}
    <p class="ncline">${ln.join('; ')}.</p>${extra.map(([k,v])=>`<p class="ncx"><b>${esc(k)}:</b> ${esc(v)}</p>`).join('')}${n.notes?`<p class="ncx ncnotes">${esc(n.notes)}</p>`:''}</div>`; }

// ---- #npcs
function showNpcs(msg){
  const m=myNpcs(), list=Object.values(m).sort((a,b)=>(b.saved||0)-(a.saved||0));
  document.title='NPC Builder — Naruto d20 Wiki'; $('#view').classList.add('wide');
  $('#view').innerHTML=`<div class="crumb"><a href="#friends-and-foes">Friends and Foes</a> · NPC Builder</div><h2>NPC Builder</h2>
  ${msg?`<p class="cmsg">${esc(msg)}</p>`:''}
  <p>Make statblocks for NPCs and creatures. Pick classes or a creature type, set ability scores, and the builder works out hit points, Defense, saves, attacks, chakra and skill totals using the rules in <a class="x" href="#friends-and-foes">Friends and Foes</a> and <a class="x" href="#creature-types-and-subtypes">Creature Types</a>. Any number can be overridden. Copy the finished block as text or print it as a card. NPCs are saved in this browser.</p>
  <div class="cbtns"><button class="cbtn pri" id="npImport">Start from the book or a statblock…</button><button class="cbtn" data-newnpc="npc">+ Blank NPC (classes)</button><button class="cbtn" data-newnpc="creature">+ Blank creature</button>${list.length?'<button class="cbtn" id="npPrintAll">Print all as cards</button>':''}</div>
  ${list.length?`<ul class="clist">${list.map(x=>{ let R; try{ R=npcCalc(normNpc(x)); }catch(e){ R={cr:'?',cls:[]}; }
    return `<li><a class="x" href="#npc/${esc(x.id)}"><b>${esc(x.name||'Unnamed NPC')}</b></a><span>CR ${esc(R.cr)} · ${esc(R.cls.length?R.cls.join('/'):npcType(normNpc(x)))}</span>
      <button class="cmini" data-dupnpc="${esc(x.id)}">Duplicate</button><button class="cmini" data-delnpc="${esc(x.id)}">Delete</button></li>`; }).join('')}</ul>`:'<p class="muted">No NPCs yet.</p>'}
  <div id="npAll" class="npprint"></div>`;
  $('#view .cbtns').insertAdjacentHTML('afterend','<div id="impBox"></div>');
  $('#view').onclick=e=>{ const b=e.target.closest('button'); if(!b) return; const d=b.dataset;
    if(b.id==='npImport'){ showImport(); return; }
    if(b.closest('#impBox')) return;
    if(d.newnpc){ const n=blankNpc(d.newnpc); saveNpc(n); location.hash='npc/'+n.id; }
    else if(d.dupnpc){ const n=normNpc(JSON.parse(JSON.stringify(myNpcs()[d.dupnpc]))); n.id=blankNpc().id; n.name=(n.name||'NPC')+' (copy)'; saveNpc(n); showNpcs(); }
    else if(d.delnpc){ const x=myNpcs()[d.delnpc]; if(!confirmDel(b,x)) return; const m2=myNpcs(); delete m2[d.delnpc]; LS.set(NPK,m2); showNpcs('Deleted '+(x.name||'the NPC')+'.'); }
    else if(b.id==='npPrintAll'){ $('#npAll').innerHTML=list.map(x=>npcCard(normNpc(x))).join(''); document.body.classList.add('npcprinting'); hideTip(); window.print(); } };
}
function confirmDel(b,x){ if(b.dataset.armed) return true; b.dataset.armed='1'; b.textContent='Click again to delete'; setTimeout(()=>{ if(b.isConnected){ delete b.dataset.armed; b.textContent='Delete'; } },4000); return false; }
window.addEventListener('afterprint',()=>document.body.classList.remove('npcprinting'));

// ---- #npc/<id>
let NP=null;
function ni(path,val,o={}){ const v=val==null?'':val;
  if(o.area) return `<textarea data-k="${path}" rows="${o.rows||3}"${o.ph?` placeholder="${esc(o.ph)}"`:''}>${esc(v)}</textarea>`;
  return `<input data-k="${path}" value="${esc(v)}"${o.num?' inputmode="numeric" class="num"':''}${o.list?` list="${o.list}"`:''}${o.ph?` placeholder="${esc(o.ph)}"`:''}>`; }
const nsel=(path,val,opts)=>`<select data-k="${path}">${opts.map(([v,l])=>`<option value="${esc(v)}"${String(v)===String(val)?' selected':''}>${esc(l)}</option>`).join('')}</select>`;
function npcFormHTML(){
  const n=NP.n, R=npcCalc(n);
  const clsOpts=[['','Other class (type its numbers)'],...BD.classes.map(x=>[x.id,x.n])];
  const classRows=n.classes.map((k,i)=>{ const cl=BD.cls[k.c];
    return `<div class="crow">${nsel(`classes.${i}.c`,k.c,clsOpts)}${!cl?ni(`classes.${i}.name`,k.name,{ph:'Class name'}):''}
      <label>Level ${ni(`classes.${i}.lv`,k.lv,{num:1})}</label><label title="An ordinary (nonheroic) class: no action points, no bonus chakra from Constitution, CR 1 lower"><input type="checkbox" data-chk="classes.${i}.ord"${k.ord?' checked':''}> Ordinary</label>
      ${!cl?`<span class="cust">${['bab:Base attack','fort:Fort','ref:Ref','will:Will','def:Defense','rep:Reputation','hdie:Hit die (d)','sp:Skill pts/level'].map(s=>{const [f,l]=s.split(':');return `<label>${l} ${ni(`classes.${i}.${f}`,k[f],{num:1})}</label>`;}).join('')}</span>`:''}
      <button class="cmini" data-rmclass="${i}">Remove</button></div>`; }).join('');
  const atkRows=n.attacks.map((a,i)=>`<div class="crow natk">
      <label>Name${ni(`attacks.${i}.name`,a.name,{ph:'ninja-to, bite…'})}</label>
      <label>Kind${nsel(`attacks.${i}.kind`,a.kind,[['melee','Melee weapon'],['ranged','Ranged weapon'],['natural','Natural (primary)'],['secondary','Natural (secondary, –5)']])}</label>
      <label>Damage dice${ni(`attacks.${i}.dice`,a.dice,{ph:'1d8'})}</label>
      ${a.kind==='natural'||a.kind==='secondary'?`<label>How many${ni(`attacks.${i}.n`,a.n,{num:1})}</label>`:''}
      <label>Attack uses${nsel(`attacks.${i}.ab`,a.ab||'',[['','Auto'],['str','Str'],['dex','Dex']])}</label>
      <label>Str to damage${nsel(`attacks.${i}.sm`,a.sm??'',[['','Auto'],['0','None'],['0.5','× ½'],['1','× 1'],['1.5','× 1½']])}</label>
      <label>Attack misc${ni(`attacks.${i}.am`,a.am,{num:1})}</label><label>Damage misc${ni(`attacks.${i}.dm`,a.dm,{num:1})}</label>
      <label>Note${ni(`attacks.${i}.note`,a.note,{ph:'lethal, fire…'})}</label><button class="cmini" data-rmatk="${i}">×</button></div>`).join('');
  const skillRows=n.skills.map((s,i)=>{ const meta=BD.sk[s.n]; const r=R.sk[i];
    return `<tr${r.over?' class="over"':''}><td class="sn">${meta?`<a class="x" href="${meta.h}">${esc(s.n)}</a>`:esc(s.n)}${meta&&meta.sub?` (${ni(`skills.${i}.sub`,s.sub,{ph:'specialty'})})`:''}${r.cross?' <span class="muted small">cross-class</span>':''}${r.fb?` <span class="muted small">+${r.fb} feat</span>`:''}${s.x?` <span class="muted small">(${esc(s.x)})</span>`:''}</td>
      <td class="ab">${meta?meta.ab:''}</td><td><output class="big" data-o="sk.${i}">${signed(r.tot)}</output></td><td>${ni(`skills.${i}.r`,s.r,{num:1})}</td><td>${ni(`skills.${i}.m`,s.m,{num:1})}</td><td><button class="cmini" data-rmsk="${i}">×</button></td></tr>`; }).join('');
  const featList=n.feats.map((f,i)=>{ const m=BD.ft[f.toLowerCase()]||BD.ft[f.toLowerCase().replace(/\s*\(.*\)$/,'')]; return `<li>${m?`<a class="x" href="${m.h}">${esc(f)}</a>`:esc(f)} <button class="cmini" data-rmfeat="${i}">×</button>${featSum(f)}</li>`; }).join('');
  const techList=n.techs.map((id,i)=>{ const t=techOf(id); return `<li>${t?`<a class="x" href="#${t.id}">${esc(t.romaji)}</a> <span class="muted small">${esc(t.category||'')} ${esc(t.rank||'')}</span>`:esc(id)} <button class="cmini" data-rmtech="${i}">×</button></li>`; }).join('');
  const g=R.good, ct=CTYPES[n.ctype];
  return `
  <datalist id="dlOcc">${BD.occupations.map(o=>`<option value="${esc(o.n)}">`).join('')}</datalist>
  <section class="sbox"><h4>Basics</h4><div class="g4">
    <label class="w2">Name${ni('name',n.name)}</label><label>Challenge rating${ni('cr',n.cr,{ph:R.crCalc?'auto: '+R.crCalc:'type it'})}</label>
    <label>${n.role!=='normal'?`<a class="x" href="#${ROLE_HREF[n.role]}">Encounter role</a>`:'Encounter role'}${nsel('role',n.role,Object.entries(ROLES).map(([k,v])=>[k,v[0]]))}</label>
    <label>Size${nsel('size',n.size,SIZES.map(s=>[s[0],s[0]]))}</label><label><a class="x" href="#creature-types-and-subtypes">Type</a>${nsel('ctype',n.ctype,Object.keys(CTYPES).map(k=>[k,k]))}</label>
    <label class="w2">Subtypes${ni('subtype',n.subtype,{ph:'Human, Demonic…'})}</label></div>
    <label>Short description${ni('desc',n.desc,{ph:'One line shown under the name'})}</label>
    <p class="muted small">${n.role==='normal'?'Minion, elite, boss and solo roles change hit points, Defense and saves as described in Friends and Foes.':esc(ROLES[n.role][0])+': hit points, Defense'+(ROLES[n.role][2]?' and saves':'')+' are adjusted automatically.'+(n.role==='minion'?' “Half damage (minion)” is added to its special qualities.':'')} Challenge rating is worked out for classed characters (heroic levels; ordinary levels count one less). Type it for creatures.</p></section>
  <div class="scols">
  <section class="sbox"><h4>Racial hit dice</h4><div class="g3">
    <label>Hit dice${ni('hd',n.hd,{num:1})}</label><label>Hit die<output class="big">d${ct[0]}</output></label><label>Base attack<output class="big">${ct[1]===1?'= HD':ct[1]===.75?'¾ HD':'½ HD'}</output></label></div>
    <div class="eq"><b>Good saves</b> ${[['f','Fort'],['r','Ref'],['w','Will']].map(([k,l])=>`<label class="inl"><input type="checkbox" data-good="${k}"${g[k]?' checked':''}> ${l}</label>`).join(' ')} ${n.good?'<button class="cmini" id="goodReset">Use type default</button>':''}</div>
    <p class="muted small">${R.H?`${R.H} HD of ${esc(n.ctype)}: ${ct[3]} + Int skill points per HD, quadrupled for the first.`:'Leave at 0 for a character with only class levels.'}${n.ctype==='Humanoid'?' Humanoid racial dice use d8, ¾ base attack and good Reflex (the book gives no numbers for them).':''}${n.ctype==='Elemental'?' Elementals: Fort is good for earth, ice and water; Ref for fire, lightning and wind.':''}</p></section>
  <section class="sbox"><h4>Class levels</h4>${classRows||'<p class="muted">No class levels.</p>'}<button class="cmini" id="addClass">+ Add a class</button></section>
  </div>
  <div class="scols">
  <section class="sbox"><h4>Abilities</h4><table class="st abil"><tr><td></td><th>Score</th><th>Modifier</th></tr>
    ${ABL.map(a=>`<tr><th>${AB3[a].toUpperCase()}<small>${ABFULL[a]}</small></th><td>${ni('abil.'+a,n.abil[a],{num:1})}</td><td><output class="big" data-o="m.${a}">${R.ab[a].none?'—':signed(R.ab[a].m)}</output></td></tr>`).join('')}</table>
    <p class="muted small">Type “—” for a creature with no score (constructs and undead have no Con; mindless creatures no Int).</p></section>
  <section class="sbox"><h4>Hit points, chakra and more</h4><div class="g3">
    <label>Hit points<output class="big" data-o="hp">${R.hpCalc}</output></label><label>Bonus hit points${ni('hpMisc',n.hpMisc,{num:1})}</label><label>Override${ni('hpOver',n.hpOver,{num:1,ph:'auto'})}</label>
    <label>Chakra pool<output class="big" data-o="cp">${R.cpCalc}</output></label><label>Bonus chakra${ni('cpMisc',n.cpMisc,{num:1})}</label><label>Override${ni('cpOver',n.cpOver,{num:1,ph:'auto'})}</label>
    <label>Action points<output class="big" data-o="ap">${R.apCalc}</output></label><label>Override${ni('ap',n.ap,{num:1,ph:'auto'})}</label><span></span>
    <label>Reputation<output class="big" data-o="rep">${signed(R.rep)}</output></label><label>Reputation misc${ni('repMisc',n.repMisc,{num:1})}</label><label>Wealth bonus${ni('wealth',n.wealth,{num:1,ph:'none'})}</label></div>
    <p class="muted small">HD <span data-o="hdtxt">${esc(R.hdTxt)}</span>. Heroes get a full hit die at 1st level, then the average; racial hit dice use the average. Toughness is counted. <a class="x" href="#chakra">Chakra</a>: heroic levels 2 per level (doubled at 1st) + Con bonus; nonheroic dice and ordinary levels are halved.</p></section>
  </div>
  <section class="sbox"><h4>Defense, movement and saves</h4>
    <div class="nstats"><span><b>Defense</b> <output class="big" data-o="def">${R.def}</output></span><span><b>Touch</b> <output class="big" data-o="touch">${R.touch}</output></span><span><b>Flat-footed</b> <output class="big" data-o="flat">${R.flat}</output></span>
      <span><b>Initiative</b> <output class="big" data-o="init">${signed(R.init)}</output></span><span><b>Base attack</b> <output class="big" data-o="bab">${signed(R.bab)}</output></span><span><b>Grapple</b> <output class="big" data-o="grap">${R.grap==null?'—':signed(R.grap)}</output></span>
      <span><b>Fort</b> <output class="big" data-o="sv.fort">${signed(R.saves.fort)}</output></span><span><b>Ref</b> <output class="big" data-o="sv.ref">${signed(R.saves.ref)}</output></span><span><b>Will</b> <output class="big" data-o="sv.will">${signed(R.saves.will)}</output></span></div>
    <div class="g4"><label>Natural armor${ni('natural',n.natural,{num:1})}</label><label>Armor (equipment)${ni('equip',n.equip,{num:1})}</label><label>Armor max Dex${ni('maxdex',n.maxdex,{num:1,ph:'none'})}</label><label>Other Defense bonus${ni('defMisc',n.defMisc,{num:1})}</label>
      <label>Other bonus is…${ni('defMiscLbl',n.defMiscLbl,{ph:'dodge, deflection'})}</label><label class="w2">Extra Defense note${ni('defNote',n.defNote,{ph:'e.g. 22 melee'})}</label><label>Initiative misc${ni('initMisc',n.initMisc,{num:1})}</label>
      <label class="w2">Speed${ni('speed',n.speed,{ph:'30 ft., fly 60 ft. (good)'})}</label><label>Space${ni('fs',n.fs,{ph:R.sz[3]})}</label><label>Reach${ni('reach',n.reach,{ph:R.sz[4]})}</label>
      <label>Base attack misc${ni('babMisc',n.babMisc,{num:1})}</label><label>Grapple misc${ni('grapMisc',n.grapMisc,{num:1})}</label><label>Fort misc${ni('saveMisc.fort',n.saveMisc.fort,{num:1})}</label><label>Ref misc${ni('saveMisc.ref',n.saveMisc.ref,{num:1})}</label><label>Will misc${ni('saveMisc.will',n.saveMisc.will,{num:1})}</label></div>
    <p class="muted small">Defense = 10 + Dex + class bonus + size + natural + armor + other${n.role!=='normal'?' + the role\'s luck bonus':''}. Grapple = base attack + Str + size + misc. Feats that change numbers are applied automatically: Toughness, Improved Initiative, Great Fortitude, Lightning Reflexes, Iron Will, Weapon Focus (weapon), Improved Natural Armor, Renown and the +2 skill feats such as Alertness and Stealthy.</p></section>
  <section class="sbox"><h4>Attacks</h4>${atkRows}<button class="cmini" id="addAtk">+ Add an attack</button>
    <p class="muted small">Attack = base attack + Str (Dex for ranged) + size + misc. Weapons get extra attacks at –5 in the full attack; natural attacks don't. Secondary natural attacks are at –5 and add half Str to damage. Put Weapon Focus, magic bonuses and the like in the misc boxes.</p></section>
  <section class="sbox"><h4>Skills <span class="muted small" data-o="sphint">${R.spSpent} of ${R.spBudget} skill points · max ${R.maxRanks} ranks</span></h4>
    ${n.skills.length?`<div class="tw"><table class="st skills"><tr><th>Skill</th><th>Key</th><th>Total</th><th>Ranks</th><th>Misc</th><th></th></tr>${skillRows}</table></div>`:''}
    <datalist id="dlSk">${BD.skills.map(s=>`<option value="${esc(s.n)}">`).join('')}</datalist><div class="addrow"><input id="skIn" list="dlSk" placeholder="Add a skill…"><button class="cmini" id="addSk">Add</button></div></section>
  <div class="scols">
  <section class="sbox"><h4>Feats <span class="muted small">${R.featBudget} from hit dice${R.L?' + class bonus feats':''}</span></h4><ul class="flist">${featList||'<li class="muted">No feats yet.</li>'}</ul>
    <datalist id="dlFeat">${BD.feats.map(f=>`<option value="${esc(f.n)}">`).join('')}</datalist><div class="addrow"><button class="cbtn pkopen-btn" data-pick="feat:npc">Browse feats…</button><input id="featIn" list="dlFeat" placeholder="…or type a feat name"><button class="cmini" id="addFeat">Add</button></div></section>
  <section class="sbox"><h4>Techniques</h4><ul class="flist">${techList||'<li class="muted">No techniques yet.</li>'}</ul>
    <datalist id="dlTech">${T.filter(t=>!t.see).map(t=>`<option value="${esc(t.romaji)}">${esc(t.english||'')}</option>`).join('')}</datalist><div class="addrow"><button class="cbtn pkopen-btn" data-pick="tech:npc">Browse techniques…</button><input id="techIn" list="dlTech" placeholder="…or type a technique name"><button class="cmini" id="addTech">Add</button></div>
    <p class="muted small">Grouped by type in the statblock, with the matching skill's total if the NPC has it.</p></section>
  </div>
  <section class="sbox"><h4>Everything else</h4><div class="g2">
    <label>Special attacks (SA)${ni('sa',n.sa,{area:1,rows:2,ph:'improved grab, pounce, rake (1d8+3)'})}</label><label>Special qualities (SQ)${ni('sq',n.sq,{area:1,rows:2,ph:'darkvision 60 ft., scent, DR 5/chakra'})}</label><label>Allegiances (AL)${ni('al',n.al,{area:1,rows:2,ph:'Konoha, self'})}</label>
    <label>Occupation${ni('occupation',n.occupation,{list:'dlOcc'})}</label><label>Talents and class abilities${ni('talents',n.talents,{area:1,rows:2})}</label>
    <label>Equipment${ni('equipment',n.equipment,{area:1,rows:2})}</label><label>Notes and tactics${ni('notes',n.notes,{area:1,rows:2})}</label></div></section>`;
}
function npcRefresh(){ const n=NP.n, R=npcCalc(n), o=k=>NP.el.querySelector(`[data-o="${k}"]`); const set=(k,v)=>{ const e=o(k); if(e) e.textContent=v; };
  for(const a of ABL) set('m.'+a,R.ab[a].none?'—':signed(R.ab[a].m));
  set('hp',R.hpCalc); set('cp',R.cpCalc); set('ap',R.apCalc); set('rep',signed(R.rep)); set('def',R.def); set('touch',R.touch); set('flat',R.flat);
  set('init',signed(R.init)); set('bab',signed(R.bab)); set('grap',R.grap==null?'—':signed(R.grap));
  for(const k of ['fort','ref','will']) set('sv.'+k,signed(R.saves[k]));
  R.sk.forEach((s,i)=>set('sk.'+i,signed(s.tot)));
  set('sphint',`${R.spSpent} of ${R.spBudget} skill points · max ${R.maxRanks} ranks`);
  set('hdtxt',R.hdTxt);
  const cr=NP.el.querySelector('[data-k="cr"]'); if(cr) cr.placeholder=R.crCalc?'auto: '+R.crCalc:'type it';
  $('#npPrev').innerHTML=npcCard(n)+(R.notes.length?`<p class="muted small">${R.notes.map(esc).join(' ')}</p>`:'');
}
let npSaveT=null;
function npcPersist(){ clearTimeout(npSaveT); npSaveT=setTimeout(()=>{ const ok=saveNpc(NP.n); const s=$('#npStat'); if(s) s.textContent=ok?'Saved in this browser':'Could not save in this browser'; },400); }
function npcDraw(){ const y=$('#main').scrollTop; NP.el.innerHTML=npcFormHTML(); npcRefresh(); $('#main').scrollTop=y; }
function openNpc(n){
  NP={n:normNpc(n)};
  document.title=`${NP.n.name||'NPC'} — Naruto d20 Wiki`;
  $('#view').classList.add('wide','xwide');
  $('#view').innerHTML=`<div class="crumb"><a href="#npcs">NPC Builder</a> · ${esc(NP.n.name||'Unnamed NPC')}</div>
    <div class="stools"><button class="cbtn pri" id="npCopy">Copy statblock</button><button class="cbtn" id="npCopyMd">Copy for Discord</button><button class="cbtn" id="npPrint">Print card</button><span class="muted small" id="npStat">Saved in this browser</span></div>
    ${NP.n.imported?`<p class="cmsg">Imported${NP.n.from?` from <a class="x" href="#${esc(NP.n.from.pid)}">${esc(NP.n.from.src)}</a>`:''}. The numbers match the printed statblock: wherever the builder's maths differs from the book, the difference sits in a misc or bonus box. Feats you add now change the numbers on top of that. Anything the builder couldn't place is under <i>Notes and tactics</i>.</p>`:''}
    <div class="npwrap"><form class="sheet npced" autocomplete="off" onsubmit="return false"></form><aside class="npside"><h4>Statblock</h4><div id="npPrev" class="npprint"></div></aside></div>`;
  NP.el=$('#view .npced'); npcDraw();
  const copy=async(md,b)=>{ const t=npcText(NP.n,md); const ok=await copyText(t); b.textContent=ok?'Copied ✓':'Copy failed: select the text in the card'; setTimeout(()=>b.textContent=md?'Copy for Discord':'Copy statblock',1800); };
  $('#npCopy').onclick=e=>copy(false,e.target); $('#npCopyMd').onclick=e=>copy(true,e.target);
  $('#npPrint').onclick=()=>{ document.body.classList.add('npcprinting'); hideTip(); window.print(); };
  const el=NP.el;
  el.addEventListener('input',e=>{ const k=e.target.dataset.k; if(!k||e.target.tagName==='SELECT') return; setP(NP.n,k,e.target.value);
    if(k==='name') $('#view .crumb').lastChild.textContent=' '+(e.target.value||'Unnamed NPC');
    npcRefresh(); npcPersist(); });
  el.addEventListener('change',e=>{ const t=e.target;
    if(t.dataset.k&&t.tagName==='SELECT'){ setP(NP.n,t.dataset.k,t.value); if(t.dataset.k==='ctype') NP.n.good=null; npcDraw(); npcPersist(); }
    else if(t.dataset.chk){ setP(NP.n,t.dataset.chk,t.checked); npcDraw(); npcPersist(); }
    else if(t.dataset.good){ const R=npcCalc(NP.n); NP.n.good=Object.assign({},R.good,{[t.dataset.good]:t.checked}); npcDraw(); npcPersist(); } });
  el.addEventListener('click',e=>{ const b=e.target.closest('button'); if(!b) return; const n=NP.n, d=b.dataset;
    if(b.id==='addClass') n.classes.push({c:n.classes.length?'':'strong-hero',lv:1,ord:false});
    else if(d.rmclass!=null) n.classes.splice(+d.rmclass,1);
    else if(b.id==='addAtk') n.attacks.push({name:'',kind:'melee',dice:'',n:1,ab:'',sm:'',am:0,dm:0,note:''});
    else if(d.rmatk!=null) n.attacks.splice(+d.rmatk,1);
    else if(b.id==='goodReset') n.good=null;
    else if(b.id==='addSk'){ const v=$('#skIn').value.trim(); const s=BD.skills.find(x=>x.n.toLowerCase()===v.toLowerCase()); if(!s){ $('#skIn').classList.add('bad'); return; } n.skills.push({n:s.n,sub:'',r:'',m:''}); }
    else if(d.rmsk!=null) n.skills.splice(+d.rmsk,1);
    else if(b.id==='addFeat'){ const f=$('#featIn').value.trim(); if(!f) return; const m=BD.ft[f.toLowerCase()]; n.feats.push(m?m.n:f); }
    else if(d.rmfeat!=null) n.feats.splice(+d.rmfeat,1);
    else if(b.id==='addTech'){ const t=techByName($('#techIn').value); if(!t){ $('#techIn').classList.add('bad'); return; } if(!n.techs.includes(t.id)) n.techs.push(t.id); }
    else if(d.rmtech!=null) n.techs.splice(+d.rmtech,1);
    else return;
    npcDraw(); npcPersist(); });
  el.addEventListener('keydown',e=>{ const m={skIn:'#addSk',featIn:'#addFeat',techIn:'#addTech'}[e.target.id]; if(e.key==='Enter'&&m){ e.preventDefault(); $(m).click(); setTimeout(()=>{ const i=$('#'+e.target.id); if(i) i.focus(); },0); } });
}
async function routeNpcs(h){
  $('#view').innerHTML='<p class="muted">Loading…</p>'; await bdLoad();
  if(h==='npcs') return showNpcs();
  const n=myNpcs()[h.slice(4)]; return n?openNpc(n):showNpcs('That NPC is not saved in this browser.');
}
