"""HOLLOW CREEK 10, his asks of 23 Dec 2026: Sim gets the new truck physics; the rollover steadying gets an on/off switch;
the bush plane and the paved road up the Great Dune are not in this game."""
def apply(r,S):
    def cut(a,b,new=''):                       # everything from a up to (not including) b
        s=S(); assert s.count(a)==1,(s.count(a),a[:90]); i=s.index(a); j=s.index(b,i+1); r(s[i:j],new)
    r("Redline County · Hollow Creek · 9","Redline County · Hollow Creek · 10")
    r("<title>Hollow Creek 9 · Redline County</title>","<title>Hollow Creek 10 · Redline County</title>")

    # =============== 1. SIM: the truck of version 7 under it, with all of Sim's own world on top
    r("const HC=!this.sim&&typeof WG!=='undefined'&&WG.mlA&&!this.rt","const HC=typeof WG!=='undefined'&&WG.mlA&&!this.rt")
    r("function hc7Of(t){const c=t.c,big=c.R>.44,m=t.m;t.I[0]=m*(big?.47:.41);","function hc7Of(t){const c=t.c,big=c.R>.44,m=t.m;t.I[0]=m*(big?.47:.41)+(c.simRollI||0);")
    #   the shock absorbers: fd is Sim's fade (1: none)
    r("function hc7Wheel(wh,H,s,got,cg,dt,soft){","function hc7Wheel(wh,H,s,got,cg,dt,soft,fd=1){")
    r("let fs=wh.k*x+hc7Fd(xd,wh.cb,wh.cr);","let fs=wh.k*x+hc7Fd(xd,wh.cb,wh.cr)*fd;")
    r("ft=hc7Wheel(wh,HC,s,got,got?comp:-1,dt,this.mlAir?.55:1);","ft=hc7Wheel(wh,HC,s,got,got?comp:-1,dt,(this.mlAir?.55:1)*(S&&S.pr!==1?.25+.75*S.pr:1),S&&S.f.shocks?SIMDEV.damp*wh.shF:1);")
    r("        const sr=Math.max(0,wh.xd);wh.cv=","""        /* (Sim: a shock worked hard gets hot, and a hot one gives less; and the tyre's shoulder feels a rut's wall or a ledge beside it) */
        if(S){if(S.f.shocks){const xd=wh.xd||0;wh.shT+=dt*(Math.abs(hc7Fd(xd,wh.cb,wh.cr)*wh.shF*xd)/S.C.shC-(wh.shT-30)*(.006+.0004*this.speed));wh.shF=1-.45*sstep(110,190,wh.shT);}
          wh.lp=got?hit.lp:0;wh.lh=got?hit.lh:0;}
        const sr=Math.max(0,wh.xd);wh.cv=""")
    r("    if(S&&S.f.jack)for(let ax=0;ax<2;ax++){","    if(!HC&&S&&S.f.jack)for(let ax=0;ax<2;ax++){")
    r("      if(S&&S.f.jack){\n        /* Sim: the spring at the hub","      if(!HC&&S&&S.f.jack){\n        /* Sim: the spring at the hub")
    #   the tyres: the new ones, with Sim's pressure, rain, soft-tyre roll, bead and soil trip
    r("      if(S){\n        /* Sim: grip from the tyre's pressure and the rain","      if(S&&!HC){\n        /* Sim: grip from the tyre's pressure and the rain")
    r("        const L=HC7L[wh.surf]??.4,ty=wh.tyre,Q=HC7T,","        const L=HC7L[wh.surf]??.4,ty=S?wh.styre:wh.tyre,Q=HC7T,")
    r("ti.Fz=wh.Fz;ti.kap=kap;ti.tanA=wh.ta7;ti.mu=this._smu(wh,wh.surf)*wetMu*tg*km*(wh.front||!this.tune?1:this.tune.rear);tyreForce(Q,ti,TY);",
      """ti.Fz=wh.Fz;ti.kap=kap;ti.tanA=wh.ta7;
        if(S){const sf=wh.surf,pr=S.pr;wh.muG=this._smu(wh,sf)*simGrip(sf,wh.tread,pr,S.wet,this.speed,wh.psi);
          let mm=wh.muG*tg*km*(wh.front||!this.tune?1:this.tune.rear)*(wh.flat?.45:1);
          if(pr<.75&&SIM_HARD[sf]){const ru=sstep(.55,.9,Math.abs(wh.Fy)/Math.max(wh.Fz,1))*sstep(.75,.4,pr);mm*=1-.2*ru;
            if(!wh.flat&&pr<.56&&ru>.5&&this.speed>11){wh.bead+=dt*ru*(.6-pr)*5;if(wh.bead>1){wh.flat=1;this.ev.debead=1;}}}
          wh.muE=ti.mu=mm;
        }else ti.mu=this._smu(wh,wh.surf)*wetMu*tg*km*(wh.front||!this.tune?1:this.tune.rear);tyreForce(Q,ti,TY);""")
    r("wh.vd=.42*Math.tanh(wh.vd/.42)*wh.Fz;wh.Fy=TY.fy;wh.Kd=TY.dk*R/vn;\n        wh.FyB=","""if(S){wh.rr*=simRR(wh.surf,S.pr)*(wh.flat?4:1);wh.vd*=Math.pow(S.pr,.6)*(wh.surf==='mud'||wh.surf==='ruts'?1+.5*S.wet:1);}
        wh.vd=.42*Math.tanh(wh.vd/.42)*wh.Fz;wh.Fy=TY.fy;wh.Kd=TY.dk*R/vn;
        /* (Sim's soil trip: a tyre sliding sideways ploughs a berm that pushes back. Half as hard as on the old truck: these tyres already hold on in\n           loose ground as they slide, which was the other half) */
        if(S){wh.vt=vt;if(S.f.trip){const P=SIM_PLOW[wh.surf]||0,avt=Math.abs(vt);
          if(P>0||wh.dig>0){const e=P>0?sstep(SIMDEV.pv0,SIMDEV.pv0+4,avt)*sstep(SIMDEV.pa0,SIMDEV.pa0+.45,Math.abs(tanA)):0;wh.dig+=(e-wh.dig)*Math.min(1,dt*Math.max(avt,.3)/.45);
            wh.Fy-=(vt<0?-1:1)*P*.5*SIMDEV.plow*wh.dig*wh.Fz*sstep(.3,1.5,avt)*(1+.025*avt)*(wh.flat?1.5:1);}}}
        wh.FyB=""")
    r("HOLLOW CREEK 7's truck (hc7Of, hc7Wheel: wheels\n   with weight, air-filled tyres) acts on the OTHER three levels and not here: Sim still has the truck of version 6.",
      "HOLLOW CREEK 10: the truck underneath is\n   version 7's (hc7Of, hc7Wheel: wheels with weight, air-filled tyres), the same on all four levels, with everything below on top of it.")

    # =============== 2. THE STEADYING HAND: a switch (Settings, ROLLOVER HELP). On is as it was; off is no hand at all
    r("const SURF_MU={road:1,curb:.95,","/* HOLLOW CREEK 10: the light hand that eases the truck back when it leans too far (Vehicle.step), on or off: his ask. Kids has its own, stronger one */\nconst HCHAND={on:store.get('hand','1')!=='0'};\nconst SURF_MU={road:1,curb:.95,")
    r("    if(!(P&&P.upright)&&typeof WG!=='undefined'&&WG.mlA&&!this.rt){","    if(HCHAND.on&&!(P&&P.upright)&&typeof WG!=='undefined'&&WG.mlA&&!this.rt){")
    r("of lean against the ground under it (6 without version 7's wheels, as on Sim), it is eased back;","of lean against the ground under it (6 without version 7's wheels), it is eased back;")
    r("In the air only the rate it is rolling at is calmed */","In the air only the rate it is rolling at is calmed. HOLLOW CREEK 10: Settings can turn it off (HCHAND) */")
    r("""aria-label="Jump camera"></div></div></div></section>""","""aria-label="Jump camera"></div></div></div></section>
      <section><h2>Rollover help</h2><div class="seg" id="sHand" role="group" aria-label="Rollover help"></div><p class="hint" id="sHandHint"></p></section>""")
    r("function camSetSync(){\n","""function hcHandSync(){const h=$('sHand');if(!h)return;for(const el of h.children)el.setAttribute('aria-pressed',String(!!+el.dataset.v===HCHAND.on));
  $('sHandHint').textContent=HCHAND.on?'On: a light hand eases the truck back when it leans too far, and steadies it in the air. Kids always has its own, stronger one.':'Off: nothing holds it up. Turn hard enough, or land crooked, and it goes over.';}
function camSetSync(){hcHandSync();
""")
    r("  camSetSync();}\nfunction hcHandSync","""  {const h=$('sHand');if(h){h.innerHTML='';segButtons(h,[[1,'On'],[0,'Off']],v=>{HCHAND.on=!!+v;store.set('hand',HCHAND.on?'1':'0');hcHandSync();});}}
  camSetSync();}
function hcHandSync""")
    r("A light hand eases it back when it leans too far, so it takes a real mistake to roll it.'","A light hand eases it back when it leans too far; Settings can turn that off.'")

    # =============== 3. THE BUSH PLANE: its model (4.5 MB), its flying, its sound, its controls and its place on the map
    cut("window.RT2_DATA=","</script>")
    cut("/* =====================================================================================\n   THE REDTAIL (redtail-2,","/* =====================================================================================\n   MUD LAB: THE TRUCK.")
    a=S(); i=a.index("/* =====================================================================================\n   MUD LAB: THE HERON (Mud Lab 5)."); j=a.index("/* somewhere a truck can stand: no water over it"); 
    r(a[i:j],"""/* =====================================================================================
   THE MAP'S PLACES: tap a place's name, JUMP, and the truck is there. (HOLLOW CREEK 10: the Heron, the bush plane that
   lived in this file since Mud Lab 5, is not in this game: his ask, 23 Dec 2026. It is in the bigger ones.)
   ===================================================================================== */
const MLV={btn:null,can:'',sel:null,hits:[],jb:null};
const mlvYaw=t=>Math.atan2(-t.M[6],t.M[0]);
function mlvStand(o,pose){const y=RANCH.W.heightAt(pose.x,pose.z);o.place([pose.x,y+.05,pose.z],pose.yaw);for(const w of o.wheels){w.comp=.35*(w.travel||.12);w.ang=0;w.w=0;}}
""")
    r("/* (where the arrow leads for a name on the map: the Heron and the other SUV are where they are; a place is its landing) */","/* (where the arrow leads for a name on the map: the other SUV is where it is; a place is its landing) */")
    r("return p.kind==='heron'||p.kind==='suv'?","return p.kind==='suv'?")
    cut("/* beside the Heron: off its left wing","/* ---------- THE MAP: the strip and the Heron on it;","""function mlvTick(){
  const t=GAME.car;if(!t||GAME.state!=='drive'||!WG.mlStrip)return;mlSuvTick();if(APP.bigMap)mlSuvBtn();
  if(!APP.bigMap&&(MLV.sel||MLV.jb&&!MLV.jb.hidden)){MLV.sel=null;if(MLV.jb)MLV.jb.hidden=true;}
  /* (the map's own buttons only while it's open) */
  if(!APP.bigMap&&MLS.gripBtn&&!MLS.gripBtn.hidden)MLS.gripBtn.hidden=true;}
function mlvSwap(){return false;}
function mlvDraw(eye){return 0;}
function mlvUI(){}
/* (Enter on a keyboard (Mud Lab 6: E is the engine's gear-up key)) */
addEventListener('keydown',e=>{if(mlkIs('swap',e)&&!e.repeat&&GAME.state==='drive'&&!/INPUT|TEXTAREA/.test((document.activeElement||{}).tagName||''))mlvSwap();});

""")
    r("/* ---------- THE MAP: the strip and the Heron on it; tap a name","/* ---------- THE MAP: tap a name")
    r("  const t=GAME.car,P=t&&!t.rt?mlvParked():null;if(P&&P.rt)o.push({name:'THE HERON',u:P.p[0]-A.x,v:P.p[2]-A.z,kind:'heron'});\n","  const t=GAME.car;\n")
    r("  const S=WG.mlStrip,[a0,b0]=toM(S.u0,S.v),[a1]=toM(S.u1,S.v);if(mlMapHas(1,S.u0,S.v)&&mlMapHas(1,S.u1,S.v))hLine(a0,b0,a1,b0,pack(236,232,214,200));\n","")
    r("if(!mlMapHas(p.big||p.kind==='heron'||p.kind==='suv',p.u,p.v))","if(!mlMapHas(p.big||p.kind==='suv',p.u,p.v))")
    r("    if(p.kind==='heron'){hDisc(a,b,1.6,PAL.gold);otxt3('THE HERON',a+3,b+2,PAL.gold);}\n","")
    r("hy<=h.b+(h.p.kind==='heron'?9:3)","hy<=h.b+3")
    r("/* the truck to a place: the nearest dry, open spot to it, facing it; beside the Heron for the Heron */","/* the truck to a place: the nearest dry, open spot to it, facing it */")
    r("  if(p.kind==='heron'){const P=mlvParked();spot=mlvBeside(P.p[0],P.p[2],mlvYaw(P));}\n  else if(p.kind==='suv')","  if(p.kind==='suv')")
    r("    if(p.kind==='strip'){spot=mlvSpot(A.x+WG.mlStrip.u0+22,A.z+WG.mlStrip.v-34);spot.yaw=-Math.PI/2;}\n","")
    cut("  if(t&&t.rt){const h=t.p[1]-RANCH.W.heightAt(t.p[0],t.p[2]),sp=Math.hypot(t.v[0],t.v[1],t.v[2]);\n    /* (landed:","  MLV.quiet=APP.t+4;placeCar(spot.x,")
    r("placeCar(spot.x,spot.z,spot.yaw);MLV.truck=null;MLV.sel=null;","placeCar(spot.x,spot.z,spot.yaw);MLV.sel=null;")
    r("window.__mlv={MLV,mlvSwap,mlvJump,mlvTick,mlvSpot,mlvPlaces,mlvHome,mlvTapName,mlvArrive,mlvGuideTo,mlvSpotFar,RTF,RT};","window.__mlv={MLV,mlvSwap,mlvJump,mlvTick,mlvSpot,mlvPlaces,mlvTapName,mlvArrive,mlvGuideTo,mlvSpotFar};")
    r("  if(typeof mlFogK==='function')E.fogDen*=mlFogK();\n","")
    r("if(kind!=='hl'&&mlvShadow())one(mlvParked(),true);","")
    r("for(const p2 of [MLV.parked,MLR.off?null:MLR.other]){","for(const p2 of [MLR.off?null:MLR.other]){")
    r("/* (a parked vehicle outside the picture isn't drawn: the Heron on its strip behind you was 60,000 triangles a frame;","/* (a parked vehicle outside the picture isn't drawn;")
    cut("/* ---------- (Mud Lab 11) the Heron from far off:","const MLR_VD=mlvDraw;")
    r("mlvDraw=function(eye){MLF.on=false;if(MLR.off)return MLR_VD(eye);let n=0;const P=mlvParked(),o=MLR.other;\n  if(P&&mlrSeen(P.p,P.rt?10:5)){const far=mlfFar(P,eye[0],eye[2]);MLF.on=far;n=MLR_VD(eye);MLF.on=false;if(far&&n>MLF.full-MLF.far)n-=MLF.full-MLF.far;}\n",
      "mlvDraw=function(eye){if(MLR.off)return MLR_VD(eye);let n=0;const o=MLR.other;\n")
    r("const mlrShadow=()=>{MLF.on=false;const o=MLR.other","const mlrShadow=()=>{const o=MLR.other")
    r("window.__mlr={reset:()=>resetCar(),MLR,MLF,","window.__mlr={reset:()=>resetCar(),MLR,")
    r("/* (Enter: into the Heron when you can; otherwise, in a rescue, into the other SUV) */","/* (Enter: in a rescue, into the other SUV) */")
    r("function rcCanStart(){const t=GAME.car;if(t&&t.rt){say('LAND THE HERON AND GET IN A CAR FIRST',2.8,PAL.amber);return false;}","function rcCanStart(){const t=GAME.car;")
    r("const carLabel=()=>GAME.car&&GAME.car.rt?'Heron':mlIsStock","const carLabel=()=>mlIsStock")
    r("model=t.rt?'Heron':ML_PLAY(t)","model=ML_PLAY(t)")

    # =============== 4. THE PAVED ROAD up the Great Dune: the dune is all sand, its own shape where the road was cut
    cut("/* THE PASS. Laid from the top down:","/* the mountain at (x, z): M.h its height","""/* (THE PASS, a paved road in switchbacks up this side, was here. HOLLOW CREEK 10: gone, and the dune is its own shape again: his ask,
   23 Dec 2026. The way up is the sand.) */
function rcPassInit(){const L=RC_LEAP;if(!L.H)L.H=rcSmax(rcRange(L.x,L.z1),rcSummit(L.x,L.z1),40);}
""")
    r("   THE PASS: a road from the foot of the mountain up to the back of the Leap's runway, in switchbacks (below).\n","")
    r("if(z>RC_ZF)hn=rcPass(x,z,hn,M);mt=M.mt;","mt=M.mt;")
    r("return {zf:RC_ZF,sum:RC_SUM,leap:RC_LEAP,pass:RCPASS};}","return {zf:RC_ZF,sum:RC_SUM,leap:RC_LEAP};}")
    r("lp||rd<5.5?SF.asphalt:rd<7?SF.gravel:mt>.5?SF.dirt:SF.sand;","mt>.5?SF.dirt:SF.sand;")
    r("  /* (the colour's second channel, the engine's old rock weight that nothing reads: how near the Pass's middle is,\n     negative: -1 at it, 0 from 40 m) */\n  o.grass=0;o.rock=rd<40?-(1-rd/40):0;","  o.grass=0;o.rock=0;")
    r("    if(rs<260)return 'The Summit';if(Math.abs(x-L.x)<L.hw+30&&z>L.z0-20&&z<L.z1+40)return 'The Leap';if(WG.rcOuter(x,z,{}).rock<-.8)return 'The Pass';","    if(rs<260)return 'The Summit';")
    r("  if(Math.abs(z)<15&&Math.abs(x)<WG.ROAD_END)return e<A.m?'Highway 40':Math.abs(x)<WG.RC_HX?'Highway 40, on the salt':'The salt road';\n","")   # (no highway here either)
    r("function rcPlaces(){const A=WG.mlA,X=WG.rcX(),P=X.pass,S=X.sum,L=X.leap,at=","function rcPlaces(){const A=WG.mlA,X=WG.rcX(),S=X.sum,at=")
    r("    at('THE PASS',P.X[13],P.Z[13],Math.atan2(-(P.Z[14]-P.Z[13]),P.X[14]-P.X[13]),'THE PASS: SWITCHBACKS UP THE FACE OF THE GREAT DUNE'),\n","    at('THE CLIMB',HC_FOOT[0],X.zf-60,Math.atan2(-(S.z-X.zf+60),S.x-HC_FOOT[0]),'THE CLIMB: 10,000 FT OF SAND STRAIGHT AHEAD. THE CLOCK STARTS AS YOU DRIVE ONTO IT'),\n")
    r("function rcPlaces(){","const HC_FOOT=[2350];/* (where the climb is lined up from: x, on the sand short of the dune's foot) */\nfunction rcPlaces(){")
    r("function rcMapMarks(toM){const A=WG.mlA,X=WG.rcX(),P=X.pass,S=X.sum,L=X.leap,road=pack(44,44,50,255);","function rcMapMarks(toM){const A=WG.mlA,X=WG.rcX(),S=X.sum;")
    cut("  for(let i=0;i<P.n;i+=3){const [a,b]=toM(P.X[i]-A.x","  for(const [name,x,z,col,al] of [['HOLLOW CREEK',0,0,PAL.gold]")
    r("      ['THE PASS',P.X[13],P.Z[13],PAL.ink],['THE SUMMIT","      ['THE SUMMIT")
    r("function rcChartMarks(c,toM,sc){const A=WG.mlA,X=WG.rcX(),P=X.pass,S=X.sum,L=X.leap,fs=5.4*sc;\n","function rcChartMarks(c,toM,sc){const A=WG.mlA,X=WG.rcX(),S=X.sum,fs=5.4*sc;c.lineJoin='round';c.lineCap='round';\n")
    cut("  c.beginPath();for(let i=0;i<P.n;i+=2){","  c.font='700 '+fs+'px \"Saira Condensed\"")
    r("      ['THE PASS',P.X[13],P.Z[13],'#fffae7'],['THE SUMMIT","      ['THE SUMMIT")
    r("/* the county view's own marks: the Pass as a dotted line, the Leap's runway, eight names (the high country's own","/* the county view's own marks: its names (the high country's own")
    r("country's, with a line every mile, the Pass drawn as its own line and the eight names) */","country's, with a line every mile and the names) */")

    # =============== 5. OTHER PEOPLE'S WORK, its licences kept inside the file itself (it goes round on its own)
    import os
    L='\n\n'.join('########## '+f+'\n'+open('../licences/'+f,encoding='utf8').read().strip() for f in sorted(os.listdir('../licences'))); assert '</' not in L
    r("\n</body></html>","\n<script type=\"text/plain\" id=\"licences\">\nTHE LICENCES OF OTHER PEOPLE'S WORK IN THIS FILE: three fonts, and meshoptimizer's decoder.\nThe ACES colour curve is Stephen Hill's fit; the way cracks are drawn is Inigo Quilez's.\n\n"+L+"\n</script>\n</body></html>")
