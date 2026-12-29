/* ================= SALT PAN: THE GROUND AND THE WATER CLOSE TO THE LENS (Ultra) =================
   The game paints relief on a flat sheet. On the film set the ground the lens sees large really stands up:
     the plates   four pictures of the ground from straight above, laid flat over the land where the lens looks, the finest with about a dot of the ground for a dot of the film, each of the others
                  2.5 times as coarse and as wide as the one before. In them is the true height of everything: the land, the soil the wheels have worked, the track with the print of the film's own tyre (its tread is rolled out
                  flat once), and on it grains, crumbs, clods, shells, salt plates with curled edges, crystals. They lie still on the world: a dot of a plate is always the same place, so nothing swims.
     the sheet    the game's own net of squares, only finer near the lens, raised to those heights. So there is no seam: it is one net, from a millimetre before the lens to the horizon
     the slopes   every material lies only as steep as it can: what is steeper runs down and fills the foot (REST), only what the tyre has pressed may stand as a wall
     the light    how much of the sun's disc a place sees over the heights round it, and how much of the sky and which way, is worked out once with the plate, not with every sub picture
     how fine     goes by one number everywhere, the size of a dot of the film on the ground there: so no edge shows where one plate ends and the next begins
   The plates are made with a picture's first sub picture (and again while the wheels go on, S.again). All of it goes by the take's soil and time.
     GROUND.S.on=false    the game's sheet, for comparing;  GROUND.S.n   how many dots a plate has across (0: by the picture's height); GROUND.S.sharp how many dots of the film a dot of the ground may have (1);
     GROUND.S.rest=false  the heights as they were heaped up, before anything has run down
     GROUND.info()        what the plates are now, how many triangles */
const GROUND=(()=>{
const SRC=String.raw`@@GROUND_GLSL@@`,piece=n=>{const a=SRC.indexOf('//@'+n+'\n')+n.length+4,b=SRC.indexOf('\n//@',a);return SRC.slice(a,b<0?SRC.length:b);};
const dice=()=>piece('DICE');
const S={on:true,n:0,tiles:16,sharp:1,fine:.52,fin:20,err:[],made:0,ms:0};
const FULL='out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.-1.,1.,1.);}';
const NP=4,STEPS=2.5,EACH=[0,1,2,3],XYZ=[0,1,2],O=new Float32Array(16),M=new Float32Array(16),K=new Float32Array([0,0,1,0]),WH=new Float32Array(32),GF=new Float32Array(16),GE=new Float32Array(4);
let none=null,worn=false,P=null,T=null,live=false,seeing=false,key='',tv=null,tb=null,nT=0,trd=null,trdR=0;
/* the sheet's squares: how far a place is, counted so that near the lens they are finer (the same sum as gdNear in ground.glsl) */
const far=d=>{if(!seeing)return d;const t=Math.max(0,Math.min(1,(d-5)/21));return d*(K[2]+(1-K[2])*t*t*(3-2*t));};
const sees=y=>{seeing=y&&live;};
/* a square's box: as high as the ground there, not as the island */
const box=(x,z,s,mn,mx)=>{if(!seeing)return;const h=mlHeight(x,z);if(!Number.isFinite(h))return;const w=mlWL(x,z),r=s*.6+.30;mn[1]=h-r;mx[1]=Math.max(h,w>-90?w+MLS.h0:h)+r;};
const drop=p=>{if(!p)return;const i=R.G.programs.indexOf(p);if(i>=0)R.G.programs.splice(i,1);gl.deleteProgram(p.p);};
function programs(){const G=R.G,X=SHEET.texts(),L=X.GL.slice(X.GL.indexOf('//@GROUND_\n')+11,X.GL.indexOf('//@FS\n')),c0=X.GLL.indexOf('vec3 cubic('),C=X.GLL.slice(c0,X.GLL.indexOf('return o;}',c0)+10),I=TRAIL.inner();if(P)for(const k in P)drop(P[k]);
  P={trk:G.program('ground tracks',piece('TRKV').replaceAll('NN',I.NN).replaceAll('NL',I.N),piece('TRKF').replace('/*=DICE=*/',dice)),hgt:G.program('ground heights',piece('TILEV'),piece('HGT').replace('/*=LAND=*/',()=>L).replace('/*=CUBIC=*/',()=>C).replace('/*=DICE=*/',dice)),wat:G.program('ground water',piece('TILEV'),piece('WAT').replace('/*=DICE=*/',dice)),fin:G.program('ground slopes',piece('TILEV'),piece('FIN')),rest0:G.program('ground steps',piece('TILEV'),piece('REST0')),rest:G.program('ground steps laid over',piece('TILEV'),piece('REST')),rest1:G.program('ground laid back',piece('TILEV'),piece('REST1')),open:G.program('ground sky',piece('TILEV'),piece('OPEN')),sun:G.program('ground sun',piece('TILEV'),piece('SUN')),
    tread:G.program('ground tread',piece('TREADV'),piece('TREADF')),lug:G.program('ground lugs',FULL,piece('LUGF')),berm:G.program('ground berms',piece('READ')+'\n'+piece('BERMV'),'void main(){}')};}
function make(){const G=R.G,n=S.n||(R.H<500?1024:R.H<700?1536:2048);if(T&&T.n===n)return;free();T={n};T.A=G.texture(n,n,'rgba16f',{layers:NP,mips:true});T.B=G.texture(n,n,'rgba8',{layers:NP,mips:true});T.C=G.texture(n>>1,n>>1,'rgba8',{layers:NP,mips:true});
  T.E=G.texture(n>>1,n>>1,'rgba16f',{layers:NP,mips:true});T.fE=EACH.map(i=>G.target([{tex:T.E,layer:i}]));T.p=G.texture(n>>1,n>>1,'rgba16f');T.fP=G.target([T.p]);T.fAB=EACH.map(i=>G.target([{tex:T.A,layer:i},{tex:T.B,layer:i}]));T.fC=EACH.map(i=>G.target([{tex:T.C,layer:i}]));T.t=G.texture(n,n,'rgba16f',{filter:'nearest'});T.u=G.texture(n,n,'rgba8',{filter:'nearest'});T.fT=G.target([T.t,T.u]);T.h=G.texture(n,n,'rgba32f',{layers:NP,filter:'nearest'});T.m=G.texture(n,n,'rgba8',{layers:NP,filter:'nearest'});T.fH=EACH.map(i=>G.target([{tex:T.h,layer:i},{tex:T.m,layer:i}]));T.Z=G.texture(n,n,'r8',{layers:NP,mips:true});T.fZ=EACH.map(i=>G.target([{tex:T.Z,layer:i}]));T.fHo=EACH.map(i=>G.target([{tex:T.h,layer:i}]));T.r=G.texture(n,n,'rgba32f',{filter:'nearest'});T.s=G.texture(n,n,'rgba32f',{filter:'nearest'});T.fR=G.target([T.r]);T.fS=G.target([T.s]);
  if(!tv){tv=gl.createVertexArray();tb=gl.createBuffer();gl.bindVertexArray(tv);gl.bindBuffer(gl.ARRAY_BUFFER,tb);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);gl.vertexAttribDivisor(0,1);gl.bindVertexArray(null);}key='';}
function free(){if(!T)return;const G=R.G;for(const k in T){const q=T[k];if(Array.isArray(q))q.forEach(G.delTarget);else if(q&&q.fb)G.delTarget(q);else if(q&&q.t)G.del(q);}T=null;live=false;}
/* the tread of the film's tyre, rolled out flat, once; without the models the game's own print */
function tread(){const F=typeof MODELS!=='undefined'&&MODELS.S.F['truck-wheel'],p=F&&F.part.tyre,id=p?'film':'game';if(trd&&trd.id===id)return;const G=R.G;if(trd)G.del(trd);trd=G.texture(4096,512,'r16f',{mips:true,wrap:'repeat'});trd.id=id;const f=G.target([trd]);G.bind(f);gl.disable(gl.CULL_FACE);gl.disable(gl.BLEND);
  if(p){const d=G.texture(4096,512,'depth24',{filter:'nearest'}),fd=G.target([trd],d);G.bind(fd);gl.clearColor(.2,0,0,1);gl.clearDepth(1);gl.depthMask(true);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LESS);G.use(P.tread);trdR=Math.max(p.mx[0],-p.mn[0]);G.uni(P.tread,'uMn',p.mn);G.uni(P.tread,'uSz',p.sz);G.uni(P.tread,'uR',trdR);gl.bindVertexArray(p.vao);
    /* (a triangle over the seam is torn across the whole picture: thrown out there, and drawn whole in a second go, a turn further on) */for(const s of [0,1,-1]){G.uni(P.tread,'uShift',s);gl.drawElements(gl.TRIANGLES,p.n[0]*3,gl.UNSIGNED_INT,0);}gl.bindVertexArray(null);G.delTarget(fd);G.del(d);}
  else{gl.disable(gl.DEPTH_TEST);gl.depthMask(false);G.use(P.lug);G.fullscreen();}
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,trd.t);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.generateMipmap(gl.TEXTURE_2D);G.delTarget(f);gl.depthMask(true);}
/* ---------- where the plates lie ---------- */
function place(s){const e=s.cam.pos,f=s.cam.fwd,E=[e[0]+RO[0],e[1]+RO[1],e[2]+RO[2]];let g=mlHeight(E[0],E[2]);if(!Number.isFinite(g))return false;const w=mlWL(E[0],E[2]);const top=Math.max(g,w>-90?w+MLS.h0:g),h=Math.max(E[1]-top,.03),hf=s.cam.fov/2,lh=Math.hypot(f[0],f[2])||1e-6,dn=Math.atan2(-f[1],lh);
  if(h>14)return false;
  /* the nearest ground in the picture, and how wide a dot of the film is there */const a=Math.min(dn+hf,1.45),near=a>.01?h/Math.sin(a):30,foot=a>.01?h/Math.tan(a):30,px=near*2*Math.tan(hf)/R.H*S.sharp,t0=Math.max(.0004,Math.min(.008,Math.pow(2,Math.round(Math.log2(px)*4)/4))),hit=dn>.02?h/Math.tan(dn):1e9,n=T.n;
  {const k=2*Math.tan(hf)/R.H*S.sharp;GE.set([E[0]-RO[0],E[2]-RO[2],h,k]);}K[0]=Math.round(top*8)/8-RO[1];K[1]=1;K[2]=S.fine;K[3]=t0;S.t0=t0;S.near=near;
  for(let l=0;l<NP;l++){const t=t0*STEPS**l,W=t*n,r=W/2-32*t,d=Math.min(hit,foot+r*.58),cx=E[0]+f[0]/lh*d,cz=E[2]+f[2]/lh*d,st=32*t,ox=Math.round((cx-W/2)/st)*st,oz=Math.round((cz-W/2)/st)*st;GF.set([cx-RO[0],cz-RO[2],W/2-32*t,Math.max(.0004,Math.min(.008,px))*1.1],l*4);O.set([ox-RO[0],oz-RO[2],1/W,t],l*4);M.set([cx-RO[0],cz-RO[2],r-32*t,1-Math.max(0,Math.min(1,(h-8)/6))],l*4);}
  return true;}
/* the tiles that are looked at, and a rim round them for what throws its shade into the picture */
const mn=[0,0,0],mx=[0,0,0];
function tiles(l,F){const N=S.tiles,L=[],t=O[l*4+3]*T.n/N,m=[.16,.35,.8,1.6][l],y=K[0]+RO[1];for(let j=0;j<N;j++)for(let i=0;i<N;i++){mn[0]=O[l*4]+RO[0]+i*t-m;mx[0]=mn[0]+t+2*m;mn[2]=O[l*4+1]+RO[2]+j*t-m;mx[2]=mn[2]+t+2*m;const h=mlHeight(mn[0]+m+t/2,mn[2]+m+t/2),q=Number.isFinite(h)?h:y;mn[1]=q-.35-t*.4;mx[1]=Math.max(q,y)+.35+t*.4;if(boxVisible(F,mn,mx))L.push(i,j);}return new Float32Array(L);}
/* the wheels, for the soil under them: the middle, how round; the way of the axle, half its width, how far the tyre is pressed in */
function wheels(){WH.fill(0);const t=GAME.car;if(!t)return;const L=typeof MODELS!=='undefined'&&MODELS.mine(t)?MODELS.truckAt(t).L:null;t.wheels.forEach((w,i)=>{if(i>3)return;const q=wheelAt(t,w,i,L);WH.set([q.m[0],q.m[2],q.m[1],q.R,q.e[0],q.e[2],q.hw,q.give],i*8);});}
function wheelAt(t,w,i,L){const hw=(w.front?t.c.tyreW:t.c.tyreWR)*.5;if(L){const y=L.find(q=>q.how===3&&q.w===i);if(y){const e=y.C,l=Math.hypot(e[0],e[2])||1;return {m:[y.B[0],y.B[1],y.B[2]],e:[e[0]/l,0,e[2]/l],R:w.R,hw:Math.max(y.p.mx[2],-y.p.mn[2])*w.R/Math.max(y.p.mx[0],-y.p.mn[0]),give:y.B[3]};}}
  const M=t.M,p=[w.hp[0],w.hp[1]-w.len,w.hp[2]],m=XYZ.map(k=>t.p[k]-RO[k]+M[k*3]*p[0]+M[k*3+1]*p[1]+M[k*3+2]*p[2]),f=w.f,l=Math.hypot(f[0],f[2])||1;return {m,e:[-f[2]/l,0,f[0]/l],R:w.R,hw,give:0};}
/* the waves the game has worked out round the truck, as a picture of heights; and the bands TRAIL paints (churn, the blue), seen from above */
let rp=null;const uRq=new Float32Array(4),uGc=new Float32Array(4),WV=new Float32Array(16),Mg=new Float32Array(16),UG={};
function waves(){const q=MLRP;uRq.fill(0);if(q.on&&q.h&&q.quiet<4&&Math.abs(q.lv)<9){if(!rp||rp.w!==q.n){if(rp)R.G.del(rp);rp=R.G.texture(q.n,q.n,'r32f',{filter:'nearest'});}R.G.upload(rp,q.h);uRq.set([q.ox-RO[0],q.oz-RO[2],1/q.dx,1]);}
  WV.fill(0);const t=GAME.car;t.wheels.forEach((w,i)=>{if(i<4&&w.v)WV.set([w.v[0],w.v[2],0,0],i*4);else if(i<4)WV.set([t.v[0],t.v[2],0,0],i*4);});}
function bands(U,l){const W=T.n*O[l*4+3],n=T.n>>1;Mg.fill(0);Mg[0]=Mg[9]=2/W;Mg[6]=-1/60;Mg[12]=-1-O[l*4]*2/W;Mg[13]=-1-O[l*4+1]*2/W;Mg[14]=K[0]/60;Mg[15]=1;Object.assign(UG,U,{uVP:Mg,uVPnj:Mg,uPrevVP:Mg,uCam:[O[l*4]+W/2,K[0]+1.2,O[l*4+1]+W/2],uRes:[n,n]});
  R.G.bind(T.fP);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);if(S.tracks!==false)TRAIL.paint(UG,n,n,SHEET.glow);gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.disable(gl.BLEND);gl.depthMask(false);}
/* is any of these tiles under water, or nearly */
const wetAt=(l,L)=>{const t=O[l*4+3]*T.n/S.tiles;for(let i=0;i<L.length;i+=2){const x=O[l*4]+RO[0]+(L[i]+.5)*t,z=O[l*4+1]+RO[2]+(L[i+1]+.5)*t,w=mlWL(x,z);if(w>-90&&mlHeight(x,z)-MLS.h0-w<.25+t*.3)return true;}return false;};
const uGr=new Float32Array(4),uK=new Float32Array(4),uGo=new Float32Array(4);
function tile(p,L,fb){R.G.bind(fb);R.G.uni(p,'uGt',S.tiles);gl.bindVertexArray(tv);gl.bindBuffer(gl.ARRAY_BUFFER,tb);gl.bufferData(gl.ARRAY_BUFFER,L,gl.STREAM_DRAW);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,L.length/2);GLC.n++;}
const V4={uGr,uRq,uGc,uWh:WH,uWv:WV,uGf:GF,uGe:GE};
/* where the wheels stood when the plates were last made; since then they went on by more than so much: the tiles round them are made again */
const at=new Float64Array(3),STEP=.04,went=()=>{const t=GAME.car;return Math.hypot(t.p[0]-at[0],t.p[1]-at[1],t.p[2]-at[2])>STEP;};
const by=(l,L,o,r)=>{const t=O[l*4+3]*T.n/S.tiles,Q=[];for(let i=0;i<L.length;i+=2){const x=O[l*4]+(L[i]+.5)*t,z=O[l*4+1]+(L[i+1]+.5)*t;for(let k=0;k<4;k++){if(WH[k*8+3]<=0)continue;const a=WH[k*8],b=WH[k*8+1],ox=o[k*8],oz=o[k*8+1],dx=ox-a,dz=oz-b,f=Math.max(0,Math.min(1,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz+1e-9))),q=Math.max(Math.abs(x-a-dx*f),Math.abs(z-b-dz*f));if(q<r+t*.5){Q.push(L[i],L[i+1]);break;}}}return new Float32Array(Q);};
const lays=[],old=new Float32Array(32),SU=new Float32Array(4);
/* the middle of the sun's disc and half its width, or of the glow that stands in for it (the same sum as in light.js) */
function disc(){const d=SKY.sun,C=CLOCK.now||{e:90},k=C.moon?+(C.soft<.004):Math.max(0,Math.min(1,(C.e+.3)/1.1)),a=.00465*(SET.sun||1),l=Math.hypot(d[0],d[2])||1;SU.set([d[0]/l,d[2]/l,Math.atan2(Math.max(d[1],.012),l),k<1?Math.exp(Math.log(Math.max(C.soft||0,.16))*(1-k)+Math.log(a)*k):a]);}
/* no step steeper than its stuff can stand (REST in ground.glsl): in strides of 16, 8 ... dots, over these tiles and the ones beside them */
const wider=(L,A)=>{const N=S.tiles,h=new Uint8Array(N*N),has=new Uint8Array(N*N),Q=[];for(let i=0;i<A.length;i+=2)has[A[i+1]*N+A[i]]=1;for(let i=0;i<L.length;i+=2)for(let y=Math.max(0,L[i+1]-1);y<=Math.min(N-1,L[i+1]+1);y++)for(let x=Math.max(0,L[i]-1);x<=Math.min(N-1,L[i]+1);x++){const k=y*N+x;if(has[k]&&!h[k]){h[k]=1;Q.push(x,y);}}return new Float32Array(Q);};
function rest(l,L,A){const G=R.G,Q=wider(L,A);let a=T.fR,ta=T.r,b=T.fS,tb_=T.s;for(const f of [a,b]){G.bind(f);gl.clearBufferfv(gl.COLOR,0,[1e9,-1e9,1,1]);}G.use(P.rest0);G.uni(P.rest0,'uGl',l);G.tex(P.rest0,{uGdH:T.h,uGdN:T.m});tile(P.rest0,Q,a);
  G.use(P.rest);G.uni(P.rest,'uGo',uGo);for(let q=[16,8,4,2][l];q>=1;q/=2){G.uni(P.rest,'uSt',q);G.tex(P.rest,{uR:ta});tile(P.rest,Q,b);[a,b,ta,tb_]=[b,a,tb_,ta];}
  G.use(P.rest1);G.tex(P.rest1,{uR:ta});gl.colorMask(true,false,false,false);tile(P.rest1,L,T.fHo[l]);gl.colorMask(true,true,true,true);}
/* all: everything that is looked at; else only what the wheels have changed since the last time */
function bake(U,s,all){const G=R.G,F=all?frustum(toWorld(U.uVP)):null,texs=R.texSet();gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.disable(gl.BLEND);gl.depthMask(false);old.set(WH);wheels();at.set(GAME.car.p);if(all)S.lay=[];
  uGr[0]=((RO[0]%64)+64)%64;uGr[1]=((RO[2]%64)+64)%64;uGr[2]=K[0];const nb=SHEET.nums(),Y=TRAIL.inner(),now=MLS.clock;TRAIL.send();waves();const dr=now*.028;uGc.set([(uGr[0]-dr*.83+6400)%64,(uGr[1]-dr*.55+6400)%64,now,0]);
  const again=[];for(let l=0;l<NP;l++){if(all)lays[l]=tiles(l,F);const LL=lays[l],L=all?LL:by(l,LL,old,.95),t=T.n/S.tiles;again[l]=L;if(all)S.lay.push(LL.length/2);uGo.set([O[l*4],O[l*4+1],T.n*O[l*4+3],O[l*4+3]]);
    gl.clearColor(0,0,0,0);if(all){for(const f of [T.fAB[l],T.fC[l],T.fE[l],T.fH[l],T.fZ[l]]){G.bind(f);gl.clear(gl.COLOR_BUFFER_BIT);}}if(!L.length)continue;
    let x0=99,x1=0,y0=99,y1=0;for(let i=0;i<L.length;i+=2){x0=Math.min(x0,L[i]);x1=Math.max(x1,L[i]+1);y0=Math.min(y0,L[i+1]);y1=Math.max(y1,L[i+1]+1);}
    /* the tracks, old under new, the front wheels under the back ones */
    G.bind(T.fT);gl.enable(gl.SCISSOR_TEST);gl.scissor(x0*t,y0*t,(x1-x0)*t,(y1-y0)*t);gl.clear(gl.COLOR_BUFFER_BIT);if(S.tracks!==false){gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.bindVertexArray(Y.vao);G.use(P.trk);uK.set([now,TRAIL.KEEP,0,0]);G.uni(P.trk,'uK',uK);G.uni(P.trk,'uGo',uGo);for(const k of ['uPl','uPw','uPf'])G.uni(P.trk,k,nb[k]);G.tex(P.trk,{uTear:Y.tear,uTrd:trd});gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,Y.NN*Y.NR-1);GLC.n++;gl.disable(gl.BLEND);}gl.disable(gl.SCISSOR_TEST);
    SHEET.give(P.hgt,U,texs);G.tex(P.hgt,{uGdT:T.t,uGdU:T.u});G.uni(P.hgt,'uGo',uGo);G.uni(P.hgt,'uGr',uGr);G.uni(P.hgt,'uWh',WH);G.uni(P.hgt,'uGf',GF);G.uni(P.hgt,'uGe',GE);tile(P.hgt,L,T.fH[l]);if(S.rest!==false)rest(l,L,LL);
    G.use(P.fin);G.uni(P.fin,'uGo',uGo);G.uni(P.fin,'uGl',l);G.tex(P.fin,{uGdH:T.h,uGdN:T.m});tile(P.fin,L,T.fAB[l]);G.use(P.open);G.uni(P.open,'uGo',uGo);G.uni(P.open,'uGl',l);G.tex(P.open,{uGdH:T.h});tile(P.open,L,T.fC[l]);
    const W=all?LL:by(l,LL,old,2.),wet=wetAt(l,W);if(wet||SHEET.glow>0&&now-TRAIL.glowing<TRAIL.LEN){bands(U,l);uGc[3]=wet?1:0;G.use(P.wat);for(const k in V4)G.uni(P.wat,k,V4[k]);G.uni(P.wat,'uGo',uGo);G.uni(P.wat,'uGl',l);G.tex(P.wat,{uGdH:T.h,uGdP:T.p,uRp:rp||T.t});tile(P.wat,W,T.fE[l]);}}
  const mips=L=>{gl.bindVertexArray(null);gl.activeTexture(gl.TEXTURE0);for(const q of L){gl.bindTexture(gl.TEXTURE_2D_ARRAY,q.t);gl.generateMipmap(gl.TEXTURE_2D_ARRAY);}};mips([T.A,T.B,T.C,T.E]);
  disc();G.use(P.sun);G.uni(P.sun,'uSu',SU);G.uni(P.sun,'uGdO',O);G.uni(P.sun,'uGdM',M);G.tex(P.sun,{uGdA:T.A});for(let l=0;l<NP;l++)if(again[l].length){G.uni(P.sun,'uGl',l);uGo.set([O[l*4],O[l*4+1],T.n*O[l*4+3],O[l*4+3]]);G.uni(P.sun,'uGo',uGo);tile(P.sun,again[l],T.fZ[l]);}mips([T.Z]);gl.depthMask(true);gl.enable(gl.DEPTH_TEST);S.made++;if(!all)S.part=(S.part||0)+1;}
const blank={},timed=f=>{const t0=performance.now();f();if(S.time){const px=new Uint8Array(4);gl.bindFramebuffer(gl.FRAMEBUFFER,T.fC[NP-1].fb);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);}S.ms=Math.round(performance.now()-t0);};
const it={shadow(R,p,VP,kind,k){if(!live||!T||kind!=='sun'||k||!LIGHT.film||S.berm===false||!P||!it.on)return;const G=R.G,q=P.berm;gl.bindVertexArray(none||(none=gl.createVertexArray()));G.use(q);G.uni(q,'uVP',VP);G.uni(q,'uWh',WH);give(q,true);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,162,320);gl.bindVertexArray(null);G.use(p);},
  prepare(R,s){it.on=false;live=false;K[1]=0;if(!S.on||!LIGHT.film||!SHEET.ready||!MLS.ready||!GAME.car||showActive()||LIGHT.quick&&!S.quick){return;}if(!P)programs();make();tread();const go=R.sub&&R.sub.i&&key;if(go){K[1]=1;live=it.on=true;if(went()){timed(()=>bake(R.U,s,false));worn=true;}return;}if(!place(s)){K[1]=0;key='';return;}live=it.on=true;const k=[MLS.clock,Array.from(O).join(),SKY.sun.join(),SET.sun,RO.join(),K[0],S.v|0,GAME.car.p.join()].join('|');if(k===key&&!worn)return;key=k;worn=false;timed(()=>bake(R.U,s,true));}};
/* what the sheet's painter is given (on: not in the small pictures round the truck) */
const give=(P,on)=>{const G=R.G;if(!blank.A){blank.A=G.texture(1,1,'rgba16f',{layers:1,filter:'nearest'});blank.B=G.texture(1,1,'rgba8',{layers:1,filter:'nearest'});}K[1]=on&&live?1:0;const q=R.U&&R.U.uFLi>0&&LIGHT.film?R.U.uFLi:.5;M[7]=(q-.5)*2.2;M[11]=((q*7.236+.382)%1-.5)*2.2*(q!==.5);G.uni(P,'uGdK',K);G.uni(P,'uGdO',O);G.uni(P,'uGdM',M);const t=live&&T;G.tex(P,{uGdA:t?T.A:blank.A,uGdB:t?T.B:blank.B,uGdC:t?T.C:blank.B,uGdE:t?T.E:blank.A,uGdZ:t?T.Z:blank.B});};
const hook=()=>{if(!R.extra.includes(it))R.extra.push(it);};
const info=()=>({live,t0:S.t0,near:S.near,tiles:S.lay,ms:S.ms,made:S.made,tris:SHEET.tris,squares:SHEET.squares,err:S.err});
const now=s=>{if(!P)programs();make();tread();if(!place(s))return false;live=true;bake(R.U,s,true);return true;};
return Object.assign(S,{S,SRC:piece,now,bake,live:()=>live,far,sees,box,give,hook,info,programs,it,free,again:()=>{key='';},T:()=>T,trd:()=>trd,redo:()=>{for(const k in P)drop(P[k]);P=null;key='';}});})();
//@SET
SET.load.push(async()=>{GROUND.hook();
  /* a moment is only gone to when the truck is complete (what is still being worked out for it goes in here, not by and by with the pictures): so it looks the same in every page and however many
     pictures were drawn before. What never comes is waited for once, for a minute and a half */
  const at=SET.at;let gave=false;SET.at=async T=>{for(let i=0,q=0;i<3600&&q<2&&!gave;i++){TRUCKS.all();q=TRUCKS.wants()?0:q+1;await new Promise(r=>setTimeout(r,25));if(i===3599)gave=true;}return at(T);};});
