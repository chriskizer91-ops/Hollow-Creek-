# stage 1: the open basin: salt flats north, dunes and the Great Dune south, two SUVs, nothing else
def apply(r,S):
    r("const ML_BUILD='Redline County · One Map 6 · The Great Dune · Look 9';","const ML_BUILD='Redline County · Hollow Creek · 4';")
    n=S().count("'mudlab:"); r("'mudlab:","'hollow:",n)
    n=S().count("'rc:"); r("'rc:","'hc1:",n)
    # ---- the soil's square: a mile across, its middle at 0, 0 (it was two miles, for the town and the river)
    r("const ML_A={x:-768,z:-768,h:1536,cu:768,cv:768,m:140,h0:-8,old:768};","const ML_A={x:0,z:0,h:819.2,cu:0,cv:0,m:150,h0:-3.2,old:819.2};")
    r("const ML_E=(u,v)=>Math.max(-u,-v,u-1536,v-1536);","const ML_E=(u,v)=>Math.max(-u,-v,u,v);")
    n=S().count("Math.min(A.old+A.h,"); r("Math.min(A.old+A.h,","Math.min(A.old,",n)
    r("WS:3072,N:38400,T:64,NT:600,NW:1536,NM:1200,CM:2.56,BC:.64,BN:64,NB:75,","WS:1638.4,N:20480,T:64,NT:320,NW:1536,NM:640,CM:2.56,BC:.64,BN:64,NB:40,")
    n=S().count("uMLo.xy-1536."); r("uMLo.xy-1536.","uMLo.xy-819.2",n)
    r("vP.z-uMLo.y-1536.","vP.z-uMLo.y-819.2")
    # ---- the Great Dune stands nearer
    r("const RC_ZF=3100,","const RC_ZF=1700,"); r("float ms=wa.y-3100.;","float ms=wa.y-1700.;"); r("smoothstep(3050.,3500.,","smoothstep(1650.,2100.,")
    r("sq>=A.h+A.m+24&&z>2600;","sq>=A.h+A.m+24&&z>1300;")
    r("uMLo.w>.5&&rcTd<392.","uMLo.w>9.")
    # ---- no town, no highway, no yards, no park, no ramps
    r("const rcTd=(x,z)=>{const ax=Math.abs(x),az=Math.abs(z);return","const rcTd=(x,z)=>{if(x===x)return 1e6;const ax=Math.abs(x),az=Math.abs(z);return")
    r("  o.k=0;o.hard=0;o.kw=0;o.g=-1;let h=hn;\n","  o.k=0;o.hard=0;o.kw=0;o.g=-1;let h=hn;if(h===h)return h;\n")
    r("function rcHard(x,z){\n","function rcHard(x,z){if(x===x)return false;\n")
    r("function rcHwyInit(){RC_HOK=1;","function rcHwyInit(){RC_HOK=1;if(RC_HOK)return;")
    r("  const az=Math.abs(z),ax=Math.abs(x),road=ax<HALF-800,wide=","  const az=Math.abs(z),ax=Math.abs(x),road=false,wide=")
    r("  const sand=sst(-1.5,1.5,z);\n  o.h=h;o.code=road&&az<hw?SF.asphalt:road&&az<e?SF.gravel:ramp>.04?SF.concrete:z<0?SF.strip:","  const zw=z+90*(fbm(x/260+2.2,z/260,2,905)-.5),sand=sst(-22,22,zw);\n  o.h=h;o.code=road&&az<hw?SF.asphalt:road&&az<e?SF.gravel:ramp>.04?SF.concrete:zw<0?SF.strip:")
    r("function rampAt(x,z){let h=0;","function rampAt(x,z){if(x===x)return 0;let h=0;")
    r("function rcExtra(x,z,ctx,o){\n","function rcExtra(x,z,ctx,o){if(o)return o;\n")
    r("mz>-(rad+90)||","mz===mz||mz>-(rad+90)||")
    # ---- the land inside: see HC_* below
    r("function mlHills(u,v){return 3+12*fbm(u/420+3.1,v/420-1.7,3,841)+3*fbm(u/120,v/120,2,842)+22*Math.exp(-Math.pow((v+600)/120,2))*sst(-760,-500,u)*sst(760,560,u);}",
r"""function rbR(u,v){return ML_E(u,v)>ML_A.old-60?2:.5;}
/* HOLLOW CREEK 3: BIG STAGES. The Rolling Grass in the west: long swells 100 to 150 m from crest to crest. The Jump Dunes in the
   south-east: small dunes, 1.5 to 3.5 m, 44 m apart. The salt (north) and the big dunes (south) come in at the edges, level with the
   land outside. HC_SALT: the salt's height over this square's own 0 */
const HC_SALT=3.14;
function hcEdgeN(u,v){const w=120*(fbm(u/230+3.3,v/230,3,921)-.5)*2;return Math.max(sst(-540,-680,v+w),sst(700,800,Math.abs(u)+w*.35)*sst(60,-60,v));}
function hcDune(u,v){const w=130*(fbm(u/210-4.1,v/210+2,3,922)-.5)*2;return Math.max(sst(290,400,u+w)*sst(50,160,v+w*.8),sst(700,775,v+w*.25),sst(725,805,Math.abs(u)+w*.35)*sst(-40,60,v));}
/* the small dunes: crests that wander, fork and die out, each with its own height, a long firm back and a steep face */
function hcRidge(u,v,L,sd){const wx=.95*L*(fbm(u/(L*4.2)+sd,v/(L*4.4),2,sd+923)-.5)*2+.10*L*Math.sin(v/(L*.62)+4*vn(v/(L*2),u/(L*4),sd+924)),q=(u+wx)/L,n=Math.floor(q),f=q-n,A=sst(.22,.72,vn(v/(L*1.45)+n*3.7,n*1.31,sd+925)),c=.74,
    p=f<c?(t=>t*t*(3-2*t)*.55+t*.45)(f/c):(t=>1-t*t*(3-2*t))((f-c)/(1-c));return A*p;}
function hcJumps(u,v){return 3.1*hcRidge(u+v*.12,v,52,0)+.42*hcRidge(u*.93-v*.36,v*.93+u*.36,43,40)+.12*(vn(u/19,v/19,926)-.5);}
function mlHills(u,v){const west=sst(40,-160,u),sw=1.55*Math.sin(u/19.5+1.4*Math.sin(v/88)+.6)*Math.cos(v/25.5+.8*Math.sin(u/71));
  let h=1.9+3.3*fbm(u/420+3.1,v/420-1.7,3,841)+1.3*fbm(u/120,v/120,2,842)*(1-.5*west)+sw*west*sst(470,300,v)*sst(-470,-330,v);
  const k=hcEdgeN(u,v);h+=(HC_SALT-h)*k;const d=hcDune(u,v)*(1-k);if(d>0)h=h*(1-d)+(2.3+hcJumps(u,v))*d;return h;}""")
    r("  const nw=Math.max(sst(700,790,u),sst(700,790,v));","  const nw=0,hcN=hcEdgeN(u,v),hcD=hcDune(u,v)*(1-hcN);")
    # the creek's valley eases out into the salt and the dunes
    r("  let h=hl*(1-bot)+(.06*n1+.03*n3)*bot,clay=0,silt=0,peat=0,sand=0,wl=ML_NONE,moist=.32+.12*n2+.1*big;","  bot*=(1-hcN)*(1-hcD);\n  let h=hl*(1-bot)+(.06*n1+.03*n3)*bot,clay=0,silt=0,peat=0,sand=0,wl=ML_NONE,moist=.32+.12*n2+.1*big;const hcV=(1-hcN)*(1-hcD);")
    r("  if(dc<hw+6){const k=Math.max(0,1-(dc/hw)**2);h=Math.min(h,-1.0*k+.05*(1-k));if(dc<hw*1.05)wl=ML_CL;}","  if(dc<hw+6&&hcV>.02){const k=Math.max(0,1-(dc/hw)**2);h=h+(Math.min(h,-1.0*k+.05*(1-k))-h)*sst(.05,.6,hcV);if(dc<hw*1.05&&hcV>.35)wl=ML_CL;}")
    r("  moist=Math.max(0,Math.min(1,moist));\n","""  /* HOLLOW CREEK 3: the salt's edge (white clay, dry and hard) and the dunes' sand; nothing wet in either but the brine pools */
  if(hcN>0){clay=Math.max(clay*(1-hcN),hcN);silt*=1-hcN;peat*=1-hcN;sand*=1-hcN;moist=moist*(1-hcN)+.10*hcN;}
  if(hcD>0){sand=Math.max(sand*(1-hcD),.56*hcD);clay*=1-hcD;silt*=1-hcD;peat*=1-hcD;moist=moist*(1-hcD)+.24*hcD;}
  /* the water: each its own size, level, depth and bed (HC_WATER) */
  for(let q=0;q<HC_WATER.length;q++){const W=HC_WATER[q],x=u-W.u,z=v-W.v,R=Math.max(W.a,W.b)*1.7;if(Math.abs(x)>R||Math.abs(z)>R)continue;const cs=Math.cos(W.r),sn=Math.sin(W.r),a=(x*cs+z*sn)/W.a,b=(-x*sn+z*cs)/W.b,rr=Math.hypot(a,b),r=rr*(1+W.w*(fbm(u/W.s+q*7.7,v/W.s,2,927)-.5)*2);
    if(r>1.6)continue;if(W.lv===null)W.lv=W.l!==undefined?W.l:mlHills(W.u,W.v)-.25;const L=W.lv;
    if(r<1){const dep=W.dep(r,a,b,u,v);h=L-dep;wl=L;moist=1;clay=0;peat=0;sand=W.sand;silt=W.silt;if(W.clay)clay=W.clay;trail=99;}
    else{const k=sst(1.6,1.0,r),bk=L+.03+.5*sst(1,1.6,r);h=h+(Math.min(h,bk+2.2*sst(1.15,1.6,r))-h)*k;h+=(Math.max(h,L+.02+.12*sst(1,1.12,r))-h)*sst(1.6,1.3,r);if(wl<L)wl=ML_NONE;moist=Math.max(moist,(W.clay?.55:1)*sst(1.35,1,r));const sh=sst(1.22,1.02,r);sand=Math.max(sand,W.shore*sh);if(W.clay)clay=Math.max(clay,sh*W.clay);silt*=1-sh;peat*=1-sh;}}
  /* the mud: every hole its own kind (HC_MUD): how deep, how wet, how lumpy, what it is made of */
  let hcM=0;for(let q=0;q<HC_MUD.length;q++){const M=HC_MUD[q],x=u-M.u,z=v-M.v,R=Math.max(M.a,M.b)*1.5;if(Math.abs(x)>R||Math.abs(z)>R)continue;const cs=Math.cos(M.r),sn=Math.sin(M.r),a=(x*cs+z*sn)/M.a,b=(-x*sn+z*cs)/M.b,r=Math.hypot(a,b)*(1+.34*(fbm(u/31+q*5.1,v/31,2,928)-.5)*2);if(r>1.4)continue;
    if(M.lv===null)M.lv=mlHills(M.u,M.v)-.15;const L=M.lv,k=sst(1.4,1,r),in1=sst(1,.72,r);h=h+(L+.10-h)*k;
    if(r<1){const lump=M.rut?.5+.5*Math.sin((x*cs+z*sn)*.0+(-x*sn+z*cs)/M.lum*6.283+2.2*vn(u/14,v/14,929))*(.6+.4*vn(u/6,v/6,930)):fbm(u/M.lum+q*3.3,v/M.lum,2,929);
      const dep=M.d*in1*(M.flat+(1-M.flat)*sst(.25,.75,lump));h=L-dep+.05*(vn(u/1.9,v/1.9,931)-.5);const w=L-M.w;if(w>h-.6)wl=w;}
    const s=sst(1.12,.93,r);hcM=Math.max(hcM,s);clay=clay*(1-s)+M.clay*s;silt=silt*(1-s)+M.silt*s;peat=peat*(1-s)+M.peat*s;sand*=1-s;moist=Math.max(moist,M.m*s);}
  moist=Math.max(0,Math.min(1,moist));
""")
    r("const MLN={d:0,t:0,n:-1,i:0,f:0},MLT=","""/* u, v: its middle; a, b: half its length and width; r: turned; w, s: how much and how finely its edge wanders; l: its level (else a
   little under the ground round it); dep: how deep, r of the way out from its middle (1 the edge) */
const HC_WATER=[
  /* the Mirror: 9 to 17 cm over firm sand, 380 by 250 m */
  {n:'The Mirror',u:-470,v:-330,a:190,b:125,r:.18,w:.13,s:120,lv:null,sand:.92,silt:0,shore:.56,dep:(r,a,b,u,v)=>.02+.085*sst(1,.88,r)*(.55+.7*vn(u/46,v/46,932))},
  /* the Lake, on the creek: a hub-deep shelf all down its west side (half a mile round), then away to 3.4 m */
  {n:'The Lake',u:470,v:-265,a:235,b:135,r:-.42,w:.14,s:150,lv:null,l:-.35,sand:.95,silt:.0,shore:.56,dep:(r,a,b)=>.05+.33*sst(1,.90,r)+.14*sst(.86,.6,r)+2.8*sst(.62,.34,Math.hypot((a-.34)/1.0,b/.92))},
  /* brine pools out toward the salt: white beds, bright water */
  {n:'The Brine Pools',u:-60,v:-640,a:62,b:40,r:.3,w:.2,s:50,lv:null,sand:.1,silt:0,clay:.9,shore:0,dep:r=>.03+.42*sst(1,.45,r)},
  {n:'The Brine Pools',u:70,v:-700,a:44,b:30,r:-.4,w:.2,s:44,lv:null,sand:.1,silt:0,clay:.9,shore:0,dep:r=>.03+.75*sst(1,.35,r)},
  {n:'The Brine Pools',u:178,v:-645,a:52,b:28,r:.1,w:.22,s:40,lv:null,sand:.1,silt:0,clay:.9,shore:0,dep:r=>.03+.26*sst(1,.5,r)},
  /* a pool in a hollow of the dunes */
  {n:'The Oasis',u:560,v:330,a:46,b:30,r:.5,w:.16,s:40,lv:null,l:1.75,sand:1,silt:0,shore:.56,dep:r=>.04+.9*sst(1,.3,r)}];
/* d how deep it is dug, w how far under the ground round it the water stands (less: wetter), lum how far apart the lumps, flat how even */
const HC_MUD=[
  {n:'Red Gumbo',u:-340,v:640,a:92,b:58,r:.15,d:.62,w:.30,lum:9,flat:.25,clay:1,silt:0,peat:0,m:.93,lv:null},
  {n:'Chocolate Soup',u:-560,v:610,a:80,b:52,r:-.3,d:.50,w:.22,lum:22,flat:.72,clay:0,silt:1,peat:0,m:1,lv:null},
  {n:'The Black Bog',u:40,v:-215,a:84,b:52,r:.35,d:.72,w:.16,lum:6,flat:.35,clay:0,silt:.12,peat:1,m:1,lv:null},
  {n:'The Rut Field',u:185,v:400,a:84,b:56,r:.05,d:.42,w:.26,lum:5.2,flat:.15,clay:.10,silt:.30,peat:0,m:.86,rut:1,lv:null}];
const HC_GROVE=[[-250,20,20],[-95,235,16],[205,190,22],[330,-420,18],[-640,300,18],[-52,585,14],[36,560,10]];
const MLN={d:0,t:0,n:-1,i:0,f:0},MLT=""")
    r("  const bank=sst(724,752,e+n2*10)*(1-rcK);","  const bank=0;")
    # ---- hardly a tree: a few clumps, and one here and there along the creek
    r("  if(trail<4.5||wl>ML_NONE+1||dc<hw+3)wood=0;wood*=1-rcKw;","  wood=0;for(let q=0;q<HC_GROVE.length;q++){const G=HC_GROVE[q],d=Math.hypot(u-G[0],v-G[1])/G[2];if(d<1.3)wood=Math.max(wood,.8*sst(1.25,.6,d+n1*.3));}\n  if(trail<4.5||wl>ML_NONE+1||dc<hw+3||hcM>.05||hcN>.3)wood=0;wood*=1-rcKw;")
    r("        edge=(riparian?.64: .51)*sst(.18,.73,cover);","        edge=(riparian?.075:.05)*sst(.45,.8,cover);")
    r("(wl>ML_NONE+1?0:1)*(.6+.4*sst(.15,.5,moist))*(1-climbL)*(1-trk);","(wl>ML_NONE+1&&wl>h-.05?0:1)*(.72+.28*sst(.15,.5,moist))*(1-climbL)*(1-trk)*(1-hcM);")
    r("for(const [u,d,v,sc] of stands){const tx","for(const [u,d,v,sc] of stands.filter((q,i)=>i%11===3)){const tx")
    # chunks: nothing built
    r("  if(ML&&inC(ML_A.x-5.4,ML_A.z+622.8))hcTrailhead(PB,colCirc);\n","  if(ML&&inC(ML_A.x-5.4,ML_A.z+622.8))hcTrailhead(PB,colCirc);\n  const RBONLY=1;\n")
    r("  /* --- the country roads' ribbons: 4 m segments, each drawn by the chunk its middle falls in --- */\n","  if(!RBONLY){\n",1)
    r("  /* --- the trees: woods in the hills, cottonwoods by the creeks, the odd one in a pasture --- */\n","  }\n")
    r("  townTrees(x0,z0,x1,z1,inC,addTree);\n","")
    r("  for(const q of TW.lots){if(q.h<30)continue;","  for(const q of []){if(q.h<30)continue;")
    r("const trafficWanted=()=>","const trafficWanted=()=>false&&")
    r("const policeWanted=()=>","const policeWanted=()=>false&&")

    r("*sst(.55,.68,fbm(u/70,v/70,2,838))*sst(30,50,dc)","*sst(.63,.74,fbm(u/70,v/70,2,838))*sst(30,50,dc)")
    r("clay=Math.max(clay,sst(.7,.8,fbm(u/90+7,v/90,2,843))*(1-bot)*sst(60,-120,v));","clay=Math.max(clay,sst(.80,.9,fbm(u/90+7,v/90,2,843))*(1-bot)*sst(60,-120,v));")

    r("o.salt=g.salt*sst(.35,1,f);","o.salt=Math.max(g.salt*sst(.35,1,f),Math.min(1,MLM.clay*(1-MLM.moist))*(1-f)+g.salt*f);")

    # the Great Dune is only a dune: no runway cut into it
    r("function rcLeap(x,z){const L=RC_LEAP,","function rcLeap(x,z){if(x===x)return -1e4;const L=RC_LEAP,")
    r("function rcOnLeap(x,z){const L=RC_LEAP;return","function rcOnLeap(x,z){const L=RC_LEAP;return false&&")
