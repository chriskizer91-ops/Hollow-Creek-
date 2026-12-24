import re
GAMEJS=r'''
/* HOLLOW CREEK: THE LAP AND THE TEN PLACES. The Creek Loop is a lap of a little over a mile: across the line at the south end either way
   and the clock runs; both fords, all the way round, back over the line. Best kept for each SUV. And ten places to find, kept too */
const HCL={P:null,cum:null,L:0,i:-1,on:false,dir:0,t:0,lost:0,done:0,card:null,cardT:-99,best:(()=>{try{return JSON.parse(localStorage.getItem('hollow:lap')||'{}')||{};}catch(e){return {};}})(),last:null,near:0};
const HCF={L:[['trailhead','The Trailhead',0,650,26],['jumps','The Jump Dunes',480,420,60],['mirror','The Mirror',-470,-330,120],['lake','The Lake',360,-215,70],['grass','The Rolling Grass',-430,-20,90],['gumbo','Red Gumbo',-340,640,50],['soup','Chocolate Soup',-560,610,46],['bog','The Black Bog',40,-215,50],['salt','The Salt',0,-1250,500],['dune','The Great Dune',0,2050,450]],
  got:(()=>{try{return JSON.parse(localStorage.getItem('hollow:found3')||'{}')||{};}catch(e){return {};}})()};
function hcLapPath(){const P=WG.mlTrails[0].pts,a=[];let k0=0,bd=1e9;for(let i=0;i<P.length*.4;i++){const d=Math.hypot(P[i][0]-70,P[i][1]-460);if(d<bd){bd=d;k0=i;}}for(let i=k0;i<P.length-1;i++)a.push(P[i]);HCL.P=a;const c=[0];for(let i=1;i<=a.length;i++){const p=a[i-1],q=a[i%a.length];c.push(c[i-1]+Math.hypot(q[0]-p[0],q[1]-p[1]));}HCL.cum=c;HCL.L=c[a.length];}
function hcLapKey(){return mlIsStock(GAME.car)?'stock':'crawler';}
function hcLap(dt,t){
  if(!HCL.P)hcLapPath();const A=WG.mlA,u=t.p[0]-A.x,v=t.p[2]-A.z,P=HCL.P,n=P.length;
  /* the places */
  if((HCL.near-=dt)<=0){HCL.near=.4;for(const q of HCF.L)if(!HCF.got[q[0]]&&Math.hypot(u-q[2],v-q[3])<q[4]&&(q[0]!=='trailhead'||t.speed>1)){HCF.got[q[0]]=1;const k=HCF.L.filter(z=>HCF.got[z[0]]).length;try{localStorage.setItem('hollow:found3',JSON.stringify(HCF.got));}catch(e){}
      say(k>=10?q[1].toUpperCase()+': THAT IS ALL TEN':'FOUND '+q[1].toUpperCase()+'  '+k+' OF 10',3.4,PAL.gold);break;}
    }
  /* where along the loop: looked for near where it was, so the far side of a bend can't be mistaken for it */
  let bi=-1,bd=1e9;const w=HCL.i<0?n:14;for(let k=-w;k<=w;k++){const i=((HCL.i<0?0:HCL.i)+k+n*4)%n,d=(P[i][0]-u)**2+(P[i][1]-v)**2;if(d<bd){bd=d;bi=i;}if(HCL.i<0&&k>=0)break;}
  if(HCL.i<0)for(let i=0;i<n;i++){const d=(P[i][0]-u)**2+(P[i][1]-v)**2;if(d<bd){bd=d;bi=i;}}
  bd=Math.sqrt(bd);const was=HCL.i;HCL.i=bd<26?bi:-1;
  if(HCL.on){HCL.t+=GAME.sdt||dt;if(bd>24){HCL.lost+=dt;if(HCL.lost>6||HCL.i<0&&HCL.lost>3){HCL.on=false;HCL.card={h:'Creek Loop',c:'#ffc857',b:'Lap dropped',s:'Back on the trail, cross the line again'};HCL.cardT=APP.t;}}else HCL.lost=0;}
  if(was<0||HCL.i<0||was===HCL.i)return;
  let st=HCL.i-was;if(st>n/2)st-=n;if(st<-n/2)st+=n;HCL.go=(HCL.go||0)+st;
  /* over the line: between the loop's last point and its first */
  const cross=(was>n*.8&&HCL.i<n*.2)?1:(was<n*.2&&HCL.i>n*.8)?-1:0;
  if(cross){
    if(HCL.on&&cross===HCL.dir&&Math.abs(HCL.go)>n*.85){const k=hcLapKey()+(cross>0?'':'R'),b=HCL.best[k],T=HCL.t,rec=!b||T<b;if(rec){HCL.best[k]=T;try{localStorage.setItem('hollow:lap',JSON.stringify(HCL.best));}catch(e){}}
      HCL.last=T;HCL.card={h:'Creek Loop',c:'#ffc857',b:fmtLap(T),s:rec?(b?'New best, by '+(b-T).toFixed(2)+' s':'First lap on the board'):'Best '+fmtLap(b)+'  (+'+(T-b).toFixed(2)+')'};HCL.cardT=APP.t;buzz(30);}
    HCL.on=true;HCL.dir=cross;HCL.t=0;HCL.lost=0;HCL.go=0;}}
function hcTaskCard(){if(HCL.card&&APP.t-HCL.cardT<6)return HCL.card;
  if(!HCL.on||HCL.t<.2)return null;const b=HCL.best[hcLapKey()+(HCL.dir>0?'':'R')];return {h:'Creek Loop',c:'#ffc857',b:fmtLive(HCL.t),s:(b?'Best '+fmtLap(b)+'  ·  ':'')+Math.round(Math.min(1,Math.max(0,Math.abs(HCL.go||0)/HCL.P.length))*100)+'%'};}
'''
def apply(r,S):
    r("function hcLap(dt,t){}\n",GAMEJS)
    r("  if(o&&g){const dx=g.x-t.p[0]","  if(!o)o=hcTaskCard();\n  if(o&&g){const dx=g.x-t.p[0]")
    r("mlPlaces:ML_PLACES,mlTrails:","rbR,hcWater:HC_WATER,hcMud:HC_MUD,mlPlaces:ML_PLACES,mlTrails:")
    # the big waters are kept clear: reeds only along their shores
    r("      kind=4;R=.080;G=.116;D=.025;","""      {let q=0;for(const W of WG.hcWater)if(W.a>100){const cs=Math.cos(W.r),sn=Math.sin(W.r),x=u-W.u,y=v-W.v;if(Math.hypot((x*cs+y*sn)/W.a,(-x*sn+y*cs)/W.b)<.95)q=1;}for(const M of WG.hcMud)if(Math.hypot((u-M.u)/M.a,(v-M.v)/M.b)<1.15&&rand()<.88)q=1;if(q||wet>.0&&rand()<.55)continue;}
      kind=4;R=.080;G=.116;D=.025;""")
    # ---- the trails, all inside the valley
    s=S()
    def pts(name,new):
        i=s.index("{name:'"+name+"',pts:mlLine("); j=s.index(")}",i)
        r(s[i:j],"{name:'"+name+"',pts:mlLine("+new)
    pts('Ridge Trail','[[-20,-44],[-84,-130],[-110,-260],[-60,-400],[20,-520],[60,-610]]')
    s=S(); pts('Gumbo Trail','[[-74,40],[-170,-40],[-270,-130],[-340,-215]]')
    s=S(); pts('Deer Run','[[300,40],[372,60],[440,130],[470,250],[440,380],[380,480],[300,560],[230,598]]')
    s=S(); pts('Field Track','[[-170,606],[-60,640],[0,650],[110,630],[230,598],[300,560]]')
    s=S(); pts('River Road','[[-170,606],[-270,560],[-400,540],[-480,470],[-560,380],[-590,240],[-560,90],[-500,-60],[-440,-190]]')
    s=S(); r("{name:'River Road',","{name:'West Track',")
    for nm,o in (('Track Road',1500),('Lake Road',1600),('Far Side Road',1700)):
        s=S(); pts(nm,f'[[{o},{o}],[{o+12},{o+6}],[{o+24},{o+10}]]')
    # the quarry, the clay pan and the air strip are gone from the valley
    r("const ML_QUARRY={u:300,v:912,","const ML_QUARRY={u:1900,v:1500,"); r("const ML_CLAY={u:-470,v:-300};","const ML_CLAY={u:1900,v:900};"); r("const ML_STRIP={u0:-60,u1:340,v:690,","const ML_STRIP={u0:1500,u1:1900,v:1300,")
    # ---- the fords on the loop and the west track: a firm gravel bar right across, hub deep
    r("  if(MLT.d<3.6){trail=MLT.d;","  if(MLT.n>=0&&MLT.d<7&&dc<hw+7&&(MLT.n===0||MLT.n===5)){const k=sst(7,3.4,MLT.d);h=h+(Math.max(h,ML_CL-.46+.05*n1)-h)*k;silt*=1-k;peat*=1-k;clay*=1-k;sand=sand*(1-k)+.9*k;}\n  if(MLT.d<3.6){trail=MLT.d;")
    # ---- names
    s=S(); i=s.index("const ML_PLACES=[["); r(s[i:i+18],"""const ML_PLACES=[['TRAILHEAD',0,650,'camp',1],['THE JUMP DUNES',500,420,'sand',1],['THE MIRROR',-470,-330,'water',1],['THE LAKE',440,-265,'water',1],['THE ROLLING GRASS',-400,-20,'hill',1],['RED GUMBO',-340,640,'hole',1],['CHOCOLATE SOUP',-560,610,'hole'],['THE BLACK BOG',40,-215,'bog'],['THE RUT FIELD',185,400,'hole'],['MUD HOLE',-172,556,'hole'],['THE OASIS',560,330,'water'],['BRINE POOLS',60,-660,'water'],['LOWER FORD',-24,150,'ford'],['CREEK LOOP',80,460,'trail']];
const ML_PLACES_OLD=[[""")
    r("  if(o.dc<200&&o.h<1.5)return 'The Bottoms';if(Math.hypot(u,v-650)<70)return 'The Trailhead';if(v<-480)return 'The Ridge';","  if(hcEdgeN(u,v)>.5)return 'The salt edge';if(hcDune(u,v)>.5)return 'The Jump Dunes';\n  if(o.dc<200&&o.h<1.5)return 'The Bottoms';if(Math.hypot(u,v-650)<70)return 'The Trailhead';if(u<-60&&v<450)return 'The Rolling Grass';")
    r("  if(o.trail<3.6){mlNear(ML_IDX.trail,ML_TR_F,u,v,MLT);if(MLT.n>=0)return ML_TRAILS[MLT.n].name;}\n  if(o.wl>ML_NONE+1","  for(const W of HC_WATER)if(Math.hypot((u-W.u)/W.a,(v-W.v)/W.b)<1.05)return W.n;for(const M of HC_MUD)if(Math.hypot((u-M.u)/M.a,(v-M.v)/M.b)<1.05)return M.n;\n  if(o.trail<3.6){mlNear(ML_IDX.trail,ML_TR_F,u,v,MLT);if(MLT.n>=0)return ML_TRAILS[MLT.n].name;}\n  if(o.wl>ML_NONE+1")
    r("if(e<A.m)return 'Edge of the high country';","if(e<A.m)return z<0?'The salt edge':'The big dunes';if(!WG.TOWNLESS)return z<0?'The salt flats':z<WG.RC_ZF-60?'The big dunes':'The Great Dune';")
    r("for(const J of ML_JUMPS){const s=J.g+J.A.far-14;ML_PLACES.push(","for(const J of ML_JUMPS){const s=J.g+J.A.far-14;ML_PLACES_OLD.push(")
    # ---- the front page
    s=S(); i=s.index("const RC_STARTS=["); j=s.index("}}];",i)+4
    r(s[i:j],"const hcAt=(u,v,yaw)=>()=>[WG.mlA.x+u,WG.mlA.z+v,yaw];\nconst RC_STARTS=[{id:'trail',name:'Trailhead',at:()=>[HOME[0],HOME[1],HOME[2]]},{id:'jumps',name:'Jump Dunes',at:hcAt(372,440,0)},{id:'mirror',name:'The Mirror',at:hcAt(-262,-232,2.70)},{id:'lake',name:'The Lake',at:hcAt(226,-128,.55)},{id:'grass',name:'Rolling Grass',at:hcAt(-90,0,3.1416)},{id:'mud',name:'Mud Country',at:hcAt(-228,598,-2.78)}];")
    r("</svg>City · High Country · Salt · Summit</div>","</svg>Hollow Creek</div>")
    r("'One map: the town, the high country round it, the salt and the dunes beyond. Jump anywhere on the big map.'","'Open country: grass, dunes, water, mud and salt. Go get the shot.'")
    r("#rcJobs,#gfx,#res{display:none!important}","#rcJobs,#gfx,#res,#rcMore,#rcRec{display:none!important}")
    r("<button data-at=\"day\">Afternoon</button>","<button data-at=\"day\">Morning</button>")
    # (the other games' challenges are never offered here; they only must not trip over the shorter trails)
    r("const T=WG.mlTrails.find(t=>t.name===name),A=WG.mlA;return chResample(T.pts.slice(i0,i1).map(","const T=WG.mlTrails.find(t=>t.name===name)||WG.mlTrails[0],A=WG.mlA,Q=T.pts.slice(i0,i1);return chResample((Q.length>12?Q:WG.mlTrails[0].pts).map(")
    r("const ML_CLIMB=Object.assign({u:40,v:-486,","const ML_CLIMB=Object.assign({u:1500,v:1500,")
