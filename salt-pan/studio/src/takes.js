/* =====================================================================================
   SALT PAN: TAKES. A drive is written down and comes back exactly: the same truck in the same ruts, step for step, as often as the studio wants it.
   How: at the start everything the driving goes by is copied, and again every five seconds. While a take is on, the game goes by whole steps of a sixtieth of a second however many
   pictures the screen draws, the dice (Math.random) follow a fixed order, and of every step the pedals and the wheel are written down. Played back, the same steps with the same hands
   from the same start end in the same place, to the last digit. What other threads bring in (a strip of land, a block of fine ground) is noted with the step it came in at.
   What is not in the hands (a jump by the map, a button on the screen) is seen as a change between two steps, and a full copy is kept of what the world was after it.
   While no take is on and none is played nothing here runs: the dice, the walls and the soil are the game's own, not wrapped.
   start() stop() drop() | seek(i) step() between(a) path(f) | home() leave(h) : see each one
   ===================================================================================== */
const TAKES=(()=>{
const HZ=60,H1=1/HZ,EVERY=5*HZ,MAX=180*HZ,ROOM=280e6;
const S={hz:HZ,max:180,on:false,film:false,n:0,at:0,lag:0,bytes:0,why:'',
  /* there is a take, and the truck and the quality it was driven with are still the ones in the game */
  get has(){return !S.on&&!!T&&S.n>0&&T.car===GAME.car&&T.level===GFX.level;}};
let T=null,K=[],G=[],E=new Map(),late=[],acc=0,job=0,home0=null,here=-1;       /* the take; the copies; what was laid into the land; what came in at which step */
let seed=1,dice=1,own=null,wall=null,cap=0,pv=null,held=null,sig=[],edge=-1,clock=0;   /* (clock: the page's own time, which goes on by itself between the steps) */

/* ---------- the dice: one order for the steps, another for the pictures between them ---------- */
const roll=()=>{dice=(dice+0x6D2B79F5)|0;let t=Math.imul(dice^dice>>>15,1|dice);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296;};
/* the walls and trunks a wheel can hit come with the land from another thread. Here they are asked for when they are needed, and made on the spot if they are not there yet */
function near(x,z){const cx=Math.floor(x/CHK),cz=Math.floor(z/CHK),k=ckey(cx,cz);let b=T.cb.get(k);
  if(!b){const c=WORLD.chunks.get(k);if(c&&c.st)b=c.st.cb;else{b=new Array(64);const X=cx*CHK,Z=cz*CHK;
      for(const o of WG.genStatic(cx,cz).cols){const r=o.t==='c',x0=r?o.x-o.r:o.x0,z0=r?o.z-o.r:o.z0,x1=r?o.x+o.r:o.x1,z1=r?o.z+o.r:o.z1;
        for(let i=Math.max(0,Math.floor((x0-X)/16));i<=Math.min(7,Math.floor((x1-X)/16));i++)for(let j=Math.max(0,Math.floor((z0-Z)/16));j<=Math.min(7,Math.floor((z1-Z)/16));j++)(b[j*8+i]||(b[j*8+i]=[])).push(o);}}
    T.cb.set(k,b);}
  return b[Math.floor((z-cz*CHK)/16)*8+Math.floor((x-cx*CHK)/16)]||WNONE;}
function hands(on){const C=RANCH.world.colliders;if(on&&!own){own=Math.random;Math.random=roll;wall=C.near;C.near=near;cap=mlUploadCap;}else if(!on&&own){Math.random=own;own=null;C.near=wall;mlUploadCap=cap;}}

/* ---------- a copy of everything that decides what happens next ----------
   The state is a web of plain things: numbers, lists, tables. From a few ends of it the whole web is gone through once and each thing's own content is kept beside it; put back, the content is
   written into the same things again. Long number tables are kept without their most common number, and a table that has not changed since the last copy is kept once */
const LEAF=new Set(['drawPrev','mirPrev','voice','got','want','trees','mesh','btn','seat','mapA','mapB']);
const pack=a=>{if(a.byteLength<256||a.byteOffset&3||a.byteLength&3){S.bytes+=a.byteLength;return a.slice();}
  const u=new Uint32Array(a.buffer,a.byteOffset,a.byteLength>>2),n=u.length,f=u[0]===u[n-1]?u[0]:0;let c=0;for(let i=0;i<n;i++)if(u[i]!==f)c++;
  if(c>n*.9){S.bytes+=n*4;return {f,n,B:null,V:u.slice()};}
  const B=new Uint32Array(n+31>>5),V=new Uint32Array(c);for(let i=0,k=0;i<n;i++)if(u[i]!==f){B[i>>5]|=1<<(i&31);V[k++]=u[i];}S.bytes+=(B.length+c)*4+64;return {f,n,B,V};};
function unpack(p,a){if(ArrayBuffer.isView(p)){a.set(p);return;}const u=new Uint32Array(a.buffer,a.byteOffset,p.n),{f,B,V}=p;if(!B){u.set(V);return;}
  u.fill(f);for(let w=0,k=0;w<B.length;w++){let b=B[w];while(b){const q=31-Math.clz32(b&-b);u[w*32+q]=V[k++];b&=b-1;}}}
const same=(p,q)=>{if(ArrayBuffer.isView(p)||!q||p.n!==q.n||p.f!==q.f||p.V.length!==q.V.length||!p.B!==!q.B)return false;for(let i=0;i<p.V.length;i++)if(p.V[i]!==q.V[i])return false;if(p.B)for(let i=0;i<p.B.length;i++)if(p.B[i]!==q.B[i])return false;return true;};
const table=a=>{const was=S.bytes,p=pack(a),q=T.last.get(a);if(q&&same(p,q)){S.bytes=was;return q;}T.last.set(a,p);return p;};
const plain=o=>Object.prototype.toString.call(o)==='[object Object]';
/* the ends of the web. [thing, only these of its parts] or the thing with all it has */
function ends(){const t=GAME.car,F=FLATS,L=[[GAME,k=>k!=='voice'&&k!=='hold'&&k!=='state'&&k!=='touch'],[MLS,k=>/^(clock|tk|wd|res|buoy|plough|stat|act|fill|wc|ntile|x0|z0|h0|terra|drownT|splashT|landT)$/.test(k)],[F,k=>/^(sx|sz|n|want|got|fill|moves|sync|wait)$/.test(k)],
    [APP,k=>k==='t'||k==='od'],[CAM,k=>k==='shake'],[TRAIL,k=>/^(rows|glowing|waving)$/.test(k)],[SPRAY,k=>k==='at'||k==='dat'||k==='crowns'],[TRUCKS,k=>/^(glow|tread|at|x|z|t)$/.test(k)],[RCSALT,k=>k==='run'],[HCL,k=>k!=='best'],[MLJ,k=>k!=='best'],[MLM,k=>/^(guide|run|rescue)$/.test(k)],[DEVW,k=>k==='cruise'],[LOOK,k=>k==='dust'],[RANCH.world,k=>k==='grip'],[HCS,k=>/^(n|P|k|air|vy|was|tk|lastC)$/.test(k)],[Feats.S,k=>!/^(money|session|log|best)$/.test(k)]];
  for(const o of [t,FX,MLRP,HCplume,HCstream,ML_BU,ML_BK,ML_BW,ML_BT,MLBG,MLWK,HCP,MLR,MLR_B,RCLP,CRUISE,LAP,SIMW,NOS,TRF,ML_COATS,WHQ,RANCH.world._f,RANCH.world._o,RANCH.world._h,RANCH.world._g])if(o)L.push([o,null]);
  if(typeof FLARES!=='undefined')L.push([FLARES,k=>k==='list']);
  const D=TRAIL.data(),P=SPRAY.keep();for(const a of [D.A,D.X,...P.a])L.push([a,null]);return L;}
function web(){const seen=new Set(),L=[],st=[];for(const v of [GAME.car,MLR.other])if(v)for(const o of [v.spec,v.build,v.world,v.hull,v.c.world,v.c.hull,v.pt.e,v.pt.spec])if(o)seen.add(o);   /* (what a truck is, and never changes) */
  for(const [o,f] of ends()){if(!f){st.push(o);continue;}seen.add(o);const k=Object.keys(o).filter(f),v=k.map(q=>o[q]);L.push([o,k,v,1]);for(let i=0;i<k.length;i++)if(v[i]!==null&&typeof v[i]==='object'&&!LEAF.has(k[i]))st.push(v[i]);}
  while(st.length){const o=st.pop();if(seen.has(o))continue;seen.add(o);
    if(ArrayBuffer.isView(o)){L.push([o,table(o)]);continue;}
    if(Array.isArray(o)){L.push([o,o.slice()]);S.bytes+=o.length*8+48;for(const v of o)if(v!==null&&typeof v==='object')st.push(v);continue;}
    if(o instanceof Map||o instanceof Set){L.push([o,[...o]]);S.bytes+=o.size*24+48;continue;}
    if(!plain(o))continue;const k=Object.keys(o),v=k.map(q=>o[q]),s=k.length>40?null:T.keys.get(k.length+k[0]+k[k.length-1]),kk=s&&s.every((q,i)=>q===k[i])?s:k;if(kk===k&&k.length<=40)T.keys.set(k.length+k[0]+k[k.length-1],k);
    L.push([o,kk,v]);S.bytes+=k.length*8+64;for(let i=0;i<k.length;i++)if(v[i]!==null&&typeof v[i]==='object'&&!LEAF.has(k[i]))st.push(v[i]);}
  return L;}
function weave(L){for(const r of L){const o=r[0],p=r[1];
    if(ArrayBuffer.isView(o))unpack(p,o);
    else if(Array.isArray(o)){o.length=p.length;for(let i=0;i<p.length;i++)o[i]=p[i];}
    else if(o instanceof Map){o.clear();for(const [k,v] of p)o.set(k,v);}else if(o instanceof Set){o.clear();for(const v of p)o.add(v);}
    else{if(!r[3])for(const k of Object.keys(o))if(!p.includes(k))delete o[k];for(let i=0;i<p.length;i++)o[p[i]]=r[2][i];}}}

/* ---------- the soil: squares of 5 m. Only those the take touches are copied, and again only when they have changed ---------- */
const NEAR=12;
function square(t){const k=Object.keys(t),v=k.map(q=>{const a=t[q];return a!==null&&typeof a==='object'?ArrayBuffer.isView(a)?pack(a):a.slice():a;});S.bytes+=120;return {tt:t.tt,k,v};}
function refill(t,s){for(const q of Object.keys(t))if(!s.k.includes(q))delete t[q];s.k.forEach((q,i)=>{const v=s.v[i];if(v!==null&&typeof v==='object'){if(Array.isArray(v))t[q]=v.slice();else if(ArrayBuffer.isView(v))t[q]=v.slice();else{if(!t[q]||t[q].byteLength!==v.n*4)t[q]=new (TYPE[q]||Float32Array)(v.n*4/(TYPE[q]||Float32Array).BYTES_PER_ELEMENT);unpack(v,t[q]);}}else t[q]=v;});}
const TYPE={ch:Uint8Array,pr:Uint8Array,cp:Uint8Array,fl:Uint8Array,dr:Uint8Array};
/* squares that were there before the take: copied when the truck comes near them, before anything can touch them (those that are still settling: at once).
   A copy of the world made before that has no word on them; for it the first one holds */
const trucks=()=>MLR.other&&MLR.other!==GAME.car?[GAME.car,MLR.other]:[GAME.car];
function reach(){if(!T.old.size)return;const s=MLS.T*MLS.C,n=MLS.NT,A=MLS.tiles;
  /* (a clod still in the air comes down where the truck was, however far it has been set down since: its square too) */
  for(const p of FX)if(p.vol){const i=Math.floor((p.x-MLS.x0)/s),j=Math.floor((p.z-MLS.z0)/s);if(i>0&&j>0&&i<n-1&&j<n-1)for(let v=j-1;v<=j+1;v++)for(let u=i-1;u<=i+1;u++){const t=A[v*n+u];if(t&&T.old.has(t))keep(t);}}
  trucks().forEach((t,q)=>{const ci=Math.floor((t.p[0]-MLS.x0)/s),cj=Math.floor((t.p[2]-MLS.z0)/s),at=ci+'/'+cj+'/'+FLATS.n;if(T.at[q]===at)return;T.at[q]=at;
  for(let j=Math.max(0,cj-NEAR);j<=Math.min(n-1,cj+NEAR);j++)for(let i=Math.max(0,ci-NEAR);i<=Math.min(n-1,ci+NEAR);i++){const t=MLS.tiles[j*n+i];if(t)keep(t);}});}
function keep(t){if(!T.old.delete(t))return;const s=square(t);T.sq.set(t,s);T.first.set(t,s);}
function soil(){const L=[],A=MLS.tiles,sx=FLATS.sx*24,sz=FLATS.sz*24;for(let q=0;q<A.length;q++){const t=A[q];if(!t)continue;let s=null;if(!T.old.has(t)){s=T.sq.get(t);if(!s||s.tt!==t.tt)T.sq.set(t,s=square(t));}L.push([t,s,t.ti+sx,t.tj+sz]);}S.bytes+=L.length*56;return L;}
function unsoil(L){const A=MLS.tiles,n=MLS.NT,sx=FLATS.sx*24,sz=FLATS.sz*24;A.fill(null);for(const [t,sq,i,j] of L){const s=sq||T.first.get(t);if(s&&(T.sq.get(t)!==s||t.tt!==s.tt)){refill(t,s);T.sq.set(t,s);}t.ti=i-sx;t.tj=j-sz;A[t.tj*n+t.ti]=t;}MLS.ntile=L.length;}
/* the fine ground, in blocks of 41 m worked out once. The same block worked out from another corner of the square differs in the last digit, so a take keeps to the ones it met first */
const NAME=(i,j)=>(j+FLATS.sz*3+1e5)*1e6+i+FLATS.sx*3+1e5;
function ground(r){const s=MLS.BN*MLS.BC,n=MLS.NB,M=MLS.blocks;for(const t of trucks()){const ci=Math.floor((t.p[0]-MLS.x0)/s),cj=Math.floor((t.p[2]-MLS.z0)/s);
  for(let j=Math.max(0,cj-r);j<=Math.min(n-1,cj+r);j++)for(let i=Math.max(0,ci-r);i<=Math.min(n-1,ci+r);i++){const k=j*n+i,b=M.get(k),q=NAME(i,j),d=T.gr.get(q);if(d){if(d!==b)M.set(k,d);}else if(b){T.gr.set(q,b);S.bytes+=b.h.byteLength*3+90;}}}}
function allGround(back){const n=MLS.NB,M=MLS.blocks;if(!back){for(const [k,b] of M)T.gr.set(NAME(k%n,(k/n)|0),b);return;}
  M.clear();for(const [q,b] of T.gr){const j=Math.floor(q/1e6)-1e5-FLATS.sz*3,i=q%1e6-1e5-FLATS.sx*3;if(i>=0&&j>=0&&i<n&&j<n)M.set(j*n+i,b);}}

/* ---------- the land's layer goes along with the truck: a take keeps the whole layer once, and then the strips ---------- */
const ONE=['cB','cW','cMo','cG','cWd','cTr','cM'];
function whole(i,s0,s1){const F=FLATS,H=F.home,o={i,sx:F.sx,sz:F.sz,whole:true,S0:s0||null,S1:s1||null};if(F.moves===0&&H){Object.assign(o,{S0:H.S0,S1:H.S1});for(const k of ONE)o[k]=H[k];}else for(const k of ONE){o[k]=MLS[k].slice();S.bytes+=o[k].byteLength;}G.push(o);edge=G.length;}
/* src/endless.js tells what it lays, while a take is on */
S.laid=(r,i0,j0,n,m)=>{G.push({i:S.n+1,sx:FLATS.sx,sz:FLATS.sz,r,i0,j0,n,m});S.bytes+=n*m*28;edge=G.length;};
S.whole=(s0,s1)=>{whole(S.n+1,s0,s1);};
function lay(e){const F=FLATS;if(e.whole){for(const k of ONE)MLS[k].set(e[k]);F.sx=e.sx;F.sz=e.sz;let {S0,S1}=e;
    if(!S0){const M2=MLS.NM*MLS.NM;S0=e.S0=new Uint16Array(M2*4);S1=e.S1=new Uint8Array(M2*4);for(let k=0;k<M2;k++){const g=e.cG[k],d=e.cWd[k];S0[k*4]=mlHalf(e.cB[k]);S0[k*4+1]=mlHalf(e.cW[k]);S0[k*4+2]=mlHalf(e.cMo[k]/255);S0[k*4+3]=mlHalf(g>=d?g/255:-d/255);for(let v=0;v<4;v++)S1[k*4+v]=e.cM[v*M2+k];}}
    F.whole(S0,S1);return;}
  const dx=e.sx-F.sx,dz=e.sz-F.sz;F.sx=e.sx;F.sz=e.sz;if(dx||dz)F.slide(dx,dz,e.r);else F.lay(e.r,e.i0,e.j0,e.n,e.m);}
function land(h){let b=h;while(!G[b-1].whole)b--;if(edge<b||edge>h){lay(G[b-1]);edge=b;}for(;edge<h;edge++)lay(G[edge]);}

/* ---------- the copies ---------- */
function copy(cut){const s={i:S.n,cut:!!cut,g:G.length,seed,wd:ML_WD,dc:ML_DICE,tr:TRF_SEED,L:web(),sq:soil(),tl:TRAIL.keep(),sp:SPRAY.keep().n,rd:REEDS.list?pack(REEDS.st):null};return s;}
function put(s){between(null);pv=null;land(s.g);weave(s.L);ML_WD=s.wd;ML_DICE=s.dc;TRF_SEED=s.tr;seed=s.seed;unsoil(s.sq);allGround(true);TRAIL.keep(s.tl);SPRAY.keep(s.sp);if(s.rd){unpack(s.rd,REEDS.st);for(const b of REEDS.belts)b.awake=1;}
  if(MLS.bq)MLS.bq.clear();MLRP.u0=0;MLRP.u1=MLRP.n-1;MLRP.dirty=true;HCstream.dirty=HCplume.dirty=true;GAME.busy=false;S.at=s.i;clock=APP.t;}
/* the soil round the truck to the graphics card: what has changed, or all of it */
function send(all){const c=mlUploadCap;mlUploadCap=1e9;if(all){MLBC.clear();hcSlots.fill(-1);MLS.up.clear();const [ci,cj]=MLS.wc,H=MLS.NW/MLS.T/2,n=MLS.NT;for(let j=Math.max(0,cj-H);j<Math.min(n,cj+H);j++)for(let i=Math.max(0,ci-H);i<Math.min(n,ci+H);i++)MLS.up.add(j*n+i);}mlUpload();mlUploadCap=c;}

/* ---------- one step of a sixtieth of a second ---------- */
function go(hand,uploads){const t=GAME.car,W=t.wheels;reach();ground(4);
  if(!pv||pv.w.length!==W.length*2)pv={p:[0,0,0],q:[0,0,0,1],s:0,w:new Array(W.length*2).fill(0)};for(let k=0;k<3;k++)pv.p[k]=t.p[k];for(let k=0;k<4;k++)pv.q[k]=t.q[k];pv.s=t.steer;W.forEach((w,i)=>{pv.w[i*2]=w.ang;pv.w[i*2+1]=w.len;});
  const was=TEST_IN;TEST_IN=hand;dice=seed;mlUploadCap=uploads;GAME.busy=false;for(const k in ML_COATS)ML_COATS[k].time=clock;APP.t=clock+H1;
  try{step(H1);TRUCKS.step(GAME.car);TRAIL.under(GAME.car,H1);/* (its light from below: in the game by the picture) */if(typeof FLARES!=='undefined')FLARES.fell();}finally{TEST_IN=was;seed=dice;mlUploadCap=cap;clock=APP.t;}
  ground(4);}
/* the numbers of the truck that only change in a step: if they have changed between two steps, somebody has moved it */
function touched(keep){const t=GAME.car,P=t.pt,O=MLR.other,v=[t.p[0],t.p[1],t.p[2],t.q[0],t.q[1],t.q[2],t.q[3],t.v[0],t.v[1],t.v[2],t.w[0],t.w[1],t.w[2],P.st,P.gear,P.lo,P.maxG,P.auto,t.aid,t.locked,t.low,t.mlAir,MLS.terra,MLS.ntile,CRUISE.on,FLATS.n,O,O?O.p[0]:0,O?O.p[2]:0,MLR.winch,MLR.strap,MLR.pull];
  if(keep){sig=v;return false;}for(let i=0;i<v.length;i++)if(v[i]!==sig[i])return true;return false;}

/* ---------- driving a take ---------- */
/* (the reeds stand upright at its beginning, here and in every page the file goes to: how far they are bent is not in the file) */
/* start(): from here on the drive is written down. false if it can't be (a race, the menu, a flight) */
S.start=()=>{if(S.on||S.film||GAME.state!=='drive'||!GAME.car||GAME.car.rt||!MLS.ready||RACE.on||CHAL.run&&CHAL.run.phase!=='done')return false;S.drop();if(REEDS.list)REEDS.st.fill(0);
  T={car:GAME.car,level:GFX.level,cb:new Map(),old:new Set(),sq:new Map(),first:new Map(),at:[],gr:new Map(),last:new WeakMap(),keys:new Map(),ins:[],xy:new Float64Array((MAX+1)*3),hr:new Float64Array(MAX+1),li:new Uint8Array(MAX+1),fl:new Float32Array((MAX+1)*2)};
  for(const t of MLS.tiles)if(t)T.old.add(t);for(const t of MLS.act.keys())keep(t);for(const q of MLS.fill||[])if(MLS.tiles[q])keep(MLS.tiles[q]);GAME.acc=DT*.5;acc=0;late.length=0;seed=(Date.now()^0x5a17)|0;S.why='';hands(true);S.on=true;allGround(false);reach();whole(0);mark(0);clock=APP.t;K.push(copy());touched(true);return true;};
/* stop(): the end of the take. The drive goes on as before */
S.stop=why=>{if(!S.on)return;between(null);bring();S.on=false;hands(false);S.why=why||'';T.end=GAME.time;T.g=G.length;if(!S.n)S.drop();else if(why)say(why,2.6);};
/* drop(): the take is thrown away and its memory given back */
S.drop=()=>{if(S.film)S.leave(home0);if(S.on){between(null);S.on=false;hands(false);}job++;T=null;K=[];G=[];E=new Map();late.length=0;pv=held=home0=null;edge=-1;S.n=S.at=0;S.bytes=0;};
/* what the land's worker has made: with a take on it waits for the next step and is noted; while a take is played it is not wanted (the notes have it) */
S.late=r=>{if(S.on){late.push(r);return true;}return S.film;};
const into=r=>{if(r.q.n!==FLATS.n)return;if(r.q.what==='strip')FLATS.got=r;else FLATS.band(r);};
function bring(){for(const r of late.splice(0)){const i=S.n+1,L=E.get(i);if(L)L.push(r);else E.set(i,[r]);into(r);}}
/* where the truck is after step i, which way it looks, the hour, the lamps, the flame at the pipes */
function mark(i){const t=GAME.car,v=GAME.voice;T.xy[i*3]=t.p[0];T.xy[i*3+1]=t.p[2];T.xy[i*3+2]=Math.atan2(t.M[6],t.M[0]);T.hr[i]=CLOCK.h;T.li[i]=APP.lights?1:0;T.fl[i*2]=v.flame||0;T.fl[i*2+1]=v.flameL||0;}
const NOT=['menu','cam','map','rear','stats','pitch','purge','trac','lights'];
/* one step written down. false: the take has ended */
function one(){if(GAME.car!==T.car||GFX.level!==T.level){S.stop('TAKE: ENDS WITH THE CHANGE');return false;}
  if(touched())K.push(copy(true));bring();
  const q=Object.assign({},TEST_IN||pollInput(H1)),L=T.ins[S.n-1];if(q.menu){S.stop();APP.t=clock;const w=TEST_IN;TEST_IN=q;try{step(H1);}finally{TEST_IN=w;}return false;}
  T.ins.push(L&&Object.keys(q).every(k=>q[k]===L[k])?L:q);go(Object.assign({},q),cap);S.at=++S.n;dice=S.n*7919+17;mark(S.n);touched(true);if(S.n%EVERY===0)K.push(copy());
  if(S.n>=MAX||S.bytes>ROOM){S.stop(S.n>=MAX?'TAKE: THREE MINUTES, THAT IS ALL':'TAKE: THE MEMORY IS FULL');return false;}return true;}
/* drive(dt): in place of step(dt) while a take is on. The time of the pictures is gathered and spent in whole steps; the picture shows the truck between the last two */
S.drive=dt=>{between(null);if(GAME.state!=='drive'||GAME.car.rt||RACE.on||CHAL.run&&CHAL.run.phase!=='done'){S.stop();step(dt);return;}
  APP.t=clock;acc=Math.min(acc+dt,3.5*H1);while(acc>=H1){acc-=H1;if(!one())return;}between(acc*HZ);};

/* ---------- playing it back ---------- */
const chosen=()=>typeof SLATE!=='undefined'&&SLATE.open&&typeof SLATE.hour==='number';   /* an hour chosen in the studio stays */
let baked=-1;
function light(i){const v=GAME.voice;v.flame=T.fl[i*2];v.flameL=T.fl[i*2+1];if(chosen())return;CLOCK.h=T.hr[i];APP.lights=!!T.li[i];if(Math.abs(CLOCK.h-baked)>.008){baked=CLOCK.h;CLOCK.redo=true;}}
/* the picture starts afresh: after a seek, and when the truck has been set down somewhere else. The game asks its own camera for that by a flag, and that camera takes it down.
   While the crew films nobody would: every picture from there on would count as the first one after a cut */
function recam(){const own=typeof CREW==='undefined'||CREW.S.v.kind==='drive';CAM.yaw=CAM.off=CAM.fq=null;CAM.cut=own;if(!own)CREW.S.q=null;viewCut();}
function again(uploads){const i=S.at;let c=null;for(const k of K)if(k.cut&&k.i===i)c=k;if(c){put(c);if(uploads>0){send(true);recam();}}
  const L=E.get(i+1);if(L)for(const r of L)into(r);const q=Object.assign({},T.ins[i]);for(const k of NOT)if(q[k])q[k]=false;go(q,uploads);S.at=i+1;if(CAM.cut)recam();while(edge<T.g&&G[edge].i<=S.at)edge++;GAME.car.pt.takeEvents();dice=S.at*7919+17;}
/* step(): one step further, ready for a picture. false at the end */
S.step=()=>{if(!S.film||S.at<0||S.at>=S.n)return false;between(null);again(1e9);light(S.at);return true;};
const breath=()=>new Promise(r=>setTimeout(r,0));
/* seek(i): to step i, from the copy before it. The page gets a breath every few steps; a newer seek ends an older one */
S.seek=async i=>{if(!S.has)return;if(!S.film)S.home();const me=++job;between(null);i=Math.max(0,Math.min(S.n,Math.round(i)));let k=K[0];for(const q of K)if(q.i<i)k=q;let all=here!==1;
  if(S.at!==i||here!==1){if(!(here>0&&S.at<=i&&S.at>=k.i)){put(k);all=true;}here=2;let t=performance.now();while(S.at<i){again(-1);if(performance.now()-t>14&&S.at<i){await breath();if(me!==job)return;t=performance.now();}}send(all);TRAIL.keep(TRAIL.keep());here=1;}
  dice=i*7919+17;
  if(!chosen()&&Math.abs(CLOCK.h-T.hr[i])>.05){CLOCK.set(T.hr[i],true);baked=T.hr[i];}for(let w=0;w<200&&CLOCK.jump!=null;w++){CLOCK.tick(0);if(CLOCK.jump!=null){await new Promise(r=>setTimeout(r,20));if(me!==job)return;}}light(i);recam();};
/* between(a): the truck as it is seen a part of the way from the step before (0) to this one (1): for the open shutter, and for screens that draw more pictures than there are steps.
   between(null) puts every number back as the driving left it */
function between(a){const t=GAME.car;if(a===null||a===undefined){if(held){const h=held;held=null;S.lag=0;if(h.t===t){t.p.set(h.p);t.q.set(h.q);t.M.set(h.M);t.steer=h.s;t.wheels.forEach((w,i)=>{w.ang=h.w[i*2];w.len=h.w[i*2+1];});}APP.t=h.app;}return;}
  if(!pv||!T)return;if(!held){held={t,p:[...t.p],q:[...t.q],M:[...t.M],s:t.steer,w:[],app:clock};for(const w of t.wheels)held.w.push(w.ang,w.len);}
  const h=held;if(Math.hypot(h.p[0]-pv.p[0],h.p[1]-pv.p[1],h.p[2]-pv.p[2])>4)return;a=Math.max(0,Math.min(1,a));S.lag=(a-1)*H1;APP.t=h.app+S.lag;
  if(a===1){t.p.set(h.p);t.q.set(h.q);t.M.set(h.M);}else{for(let k=0;k<3;k++)t.p[k]=pv.p[k]+(h.p[k]-pv.p[k])*a;let d=0,l=0;for(let k=0;k<4;k++)d+=pv.q[k]*h.q[k];for(let k=0;k<4;k++){const v=t.q[k]=pv.q[k]*(d<0?a-1:1-a)+h.q[k]*a;l+=v*v;}l=Math.sqrt(l)||1;for(let k=0;k<4;k++)t.q[k]/=l;qToM(t.M,t.q);}
  t.steer=pv.s+(h.s-pv.s)*a;t.wheels.forEach((w,i)=>{w.ang=pv.w[i*2]+(h.w[i*2]-pv.w[i*2])*a;w.len=pv.w[i*2+1]+(h.w[i*2+1]-pv.w[i*2+1])*a;});}
S.between=between;
/* path(f): where the truck is a fraction f along the take, and which way it looks */
S.path=f=>{if(!T||!S.n)return null;const q=Math.max(0,Math.min(1,f||0))*S.n,i=Math.min(S.n-1,Math.floor(q)),g=q-i,A=T.xy,o=i*3;let d=A[o+5]-A[o+2];d-=Math.round(d/(2*Math.PI))*2*Math.PI;return {x:A[o]+(A[o+3]-A[o])*g,z:A[o+1]+(A[o+4]-A[o+1])*g,a:A[o+2]+d*g};};

/* ---------- into the studio and out of it ---------- */
/* what a jump or a skid earns is earned once: the purse is put back as it was */
function purse(q){const F=Feats.S,C=CAREER.d,v=[F.money,F.session,C&&C.money,C&&C.earned];if(q&&q.some((x,i)=>x!==v[i])){[F.money,F.session]=q;if(C&&CAREER.on){C.money=q[2];C.earned=q[3];careerSave();}Feats.save();}return v;}
/* home(): the world as it is now, to come back to. null if there is no take (then nothing is touched) */
S.home=()=>{if(!S.has)return null;if(S.film)return home0;between(null);S.bytes0=S.bytes;const end=T.end===GAME.time;G.length=T.g;if(end)edge=G.length;else whole(Infinity);hands(true);S.film=true;home0=copy();home0.purse=purse();home0.hour=CLOCK.jump??CLOCK.h;   /* (an hour asked for is there a picture or more later, when its skies are in) */
  home0.lights=APP.lights;home0.flame=GAME.voice.flame;here=-1;return home0;};
/* leave(h): and back */
S.leave=h=>{h=h||home0;job++;if(!S.film||!h)return;between(null);put(h);send(true);hands(false);purse(h.purse);S.film=false;home0=null;here=-1;pv=null;S.bytes=S.bytes0;S.at=S.n;GAME.voice.flame=h.flame;APP.lights=h.lights;if(Math.abs((CLOCK.jump??CLOCK.h)-h.hour)>1e-6)CLOCK.set(h.hour,true);
  /* what had been asked for on the way in is asked for again */
  const F=FLATS;if(F.want&&!F.got){const w=F.worker();if(w)w.postMessage(F.want);}if(F.fill&&F.fill.sent!==null){F.fill.L.unshift(F.fill.sent);F.fill.sent=null;}CAM.cut=true;viewCut();};
return S;})();
