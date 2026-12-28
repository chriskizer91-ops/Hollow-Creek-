/* =====================================================================================
   SALT PAN: A TAKE AS A FILE. The same place and the same hands on another page do not give the same drive: how warm the tyres are, how the truck stands on its springs, what the soil
   has been through and at which step a strip of land came in are never twice the same, and after a few seconds the trucks are metres apart. So the file holds all of that at the start,
   and the hands. The other page puts the start back, drives the hands again, and has the take as if it had been driven there: the same truck in the same ruts, to the last digit.
   await TAKES.save()       the take as bytes (Uint8Array). save(true): as text (base64), for a script outside the page
   await TAKES.load(file)   either of the two. {ok,n,off,why}: off is the first step that did not come out to the last digit, 0 if every one did
   This text stands inside TAKES (src/takes.js) and uses its copies. Nothing here runs until it is asked.
   ===================================================================================== */
{
const HEAD='SPTAKE1\n',LONG=['cB','cW','cMo','cG','cWd','cTr','cM'];let making=false;
const squeeze=async(u,S)=>new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new S('deflate-raw'))).arrayBuffer());
const kin=o=>{const p=Object.getPrototypeOf(o);return p&&p.constructor?p.constructor.name:'Object';};
const sum=s=>{let h=2166136261;for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),16777619);return h>>>0;};
const what=t=>{let s='';try{s=JSON.stringify([t.spec,t.c.hull,t.pt.e]);}catch(e){}return {kind:mlSuvKind(t),sum:sum(s)};};
/* a strip of land worked out here: the worker's own sum, so the same numbers */
const rows=q=>{const r=WG.mlLayerRows(q.u0,q.v0,q.CM,q.M,q.j0,q.j1);r.q=Object.assign({},q);return r;};

/* things that belong to the page and that the state only points at: known by name, never written into */
const FIXED=()=>Object.keys(HCS_COL).map(k=>['colour '+k,HCS_COL[k]]);

/* ---------- writing ---------- */
/* a value as JSON can hold it. What isn't a plain value is a short list: r a thing of the web, t a square of soil, w a strip of land, j a small thing written out, f one of the page's fixed things by its name, o something of the page itself that stays as the page has it */
function pen(){const L=[],had=new Map(),fix=new Map(FIXED().map(([k,o])=>[o,k]));let len=0;
  const raw=a=>{const u=new Uint8Array(a.byteLength);u.set(new Uint8Array(a.buffer,a.byteOffset,a.byteLength));const at=len;L.push([at,u]);len+=u.length+7&~7;return [at,u.length];};
  const tab=p=>{let d=had.get(p);if(!d){d=ArrayBuffer.isView(p)?{c:kin(p),b:raw(p)}:{n:p.n,f:p.f,B:p.B?raw(p.B):0,V:raw(p.V)};had.set(p,d);}return d;};
  const val=(v,id,sq,k)=>{if(v===undefined)return ['u'];if(typeof v==='number')return Object.is(v,-0)?['n','-0']:Number.isFinite(v)?v:['n',String(v)];if(v===null||typeof v==='string'||typeof v==='boolean')return v;if(typeof v!=='object')return ['o'];
    if(fix.has(v))return ['f',fix.get(v)];if(sq.has(v))return ['t',sq.get(v)];if(id.has(v))return ['r',id.get(v)];if(v.q&&v.q.k==='rows')return ['w',v.q];if(k==='want'||k==='mud'&&Array.isArray(v))return ['j',v];return ['o'];};
  /* one copy of the world */
  const world=(s,wide)=>{const id=new Map(),sq=new Map();s.L.forEach((r,i)=>id.set(r[0],i));s.sq.forEach((r,i)=>sq.set(r[0],i));const v=(x,k)=>val(x,id,sq,k);
    return {i:s.i,seed:s.seed,wd:v(s.wd),dc:v(s.dc),tr:v(s.tr),tl:s.tl.map(x=>v(x)),sp:s.sp.map(x=>v(x,'mud')),e:ends().map(r=>{const i=id.get(r[0]);if(i===undefined)throw Error('a thing the copy does not know');return i;}),
      N:s.L.map(r=>{const o=r[0];if(ArrayBuffer.isView(o))return {y:'v',c:kin(o),l:o.length,p:tab(r[1])};if(Array.isArray(o))return {y:'a',v:r[1].map(x=>v(x))};if(o instanceof Map)return {y:'m',v:r[1].map(([a,b])=>[v(a),v(b)])};if(o instanceof Set)return {y:'s',v:r[1].map(x=>v(x))};
        return {y:'o',c:kin(o),kind:kin(o)==='Vehicle'?mlSuvKind(o):undefined,k:r[1],v:r[2].map((x,i)=>v(x,r[1][i])),e:r[3]?1:0};}),
      /* its soil. (a square the take never came near has not changed since: it is taken as it lies there) */
      q:s.sq.map(([t,c,i,j])=>{c=c||T.first.get(t)||square(t);return [i,j,c.tt===undefined?null:c.tt,c.k,c.v.map(x=>x!==null&&typeof x==='object'&&!Array.isArray(x)?{p:tab(x)}:Array.isArray(x)?{a:x}:v(x))];}),
      y:wide?{sx:wide.sx,sz:wide.sz,home:FLATS.home&&wide.cB===FLATS.home.cB?1:0,a:FLATS.home&&wide.cB===FLATS.home.cB?0:LONG.map(k=>tab(pack(wide[k])))}:0};};
  return {tab,val,world,close(o){const j=new TextEncoder().encode(JSON.stringify(o)),b=8+j.length+7&~7,u=new Uint8Array(b+len);new DataView(u.buffer).setUint32(0,j.length,true);u.set(j,8);for(const [at,a] of L)u.set(a,b+at);return u;}};}
S.save=async text=>{if(!S.has)return null;const was=S.bytes,P=pen(),none=new Map(),o=MLR.other,B=[];
  const F={v:1,n:S.n,level:GFX.level,assist:APP.level,land:WSEED,car:what(T.car),other:o?what(o):null,start:P.world(K[0],G[0]),cuts:[],
    /* the hands: each kind of them once, and which one was used at which step */
    ins:[],use:[],come:[],end:0};
  const met=new Map();for(const q of T.ins){let i=met.get(q);if(i===undefined){met.set(q,i=F.ins.length);F.ins.push(Object.keys(q).map(k=>[k,P.val(q[k],none,none)]));}F.use.push(i);}
  for(const k of K)if(k.cut){let w=null;for(let i=0;i<k.g;i++)if(G[i].whole&&G[i].i===k.i+1)w=G[i];F.cuts.push(P.world(k,w));}
  for(const [i,L] of E)for(const r of L)F.come.push([i,r.q]);
  for(const [q,b] of T.gr)B.push([q,P.tab(pack(b.h)),P.tab(pack(b.wl)),P.tab(pack(b.td))]);F.gr=B;
  const m=S.n+1;F.xy=P.tab(T.xy.slice(0,m*3));F.hr=P.tab(T.hr.slice(0,m));F.li=P.tab(T.li.slice(0,m));F.fl=P.tab(T.fl.slice(0,m*2));S.bytes=was;
  const z=await squeeze(P.close(F),CompressionStream),u=new Uint8Array(8+z.length);u.set(new TextEncoder().encode(HEAD));u.set(z,8);if(!text)return u;
  let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s);};

/* ---------- reading ---------- */
const TYPES={Float32Array,Float64Array,Uint8Array,Uint16Array,Uint32Array,Int8Array,Int16Array,Int32Array,Uint8ClampedArray};
async function open(f){if(typeof f==='string'){const b=atob(f);f=new Uint8Array(b.length);for(let i=0;i<b.length;i++)f[i]=b.charCodeAt(i);}
  if(new TextDecoder().decode(f.subarray(0,8))!==HEAD)throw Error('this is not a take');const u=await squeeze(f.subarray(8),DecompressionStream).catch(()=>{throw Error('the file is not whole');}),n=new DataView(u.buffer,u.byteOffset).getUint32(0,true),F=JSON.parse(new TextDecoder().decode(u.subarray(8,8+n))),b=8+n+7&~7;
  const cut=([at,l],C)=>new C(u.slice(b+at,b+at+l).buffer),had=new Map();
  F.tab=d=>{let p=had.get(d);if(!p){p=d.c?cut(d.b,TYPES[d.c]):{f:d.f,n:d.n,B:d.B?cut(d.B,Uint32Array):null,V:cut(d.V,Uint32Array)};had.set(d,p);}return p;};
  F.long=(d,C)=>{const p=F.tab(d);if(ArrayBuffer.isView(p))return p;const a=new C(p.n*4/C.BYTES_PER_ELEMENT);unpack(p,a);return a;};return F;}
/* the web of one copy into this page's own things: from the same ends, along the same ways. What this page has at a place is written over; what it hasn't is made */
function graft(F,s,sq){const N=s.N,at=new Array(N.length),fix=new Map(FIXED()),used=new Set(fix.values()),Q=[],E0=ends();if(E0.length!==s.e.length)throw Error('the take comes from another build of the game');
  const put1=(j,o)=>{at[j]=o;used.add(o);Q.push(j);return o;};E0.forEach((r,i)=>{if(at[s.e[i]]===undefined)put1(s.e[i],r[0]);});
  const fits=(d,c)=>{if(c===null||typeof c!=='object'||used.has(c))return false;if(d.y==='v')return ArrayBuffer.isView(c)&&kin(c)===d.c&&c.length===d.l;if(d.y==='a')return Array.isArray(c);if(d.y==='m')return c instanceof Map;if(d.y==='s')return c instanceof Set;return !Array.isArray(c)&&!ArrayBuffer.isView(c)&&plain(c)&&kin(c)===d.c;};
  const make=d=>{if(d.y==='v')return new TYPES[d.c](d.l);if(d.y==='a')return [];if(d.y==='m')return new Map();if(d.y==='s')return new Set();/* (a truck that was swapped for another is still in the tracks it left: a spare one stands in for it) */
    if(d.kind){const p=GAME.car.p,o=mlrMake(d.kind,{x:p[0]+12,z:p[2]-12,yaw:0});if(o)return o;}
    if(d.c!=='Object')throw Error('this page has no '+d.c+' for the take');return {};};
  const val=(e,c)=>{if(!Array.isArray(e))return e;switch(e[0]){case 'r':return at[e[1]]!==undefined?at[e[1]]:put1(e[1],fits(N[e[1]],c)?c:make(N[e[1]]));case 'f':return fix.get(e[1]);case 't':return sq[e[1]][0];case 'n':return e[1]==='-0'?-0:Number(e[1]);case 'u':return undefined;case 'w':return rows(e[1]);case 'j':return Array.isArray(e[1])?e[1].slice():Object.assign({},e[1]);default:return c;}};
  for(let h=0;h<Q.length;h++){const o=at[Q[h]],d=N[Q[h]];
    if(d.y==='v')unpack(F.tab(d.p),o);
    else if(d.y==='a'){const c=o.slice();o.length=d.v.length;for(let i=0;i<d.v.length;i++)o[i]=val(d.v[i],c[i]);}
    else if(d.y==='m'){const c=new Map(o);o.clear();for(const [a,b] of d.v){const k=val(a);o.set(k,val(b,c.get(k)));}}
    else if(d.y==='s'){o.clear();for(const a of d.v)o.add(val(a));}
    else{if(!d.e)for(const k of Object.keys(o))if(!d.k.includes(k))delete o[k];for(let i=0;i<d.k.length;i++)o[d.k[i]]=val(d.v[i],o[d.k[i]]);}}
  return val;}
/* one copy of the world put into this page, in the order put() has it */
function lie(F,s,first){between(null);pv=null;if(s.y){const e={whole:true,sx:s.y.sx,sz:s.y.sz,S0:null,S1:null},H=FLATS.home;LONG.forEach((k,i)=>{e[k]=s.y.home?H[k]:F.long(s.y.a[i],MLS[k].constructor);});if(s.y.home){e.S0=H.S0;e.S1=H.S1;}lay(e);}
  /* the squares of soil: the one that lies there already, or a new one */
  const A=MLS.tiles,n=MLS.NT,have=new Map();if(!first)for(const t of A)if(t)have.set((t.ti+FLATS.sx*24)+'/'+(t.tj+FLATS.sz*24),t);
  const sq=s.q.map(([i,j,tt,k,v])=>[have.get(i+'/'+j)||{},{tt:tt===null?undefined:tt,k,v:v.map(x=>x!==null&&typeof x==='object'&&!Array.isArray(x)?x.p?F.tab(x.p):x.a:Array.isArray(x)?undefined:x)},i,j]);
  /* the grains and the ripples are made at their first use and again for another quality level: here before the take's own go in, or that first use would wipe them */
  if(!HCS.N)hcsInit();if(MLRP.lvl!==GFX.level)mlRpMake();const rn=MLRP.n,val=graft(F,s,sq);if(MLRP.n===rn)MLRP.lvl=GFX.level;else mlRpMake();
  if(HCS.P.length!==HCS.N*18){const p=new Float32Array(HCS.N*18);HCS.n=Math.min(HCS.n,HCS.N);HCS.k=0;p.set(HCS.P.subarray(0,HCS.n*18));HCS.P=p;}
  ML_WD=val(s.wd);ML_DICE=val(s.dc);TRF_SEED=val(s.tr);A.fill(null);const B=MLS.tiles;B.fill(null);
  for(const [t,c,i,j] of sq){refill(t,c);if(T&&!first){T.old.delete(t);T.sq.delete(t);}t.ti=i-FLATS.sx*24;t.tj=j-FLATS.sz*24;B[t.tj*n+t.ti]=t;}MLS.ntile=sq.length;
  TRAIL.keep(s.tl.map(x=>val(x)));SPRAY.keep(s.sp.map(x=>val(x)));if(MLS.bq)MLS.bq.clear();MLRP.u0=0;MLRP.u1=MLRP.n-1;MLRP.dirty=true;HCstream.dirty=HCplume.dirty=true;GAME.busy=false;}
const late0=S.late;S.late=r=>making?true:late0(r);   /* (what the land's worker sends while a file is driven is not wanted: the file says what came in, and when) */
S.load=async(file,tell)=>{const no=why=>({ok:false,n:0,off:0,why});let F;try{F=await open(file);}catch(e){return no(String(e.message||e));}
  if(F.v!==1)return no('the take is of another kind');if(F.land!==WSEED)return no('the take was driven in another land');if(GAME.state!=='drive'||!MLS.ready||!FLATS.home||making)return no('the game is not ready');
  S.drop();const hold=GAME.hold,test=TEST_IN;GAME.hold=true;making=true;let off=0;
  try{/* the same two trucks */
    if(what(GAME.car).kind!==F.car.kind){const i=mlSuvIdx(F.car.kind);if(i>=0)spawnCar(i);}const t=GAME.car,o=MLR.other;
    if(F.other&&(!o||what(o).kind!==F.other.kind)){const p=t.p;MLR.other=mlrMake(F.other.kind,{x:p[0]+12,z:p[2]+12,yaw:0});}if(!F.other)MLR.other=null;MLR.made=true;
    if(what(t).sum!==F.car.sum||F.other&&what(MLR.other).sum!==F.other.sum)return no('the truck of the take is built another way than the one here');
    lie(F,F.start,true);const M=MLS.blocks,gr=F.gr.map(([q,h,wl,td])=>[q,{h:F.long(h,Float32Array),wl:F.long(wl,Float32Array),td:F.long(td,Float32Array)}]);M.clear();
    if(!S.start())return no('a take cannot start here now');for(const [q,b] of gr){T.gr.set(q,b);S.bytes+=b.h.byteLength*3+90;}allGround(true);seed=K[0].seed=F.start.seed;
    const cuts=new Map(F.cuts.map(c=>[c.i,c])),come=new Map(),xy=F.long(F.xy,Float64Array);for(const [i,q] of F.come)(come.get(i)||come.set(i,[]).get(i)).push(q);
    const hands=F.ins.map(L=>{const q={};for(const [k,v] of L)q[k]=Array.isArray(v)?v[0]==='u'?undefined:v[1]==='-0'?-0:Number(v[1]):v;for(const k of NOT)if(q[k])q[k]=false;return q;});
    const good=i=>xy[i*3]===T.xy[i*3]&&xy[i*3+1]===T.xy[i*3+1]&&xy[i*3+2]===T.xy[i*3+2];if(!good(0))off=1;let w=performance.now();
    while(S.on&&S.n<F.n){const c=cuts.get(S.n);if(c){lie(F,c,false);allGround(true);}for(const q of come.get(S.n+1)||[])late.push(rows(q));TEST_IN=hands[F.use[S.n]];if(!one())break;if(!off&&!good(S.n))off=S.n;
      if(performance.now()-w>40){if(tell)tell(S.n/F.n);await breath();w=performance.now();}}
    if(S.on)S.stop();if(S.n!==F.n)return no('the take ended at step '+S.n+' of '+F.n+(S.why?': '+S.why:''));
    T.hr.set(F.long(F.hr,Float64Array));T.li.set(F.long(F.li,Uint8Array));T.fl.set(F.long(F.fl,Float32Array));S.at=S.n;
    return {ok:true,n:S.n,off,why:off?'not the same from step '+off+' on'+(F.level!==GFX.level?' (it was driven at '+F.level+', this page is at '+GFX.level+')':''):''};
  }catch(e){if(S.on)S.drop();return no(String(e.stack||e));}finally{making=false;GAME.hold=hold;TEST_IN=test;}};
}
