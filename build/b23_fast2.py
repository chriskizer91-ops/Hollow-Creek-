"""HOLLOW CREEK 11, his ask of 24 Dec 2026: "We still need to optimize for mobile and laptop more". Speed only: same map, same driving, same look."""
import re
def apply(r,S):
    r("Redline County · Hollow Creek · 10","Redline County · Hollow Creek · 11")
    r("<title>Hollow Creek 10 · Redline County</title>","<title>Hollow Creek 11 · Redline County</title>")

    # =============== 1. THE OLD TOWN'S LAMPS. 1,158 street lamps, signs and shop windows of a town that isn't on this map were still
    # shining on its ground (up to ten of them worked out for every dot of the picture near the middle of the map), and in its haze
    r("setTimeout(()=>{lgBuild();mark('lights');texLoad()","setTimeout(()=>{texLoad()")
    r("/* evaluate one light record. Types: 0 point","#ifdef NOTOWN\nconst vec4 LT0=vec4(0.);\n#endif\n/* evaluate one light record. Types: 0 point")
    r("uniform highp sampler2D uLights;uniform highp usampler2D uLGrid;uniform highp usampler2D uLList;\n","#ifndef NOTOWN\nuniform highp sampler2D uLights;uniform highp usampler2D uLGrid;uniform highp usampler2D uLList;\n#endif\n")
    r("vec4 LT(int i,int k){return texelFetch(uLights,ivec2((i*4+k)&1023,(i*4+k)>>10),0);}","#ifndef NOTOWN\nvec4 LT(int i,int k){return texelFetch(uLights,ivec2((i*4+k)&1023,(i*4+k)>>10),0);}\n#endif")
    r("vec3 clusterLights(Surf s){\n","#ifdef NOTOWN\nvec3 clusterLights(Surf s){return vec3(0.);}\n#else\nvec3 clusterLights(Surf s){\n")
    r("    c+=evalRec(s,LT(li,0),LT(li,1),LT(li,2),LT(li,3));}\n  return c*uLightsOn;\n}","    c+=evalRec(s,LT(li,0),LT(li,1),LT(li,2),LT(li,3));}\n  return c*uLightsOn;\n}\n#endif")
    r("vec3 scatterLights(vec3 X,vec3 rd){\n","#ifdef NOTOWN\nvec3 scatterLights(vec3 X,vec3 rd){return vec3(0.);}\n#else\nvec3 scatterLights(vec3 X,vec3 rd){\n")
    r("*att*hg(dot(rd,L),.35);}\n  return c*uLightsOn;\n}","*att*hg(dot(rd,L),.35);}\n  return c*uLightsOn;\n}\n#endif")
    r('''fog: P("fog", FS_VS, FOG_FS),''','''fog: P("fog", FS_VS, FOG_FS, {NOTOWN: 1}),''')
    r("function landDefs(){const d={};","function landDefs(){const d={NOTOWN:1};")
    #   (nor the glow of its streets seen from the summit at night)
    r("  if(uNight>.05&&m==40&&uMLo.w>9.){float fd=smoothstep(1800.,4200.,dist);","  if(false){float fd=smoothstep(1800.,4200.,dist);") if S().count("uNight>.05&&m==40&&uMLo.w>9.")==1 else None

    # =============== 2. THE SAME SUMS, ONCE. The haze only where there is some; a leaf's shadow worked out once, not twice
    r("  col=mix(col,fogFar(dir,dist),fogA);\n#ifndef PROBE\n  col+=rcGl","  if(fogA>.002)col=mix(col,fogFar(dir,dist),fogA);\n#ifndef PROBE\n  col+=rcGl")
    r("vec3 directAll(Surf s,vec2 px,float vd){","float gSunSh=1.;\nvec3 directAll(Surf s,vec2 px,float vd){")
    r("float sh=sunShadow(s.P,s.N,vd,px);if(sh>0.0)c+=brdfL(s,uSunDir,uSunCol*sh,.003);}\n  c+=clusterLights","float sh=sunShadow(s.P,s.N,vd,px);gSunSh=sh;if(sh>0.0)c+=brdfL(s,uSunDir,uSunCol*sh,.003);}\n  c+=clusterLights")
    r("pow(saturate(dot(-V,uSunDir)),4.)*.6*sunShadow(vP,Ng,dist,gl_FragCoord.xy);","pow(saturate(dot(-V,uSunDir)),4.)*.6*gSunSh;")

    # =============== 3. THE GRASS HAS ITS OWN PROGRAM. A tuft was drawn by the one big program that draws everything (soil, water, trucks,
    # walls); its own is the same text with the material settled when it is built, so all the rest of it drops out, and the see-through
    # parts of a tuft's picture are dropped before anything else is worked out
    r("  int m=int(vMat+.5);/* (look pass 4: a close tree's real leaves, 48.3, are shaded as the verges' plants are) */if(vMat>48.2&&vMat<48.45)m=39;","""
#ifdef TUFT
  const int m=48;
#else
  int m=int(vMat+.5);/* (look pass 4: a close tree's real leaves, 48.3, are shaded as the verges' plants are) */if(vMat>48.2&&vMat<48.45)m=39;
#endif
  """)
    r("""void main(){
  /* (a degenerate normal, as on a few""","""#ifdef TUFT
vec4 gLeaf;
#endif
void main(){
#ifdef TUFT
  {vec2 a=dFdx(vUV)*.6,b=dFdy(vUV)*.6,lf=vec2(textureSize(uRTa,0));gLeaf=textureGrad(uRTa,vUV,a*.7,b*.7);
    if(gLeaf.a<mix(.4,.20+.44*ign(gl_FragCoord.xy,uFrame),smoothstep(1.2,3.6,max(length(a*lf),length(b*lf)))))discard;}
#endif
  /* (a degenerate normal, as on a few""")
    r("  if(m==48){\n    if(dist<6.","#ifdef TUFT\n  bough=gLeaf.rgb;\n#else\n  if(m==48){\n    if(dist<6.")
    r("    bough=sampleLeaf.rgb;}\n","    bough=sampleLeaf.rgb;}\n#endif\n")
    r("  if(uHC>.5)dirty=false;\n  if(uMudLocal>.5&&(m==120","#ifndef TUFT\n  if(uHC>.5)dirty=false;\n  if(uMudLocal>.5&&(m==120")
    r("  if(uHC>.5){if(m==7||m==83)emc=","#ifndef TUFT\n  if(uHC>.5){if(m==7||m==83)emc=")
    r("uLamps*.35);}\n  /* ---------- light it ---------- */","uLamps*.35);}\n#endif\n  /* ---------- light it ---------- */")
    r("    N=normalize(N-grad*inversesqrt(1.+6.*dot(grad,grad))*(1.-smoothstep(.009,.052,gFP)));\n  }\n#endif","    N=normalize(N-grad*inversesqrt(1.+6.*dot(grad,grad))*(1.-smoothstep(.009,.052,gFP)));\n  }\n#endif\n#endif")
    r("P_LANDML.bg=true;","P_LANDML.bg=true;P_TUFT=TUFTOFF?null:G.program('landTuft',S.VS,S.FS,Object.assign({MLSOIL:1,TUFT:1},h));if(P_TUFT)P_TUFT.bg=true;")
    r("let P_LAND=null,P_LANDP=null,P_DEPTH=null,P_LANDML=null;","let P_LAND=null,P_LANDP=null,P_DEPTH=null,P_LANDML=null,P_TUFT=null;const TUFTOFF=/[?&]tuft=off/.test(location.search),TUFTU={U:null,tx:null};\nconst tuftOn=()=>P_TUFT&&P_TUFT.ready&&P_LAND===P_LANDML;")
    r("  try{landPrograms();G.finish(P_LAND);G.finish(P_LANDP);}","  if(P_TUFT)old.push(P_TUFT);P_TUFT=null;\n  try{landPrograms();G.finish(P_LAND);G.finish(P_LANDP);}")
    r("  opaque(R,U,texs){const G=R.G,P=G.use(P_LAND);gl.disable(gl.CULL_FACE);G.set(P,U);G.tex(P,texs);landUniforms(P);CUR=litOf(P);\n    const c=this.c;if(!c)return;","  opaque(R,U,texs){TUFTU.U=U;TUFTU.tx=texs;const G=R.G,P=G.use(P_LAND);gl.disable(gl.CULL_FACE);G.set(P,U);G.tex(P,texs);landUniforms(P);CUR=litOf(P);\n    const c=this.c;if(!c)return;")
    r("""  for(const l of HC_NEARFIRST)for(let v=0;v<L.cnt.length;v++){const n=L.cnt[v][l];if(!n)continue;const m=TREES.shapes[v][far?2:l]||TREES.shapes[v][1];instBind(m,L.gb[v][l],n);drawMeshI(m);tris+=m.tris*n;}
  if(P!==TREES.depth)gl.uniform1i(loc,13);
  if(u.uInst)gl.uniform1f(u.uInst,0);return tris;}""","""  const go=(l,v)=>{const n=L.cnt[v][l];if(!n)return;const m=TREES.shapes[v][far?2:l]||TREES.shapes[v][1];instBind(m,L.gb[v][l],n);drawMeshI(m);tris+=m.tris*n;},own=P===P_LANDML&&tuftOn();
  for(const l of HC_NEARFIRST)for(let v=0;v<(own?9:L.cnt.length);v++)go(l,v);
  if(P!==TREES.depth)gl.uniform1i(loc,13);
  if(u.uInst)gl.uniform1f(u.uInst,0);
  /* (the tufts, by their own program, then back to the one that was in use) */
  if(own){const G=R.G,Q=G.use(P_TUFT);G.set(Q,TUFTU.U);G.tex(Q,TUFTU.tx);landUniforms(Q);const k=CUR,w=CUR=litOf(Q);orgFor(w.u,RO[0],RO[2]);gl.uniform1f(w.u.uInst,1);
    const lq=Q.woodLoc||(Q.woodLoc=gl.getUniformLocation(Q.p,'uRTa'));gl.activeTexture(gl.TEXTURE0+22);gl.bindTexture(gl.TEXTURE_2D,TREES.atlas);gl.uniform1i(lq,22);gl.activeTexture(gl.TEXTURE0);
    for(const l of HC_NEARFIRST)for(let v=9;v<L.cnt.length;v++)go(l,v);
    CUR=k;G.use(k.P);}
  return tris;}""")
    #   (built in the background; used from the first frame it is ready)
    r("  prepare(R,S){mlVergePrepare(this.c);","  prepare(R,S){if(P_TUFT&&!P_TUFT.ready&&P_LAND===P_LANDML)tuftReady(R.G);mlVergePrepare(this.c);")
    r("const LAND={c:null,dt:1/60,tris:0,skip0:false,","""let TUFTN=0;
function tuftReady(G){if((++TUFTN&3)||performance.now()-(MLS.soilFS||0)<300)return;const par=G.ext.par;if(par){if(!gl.getProgramParameter(P_TUFT.p,par.COMPLETION_STATUS_KHR))return;}else if(performance.now()-(MLS.soilFS||0)<3000)return;
  try{G.finish(P_TUFT);}catch(e){console.warn("the tufts' own shader would not build here: "+(e&&e.message||e));P_TUFT=null;}}
const LAND={c:null,dt:1/60,tris:0,skip0:false,""")

    # =============== 4. NOISE FROM A TABLE. The patches, grain, clouds and torn edges of spray are all "value noise": four dice at the
    # corners of a cell, blended. The dice were rolled by arithmetic, some sixty to a hundred of them for a dot of ground and thirty-six
    # for every dot of every sheet of spray. Now they are looked up: one read of a small table gives all four corners. The blending is
    # the same arithmetic as before, in full precision, so nothing steps or bands. Which way is
    # faster depends on the chip, so the first start times both on a scrap of canvas and keeps the winner (?noise=maths or table: by hand)
    r("  if(RUT_SRC)return RUT_SRC;\n  const G=SL3.GLSL;\n","""  if(RUT_SRC)return RUT_SRC;
  const G=SL3.GLSL;
const NOISE_TAB=(()=>{const s=G.NOISE,cut=(t,a,b,n)=>{const i=t.indexOf(a),j=t.indexOf(b,i);if(i<0||j<0)throw new Error('noise table: '+a);return t.slice(0,i)+n+t.slice(j);};
  let t=cut(s,'float vn(vec2 p){','float fbm(vec2 p){','uniform sampler2D uNT;\\nvec4 nq(vec2 i){return texelFetch(uNT,ivec2(i)&255,0);}\\nfloat vn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);vec4 h=nq(i);vec2 m=mix(h.xz,h.yw,f.x);return mix(m.x,m.y,f.y);}\\n');
  t=cut(t,'vec3 vnd(vec2 p){','/* cellular noise: x','vec3 vnd(vec2 p){vec2 i=floor(p),f=p-i,u=f*f*(3.-2.*f),du=6.*f*(1.-f);vec4 h=nq(i);float k=h.x-h.y-h.z+h.w;\\n  return vec3(h.x+(h.y-h.x)*u.x+(h.z-h.x)*u.y+k*u.x*u.y,du*(h.yz-h.xx+k*u.yx));}\\n');return t;})();
const NOISE_T=hcNoisePick(G.NOISE,NOISE_TAB)==='table'?NOISE_TAB:G.NOISE;
""")
    r("const FS=G.FRAME+G.NOISE+G.PACK+G.LIGHTING","const FS=G.FRAME+NOISE_T+G.PACK+G.LIGHTING")
    r("const PUFF_FS=G.FRAME+G.NOISE+SL3.SOFT","const PUFF_FS=G.FRAME+NOISE_T+SL3.SOFT")
    r("const SKY_FS=G.FRAME+G.NOISE+G.PACK+SKYFN","const SKY_FS=G.FRAME+NOISE_T+G.PACK+SKYFN")
    #   the table: 256 x 256, each texel the four corners of its cell (the same dice, rolled once here); on a texture unit of its own, after the soil's four
    r("function mlBindUnits(){if(!ML_BLANK)mlBlank();","""let ML_NT=null;
function mlNoiseTab(){gl.activeTexture(gl.TEXTURE0+ML_U0+4);ML_NT=hcNoiseTex(gl);gl.activeTexture(gl.TEXTURE0);}
function mlBindUnits(){if(!ML_BLANK)mlBlank();if(!ML_NT)mlNoiseTab();""")
    r("ML_U0=Math.min(27,gl.getParameter(gl.MAX_COMBINED_TEXTURE_IMAGE_UNITS)-4);const f0=G.finish;","ML_U0=Math.min(27,gl.getParameter(gl.MAX_COMBINED_TEXTURE_IMAGE_UNITS)-5);if(!ML_NT)mlNoiseTab();const f0=G.finish;")
    r("  G.finish=P=>{const was=P.ready,r=f0(P);\n","""  G.finish=P=>{const was=P.ready,r=f0(P);
    if(!was&&P.samplers&&P.samplers.uNT!==undefined){gl.useProgram(P.p);gl.uniform1i(gl.getUniformLocation(P.p,'uNT'),ML_U0+4);P.samplers.uNT=ML_U0+4;}
""")
    r("tc=['uRTa','uRTn','uRTo'].indexOf(k),u=q>=0?","tc=['uRTa','uRTn','uRTo'].indexOf(k),u=k==='uNT'?ML_U0+4:q>=0?")
    #   the table's bytes, and the trial
    r("let RUT_SRC=null;\nfunction rutShaders(){","""let RUT_SRC=null;
let HCNT=null;const HCNP={pick:'maths',maths:0,table:0,why:''};
function hcNoiseBytes(){if(HCNT)return HCNT;const n=256,A=new Float64Array((n+1)*(n+1)),fr=x=>x-Math.floor(x),B=new Uint8Array(n*n*4);
  for(let j=0;j<=n;j++)for(let i=0;i<=n;i++){const x=i&255,y=j&255;let a=fr(x*.1031),b=fr(y*.1031),c=a;const d=a*(b+33.33)+b*(c+33.33)+c*(a+33.33);a+=d;b+=d;c+=d;A[j*(n+1)+i]=fr((a+b)*c);}
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){const k=j*(n+1)+i,o=(j*n+i)*4;B[o]=A[k]*255.999;B[o+1]=A[k+1]*255.999;B[o+2]=A[k+n+1]*255.999;B[o+3]=A[k+n+2]*255.999;}
  return HCNT=B;}
function hcNoiseTex(gl){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,256,256,0,gl.RGBA,gl.UNSIGNED_BYTE,hcNoiseBytes());
  for(const [p,v] of [[gl.TEXTURE_MIN_FILTER,gl.NEAREST],[gl.TEXTURE_MAG_FILTER,gl.NEAREST],[gl.TEXTURE_WRAP_S,gl.REPEAT],[gl.TEXTURE_WRAP_T,gl.REPEAT]])gl.texParameteri(gl.TEXTURE_2D,p,v);return t;}
/* dice by arithmetic, or looked up: both drawn on a scrap of canvas and timed, once for this device and this chip */
function hcNoisePick(maths,table){const H=HCNP,q=/[?&]noise=(maths|table)/.exec(location.search);if(q){H.why='by hand';return H.pick=q[1];}
  if(typeof document==='undefined')return H.pick;let gl=null;
  try{const c=document.createElement('canvas');c.width=c.height=256;gl=c.getContext('webgl2',{antialias:false,depth:false,powerPreference:'high-performance'});if(!gl)return H.pick;
    const dbg=gl.getExtension('WEBGL_debug_renderer_info'),id=String(dbg?gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL):'?')+'|1';
    let was=null;try{was=JSON.parse(store.get('noise','null'));}catch(e){}
    if(was&&was.id===id&&(was.pick==='maths'||was.pick==='table')){Object.assign(H,was);H.why='from before';gl.getExtension('WEBGL_lose_context')?.loseContext();return H.pick;}
    const mk=N=>{const p=gl.createProgram();for(const [t,s] of [[gl.VERTEX_SHADER,'void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(p*2.-1.,0.,1.);}'],[gl.FRAGMENT_SHADER,N+`out vec4 o;uniform float uK;void main(){vec2 p=gl_FragCoord.xy*.37+uK;vec3 s=vec3(0.);float a=0.;for(int i=0;i<12;i++){a+=vn(p);p=mat2(.8,.6,-.6,.8)*p*.71+vec2(1.7,9.2);}s=vnd(p*9.)+vnd(p*31.)+vnd(p*3.)+vnd(p*77.);o=vec4(a*.08,s*.1);}`]]){
        const h=gl.createShader(t);gl.shaderSource(h,'#version 300 es\\nprecision highp float;precision highp int;\\n'+s);gl.compileShader(h);gl.attachShader(p,h);}
      gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error('trial '+gl.getProgramInfoLog(p));return p;};
    const P=[mk(maths),mk(table)],K=P.map(p=>gl.getUniformLocation(p,'uK'));hcNoiseTex(gl);gl.bindVertexArray(gl.createVertexArray());const px=new Uint8Array(4);let n=2;
    const run=(k,n)=>{gl.useProgram(P[k]);const t=performance.now();for(let i=0;i<n;i++){gl.uniform1f(K[k],i*3.7);gl.drawArrays(gl.TRIANGLES,0,3);}gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);return (performance.now()-t)/n;};
    run(0,1);run(1,1);while(n<96&&run(0,n)*n<6)n*=2;const T=[1e9,1e9];for(let r=0;r<4;r++)for(let k=0;k<2;k++)T[k]=Math.min(T[k],run(k,n));
    H.maths=+T[0].toFixed(4);H.table=+T[1].toFixed(4);H.pick=T[1]<T[0]*.95?'table':'maths';H.why='timed';store.set('noise',JSON.stringify({id,pick:H.pick,maths:H.maths,table:H.table}));gl.getExtension('WEBGL_lose_context')?.loseContext();
  }catch(e){console.warn('noise trial',e);H.why='trial failed';}
  return H.pick;}
function rutShaders(){""")

    # =============== 5. ONE SET OF TRUCKS. The two older, painted models (8.4 MB of the file; 48 MB of pictures on a phone's graphics chip) were
    # still loaded for the other SUV and for the blink before yours is ready. Both SUVs are the same model now, whoever is in them
    i=S().index("/* THE ROCK & MUD'S PLAY MODEL, packed by"); s=S(); j=s.index("</script>",i); r(s[i:j],"")
    s=S(); i=s.index("const MLT_U8=s=>{"); j=s.index("/* the engine's truck for your SUV: its numbers"); k=s.index("/* while you drive the play truck, the Studio 2 isn't made")
    r(s[i:k],"""/* the two SUVs, whose models are the Studio's own (HC_LOWD) */
function ML_PLAY(t){if(!t||!t.build)return false;const k=t.build.kit||t.build.id;return k==='crawler'||k==='stock';}
""")
    r("window.__mlt={MLT,MLT2,ML_PLAY};","window.__mlt={ML_PLAY};")
    r("""  if(t===GAME.car&&!far){const S2=(rcS2Drive()?s2For(t.bi):null)||hcLow(t.bi);if(S2)return drawS2World(t,v,dirt,depth,S2);}""","""  if(!far&&(t===GAME.car||ML_PLAY(t))){const S2=(t===GAME.car&&rcS2Drive()?s2For(t.bi):null)||hcLow(t.bi);if(S2)return drawS2World(t,v,dirt,depth,S2);if(hcMaking(t.bi))return 0;}""")
    r("T=far?truckFar(i):truck(i);const MLP2=!far&&ML_PLAY(t);if(MLP2)T=mltT(T,t);","T=far?truckFar(i):truck(i);")
    r("gl.uniform1f(u.uPrevOn,1);if(MLP2){mltBind();mlCoatBind(t,u);}}","gl.uniform1f(u.uPrevOn,1);}")
    r("    if(!depth&&MLP2)mlTreadBind(t,w,u);\n","")
    r("  for(const o in HCLOW)if(o!==k&&touchy&&HCLOW[o].S){const Q=HCLOW[o].S;for(const L of [Q.sh,Q.far,Q])for(const nm of ['body','bodyG','hood','wheel','brake'])if(L&&L[nm])freeMesh(L[nm]);delete HCLOW[o];}\n","")
    r("  const see=!depth&&u.uSeeX&&cockOn();\n","  const see=!depth&&u.uSeeX&&t===GAME.car&&cockOn();\n")
    r("function hcLow(i){const k=s2Key(i);","/* (its model is on the way: nothing is drawn for that moment, not a stand-in) */\nconst hcMaking=i=>{const k=s2Key(i);return !!(k&&HC_LOWD[k]&&HCLOW[k]&&!HCLOW[k].bad&&typeof DecompressionStream!=='undefined');};\nfunction hcLow(i){const k=s2Key(i);")
    r("hcLowMake(k).catch(e=>{console.warn('truck',e);});return null;}","hcLowMake(k).catch(e=>{console.warn('truck',e);HCLOW[k].bad=true;});return null;}")
    r("n+=drawWorldCar(o,null,o.mlDirt||0,d>30,false)||0;","n+=drawWorldCar(o,null,o.mlDirt||0,d>60,false)||0;")

    # =============== 6. THE LAPTOP'S TRUCK. The full Studio truck (790,000 triangles) was drawn a second time every frame just for its shadow; the
    # shadow now comes from the thinned copy the phone uses (within a centimetre). And from further off than a dot can show (2 mm of
    # difference under a third of a dot: the drones, the roadside, the film cameras) the truck itself is the 218,000 one
    r("function hcLodOf(t,S,depth){if(!S.low||HCLODOFF.on)return S;if(depth)return S.sh||S;if(!S.far)return S;const U=R.U,","""function hcLodOf(t,S,depth){if(HCLODOFF.on)return S;const lo=S.low?S:hcLow(t.bi);if(!lo)return S;if(depth)return lo.sh||S;if(!lo.far)return S;const U=R.U,""")
    r("  return d>1.5&&.005*Math.hypot(v[1],v[5],v[9])*R.ih*.5/d<.66?S.far:S;}","""  const px=Math.hypot(v[1],v[5],v[9])*R.ih*.5/Math.max(d,.1);if(!S.low&&!(d>6&&.002*px<.3))return S;
  return d>1.5&&.005*px<(S.low?.66:.3)?lo.far:lo;}""")

    # =============== 7. THE SOIL SENT TO THE CHIP. At speed about ten squares of ground come into the window every frame, and each was worked out,
    # copied and sent twice, a cell at a time. A square no tyre has touched is now one ready-made block of numbers; its other half (the ruts:
    # nothing there yet) is only sent when that spot of the window isn't blank already
    s=S(); i=s.index("function mlSquare(ti,tj){"); j=s.index("function mlUpload(){",i)
    r(s[i:j],"""const MLQ_F=typeof Float16Array!=='undefined',MLQ_O=new Float32Array(64*64*4);
function mlSquare(ti,tj){const n=64,i0=ti*8-1,j0=tj*8-1,H=MLQ_H,D=MLQ_T,O=MLQ_O;let any=false,o=0;
  for(let j=0;j<10;j++)for(let i=0;i<10;i++){H[j*10+i]=mlBC('h',i0+i,j0+j);if((D[j*10+i]=mlBC('td',i0+i,j0+j))<2.2)any=true;}
  for(let j=0;j<n;j++){const r=MLQ_I[j]*10,az=MLQ_A[j];
    for(let i=0;i<n;){const k=r+MLQ_I[i],a=H[k],b=H[k+1],c=H[k+10],d=H[k+11],u=a+(c-a)*az,w=(b-a)+(a-b-c+d)*az,e=Math.min(n,i+(i<4?4:8));
      if(any){const ta=D[k],tb=D[k+1],tc=D[k+10],td=D[k+11];for(;i<e;i++,o+=4){const ax=MLQ_A[i],t=mlTrailRut(ta+(tb-ta)*ax+(tc-ta)*az+(ta-tb-tc+td)*ax*az);O[o]=u+w*ax+t;O[o+3]=t;}}
      else for(;i<e;i++,o+=4){O[o]=u+w*MLQ_A[i];O[o+3]=0;}}}
  if(MLQ_F){const F=new Float16Array(n*n*4);F.set(O);return new Uint16Array(F.buffer);}
  const bc=new Uint16Array(n*n*4);for(let q=0;q<bc.length;q+=4){bc[q]=mlHalf(O[q]);bc[q+3]=mlHalf(O[q+3]);}return bc;}
/* (which of the window's places hold no ruts at all: they needn't be sent that again) */
const hcBlank=new Uint8Array(24*24);let hcBlankT=null,hcBlankW=null;
""")
    r("""    let bc=MLBC.get(q);if(!bc){bc=mlSquare(ti,tj);
      MLBC.set(q,bc);if(MLBC.size>600)MLBC.delete(MLBC.keys().next().value);}
""","""    let bc=MLBC.get(q);if(!bc){bc=mlSquare(ti,tj);
      MLBC.set(q,bc);if(MLBC.size>300)MLBC.delete(MLBC.keys().next().value);}
    if(hcBlankT!==MLS.w0){hcBlankT=MLS.w0;hcBlank.fill(0);hcBlankW=new Uint16Array(n*4);for(let k=3;k<n*4;k+=4)hcBlankW[k]=nw;}
    if(!t){if(!hcBlank[sl]){hcBlank[sl]=1;gl.activeTexture(gl.TEXTURE0+ML_U0);gl.bindTexture(gl.TEXTURE_2D,MLS.w0);gl.texSubImage2D(gl.TEXTURE_2D,0,sx,sz,T,T,gl.RGBA,gl.HALF_FLOAT,hcBlankW);}
      gl.activeTexture(gl.TEXTURE0+ML_U0+1);gl.bindTexture(gl.TEXTURE_2D,MLS.w1);gl.texSubImage2D(gl.TEXTURE_2D,0,sx,sz,T,T,gl.RGBA,gl.HALF_FLOAT,bc);MLS.stat.cells=(MLS.stat.cells||0)+n;continue;}
    hcBlank[sl]=0;
""")
    r("db[o]=bc[k*2];db[o+3]=bc[k*2+1];","db[o]=bc[k*4];db[o+3]=bc[k*4+3];")

    # =============== 8. THE LIST OF PLANTS. Each remake walked all 120,000 grass tufts, for the shadows and the reflections too, which draw none of
    # them; a chunk whose grass is out of reach (or not wanted) is passed over whole
    r("const HC_CS=[],HC_NEARFIRST=[3,0,1,2];","""const HC_CS=[],HC_NEARFIRST=[3,0,1,2];
/* (where a chunk's grass starts in its list: the trees come first. -1 if they're mixed) */
function hcTuftAt(st){if(st.tu!==undefined)return st.tu;const T=st.trees;let i=7;while(i<T.length&&T[i]<9)i+=12;st.tu=i-7;for(;i<T.length;i+=12)if(T[i]<9){st.tu=-1;break;}return st.tu;}""")
    r("""    for(let o=0;o<T.length;o+=12){const ex=T[o]-ctr[0],ez=T[o+2]-ctr[2],d2=ex*ex+ez*ez;if(d2>md)continue;""","""    const tu=hcTuftAt(c.st),far2=dx*dx+dz*dz,end=tu>=0&&(id==='v'?far2>gr2:id==='c0'&&gr0?far2>=900:true)?tu:T.length;
    for(let o=0;o<end;o+=12){const ex=T[o]-ctr[0],ez=T[o+2]-ctr[2],d2=ex*ex+ez*ez;if(d2>md)continue;""")

    # =============== 9. THE FAR MOUNTAIN. Its sixty squares were worked out between frames for the first seconds of a drive (4 to 30 ms each, one
    # frame in three: a run of small hitches just as you set off). The world's own worker makes them now
    r("  try{r=q.k==='g'?G.genGround","  if(q.k==='r'){let r=null;try{r=G.genRange(q.tx,q.tz,q.low);}catch(err){}postMessage({rng:q,r});return;}\n  try{r=q.k==='g'?G.genGround")
    r("MLS.bmade=(MLS.bmade||0)+1;}return;}WORLD.inbox.push(m);};","MLS.bmade=(MLS.bmade||0)+1;}return;}if(m.rng){RANGE.wait=0;RANGE.got=m;return;}WORLD.inbox.push(m);};")
    r("""  if(!RANGE.todo.length||(RANGE.tick++%3)||GAME.state!=='drive')return;""","""  if(RANGE.got){const m=RANGE.got;RANGE.got=null;rangeAdd(m.rng,m.r);return;}
  if(!RANGE.todo.length||(RANGE.tick++%3)||GAME.state!=='drive'||RANGE.wait&&WORLD.worker&&performance.now()-RANGE.wait<8000)return;""")
    r("""  const q=RANGE.todo.splice(bi,1)[0];let r=null;try{r=WG.genRange(q.tx,q.tz,q.low);}catch(e){console.error(e);}
  if(!r""","""  const q=RANGE.todo.splice(bi,1)[0];if(WORLD.worker&&!q.sent){q.sent=1;RANGE.wait=performance.now();RANGE.asked=q;WORLD.worker.postMessage({k:'r',tx:q.tx,tz:q.tz,low:q.low});return;}
  let r=null;try{r=WG.genRange(q.tx,q.tz,q.low);}catch(e){console.error(e);}
  rangeAdd(q,r);}
function rangeAdd(q,r){
  if(!r""")
    r("WORLD.worker=null;WORLD.mode='main thread';if(MLS.bq)MLS.bq.clear();","WORLD.worker=null;WORLD.mode='main thread';if(RANGE.wait&&RANGE.asked)RANGE.todo.push(RANGE.asked);RANGE.wait=0;if(MLS.bq)MLS.bq.clear();")

    # =============== 10. A STEADY BEAT. Auto aims at every refresh (60 Hz), or every second one (90 Hz up). When the picture is already as soft and as
    # simple as it goes and frames still miss that beat, it drops to the next slower one, which it can hold: an even 30 feels
    # better than a wandering 42. It goes back when the chip has shown for half a minute that it would fit again
    r("const fpsDivisor=()=>APP.fpsMode==='auto'||!APP.fpsMode?(touchy&&RESO&&RESO.hz>=85?2:RESO?RESO.divFor('auto'):1):","""const HCBEAT={x:0,t:0,up:0,lock:0,at:-1e9};
const hcBeat0=()=>touchy&&RESO&&RESO.hz>=85?2:RESO?RESO.divFor('auto'):1;
function hcBeat(dt){const B=HCBEAT;if(GAME.state!=='drive'||!RESO||!RESO.enabled||HCphoto.open||GAME.hold||dt>.5||APP.fpsMode&&APP.fpsMode!=='auto'||HCS.area>2)return;B.lock-=dt;const k=hcBeat0(),f=APP.fps||0;
  if(!B.x){const bad=RESO.scale<=RESO.min+.051&&HCSELF.step>=3&&f<RESO.hz/k*.86&&RESO.hz/(k+1)>=29;B.t=bad?B.t+dt:Math.max(0,B.t-dt);if(B.t>6){B.t=0;B.up=0;B.x=1;B.at=APP.t;}return;}
  /* (the chip's time at the softest picture, by the pixels it draws now: would it fit the quicker beat with room to spare?) */
  const g=RESO.gpuSm,q=RESO.min/Math.max(RESO.scale,.1),fits=g>0&&g*(.35+.65*q*q)<1000/RESO.hz*k*.55;B.up=fits&&B.lock<=0?B.up+dt:0;if(B.up>30){if(APP.t-B.at<90)B.lock=300;B.x=0;B.t=0;B.up=0;}}
const fpsDivisor=()=>APP.fpsMode==='auto'||!APP.fpsMode?hcBeat0()+HCBEAT.x:""")
    r("function gfxWatch(dt){hcTune(dt);","function gfxWatch(dt){hcTune(dt);hcBeat(dt);")

    # =============== 11. THE SPEED TEST (Settings, one button): what this phone or laptop can do, on one card to send a picture of. Three places
    # drawn flat out at full sharpness, the parts of one of them switched off in turn (what each costs), then eight seconds of driving
    r("/* ---------- a slow frame rate at the lowest render scale: say so once ---------- */",r"""/* ---------- the speed test: Settings > Speed test ---------- */
const HCST={on:false,out:null};
function hcstCard(html,done){let e=$('hcst');if(!e){e=document.createElement('div');e.id='hcst';e.style.cssText='position:fixed;inset:0;z-index:9999;display:flex;align-items:center;justify-content:center;background:rgba(8,9,12,.62);padding:12px;box-sizing:border-box;overflow:auto';document.body.appendChild(e);}
  e.innerHTML='<div style="background:#14161b;color:#f2efe8;border-radius:14px;padding:16px 18px;width:min(430px,100%);box-sizing:border-box;font:500 14px/1.42 system-ui,sans-serif;max-height:96vh;overflow:auto">'+html+(done?'<button class="btn sm" id="hcstX" type="button" style="margin-top:12px">Close</button>':'')+'</div>';if(done)$('hcstX').addEventListener('click',()=>{e.remove();});}
async function hcSpeedTest(quick){
  if(HCST.on||!R||!GAME.car||GAME.state!=='drive')return null;if(rcRunning()||GAME.car.rt||GAME.car.mlDrowned){say('SPEED TEST: NOT IN THE MIDDLE OF THAT',2);return null;}HCST.on=true;const wait=ms=>new Promise(r=>setTimeout(r,ms)),px=new Uint8Array(4),t=GAME.car,O={ver:'11',ms:{},parts:{}};
  const was={x:t.p[0],z:t.p[2],yaw:mlvYaw(t),off:Object.assign({},DEVW.off),timer:R.timer,step:HCSELF.step,en:RESO.enabled,scale:RESO.scale,cam:APP.cam};let gone=false;APP.cam=0;CAM.cut=true;
  const say2=(s,k)=>hcstCard('<b style="font-size:17px">Speed test</b><div style="margin:8px 0 10px">'+s+'</div><div style="height:6px;border-radius:3px;background:#2b2f38"><div style="height:6px;border-radius:3px;background:#e8a33d;width:'+Math.round(k*100)+'%"></div></div><div style="margin-top:10px;opacity:.72">Leave it alone for about 30 seconds.</div>');
  /* (drawn flat out, a few frames at a time, then one dot read back: that waits until the chip has really finished) */
  const fin=()=>{R.G.bind(null,[0,0,R.canvas.width,R.canvas.height]);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);};
  const time=async ms=>{let n=4,T=0,N=0,J=0;render(1/60);fin();await wait(0);for(let b=0;T<ms||b<2;b++){const a=performance.now();for(let i=0;i<n;i++)render(1/60);J+=performance.now()-a;fin();const d=performance.now()-a;T+=d;N+=n;n=Math.max(2,Math.min(10,Math.round(90/(d/n))));await wait(0);if(quick&&b)break;}return {ms:T/N,js:J/N};};
  const go=async(id,s)=>{const q=RC_STARTS.find(a=>a.id===id).at();placeCar(q[0],q[1],q[2]);TEST_IN={steer:0,thr:0,brk:1,hb:1};GAME.hold=false;await wait(quick?500:s*1000);GAME.hold=true;};
  const flat=()=>{RESO.enabled=false;R.timer=null;if(HCSELF.b)hcTuneSet(0);R.resize(PIC.w,PIC.h,RESO.max);R.resetTAA=true;};
  try{
    O.chip=mlGpuName()||'not named';O.hz=RESO.hz;O.dpr=window.devicePixelRatio||1;O.tier=GFX.level;
    say2('Rolling Grass',.04);await go('grass',4);flat();O.res=R.iw+' × '+R.ih;await time(quick?1:900);
    let k=0;const full=await time(700);O.js=full.js;const cost=async(name,set,un)=>{say2('Rolling Grass, without '+name,.16+.07*k++);set();await time(150);const q=await time(600);un();O.parts[name]=q.ms;};
    const off=n=>[()=>{DEVW.off[n]=true;PRB.fresh=CSM.fresh=true;},()=>{DEVW.off[n]=!!was.off[n];PRB.fresh=CSM.fresh=true;}];
    await cost('the grass and trees',...off('trees'));await cost('shadows',...off('shadows'));await cost('reflections',...off('refl'));
    await cost('30% of the sharpness',()=>R.resize(PIC.w,PIC.h,RESO.max*.7),()=>R.resize(PIC.w,PIC.h,RESO.max));
    const again=await time(500);O.ms['Rolling Grass']=(full.ms+again.ms)/2;
    for(const [id,name] of [['mirror','The Mirror'],['jumps','Jump Dunes']]){say2(name,.5+.07*k++-.28);await go(id,3);flat();O.ms[name]=(await time(700)).ms;}
    /* the drive: the automatic resolution back on, straight over the grass */
    say2('Driving',.72);R.timer=was.timer;RESO.enabled=true;RESO.scale=RESO.max;RESO.gpuSm=-1;await go('grass',1.5);
    TEST_IN={steer:0,thr:.75,brk:0,hb:0};GAME.hold=false;HCST.n=0;HCST.fr=[];$('hcst').style.background='transparent';await wait(quick?1500:3000);HCST.fr=[];await wait(quick?1500:8000);const F=HCST.fr.slice(1).sort((a,b)=>b-a);HCST.fr=null;
    O.fps=F.length?1000*F.length/F.reduce((a,b)=>a+b,0):0;O.worst=F.length?F[Math.floor(F.length*.02)]:0;O.aim=RESO.hz/RESO.div;O.sharp=RESO.scale/RESO.max;O.mph=t.speed*2.237;O.gpu=R.gpuMs;O.src=R.gpuSrc;
  }catch(e){console.warn('speed test',e);O.err=String(e&&e.message||e);gone=true;}
  APP.cam=was.cam;TEST_IN=null;GAME.hold=false;R.timer=was.timer;RESO.enabled=was.en;RESO.gpuSm=-1;RESO.scale=Math.min(was.scale,RESO.max);Object.assign(DEVW.off,{trees:!!was.off.trees,shadows:!!was.off.shadows,refl:!!was.off.refl});if(was.step&&HCSELF.b)hcTuneSet(was.step);
  try{R.resize(PIC.w,PIC.h,RESO.scale);placeCar(was.x,was.z,was.yaw);}catch(e){}
  O.noise=HCNP.pick+(HCNP.table?` (${HCNP.maths} / ${HCNP.table})`:'');HCST.out=O;HCST.on=false;const f1=v=>v<100?v.toFixed(1):v.toFixed(0),row=(a,b)=>`<div style="display:flex;justify-content:space-between;gap:12px;border-top:1px solid #2b2f38;padding:4px 0"><span>${a}</span><b style="white-space:nowrap">${b}</b></div>`,g=O.ms['Rolling Grass']||0;
  hcstCard(`<b style="font-size:17px">Speed test · Hollow Creek ${O.ver}</b><div style="opacity:.72;margin:2px 0 8px">${String(O.chip).replace(/[<&]/g,'')} · ${O.hz} Hz · ${O.tier}</div>`+(gone?`<div>It stopped early: ${String(O.err).replace(/[<&]/g,'')}</div>`:
    row('Driving',`${Math.round(O.fps)} of ${Math.round(O.aim)} frames a second`)+row('Slowest frames',f1(O.worst)+' ms')+row('Sharpness while driving',Math.round(O.sharp*100)+'%')+
    `<div style="margin:10px 0 2px;opacity:.72">One frame at full sharpness (${O.res})</div>`+Object.entries(O.ms).map(([a,b])=>row(a,f1(b)+' ms')).join('')+
    '<div style="margin:10px 0 2px;opacity:.72">What it saves on the grass to go without</div>'+Object.entries(O.parts).map(([a,b])=>row(a[0].toUpperCase()+a.slice(1),f1(Math.max(0,g-b))+' ms')).join('')+
    `<div style="margin-top:8px;opacity:.72;font-size:12px">processor ${f1(O.js||0)} ms · chip ${O.gpu>0?f1(O.gpu)+' ms ('+O.src+')':'not reported'} · noise ${O.noise}</div>`)+'<div style="margin-top:8px">Send Claude a screenshot of this card.</div>',true);
  return O;}
/* ---------- a slow frame rate at the lowest render scale: say so once ---------- */""")
    r("""<p class="hint" id="sFpsHint" style="margin-top:6px"></p></section>""","""<p class="hint" id="sFpsHint" style="margin-top:6px"></p></section>
      <section><h2>Speed test</h2><button class="btn sm" id="sSpeed" type="button">Run it (about 30 seconds)</button></section>""")
    r("  $('sClear').addEventListener('click',()=>{if(","  $('sSpeed').addEventListener('click',()=>{closeMenu();setTimeout(()=>hcSpeedTest(),60);});\n  $('sClear').addEventListener('click',()=>{if(")
    r("  let dt=Math.min(.05,LAST?(ts-LAST)/1000:1/60);LAST=ts;","  if(HCST.fr&&LAST)HCST.fr.push(ts-LAST);let dt=Math.min(.05,LAST?(ts-LAST)/1000:1/60);LAST=ts;")

    # =============== 12. THE TRUCK, OUTSIDE FIRST. A third of the truck's painting was seats, floor and inner panels that the body then covered. Each
    # triangle was looked at from 360 places round the truck (truck_order.c); the ones that show most are now drawn first, so the chip turns
    # some of the hidden ones away before painting them (4 to 8% off the truck, measured). The same triangles, all of them: the same picture
    import json as _j, os as _o
    O=_j.load(open((_o.path.dirname(_o.path.abspath(__file__)) or '.')+'/truck_order.json'))
    r("/* the same points drawn by a shorter list (0: only where they are, for a shadow) */","const HC_ORDER="+_j.dumps(O,separators=(',',':'))+""";
/* a list of triangles put in order: the ones that usually show (0), the ones that sometimes do (1), the rest (2), each lot as it was */
const HC_ORD={};async function hcOrder(k){if(HC_ORD[k])return HC_ORD[k];const q=HC_ORDER[k],z=await(await fetch('data:application/octet-stream;base64,'+q[2])).blob();return HC_ORD[k]=new Uint8Array(await new Response(z.stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());}
function hcSortTris(I,C,at,n){if(I.length!==n*3)return I;const N=[0,0,0],c=t=>C[at+(t>>2)]>>((t&3)*2)&3;for(let t=0;t<n;t++)N[c(t)]++;const p=[0,N[0]*3,(N[0]+N[1])*3],O=new Uint32Array(I.length);
  for(let t=0,i=0;t<n;t++,i+=3){const g=c(t),o=p[g];O[o]=I[i];O[o+1]=I[i+1];O[o+2]=I[i+2];p[g]=o+3;}return O;}
/* the same points drawn by a shorter list (0: only where they are, for a shadow) */""")
    r("far[n]=hcAlt(S[n],dec(J[n].f),true);","far[n]=hcAlt(S[n],n==='body'&&HC_ORDER[k]?hcSortTris(dec(J[n].f),await hcOrder(k),Math.ceil(HC_ORDER[k][0]/4),HC_ORDER[k][1]):dec(J[n].f),true);")
    r("S[nm]=makeMesh({pos,nrm,col,mat,idx:new Uint32Array(ib.buffer)});","S[nm]=makeMesh({pos,nrm,col,mat,idx:nm==='body'&&HC_ORDER[k]?hcSortTris(new Uint32Array(ib.buffer),await hcOrder(k),0,HC_ORDER[k][0]):new Uint32Array(ib.buffer)});")
