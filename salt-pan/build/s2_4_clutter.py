"""Step 2, part 4. The old game's plants and clutter go: the five leafy trees with their bushes, prairie grass and the grass's own shader, the leaf pictures, the roadside plants,
the plants and stones on the sand and along the salt, the twigs, the boulders and logs, the two painted panoramas (mountains and clouds) and four photographs of the ground (grass, bark,
bog, litter), with the code that served only them. What a tree is to the game stays: mlTrees says where one stands, addTree makes it solid, winch and bumper ask both. Until the palms
come (s8_1) nothing is planted."""
def apply(r,S):
    def cut(a,b,new=''):
        """takes out everything from the text a up to the text b (b stays)"""
        s=S()
        if s.count(a)!=1: raise SystemExit(f's2_4: {s.count(a)} times: {a[:120]!r}')
        i=s.index(a); j=s.index(b,i+len(a)); r(s[i:j],new)

    # ---- pictures ----
    # the two panoramas: one empty dot each. The object that held them stays, the sky hangs in it
    cut("/* The two panoramas are fields of measurements, not pictures of a sky.","  R.panAnchor=new Float32Array(3);","""/* (Salt Pan) the sky's picture hangs here for every shader that asks for it. The two painted panoramas of the old valley are gone: one empty dot stands in for each */
function mlVistaInit(R){
  const G=R.G,none=()=>G.texture(1,1,'rgba8',{data:new Uint8Array(4)});
  R.seenRanges={uSkyTex:G.texture(1,1,'rgba16f'),uRidge:none(),uCumulus:none()};
""")
    # four photographs of the ground; their names first go to photographs that stay, or the ground's shader would not compile
    r("const TEX_FALLBACK={DIRT2:'DIRT',GRASS2:'GRASS',CLAYTRACK:'CLAY',FORECOURT:'CONCRETE'};","const TEX_FALLBACK={DIRT2:'DIRT',GRASS2:'GRASS',CLAYTRACK:'CLAY',FORECOURT:'CONCRETE',GRASS:'DIRT',BOG:'MUD',HAY:'MUD',BRICK:'ROCK'};")
    for a in ('grass_dry",t:"GRASS"','litter",t:"HAY"','bark",t:"BRICK"','bog_grass",t:"BOG"'):
        s=S(); i=s.index('\n{id:"'+a)+1; r(s[i:s.index('\n',i)+1],'')
    # the leaf pictures, and the picture of leaves drawn at the start
    cut("/* A twig, a pine spray, a mass of twigs, and a pine leader.","/* sort the trees near enough into near and far for each shape")

    # ---- what grew by the road, on the sand and at the salt's edge, and the twigs of the trees ----
    cut("/* THE LIVING VERGES\n","/* (for the tools: does the physics find something solid at this point")
    cut("/* the Settings control (the menu's markup has its row","function drawWorld(cam,maxD,probe){")
    r('      <section><h2>Added detail</h2><div class="seg" id="sLook" role="group" aria-label="Added detail"></div><p class="hint" id="sLookHint"></p></section>\n','')
    r("rcHudMark();});rcHudMark();rcLookUI();","rcHudMark();});rcHudMark();")
    r("tris+=mlVergeDraw(u,false);tris+=rcLifeDraw(u,false,0);tris+=rcTwigDraw(u);tris+=hcWaterDraw(u);","tris+=hcWaterDraw(u);")
    r("    if(!hl&&k===0)mlVergeDraw(u,true);if(!hl)rcLifeDraw(u,true,k);worldShadow(","    worldShadow(")

    # ---- drawing the trees ----
    r("  TREES.shapes=treeShapes();TREES.atlas=hcAtlas();\n","")
    r("  const tt=DEVW.off.trees?0:drawTreesW(cam,F,probe?Math.min(propD,160):propD,probe);\n","  const tt=0;\n")
    cut("/* the trees: three broadleaf shapes and two pines, each near (full)","/* sort the trees near enough into near and far for each shape")
    cut("/* sort the trees near enough into near and far for each shape","function worldShadow(u,F,e,maxD,id,far,VP){","/* the palms (s8_1): their shapes, and the list each pass draws from. The tools look in here too (and still ask for RCTW, once the twigs) */\nconst TREES={},TLIST=new Map(),RCTW={};\n/* how far p is outside the span [a, a+CHK] along one axis */\nconst bx0=(a,p)=>{const u=a-p,v=p-a-CHK;return u>0?u:v>0?v:0;};\n/* a shadow map's share of the world: the poles and stands inside its frustum F (world space) and within maxD of e */\n")
    r("""  gl.uniformMatrix4fv(u.uM,false,W_ID);
  if(DEVW.off.trees)return tris;
  const P=TREES.depth;useLit(P);R.G.uni(P,'uVP',VP);R.G.uni(P,'uTime',APP.t);
  return tris+drawTreeList(treeList(id,e,maxD,F,far),CUR.u,far);
}""","""  gl.uniformMatrix4fv(u.uM,false,W_ID);
  return tris;
}""")

    # ---- planting: only the place where trees are asked for stays, empty until s8_1 ----
    cut("/* the woods' trees, chunk by chunk (genStatic hands in its own addTree)","/* the place's name for the screen */","""/* where trees stand between x0..x1 and z0..z1: add(x, z, shape, size, 1) for each. The land's own pieces ask this, and so do the winch, RESET and JUMP */
function mlTrees(x0,z0,x1,z1,add){}
""")
    r("""const bush=v>=7,pine=v>=3&&v<5,palm=v>=5&&v<7,tint=raw&&Math.abs(x+9.3)<.01&&Math.abs(z-1813)<.01?.078:hs(Math.round(x*3),Math.round(z*3),630),t=palm?[86,110,52]:pine?(v===3?[70,94,58]:[78,102,54]):bush?(tint<.05?[140,96,44]:tint<.2?[104,110,48]:tint<.6?[70,90,42]:[60,80,42]):tint<.028?[146,74,36]:tint<.085?[146,106,46]:tint<.22?[108,113,50]:tint<.52?[72,90,42]:tint<.78?[86,104,46]:[62,84,44],j1=hs(Math.round(x*7),Math.round(z*7),631),j2=hs(Math.round(x*5),Math.round(z*5),632);
    trees.push(x,y,z,j1*6.283,sc*(.9+j2*.2),sc*(.92+j1*.2),sc*(.9+j2*.2),v,s2l(t[0]+(j1-.5)*18),s2l(t[1]+(j2-.5)*18),s2l(t[2]+(j1-.5)*12),0);
    if(!bush)cols.push({t:'c',x,z,r:palm?.32*sc:.35*sc+.15,top:y+(palm?8:(pine?1.6:2.4)+(pine?2.2:3.4))*sc});}""","""cols.push({t:'c',x,z,r:.32*sc,top:y+8*sc});}""")
    cut("    const G=3.6,zo={};for(let gz=Math.floor(z0/G)","  if(!ML){const G=6.2,n=Math.floor(CH/G),cr={};","    }\n")

    # ---- the shaders: the grass's own program, leaves, plants, boulders and logs ----
    r("P_LANDML.bg=true;P_TUFT=TUFTOFF?null:G.program('landTuft',S.VS,S.FS,Object.assign({MLSOIL:1,TUFT:1},h));if(P_TUFT)P_TUFT.bg=true;if(!P_DEPTH)P_DEPTH=G.program('landDepth',S.DEPTH_VS,S.DEPTH_FS);if(!TREES.depth)canopyShadow(G);}","P_LANDML.bg=true;if(!P_DEPTH)P_DEPTH=G.program('landDepth',S.DEPTH_VS,S.DEPTH_FS);}")
    r("P_LANDML=null,P_TUFT=null;const TUFTOFF=/[?&]tuft=off/.test(location.search),TUFTU={U:null,tx:null};\nconst tuftOn=()=>P_TUFT&&P_TUFT.ready&&P_LAND===P_LANDML;\n","P_LANDML=null;\n")
    r("  if(P_TUFT)old.push(P_TUFT);P_TUFT=null;\n","")
    cut("let TUFTN=0;\nfunction tuftReady(G){","const LAND={c:null,dt:1/60")
    r("if(P_TUFT&&!P_TUFT.ready&&P_LAND===P_LANDML)tuftReady(R.G);mlVergePrepare(this.c);rcLifePrepare(this.c);rcTwigPrepare(this.c);","")
    r("  opaque(R,U,texs){TUFTU.U=U;TUFTU.tx=texs;const G=R.G","  opaque(R,U,texs){const G=R.G")
    r("""#ifdef TUFT
vec4 gLeaf;
#endif
void main(){
""","void main(){\n")
    cut("#ifdef TUFT\n  {vec2 a=dFdx(vUV)*.6","  /* (a degenerate normal, as on a few of the machines' part-built pieces")
    cut("#ifdef TUFT\n  const int m=48;\n#else\n  int m=int(vMat+.5);","  float h=uMudLocal>.5?","  int m=int(vMat+.5);\n")
    cut("  if(m==39){\n    N=normalize(vec3(vN.x,abs(vN.y),vN.z));","  if(em<0.){float op=-em;")
    cut("  vec3 bough=vec3(.5);\n#ifdef TUFT\n","  if(m==1||m==4){\n    vec3 pc=")
    cut("    else if(m==62||m==63){\n      ground=false;spec=.04;","    else if(m==50){\n      /* the creeks, the ponds and the fords")
    # (the two ifndefs that kept the grass's program small: their insides stay)
    s=S(); a="#ifndef TUFT\n  if(uHC>.5)dirty=false;"; i=s.index(a); j=s.index("  if(dirty){float k=mud(vL,h);",i); t=s[i:j]
    r(t,t.replace("#ifndef TUFT\n","",1).replace("  }\n#endif\n#endif\n","  }\n#endif\n",1))
    r("#ifndef TUFT\n  if(uHC>.5){if(m==7||m==83)","  if(uHC>.5){if(m==7||m==83)")
    r("else if(m==10||m==82)emc=vec3(1.,.42,.05)*(.012+uLamps*.35);}\n#endif\n","else if(m==10||m==82)emc=vec3(1.,.42,.05)*(.012+uLamps*.35);}\n")
    # the vertex shaders: the plants' ruts and wind, the trees' swaying
    cut("float sat01(float x){return clamp(x,0.,1.);}\nfloat hcWave(","void main(){\n  vec3 w,pw;vUV=aUV;")
    cut("\n    if(aMat==39.||aMat>48.05&&aMat<48.15){","    vN=normalize(vec3(c*aNrm.x+s*aNrm.z","")
    r("    if(aMat>48.05&&aMat<48.15){float wv=hcWave(iA.xz-uMLo.xy),tp=sat01(q.y*1.6);w.xz+=vec2(.15,-.05)*wv*tp*q.y*iB.w;vC.rgb*=mix(vec3(1.),mix(vec3(.90,.93,.97),vec3(1.32,1.27,1.13),wv),tp);}\n","")
    r("w=iA.xyz+vec3(c*q.x+s*q.z,q.y,-s*q.x+c*q.z);\n    if(aMat>45.5&&aMat<48.5){float ph=iA.x*.13+iA.z*.17,k=max(q.y-1.2,0.);w.xz+=vec2(sin(uTime*1.1+ph)+.4*sin(uTime*2.7+ph*1.7),.6*cos(uTime*.9+ph*1.3))*k*k*.0035;}}","w=iA.xyz+vec3(c*q.x+s*q.z,q.y,-s*q.x+c*q.z);}")

    # ---- the levels of detail that thinned the woods ----
    import re
    s=S(); i=s.index("const GFX_Q={\n"); j=s.index("};",i); t=s[i:j]; r(t,re.sub(r"treeNear:\d+,treeFull:\d+,(treeHero:\d+,)?(grass:\d+,)?","",t))
    r("where a chunk's mesh steps down, the things on the chunks); treeNear: a\n   tree drawn in full inside this, its single lump beyond; probeFar:","where a chunk's mesh steps down, the things on the chunks); probeFar:")
    r("shadowD:190,treeD:260,treeNear:70,probeEvery:3","shadowD:190,probeEvery:3")
    r("   treeD: how far the trees are drawn (the far ones are a single lump each)\n   treeNear: how near a tree is drawn in full\n","")
    r("GFX.q.treeNear=BUDGET.treeNear;FX_CAP","FX_CAP")
    cut("  ['treeD','Tree distance',150,400,","  ['probeEvery','Reflections: a face every'")
    r("const f=GFX.level==='mobile'?Math.min(GFX.q.propD,BUDGET.treeD):GFX.q.propD,a=GFX.q.texAniso||4;","const f=GFX.q.propD,a=GFX.q.texAniso||4;")
    r("the woods are drawn a little simpler, one step at a time, for this start only. HCSELF.k scales the undergrowth's reach */","the shadows reach less far and the palms go over to their simpler shapes sooner (HCSELF.k), one step at a time, for this start only */")
    r("H.b=[q.treeHero||0,q.treeFull,q.treeNear,q.propD,BUDGET.treeNear,BUDGET.treeD,BUDGET.shadowD];}const b=H.b;","H.b=[q.propD,BUDGET.shadowD];}const b=H.b;")
    r("  q.treeHero=n>1?0:n?b[0]*.6:b[0];q.treeFull=b[1]*Math.pow(.72,n);q.treeNear=b[2]*Math.pow(.74,n);q.propD=b[3]*Math.pow(.82,Math.max(0,n-1));BUDGET.treeNear=n?q.treeNear:b[4];BUDGET.treeD=b[5]*(n?.92*Math.pow(.8,n-1):1);BUDGET.shadowD=b[6]*Math.pow(.72,n);","  q.propD=b[0]*Math.pow(.82,Math.max(0,n-1));BUDGET.shadowD=b[1]*Math.pow(.72,n);")
    r("await cost('the grass and trees',...off('trees'));","await cost('the palms',...off('trees'));")
