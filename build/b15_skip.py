def apply(r,S):
    # ---- hydroplaning: at speed the water pushes UP on the tyres and the belly, so a fast entry lifts, goes light and skips
    r("function mlWater(dt,t){","""/* HOLLOW CREEK 4: HYDROPLANING. A tyre (or the belly) meeting water at speed is pushed up like a flat stone:
     lift = half the water's density x speed squared x the wetted area x the slope it meets the water at,
   and that slope steepens as it drops onto the water and flattens as it rises off it, which is what makes a skip die away by
   itself. With the load off, the tyres have less to grip with: steering, drive and brakes all go light until it settles.
   Nothing under about 25 mph */
const HCP={o:[0,0,0],T:[0,0,0],lift:0,im:0,rise:0,max:0};
function hcPlane(dt,t){const v=t.v,w=t.w,p=t.p,M=t.M,c=t.c,m=c.mass||2500,vh=Math.hypot(v[0],v[2]);HCP.lift=0;HCP.rise=0;t.hcPl=0;
  if(vh<9||!t.wheels||t.wheels.length!==4){for(const q of t.wheels||[])q.hcIm=0;return;}
  const gate=sst(9,16,vh),q=500*vh*vh*gate,ux=v[0]/vh,uz=v[2]/vh,up=sst(.72,.95,M[4]),W=m*9.81,T=HCP.T;let L=0,dr=0,ri=0,wr=0;T[0]=T[1]=T[2]=0;
  /* a light chop, an inch or so, more over deeper water; and the lift takes a moment to build under a tyre, and to leave it */
  const A0=WG.mlA,chop=(x,z,d)=>Math.min(.032,d*.16)*(Math.sin((x-A0.x)*.62+(z-A0.z)*.33)+.6*Math.sin((z-A0.z)*.81-(x-A0.x)*.27+1.7)),lag=1-Math.exp(-dt/.085);
  const push=(x,y,z,wid,len,tau,ca,cap,dep)=>{const dk=sst(.13,.26,dep);const rx=x-p[0],ry=y-p[1],rz=z-p[2],vy=v[1]+w[2]*rx-w[0]*rz,s=Math.max(0,Math.min(.5,tau-(vy<0?1.7:.35)*vy/vh)),F=Math.min(cap*W,q*wid*len*ca*s)*up;if(!(F>0))return;
    const D=F*(.02+.10*dk+(.25+.55*dk)*s);L+=F;dr+=D;const fx=-ux*D,fz=-uz*D;T[0]+=ry*fz-rz*F;T[1]+=rz*fx-rx*fz;T[2]+=rx*F-ry*fx;};
  for(const h of t.wheels){h.hcIm=0;const R=h.R,l=h.contact?0:h.len+R,x=h.contact?h.cp[0]:h.hpW[0]-M[1]*l,y=h.contact?h.cp[1]:h.hpW[1]-M[4]*l,z=h.contact?h.cp[2]:h.hpW[2]-M[7]*l,wl=mlWL(x,z);if(wl<-90){h.hcWt=0;continue;}
    const bed=mlBase(x,z)+mlRut(((x-MLS.x0)/MLS.C)|0,((z-MLS.z0)/MLS.C)|0),dep=wl-bed;if(dep<.015){h.hcWt=0;continue;}
    /* it takes a run of open water to climb up on it: a narrow creek is over before it starts */
    h.hcWt=Math.min(1,(h.hcWt||0)+dt);const run=sst(.16,.46,h.hcWt);wr+=run/4;
    if(!h.contact)ri+=Math.max(0,y-MLS.h0-bed)/4;
    const im=wl+MLS.h0+chop(x,z,dep)-y;if(im<=.008){h.hcTa=.04;continue;}h.hcIm=im;if(!h.contact){h.cp[0]=x;h.cp[1]=y;h.cp[2]=z;h.mlWdE=im;}
    /* the front half of the tyre below the waterline; the more it digs in the steeper the rubber it shows the water */
    const e=Math.min(im,R*.6),dk1=sst(.13,.26,dep);push(x,y,z,h.front?c.tyreW:(c.tyreWR||c.tyreW),Math.sqrt(2*R*e),h.hcTa=(h.hcTa||.04)+(.040+.125*sst(.05,.30,im)-(h.hcTa||.04))*lag,(.95+.30*dk1)*run,.42,dep);}
  /* the belly: front and back, once the sills reach the water */
  const clr=t.__mlClr===undefined?.557:t.__mlClr,hy=(c.hcg||.7)-clr;
  for(const a of [1.55,-1.35]){const x=p[0]+M[0]*a-M[1]*hy,y=p[1]+M[3]*a-M[4]*hy,z=p[2]+M[6]*a-M[7]*hy,wl=mlWL(x,z);if(wl<-90)continue;const im=wl+MLS.h0-y;if(im<=0||wl-mlBase(x,z)<.05)continue;
    push(x,y,z,1.5,Math.min(1.1,.25+im*2.2),a>0?.10:.05,.55*wr,.7,1);}
  if(L<=0){HCP.rise=ri;return;}
  const k=Math.min(1,1.7*W/L);
  /* one side meeting the water first rocks it and tugs at it, but it does not flip it: water gives way sideways */
  {const a=(T[0]*M[0]+T[1]*M[3]+T[2]*M[6])*.80,b=(T[0]*M[1]+T[1]*M[4]+T[2]*M[7])*.55;T[0]-=a*M[0]+b*M[1];T[1]-=a*M[3]+b*M[4];T[2]-=a*M[6]+b*M[7];}
  v[1]+=L*k/m*dt;v[0]-=ux*dr*k/m*dt;v[2]-=uz*dr*k/m*dt;T[0]*=k;T[1]*=k;T[2]*=k;const o=t.invI(HCP.o,M,T);w[0]+=o[0]*dt;w[1]+=o[1]*dt;w[2]+=o[2]*dt;
  HCP.lift=L*k/W;HCP.rise=ri;t.hcPl=HCP.lift;if(t===GAME.car)HCP.max=Math.max(HCP.max,HCP.lift);}
function mlWater(dt,t){""")
    r("  mlWater(dt,t);let res=0,zS=0,nZ=0;","  hcPlane(dt,t);mlWater(dt,t);let res=0,zS=0,nZ=0;")
    # riding up on the water, it only ploughs as deep as it really sits
    r("  const imm=Math.max(0,dw-.3+(.557-t.__mlClr)),wh=Math.min(dw,.94),","  const dwR=Math.max(0,dw-HCP.rise),imm=Math.max(0,dwR-.3+(.557-t.__mlClr)),wh=Math.min(dwR,.94),")
    # skimming tyres still throw water; slow motion only when it is clear of the water
    r("    if(!w.contact)continue;let ux=w.f[0]","    if(!w.contact&&!(w.hcIm>.008))continue;let ux=w.f[0]")
    r("const up=!t.wheels.some(w=>w.contact);S.air=up?","const up=!t.wheels.some(w=>w.contact||w.hcIm>.02);S.air=up?")
    # every slap throws a bigger sheet; skimming counts as touching the water, not as flying
    r("let on=0;for(const w of t.wheels)if(w.contact)on++;","let on=0;for(const w of t.wheels)if(w.contact||w.hcIm>.008)on++;const slap=1+1.1*Math.max(0,Math.min(1,((t.hcPl||0)-.75)*1.6));")
    r("n=fxCount(d*(Math.max(0,U-1.6)*(w.front?17:12)+spin*7)*K*dt)","n=fxCount(slap*d*(Math.max(0,U-1.6)*(w.front?17:12)+Math.min(spin,14)*7)*K*dt)")
    r("if(on){S.air=0;S.lastC=null;for(const w of t.wheels)if(w.contact){","if(on){S.air=0;S.lastC=null;for(const w of t.wheels)if(w.contact||w.hcIm>.008){")
