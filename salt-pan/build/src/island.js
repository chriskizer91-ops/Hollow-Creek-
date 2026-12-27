/* =====================================================================================
   SALT PAN: THE ISLAND, inside the square that has soil. One sea at level 0 (wl), everywhere, under the dry land too: a rut
   dug down to it fills. Only the mud holes hold their own water, a little higher.
   spCoast says how far inland a spot is, in metres (under 0: out in the water). The island is a square with its corners
   rounded off (Chocolate Soup and Red Gumbo lie far out in its south-west corner), and then: a wide bay eaten out of the
   north-west, the camp's own bay in the south, one in the east, and a spit of sand reaching west from the north cape.
   ===================================================================================== */
const spMin=(a,b,k)=>{const d=Math.abs(a-b);return d<k?Math.min(a,b)-(k-d)*(k-d)/(4*k):Math.min(a,b);},spMax=(a,b,k)=>-spMin(-a,-b,k);
const SP_BAY={u:-640,v:-560,a:440,b:430};
/* the spit: u, v, half as wide */
const SP_SPIT=[[-110,-596,64],[-196,-650,40],[-272,-681,31],[-352,-697,27],[-430,-694,25],[-500,-671,21],[-556,-632,15]];
function spCoast(u,v){
  const w1=fbm(u/270+1.7,v/270-3.2,2,951)-.5,w2=vn(u/70,v/70,953)-.5,au=Math.abs(u),av=Math.abs(v);
  let c=752-Math.cbrt(au*au*au+av*av*av);
  c=spMax(c,172-Math.hypot(u+590,v-598),70);                                                   /* the south-west corner, for the Soup */
  c=spMax(c,128-Math.hypot(u-596,v-552),90);                                                   /* the south-east point, for the dunes */
  c=spMin(c,Math.hypot(u-70,(v-905)*1.2)-250,110);                                             /* the camp's bay */
  c=spMin(c,Math.hypot((u-985)*1.05,v-95)-318,110);                                            /* the east bay */
  c=spMin(c,Math.hypot((u-270)*.8,v+950)-322,120);                                             /* the north bay */
  c=spMin(c,Math.hypot(u+1010,(v-215)*.86)-338,120);                                           /* the west bay */
  c=spMin(c,Math.hypot(u+815,v-505)-120,60);                                                   /* the channel's mouth, */
  c=spMin(c,Math.hypot(u-800,v+505)-125,60);                                                   /* and the pass, */
  c=spMin(c,Math.hypot(u-640,v+800)-245,90);                                                   /* and the corner north of it */
  c+=150*w1+32*w2;
  {const B=SP_BAY,q=Math.hypot((u-B.u)/B.a,(v-B.v)/B.b);if(q<1.6)c=spMin(c,(q-1)*430+80*w1+30*w2,50);}   /* the great bay */
  /* (looked at only where it can matter: 170 m off the spit nothing of the shore is left) */
  if(v<-380&&u<110&&u>-740){let d=-1e9;for(let i=0;i<SP_SPIT.length-1;i++){const a=SP_SPIT[i],b=SP_SPIT[i+1],ex=b[0]-a[0],ez=b[1]-a[1];let f=((u-a[0])*ex+(v-a[1])*ez)/(ex*ex+ez*ez);f=f<0?0:f>1?1:f;
    d=Math.max(d,a[2]+(b[2]-a[2])*f-Math.hypot(u-a[0]-ex*f,v-a[1]-ez*f));}c=spMax(c,d+26*w2,24);}
  return c;}
/* the dunes behind the south-east beach (the Jump Dunes' own recipe), none within 60 m of the water */
function hcDune(u,v){const w=130*(fbm(u/210-4.1,v/210+2,3,922)-.5)*2;return sst(290,400,u+w)*sst(120,235,v+w*1.7-.12*(u-500));}
/* the lie of the land behind the beaches: 1.2 to 3 m over the sea, lower where the mangrove mud is (SP_LOW: u, v, how far) */
const SP_LOW=[[-450,625,250],[40,-215,150],[185,400,130],[-172,556,110]];
function mlHills(u,v){let low=0;for(let q=0;q<SP_LOW.length;q++){const L=SP_LOW[q],x=u-L[0],z=v-L[1],e=x*x+z*z;if(e<L[2]*L[2])low=Math.max(low,sst(L[2],L[2]*.45,Math.sqrt(e)));}
  return (1.15+1.9*fbm(u/330+3.1,v/330-1.7,2,841)+.35*(vn(u/47,v/47,842)-.5))*(1-.42*low);}
/* where the palms stand: on low sandy mounds. u, v, how wide the mound (m), how high, how many palms: 108 in 19 groves.
   The rest of the plan, for the step that plants them, in its own words (144 in all):
     rows   ['Palm Road',1310,1430,22,8.5,0] and ['Palm Road',3240,3400,22,8.5,0]     two avenues, 28 palms
     alone  [690,560] [-640,680] [420,-590] [-120,-640] [610,-160] [240,-185] [-640,-20] [-694,560]
     clear  [0,645,15] [640,-90,8] [250,-150,12] [372,440,14] [430,470,14] [-228,598,10] [141,549,14] [-580,60,10] */
const SP_GROVES=[
  [-49,678,24,.7,7],[56,614,20,.6,5],[162,668,24,.7,6],[330,690,26,.7,7],[-190,676,22,.6,4],
  [668,420,24,.7,6],[640,120,22,.6,5],[645,-60,24,.7,6],[676,-206,18,.6,5],[590,-474,20,.6,5],
  [300,-600,28,.8,8],[60,-608,24,.7,6],[-215,-661,18,.6,5],[-440,-697,14,.4,4],
  [-298,-90,24,.7,6],[-528,60,24,.7,7],[-646,300,22,.7,6],[232,-330,22,.6,6],[250,-140,20,.6,4]];
const MLN={d:0,t:0,n:-1,i:0,f:0},MLT={d:0,t:0,n:-1,i:0,f:0};
/* the dry land at a spot with nothing dug into it, over the sea; c: how far inland it is */
function spLand(u,v,c){const beach=.02*c+(c>0?.00013*c*c:0);return c>210?mlHills(u,v):spMin(beach,mlHills(u,v),.5);}
/* the ground is worked out twice as fine as the picture's own layer for the wheels (o.fine): only there do the salt
   crust's plates show, ridges 2 cm high round plates 7 m across: at 2.56 m apart they would be specks */
function spPlates(u,v){const x=u/7,z=v/7,ix=Math.floor(x),iz=Math.floor(z);let a=9,b=9;
  for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){const dx=ix+i+.15+.7*hs(ix+i,iz+j,968)-x,dz=iz+j+.15+.7*hs(ix+i,iz+j,969)-z,d=dx*dx+dz*dz;if(d<a){b=a;a=d;}else if(d<b)b=d;}
  return .022*sst(.13,.02,Math.sqrt(b)-Math.sqrt(a));}
/* past here nothing of the island is left, neither its channel nor its sandbar: only the flats */
const SP_EDGE=1010,SPF={};
function mlZone(u,v,o){
  const e=ML_E(u,v),c=e<SP_EDGE?spCoast(u,v):-1e3,sea=c<16;
  let h,clay=0,silt=0,peat=0,sand=1,crust=0,glow=0,wl=0,moist=0,trail=99,bar=99,dc=1e9,hcM=0,dry=0;
  if(sea){spFlats(u,v,SPF);h=SPF.h;silt=SPF.silt;crust=SPF.crust;glow=SPF.glow;sand=1-silt-crust-glow;
    if(o.fine&&crust>.05&&h>.02)h+=spPlates(u,v)*crust*sst(.02,.05,h);}
  if(c>-1e3){
    const n1=vn(u/9,v/9,831)-.5,n3=vn(u/3.3,v/3.3,833)-.5,land=sst(-14,2,c);
    if(sea){
      /* in the great bay the bed goes down to wheel depth toward its middle; along the shore it is all firm sand */
      const q=Math.hypot((u+520)/190,(v+405)/185)+.9*(vn(u/120+2,v/120,954)-.5);if(q<1){const k=sst(1,.55,q);h=h+(Math.min(h,-.40)-h)*k;silt+=(.8-silt)*k;crust*=1-k;sand=1-silt-crust-glow;}
      {const k=sst(-150,-50,c);silt*=1-k;crust*=1-k;glow*=1-k;h=h+(Math.min(h,-.05)-h)*k;}
      h=spMax(h,.02*c,.03);if(c>0)h=h+(spLand(u,v,c)-h)*sst(0,16,c);sand=1-silt-crust-glow;}
    else h=spLand(u,v,c);
    /* behind the beach the green ground, with sand showing through in patches; dunes and palm mounds are all sand */
    let green=sst(74,120,c)*sst(.76,.58,vn((u*.87-v*.5)/72+4.1,(u*.5+v*.87)/72,952)+.16*n1);
    const dune=c>40?hcDune(u,v)*sst(55,125,c):0;if(dune>0){h=h*(1-dune)+(1.9+hcJumps(u,v))*dune;green*=1-sst(.05,.5,dune);}
    let mound=0;for(let q=0;q<SP_GROVES.length;q++){const G=SP_GROVES[q],x=u-G[0],z=v-G[1],R=G[2]*1.3;if(x>R||x<-R||z>R||z<-R)continue;const k=sst(1.3,.25,Math.sqrt(x*x+z*z)/G[2]+n1*.2)*sst(3,26,c);mound=Math.max(mound,k);h=Math.max(h,Math.min(h+G[3]*k,h*.4+(.75+G[3])*k));}
    green*=1-sst(.1,.5,mound);sand-=green;if(sand<0)sand=0;
    /* the lagoon: a hub-deep shelf all down its west side, then away to 3 m; its sand is white */
    {const W=HC_WATER[0],x=u-W.u,z=v-W.v,R=W.a*1.7;if(x<R&&x>-R&&z<R&&z>-R){const cs=Math.cos(W.r),sn=Math.sin(W.r),a=(x*cs+z*sn)/W.a,b=(-x*sn+z*cs)/W.b,r=Math.hypot(a,b)*(1+W.w*(fbm(u/W.s,v/W.s,2,927)-.5)*2);
      if(r<1){h=-W.dep(r,a,b,u,v);sand=1;silt=0;}
      else if(r<1.5){h+=(Math.min(h,.01+1.9*sst(1,1.5,r))-h)*sst(1.5,1.3,r);sand+=(1-sand)*sst(1.22,1.1,r);if(silt>0)silt*=1-sst(1.22,1.02,r);}}}
    /* the channel through the island: a shelf along each bank, then the drop. It opens out to both coasts, and past them it
       shoals away over the flats, as they do */
    mlNear(ML_IDX.creek,ML_CL_F,u,v,MLN);dc=MLN.d;
    if(dc<75){const out=sst(90,-60,c),hw=(7+4*vn(MLN.i/9,0,835))*(1+1.3*out),D=.60+.30*vn(MLN.i/16,5,836),run=sst(-265,-120,c)*sst(1000,900,e),x=dc-hw-6;
      if(x<0){const dep=.32*sst(0,-5,x)+D*sst(hw,hw*.3,dc);h+=(Math.min(h,-dep)-h)*run;const k=sst(0,-5,x)*run;silt+=(.55-silt)*k*(1-out);crust*=1-k;glow*=1-k;}
      else if(c>-20){h=Math.min(h,.004*x+.055*Math.max(0,x-4-10*vn(u/40,v/40,837))+5*sst(40,69,x));
        /* (its banks: mangrove mud, more of it toward the south-west; bare sand on the way out through the pass) */
        silt=Math.max(silt,sst(26,4,x)*(1-out)*sst(.36,.52,vn(u/60,v/60,838)+.25*sst(100,-300,u)));}
      sand=Math.min(sand,1-silt);}
    /* the trails: sand tracks worn a little into the ground. Over low ground they lie on a bank of their own; where one
       crosses the channel there is a ford, wheel deep, firm sand from side to side */
    let ford=0;
    if(c>-60){mlNear(ML_IDX.trail,ML_TR_F,u,v,MLT);
      if(MLT.n>=0&&MLT.d<9){const T=ML_TRAILS[MLT.n],d=MLT.d;
        if(!T.bar){const wide=T.road?1:0,k=sst(7.5+wide,3.2+wide,d);ford=sst(26,15,dc)*k;
          h+=(Math.max(h,ford>0?-.40+(.44+.40)*sst(13,24,dc):.44)-h)*k;silt*=1-k;clay*=1-k;peat*=1-k;sand+=(1-sand)*k;
          trail=d;if(d<3.6){if(ford<.5)h-=.14*sst(3.6,1.6,d)*sst(.2,.44,h);}}}}
    /* the Bog: the ground laid level round its pits */
    {const B=ML_BOG,f=(u-B.u0)/(B.u1-B.u0),dv=Math.abs(v-B.v);if(f>-.5&&f<1.3&&dv<B.hw+26){
      if(B.lv===null)B.lv=mlHills((B.u0+B.u1)/2,B.v);
      const k=sst(B.hw+26,B.hw+7,dv)*sst(-.5,-.3,f)*sst(1.3,1.1,f);h+=(B.lv-h)*k;}}
    /* the mud holes: each a pool at its own level, the bed under it; the big one dug deep */
    let pool=0;
    for(let q=0;q<ML_HOLES.length;q++){const H=ML_HOLES[q],x=u-H.u,z=v-H.v,R=H.L+8;if(x>R||x<-R||z>R||z<-R)continue;const cs=Math.cos(H.r),sn=Math.sin(H.r),a=(x*cs+z*sn)/H.L,b=(-x*sn+z*cs)/H.W,r=Math.hypot(a,b)+n3*.12;
      if(r<1.5){if(H.lv===null)H.lv=H.bog?(ML_BOG.lv===null?(ML_BOG.lv=mlHills((ML_BOG.u0+ML_BOG.u1)/2,ML_BOG.v)):ML_BOG.lv)-.14:mlHillsAt(H)-.14-.12*(H.big||0);const k=sst(1.5,1,r),t=sst(1.5,1,r);
        h=r<1?Math.min(h,H.lv-H.d*sst(1,.15,r)):h+(Math.max(H.lv+.12,Math.min(h,H.lv+.4))-h)*k;if(r<1)wl=H.lv;pool=Math.max(pool,1-.5*sst(1,1.5,r));
        clay=Math.max(clay,(H.c!==undefined?H.c:H.big?.7:.35)*t);if(H.big||H.tr===1||H.tr===3)silt=Math.max(silt,(1-clay)*t);sand*=1-t;}}
    /* the mangrove mud: every hole its own kind (HC_MUD): how deep, how wet, how lumpy, what it is made of */
    for(let q=0;q<HC_MUD.length;q++){const M=HC_MUD[q],x=u-M.u,z=v-M.v,R=Math.max(M.a,M.b)*2.1;if(x>R||x<-R||z>R||z<-R)continue;const cs=Math.cos(M.r),sn=Math.sin(M.r),a=(x*cs+z*sn)/M.a,b=(-x*sn+z*cs)/M.b,r=Math.hypot(a,b)*(1+.34*(fbm(u/31+q*5.1,v/31,2,928)-.5)*2);if(r>1.4)continue;
      if(M.lv===null)M.lv=mlHills(M.u,M.v)-.15;const L=M.lv,k=sst(1.4,1,r),in1=sst(1,.72,r);h+=(L+.10-h)*k;
      if(r<1){const lump=M.rut?.5+.5*Math.sin((-x*sn+z*cs)/M.lum*6.283+2.2*vn(u/14,v/14,929))*(.6+.4*vn(u/6,v/6,930)):fbm(u/M.lum+q*3.3,v/M.lum,2,929);
        const dep=M.d*in1*(M.flat+(1-M.flat)*sst(.25,.75,lump));h=L-dep+.05*(vn(u/1.9,v/1.9,931)-.5);const w=L-M.w;if(w>h-.6)wl=w;}
      const s=sst(1.12,.93,r);hcM=Math.max(hcM,s);clay=clay*(1-s)+M.clay*s;silt=silt*(1-s)+M.silt*s;peat=peat*(1-s)+M.peat*s;sand*=1-s;pool=Math.max(pool,M.m*s);}
    {const t=clay+silt+peat+sand+crust+glow;if(t>1){clay/=t;silt/=t;peat/=t;sand/=t;crust/=t;glow/=t;}}
    /* the sandbar: a strip of firm sand 7 to 10 m wide, its top awash: here a hand over the water, there a finger under */
    if(c<40&&u<-60&&v<150){mlNear(ML_IDX.trail,ML_TR_F,u,v,MLT);const T=MLT.n>=0?ML_TRAILS[MLT.n]:null;
      if(T&&T.bar){bar=MLT.d;const s=MLT.i+MLT.f,hw=3.6+1.4*vn(s/14,3,955),k=sst(hw+8,hw,bar)*sst(40,16,c),top=.018+.075*(vn(s/11,1,956)-.42);
        if(k>0){h+=(Math.max(h,top)-h)*k;silt*=1-k;crust*=1-k;glow*=1-k;sand+=(1-sand)*k;}}}
    moist=pool;dry=dune;}
  /* how wet it is goes by how high it lies over the sea: soaked at the water's edge, damp for a hand's height (a bar's
     top is firm enough to be stood on by RESET), dry sand from half a metre up */
  const m=1-.60*sst(.005,.055,h)-.17*sst(.08,.6,h);
  o.h=h;o.clay=clay;o.silt=silt;o.peat=peat;o.sand=sand;o.crust=crust;o.glow=glow;o.moist=Math.max(moist,dry>0&&h>.6?m+(.24-m)*dry:m);o.wl=wl;o.trail=trail;o.bar=bar;o.dc=dc;o.coast=c;o.mudk=hcM;
  /* (what the older parts of the page still ask for) */
  o.grass=0;o.wood=0;o.pave=0;o.strip=0;o.stripD=99;o.rv=0;o.rvD=1e9;o.rvW=0;o.lake=0;o.trk=0;o.jmp=0;o.isle=0;return o;}
/* (a mud hole's own level: the land round it, without it) */
function mlHillsAt(H){const dc=mlNear(ML_IDX.creek,ML_CL_F,H.u,H.v,{d:0}).d;return Math.max(.44,Math.min(spLand(H.u,H.v,spCoast(H.u,H.v)),.055*(dc-30)))-.14;}
