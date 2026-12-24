import sys
s=open('Redline-County-6-The-Great-Dune-Look-8.html',encoding='utf8',newline='').read()
N=0
def r(a,b,n=1):
    global s,N
    c=s.count(a)
    if c!=n: print('MISMATCH',c,'!=',n,':',a[:150]); sys.exit(1)
    s=s.replace(a,b); N+=1
r("One Map 6 · The Great Dune · Look 8'","One Map 6 · The Great Dune · Look 9'")
# 1. sand gets the same traction setting as every other ground (it was left out of the list, so it stayed at 100% while the rest ran at 200%)
r("['water','Water','The creek crossings and the pond.']];","['water','Water','The creek crossings and the pond.'],\n  /* (Look 9: sand was missing here, so the 200% never reached it: .74 where dirt has 1.72) */\n  ['sand','Sand','The dunes and the desert.']];")
#    ...but the lab's own sand (the river's banks, the sand climb) keeps the grip it had in Living Water
r("if(!P.__mlg){const o=P._smu;P._smu=function(wh,s){return MLS.terra&&wh.mlOn&&wh.mlMuT!==undefined?wh.mlMuT:o.call(this,wh,s)*(wh.mlGrip===undefined?1:wh.mlGrip);};P.__mlg=1;}",
  "if(!P.__mlg){const o=P._smu;P._smu=function(wh,s){return MLS.terra&&wh.mlOn&&wh.mlMuT!==undefined?wh.mlMuT:o.call(this,wh,s)*(wh.mlGrip===undefined?1:wh.mlGrip)/(s==='sand'&&wh.mlOn&&this.world.grip&&this.world.grip.sand||1);};P.__mlg=1;}")
r("const SIM_PLOW={dirt:.5,","const SIM_PLOW={sand:.55,dirt:.5,")
r("const SIM_BODYMU={asphalt:.42,","const SIM_BODYMU={sand:.62,asphalt:.42,")
r("const LOOSE={dirt:1,","const LOOSE={sand:1,dirt:1,")
# 2. the soil keeps time with the car at any frame rate
r("  GAME.sdt=Math.min(8,Math.floor(GAME.acc/DT))*DT;","  const nMax=RACE.on?8:12;GAME.sdt=Math.min(nMax,Math.floor(GAME.acc/DT))*DT;let sl=0;")
r("  while(GAME.acc>=DT&&n<8){rcCushion(t,DT);t.step(DT,drive);if(RACE.on)raceSub(DT);else trafficSub(DT);GAME.acc-=DT;n++;GAME.time+=DT;}",
  "  /* (Look 9: up to twelve, so a phone at 20 to 30 frames a second is no longer in slow motion; and the soil under the\n     tyres is worked out every sixtieth of a second of driving, however few frames are drawn) */\n  while(GAME.acc>=DT&&n<nMax){rcCushion(t,DT);t.step(DT,drive);if(RACE.on)raceSub(DT);else trafficSub(DT);GAME.acc-=DT;n++;GAME.time+=DT;if(++sl===4&&GAME.acc>=DT&&n<nMax){sl=0;mlSlice(4*DT,t);}}")
r("  mlStep(dt,t);mlvTick();fxEmit(dt,t);","  if(n)mlStep(n*DT,t,sl*DT);mlvTick();fxEmit(dt,t);")
r("function mlStep(dt,t){\n  if(!WG.mlA||MLS.off)return;if(!MLS.ready)mlInit();if(!MLS.ready||!t)return;if(t.rt){MLP.on=false;return;}MLS.clock+=dt;\n  mlStepCar(dt,t);if(t===GAME.car)mlWakeStep(dt,t);mlWkDrops(dt);",
  "function mlStep(dt,t,last=dt){\n  if(!WG.mlA||MLS.off)return;if(!MLS.ready)mlInit();if(!MLS.ready||!t)return;if(t.rt){MLP.on=false;return;}\n  mlCars(last,t);if(t===GAME.car)mlWakeStep(dt,t);mlWkDrops(dt);")
a="  /* (Mud Lab 9) the other SUV, while it's on the physics (strapped, or beside you: src/ml-recover.js): the same soil\n     under its tyres; the readouts stay yours */\n"
i=s.index(a); j=s.index("\n",i+len(a)); blk=s[i+len(a):j]
assert blk.startswith("  {const o=mlrLive();if(o){") and s.count(a)==1
s=s[:i]+s[j+1:]
r("/* one vehicle's tyres and belly on the soil, for this frame */","/* (Look 9) the soil under the car, and under the other SUV, for one slice of driving: a sixtieth of a second or less */\nfunction mlCars(dt,t){MLS.clock+=dt;mlStepCar(dt,t);\n"+a+blk+"}\nfunction mlSlice(dt,t){if(WG.mlA&&!MLS.off&&MLS.ready&&t&&!t.rt)mlCars(dt,t);}\n/* one vehicle's tyres and belly on the soil, for this frame */")
# 3. the phone's buttons where Living Water had them: LOW, LOCK; N2O last
r("#touch .tside{gap:5px}","#touch .tside{gap:5px}\n#touch .tside #tNos{order:3}")
# 4. a first drive starts on the Trailhead's soil, as Living Water did (Downtown is still on the list)
r("localStorage.getItem('rc:start')||'town';}catch(e){return 'town';}","localStorage.getItem('rc:start')||'trail';}catch(e){return 'trail';}")
open('Redline-County-6-The-Great-Dune-Look-9.html','w',encoding='utf8',newline='').write(s)
t=s.replace("  /* the traffic (60_traffic) for the tools */",open('test8.html',encoding='utf8').read().split("window.__T=")[1].split("\n")[0].join(["  window.__T=","\n  /* the traffic (60_traffic) for the tools */"]),1)
open('test9.html','w',encoding='utf8',newline='').write(t)
print('ok',N,len(s),'__T' in t)
