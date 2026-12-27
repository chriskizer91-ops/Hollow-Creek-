"""Step 7. The water the wheels throw: curtains, tails, drops, haze and crowns, worked out by the graphics chip from where the truck has been (src/spray.js).
The game's own water drops and sheets are not painted any more; they still fly unseen, because their dice also turn the soil."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/src/'
def apply(r,S):
    r("const TRAIL=(()=>{",open(SRC+'spray.js',encoding='utf8').read().rstrip('\n')+"\nconst TRAIL=(()=>{")
    r("programs();TRAIL.init(FSV,TILE,full);","programs();TRAIL.init(FSV,TILE,full);SPRAY.init(TILE,full);")
    r("mlStepCar(dt,t);TRAIL.car(t);","mlStepCar(dt,t);TRAIL.car(t);SPRAY.car(t);")
    r("  if(g>.02)S.glowing=now;","  w.mlGlow=g;if(g>.02)S.glowing=now;")
    r("R.extra.push(CARHOOK,LAND,SHEET,FXP,GLASSHOOK);","R.extra.push(CARHOOK,LAND,SHEET,FXP,SPRAY,GLASSHOOK);")
    r("mlVista(R,Ps);G.fullscreen();S.mir=1;}","mlVista(R,Ps);G.fullscreen();S.mir=1;SPRAY.mirror(R,U2,cutM,w,h);}")
    r("function hcsAdd(x,y,z,vx,vy,vz,life,s,gr,al,kind,c,drag,g){","function hcsAdd(x,y,z,vx,vy,vz,life,s,gr,al,kind,c,drag,g){if(kind===5&&SPRAY.on)return;")
    r("if(p.kind==='mud'||p.life<=0)continue;const o=n*12,","if(p.kind==='mud'||p.life<=0||SPRAY.on&&(p.kind==='water'||p.kind==='sheet'||p.kind==='spray'&&i>=FX.length-MLWK.fx.length))continue;const o=n*12,")
    r("mud?6:5,mud||WC,.55,y-.05);}","mud&&!SPRAY.on?6:5,mud||WC,.55,y-.05);}")
    r("mud?6:4,c,mud?.35:1.35,cp[1]-.05);}}}","uw?5:mud?6:4,c,mud?.35:1.35,cp[1]-.05);}}}")
    r("mud?6:wet?5:4,wet&&!mud?WC:c,","uw?5:mud?6:wet?5:4,wet&&!mud?WC:c,")
    # uw: this tyre stands under clear or muddy water; whatever it throws is water, and the new spray paints it
    r("const w=t.wheels[i],cp=w.cp,wd=w.mlWdE||0;\n","const w=t.wheels[i],cp=w.cp,wd=w.mlWdE||0,uw=SPRAY.on&&(wd>.02||wy-cp[1]>.02);\n")
    r("S.lastC===HCS_COL.water?5:4,S.lastC,1.2,h[1]-6);","S.lastC===HCS_COL.water||SPRAY.on&&wl>-90?5:4,S.lastC,1.2,h[1]-6);")
    # nor do solid crumbs fly out of clear water
    r("const r0=Math.random(),sz=(.012+.05*r0*r0)*S.size,b=(.82+Math.random()*.32)","const r0=Math.random(),sz=(.012+.05*r0*r0)*S.size,seen=SPRAY.on&&(w.mlWdE||0)>.03&&!(W.clay+W.peat>.3)?0:1,b=(.82+Math.random()*.32)")
    r("s:kind==='water'?sz*1.4:sz*.66,s0:sz,","s:kind==='water'?sz*1.4:sz*.66*seen,s0:sz,")
    # the red pool of the tail lamps begins under the bumper, not at a line behind it
    r("type:1,dir:back,cosO:Math.cos(1.3)});}","type:1,dir:back,cosO:Math.cos(1.56)});}")
    # the speed test says what the spray costs
    r("const b=(await time(500)).ms;TRAIL.off.glow=false;O.ms['The Blue Mud']=a;O.blue=a-b;}","const b=(await time(500)).ms;TRAIL.off.glow=false;SPRAY.off=true;const c=(await time(500)).ms;SPRAY.off=false;O.ms['The Blue Mud']=a;O.blue=a-b;O.spray=a-c;}")
    r("f1(Math.max(0,O.blue))+' ms'))+","f1(Math.max(0,O.blue))+' ms')+row('The spray, at speed',f1(Math.max(0,O.spray))+' ms'))+")
    r("TRAIL.force=0;TRAIL.off.glow=false;SHEET.off.mirror=false;","TRAIL.force=0;TRAIL.off.glow=false;SPRAY.off=false;SHEET.off.mirror=false;")
    r("const ML_BUILD='Salt Pan · step 6';","const ML_BUILD='Salt Pan · step 7';")
