/* =====================================================================================
   SALT PAN: THE FLATS HAVE NO END. The square of 1,638 m that has soil, ruts and water used to lie still; now it goes along with the
   truck. Once the truck is more than 200 m from its middle the square takes a step of 122.88 m: a whole number of everything it is
   made of (48 cells of the layer, 24 squares of ruts, 3 blocks of fine ground, exactly once round the window on the graphics card),
   so nothing the wheels work with has to know. The strip that comes in is made by a worker, asked for before it is needed.
   A JUMP or a tow moves it all at once: home, the island's own layer is put back as it was; far out, the whole square is worked out
   roughly here and now (every fourth cell, the land there is that smooth) and then properly by the worker, nearest rows first.
   ===================================================================================== */
const FLATS=(()=>{
const F={sx:0,sz:0,n:0,/* steps from home; how often it has moved */ bx:0,bz:0,/* which cell lies at the pictures' corner */ off:[0,0],want:null,got:null,fill:null,home:null,moves:0,sync:0,isl:null},D=48,W=122.88,NEAR=200,LATE=520;
let w=null,id=0;const mod=(a,n)=>((a%n)+n)%n;
function worker(){if(w!==null)return w;w=false;if(/noworker/.test(location.hash)||WORLD.forceLocal)return w;
  const src=WORLDGEN.toString()+'\nconst G=WORLDGEN('+WSEED+');\n'+`onmessage=e=>{const q=e.data;
  if(q.k==='rows'){const r=G.mlLayerRows(q.u0,q.v0,q.CM,q.M,q.j0,q.j1);r.q=q;postMessage(r,[r.B.buffer,r.Wl.buffer,r.Mo.buffer,r.Ms.buffer,r.Gr.buffer,r.Wd.buffer,r.Tr.buffer,r.S0.buffer,r.S1.buffer]);return;}
  /* the island's own small picture: height, mud, sand, and crust (over 0) or glowing mud (under 0) */
  if(q.k==='isl'){const n=q.n,A=new Float32Array(n*n*4),o={};for(let j=0;j<n;j++)for(let i=0;i<n;i++){const k=(j*n+i)*4;G.mlZone(q.u0+(i+.5)*q.c,q.v0+(j+.5)*q.c,o);A[k]=o.h;A[k+1]=o.silt+o.clay+o.peat;A[k+2]=o.sand;A[k+3]=o.crust>=o.glow?o.crust:-o.glow;}postMessage({q,A},[A.buffer]);return;}
  if(q.k==='chart'){const n=q.n,A=new Float32Array(n*n*8),o={};for(let j=0;j<n;j++)for(let i=0;i<n;i++){const k=(j*n+i)*8,z=q.z0+(j+.5)*q.m;let x=q.x0+(i+.5)*q.m;if(z<q.T.v1+80&&Math.abs(x-q.T.u)<q.T.hw+90)x+=300;G.mlZone(x,z,o);A[k]=o.wl-o.h;A[k+1]=o.clay;A[k+2]=o.silt;A[k+3]=o.peat;A[k+4]=o.sand;A[k+5]=o.crust;A[k+6]=o.glow;A[k+7]=o.trail<4?.5:0;}postMessage({q,A},[A.buffer]);}};`;
  try{w=new Worker(URL.createObjectURL(new Blob([src],{type:'text/javascript'})));}catch(e){w=false;return w;}
  w.onmessage=e=>{const r=e.data,q=r.q;if(q.k==='isl')island(r);else if(q.k==='chart')chart(r);else if(q.n!==F.n)return;else if(q.what==='strip')F.got=r;else if(q.what==='fill')band(r);};
  w.onerror=e=>{console.warn('the flats\' worker failed; their strips are made here',e&&e.message);try{w.terminate();}catch(_){}w=false;F.want=null;if(F.fill)F.fill.sent=null;};return w;}
/* ---------- the pictures on the graphics card: rolled up, so that only what is new is sent ---------- */
function put(what,i0,j0,n,m,s0,s1){const M=MLS.NM,u=what;gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);gl.pixelStorei(gl.UNPACK_ROW_LENGTH,n);
  const cut=(a,len)=>{const p=mod(a,M),L=[];if(p+len<=M)L.push([p,0,len]);else L.push([p,0,M-p],[0,M-p,len-(M-p)]);return L;},X=cut(F.sx*D+i0-F.bx,n),Y=cut(F.sz*D+j0-F.bz,m);
  for(const [px,sx,wd] of X)for(const [py,sy,ht] of Y){gl.pixelStorei(gl.UNPACK_SKIP_PIXELS,sx);gl.pixelStorei(gl.UNPACK_SKIP_ROWS,sy);
    gl.activeTexture(gl.TEXTURE0+ML_U0+2);gl.texSubImage2D(gl.TEXTURE_2D,0,px,py,wd,ht,gl.RGBA,gl.HALF_FLOAT,s0);gl.activeTexture(gl.TEXTURE0+ML_U0+3);gl.texSubImage2D(gl.TEXTURE_2D,0,px,py,wd,ht,gl.RGBA,gl.UNSIGNED_BYTE,s1);}
  gl.pixelStorei(gl.UNPACK_ROW_LENGTH,0);gl.pixelStorei(gl.UNPACK_SKIP_PIXELS,0);gl.pixelStorei(gl.UNPACK_SKIP_ROWS,0);gl.pixelStorei(gl.UNPACK_ALIGNMENT,4);gl.activeTexture(gl.TEXTURE0);}
const ONE=['cB','cW','cMo','cG','cWd','cTr'],FROM={cB:'B',cW:'Wl',cMo:'Mo',cG:'Gr',cWd:'Wd',cTr:'Tr'};
/* some made rows (n across, m down) into the layer at cell (i0, j0), and to the pictures */
function lay(r,i0,j0,n,m){const M=MLS.NM,M2=M*M;for(const k of ONE){const A=MLS[k],B=r[FROM[k]];if(n===M)A.set(B,j0*M);else for(let j=0;j<m;j++)A.set(B.subarray(j*n,j*n+n),(j0+j)*M+i0);}
  for(let c=0;c<4;c++){const B=r.Ms.subarray(c*n*m,(c+1)*n*m);if(n===M)MLS.cM.set(B,c*M2+j0*M);else for(let j=0;j<m;j++)MLS.cM.set(B.subarray(j*n,j*n+n),c*M2+(j0+j)*M+i0);}
  put(0,i0,j0,n,m,r.S0,r.S1);}
/* ---------- everything that is counted from the square's corner, counted from the new one ---------- */
let spare=null;
function rekey(dx,dz){const NT=MLS.NT,NB=MLS.NB,tx=dx*24,tz=dz*24,old=MLS.tiles,neu=spare&&spare.length===old.length?spare.fill(null):new Array(NT*NT).fill(null),tk=q=>{const i=q%NT-tx,j=((q/NT)|0)-tz;return i<0||j<0||i>=NT||j>=NT?-1:j*NT+i;};
  for(let q=0;q<old.length;q++){const t=old[q];if(!t)continue;const k=tk(q);if(k<0){MLS.ntile--;MLS.act.delete(t);continue;}t.ti-=tx;t.tj-=tz;neu[k]=t;}MLS.tiles=neu;spare=old;
  {const B=new Map();for(const [q,b] of MLS.blocks){const i=q%NB-dx*3,j=((q/NB)|0)-dz*3;if(i>=0&&j>=0&&i<NB&&j<NB)B.set(j*NB+i,b);}MLS.blocks=B;}
  {const L=[...MLBC];MLBC.clear();for(const [q,b] of L){const k=tk(q);if(k>=0)MLBC.set(k,b);}}
  for(const n of ['up','fill']){const s=MLS[n];if(!s||!s.size)continue;const L=[...s];s.clear();for(const q of L){const k=tk(q);if(k>=0)s.add(k);}}
  for(let i=0;i<hcSlots.length;i++)if(hcSlots[i]>=0)hcSlots[i]=tk(hcSlots[i]);
  if(MLS.bq)MLS.bq.clear();if(Number.isFinite(MLS.wc[0]))MLS.wc=[MLS.wc[0]-tx,MLS.wc[1]-tz];
  F.sx+=dx;F.sz+=dz;F.n++;F.moves++;F.want=F.got=null;MLS.x0=MLS.hx0+F.sx*W;MLS.z0=MLS.hz0+F.sz*W;}
function roll(){const M=MLS.NM;F.off[0]=mod(F.sx*D-F.bx,M)/M;F.off[1]=mod(F.sz*D-F.bz,M)/M;}
/* where a strip lies once the square has gone a step (dx, dz), one of the two 0 */
const strip=(dx,dz)=>{const M=MLS.NM;return dx?{i0:dx>0?M-D:0,j0:0,n:D,m:M}:{i0:0,j0:dz>0?M-D:0,n:M,m:D};};
const corner=(sx,sz,i,j)=>[MLS.hx0+sx*W+i*MLS.CM-WG.mlA.x,MLS.hz0+sz*W+j*MLS.CM-WG.mlA.z];
function step(dx,dz,r){const M=MLS.NM,M2=M*M,s=strip(dx,dz),o=dx*D+dz*D*M;rekey(dx,dz);roll();
  const move=A=>{if(o>0)A.copyWithin(0,o);else A.copyWithin(-o,0);};for(const k of ONE)move(MLS[k]);for(let c=0;c<4;c++)move(MLS.cM.subarray(c*M2,(c+1)*M2));lay(r,s.i0,s.j0,s.n,s.m);}
/* each frame, before the window is moved */
function tick(t){if(!MLS.ready||!F.home)return;if(!F.isl&&GAME.state==='drive'&&!F.fill&&!F.want&&(F.wait=(F.wait||0)+1)>60){F.isl=1;if(worker()){w.postMessage({k:'isl',n:400,c:5.12,u0:-1024,v0:-1024});const M=RCMAP;if(!M.img)w.postMessage({k:'chart',n:M.G,m:M.m,x0:M.x0,z0:M.z0,T:{u:WG.spTest.u,v1:WG.spTest.v1,hw:WG.spTest.hw}});}}
  refine(t);const h=MLS.WS/2,ex=t.p[0]-MLS.x0-h,ez=t.p[2]-MLS.z0-h,px=ex+t.v[0]*2,pz=ez+t.v[2]*2,ax=Math.abs(px),az=Math.abs(pz);
  if(F.got){const q=F.got.q,e=q.dx?ex*q.dx:ez*q.dz;if(e>NEAR){const g=F.got;step(q.dx,q.dz,g);return;}if(e<-20)F.want=F.got=null;}
  if(!F.want&&Math.max(ax,az)>NEAR-40&&!F.fill){const dx=ax>=az?Math.sign(px):0,dz=ax>=az?0:Math.sign(pz),s=strip(dx,dz),c=corner(F.sx+dx,F.sz+dz,s.i0,s.j0);F.want={k:'rows',what:'strip',n:F.n,dx,dz,u0:c[0],v0:c[1],CM:MLS.CM,M:s.n,j0:0,j1:s.m};if(worker())w.postMessage(F.want);}
  if(Math.max(Math.abs(ex),Math.abs(ez))>(w?LATE:NEAR+60)){const x=Math.abs(ex)>=Math.abs(ez),dx=x?Math.sign(ex):0,dz=x?0:Math.sign(ez),s=strip(dx,dz),c=corner(F.sx+dx,F.sz+dz,s.i0,s.j0);const f=F.fill;F.fill=null;F.sync++;step(dx,dz,WG.mlLayerRows(c[0],c[1],MLS.CM,s.n,0,s.m));if(f)F.fill=bands(t.p[2]);}}
/* ---------- all at once ---------- */
function keep(s0,s1){const H=F.home={S0:s0,S1:s1,cM:MLS.cM.slice()};for(const k of ONE)H[k]=MLS[k].slice();MLS.hx0=MLS.x0;MLS.hz0=MLS.z0;}
function whole(s0,s1){const M=MLS.NM;F.bx=F.sx*D;F.bz=F.sz*D;roll();put(0,0,0,M,M,s0,s1);}
/* before a truck is set down at (x, z): is the square there? */
function go(x,z){if(!MLS.ready||!F.home)return;const h=MLS.WS/2,ax=x-MLS.x0-h,az=z-MLS.z0-h;if(Math.max(Math.abs(ax),Math.abs(az))<NEAR+130&&!F.fill)return;
  const cx=x-MLS.hx0-h,cz=z-MLS.hz0-h,home=Math.max(Math.abs(cx),Math.abs(cz))<600,sx=home?0:Math.round(cx/W),sz=home?0:Math.round(cz/W);if(sx===F.sx&&sz===F.sz&&!F.fill)return;
  F.fill=null;rekey(sx-F.sx,sz-F.sz);const M=MLS.NM,H=F.home;
  if(home){for(const k of ONE)MLS[k].set(H[k]);MLS.cM.set(H.cM);whole(H.S0,H.S1);return;}
  /* every fourth cell, and straight lines between */
  const q=4,n=M/q+1,c=corner(sx,sz,.5-q/2,.5-q/2),R=WG.mlLayerRows(c[0],c[1],MLS.CM*q,n,0,n),S0=new Uint16Array(M*M*4),S1=new Uint8Array(M*M*4),M2=M*M,n2=n*n;
  const up=(B,o,A,a)=>{for(let j=0;j<M;j++){const J=(j/q)|0,f=(j%q)/q;for(let i=0;i<M;i++){const I=(i/q)|0,g=(i%q)/q,k=o+J*n+I,b0=B[k]+(B[k+1]-B[k])*g,b1=B[k+n]+(B[k+n+1]-B[k+n])*g;A[a+j*M+i]=b0+(b1-b0)*f;}}};
  for(const k of ONE)up(R[FROM[k]],0,MLS[k],0);for(let v=0;v<4;v++)up(R.Ms,v*n2,MLS.cM,v*M2);
  for(let k=0;k<M2;k++){const g=MLS.cG[k],d=MLS.cWd[k];S0[k*4]=mlHalf(MLS.cB[k]);S0[k*4+1]=mlHalf(MLS.cW[k]);S0[k*4+2]=mlHalf(MLS.cMo[k]/255);S0[k*4+3]=mlHalf(g>=d?g/255:-d/255);for(let v=0;v<4;v++)S1[k*4+v]=MLS.cM[v*M2+k];}
  whole(S0,S1);F.fill=bands(z);}
function bands(z){const mid=Math.floor((z-MLS.z0)/MLS.CM/40),L=[];for(let b=0;b<MLS.NM/40;b++)L.push(b);L.sort((a,b)=>Math.abs(a-mid)-Math.abs(b-mid));return {L,sent:null};}
/* the rough square made properly, 40 rows at a time */
function refine(){const f=F.fill;if(!f||f.sent!==null)return;if(!f.L.length){F.fill=null;return;}const b=f.L.shift(),M=MLS.NM,c=corner(F.sx,F.sz,0,b*40),q={k:'rows',what:'fill',n:F.n,b,u0:c[0],v0:c[1],CM:MLS.CM,M,j0:0,j1:40};
  if(worker()){f.sent=b;w.postMessage(q);}else{const r=WG.mlLayerRows(q.u0,q.v0,q.CM,q.M,0,40);r.q=q;band(r);}}
function band(r){if(!F.fill)return;lay(r,0,r.q.b*40,MLS.NM,40);F.fill.sent=null;}
/* ---------- the island as it is seen from afar, and the chart ---------- */
function island(r){const n=r.q.n;F.islT=R.G.texture(n,n,'rgba16f',{data:null});gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,F.islT.t);gl.pixelStorei(gl.UNPACK_ALIGNMENT,4);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,n,n,gl.RGBA,gl.FLOAT,r.A);F.islAt=[r.q.u0+WG.mlA.x,r.q.v0+WG.mlA.z,1/(n*r.q.c)];}
function chart(r){const M=RCMAP,A=r.A,n=r.q.n;if(M.img)return;const I=new Uint32Array(n*n);for(let i=0;i<n*n;i++){const k=i*8;mlMapDot(A[k],A[k+1],A[k+2],A[k+3],A[k+4],A[k+5],A[k+6],A[k+7]);I[i]=pack(MLPM.r|0,MLPM.g|0,MLPM.b|0,255);}M.img=I;}
return Object.assign(F,{tick,go,keep,worker:()=>w});})();
