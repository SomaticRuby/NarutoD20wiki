// ---- printed sheet: the book's own two-page Character Record Sheet (pages taken straight from the PDF), with the character's values written onto it
const CARRY=[0,10,20,30,40,50,60,70,80,90,100,115,130,150,175,200,230,260,300,350,400,460,520,600,700,800,920,1040,1200,1400]; // MSRD Table: Carrying Capacity (heavy load max)
function maxLoad(str,size){ str=Math.floor(str); if(str<1) return 0; let mult=1; while(str>29){ str-=10; mult*=4; }
  const sm={1:.75,2:.5,4:.25,8:.125,'-1':2,'-2':4,'-4':8,'-8':16}[size]||1; return Math.floor(CARRY[str]*mult*sm); }
// the sheet's printed skill rows, top to bottom (the last two rows are blank on the sheet)
const SHEET_SKILLS=['Balance','Bluff','Chakra Control','Climb','Computer Use','Concentration','Craft','Craft','Decipher Script','Demolitions','Diplomacy','Disable Device','Disguise','Drive','Escape Artist','Forgery','Fuinjutsu','Gamble','Gather Information','Genjutsu','Handle Animal','Hide','Intimidate','Investigate','Jump','Knowledge','Knowledge','Listen','Move Silently','Navigate','Ninjutsu','Perform','Pilot','Profession','Read/Write Language','Read/Write Language','Repair','Research','Ride','Search','Sense Motive','Sleight of Hand','Speak Language','Speak Language','Spot','Survival','Swim','Taijutsu','Treat Injury','Tumble','',''];
function printSheet(c){
  const D=calc(c), L=D.level, M=a=>D.ab[a].e, e=v=>esc(v==null?'':String(v)), sg=v=>v===''||v==null?'':sgn(v);
  // b(): text centred in a box [x0,y0,x1,y1]; t(): text sitting on a ruled line, left edge x, baseline y, width w (coordinates are pixels of the 1162×1639 sheet image)
  const b=(x0,y0,x1,y1,v,cls='')=>v===''||v==null?'':`<div class="pv b ${cls}" style="left:${x0}px;top:${y0}px;width:${x1-x0}px;height:${y1-y0}px">${e(v)}</div>`;
  const t=(x,y,w,v,cls='')=>v===''||v==null?'':`<div class="pv t ${cls}" style="left:${x}px;top:${y-22}px;width:${w}px">${e(v)}</div>`;
  const page=(n,body)=>`<div class="ppg"><img class="pbg" src="cs${n}.jpg" alt="">${body}</div>`;
  const clsLine=c.classes.filter(k=>n0(k.lv)).map(k=>`${(BD.cls[k.c]||{}).n||k.name||'?'} ${n0(k.lv)}`).join(' / ');
  let o='';
  // header
  o+=t(234,86,450,c.name,'big')+t(700,86,240,c.player)+t(234,138,450,clsLine+(L?` (level ${L})`:'')+(c.race&&c.race!=='Human'?` · ${c.race}`:''))+t(700,138,240,c.occupation);
  [[c.age,234,88],[c.gender,330,120],[c.height,458,110],[c.weight,576,120],[c.eyes,706,90],[c.hair,802,90],[c.skin,900,60]].forEach(([v,x,w])=>o+=t(x,190,w,v));
  // abilities
  [[272,305],[320,352],[366,400],[418,452],[468,502],[520,554]].forEach(([y0,y1],i)=>{ const a=ABL[i], A=D.ab[a], tt=c.abil[a].t;
    o+=b(103,y0,158,y1,A.s,'xl')+b(175,y0,229,y1,sgn(A.m),'xl')+b(249,y0,304,y1,tt,'xl')+b(320,y0,375,y1,A.tm==null?'':sgn(A.tm),'xl'); });
  // hp, chakra
  o+=b(540,260,590,295,c.hp.max,'l')+b(598,260,715,295,c.hp.cur,'l')+b(856,260,973,295,L?`${D.chakra} / ${D.reserve}`:'','l')+b(981,260,1152,295,c.chakra.cur,'l');
  // defense
  const m1=D.nat+n0(c.def.misc1), m2=n0(c.def.misc2);
  [[540,590,D.def],[668,718,sgn(D.cdef)],[729,779,sgn(D.equip)],[790,840,sgn(D.dexDef)],[852,902,sgn(D.size)],[914,964,m1?sgn(m1):''],[979,1029,m2?sgn(m2):''],[1048,1096,D.touch],[1103,1152,D.flat]].forEach(([x0,x1,v])=>o+=b(x0,305,x1,340,v,'l'));
  o+=b(540,393,590,428,sgn(D.init),'l')+b(606,393,656,428,sgn(M('dex')),'l')+b(669,393,717,428,sg(D.init-M('dex')||''),'l');
  o+=b(628,481,716,517,L?D.babStr:'','l')+b(628,535,716,571,`${D.speed} ft.`,'l');
  // saves
  [['fort','con',640,675],['ref','dex',682,716],['will','wis',722,756]].forEach(([k,a,y0,y1])=>{ const mi=D.saves[k]-D[k]-M(a);
    o+=b(173,y0,228,y1,sgn(D.saves[k]),'xl')+b(264,y0,320,y1,sgn(D[k]),'l')+b(338,y0,393,y1,sgn(M(a)),'l')+b(411,y0,466,y1,mi?sgn(mi):'','l'); });
  o+=b(662,640,716,674,sgn(D.repTot),'l')+b(662,682,716,716,c.ap,'l')+b(662,722,716,756,c.wealth,'l');
  // attacks
  [[832,866,D.melee,M('str'),n0(c.atk.melee)],[878,912,D.ranged,M('dex'),n0(c.atk.ranged)]].forEach(([y0,y1,tot,am,mi])=>{
    o+=b(218,y0,352,y1,L?sgn(tot):'','xl')+b(409,y0,500,y1,sgn(D.bab),'l')+b(519,y0,575,y1,sgn(am),'l')+b(592,y0,648,y1,sgn(D.size),'l')+b(666,y0,720,y1,mi?sgn(mi):'','l'); });
  // weapons (the sheet has three)
  c.weapons.filter(w=>w&&(w.name||w.dmg||w.atk)).slice(0,3).forEach((w,k)=>{ const i=c.weapons.indexOf(w), r=D.wpn[i], dy=k*152.5;
    const atk=r?sgn(r.tot):w.atk||'', dmg=(w.dmg||'')+(r&&r.str?` ${sgn(r.str)}`:'');
    o+=b(16,997+dy,222,1027+dy,w.name)+b(232,997+dy,448,1027+dy,atk,'l')+b(459,997+dy,601,1027+dy,dmg)+b(611,997+dy,716,1027+dy,w.crit);
    o+=b(18,1051+dy,100,1081+dy,w.range,'s')+b(108,1051+dy,198,1081+dy,w.weight,'s')+b(208,1051+dy,320,1081+dy,w.type,'s')+b(329,1051+dy,422,1081+dy,w.size,'s')+b(435,1051+dy,716,1081+dy,w.props,'s'); });
  // armor
  const ar=c.armor||{}, has=!!(ar.name||ar.type);
  if(has){ o+=b(16,1471,206,1501,ar.name)+b(216,1471,402,1501,ar.type,'s')+b(412,1471,560,1501,sgn(D.armorAuto?D.equip:n0(ar.equip)),'l');
    if(D.armorP!=null) o+=`<div class="pv b l" style="left:${D.armorP?619:690}px;top:1474px;width:24px;height:24px">✕</div>`;
    o+=b(18,1528,174,1556,ar.pen,'s')+b(184,1528,260,1556,ar.weight,'s')+b(270,1528,344,1556,ar.speed,'s')+b(354,1528,413,1556,ar.size,'s')+b(423,1528,518,1556,ar.maxdex,'s')+b(528,1528,716,1556,ar.props,'s'); }
  // skills: each builder row goes on the sheet row with the same skill; anything without a printed row uses the two blank rows
  if(L) o+=b(1093,377,1118,400,D.maxR,'s')+b(1121,377,1149,400,D.maxX,'s');
  const used=new Set(), spare=[50,51];
  c.skills.forEach((s,i)=>{ const d=D.sk[i], meta=BD.sk[s.n]||{ab:'None'}; let row=SHEET_SKILLS.findIndex((n,j)=>n===s.n&&!used.has(j));
    if(row<0){ if(!(+s.r||n0(s.m))||!spare.length) return; row=spare.shift(); } used.add(row);
    const y=483+row*21, misc=n0(s.m)+d.pen+d.fb;
    if(!d.cls) o+=`<div class="pv b ck" style="left:735px;top:${y-15}px;width:13px;height:13px">✕</div>`;
    if(row>=50) o+=t(750,y,150,s.n+(s.sub?` (${s.sub})`:''),'s')+t(905,y,30,meta.ab==='None'?'—':meta.ab,'s');
    else if(s.sub) o+=t({'Craft':800,'Knowledge':838,'Perform':815,'Profession':827,'Read/Write Language':812,'Speak Language':815}[s.n]||815,y,s.n==='Profession'?58:66,s.sub,'xs');
    o+=t(948,y,42,d.untr?'—':sgn(d.tot),'c b2')+t(1008,y,38,meta.ab==='None'?'':sgn(d.am),'c')+t(1062,y,36,s.r||'','c')+t(1116,y,36,misc?sgn(misc):'','c'); });

  // ---------- page 2
  const lbs=v=>{ const m=String(v||'').replace(/,/g,'').match(/[\d.]+/); return m?parseFloat(m[0]):0; };
  const carried=Math.round((c.weapons.reduce((s,w)=>s+lbs(w.weight),0)+lbs(ar.weight)+c.gear.reduce((s,g)=>s+lbs(g.wt)*(n0(g.q)||1),0))*10)/10;
  const strE=c.abil.str.t===''||c.abil.str.t==null?D.ab.str.s:n0(c.abil.str.t), ml=maxLoad(strE,D.size);
  let p='';
  p+=t(32,86,470,c.campaign)+b(30,135,510,173,c.xp,'l');
  const rows=(list,n,y0,step,draw)=>{ list.slice(0,n*2).forEach((v,i)=>{ const col=i<n?0:1, r=i%n; p+=draw(v,col,y0+r*step); }); };
  rows(c.gear.filter(g=>g.item),27,286,21.37,(g,col,y)=>t(col?276:38,y,185,g.item+(n0(g.q)>1?` ×${n0(g.q)}`:''),'s')+t(col?456:214,y,42,g.wt,'s r'));
  if(ml) [[48,98,Math.floor(ml/3)],[103,153,Math.floor(ml*2/3)],[158,208,ml],[213,263,ml],[268,318,ml*2],[324,374,ml*5]].forEach(([x0,x1,v])=>p+=b(x0,876,x1,901,v,'s'));
  p+=b(390,876,492,901,carried?carried+' lb.':'','s');
  String(c.allegiances||'').split(/\n+/).filter(Boolean).slice(0,3).forEach((a,i)=>p+=t(38,[983,1005,1026][i],460,a,'s'));
  rows(c.techs.map(x=>techOf(x.id)||{romaji:x.id,category:''}),18,1133,21.4,(tq,col,y)=>t(col?275:37,y,66,tq.category,'xs')+t(col?345:107,y,158,tq.romaji,'s'));
  if(L) [['Chakra Control',38,88],['Fuinjutsu',95,143],['Genjutsu',150,198],['Ninjutsu',206,254],['',261,309],['Taijutsu',316,364]].forEach(([k,x0,x1])=>p+=b(x0,1535,x1,1562,k?sgn(D.learn[k]):c.nat.p?sgn(natLearn(L)):'','s'));
  const feats=[...c.feats,...bonusFeats(c).map(([f,w])=>`${f} (${w})`)];
  feats.slice(0,23).forEach((f,i)=>p+=t(584,140+i*21.4,255,f,'s'));
  const rc=raceOf(c), natL=[c.nat.p?`${c.nat.p} affinity`:'',...(c.nat.s||[])].filter(Boolean);
  const spec=[...(rc?(rc.x||[]).filter(([k])=>!/^(Size|Speed|Ability|Skill|Level Adjustment|Bonus Feats?|Feats?|Elemental Affinity)/i.test(k)).map(([k])=>k):[]),
    ...(natL.length?[`Chakra natures: ${natL.join(', ')}`]:[]),...String(c.special||'').split(/\n+/).map(s=>s.trim()).filter(Boolean)];
  spec.slice(0,23).forEach((s,i)=>p+=t(853,140+i*21.4,268,s,'s'));
  const tal=[...c.tal.filter(x=>c.classes.some(k=>k.c===x.c)).map(x=>x.n+(x.x?` (${x.x})`:''))];
  for(const k of c.classes){ const cl=BD.cls[k.c]; if(cl&&cl.ab) for(const [l,n] of cl.ab) if(l<=n0(k.lv)) tal.push(`${n} (${cl.n} ${l})`); }
  tal.push(...String(c.talents||'').split(/\n+/).map(s=>s.trim()).filter(Boolean));
  rows(tal,14,709,21.4,(x,col,y)=>t(col?853:584,y,col?268:255,x,'s'));
  rows(String(c.languages||'').split(/[\n,;]+/).map(s=>s.trim()).filter(Boolean),5,1110,21.3,(x,col,y)=>t(col?853:584,y,150,x,'s'));
  if(c.notes) p+=`<div class="pv notes" style="left:580px;top:1272px;width:540px;height:112px">${e(c.notes)}</div>`;
  if(L) [['Chakra Control',586,1456,652,1480],['Genjutsu',674,1456,740,1480],['Fuinjutsu',768,1456,834,1480],['Ninjutsu',586,1500,652,1524],['Taijutsu',768,1500,834,1524]].forEach(([k,x0,y0,x1,y1])=>p+=b(x0,y0,x1,y1,sgn(D.dc[k]),'s'));
  [[c.fail.mob,1446],[c.fail.conc,1486],[c.fail.seals,1525]].forEach(([v,y])=>p+=b(1050,y,1100,y+28,v,'s'));
  return page(1,o)+page(2,p);
}
window.addEventListener('beforeprint',()=>{ const el=document.getElementById('cprint'); if(el&&SH&&SH.c) try{ el.innerHTML=printSheet(SH.c); }catch(err){ console.error(err); el.innerHTML=''; } });
