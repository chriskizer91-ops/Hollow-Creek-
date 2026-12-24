def apply(r,S):
    r("Redline County · Hollow Creek · 4","Redline County · Hollow Creek · 5")
    # ================= the two switches =================
    r("dir:false,jump:true,film:1};","dir:false,jump:true,slow:true,film:1,c2:1};")
    r("o.jump=s.jump!==false;","o.jump=s.jump!==false;o.slow=s.slow!==false;if(!s.c2&&!o.on.includes(16))o.on.push(16);")
    r("[['sDir','dir'],['sJump','jump']]","[['sDir','dir'],['sJump','jump'],['sSlow','slow']]",2)
    r("""<div class="row2" style="margin-top:10px"><div><h2 class="sub">Director</h2><div class="seg" id="sDir" role="group" aria-label="Director"></div></div><div><h2 class="sub">Jump cam</h2><div class="seg" id="sJump" role="group" aria-label="Jump cam"></div></div></div>""",
      """<div style="margin-top:10px"><h2 class="sub">Director</h2><div class="seg" id="sDir" role="group" aria-label="Director"></div></div>""")
    r(""" <b>Jump cam</b> cuts to a camera off to the side whenever the car takes off, and back once it lands.</p>""","</p>")
    r("""      <section id="sCams"><details><summary>Cameras</summary>""","""      <section id="sJumps"><h2>When you jump</h2><div class="row2"><div><h2 class="sub">Slow motion</h2><div class="seg" id="sSlow" role="group" aria-label="Slow motion on jumps"></div></div><div><h2 class="sub">Switch to jump camera</h2><div class="seg" id="sJump" role="group" aria-label="Jump camera"></div></div></div></section>
      <section id="sCams"><details><summary>Cameras</summary>""")
    r("HC_FILMC=new Set([3,8,9,10,12,13,14,15]);","HC_FILMC=new Set([3,8,9,10,12,13,14,15,16]);")
    r("if((film||jc)&&S.air>.10&&t.speed>7)S.hold=.55;","if(CAMSET.slow===false)S.hold=0;else if((film||jc)&&S.air>.10&&t.speed>7||S.air>.20&&t.speed>8&&t.p[1]-(t.c.hcg||.7)-RANCH.W.heightAt(t.p[0],t.p[2])>.5)S.hold=.55;")
    # ================= Cinema 2 =================
    r("'Tracking car','Roadside','Film'];","'Tracking car','Roadside','Film','Cinema 2'];")
    r("const CAM_ORDER=[0,15,1,","const CAM_ORDER=[0,15,16,1,")
    r("const CAM_DEF={on:[0,15,2,","const CAM_DEF={on:[0,15,16,2,")
    r("t:{0:10,15:30,","t:{0:10,15:30,16:30,")
    r("if(s.cam>=0&&s.cam<16)","if(s.cam>=0&&s.cam<17)")
    r("if(CAMSET.jump&&!JUMP.cool&&","if(CAMSET.jump&&CAMS[APP.cam]!=='Cinema 2'&&!JUMP.cool&&")
    r("  if(mode==='Cockpit'){CAM.yaw=null;CAM.off=null;CAM.fq=null;return cockStep(t,dt,cut);}","  if(mode==='Cinema 2'){CAM.yaw=null;CAM.off=null;CAM.fq=null;return c2Step(t,dt,cut);}\n  if(mode==='Cockpit'){CAM.yaw=null;CAM.off=null;CAM.fq=null;return cockStep(t,dt,cut);}")
    r("else if(mode==='Roadside'&&RSIDE.ok){const q=cineSound(t,right,RSIDE.p);","else if(mode==='Cinema 2'&&C2.fixed&&!paused){const q=cineSound(t,right,C2.eye);geo=q.geo;lis=2;dop=q.dop;}else if(mode==='Roadside'&&RSIDE.ok){const q=cineSound(t,right,RSIDE.p);")
    r("if(m==='Heli')return FHEL.near;\n","if(m==='Heli')return FHEL.near;if(m==='Cinema 2')return C2.near;\n")
    r("film=HCSLO.cls||typeof JUMP!=='undefined'&&JUMP.on||!t;","film=HCSLO.cls&&!(C2.lane&&CAMS[APP.cam]==='Cinema 2')||typeof JUMP!=='undefined'&&JUMP.on||!t;")
    r("/* ---------- Drone follow ---------- */","""/* =====================================================================================
   HOLLOW CREEK 5: CINEMA 2. A camera crew that reads the ground. A few times a second it looks two or three seconds down
   the way the SUV is going: a crest it will fly off, or water it will hit, gets a camera set there before it arrives.
   Between those, moving shots: each one starts somewhere and travels to somewhere (a crane, a push in, an arc, a long lens
   with the low sun behind the truck). The grammar is a film editor's:
   - room ahead of the truck, not behind it; close, middle and wide shots take turns
   - the camera keeps to one side of the truck's line until a shot from dead ahead, behind or above lets it cross
   - nothing cuts while the truck is off the ground
   ===================================================================================== */
const C2={shot:null,t:0,dur:5,side:1,eye:[0,0,0],off:[0,0,0],ov:[0,0,0],fov:.8,fixed:false,near:.3,lane:false,blk:0,chk:0,look:0,cool:0,last:[],size:'',yaw:null,yawV:0,by:null,byV:0,ey:null,eyV:0,P:null,T:0,land:0,flew:false,n:0,log:[]};
/* th: round from the nose (0) to the tail (pi); r: how far; h: how high over the ground; f: how much of the picture's width
   the truck fills; each from the shot's start to its end */
const C2_S={
  lead:{d:[3.6,5.5],v:5,z:'m',x:1,th:[.30,.62],r:[11,6.6],h:[.55,.9],f:[.34,.52],sh:1},
  tail:{d:[3,4.6],v:6,z:'m',x:1,th:[2.86,2.62],r:[7.4,5.6],h:[.75,1.05],f:[.40,.50],sh:1.2,lane:1},
  wheel:{d:[2.4,3.6],v:5,z:'c',th:[2.12,1.86],r:[4.2,3.6],h:[.78,.70],f:[1.25,1.15],sh:1.2,lane:1,w:1},
  crane:{d:[6,8],v:4,z:'w',x:1,th:[2.55,1.75],r:[7.5,25],h:[1,8.5],f:[.46,.19],sh:.3},
  drop:{d:[5,6.5],v:5,z:'m',x:1,th:[1.0,.55],r:[24,8.5],h:[8,.9],f:[.18,.44],sh:.3},
  arc:{d:[3.4,5.2],v:3,z:'m',th:[1.75,.45],r:[8.5,7],h:[.6,1],f:[.42,.50],sh:.9},
  water:{d:[3.4,5],v:4,z:'m',th:[1.28,.72],r:[9.5,7],h:[.38,.5],f:[.42,.52],sh:.8},
  sun:{d:[4,6],v:4,z:'w',r:[40,33],h:[.9,1.5],f:[.24,.32],sh:.45,sun:1},
  under:{d:[1.4,3],v:6,z:'m',th:[.95,1.2],r:[9.5,8.5],h:[.35,.35],f:[.34,.40],sh:.6},
  top:{d:[4,6],v:4,z:'w',x:1,top:1,r:[4,8],h:[13,18],f:[.27,.21],sh:.25},
  push:{d:[6,9],v:0,z:'m',th:[1.0,.55],r:[10,5.8],h:[.7,1],f:[.36,.55],sh:.25},
  walk:{d:[6,9],v:0,z:'m',th:[.5,2.2],r:[7.5,8.5],h:[1.1,1.5],f:[.46,.40],sh:.25},
  whip:{d:[2.4,4.5],v:9,z:'c',fix:1,f:[.55,.55],sh:.5},
  wide:{d:[5,7.5],v:5,z:'w',fix:1,f:[.115,.15],sh:.15},
  crest:{d:[2,7],v:8,z:'m',fix:1,f:[.36,.40],sh:.5,ev:1},
  splash:{d:[2,5],v:8,z:'m',fix:1,f:[.38,.44],sh:.5,ev:1}};
const C2_FOR={stop:{push:3,walk:2},slide:{arc:5,top:1,lead:1},wet:{water:5,lead:2,sun:3,drop:1,crane:1,top:1},mud:{wheel:3,arc:2,lead:3,tail:2,crane:1},
  fast:{lead:3,sun:4,whip:3,wheel:2,crane:2,drop:2,wide:2,tail:2,top:1},cruise:{crane:3,sun:3,wide:3,lead:2,drop:2,wheel:1,tail:1,arc:1}};
const c2E=k=>k*k*(3-2*k),c2Water=(x,z)=>{const w=mlWL(x,z);return w>-90?w+MLS.h0:-1e9;};
function c2Dir(t){const v=t.v;return t.speed>2.5&&v[0]*v[0]+v[2]*v[2]>1?norm2([v[0],0,v[2]]):norm2([t.M[0],0,t.M[6]]);}
/* what is coming: the ground (and the water on it) along the way it is going, for 3 seconds */
function c2Ahead(t){const v=Math.hypot(t.v[0],t.v[2]);if(v<8)return null;const W=RANCH.W,h=c2Dir(t),H=[],X=[],ds=v*.1,wr=clamp(t.w[1],-.6,.6);let a=Math.atan2(-h[2],h[0]),x=t.p[0],z=t.p[2];const wet0=c2Water(x,z)>W.heightAt(x,z)+.05;
  for(let i=0;i<31;i++){H.push(W.heightAt(x,z));X.push([x,z,a]);a+=wr*.1*Math.max(0,1-i/12);x+=Math.cos(a)*ds;z-=Math.sin(a)*ds;}
  for(let i=6;i<29;i++){const q=X[i],D=[Math.cos(q[2]),0,-Math.sin(q[2])];
    if(!wet0&&c2Water(q[0],q[1])>H[i]+.05)return {k:'splash',T:i*.1,p:[q[0],H[i],q[1]],h:D};
    const up=(H[i]-H[i-2])/(2*ds),bend=(H[i+2]-2*H[i]+H[i-2])/(4*ds*ds);if(up>.045&&bend*v*v<-9.2)return {k:'crest',T:i*.1,p:[q[0],H[i],q[1]],h:D};}
  return null;}
function c2Scene(t){const v=t.speed,w=t.wheels;if(v<2)return 'stop';if(v>6&&Math.abs(t.beta||0)>.32)return 'slide';if(w.some(q=>(q.hcIm>.02)||q.contact&&(q.mlWdE||0)>.05&&q.surf!=='mud'))return 'wet';if(w.some(q=>q.contact&&q.surf==='mud'))return 'mud';return v>15?'fast':'cruise';}
/* how far over the ground (or the water) a camera stands */
const c2Floor=(x,z)=>Math.max(RANCH.W.heightAt(x,z),c2Water(x,z));
/* set a shot up; false if the ground is in the way from both sides */
function c2Set(t,name,ev){const q=C2_S[name],v=t.speed,h=ev?ev.h:c2Dir(t),right=[-h[2],0,h[0]],car=[t.p[0],t.p[1]+.5,t.p[2]],sun=SKY.sun||ENV.sunDir||[-.8,.13,.3],low=sun[1]>.02&&sun[1]<.5;
  if(name==='sun'&&!low)return false;
  /* which side: the same one as before, unless the last shot was from ahead, behind or above; then the side with the light behind the truck */
  let s=C2.side;const lit=(right[0]*sun[0]+right[2]*sun[2])>0?-1:1;if(!C2.shot||C2_S[C2.shot].x||C2.shot==='wide')s=low&&Math.random()<.7?lit:Math.random()<.5?1:-1;
  let P=null;
  for(const sd of (name==='sun'?[lit]:[s,-s])){
    if(q.fix){let o,lat,hs=[.45,1.2,2.4,4.5];const B=ev?ev.p:car;
      if(name==='crest'){o=3+v*.30;lat=4.6+v*.07+Math.random()*2;}else if(name==='splash'){o=7+v*.38;lat=4.4+v*.10+Math.random()*1.6;}
      else if(name==='whip'){o=v*(1.5+Math.random()*.5);lat=2.9+v*.17+Math.random()*1.4;}else{o=v*(2.2+Math.random());lat=62+Math.random()*50;hs=[5,9,14,20];}
      if(innerWidth<innerHeight&&name!=='wide')lat*=1.45;
      const x=B[0]+h[0]*o+right[0]*lat*sd,z=B[2]+h[2]*o+right[2]*lat*sd,g=c2Floor(x,z),see=ev?[ev.p[0],ev.p[1]+1.6,ev.p[2]]:car;
      for(const y of hs){const e=[x,g+y,z];if(!cineBlocked(e,see)){P={e,h,v:name==='wide'?2.2:name==='splash'?v*.22:0,p0:ev?ev.p:null,T:ev?ev.T:0};break;}}
    }else if(q.sun){const L=Math.hypot(sun[0],sun[2])||1,a=Math.atan2(-sun[2],sun[0])+PI+(Math.random()<.5?1:-1)*(.12+Math.random()*.14),e=[t.p[0]+Math.cos(a)*q.r[0],0,t.p[2]-Math.sin(a)*q.r[0]];
      /* not along the truck's own line: a silhouette is a side view */
      if(L<.2||Math.abs((h[0]*sun[0]+h[2]*sun[2])/L)>.80)return false;e[1]=c2Floor(e[0],e[2])+1;if(!cineBlocked(e,car))P={a};}
    else if(q.top)P={};
    else{const a=c2Yaw(h)+sd*q.th[0]*-1,e=[t.p[0]+Math.cos(a)*q.r[0],0,t.p[2]-Math.sin(a)*q.r[0]];e[1]=Math.max(c2Floor(e[0],e[2])+.4,t.p[1]-.7+q.h[0]);if(!cineBlocked(e,car))P={};}
    if(P){C2.side=sd;break;}}
  if(!P)return false;
  C2.shot=name;C2.P=P;C2.t=0;C2.T=q.d[0]+(q.d[1]-q.d[0])*Math.random();C2.fixed=!!q.fix;C2.lane=!!q.lane;C2.size=q.z;C2.blk=0;C2.land=0;C2.flew=false;C2.fresh=true;C2.yaw=c2Yaw(h);C2.yawV=0;C2.by=null;C2.ey=null;
  C2.last.push(name);if(C2.last.length>3)C2.last.shift();C2.log.push(name);if(C2.log.length>60)C2.log.shift();C2.n++;viewCut();return true;}
const c2Yaw=h=>Math.atan2(-h[2],h[0]);
function c2Cut(t){const sc=c2Scene(t),F=C2_FOR[sc],L=[];for(const n in F){const q=C2_S[n];if(t.speed<q.v||C2.last.slice(-2).includes(n))continue;L.push([n,F[n]*(q.z===C2.size?.35:1)*(C2.last.includes(n)?.5:1)]);}
  while(L.length){let s=0;for(const q of L)s+=q[1];let r=Math.random()*s,i=0;for(;i<L.length-1;i++){r-=L[i][1];if(r<=0)break;}if(c2Set(t,L[i][0]))return;L.splice(i,1);}
  if(!c2Set(t,sc==='stop'?'push':'lead'))c2Set(t,'top');}
function c2Step(t,dt,cut){
  const v=t.speed,air=v>3&&t.M[4]>-.2&&t.airT<4&&!t.wheels.some(w=>w.contact||w.hcIm>.02),q0=C2_S[C2.shot];C2.t+=dt;C2.cool-=dt;C2.look-=dt;
  if(air){C2.land=0;if(C2.t>.05&&t.airT>.15)C2.flew=true;}else C2.land+=dt;
  if(!q0||cut)c2Cut(t);
  else{let go=false;const busy=air&&t.airT>.12||C2.flew&&C2.land<.85;
    if(q0.ev){const r=sub2(t.p,C2.P.e),al=r[0]*C2.P.h[0]+r[2]*C2.P.h[2];
      go=!(air&&t.airT>.12&&len(r)<90)&&(C2.flew&&C2.land>.8&&(al>4||C2.land>1.5)||al>Math.max(18,v*1.05)||C2.t>C2.P.T+4||al>0&&len(r)>90||len(r)>170||v<3&&C2.t>2);if(go)C2.cool=1.6;}
    else if(!busy){
      if(C2.t>C2.T)go=true;
      else if(C2.shot==='whip'){const r=sub2(t.p,C2.P.e),al=r[0]*C2.P.h[0]+r[2]*C2.P.h[2];if(al>Math.max(14,v*.8)||len(r)>150)go=true;}
      else if(C2.t>1.6&&v<1.2&&C2.shot!=='push'&&C2.shot!=='walk'&&C2.t>2.6)go=true;
      else if((C2.shot==='push'||C2.shot==='walk')&&v>4&&C2.t>1)go=true;}
    /* something worth being there for */
    if(!go&&!air&&!(C2.flew&&C2.land<.35)&&!q0.ev&&C2.look<=0&&C2.cool<=0&&C2.t>1.5){C2.look=.12;const ev=c2Ahead(t);if(ev&&ev.T>.55&&ev.T<2.4&&c2Set(t,ev.k,ev))go=null;}
    /* off the ground with nobody ready: from underneath, if this shot is no good for it */
    if(go===false&&air&&t.airT>.14&&t.airT<.3&&!q0.ev&&['wheel','top','tail','crane','whip'].includes(C2.shot)&&t.p[1]-(t.c.hcg||.7)-RANCH.W.heightAt(t.p[0],t.p[2])>.5){if(c2Set(t,'under'))go=null;}
    /* the ground has come between them */
    if(go===false){C2.chk-=dt;if(C2.chk<=0){C2.chk=.12;C2.blk=cineBlocked(C2.eye,[t.p[0],t.p[1]+.7,t.p[2]])?C2.blk+.12:0;}if(C2.blk>.4&&!(q0.ev&&C2.t<C2.P.T+.2)&&!air)go=true;}
    if(go)c2Cut(t);}
  const q=C2_S[C2.shot],fresh=C2.fresh;C2.fresh=false;const k=c2E(clamp(C2.t/Math.max(C2.T,.1),0,1)),mix=a=>a[0]+(a[1]-a[0])*k,h=c2Dir(t);
  let d=c2Yaw(h)-C2.yaw;while(d>PI)d-=TAU;while(d<-PI)d+=TAU;[C2.yaw,C2.yawV]=springTo(C2.yaw,C2.yawV,C2.yaw+d,C2.shot==='arc'?1.4:2.4,dt);
  const base=t.p[1]-(t.c.hcg||.7);if(C2.by===null){C2.by=base;C2.byV=0;}[C2.by,C2.byV]=springTo(C2.by,C2.byV,base,air?1.2:4,dt);
  let e,up=[0,1,0];const T=C2.n*7.3+C2.t;
  if(q.fix){const P=C2.P;P.e[0]+=P.h[0]*P.v*dt;P.e[2]+=P.h[2]*P.v*dt;/* coming straight at it: it steps aside */{const x=P.e[0]-t.p[0],z=P.e[2]-t.p[2],R=Math.hypot(x,z)||1,m=(innerWidth<innerHeight?5.5:4)+v*.05;if(R<m){const g=(m-R)*(1-Math.exp(-dt*14))/R;P.e[0]+=x*g;P.e[2]+=z*g;}}e=[P.e[0],Math.max(P.e[1],c2Floor(P.e[0],P.e[2])+.4),P.e[2]];}
  else{const rr=mix(q.r),hh=mix(q.h);let a;
    if(q.sun)a=C2.P.a;else if(q.top)a=C2.yaw+PI;else a=C2.yaw-C2.side*mix(q.th);
    const ox=q.w?t.M[0]*.9:0,oz=q.w?t.M[6]*.9:0;e=[t.p[0]+ox+Math.cos(a)*rr,0,t.p[2]+oz-Math.sin(a)*rr];const fl=c2Floor(e[0],e[2]);
    let y=C2.shot==='under'?fl+.35:Math.max(fl+(q.w?.32:.38),(q.sun?fl:C2.by)+hh);if(C2.ey===null){C2.ey=y;C2.eyV=0;}[C2.ey,C2.eyV]=springTo(C2.ey,C2.eyV,y,q.w?9:5,dt);e[1]=Math.max(C2.ey,fl+.28);
    /* the rig floats a little; it is not bolted to the truck */
    const fx=q.w?.03:.10+rr*.006;e[0]+=fx*Math.sin(T*.83);e[2]+=fx*Math.sin(T*.67+2);e[1]+=fx*.5*Math.sin(T*1.1+1);}
  C2.eye=e;
  /* the frame: the truck's size in it, and room ahead of it */
  const asp=innerWidth/Math.max(1,innerHeight),to=[t.p[0]-e[0],t.p[1]-e[1],t.p[2]-e[2]],dist=Math.max(1.5,len(to)),n=[t.M[0],t.M[3],t.M[6]],end=Math.abs((to[0]*n[0]+to[1]*n[1]+to[2]*n[2])/dist),L=2.3+2.7*Math.sqrt(Math.max(0,1-end*end));
  const fr=asp<1?Math.min(q.w?1.5:.86,mix(q.f)*1.65):mix(q.f),want=clamp(2*Math.atan(L/(2*fr*dist*Math.min(asp,1.9))),q.ev?.17:.05,q.w?1.05:asp<1?1.38:1.12);
  C2.fov=fresh?want:C2.fov+(want-C2.fov)*(1-Math.exp(-dt*(q.fix?6.5:2.5)));
  const vx=t.v[0],vz=t.v[2],cr=Math.abs(vx*to[2]-vz*to[0])/(dist*Math.max(v,1)),room=Math.min(6,Math.tan(C2.fov/2)*Math.min(asp,1.9)*dist*(asp<1?.16:.30))*cr*sst(2,9,v),hy=C2.shot==='wheel'?-.25:q.top?0:.25+Math.min(3.2,Math.tan(C2.fov/2)*dist*(q.z==='w'?.22:.08)),aim=[h[0]*room+(q.w?t.M[0]*.9:0),hy,h[2]*room+(q.w?t.M[6]*.9:0)];
  for(let i=0;i<3;i++){if(fresh){C2.off[i]=aim[i];C2.ov[i]=0;}else [C2.off[i],C2.ov[i]]=springTo(C2.off[i],C2.ov[i],aim[i],2.6,dt);}
  const at=[t.p[0]+C2.off[0],t.p[1]+C2.off[1],t.p[2]+C2.off[2]];let f=norm2(sub2(at,e));
  /* a person holding it: a slow wander, and a tremble that grows with speed */
  const am=q.sh*Math.min(C2.fov,.8)*(.0045+.0035*sst(8,30,v)),nx=am*(Math.sin(T*1.7)+.5*Math.sin(T*4.1+1)+.25*Math.sin(T*9.7)),ny=am*(Math.sin(T*1.3+2)+.5*Math.sin(T*3.7)+.3*Math.sin(T*11.3+1));
  const rt=V3.norm(V3.cross(f,[0,1,0]));f=norm2([f[0]+rt[0]*nx,f[1]+ny,f[2]+rt[2]*nx]);
  if(q.top){const c=Math.cos(C2.yaw),s=-Math.sin(C2.yaw);up=V3.norm([c,.25,s]);}else{const ro=clamp(-C2.yawV*.03,-.05,.05)*(q.fix?0:1)+am*.8*Math.sin(T*.9);up=V3.norm([rt[0]*ro,1,rt[2]*ro]);}
  C2.near=clamp(dist*.07,.10,12);
  return {eye:e.slice(),fwd:f,up,fov:C2.fov};}

/* ---------- Drone follow ---------- */""")
    r("get FOL(){return FOL;},","get FOL(){return FOL;},get C2(){return C2;},c2Set,c2Ahead,HCSLO,hcSlow,")
