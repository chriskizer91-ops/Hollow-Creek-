/* THE EAR: laid into an open set by notes.js. It writes down everything a sound can be made from, while a saved drive is played back:
     EAR.truck()        the truck, 240 times a second (every step of the driving), and what the wheels throw, 60 times a second
     EAR.camera(fps)    where the lens is and which way it looks, at every picture of every shot
   It only looks. Vehicle.prototype.step is wrapped while it listens and put back afterwards */
window.EAR=(()=>{const S={};
/* one row for each step. The names stand in S.cols; w0_ to w3_ are the wheels: front left, front right, rear left, rear right */
const G=['x','y','z','vx','vy','vz','wx','wy','wz','m0','m1','m2','m3','m4','m5','m6','m7','m8','speed','steer','thrIn','brkIn','hb','st','rpm','rpmOut','load','thr','cut','boost','gear','shiftT','locked','engage','Te','Tdrv','lo','scrape','wind'],
  W=['x','y','z','fx','fz','contact','Fz','Fx','Fy','w','R','vl','slipV','kap','xs','xd','bot','wd','wdE','sink','ang','Tb','moist','sand','crust','silt','glow','bed'];
S.cols=[...G,...[0,1,2,3].flatMap(i=>W.map(k=>'w'+i+'_'+k))];
const ST={off:0,crank:1,catch:2,run:3,stopping:4},Z={};let R=null,n=0;
const row=(t,inp)=>{const p=t.pt,o=n*S.cols.length;if(o+S.cols.length>R.length){const a=new Float32Array(R.length*2);a.set(R);R=a;}let k=o;const A=WG.mlA,put=v=>{R[k++]=Number.isFinite(+v)?+v:0;};
  put(t.p[0]-A.x);put(t.p[1]-MLS.h0);put(t.p[2]-A.z);for(let i=0;i<3;i++)put(t.v[i]);for(let i=0;i<3;i++)put(t.w[i]);for(let i=0;i<9;i++)put(t.M[i]);
  for(const v of [t.speed,t.steer,t.thrIn,t.brkIn,inp.hb,ST[p.st],p.rpm,p.rpmOut,p.load,p.thr,p.cutFrac,p.boost,p.gear,p.shiftT,p.locked?1:0,p.engage,p.Te,p.Tdrv,p.lo,t.ev.gscr||0,palmWind(GAME.time)])put(v);
  for(const w of t.wheels){const u=w.cp[0]-A.x,v=w.cp[2]-A.z;WG.mlZone(u,v,Z);for(const q of [u,w.cp[1]-MLS.h0,v,w.f[0],w.f[2],w.contact?1:0,w.Fz,w.Fx,w.Fy,w.w,w.R,w.vl,w.slipV,w.kap,w.xs,w.xd,w.bot,w.mlWd,w.mlWdE,w.mlZ,w.ang,w.Tb,Z.moist,Z.sand,Z.crust,Z.silt,Z.glow,Z.h])put(q);}
  n++;};
const b64=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=32766)s+=btoa(String.fromCharCode.apply(null,u.subarray(i,i+32766)));return s;};
S.truck=async()=>{if(!SET.on)await SET.open();await SET.jump(0);R=new Float32Array(1<<20);n=0;const P=Vehicle.prototype,was=P.step,me=GAME.car;
  P.step=function(dt,inp){const r=was.call(this,dt,inp);if(this===me)row(this,inp);return r;};let i=0;
  try{while(TAKES.at<TAKES.n&&TAKES.step())if(++i%240===0)await new Promise(r=>setTimeout(r,0));}finally{P.step=was;}
  const T=THROW.T,t=me;return {hz:240,cols:S.cols,n,rows:b64(R.subarray(0,n*S.cols.length)),steps:TAKES.n,throwN:T?T.n:0,throwW:80,throw:T?b64(Float32Array.from(T.A.subarray(0,(T.n+1)*80))):'',crowns:T?T.crowns:[],origin:[WG.mlA.x,MLS.h0,WG.mlA.z],
    spec:Object.assign({},t.pt.e,{desc:undefined}),dsp:SIM.dspCfg(t.pt.e),mass:t.m,cg:t.cg,hcg:t.c.hcg,susp:t.c.susp,wb:t.c.wb,trackF:t.c.trackF,tyreW:t.c.tyreW,tyreR:t.wheels[0].R};};
/* the lens at each picture of each shot, in the island's own metres (u, height, v). at: the second of the drive the shutter opens */
S.camera=async fps=>{const L=[],A=WG.mlA,look=SET.look,skip=SET.skip;if(!SET.on)await SET.open();SET.look=()=>1;let q=null;
  SET.skip=(k,o)=>{const from=SET.T+o.speed/fps-o.speed*o.shutter/fps,r=skip(k,o),c=SET.last;if(r&&q&&c)q.pics.push({s:SET.s,T:SET.T,from,eye:[c.eye[0]-A.x,c.eye[1]-MLS.h0,c.eye[2]-A.z],fwd:[...c.fwd],fov:c.fov});return r;};
  try{for(const s of F.shots.slice().sort((a,b)=>a.a-b.a)){q={id:s.id,a:s.a,b:s.b,at:s.at,speed:s.speed,pics:[]};L.push(q);await F.light(s.id,fps);}}finally{SET.look=look;SET.skip=skip;F.eyes={};}return L;};
return S;})();
