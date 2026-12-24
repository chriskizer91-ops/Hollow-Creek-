import json,base64
D='trk/'
def apply(r,S):
    r("Redline County · Hollow Creek · 7","Redline County · Hollow Creek · 8")
    # =============== 1. no more looking for the old town's pavements under every plot of plants
    r("  if(Math.abs(x0+8)<560&&Math.abs(z0+8)<560){","  if(Math.abs(x0+8)<560&&Math.abs(z0+8)<560&&!(MLS.ready&&!MLS.off&&x0>MLS.x0+1&&z0>MLS.z0+1&&x0+16<MLS.x0+MLS.WS-1&&z0+16<MLS.z0+MLS.WS-1)){")

    # =============== 2. the big spray: only what shows is drawn, on eight-sided cards (a square's corners were empty); a lot of it at once
    # is drawn on the phone at the 3D picture's own size, and follows the automatic resolution
    r("function hcsDraw(){const S=HCS,","function hcsDraw(){const S=HCS;S.nd=0;S.area=0;if(!S.n)return 0;const pw=GFX.level==='mobile'||GFX.level==='low',am=pw?.02:.008,vp=R.U.uVPnj,pj=Math.hypot(vp[0],vp[4],vp[8])*Math.hypot(vp[1],vp[5],vp[9]);let m=0;const ")
    r("  for(let i=0;i<S.n;i++){const o=i*18,q=i*12,f=P[o+6]/P[o+7]","  for(let i=0;i<S.n;i++){const o=i*18,q=m*12,f=P[o+6]/P[o+7]")
    r("    B[q+11]*=k;}\n  if(!S.mesh)S.mesh=makeMesh({pos:new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,-1,0,1,1,0,-1,1,0]),nrm:new Float32Array(18),col:new Float32Array(24)});\n  setInst(S.mesh,B.subarray(0,S.n*12));drawMeshI(S.mesh);return S.n;}",
      """    B[q+11]*=k;if(B[q+11]<am||d<-1.5)continue;m++;const e=B[q+4]/Math.max(d,.5);S.area+=Math.min(1.5,.83*e*e*(1+B[q+6])*pj);}
  S.nd=m;return m;}
function hcsPut(){const S=HCS;if(!S.nd)return;
  if(!S.mesh){const p=[],k=1/Math.cos(PI/8);for(let i=1;i<7;i++)for(const j of [0,i,i+1]){const a=(j+.5)*PI/4;p.push(Math.cos(a)*k,Math.sin(a)*k,0);}S.mesh=makeMesh({pos:new Float32Array(p),nrm:new Float32Array(54),col:new Float32Array(72)});}
  setInst(S.mesh,S.B.subarray(0,S.nd*12));drawMeshI(S.mesh);}
/* the small target for a lot of spray at once, and the pass that lays it over the picture */
const HCSL={on:false,t:null,fb:null,P:null,w:0,h:0,tx:{uSrc:null}};
function hcsFit(R){const L=HCSL,G=R.G;if(GFX.level!=='mobile'||!R.iw||L.w===R.iw&&L.h===R.ih)return;if(L.t){G.del(L.t);G.delTarget(L.fb);}L.w=R.iw;L.h=R.ih;L.t=G.texture(L.w,L.h,'rgba16f');L.fb=G.target([L.t]);}
function hcsLow(R){const L=HCSL,a=HCS.area;L.on=GFX.level==='mobile'&&(L.on?a>1.2:a>2.4);if(!L.on)return false;const G=R.G;
  hcsFit(R);
  return true;}""")
    r("    if(!n&&!ns&&!HCS.n)return;","    const nh=hcsDraw(),lo=nh>0&&hcsLow(R);if(!n&&!ns&&!nh)return;")
    r("    this.ores[0]=R.W;this.ores[1]=R.H;G.uni(P,'uOutRes',this.ores);const B=R.camBasis;G.uni(P,'uRt',B.r);G.uni(P,'uUp',B.up);","""    const B=R.camBasis;G.uni(P,'uRt',B.r);G.uni(P,'uUp',B.up);
    if(lo){this.ores[0]=R.iw;this.ores[1]=R.ih;G.uni(P,'uOutRes',this.ores);G.bind(HCSL.fb);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);hcsPut();G.bind(R.mbFB);}
    this.ores[0]=R.W;this.ores[1]=R.H;G.uni(P,'uOutRes',this.ores);""")
    r("    if(n)drawMeshI(PUFF_MESH);hcsDraw();gl.bindVertexArray(null);","    if(n)drawMeshI(PUFF_MESH);if(nh&&!lo)hcsPut();\n    if(lo){const Q=G.use(HCSL.P);HCSL.tx.uSrc=HCSL.t;G.tex(Q,HCSL.tx);G.fullscreen();}gl.bindVertexArray(null);")

    r("init(){if(P_PUFF)return;","init(){if(P_PUFF)return;R.onSize=hcsFit;hcsFit(R);HCSL.P="+"R.G.program('spraylay','out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.0-1.0,1.0,1.0);}','in vec2 vT;out vec4 o;uniform sampler2D uSrc;void main(){o=textureLod(uSrc,vT,0.);if(o.a<.002)discard;}')"+";")

    # =============== 3. the water's copy of the picture under it: only when some of that water is in view
    r("   img:null,mud:null,copies:0,draws:0};","   img:null,mud:null,copies:0,draws:0,box:[]};")
    r(" H.x=x0;H.z=z0;H.dirty=true;H.near=false;"," H.x=x0;H.z=z0;H.dirty=true;H.near=false;const BX=H.box;BX.length=0;")
    r("Math.abs(pz-z0-72)<47)H.near=true;","Math.abs(pz-z0-72)<47){H.near=true;const bk=(j>>3)*12+(a>>3),y=L.cW[k]+L.h0;let b=BX[bk];if(!b)b=BX[bk]=[[px,y,pz],[px,y,pz]];const p=b[0],q=b[1];p[0]=Math.min(p[0],px);p[1]=Math.min(p[1],y);p[2]=Math.min(p[2],pz);q[0]=Math.max(q[0],px);q[1]=Math.max(q[1],y);q[2]=Math.max(q[2],pz);}")
    r("function hcBindWater(){","""function hcWaterSeen(){const c=CAM.last;if(!c||!c.VPw)return true;const F=frustum(c.VPw),A=HCWS0,B=HCWS1;for(const b of HCstream.box){if(!b)continue;for(let i=0;i<3;i++){const e=i===1?1.2:2.6;A[i]=b[0][i]-e;B[i]=b[1][i]+e;}if(boxVisible(F,A,B))return true;}return false;}
const HCWS0=[0,0,0],HCWS1=[0,0,0];
function hcBindWater(){""")
    r(" const cap=H.near&&Math.abs(CAM.last.eye[1]-c.p[1])<60&&!(MLS.eyeUnder>0);"," const cap=H.near&&Math.abs(CAM.last.eye[1]-c.p[1])<60&&!(MLS.eyeUnder>0)&&hcWaterSeen();")

    # =============== 4. full-screen passes tell the graphics chip that what was in their target doesn't matter
    r("    G.delTarget = (R) => {","""    /* (for a pass that writes every pixel: a phone's chip needn't read the old picture back in first) */
    G.fresh = (R) => { G.bind(R); gl.invalidateFramebuffer(gl.FRAMEBUFFER, R.bufs); };
    G.delTarget = (R) => {""")
    for t in ("this.ssrFB","this.fogFB","this.litFB","this.histFB[ho]","this.pyrFB"):
        r("      G.bind("+t+");\n      G","      G.fresh("+t+");\n      G") if S().count("      G.bind("+t+");\n      G")==1 else r("      G.bind("+t+");\n      po","      G.fresh("+t+");\n      po")
    r("        const L = this.bl[i];\n        G.bind(L.fb);\n        po.px[0] = 1 / sw;","        const L = this.bl[i];\n        G.fresh(L.fb);\n        po.px[0] = 1 / sw;")
    r("      G.bind(this.expoFB[eo]);","      G.fresh(this.expoFB[eo]);")
    r('          const t = G.texture(w, h, "rgba16f");\n          this.bl.push','          const t = G.texture(w, h, "r11g11b10f");\n          this.bl.push')
    # the nearest thing round a pixel: the middle and the four corners do
    r("    float z=texelFetch(uDepth,q,0).r;if(z<nd){nd=z;best=q;}\n  }\n  vec3 cur=sum/max(wsum,1e-4);","    if(((i+j)&1)==0){float z=texelFetch(uDepth,q,0).r;if(z<nd){nd=z;best=q;}}\n  }\n  vec3 cur=sum/max(wsum,1e-4);")

    # =============== 5. the automatic sharpness: not remade every frame, and timed from when the picture starts, not the page's own work
    r("      s = Math.round(Math.max(this.min, Math.min(this.max, s)) * 20) / 20;","      s = Math.max(this.min, Math.min(this.max, Math.round(s * 20) / 20));")
    r("        this.timer.begin();\n      }\n      this.camera(S);","      }\n      this.camera(S);")
    r("      for (const h of this.extra) h.prepare && h.prepare(this, S);\n      this.shadowPass(S);","      for (const h of this.extra) h.prepare && h.prepare(this, S);\n      if (this.timer) this.timer.begin();\n      this.shadowPass(S);")
    # the woods simplified when it runs slow: not for a splash, and given back when there's room again
    r("const HCSELF={step:0,t:0,k:1,wait:6,fps:0,sc:0};","""const HCSELF={step:0,t:0,k:1,wait:6,fps:0,sc:0,up:0,q:null,b:null,lock:0,upAt:-1e9};
function hcTuneSet(n){const q=GFX.q,H=HCSELF;if(H.q!==q||!H.b){H.q=q;H.b=[q.treeHero||0,q.treeFull,q.treeNear,q.propD,BUDGET.treeNear,BUDGET.treeD,BUDGET.shadowD];}const b=H.b;
  q.treeHero=n>1?0:n?b[0]*.6:b[0];q.treeFull=b[1]*Math.pow(.72,n);q.treeNear=b[2]*Math.pow(.74,n);q.propD=b[3]*Math.pow(.82,Math.max(0,n-1));BUDGET.treeNear=n?q.treeNear:b[4];BUDGET.treeD=b[5]*(n?.92*Math.pow(.8,n-1):1);BUDGET.shadowD=b[6]*Math.pow(.72,n);H.k=Math.pow(.82,n);H.step=n;}""")
    r("  if(HCSELF.wait>0){HCSELF.wait-=dt;return;}if(HCSELF.step>=3)return;const low=","  if(HCSELF.q&&HCSELF.q!==GFX.q){HCSELF.q=HCSELF.b=null;HCSELF.step=0;HCSELF.k=1;}HCSELF.lock-=dt;if(HCSELF.wait>0){HCSELF.wait-=dt;return;}if(HCS.area>2)return;\n  if(HCSELF.step>0){HCSELF.up=RESO.scale>=RESO.max-.001&&f>=RESO.target*.93?HCSELF.up+dt:0;if(HCSELF.up>30&&HCSELF.lock<=0){HCSELF.up=0;HCSELF.wait=5;HCSELF.upAt=APP.t;hcTuneSet(HCSELF.step-1);return;}}\n  if(HCSELF.step>=3)return;const low=")
    r("HCSELF.t=0;HCSELF.wait=5;HCSELF.step++;const q=GFX.q,n=HCSELF.step;\n  q.treeHero=n>1?0:(q.treeHero||0)*.6;q.treeFull*=.72;q.treeNear*=.74;q.propD*=n>1?.82:1;BUDGET.treeNear=q.treeNear;BUDGET.treeD*=n>1?.8:.92;BUDGET.shadowD*=.72;HCSELF.k*=.82;}",
      "HCSELF.t=0;HCSELF.wait=5;if(APP.t-HCSELF.upAt<90)HCSELF.lock=240;hcTuneSet(HCSELF.step+1);}")

    # =============== 6. the phone's truck: a light copy of itself for its shadow, a thinner one once it's a few metres off (same points,
    # shorter lists), and no 790,000-triangle Studio truck on a phone except in the bay
    lod='const HC_LOD={'+','.join(k+':['+json.dumps(json.load(open(D+k+'.lodj')),separators=(',',':'))+',"'+base64.b64encode(open(D+k+'.lod','rb').read()).decode()+'"]' for k in ('crawler','stock'))+'};\n'
    r("async function hcLowMake(k){",lod+"""/* the same points drawn by a shorter list (0: only where they are, for a shadow) */
function hcAlt(m,idx,all){if(m.oom||!m.bufs)return null;const vao=gl.createVertexArray();gl.bindVertexArray(vao);[3,3,4,1].forEach((n,i)=>{if(i&&!all)return;gl.bindBuffer(gl.ARRAY_BUFFER,m.bufs[i]);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,0,0);});
  const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,idx,gl.STATIC_DRAW);gl.bindVertexArray(null);return {vao,bufs:[],ib,it:gl.UNSIGNED_INT,n:idx.length,inst:null,ni:0};}
async function hcLodMake(k,S){const [J,b64]=HC_LOD[k],z=await(await fetch('data:application/octet-stream;base64,'+b64)).blob(),B=new Uint8Array(await new Response(z.stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());
  const sh={tris:0},far={tris:0},dec=q=>{const o=new Uint8Array(q[2]*4);HC_MO.decodeIndexBuffer(o,q[2],4,B.subarray(q[0],q[0]+q[1]));return new Uint32Array(o.buffer);};
  for(const n in J){const m=n==='wheel'||n==='brake'?4:1;if(J[n].s){sh[n]=hcAlt(S[n],dec(J[n].s),false);sh.tris+=J[n].s[2]/3*m;}far[n]=hcAlt(S[n],dec(J[n].f),true);far.tris+=J[n].f[2]/3*m;if(J[n].s&&!sh[n]||!far[n])return;await new Promise(r=>setTimeout(r,0));}
  for(const q of [sh,far])Object.assign(q,{alt:true,wheelR:q.wheel,brakeR:q.brake,pitch:S.pitch,R:S.R,Rr:S.Rr,fx:S.fx,tips:S.tips});S.sh=sh;S.far=far;}
/* which list: the shadow's; the thin one when its 5 mm would be under two thirds of a dot */
function hcLodOf(t,S,depth){if(!S.low||HCLODOFF.on)return S;if(depth)return S.sh||S;if(!S.far)return S;const U=R.U,c=U.uCam,v=U.uVPnj,d=Math.hypot(t.p[0]-RO[0]-c[0],t.p[1]-RO[1]-c[1],t.p[2]-RO[2]-c[2])-2.2;
  return d>1.5&&.005*Math.hypot(v[1],v[5],v[9])*R.ih*.5/d<.66?S.far:S;}
const HCLODOFF={on:false};
async function hcLowMake(k){""")
    r("  HCLOW[k].S=S;}\nfunction hcLow(i)","  HCLOW[k].S=S;hcLodMake(k,S).catch(e=>console.warn('truck lod',e));}\nfunction hcLow(i)")
    r("const Q=HCLOW[o].S;for(const nm of ['body','bodyG','hood','wheel','brake'])if(Q[nm])freeMesh(Q[nm]);delete HCLOW[o];}","const Q=HCLOW[o].S;for(const L of [Q.sh,Q.far,Q])for(const nm of ['body','bodyG','hood','wheel','brake'])if(L&&L[nm])freeMesh(L[nm]);delete HCLOW[o];}")
    r("function drawS2World(t,v,dirt,depth,S){\n","function drawS2World(t,v,dirt,depth,S){S=hcLodOf(t,S,depth);\n")
    r("if(GAME.state==='drive'&&!rcS2Drive())return null;return MLT_S2F(i);};","""if(GAME.state==='drive'&&!rcS2Drive())return null;
  if(hcNoS2()){if(!SHOW.full||hcCover())return hcLow(i);const k=s2Key(i);return MLT_S2F(i)||(k&&!DYB.err[k]?hcLow(i):null);}return MLT_S2F(i);};
/* a phone has its own truck for the road, the title and the garage: the Studio one (73 MB) is made when the bay is opened and let go after */
const hcCover=()=>{const e=document.getElementById('mlTitle');return !!e&&!e.hidden&&e.isConnected&&e.style.display!=='none';};
const hcNoS2=()=>GFX.level==='mobile'&&RC.s2!=='on';
function hcS2Drop(){if(!hcNoS2()||SHOW.full)return;for(const [k,Q] of DYB.S2){const seen=new Set();for(const nm of ['body','bodyG','hood','hoodG','liner','engine','wheel','wheelR','brake','brakeR'])if(Q[nm]&&!seen.has(Q[nm])){seen.add(Q[nm]);freeMesh(Q[nm]);}DYB.S2.delete(k);}DYB.order.length=0;DYB.want=null;}""")
    r("  s2Badge();s2Pump();\n}","  if(hcNoS2()&&!SHOW.full)hcS2Drop();\n  s2Badge();s2Pump();\n}")
    r("  SHOW.dockTop=undefined;showChart();\n","  SHOW.dockTop=undefined;showChart();if(!on)hcS2Drop();\n")
    r("  const ha=sstep(0,1,hoodA);let Mh=Mb;\n  if(ha>0){const [hx,hy]=S.hinge;","  const ha=S.low?0:sstep(0,1,hoodA);let Mh=Mb;\n  if(ha>0){const [hx,hy]=S.hinge;")

    # =============== 7. new ground is worked out ahead of the truck, by the worker that makes the land
    r("`onmessage=e=>{const q=e.data,t0=performance.now();let r;\n","""`onmessage=e=>{const q=e.data,t0=performance.now();let r;
  if(q.k==='b'){const n=q.n,h=new Float32Array(n*n),wl=new Float32Array(n*n),td=new Float32Array(n*n),Z={};for(let j=0;j<n;j++)for(let i=0;i<n;i++){const k=j*n+i;G.mlZone(q.x0+(q.bi*n+i+.5)*q.bc-q.ax,q.z0+(q.bj*n+j+.5)*q.bc-q.az,Z);h[k]=Z.h;wl[k]=Z.wl;td[k]=Math.min(4,Z.trail);}
    postMessage({blk:q.key,h,wl,td},[h.buffer,wl.buffer,td.buffer]);return;}
""")
    r("  w.onmessage=e=>WORLD.inbox.push(e.data);","  w.onmessage=e=>{const m=e.data;if(m.blk!==undefined){MLS.bq&&MLS.bq.delete(m.blk);if(!MLS.blocks.has(m.blk)){MLS.blocks.set(m.blk,{h:m.h,wl:m.wl,td:m.td});MLS.bmade=(MLS.bmade||0)+1;}return;}WORLD.inbox.push(m);};")
    r("  WORLD.worker=null;WORLD.mode='main thread';\n  /* whatever","  WORLD.worker=null;WORLD.mode='main thread';if(MLS.bq)MLS.bq.clear();\n  /* whatever")
    r("function mlWindow(){const c=GAME.car;if(!c)return;","""function mlAhead(c){const w=WORLD.worker;if(!w)return;const Q=MLS.bq||(MLS.bq=new Set()),s=MLS.BN*MLS.BC,A=WG.mlA,go=(x,z,r)=>{const ci=Math.floor((x-MLS.x0)/s),cj=Math.floor((z-MLS.z0)/s);
    for(let q=0;q<=r;q++)for(let j=cj-q;j<=cj+q;j++)for(let i=ci-q;i<=ci+q;i++){if(Math.max(Math.abs(i-ci),Math.abs(j-cj))!==q||i<0||j<0||i>=MLS.NB||j>=MLS.NB)continue;const key=j*MLS.NB+i;if(MLS.blocks.has(key)||Q.has(key)||Q.size>=8)continue;Q.add(key);
      w.postMessage({k:'b',key,bi:i,bj:j,n:MLS.BN,bc:MLS.BC,x0:MLS.x0,z0:MLS.z0,ax:A.x,az:A.z});}};
  const v=c.v;go(c.p[0]+v[0]*.7,c.p[2]+v[2]*.7,2);go(c.p[0]+v[0]*2.2,c.p[2]+v[2]*2.2,2);
  /* a long drive: the ground worked out far behind is let go, and past a good many squares of tracks the oldest ones a long way off */
  if((MLS.tk=(MLS.tk||0)+1)%120===0){
    if(MLS.blocks.size>420){const L=[...MLS.blocks.keys()].map(k=>[Math.hypot((k%MLS.NB+.5)*s+MLS.x0-c.p[0],(((k/MLS.NB)|0)+.5)*s+MLS.z0-c.p[2]),k]).sort((a,b)=>b[0]-a[0]);for(let i=0;i<120&&L[i][0]>260;i++)MLS.blocks.delete(L[i][1]);}
    const cap=touchy?2400:9000;if(MLS.ntile>cap){const ts=MLS.T*MLS.C,L=[];for(let q=0;q<MLS.tiles.length;q++){const t=MLS.tiles[q];if(t&&Math.hypot(MLS.x0+(t.ti+.5)*ts-c.p[0],MLS.z0+(t.tj+.5)*ts-c.p[2])>400)L.push(t);}
      L.sort((a,b)=>(a.tt||0)-(b.tt||0));for(let i=0;i<L.length&&MLS.ntile>cap*.85;i++){const t=L[i];MLS.tiles[t.tj*MLS.NT+t.ti]=null;MLS.act.delete(t);MLS.ntile--;}}}}
function mlWindow(){const c=GAME.car;if(!c)return;mlAhead(c);""")

    # =============== 8. a tyre's print sends the graphics chip the few inches it changed, not its whole five-metre square
    r("function mlDirtyT(t){MLS.up.add(t.tj*MLS.NT+t.ti);}","""function mlDirtyT(t,k){const q=t.tj*MLS.NT+t.ti;t.tt=MLS.clock;MLS.up.add(q);if(k===undefined){t.b0=0;t.b1=63;t.c0=0;t.c1=63;return;}const i=k&63,j=k>>6;
  if(!(t.b1>=t.b0)){t.b0=t.b1=i;t.c0=t.c1=j;return;}if(i<t.b0)t.b0=i;else if(i>t.b1)t.b1=i;if(j<t.c0)t.c0=j;else if(j>t.c1)t.c1=j;}""")
    r("      T.r[k]+=nh-cur;mlDirtyT(T);\n","      T.r[k]+=nh-cur;mlDirtyT(T,k);\n")
    r("T.ch[k]=Math.min(255,T.ch[k]+wt*(10+up*400));mlDirtyT(T);}}","T.ch[k]=Math.min(255,T.ch[k]+wt*(10+up*400));mlDirtyT(T,k);}}")
    r("T.cp[k]=Math.max(0,T.cp[k]-30*wt);mlDirtyT(T);}","T.cp[k]=Math.max(0,T.cp[k]-30*wt);mlDirtyT(T,k);}")
    r("T.ch[k]=Math.min(255,T.ch[k]+60);mlDirtyT(T);n++;","T.ch[k]=Math.min(255,T.ch[k]+60);mlDirtyT(T,k);n++;")
    r("T.ft[k]=now;T.fillT=now;","T.ft[k]=now;{const fi=k&63,fj=k>>6;if(!T.fr||now-T.fillT>2.8)T.fr=[fi,fi,fj,fj];else{const f=T.fr;if(fi<f[0])f[0]=fi;if(fi>f[1])f[1]=fi;if(fj<f[2])f[2]=fj;if(fj>f[3])f[3]=fj;}}T.fillT=now;")
    r("F.delete(q);if(t)MLS.up.add(q);}}","F.delete(q);if(t){const f=t.fr;if(f){mlDirtyT(t,(f[2]<<6)|f[0]);mlDirtyT(t,(f[3]<<6)|f[1]);}else mlDirtyT(t);}}}")
    r("L.sort((a,b)=>a[0]-b[0]);const rest=[...MLS.up];MLS.up.clear();for(const [,q] of L)MLS.up.add(q);","L.sort((a,b)=>a[0]-b[0]);const rest=[...MLS.up];MLS.up.clear();for(const [,q] of L){MLS.up.add(q);hcSlots[(((q/MLS.NT)|0)%(2*H))*2*H+(q%MLS.NT)%(2*H)]=-1;}")
    r("{MLS.tiles[q]=null;MLS.up.add(q);}MLS.ntile=0;","{MLS.tiles[q]=null;MLS.up.add(q);}hcSlots.fill(-1);MLS.ntile=0;")
    r("let mlUploadCap=4;const MLBC=new Map();","""let mlUploadCap=4;const MLBC=new Map();
/* one square's own ground (its height, the trails' ruts), 64 x 64 at 8 cm, from the 64 cm cells round it: the same sums as mlBase, a row at a time */
const MLQ_H=new Float32Array(100),MLQ_T=new Float32Array(100),MLQ_I=new Uint8Array(64),MLQ_A=new Float32Array(64);for(let i=0;i<64;i++){const f=(i+.5)/8-.5,k=Math.floor(f);MLQ_I[i]=k+1;MLQ_A[i]=f-k;}
function mlSquare(ti,tj){const n=64,bc=new Uint16Array(n*n*2),F=typeof Float16Array!=='undefined'?new Float16Array(bc.buffer):null,i0=ti*8-1,j0=tj*8-1,H=MLQ_H,D=MLQ_T;let any=false;
  for(let j=0;j<10;j++)for(let i=0;i<10;i++){H[j*10+i]=mlBC('h',i0+i,j0+j);if((D[j*10+i]=mlBC('td',i0+i,j0+j))<2.2)any=true;}
  for(let j=0;j<n;j++){const r=MLQ_I[j]*10,az=MLQ_A[j];for(let i=0;i<n;i++){const k=r+MLQ_I[i],ax=MLQ_A[i],a=H[k],b=H[k+1],c=H[k+10],d=H[k+11],o=(j*n+i)*2;let t=0;
      if(any){const ta=D[k],tb=D[k+1],tc=D[k+10],td=D[k+11];t=mlTrailRut(ta+(tb-ta)*ax+(tc-ta)*az+(ta-tb-tc+td)*ax*az);}
      const h=a+(b-a)*ax+(c-a)*az+(a-b-c+d)*ax*az+t;if(F){F[o]=h;F[o+1]=t;}else{bc[o]=mlHalf(h);bc[o+1]=mlHalf(t);}}}
  return bc;}""")
    r("let bc=MLBC.get(q);if(!bc){bc=new Uint16Array(n*2);for(let j=0;j<T;j++)for(let i=0;i<T;i++){const k=j*T+i;bc[k*2]=mlHalf(mlBase(x0+i*C,z0+j*C));bc[k*2+1]=mlHalf(ML_TR);}\n","let bc=MLBC.get(q);if(!bc){bc=mlSquare(ti,tj);\n")
    r("    hcSlots[(tj%(2*H))*2*H+ti%(2*H)]=q;\n","    const sl=(tj%(2*H))*2*H+ti%(2*H),part=hcSlots[sl]===q;hcSlots[sl]=q;\n")
    r("    for(let k=0;k<n;k++){const o=k*4;db[o]=bc[k*2];db[o+3]=bc[k*2+1];\n      if(t){hb[o]=mlHalf(t.r[k]);","""    let i0=0,i1=T-1,j0=0,j1=T-1;if(part&&t&&t.b1>=t.b0){i0=t.b0;i1=t.b1;j0=t.c0;j1=t.c1;}if(t){t.b0=1;t.b1=0;}
    const w=i1-i0+1,hh=j1-j0+1,HF=MLS.hF===undefined?(MLS.hF=typeof Float16Array!=='undefined'?new Float16Array(hb.buffer,hb.byteOffset,hb.length):null):MLS.hF;let o=-4;MLS.stat.cells=(MLS.stat.cells||0)+w*hh;
    for(let j=j0;j<=j1;j++)for(let k=j*T+i0,ke=j*T+i1;k<=ke;k++){o+=4;db[o]=bc[k*2];db[o+3]=bc[k*2+1];
      if(t&&HF){HF[o]=t.r[k];hb[o+1]=LU[t.ch[k]];hb[o+2]=LU[t.pr[k]];HF[o+3]=ft&&now-ft[k]<2.6&&now>=ft[k]?-1-Math.min(1,Math.max(0,(now-ft[k]-.3)/2.2)):t.wt[k];db[o+1]=DL[t.dr[k*2]];db[o+2]=DL[t.dr[k*2+1]];}
      else if(t){hb[o]=mlHalf(t.r[k]);""")
    r("gl.bindTexture(gl.TEXTURE_2D,MLS.w0);gl.texSubImage2D(gl.TEXTURE_2D,0,sx,sz,T,T,gl.RGBA,gl.HALF_FLOAT,hb);","gl.bindTexture(gl.TEXTURE_2D,MLS.w0);gl.texSubImage2D(gl.TEXTURE_2D,0,sx+i0,sz+j0,w,hh,gl.RGBA,gl.HALF_FLOAT,hb);")
    r("gl.bindTexture(gl.TEXTURE_2D,MLS.w1);gl.texSubImage2D(gl.TEXTURE_2D,0,sx,sz,T,T,gl.RGBA,gl.HALF_FLOAT,db);}","gl.bindTexture(gl.TEXTURE_2D,MLS.w1);gl.texSubImage2D(gl.TEXTURE_2D,0,sx+i0,sz+j0,w,hh,gl.RGBA,gl.HALF_FLOAT,db);}")
    r("      this.passObjects();\n    }","      this.passObjects();\n      if (this.onSize) this.onSize(this);\n    }")
