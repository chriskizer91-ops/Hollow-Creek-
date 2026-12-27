"""Step 3, part 1. The land: one sea at level 0, a small island in the square that has soil, and the flats beyond it without end (src/flats.js, src/island.js: both stand
inside the world's generator, which also runs in the workers). The old map's hills, river, lake, race track, jumps, quarry, mountain and town ground are gone; what was tested
and liked stays where it was: the Jump Dunes, the Lake (now the lagoon), the four mud holes, the Bog with its pull post, the creek (now a channel) and the trails."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/src/'
def cut(r,S,a,b,new='',keep=True):
    """what stands from a up to b (b itself stays) is replaced by new"""
    s=S(); i=s.index(a); assert s.count(a)==1,a[:80]; j=s.index(b,i+len(a)); r(s[i:j],new)
def apply(r,S):
    flats,island,places=[open(SRC+n+'.js',encoding='utf8').read() for n in ('flats','island','places')]
    # ---------- one sea
    r("const ML_NONE=-99,ML_CL=-.35;          /* the creek's (and the pond's) water level over the Bottoms' floor; no water */",
      "const ML_NONE=-99,ML_CL=0;             /* the sea's level (the channel's and the lagoon's too); no water */")
    # ---------- the lines: the channel's ends reach on over the flats, where it shoals away; the trails
    r("const ML_CREEK=mlLine([[-800,560],[-620,500],[-470,400],[-340,300],[-220,220],[-110,180],[0,130],[110,60],[210,-25],[320,-55],[430,-140],[520,-250],",
      "const ML_CREEK=mlLine([[-1015,625],[-905,560],[-790,530],[-680,512],[-605,462],[-540,412],[-455,424],[-382,366],[-338,268],[-238,252],[-164,226],[-104,180],[-12,134],[62,98],[112,28],[196,10],[256,-42],[330,-50],[398,-112],[452,-160],[520,-250],")
    r("  {name:'Creek Loop',pts:","  {name:'Channel Loop',pts:")
    r("  {name:'Ridge Trail',pts:mlLine([[-20,-44],[-84,-130],[-110,-260],[-60,-400],[20,-520],[60,-610]])},","  {name:'North Track',pts:mlLine([[-20,-44],[-84,-130],[-110,-260],[-60,-400],[20,-520],[44,-575]])},")
    r("  {name:'Gumbo Trail',pts:mlLine([[-74,40],[-170,-40],[-270,-130],[-340,-215]])},","  {name:'Gumbo Trail',pts:mlLine([[-74,40],[-160,-4],[-240,-34],[-322,-40],[-400,-12]])},")
    r("  {name:'Deer Run',pts:","  {name:'Dune Track',pts:")
    r("  {name:'Field Track',pts:","  {name:'Camp Track',pts:")
    r("[4,.4,4,4.6,.3,.8],","")   # (its second puddle lay in front of the camp)
    r("[-480,470],[-560,380],[-590,240],[-560,90],[-500,-60],[-440,-190]])},","[-480,470],[-545,380],[-575,240],[-545,120],[-480,30],[-400,-12]])},")
    r("  {name:'Far Side Road',pts:mlLine([[1700,1700],[1712,1706],[1724,1710]])}];","""  {name:'Far Side Road',pts:mlLine([[1700,1700],[1712,1706],[1724,1710]])},
  /* (the three above lie nowhere: they are kept because other parts of the page count the trails, or ask for one by its name.)
     The Palm Road: two and a half miles, right round the island behind its beaches (road: a hard sand track, a little wider).
     The Sandbar Run: off the west beach, out along a strip of sand no wider than two trucks, round the outside of the Great Bay
     and home along the spit (bar: nothing is cut into it, and no ruts are worn: it lies at the water's level) */
  {name:'Palm Road',road:1,pts:mlLine([[0,662],[110,656],[230,652],[350,658],[480,642],[582,578],[628,470],[620,360],[588,250],[574,130],[596,20],[640,-90],[690,-200],[700,-310],[652,-404],[570,-470],[470,-516],[330,-536],[190,-536],[44,-560],
    [-80,-540],[-172,-440],[-196,-320],[-226,-210],[-290,-116],[-390,-60],[-500,-10],[-580,60],[-606,170],[-606,290],[-604,390],[-566,500],[-470,528],[-390,534],[-280,552],[-216,606],[-150,644],[-80,660],[0,662]])},
  {name:'Sandbar Run',bar:1,pts:mlLine([[-580,60],[-662,-10],[-704,-110],[-728,-230],[-732,-350],[-712,-470],[-660,-570],[-580,-628],[-500,-668],[-400,-694],[-290,-680],[-190,-632],[-92,-540]])}];""")
    # ---------- the old map's river, lake, knolls, mounds, race track and built jumps
    cut(r,S,"/* ---------- MUD LAB 19: THE NEW GROUND ---------- */","/* (for the tools that look at the ground outside the game: tools/world/) */")
    cut(r,S,"const ML_X={creek:ML_CREEK,","/* the places for the map: name, where, and what (for its mark) */","const ML_X={creek:ML_CREEK,flowNoise:vn,jumps:[]};\n")
    cut(r,S,"/* the places for the map: name, where, and what (for its mark) */","/* ---------- quick nearest-line lookups",flats+places)
    cut(r,S,"/* (how far from the River's middle its valley is looked for","const ML_BK=32,")
    r("const ML_IDX={creek:new Map(),trail:new Map(),river:new Map(),track:new Map()};","const ML_IDX={creek:new Map(),trail:new Map()};")
    r("put(ML_IDX.creek,0,ML_CREEK,140);ML_TRAILS.forEach((t,n)=>{if(!t.lap)put(ML_IDX.trail,n,t.pts,12);});\n  ML_RIVERS.forEach((r,n)=>put(ML_IDX.river,n,r,ML_RVPAD));put(ML_IDX.track,0,ML_TRACK.pts,24);})();","put(ML_IDX.creek,0,ML_CREEK,80);ML_TRAILS.forEach((t,n)=>put(ML_IDX.trail,n,t.pts,16));})();")
    r("ML_BO=ML_A.old+ML_A.m,ML_BN=Math.ceil(2*(ML_A.h+ML_A.m)/ML_BK)+2;","ML_BO=1200,ML_BN=Math.ceil(2*ML_BO/ML_BK)+2;")
    r("const ML_CL_F=n=>ML_CREEK,ML_TR_F=n=>ML_TRAILS[n].pts,ML_RV_F=n=>ML_RIVERS[n],ML_TK_F=n=>ML_TRACK.pts;","const ML_CL_F=n=>ML_CREEK,ML_TR_F=n=>ML_TRAILS[n].pts;")
    # ---------- the shapes
    s=S(); a=s.index("/* the rolling hills (over the Bottoms' floor) and the Ridge */"); b=s.index("/* the small dunes: crests that wander",a); r(s[a:b],"")
    s=S(); a=s.index("function mlHills(u,v){const west="); b=s.index("/* ---------- the world's own ground: height over h0",a); r(s[a:b],"")
    cut(r,S,"  /* the Mirror: 9 to 17 cm over firm sand","  /* the Lake, on the creek:")
    r("  /* the Lake, on the creek: a hub-deep shelf all down its west side (half a mile round), then away to 3.4 m */\n  {n:'The Lake',","  /* the lagoon, on the channel: a hub-deep shelf all down its west side (half a mile round), then away to 3.4 m */\n  {n:'The Lagoon',")
    r("lv:null,l:-.35,sand:.95,silt:.0,shore:.56,","lv:null,l:0,sand:1,silt:0,shore:1,")
    s=S(); a=s.index("  /* brine pools out toward the salt: white beds, bright water */"); b=s.index("/* d how deep it is dug, w how far under",a); assert b-a<1600; r(s[a:b],"")
    r("+2.8*sst(.62,.34,Math.hypot((a-.34)/1.0,b/.92))},\n/* d how deep","+2.8*sst(.62,.34,Math.hypot((a-.34)/1.0,b/.92))}];\n/* d how deep")
    r("const HC_GROVE=[[-250,20,20],[-95,235,16],[205,190,22],[330,-420,18],[-640,300,18],[-52,585,14],[36,560,10]];\nconst MLN={d:0,t:0,n:-1,i:0,f:0},MLT={d:0,t:0,n:-1,i:0,f:0},MLRV={d:0,t:0,n:-1,i:0,f:0},MLTK={d:0,t:0,n:-1,i:0,f:0};\n","")
    cut(r,S,"function mlZone(u,v,o){","const MLZ={};",island)
    # (only the trials with no town on them asked for it; nothing is laid on this ground)
    # ---------- what the soil keeps every 2.56 m: the grass's layer carries the salt crust, the woods' the glowing mud (s0's last channel: + crust, - glow)
    r("Gr[k]=Math.round(o.grass*255);Wd[k]=Math.round(o.wood*255);Tr[k]=o.trail<3.6?Math.round(255*(1-o.trail/3.6)):o.strip>.5&&o.stripD<4.2?Math.round(200*Math.min(1,(4.2-o.stripD)/1.5)):o.trk>.6?150:0;",
      "Gr[k]=Math.round(o.crust*255);Wd[k]=Math.round(o.glow*255);const td=Math.min(o.trail,o.bar);Tr[k]=td<3.6?Math.round(255*(1-td/3.6)):0;")
    # ---------- the land everywhere: mlZone, inside the square and out; no mountain, no big dunes, no rim, no off-road park, no tracks on the salt
    trees="/* the woods' trees, chunk by chunk" if "/* the woods' trees, chunk by chunk" in S() else "/* where trees stand between x0..x1"   # (s2_4 has emptied it already, if it is there)
    cut(r,S,"/* (Redline County) the land outside the high country: the salt flats north of Highway 40",trees,"""/* (the mountain, the big dunes and the salt that lay round the old map are gone: what still asks where they were is told a place nobody gets to) */
const RC_ZF=1e7;function rcX(){return {zf:RC_ZF,sum:{x:RC_ZF,z:RC_ZF,H:0},leap:{x:RC_ZF,z0:RC_ZF,z1:RC_ZF,H:0,hw:0}};}
/* the land at a place of the world, the same from the camp to as far as anyone drives */
const MLM={};
function mlCore(x,z,o){mlMat(x-ML_A.x,z-ML_A.z,MLM);
  o.h=ML_A.h0+MLM.h;o.code=MLM.code===SF.water?SF.sand:MLM.code;o.grass=0;o.rock=0;o.mud=MLM.mud;o.salt=MLM.crust;o.sand=MLM.sand;
  o.ramp=0;o.mt=0;o.wet=0;o.wl=o.h;o.B=o.h;o.rk=0;o.k=0;o.tm=0;o.tin=0;return o;}
const rcOuter=mlCore;
""")
    r("function mlMat(u,v,o){mlZone(u,v,o);o.mud=Math.max(o.silt,o.peat);o.rock=0;\n  o.code=o.wl>ML_NONE+1&&o.wl>o.h+.12?SF.water:(o.silt>.5||o.peat>.5)&&o.moist>.5?SF.mud:o.sand>.5?SF.sand:o.grass>.5?SF.grass:o.trail<2.5?SF.trail:SF.dirt;return o;}",
      "function mlMat(u,v,o){mlZone(u,v,o);o.mud=Math.max(o.silt,o.peat,o.glow);o.rock=0;\n  o.code=o.wl>o.h+.12?SF.water:o.mud>.5&&o.moist>.5?SF.mud:o.crust>.5?SF.strip:o.sand>.5?SF.sand:o.trail<2.5?SF.trail:SF.dirt;return o;}")
    cut(r,S,"/* the grassland round it, out to the edge of the world: low swells, dry grass with bare patches */","/* (the mountain, the big dunes and the salt that lay round")
    cut(r,S,"function rcExtra(x,z,ctx,o){if(o)return o;","function core(x,z,ctx,o){")
    s=S(); a=s.index("/* (Look 8) what stands outside the high country's square: the off-road park's tracks"); b=s.index("function core(x,z,ctx,o){",a); assert b-a<900,b-a; r(s[a:b],"")
    r("  if(td>=EDGE+8)return rcExtra(x,z,ctx,mlCore(x,z,o));","  if(td>=EDGE+8)return mlCore(x,z,o);")
    r("const rimAt=(x,z)=>150*sst(RIM0,RIM1,Math.max(Math.abs(x),Math.abs(z)));","const rimAt=(x,z)=>0;   /* (no hills round the edge of the world: there is no edge) */")
    # ---------- nothing grows here but palms (a later step plants them), and no stones, logs or signs lie about
    if "function mlTrees(x0,z0,x1,z1,addTree){" in S(): cut(r,S,"function mlTrees(x0,z0,x1,z1,addTree){","/* the place's name for the screen */","function mlTrees(x0,z0,x1,z1,add){}\n")
    r("  if(ML&&inC(ML_A.x-5.4,ML_A.z+622.8))hcTrailhead(PB,colCirc);\n","")
    cut(r,S,"function hcTrailhead(B,solid){","function genStatic(cx,cz){")
    s=S(); a=s.find("    const G=3.6,zo={};for(let gz=Math.floor(z0/G)")
    if a>0: b=s.index("  if(!ML){const G=6.2,n=Math.floor(CH/G),cr={};",a); r("  if(ML){mlTrees(x0,z0,x1,z1,addTree);\n"+s[a:b],"  if(ML)mlTrees(x0,z0,x1,z1,addTree);\n")
    # ---------- the name of a place
    cut(r,S,"function mlPlace(u,v){","function core(x,z,ctx,o){","""function mlPlace(u,v){
  if(ML_E(u,v)<SP_EDGE){const o=mlZone(u,v,{});
    {const B=ML_BOG;if(u>B.u0-6&&u<B.u1+4&&Math.abs(v-B.v)<B.hw+3)return 'The Bog';}
    for(const H of ML_HOLES)if(Math.hypot(u-H.u,v-H.v)<H.L+3)return H.big?'The Mud Hole':'A mud hole';
    for(const M of HC_MUD)if(Math.hypot((u-M.u)/M.a,(v-M.v)/M.b)<1.05)return M.n;
    if(o.bar<7&&o.coast<30)return 'The Sandbar';
    {const W=HC_WATER[0],x=u-W.u,z=v-W.v,cs=Math.cos(W.r),sn=Math.sin(W.r);if(Math.hypot((x*cs+z*sn)/W.a,(-x*sn+z*cs)/W.b)<1.02)return W.n;}
    if(o.dc<17&&o.coast>-90)return u>560?'The Pass':'The Channel';
    if(o.trail<4.5){mlNear(ML_IDX.trail,ML_TR_F,u,v,MLT);if(MLT.n>=0)return 'The '+ML_TRAILS[MLT.n].name;}
    if(Math.hypot(u,v-650)<60)return 'The Beach Camp';
    if(o.coast<0){if(Math.hypot((u-SP_BAY.u)/SP_BAY.a,(v-SP_BAY.v)/SP_BAY.b)<1)return 'The Great Bay';if(o.coast>-160)return 'The shallows';}
    else{if(hcDune(u,v)>.5&&o.coast>70)return 'The Jump Dunes';if(v<-560&&u<-190)return 'The Spit';if(o.coast<75)return v>560?'The south beach':u>560?'The east beach':v<-480?'The north beach':'The west beach';
      return o.silt+o.peat>.4?'The mangroves':'The island';}}
  spFlats(u,v,SPF);const d=-SPF.h;
  if(SPF.glow>.5)return 'The Blue Mud';return d<0?'A dry bar':d<.13?'The Pan':d<.55?'Wheel deep':d<1.45?'A channel':'A hole';}

""")
    r("onSalt:(x,z)=>z<-14&&ML_E(x-ML_A.x,z-ML_A.z)-ML_A.old>ML_A.m};","spCoast,spFlats,spGroves:SP_GROVES,spFar:SP_FAR,spGlow:SP_GLOW,spTest:SP_TEST,\n  /* the flats: everywhere that is not the island. (The clock for the top speed runs there) */\n  onSalt:(x,z)=>{const u=x-ML_A.x,v=z-ML_A.z;return ML_E(u,v)>SP_EDGE||spCoast(u,v)<-12;}};")
    r("mlLevel,mlCore,mlPlace,rbR,hcWater:","mlLevel,mlCore,mlPlace,hcWater:")
    r("return {rcHard,rcHwy,rcTd,rcLay,rcNatural,rcOuter,RC_HX,rcX,rcMtn,genRange,","return {rcHard,rcHwy,rcTd,rcLay,rcNatural,rcOuter,RC_HX,rcX,genRange,")
    # ---------- outside the generator: no wall; the wheels' own finer ground asks for the crust's plates; no far squares for a mountain
    r("new GroundWorld(groundInto,WW.colliders,WG.HALF-30)","new GroundWorld(groundInto,WW.colliders)")
    r("td=new Float32Array(n*n),Z={};for(let j=0;j<n;j++)","td=new Float32Array(n*n),Z={fine:1};for(let j=0;j<n;j++)")
    r("const MLZB={};\nfunction mlBlock(","const MLZB={fine:1};\nfunction mlBlock(")
    s=S(); a=s.index("  if(!RANGE.todo){RANGE.todo=[];for(let tz=0;tz<=4;tz++)"); b=s.index("  if(CAM.last&&CAM.last.eye[1]>120)RANGE.hi=true;",a); r(s[a:b],"  if(!RANGE.todo)RANGE.todo=[];   /* (the mountain's own far squares: there is no mountain) */\n")
