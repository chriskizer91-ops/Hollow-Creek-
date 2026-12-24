# HOLLOW CREEK 9: REPAIRS ONLY (Dec 23, 2026). From the whole-game review of 8. Nothing about the driving, the ground, the water or the look changes here.
def apply(r,S):
    r("Redline County · Hollow Creek · 8","Redline County · Hollow Creek · 9")

    # =============== 1. BAY, held upright: the end of the tap that opens the bay pressed DRIVE, under the same finger, and shut it again
    r("  const menuTap=()=>SHOW.full?","  /* (HOLLOW CREEK 9: held upright, the bay's DRIVE button lands under the finger that tapped BAY. The click a touch makes as it ends belongs to\n     that same touch, however late a busy phone delivers it, and is not a second tap: it is dropped, once, and the next touch starts clean) */\n  addEventListener('pointerdown',()=>{menuEat=false;},true);\n  addEventListener('click',e=>{if(menuEat&&e.isTrusted&&e.detail){menuEat=false;e.stopImmediatePropagation();e.preventDefault();}},true);\n  const menuTap=()=>SHOW.full?")
    r("e.preventDefault();menuUp=performance.now();menuTap();});","e.preventDefault();menuEat=true;menuTap();});")
    r("$('menuBtn').addEventListener('click',()=>{if(performance.now()-menuUp<600)return;menuTap();});","$('menuBtn').addEventListener('click',()=>menuTap());")
    r("closeMenu();let menuUp=0;\n","closeMenu();\n")
    r("  $('rrDone').addEventListener('click',()=>{hideResults();});\n","  $('rrDone').addEventListener('click',()=>{hideResults();});\n  let menuEat=false;\n")

    # =============== 2. YOUR TRUCK IS THE ONE YOU ARE IN. The title and the map kept one record of it, the garage another (one rig for both SUVs):
    # Sim, or a coat of paint, built the garage's one. Now the garage works on the SUV you are in, and each SUV keeps its own work
    r("/* (the builds: the Rock & Mud as the game made it at boot; his SUV as its garage preset) */\nfunction mlSuvIdx(k){\n",
"""/* HOLLOW CREEK 9: ONE RECORD OF EACH SUV. MLSV.rig[k]: what the garage has made of it, whole (null: as it came, with the tyre size and
   the tune picked on the title and the map). RIGS.suv, the garage's own, follows the SUV you are in (hcRigFollow, from spawnCar); what
   the garage changes is written down for that SUV (hcRigKeep, from spawnRig) */
const HCRIG_KIND=g=>g&&g.kit==='stock'?'stock':g&&g.kit==='crawler'?'crawler':null;
const hcRigSame=(a,b)=>SLOTS.every(([k])=>a[k]===b[k]);
const hcRigBase=k=>fixRig('suv',Object.assign(presetRig(k),MLSV.big[k]?ML_BIG[k]:{},mlTuneOf(k).rig||{}));
const HC_TUNE_KEYS=['engine','power','intake','exhaust','cam','tune','nos','trans','axle','transfer'];
function hcRigSave(k){try{localStorage.setItem('hollow:big:'+k,MLSV.big[k]?'1':'0');localStorage.setItem('hollow:tune:'+k,MLSV.tune[k]);if(MLSV.rig[k])localStorage.setItem('hollow:rig:'+k,JSON.stringify(MLSV.rig[k]));else localStorage.removeItem('hollow:rig:'+k);}catch(e){}}
function hcRigFollow(i){const b=BUILDS[i];if(b&&b.car==='suv'&&b.rig&&!CAREER.on)RIGS.suv=Object.assign({},b.rig);else if(b&&PRESET_PARTS[b.id]&&b.car==='suv'&&!CAREER.on)RIGS.suv=presetRig(b.id);}
/* what the garage made: its tyres and engine named as the title and the map name them, and the rest kept as it is */
function hcRigKeep(){const g=RIGS.suv,k=HCRIG_KIND(g);if(CAREER.on||APP.car!=='suv'||!k)return;const p=presetRig(k);
  MLSV.big[k]=g.tires===ML_BIG[k].tires;const q=ML_TUNE[k].find(t=>{const w=Object.assign({},p,t.rig||{});return HC_TUNE_KEYS.every(s=>w[s]===g[s]);});MLSV.tune[k]=q?q.id:'';
  MLSV.rig[k]=hcRigSame(g,hcRigBase(k))?null:Object.assign({},g);MLSV.pick=k;try{localStorage.setItem('hollow:suv',k);}catch(e){}hcRigSave(k);}
/* a tyre size or a tune picked on the title or the map, on an SUV the garage has worked on: laid over that work, not in place of it */
function hcRigOver(k,what){const g=MLSV.rig[k];if(!g)return;const p=presetRig(k),o=Object.assign({},g);
  if(what==='big'){const s=MLSV.big[k]?ML_BIG[k]:p;for(const q of Object.keys(ML_BIG[k]))o[q]=s[q];}
  else for(const q of HC_TUNE_KEYS)o[q]=((mlTuneOf(k).rig||{})[q])??p[q];
  fixRig('suv',o);MLSV.rig[k]=hcRigSame(o,hcRigBase(k))?null:o;hcRigSave(k);}
/* (the names shown for its tyres and its tune, when the garage has fitted others) */
const hcTyreName=k=>{const g=MLSV.rig[k];return g&&g.tires!==ML_BIG[k].tires&&g.tires!==presetRig(k).tires?'YOUR TYRES':ML_TYRE[k][MLSV.big[k]?1:0];};
const hcTuneName=k=>{const g=MLSV.rig[k],w=Object.assign(presetRig(k),mlTuneOf(k).rig||{});return g&&HC_TUNE_KEYS.some(s=>w[s]!==g[s])?'YOUR OWN':mlTuneOf(k).name;};
/* a build's button (Stock, Rock & Mud): the other SUV as you left it; the one you are in, back to how it came */
const hcPresets=car=>car==='suv'?['crawler','stock']:presetsOf(car);
function hcPickBuild(car,id,g){if(car!=='suv'||!GAME.car||GAME.car.rt||mlSuvKind(GAME.car)===id)return g;const b=BUILDS[mlSuvIdx(id)];return b&&b.rig?Object.assign({},b.rig):g;}
/* (the saves of the versions before this one: one rig for both. If the garage had worked on it, it is that SUV's) */
try{for(const k of ['crawler','stock']){const v=localStorage.getItem('hollow:rig:'+k);if(v){const g=cleanRig('suv',JSON.parse(v));if(HCRIG_KIND(g)===k)MLSV.rig[k]=g;}}
  if(!localStorage.getItem('hollow:rig9')){localStorage.setItem('hollow:rig9','1');const g=RIGS.suv,k=HCRIG_KIND(g);if(k&&!MLSV.rig[k]&&!hcRigSame(g,presetRig(k))&&!hcRigSame(g,hcRigBase(k))){MLSV.rig[k]=Object.assign({},g);hcRigSave(k);}}}catch(e){}
/* (the builds: the Rock & Mud as the game made it at boot; his SUV as its garage preset) */
function mlSuvIdx(k){
  if(MLSV.rig[k]){try{const i=rigBuild('suv',MLSV.rig[k]);if(i>=0)return i;}catch(e){console.warn('your build',e);}MLSV.rig[k]=null;}
""")
    r("bi:{crawler:-1,stock:-1},btn:null,","bi:{crawler:-1,stock:-1},btn:null,rig:{crawler:null,stock:null},")
    # (the Rock & Mud as it came is that build, whatever the garage had on the truck the game started with)
    r("MLSV.bi.crawler=c&&!c.rt&&(c.build.kit||c.build.id)==='crawler'?c.bi:BUILDS.findIndex(b=>b.id==='crawler');}return MLSV.bi.crawler;}",
      "MLSV.bi.crawler=c&&!c.rt&&(c.build.kit||c.build.id)==='crawler'&&(!c.build.rig||hcRigSame(c.build.rig,presetRig('crawler')))?c.bi:rigBuild('suv',presetRig('crawler'));}return MLSV.bi.crawler;}")
    r("  if(MLSV.bi.crawler<0){const c=GAME.car;if(c&&!c.rt&&(c.build.kit||c.build.id)==='crawler')MLSV.bi.crawler=c.bi;}\n","")
    r("  GAME.car=t;APP.bi=i;GAME.dirt=b.dirt;\n","  GAME.car=t;APP.bi=i;GAME.dirt=b.dirt;if(!t.rt)hcRigFollow(i);\n")
    r("function spawnRig(keepPlace=true){const t=GAME.car,","function spawnRig(keepPlace=true){hcRigKeep();const t=GAME.car,")
    r("    if(k===MLSV.pick){MLSV.big[k]=!MLSV.big[k];try{localStorage.setItem('hollow:big:'+k,MLSV.big[k]?'1':'0');}catch(_){}}\n","    if(k===MLSV.pick){MLSV.big[k]=!MLSV.big[k];hcRigOver(k,'big');try{localStorage.setItem('hollow:big:'+k,MLSV.big[k]?'1':'0');}catch(_){}}\n")
    r("x.textContent=NM[k]+' \\u00b7 '+ML_TYRE[k][MLSV.big[k]?1:0];","x.textContent=NM[k]+' \\u00b7 '+hcTyreName(k).toLowerCase();")
    r("  MLSV.big[k]=!MLSV.big[k];const i=mlSuvIdx(k);try{","  MLSV.big[k]=!MLSV.big[k];hcRigOver(k,'big');const i=mlSuvIdx(k);try{")
    r("  MLSV.tune[k]=id;const i=mlSuvIdx(k),q=","  MLSV.tune[k]=id;hcRigOver(k,'tune');const i=mlSuvIdx(k),q=")
    r("R.push(['size','TYRE SIZE: '+ML_TYRE[k][MLSV.big[k]?1:0].replace('s',' IN')]);R.push(['tune','TUNE: '+mlTuneOf(k).name+' ▸']);","R.push(['size','TYRE SIZE: '+hcTyreName(k).replace('s',' IN')]);R.push(['tune','TUNE: '+hcTuneName(k)+' ▸']);")
    r("' LB-FT. '+q.note,q===mlTuneOf(k)?'h':'']);","' LB-FT. '+q.note,q===mlTuneOf(k)&&hcTuneName(k)===q.name?'h':'']);")
    r("  for(const id of presetsOf(APP.car)){const b=BUILDS.find(","  for(const id of hcPresets(APP.car)){const b=BUILDS.find(")
    r("  for(const id of presetsOf(car)){const b=BUILDS.find(q=>q.id===id),el=","  for(const id of hcPresets(car)){const b=BUILDS.find(q=>q.id===id),el=")
    r("if(!buyRig(car,r))return;RIGS[car]=r;saveGame();spawnRig();syncMenu();}));pr.appendChild(el);}","if(!buyRig(car,r))return;RIGS[car]=hcPickBuild(car,id,r);saveGame();spawnRig();syncMenu();}));pr.appendChild(el);}")
    r("if(!buyRig(car,pr2))return;RIGS[car]=pr2;saveGame();","if(!buyRig(car,pr2))return;RIGS[car]=hcPickBuild(car,id,pr2);saveGame();")
    r("setInterval(()=>{const g=$('gPresets');if(g)for(const b of g.children)if(/sleeper|race/i.test(b.textContent)&&!b.dataset.hcx)b.dataset.hcx=1;},400);\n","")

    # =============== 3. THE MAP: this game's places, not the older game's
    r("  return [at('DOWNTOWN',58,95,-Math.PI/2,''),at('THE SALT FLATS',","  return [at('THE SALT FLATS',")
    r("'THE PASS: 3.3 MILES OF SWITCHBACKS UP TO THE LEAP'),\n    at('THE LEAP',L.x,L.z0+160,Math.PI/2,'THE LEAP: OFF THE END, AS FAST AS YOU DARE. HOW FAR YOU FLY IS KEPT'),","'THE PASS: SWITCHBACKS UP THE FACE OF THE GREAT DUNE'),")
    r("  return [...rcPlaces(),{name:'THE BOG',","""  if(!HCL.P)hcLapPath();const LP=HCL.P,ln=LP.length,l0=LP[ln-14],l1=LP[ln-11];
  return [{name:'CREEK LOOP LAP',lap:1,u:l0[0],v:l0[1],yaw:Math.atan2(-(l1[1]-l0[1]),l1[0]-l0[0]),exact:true,brief:'THE CREEK LOOP: OVER THE LINE JUST AHEAD AND THE CLOCK RUNS. BOTH FORDS, ALL THE WAY ROUND, BACK OVER IT'},
    {name:'JUMP THE DUNES',u:430,v:470,yaw:0,exact:true,brief:'THE JUMP DUNES: FULL GAS EAST AND PICK A CREST'},
    {name:'SKIM THE MIRROR',u:-272,v:-262,yaw:2.95,exact:true,brief:'THE MIRROR: A FEW INCHES OF WATER OVER FIRM SAND. HIT IT FAST AND IT SKIPS'},
    {name:'THE LAKE SHELF',u:250,v:-150,yaw:.42,exact:true,brief:'THE LAKE: HUB DEEP ALONG THIS SIDE. FAR OUT IT DROPS TO 11 FT'},
    {name:'RED GUMBO',u:-340,v:640,brief:'RED GUMBO: STICKY CLAY. KEEP IT MOVING'},
    {name:'CHOCOLATE SOUP',u:-560,v:610,brief:'CHOCOLATE SOUP: THIN AND WET, AND IT GOES EVERYWHERE'},
    {name:'THE BLACK BOG',u:40,v:-215,brief:'THE BLACK BOG: THE SOFTEST GROUND HERE. HAVE A PLAN FOR GETTING OUT'},
    ...rcPlaces(),{name:'THE BOG',""")
    r("'EASY: THE FIELD TRACK, EAST TO THE QUARRY. KEEP MOVING THROUGH THE PUDDLES'","'EASY: THE FIELD TRACK, EAST. KEEP MOVING THROUGH THE PUDDLES'")
    r("    {name:'HILL CLIMB',u:C.u,v:C.v+4.5,yaw:Math.PI/2,exact:true,quiet:true,brief:'THE HILL CLIMB: STOP AT THE LINE BY THE TWO TALL POSTS, THEN GO'},\n","")
    a="    /* (Mud Lab 19) the new ground: a timed lap of the Track; the River at the Shallows; the Lake from its beach */\n"
    i=S().index(a); e="yaw:-J.deg*Math.PI/180,exact:true,jump:1,brief:MLJ_BRIEF[J.name]||''};}),\n"; j=S().index(e,i)+len(e)
    r(S()[i:j],"")
    r("  if(E.name==='THE BOG'){const b=MLB.best[k];return b?'  '+b+' FT':'';}","  if(E.lap){const a=HCL.best[k],c=HCL.best[k+'R'],b=a&&c?Math.min(a,c):a||c;return b?'  '+fmtLap(b):'';}\n  if(E.name==='THE BOG'){const b=MLB.best[k];return b?'  '+b+' FT':'';}")
    r("  if(MLM.page==='do'){R.push(['back','◂ BACK','h']);","  if(MLM.page==='do'){R.push(['back','◂ BACK','h']);R.push(['found','PLACES FOUND: '+HCF.L.filter(q=>HCF.got[q[0]]).length+' OF '+HCF.L.length]);")
    r("if(k==='knote')return;","if(k==='knote'||k==='found')return;")
    # (the guide to the Lake: its west shore; the arrow led to the old lake, a mile and a half off. A JUMP to it still lands in its middle: his son's ask)
    r("const MLV_LAND={'THE LAKE':[846,1900,0]};","const MLV_LAND={'THE LAKE':[250,-150,.42]};")
    r("   - the Lake has its own landing: the beach, where the Lake Road comes to it (MLV_LAND);","   - the Lake has its own landing: its west shore, where the hub-deep shelf starts (MLV_LAND);")
    # (the old hill climb's posts, its start line and its box stood on bare sand out in the big dunes)
    r("function mlhcOn(t){const C=WG.mlClimb;if(!C)return false;","function mlhcOn(t){const C=null;if(!C)return false;")
    r("function mlhcTick(t,dt){const C=WG.mlClimb;if(!C||t.rt)return;","/* (HOLLOW CREEK 9: there is no hill climb on this map: its posts, its line and its clock are off) */\nfunction mlhcTick(t,dt){const C=null;if(!C||t.rt)return;")
    r("function mlhcDraw(eye){const C=WG.mlClimb;if(!C||","function mlhcDraw(eye){const C=null;if(!C||")
    # (old challenges, old job-givers: hidden in this game, so not on its map either)
    r("  {const inM=(a,b)=>a>x0+2&&a<x0+size-2&&b>y0+10&&b<y0+size-10,","  if(HC_OLDMARKS){const inM=(a,b)=>a>x0+2&&a<x0+size-2&&b>y0+10&&b<y0+size-10,")
    r("const RCMAP={img:null,","const HC_OLDMARKS=false;/* (HOLLOW CREEK 9: the older game's challenges and people are not in this one) */\nconst RCMAP={img:null,")
    r("[['DOWNTOWN',0,0,'#ffb55b'],['HIGH COUNTRY',-1250,-1150,'#fffae7','r'],","[['HOLLOW CREEK',0,0,'#ffb55b'],")
    r("['THE PASS',P.X[13],P.Z[13],'#fffae7'],['THE LEAP',L.x,L.z0,'#ffb55b','r'],","['THE PASS',P.X[13],P.Z[13],'#fffae7'],")
    r("[['DOWNTOWN',0,0,PAL.gold],['HIGH COUNTRY',-1250,-1150,PAL.ink,'r'],","[['HOLLOW CREEK',0,0,PAL.gold],")
    r("['THE PASS',P.X[13],P.Z[13],PAL.ink],['THE LEAP',L.x,L.z0,PAL.gold,'r'],","['THE PASS',P.X[13],P.Z[13],PAL.ink],")
    r("if(i)c.lineTo(a,b);else c.moveTo(a,b);}{const [a,b]=toM(L.x-A.x,L.z0-A.z);c.lineTo(a,b);}","if(i)c.lineTo(a,b);else c.moveTo(a,b);}")
    r("function mlPlace(u,v){const e=ML_E(u,v);if(e>752)return 'Outside';if(e>724)return 'The bank';\n","function mlPlace(u,v){const e=ML_E(u,v);if(e>ML_A.old)return 'Outside';\n  /* (HOLLOW CREEK 9: no bank round this map: its edge is the salt, the dunes or the fields) */\n  if(e>690){if(hcEdgeN(u,v)>.5)return 'The salt edge';if(hcDune(u,v)>.5)return v>690?'The big dunes':'The Jump Dunes';return u<-60&&v<450?'The Rolling Grass':'The fields';}\n")

    # =============== 4. SAVES. The T key's traction and hand-made engine tunes were written over each other (a laptop's keys)
    r("  if(DEV)try{const d=JSON.parse(store.get('rt-tune','{}'))||{};","  if(DEV)try{let d=JSON.parse(store.get('rt-grip','null'));if(!d){d=JSON.parse(store.get('rt-tune','{}'))||{};if(d.all===undefined)d={};}")
    r("const devSave=()=>store.set('rt-tune',JSON.stringify(DEV_T));","/* (HOLLOW CREEK 9: in its own slot: it shared 'rt-tune' with the engines' tunes, and each wiped the other) */\nconst devSave=()=>store.set('rt-grip',JSON.stringify(DEV_T));")
    r("const TUNE=(()=>{try{const T=JSON.parse(store.get('rt-tune','{}'))||{};\n  for(const k in T){const o=T[k];if(!o||typeof o!=='object'){","const TUNE=(()=>{try{const T=JSON.parse(store.get('rt-tune','{}'))||{};\n  for(const k in T){const o=T[k];if(!o||typeof o!=='object'||!k.includes('|')){")
    # ... and said out loud, once, when the browser is keeping nothing
    r("function mlSuvStart(){","""/* (HOLLOW CREEK 9: once a start, a few seconds in: is anything being kept? And the upright phone's hint goes after ten seconds' driving) */
function hcFirstMinute(){let ok=false;try{const k='hollow:try',v=String(Date.now());localStorage.setItem(k,v);ok=localStorage.getItem(k)===v;localStorage.removeItem(k);}catch(e){}
  HCFM.ok=ok;if(!ok)setTimeout(()=>say('THIS BROWSER IS NOT SAVING: YOUR TIMES AND BUILDS GO WHEN YOU CLOSE THE GAME',7,PAL.amber),6000);
  setTimeout(()=>{const e=document.getElementById('rot');if(e)e.style.display='none';},10000);}
const HCFM={ok:null};
function mlSuvStart(){if(HCFM.ok===null)hcFirstMinute();""")

    # =============== 5. WORDS
    r("const ML_DAY={name:'Afternoon',","const ML_DAY={name:'Morning',")
    r("const name='Mud-Lab-'+APP.tod","const name='Hollow-Creek-'+APP.tod")
    r("none of the added plants, rocks, close-up leaves or street furniture is drawn","none of the added plants, rocks or close-up leaves is drawn"); r("The repainted ground and walls stay.","The ground stays as it is.")
    r("Solid things (street furniture, boulders) stay as they are.","Boulders stay as they are.")
    r("ABS, the automatic gearbox and, on the cars that have it, the factory traction control that brakes a spinning wheel so the others pull. It slides on loose dirt, spins its tyres, and rolls if you ask it to.","ABS, the automatic gearbox and, on the Stock SUV, the factory traction control that brakes a spinning wheel so the others pull. It slides on loose dirt and spins its tyres. A light hand eases it back when it leans too far, so it takes a real mistake to roll it.")
    r("at most 1.25 device pixels per CSS pixel, and a render scale of at most 0.75 that TAA rebuilds to full. Looks almost the same as Ultra.","and a sharpness that follows how fast your phone is running.")
    r("section:has(>#gCars),","section:has(>#gCars),section:has(>#sClear),#menu .row2>div:has(>#sAmb),")

    # =============== 6. COMMENTS THAT SAID SOMETHING THE CODE NO LONGER DOES (each checked)
    r("/* HOLLOW CREEK 6: past about 6 degrees of lean against the ground under it, it is eased back; beyond about 55 it is on its own.","/* HOLLOW CREEK 6 (added by Claude, not asked for by name: he asked for the little rocks to stop flipping the car): past about 9 degrees\n         of lean against the ground under it (6 without version 7's wheels, as on Sim), it is eased back; beyond about 55 it is on its own.")
    r("/* the driving levels. Realistic: ABS and the automatic, nothing else. Middle:","/* the driving levels. Realistic: ABS, the automatic, and the light hand on its lean (Vehicle.step, HOLLOW CREEK 6), which every level\n   has. Middle:")
    r("   as it is. Everything here only acts when a car is on the Sim level (Vehicle.sim); on the other three\n   levels the physics is exactly as before (tools/physcheck.js).","   as it is. Everything here only acts when a car is on the Sim level (Vehicle.sim). HOLLOW CREEK 7's truck (hc7Of, hc7Wheel: wheels\n   with weight, air-filled tyres) acts on the OTHER three levels and not here: Sim still has the truck of version 6.")
    r("/* T while driving: Traction through 75, 100, 125 and 150% */","/* T while driving: Traction through 100, 150 and 200% (DEV_STEPS; 200 is where it starts: how the owner plays) */")
    r("   DIGITAL ENGINE, UNCHANGED. Everything between the two BEGIN/END markers is copied byte for\n   byte from Digital Engine (engine-dsp.js and engine-sim.js as the lab ships them). Do not edit\n   it here: tools/check_de.py proves it still matches.","   DIGITAL ENGINE. Everything between the two BEGIN/END markers is from Digital Engine\n   (engine-dsp.js and engine-sim.js as the lab ships them), with one change since: thin air (Redline County 3, __rcAirK).\n   Do not edit it here.")
    r("/* every start is on the light tier for the device (the owner's call: a tier too heavy for it can't leave the game stuck\n   loading, start after start): Mobile on a touch screen (a phone: Low is the heavier tier there), Low on a laptop or a\n   desktop.","/* every start is on one tier for the device: Mobile on a touch screen (a phone: Low is the heavier tier there), High on a\n   laptop or a desktop (Hollow Creek; before it, Low: the owner's call in November, so a tier too heavy can't leave it stuck).")
    r("   driving screen: no N2O, O/D OFF, REAR or HORN buttons (his rule: every button has to earn its place).","   driving screen: no O/D OFF, REAR or HORN buttons (his rule: every button has to earn its place). (N2O was off it too; it is there\n   now, on the SUV that has it.)")
    r("(x>430&&x<830?'Highway 40: the River causeway':'Highway 40')","'Highway 40'") # (there is no River here)
    # the bay's top bar on an upright phone: its buttons fit across it (it had never been seen upright: see BAY, above)
    r("#bay .btop .bpow{margin-left:4px}","""#bay .btop .bpow{margin-left:4px}
@media (orientation:portrait){#bay .btop{right:8px;gap:4px;justify-content:space-between}#bay .btop .btn.sm{padding:0 9px;font-size:10px;letter-spacing:.06em;white-space:nowrap;flex:none}
  #bay .btop .seg{flex:0 0 auto;overflow:visible}#bay .btop .seg button{padding:0 8px;font-size:10px;letter-spacing:.06em}#bay .btop .bpow{margin:0;padding:0 9px;font-size:10px;letter-spacing:.06em;white-space:nowrap}#bay .btop .bpow i{display:none}}""")
    # the name on the browser's tab, and one last mention of a town
    r("<title>Mud Lab • High Country</title>","<title>Hollow Creek 9 · Redline County</title>")
    r("real leaves on trees close to you, street furniture in town.","real leaves on trees close to you.")
