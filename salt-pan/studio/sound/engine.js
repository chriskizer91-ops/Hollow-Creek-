/* =====================================================================================
   THE ENGINE. Exhaust, intake, blower, block, starter, gearbox, driveline: worked out from the crankshaft on, no recording and no loop anywhere.

   What happens, and how it is worked out here
     1 THE CRANK  turns as fast as the drive's notes say; but between two strokes it really hurries and drags, because every compression holds it back. While the starter turns it, and after
                  the key is off, no note is needed: starter, friction, compression and the fires themselves decide, and it comes to rest where a compression catches it, and rocks back.
     2 CYLINDERS  eight, each with its own gas: how much, how hot, what pressure. The piston squeezes it, the fire heats it (a little different each time; after a lame fire the next one is
                  stronger, because fuel stayed behind; no two breaths are quite as full, no two fires come at quite the same moment). The valves let it out: as fast as sound at first, slower later.
                  The cam is a sharp one: it opens in earnest, so each puff has an edge, and at idle it wants more air and a late fire: that is the burble. No pulse shape is drawn by hand. With the key
                  off the same cylinders just pump air. On the starter one or two cough; from the first one that opens at the catch they all fire.
     3 PIPES      each cylinder pushes into a pipe of its own, no two quite the same length; four meet, the bank's pipe follows; the far bank's has further to go and enters the silencer a chamber
                  later; then one tail pipe. Waves run both ways in all of them at once (192 000 steps a second), hot gas faster than cool. Strong waves run faster than weak ones, so the fronts
                  steepen: that is the crack in a big engine's voice. What leaves the tip is the change of the flow there, in true pascals.
     4 TURBULENCE where pipes meet, and at the tip, the stream tears itself up; it roars as the flow of that very moment does, with a pitch that rises with its speed.
     5 INTAKE     the cylinders' gulps and the blower's pockets draw at the airbox and the snorkel. THE BLOWER: whenever a pocket opens, the pressed air falls back into it: a knock, six to a turn of
                  the rotors, no two pockets the same. That is its whine; more boost, more whine. THE LAST SIGH: with the key off the air goes on hissing through the shut throttle until the space
                  behind it is full, a little longer than the engine turns.
     6 IRON       32 valve blows, piston slap, injectors, the fire's own push on the block, each at its own crank angle, into the block's resonances. The fan's blades, unevenly spaced.
     7 GEARS      every tooth of every pair that carries load, each with its small fault, into the ringing case. Slack in the driveline: a blow when the pull changes sides.
                  A change of gear: dogs out; dogs in, skipping over each other two or three times before they fall home, steel on steel.
     8 STARTER    relay, solenoid, pinion against the ring gear. Every one of the 153 worn teeth that comes past is a blow of its own, every tenth one harder (the pinion runs out of true), all of them harder
                  while a compression holds the crank back; past the top the crank runs ahead and they rattle in their slack: rr-RR-rr-RR. The brushes spark over 23 bars, no two sparks alike.
   ===================================================================================== */
'use strict';
const P={sr:192000,                                     /* steps a second inside the pipes */
  /* the engine: bore, stroke, rod, squeeze; valves: open, close (degrees after the firing top), diameter, lift */
  bore:.1175,stroke:.12,rod:.172,cr:8.8,ex:{o:106,c:384,d:.047,l:.0155,r:1.2},in:{o:336,c:602,d:.058,l:.0165,r:1.55},burn:[700,58],eta:.40,fr:[156,.03],inertia:.8,
  rest:348,torque:602,                                  /* where the crank stood, and how hard the starter pulls: so that the first full fire leaves the tip when the notes catch */
  late:[4,5,17,7],lump:.08,uneven:[.035,.20,.10,.30],fill:[.06,.09],          /* when the fire comes, degrees behind its best moment: pulling (and how unevenly), idling (and how unevenly); the pressure the big cam needs to idle; how unlike the fires are: from cylinder to cylinder, from turn to turn pulling, more at idle, more when pushed */
  /* pipes: metres, bore, speed of sound, wadding 0..1 */
  prim:[.92,.98,.95,1.01,.96,.93,1.0,.94],pBore:.054,pC:600,coll:[.45,.089,565,.02],pipeA:[1.15,.076,535,.02],pipeB:[1.6,.076,530,.02],
  dead:[.15,.2,480,.62],ch1:[.24,.2,480,.32],neck:[.036,.036,475,.2],ch2:[.27,.2,470,.32],tail:[[.95,.089,450,.02],[.62,.089,425,.02]],
  steep:.4,sigh:.0006,plenum:.016,hand:[1.14,.70,.72],                     /* the hiss at the shut throttle, the room behind it; the tail pipe's fader while it pulls, idles, is pushed (not physics: a wish, 1 1 1 leaves it as worked out) */
  hiss:.018,bends:[2,2.5,2,3.2],weight:4,roarIn:.36,roarOut:1,                         /* how strongly fronts steepen; turbulence at the junctions and at the tip */
  exhaust:1,intake:1,shell:1,block:1,valves:1,blower:1,fan:1,gears:1,clunk:.62,starter:1.35,pump:.6,   /* a hand on each part (1 = as worked out) */
  /* wheels with teeth. rotor: blower turns for each of the engine's; low: the transfer case's planet set, sun and ring; axle: pinion's teeth */
  rotor:1.3,ring:153,pinion:10,low:[36,59],axle:[10,41],box:[[21,34],[27,29,17],[25,24]],
  at:{tip:[-2.30,.66,.55],shell:[-.95,.68,.15],snorkel:[.25,2.05,1.0],bay:[1.35,1.0,0],starter:[.75,.72,.3],box:[.1,.55,0],axle:[-1.4,.5,0],pump:[-1.55,.72,-.35]},
  aim:1};                                               /* a tail pipe's top end goes out behind it, the bay's to the front and sides: 0 leaves that out */
module.exports=(K,N,opt={})=>{
const G=Object.assign({},P,opt),{SR,TAU,clamp,lerp,ss,bq}=K,ev=N.events,sr=G.sr,OS=sr/SR,dt=1/sr,P0=101325,Rg=287,GA=1.33,D=K.dice(opt.seed||1104),nC=8,ang=N.dsp.ang,bank=N.dsp.bank,marks=[],mark=(t,what)=>marks.push({t:+t.toFixed(4),what}),RPM=TAU/60;
const tk=(n,m,s)=>N.track(n,{med:m,sig:s}),fr=r=>G.fr[0]+G.fr[1]*r;
/* ---------- what the notes say, 240 times a second ---------- */
const T={rpm:tk('rpm',.03,.014),Te:tk('Te',.03,.01),st:tk('st',0,0),boost:tk('boost',.03,.02),thr:tk('thr',.03,.015),load:tk('load',.03,.015),speed:tk('speed',.03,.02),drv:tk('Tdrv',.05,.012),lock:tk('locked',0,0),gear:tk('gear',0,0),sh:tk('shiftT',0,.0),lo:tk('lo',0,0),wr:N.track(i=>(N.raw('w2_w',i)+N.raw('w3_w',i))/2)};
const wheel=(()=>{const X=N.track('w2_w',{med:.06,sig:.014}),Y=N.track('w3_w',{med:.06,sig:.014});return X.map((v,i)=>(v+Y[i])/2);})();
/* what the fires must give: brake torque and friction; while it catches, from how fast the revs climb. Off the gas a little is still burnt; while a gear changes nothing */
const Tind=N.track(i=>{const r=T.rpm[i],s=T.st[i];if(s===0||s===1||s===4)return 0;let q;if(s===2||(s===3&&T.Te[i]<-150&&T.speed[i]<.3&&T.thr[i]<.02)){const a=(T.rpm[Math.min(N.n-1,i+3)]-T.rpm[Math.max(0,i-3)])*RPM/(6/240);q=Math.max(70,fr(r)+a*.42);}else q=T.Te[i]+fr(r);if(T.sh[i]>0)return 0;if(T.gear[i]>0&&T.speed[i]<2&&T.thr[i]<.02&&s===3&&r<700)q+=55;return Math.max(q,24);});
const nT0=ev.crank-.02,i0=Math.round((nT0+K.PRE)*SR),i1=Math.min(N.len-1,Math.round((ev.off+1.35+K.PRE)*SR)),n48=i1-i0,nn=n48*OS;
/* ---------- the cylinder's shape, quarter degree by quarter degree ---------- */
const TB=2880,Vd=Math.PI/4*G.bore**2*G.stroke,Vc=Vd/(G.cr-1),V=new Float64Array(TB+2),dV=new Float64Array(TB+2),AE=new Float64Array(TB+2),AI=new Float64Array(TB+2),WB=new Float64Array(TB+2);
{const lift=(x,v)=>{const w=v.c-v.o;if(x<=v.o||x>=v.c)return 0;const u=(x-v.o)/w,l=v.l*Math.pow(Math.sin(Math.PI*u),v.r),port=Math.PI/4*(v.d*.86)**2;const c=Math.PI*v.d*l*.68;return c*port/Math.sqrt(c*c+port*port);};
 let sw=0;for(let i=0;i<TB+2;i++){const a=i/4,q=a*Math.PI/180,s=G.stroke/2,x=s*(1-Math.cos(q))+G.rod-Math.sqrt(G.rod**2-(s*Math.sin(q))**2);V[i]=Vc+Math.PI/4*G.bore**2*x;AE[i]=lift(a,G.ex);AI[i]=lift(a,G.in);let u=(a-G.burn[0]+720)%720/G.burn[1];WB[i]=u<1?Math.sin(Math.PI*Math.pow(u,.8))**2:0;if(i<TB)sw+=WB[i];}
 for(let i=0;i<TB+2;i++){WB[i]/=sw/4*1;dV[i]=(V[Math.min(TB+1,i+1)]-V[Math.max(0,i-1)])/((Math.min(TB+1,i+1)-Math.max(0,i-1))/4*Math.PI/180);}dV[0]=0;}
/* ---------- pipes. Each a pair of delays; ends numbered 0 (towards the valves) and 1 ---------- */
const pipes=(list)=>{const n=list.length,S=4096,M=S-1,q={n,L:new Float64Array(n),Y:new Float64Array(n),A:new Float64Array(n),F:new Float64Array(n*S),B:new Float64Array(n*S),yF:new Float64Array(n),yB:new Float64Array(n),oF:new Float64Array(n),oB:new Float64Array(n),k:new Float64Array(n),g:new Float64Array(n),w:new Int32Array(1),inF:new Float64Array(n),inB:new Float64Array(n)};
  list.forEach(([l,b,c,pk],i)=>{q.L[i]=l/c*sr;q.A[i]=Math.PI/4*b*b;q.Y[i]=q.A[i]*c/(1.36*P0);q.k[i]=1-Math.exp(-TAU*Math.max(1300,21000*Math.pow(1-pk,6)/(1+l*.35))*dt);q.g[i]=Math.exp(-(.035*l/b*.076+.55*pk));});
  const rd=(X,o,x)=>{const j=x|0,f=x-j,a=X[o+(j-1&M)],b=X[o+(j&M)],c=X[o+(j+1&M)],d=X[o+(j+2&M)],c1=.5*(c-a),c3=.5*(d-a)+1.5*(b-c),c2=a-2.5*b+2*c-.5*d;return ((c3*f+c2)*f+c1)*f+b;};
  const bt=G.steep*(1.36+1)/(2*1.36)/P0;
  /* what comes out of each pipe now (it was put in a length ago; a strong wave a little less long ago) */
  const {L,F,B,oF,oB,yF,yB,k:kl,g:gl,inF,inB,w:W}=q;
  q.read=cf=>{const w=W[0];for(let i=0;i<n;i++){const d=L[i]*cf,o=i*S;let v=bt*oF[i];v=v<-.3?-.3:v>.42?.42:v;const a=rd(F,o,w-Math.max(3,d/(1+v))+S);oF[i]=a;v=bt*oB[i];v=v<-.3?-.3:v>.42?.42:v;const b=rd(B,o,w-Math.max(3,d/(1+v))+S);oB[i]=b;yF[i]+=kl[i]*(a-yF[i]);yB[i]+=kl[i]*(b-yB[i]);inF[i]=yF[i]*gl[i];inB[i]=yB[i]*gl[i];}};
  /* a bend, a narrow place, a mouth: the stream loses there what it cannot turn, the more the faster it goes */
  q.bend=(i,f,b,Kz)=>{const a=inB[i],u=Math.abs(q.Y[i]*(f-a))/q.A[i],e=(f-a)*Math.min(.4,Kz*u/(4*list[i][2])),o=i*S+W[0];F[o]=f-e;B[o]=b;};
  q.put=(i,f,b)=>{const o=i*S+W[0];F[o]=f;B[o]=b;};q.next=()=>{W[0]=W[0]+1&M;};return q;};
const X=pipes([...G.prim.map(l=>[l,G.pBore,G.pC,.015]),G.coll,G.coll,G.pipeA,G.pipeB,G.dead,G.ch1,G.ch2,...G.tail,G.neck]),Yp=X.Y[0],YC=X.Y[8],YA=X.Y[10],YB=X.Y[11],YD=X.Y[12],Y1=X.Y[13],Y2=X.Y[14],YT=X.Y[15],YU=X.Y[16],YN=X.Y[17],AT=X.A[16],AC=X.A[8];
/* the way in: blower, throttle, airbox, snorkel, mouth (cool air) */
const I=pipes([[.28,.1,350,.12],[.34,.28,345,.34],[1.25,.092,343,.05]]);
/* ---------- the run: everything that hangs on the crank, step by step ---------- */
const oTip=new Float32Array(nn),oIn=new Float32Array(nn),oShell=new Float32Array(nn),oBlk=new Float32Array(nn),TH=new Float64Array(n48+1),OM=new Float32Array(n48+1),TG=new Float32Array(n48+1),ST=new Float32Array(n48+1),WS=new Float32Array(n48+1),PM=new Float32Array(n48+1),FL=new Float32Array(n48+1),UT=new Float32Array(n48+1),HD=new Float32Array(n48+1);
const pc=new Float64Array(nC).fill(P0),mc=new Float64Array(nC),Ue=new Float64Array(nC),Q=new Float64Array(nC),carry=new Float64Array(nC),lastA=new Float64Array(nC),cw=Array.from({length:nC},()=>1+G.uneven[0]*D.g()),drift=new Float64Array(nC),lt=new Float64Array(nC),fv=new Float64Array(nC).fill(1),leak=Array.from({length:nC},()=>1.2+6*D()**2),couple=Array.from({length:nC},(_,k)=>(.75+.5*D())*(k&1?1:-1)),fires=[];
const kStart=ev.catch,kRun=ev.catch,kEnd=ev.key;let th=G.rest,om=0,del=0,tgM=0,ws=0,tip=0,u1=0,uI1=0,tipI=0,cf=1.13,raw=[0,0],pops=[],mode=0,stop=false,offRest=0,wob=0,wobT=0,lastPop=-9;
for(let k=0;k<nC;k++){const a=((th-ang[k])%720+720)%720;mc[k]=P0*V[a*4|0]/Rg/330;}
const nz=()=>D()*2-1;const D2=D.fork(7);let air0=0,hnd=G.hand[1],tRock=0,pmS=.93*P0,n1=0,n2=0,n3=0,nA=0,nB=0,nT=0,nTl=0,nT2=0,hA=0,hB=0,hT=0,int=[1,1,1],lag=0,pmR=0,lob=0,pock=Array.from({length:6},()=>1+.09*D.g()),mI=[0,0,0],uLag=0,pl=0,pr=1,pjit=pock.map(()=>.05*D.g()),ubA=0,ubB=0,ubT=0;
const lobe=u=>{u-=Math.floor(u);return u<.16?.5-.5*Math.cos(Math.PI*u/.16):Math.exp(-(u-.16)*5.2)*Math.cos((u-.16)*7.5);};
let c0={},c1={};const ctl=t=>({w:N.of(T.rpm,t)*RPM,T:N.of(Tind,t),b:N.of(T.boost,t),thr:N.of(T.thr,t),cut:N.of(T.sh,t)>0?1:0});c1=ctl(nT0);
const cy=new Float64Array(3),AN=Float64Array.from(ang),IB=X.inB,XF=X.F,XB=X.B;
const cyl=(t,da,Bw,pm,imep,idle,over,run)=>{let Tg=0,Qi=0,blk=0;const w=X.w[0],pI=pm*(1+pmR);
    /* eight cylinders */
    for(let k=0;k<nC;k++){let a=th-AN[k];a-=Math.floor(a/720)*720;const x=a*4,j=x|0,g=x-j,v=V[j]+(V[j+1]-V[j])*g,dv=dV[j]+(dV[j+1]-dV[j])*g,ae=AE[j]+(AE[j+1]-AE[j])*g,ai=AI[j]+(AI[j+1]-AI[j])*g,p=pc[k],m=mc[k],Tc=p*v/(Rg*m);let dp=-GA*p*dv*Bw/v;
      /* waves in the manifold and the blower's pockets fill no two alike */
      if(a>=G.in.o&&lastA[k]<G.in.o)fv[k]=1+clamp(lerp(G.fill[0],G.fill[1],idle)*D2.g(),-.2,.2);
      /* how this one will burn: settled when the intake valve shuts */
      if(a>=G.in.c&&lastA[k]<G.in.c&&da>0){let e=0;if(run){const rough=G.uneven[1]+G.uneven[2]*idle+G.uneven[3]*over,lame=.015+.07*idle+.29*over;drift[k]+=.3*(D.g()*.13-drift[k]);let c=clamp(1+drift[k]+rough*D.g(),.1,1.55);if(D()<lame)c*=.12+.3*D();const got=c*(1+.55*carry[k]);carry[k]=clamp(1-c,0,1);e=got*cw[k]*(over?.75:1);raw[bank[k]]+=Math.max(0,1-c)*(over||idle>.5?1:.4);}
        else if(mode===0){/* still on the starter: a cough or two from a cylinder that has some fuel already; from the first one on whose exhaust opens at the catch, all of them */const te=t+(TB/4+G.ex.o-G.in.c)*Math.PI/180/Math.max(20,om)*.8;if(te>kStart-.02)e=1.4+.2*D2();else if(te>kStart-.36&&D2()<.4)e=.10+.22*D2();}
        lt[k]=run?clamp(lerp(G.late[0],G.late[2],idle)+lerp(G.late[1],G.late[3],idle)*D.g()-(e-1)*14,-6,42)*4:0;Q[k]=e*(run?imep:7e5*(.9+.2*D2()))*Vd/(G.eta*(1-.35*idle));if(Q[k]>0)fires.push([k,t,e]);}
      lastA[k]=a;const h=WB[j>=lt[k]?j-(lt[k]|0):j-(lt[k]|0)+TB];if(h>0&&Q[k]>0){dp+=(GA-1)*Q[k]*h*Math.abs(da)/v;}
      /* the exhaust valve: out as fast as sound at most; what stands in the pipe pushes back */
      const back=IB[k];let U=0;if(ae>1e-8){const Dp=p-P0-2*back,Tu=Dp>0?Tc:650,rho=Math.max(.1,(Dp>0?p:P0+2*back)/(Rg*Tu)),rp=P0/(Rg*800),kk=rp*rp/(2*rho*ae*ae),iy=1/Yp;U=(Math.sqrt(iy*iy+4*kk*Math.abs(Dp))-iy)/(2*kk);const lim=.67*ae*(Dp>0?p:P0)/Math.sqrt(Rg*Tu)/rp;if(U>lim)U=lim;if(Dp<0)U=-U;const dm=U*rp*dt;mc[k]-=dm;dp-=GA*Rg*Tu*dm/v;}
      Ue[k]=U;XF[k*4096+w]=back+U/Yp+(ae>1e-8?(D()*2-1)*G.hiss*Math.abs(p-P0-2*back)*Math.min(1,ae/8e-4):0);
      if(ai>1e-8){const pf=pI*fv[k],Dp=pf-p,Tu=Dp>0?320:Tc,rho=Math.max(.1,(Dp>0?pf:p)/(Rg*Tu)),lim=.67*ai*(Dp>0?pf:p)/Math.sqrt(Rg*Tu);let md=ai*Math.sqrt(2*rho*Math.abs(Dp));if(md>lim)md=lim;if(Dp<0)md=-md;const most=Math.abs(Dp)*v/(GA*Rg*Tu);if(Math.abs(md*dt)>most*.5)md=Math.sign(md)*most*.5/dt;mc[k]+=md*dt;dp+=GA*Rg*Tu*md*dt/v;Qi+=md;}
      /* the walls take heat, the rings leak */
      if(ae<1e-8&&ai<1e-8){dp-=p*(1-420/Math.max(420,Tc))*dt/.11;const lk=(p-P0)*leak[k]*dt;dp-=lk;mc[k]-=lk*v/(Rg*Tc);}
      if(mc[k]<2e-5)mc[k]=2e-5;pc[k]=Math.max(9000,p+dp);Tg+=(pc[k]-P0)*dv;blk+=pc[k]*couple[k];}
  cy[0]=Tg;cy[1]=Qi;cy[2]=blk;};
for(let s=0;s<n48;s++){const t=nT0+s/SR;if(s%48===0){c0=c1;c1=ctl(t+48/SR);if(t>=kRun&&mode===0){mode=1;del=om-c0.w;}if(t>=kEnd&&mode===1){mode=2;mark(t,'key off');air0=pmS*om;/* no spark any more: what was squeezed but not lit stays cold */for(let k=0;k<nC;k++){const a=((th-ang[k])%720+720)%720;if(a>G.in.c-1&&a<G.burn[0])Q[k]=0;}}}
  const f=(s%48)/48,wN=lerp(c0.w,c1.w,f),Tn=lerp(c0.T,c1.T,f),boost=lerp(c0.b,c1.b,f),thr=lerp(c0.thr,c1.thr,f);
  const imep=Tn*2*TAU/(Vd*nC),run=mode===1,over=run&&Tn<60?1:0,idle=run?1-ss(75,150,om):0,pg=run?P0*(over&&om>90?(c1.cut?.8:.7):clamp(imep/1e6*1.02+.17+G.lump*idle,.34,1.75)):P0*.93;if(mode===2){/* the throttle stands shut: air goes in through its crack as fast as sound, and the slower the engine draws, the fuller the space behind it gets */const x=pmS/P0;pmS+=(air0*(x<.53?1:Math.sqrt(Math.max(0,1-((x-.53)/.47)**2)))-pmS*om)*Vd*nC*.8/(2*TAU)/G.plenum/SR;pmS=Math.min(pmS,P0);}else pmS+=(pg-pmS)*(run?1/(.045*SR):1);const pm=pmS,gap=mode===0?0:pm<.53*P0?1:Math.max(0,1-((pm/P0-.53)/.47)**2);PM[s]=pm;
  if(run){wobT-=1/SR;if(wobT<0){wobT=.09+.12*D.exp();wob+=(D.g()*1.4*idle-wob)*.7;}}
  for(let q=0;q<OS;q++){const z=s*OS+q;let Tg=0,Qi=0,blk=0;X.read(1/cf);
    const da=om*dt*180/Math.PI;th+=da;
    const Bw=om*dt;cyl(t,da,Bw,pm,imep,idle,over,run);Tg=cy[0];Qi=cy[1];blk=cy[2];
    /* the crank */
    if(run){tgM+=(Tg-tgM)*dt/.09;const lim=.5;del+=((Tg-tgM)/G.inertia-del/.055)*dt;om=Math.max(8,wN+del+wob*(idle>0?1:0));ws=Math.max(0,ws-dt*(90+ws*2.2));}
    else if(mode===0&&t>=ev.crank+.035){/* the starter: strong when it stands, nothing at its top speed; it can only push */ws+=dt*900*(1-ws/33)*(om<ws?.0:1);const Ts=om<ws+.5?G.torque*Math.max(0,1-om/34):0;om+=(Tg+Ts-Math.sign(om)*62-om*1.3)/G.inertia*dt;if(om<ws)ws=Math.max(om,ws-dt*2000);else ws+=dt*Math.min(400,(om-ws)*300);TG[s]=Ts;}
    else if(mode===2){ws=Math.max(0,ws-dt*(90+ws*2.2));/* rings and bearings; and fan, blower and pumps, which want much while it turns fast and nothing at the end */const F=34+om*.22+om*om*.036;if(!stop){const dw=Tg/G.inertia*dt;om+=dw;const b=F/G.inertia*dt;om=om>b?om-b:om<-b?om+b:0;if(om<.35&&!tRock)tRock=t;if(Math.abs(om)<.35&&Math.abs(Tg)<F){offRest+=dt;if(offRest>.05){stop=true;om=0;mark(t,'crank at rest');}}else offRest=0;}}
    /* where the pipes meet. a: what arrives, p: the one pressure there, p-a goes back out. The stream tearing itself up adds its roar */
    let a0=0,a1=0;for(let k=0;k<nC;k++){if(bank[k])a1+=X.inF[k];else a0+=X.inF[k];}
    const sum=4*Yp+YC,b8=X.inB[8],b9=X.inB[9];let pA=2*(Yp*a0+YC*b8)/sum,pB=2*(Yp*a1+YC*b9)/sum;
    if(pops.length){for(let i=pops.length-1;i>=0;i--){const o=pops[i],u=(t+q*dt-o.t);if(u<0)continue;if(u>o.d*9){pops.splice(i,1);continue;}const v=o.a*(1-Math.exp(-u/o.r))*Math.exp(-u/o.d)*(1+.5*nA*o.n);if(o.b)pB+=v;else pA+=v;}}
    const uA=(YC*(pA-2*b8))/AC,uB=(YC*(pB-2*b9))/AC,w1=nz(),w2=nz();ubA+=(Math.abs(uA)-ubA)*.004;ubB+=(Math.abs(uB)-ubB)*.004;
    n1+=(w1-n1)*Math.min(.6,TAU*(600+ubA*32)*dt);n2+=(w2-n2)*Math.min(.6,TAU*(600+ubB*32)*dt);nA+=(n1-nA)*Math.min(.6,TAU*(400+ubA*26)*dt);nB+=(n2-nB)*Math.min(.6,TAU*(400+ubB*26)*dt);hA+=(nA-hA)*.008;hB+=(nB-hB)*.008;
    const nPA=G.roarIn*(nA-hA)*ubA*ubA*.36*int[0],nPB=G.roarIn*(nB-hB)*ubB*ubB*.36*int[1];
    for(let k=0;k<nC;k++)X.B[k*4096+X.w[0]]=(bank[k]?pB:pA)-X.inF[k];
    const j10=2*(YC*X.inF[8]+YA*X.inB[10])/(YC+YA),j11=2*(YC*X.inF[9]+YB*X.inB[11])/(YC+YB);X.put(8,pA-b8+nPA,j10-X.inF[8]);X.put(9,pB-b9+nPB,j11-X.inF[9]);
    const nA_=2*(YA*X.inF[10]+YD*X.inB[12]+Y1*X.inB[13])/(YA+YD+Y1),nN=2*(Y1*X.inF[13]+YN*X.inB[17])/(Y1+YN),nB_=2*(YN*X.inF[17]+YB*X.inF[11]+Y2*X.inB[14])/(YN+YB+Y2),nC_=2*(Y2*X.inF[14]+YT*X.inB[15])/(Y2+YT);
    const uT=Math.abs(YU*(X.inF[16]*2))/AT;ubT+=(uT-ubT)*.004;const w3=nz();n3+=(w3-n3)*Math.min(.6,TAU*(600+ubT*32)*dt);nT+=(n3-nT)*Math.min(.6,TAU*(400+ubT*26)*dt);hT+=(nT-hT)*.006;const nr=(nT-hT)*ubT*ubT*.4*int[2];
    X.bend(10,j10-X.inB[10],nA_-X.inF[10],G.bends[0]);X.bend(11,j11-X.inB[11],nB_-X.inF[11],G.bends[1]);X.put(12,nA_-X.inB[12],X.inF[12]*.93);X.put(13,nA_-X.inB[13],nN-X.inF[13]);X.bend(17,nN-X.inB[17],nB_-X.inF[17],G.bends[2]);X.put(14,nB_-X.inB[14],nC_-X.inF[14]);
    const jT=2*(YT*X.inF[15]+YU*X.inB[16])/(YT+YU);X.bend(15,nC_-X.inB[15]+G.roarIn*nr,jT-X.inF[15],G.bends[3]);
    /* the open end: long waves turn back upside down, short ones leave */
    const af=X.inF[16];tip+=(af-tip)*.058;const rb=-.94*(1-Math.min(.5,1.3*uLag/425))*tip;X.put(16,jT-X.inB[16],rb);const Ut=YU*(af-rb);oTip[z]=1.2*(Ut-u1)/dt/(4*Math.PI);u1=Ut;X.next();
    /* the jet behind the tip: eddies of about the tip's size, carried off as fast as the stream; heard a moment after the puff that made them */
    const vt=Math.abs(Ut)/AT;uLag+=(vt-uLag)*dt/.0011;const w4=nz();nTl+=(w4-nTl)*Math.min(.7,TAU*(700+uLag*42)*dt);nT2+=(nTl-nT2)*Math.min(.3,TAU*(90+uLag*3)*dt);oTip[z]+=G.roarOut*(nTl-nT2)*Math.pow(uLag/100,2.7)*1.9*int[2];
    oShell[z]=(nA_*.6+nB_+nC_*.4);oBlk[z]=blk;
    /* the way in. Gulps come through the plenum (soft) and the blower's pockets (sharp) */
    I.read(1);pmR+=(-Qi*1.0+mI[0])*dt*42;mI[0]+=(Qi-mI[0])*dt/.02;pmR*=1-dt/.012;pmR=clamp(pmR,-.25,.25);
    lob+=om/TAU*G.rotor*6*dt;const lk=((Math.floor(lob)%6)+6)%6,lb=lobe(lob+pjit[lk])*pock[lk]*(lk===pl?pr:(pl=lk,pr=1+.14*D.g())),flow=mI[0]/1.2;
    const qin=flow+(Qi/1.2-flow)*.055*(1-.6*boost)-lb*(.0013+.0115*boost)*Math.min(1,om/200),YI=I.Y[0],YJ=I.Y[1],YK=I.Y[2],bI=I.inB[0];mI[1]+=(qin-mI[1])*Math.min(.5,TAU*1000*dt);
    const e1=2*(YI*I.inF[0]+YJ*I.inB[1])/(YI+YJ),e2=2*(YJ*I.inF[1]+YK*I.inB[2])/(YJ+YK);I.put(0,.5*bI-mI[1]/YI+w1*G.sigh*P0*gap,e1-I.inF[0]);I.put(1,e1-I.inB[1],e2-I.inF[1]);const am=I.inF[2];tipI+=(am-tipI)*.045;const rm=-.95*tipI;const nI=(nTl-nT2)*Math.pow(Math.max(0,flow)/I.A[2]/30,2.2);I.put(2,e2-I.inB[2]+nI*3.2*int[1],rm);const UI=YK*(am-rm);oIn[z]=1.2*(UI-uI1)/dt/(4*Math.PI)+nI*.05*int[0];uI1=UI;I.next();
    }
  TH[s]=th;OM[s]=om;WS[s]=ws;FL[s]=mI[0];UT[s]=u1/AT;if(mode!==0)TG[s]=0;
  /* turbulence comes in gusts; gas warms the pipes */
  {const [ha,hb,hc]=G.hand,to=!run?hb:over?hc:lerp(ha,hb,idle);hnd+=(to-hnd)*.0006;HD[s]=hnd;}
  if(s%60===0){for(let i=0;i<3;i++){int[i]*=Math.exp(-.13*Math.log(int[i])+.16*D.g());}const hot=run?ss(0,4e5,imep*om/90):0;cf+=((run?1+.06*hot:.9)-cf)*60/SR/(run?1.4:9);
    if(mode===0)cf=.86;
    /* unburnt gas lies in the pipe and now and then takes fire there: soft, never evenly */
    if(run&&over&&om>105){for(let b=0;b<2;b++)if(raw[b]>.9&&t-lastPop>.03&&D()<60/SR*(1.1+2*Math.max(0,raw[b]-2))){const a=(.03+.13*D()*D())*P0*Math.min(1,raw[b]/2)*ss(100,190,om)*(.6+.4*c1.cut);pops.push({t:t+.001,b,a,r:3e-4+4e-4*D(),d:.0012+.0014*D(),n:.3+.5*D()});if(D()<.35)pops.push({t:t+.009+.02*D(),b,a:a*(.3+.4*D()),r:5e-4,d:.0015,n:.5});raw[b]=0;lastPop=t;mark(t,'pop in the pipe');}}
    for(let b=0;b<2;b++)raw[b]*=over?1:.97;}
}
/* back to 48 000 a second, and on to the film's time */
const down=x=>{let y=x;for(let r=OS;r>1;r>>=1)y=K.half(y);return y;},place=(x,g=1)=>{const o=N.buf(),m=Math.min(x.length,N.len-i0),e=Math.round(.03*SR);for(let i=0;i<m;i++)o[i0+i]=x[i]*g*Math.min(1,i/200,(m-i)/e);return o;};
const dc=(x,f=16)=>bq('hp',f,.7).run(x);
const tipB=bq('ls',120,.7,SR,G.weight).run(place(dc(down(oTip)).map((v,i)=>v*HD[i]),G.exhaust)),inB=place(dc(down(oIn)),G.intake),shD=down(oShell),blD=down(oBlk);
/* helpers of the iron parts: a blow is a short push (half a sine, w seconds long) at a moment kept to a fraction of a sample */
const blow=(B,t,a,w)=>{const x=(t+K.PRE)*SR,m=Math.max(1.2,w*SR),j=Math.ceil(x);for(let i=j;i<x+m;i++)if(i>=0&&i<B.length)B[i]+=a*Math.sin(Math.PI*(i-x)/m)/m*4;};
const ring=(B,modes,g=1)=>{const o=N.buf(),n=o.length;for(const [f,d,a] of modes){if(f>SR*.46)continue;const r=Math.exp(-1/(d*SR)),w=TAU*f/SR,b=a*Math.sin(w)*g,c=2*r*Math.cos(w),e=r*r;let y1=0,y2=0,i=0;while(i<n){while(i<n&&B[i]===0)i++;let q=0;for(;i<n;i++){const y=b*B[i]+c*y1-e*y2;y2=y1;y1=y;o[i]+=y;q=B[i]===0?q+1:0;if(q>400&&y*y+y2*y2<1e-20){y1=y2=0;break;}}}}return o;},add=(A,B,g=1)=>{for(let i=0;i<A.length;i++)A[i]+=B[i]*g;return A;};
const at=(X,i)=>{const s=i-i0;return s<0?X[0]:s>=n48?X[n48-1]:X[s];};
/* ---------- the silencer's shell and the pipes' walls: a dull tin ring, driven from inside ---------- */
const shell=N.buf();{const M=new K.Modes([[148,.02,.5],[213,.026,.8],[287,.022,1],[391,.018,.9],[466,.02,.7],[612,.014,.7],[803,.011,.5],[1130,.008,.45],[1610,.006,.35],[2240,.005,.25]]);let p1=0;for(let i=0;i<shD.length;i++){const d=shD[i]-p1;p1=shD[i];shell[i0+i]=M.tick(d)*.00014*G.shell;}dc(shell,60);}
/* ---------- iron: walk along the crank, and strike whatever is due ---------- */
const fTicks=[0,1,2,3].map(()=>N.buf()),fSlap=N.buf(),fInj=N.buf(),fAir=N.buf(),R=D.fork(3),vl=Array.from({length:16},()=>({g:.45+.95*R()**1.6,o:R.g()*3})),sl=Array.from({length:8},()=>.6+.8*R());
{const due=[];for(let k=0;k<8;k++){due.push([ang[k]+G.ex.c+vl[k].o,0,k],[ang[k]+G.ex.o+vl[k].o-2,1,k],[ang[k]+G.in.c+vl[k+8].o,0,k+8],[ang[k]+G.in.o+vl[k+8].o-2,1,k+8],[ang[k]+13,2,k],[ang[k]+G.burn[0]-330,3,k],[ang[k]+373,4,k]);}for(const d of due)d[0]=((d[0]%720)+720)%720;due.sort((a,b)=>a[0]-b[0]);
 for(let s=1;s<n48;s++){let a=TH[s-1],b=TH[s];if(b<=a)continue;const c=Math.floor(a/720)*720;for(const d of due){let x=c+d[0];if(x<=a)x+=720;if(x>b)continue;const t=nT0+(s-1+(x-a)/(b-a))/SR,w=OM[s],v=w/300,run=t>ev.catch&&t<ev.key,L=run?N.of(Tind,t):0,g=1+.22*R.g();
     if(d[1]===0){blow(fTicks[d[2]&3],t,vl[d[2]].g*g*(.28+1.5*Math.pow(v,1.25)),7e-5+5e-5*R());blow(fAir,t,vl[d[2]].g*g*(.1+v),5e-5);}
     else if(d[1]===1)blow(fTicks[d[2]&3],t,.45*vl[d[2]].g*g*(.28+1.2*v),1.1e-4+6e-5*R());
     else if(d[1]===2)blow(fSlap,t,sl[d[2]]*g*(.35+.9*v+L/420)*(run?1:.8),3.2e-4+2e-4*R());
     else if(d[1]===4)blow(fSlap,t,.4*sl[d[2]]*g*(.3+.9*v),4e-4);
     else if(run){blow(fInj,t,.5+.2*R(),6e-5);blow(fInj,t+.0021+.006*clamp(L/900,0,1),.8+.2*R(),5e-5);}}}}
const BL=[[392,0.0036,.5],[655,0.0033,.8],[918,0.003,1],[1240,0.00288,1.1],[1575,0.0024,1],[1980,0.00216,.95],[2510,0.0018,.8],[3160,0.00156,.7],[3980,0.00126,.55],[5100,0.00102,.42]],CV=[[1120,.007,.35],[1730,.006,.6],[2380,.005,.8],[3320,.0042,.9],[4470,.0034,.9],[5900,.0026,.8],[7800,.002,.65],[10400,.0014,.45],[13600,.001,.3]];
const cover=(f,q)=>CV.map(([a,d,g],i)=>[a*f*(1+.05*Math.sin(i*7.3+f*40)),d*q,g*(.7+.6*Math.abs(Math.sin(i*3.1+f*17)))]),four=(F,g)=>{const o=N.buf();[.87,.96,1.05,1.17].forEach((f,i)=>add(o,ring(F[i],cover(f,.42)),g));return o;};
const bay=N.buf(),bp1=N.buf(),bp2=N.buf(),parts={};
{const kn=N.buf();let p1=0,d1=0;const h=bq('hp',420,.7);for(let i=0;i<blD.length;i++){const d=blD[i]-p1;p1=blD[i];if(i<blD.length-400)kn[i0+i]=h.tick(d)/(.3+at(OM,i0+i)/60)*6.8e-6*G.block;}
 for(const [n,b,g] of [['fire',ring(kn,BL),1],['slap',ring(fSlap,BL.slice(0,8)),.065*G.block],['valves',four(fTicks,1),.30*G.valves],['injectors',ring(fInj,CV.slice(4)),.02*G.valves],['tick air',fAir,.05*G.valves]]){add(bay,b,g);if(opt.debug)parts[n]=b.map(v=>v*g);}}
/* the blower: each pocket's knock (as at the intake, but through its ribbed case), its breath, the timing gears' fine rattle */
{const M=new K.Modes([[430,.004,.8],[760,.0036,1],[1180,.003,.9],[1690,.0026,.75],[2450,.002,.6],[3600,.0015,.4]]),r=K.dice(91),bp=bq('bp',1900,.5),bpL=bq('bp',700,.6);let l=0,p1=0,j=0,g2=0;const jit=Array.from({length:6},()=>.04*r.g());
 for(let s=0;s<n48;s++){const i=i0+s,w=OM[s],t=nT0+s/SR,bo=t>ev.catch?N.of(T.boost,t):0,u0=l;l+=w/TAU*G.rotor*6/SR;const k=((Math.floor(l)%6)+6)%6;if(Math.floor(l)!==Math.floor(u0))g2=1+.10*r.g();const x=lobe(l+jit[k])*pock[k]*g2,d=x-p1;p1=x;const vv=w/300,dP=.10+bo;
   bp1[i]=.11*G.blower*(M.tick(d*1.5+x*.05)*dP*vv*4.2+(bp.tick(r.w())+.8*bpL.tick(r.w()))*(.25+.75*Math.abs(x))*dP*vv*vv*.55);}}
/* fan and belts: seven blades, no two gaps the same, each dragging its wake past the shroud */
{const r=K.dice(92),bl=[0,.131,.287,.421,.577,.704,.862],bw=bl.map(()=>.7+.6*r()),bp=bq('bp',900,.45),hp=bq('bp',3800,.6);let ph=0,q=0,e=0,belt=0;for(let s=0;s<n48;s++){const w=Math.max(0,OM[s]),i=i0+s;const a=ph;ph+=w/TAU*1.08/SR;const f0=a-Math.floor(a),f1=ph-Math.floor(ph);while(ph>a){const b=bl[q];if(f0<=f1?(b>=f0&&b<f1):(b>=f0||b<f1)){e+=bw[q]*(.8+.4*r());q=(q+1)%7;}else break;}
   e*=Math.exp(-w/TAU*1.08*16/SR);const v=w/300,n=r.w();bp2[i]=2*G.fan*(bp.tick(n)*(.35+e)*v*v*.75+hp.tick(n)*(.5+.6*e)*v*v*.13);}}
add(bay,bp1);add(bay,bp2);Object.assign(parts,{blower:bp1,fan:bp2});
/* ---------- gears: every tooth in mesh. A tooth that takes the load gives a little and springs back; its own small fault makes the turn audible, not only the tooth ---------- */
const teeth=(z,r)=>Array.from({length:z},()=>r.g()),box=N.buf(),axle=N.buf(),R2=K.dice(93);
{const Mb=new K.Modes([[205,0.0054,.5],[340,0.0045,.7],[525,0.00405,.9],[780,0.0036,1],[1090,0.002925,1],[1470,0.002475,.9],[1960,0.002025,.8],[2700,0.001575,.55],[3800,0.001125,.35]]),Ma=new K.Modes([[118,.016,.6],[190,.014,1],[310,.011,.8],[520,.008,.55],[840,.006,.4],[1350,.004,.25]]);
 /* [teeth, faults, phase] */const mk=z=>({z,e:teeth(z,R2),p:0,q:0}),hyp=mk(G.axle[0]),hyr=mk(G.axle[1]),sun=mk(G.low[0]),rin=mk(G.low[1]),inp=mk(G.box[0][0]),cnt=mk(G.box[0][1]),g1=mk(G.box[1][0]),g1b=mk(G.box[1][1]),g2=mk(G.box[2][0]);
 const mesh=(A,B,rev,zf)=>{/* one pair: revs a second of A; zf: teeth that pass each second for each of its turns */A.p+=rev*zf/SR;const j=Math.floor(A.p),f=A.p-j,a=((j%A.z)+A.z)%A.z,a2=(a+1)%A.z,b=((j%B.z)+B.z)%B.z,b2=(b+1)%B.z,bump=1-4*f*(1-f)*(1.15-.6*f),s=f*f*(3-2*f);return bump*(1+.18*(A.e[a]+(A.e[a2]-A.e[a])*s)+.12*(B.e[b]+(B.e[b2]-B.e[b])*s))+.22*(A.e[a]+(A.e[a2]-A.e[a])*s)+.55*Math.sin(TAU*A.p/A.z+1)*.3;};
 let pb=0,pa=0,Ld=0,sp=0,rat=0,ratA=0;const nb=bq('bp',2300,.7),wUp=N.up(wheel),dUp=N.up(T.drv),gUp=N.up(T.gear),lo=N.at('lo',ev.run);
 for(let i=0;i<N.len;i++){const s=i-i0,w=Math.max(0,wUp[i]);sp+=(w-sp)*.002;const e=s<0||s>=n48?0:OM[s]/TAU;if(sp<.02&&e<.2){pb*=.99;box[i]=Mb.tick(0);axle[i]=Ma.tick(0);continue;}
   const Lt=clamp(Math.abs(dUp[i])/5000,0,1.6);Ld+=(Lt-Ld)*.004;const prop=sp/TAU*G.axle[1]/G.axle[0],ino=prop*lo,g=gUp[i],v=clamp(prop/18,0,1.4);
   /* the axle's crown wheel and pinion; the low range's planets; the box's own pairs (third is straight through: only the layshaft turns along) */
   const fa=mesh(hyp,hyr,prop,G.axle[0])*(.25+.9*Ld)*v,z=G.low[0]*G.low[1]/(G.low[0]+G.low[1]),fl=mesh(sun,rin,ino,z)*(.22+.9*Ld)*v,fi=mesh(inp,cnt,e,G.box[0][0]),lay=e*G.box[0][0]/G.box[0][1],load=(g<2.5?1:.13),ff=g<1.5?mesh(g1,g1b,lay,G.box[1][2]):g<2.5?mesh(g2,g1b,lay,G.box[2][0]):0;
   const x=fl*1.0+(fi*.55*load+ff*.8)*(.1+.8*Ld)*Math.min(1,e/35)*.9;
   /* unloaded teeth rattle to the crank's unsteady turning */
   if(s>1&&s<n48-1){const acc=Math.abs(OM[s+1]-OM[s-1])*SR/2;rat+=(acc-rat)*.0005;if(R2()<Math.min(.02,e*21/SR*.5)&&Ld<.5&&rat>30)ratA+=(.35+R2())*Math.min(1,rat/500)*(1-Ld);}
   ratA*=.55;const d=x-pb;pb=x;const da=fa-pa;pa=fa;const tn=nb.tick(R2.w())*(.3+Math.abs(x))*v*.03;
   box[i]=.2*G.gears*(Mb.tick(d*1.15+ratA*.055)*.52+tn);axle[i]=.2*G.gears*Ma.tick(da*2.2)*.42;}
}
/* ---------- slack: when the pull changes sides, or comes back after a change of gear, everything between engine and tyre meets its stop, one after the other ---------- */
const fB=N.buf(),fA=N.buf(),fD=N.buf(),R3=K.dice(94);
const clunk=(t,k,what,lag=.012)=>{/* gearbox dogs, prop shaft, axle, and back */blow(fB,t,k,.0022);blow(fB,t+.0007,.35*k,3e-4);blow(fA,t+lag*(.8+.4*R3()),k*1.1,.004);blow(fA,t+lag+.001,.28*k,5e-4);blow(fB,t+lag*2.4,.3*k,.0016);blow(fA,t+lag*3.6,.25*k,.003);mark(t,what);};
if(tRock){/* the whole engine tips back on its rubbers, and once more */blow(fB,tRock,.34,.009);blow(fB,tRock+.012,.05,3e-4);blow(fA,tRock+.021,.16,.007);blow(fB,tRock+.115,.13,.011);mark(tRock,'rocks back');}
const DV=N.track('Tdrv',{med:.035,sig:.006}),used=[];
for(const [t] of ev.gears){/* the lever: dogs out, dogs in */const d=N.spec.shiftT||.11,a=t-d;blow(fD,a+.004,1.0,1.5e-4);blow(fD,a+.0072,.35,1.2e-4);blow(fB,a+.006,.45,.0012);mark(a,'gear out');
  /* the dogs slide over each other two or three times before they find the gap, then fall in to the stop, bounce, and the fork's rail hits its end */
  for(let q=0,u=t-.0075;q<3;q++){u-=.0045+.009*R3();blow(fD,u,.14+.24*R3(),1.1e-4+5e-5*R3());}blow(fD,t-.006,3.0,1.2e-4);blow(fD,t-.0041,1.1,1.0e-4);blow(fD,t-.0009,.65,1.3e-4);blow(fD,t+.0062,.35,1.6e-4);blow(fB,t-.006,1.7,1.8e-4);blow(fB,t-.004,1.2,.0015);mark(t,'gear in');
  let i=Math.round(N.row(t));const top=i+40;while(i<top&&DV[i]<4200)i++;const q=N.trackT(i);used.push(q);clunk(q,1.9,'drive comes back');/* the tyres spin, bite, and the shafts wound up between them throw the slack over to the other side */for(let j=i+4;j<i+44;j++)if(N.raw('Tdrv',j)<-15000){clunk(N.trackT(j),1.3,'shafts spring back');break;}}
{let side=0,last=-9;for(let i=1;i<N.n;i++){const t=N.trackT(i);if(t<ev.crank||t>N.dur)continue;const v=DV[i],s=v>450?1:v<-450?-1:0;if(s&&s!==side){if(side!==s&&t-last>.12&&!used.some(q=>Math.abs(q-t)<.3)&&!(t>ev.gears[0]?.[0]-.3&&t<ev.gears[0]?.[0]+.3)){const k=side===0&&s>0?1.15:.85;clunk(t,k,s>0?'slack taken up':'slack, other way');last=t;}side=s;}if(!s&&T.sh[i]>0)side=1;}}
{const k=G.clunk;add(box,ring(fD,[[720,.0095,.5],[1130,.0078,.8],[1680,.0062,1],[2450,.0046,1],[3350,.0035,.9],[4700,.0025,.7],[6600,.0016,.5],[9100,.001,.3]]),.6*k);add(box,ring(fB,[[62,.045,2.2],[97,.035,1.7],[164,.024,1.1],[312,.018,.7],[545,.014,.55],[890,.010,.5],[1420,.006,.6],[2350,.004,.65],[3700,.0028,.6],[5900,.0018,.45]]),.42*k);add(axle,ring(fA,[[48,.05,2.4],[78,.04,1.8],[131,.028,1.1],[236,.045,.5],[418,.04,.32],[671,.02,.25],[1160,.01,.2],[2100,.006,.14]]),.40*k);}
/* ---------- the starter ---------- */
const star=N.buf(),fS=N.buf(),R4=K.dice(95);
{const c=ev.crank;/* relay, plunger, pinion against the ring */blow(fS,c,.05,9e-5);blow(fS,c+.0011,.028,8e-5);blow(fS,c+.017,.55,2.6e-4);blow(fS,c+.0178,.35,.0011);blow(fS,c+.0225,.26,2e-4);blow(fS,c+.033,.62,3e-4);blow(fS,c+.0343,.4,1.5e-4);mark(c,'relay');mark(c+.017,'solenoid');mark(c+.033,'pinion into the ring');
 const off=ev.catch+.085;blow(fS,off,.30,3e-4);blow(fS,off+.006,.16,2e-4);mark(off,'pinion out');
 /* the teeth. 153 of the ring come past the pinion's ten: each pair meets with a blow, no two alike: the ring is stamped and worn, most of all at the four places where a V8 comes to rest; the pinion runs a little
    out of true, so every tenth blow is the hard one (that is the growl). The harder a compression holds the crank back, the harder the starter pushes, the harder they hit; past the top the crank runs ahead,
    the teeth float in their slack and rattle; when the push comes back the slack slams shut */
 const fG=N.buf(),rf=Array.from({length:G.ring},(_,j)=>{let d=9;for(let q=0;q<4;q++){const e=Math.abs(((j-9-q*G.ring/4)%G.ring+1.5*G.ring)%G.ring-G.ring/2);d=Math.min(d,Math.abs(e));}return Math.exp(.34*R4.g())*(d<4?1.55:1);}),pf=Array.from({length:G.pinion},(_,j)=>1+.42*Math.cos(TAU*j/G.pinion+1)+.16*R4.g()),rj=teeth(G.ring,R4);
 let was=0,slack=0,soft=0;for(let s=1;s<n48;s++){const t=nT0+s/SR;if(t<c+.035)continue;if(t>off)break;soft+=((TG[s]>1?Math.min(.92,TG[s]/175):0)-soft)*.012;const a=TH[s-1]/360*G.ring,b=TH[s]/360*G.ring,ja=Math.floor(a),jb=Math.floor(b);if(jb<=ja)continue;
   const dT=Math.max(1/SR/(b-a),2e-4),on=TG[s]>1&&t<ev.catch,r=((jb%G.ring)+G.ring)%G.ring,f=rf[r]*Math.max(.12,pf[((jb%G.pinion)+G.pinion)%G.pinion])*Math.exp(.22*R4.g());let t1=t+dT*(.11*rj[r]+.09*R4.g()),k;
   if(on){k=(.14+.60*Math.pow(soft,1.8))*f*(slack>.004&&t>c+.15?1.45:1);slack=0;blow(fG,t1,k,(2.1e-4+1.7e-4*R4())/Math.max(.7,Math.pow(k,.2)));blow(fG,t1+dT*(.3+.25*R4()),k*(.15+.4*R4()),1.5e-4+1.2e-4*R4());}
   else{slack+=dT;if(R4()<.6){k=(.16+.62*R4()*R4())*(t<ev.catch?1:.6);blow(fG,t1+dT*R4(),k*f,1.2e-4+9e-5*R4());}}}
 /* the motor: 23 copper bars run under the brushes, each sparks as it likes, the more the more current; its anchor is never quite in balance. Bell housing, sump and starter's can ring to it all */
 const M=new K.Modes([[176,.011,.75],[262,.0085,.85],[418,.0052,.95],[607,.0043,.85],[868,.0038,1],[1180,.0033,.8],[1450,.0029,.75],[1790,.0026,.85],[2380,.0021,.85],[3250,.0016,.7],[4400,.0012,.5],[6100,.0009,.32],[8300,.0006,.18]]),es=teeth(23,R4),nb=bq('bp',3300,.55),nl=bq('bp',1050,.6),lw=bq('lp',45,.7);let m=0,bar=1,jm0=-1,cur=0,x0=0;
 for(let s=0;s<n48;s++){const t=nT0+s/SR,i=i0+s;if(t>ev.catch+.9)break;const wp=t<off?Math.max(0,Math.min(OM[s],Math.max(WS[s],0)+3)):WS[s],v=clamp(wp/24,0,1.5);cur+=((t<off?TG[s]/250:0)-cur)*.008;const arm=wp/TAU*G.ring/G.pinion*3.7;m+=arm*23/SR;const jm=Math.floor(m),u=m-jm;if(jm!==jm0){jm0=jm;bar=Math.max(0,1+.45*es[jm%23])*R4.exp()*(1+.5*Math.cos(TAU*(jm%23)/23));}
   const n=R4.w(),ld=.22+cur,un=Math.sin(TAU*m/23)*clamp(1+9*lw.tick(R4.w()),0,2.5),spark=n*bar*Math.exp(-u*5);
   star[i]+=G.starter*(M.tick(fG[i]*.10+fS[i]*.198)+(nb.tick(spark)*.013+nl.tick(n*(.4+bar))*.004)*v*ld+.0014*un*v*ld);}
 add(star,ring(fS,[[96,.022,1.3],[175,.016,.9],[330,.012,.6]]),.11*G.starter);}
/* ---------- the key: the relay, and the petrol pump in the tank fills the line; it labours more as the pressure climbs. After the key the pump and the relays let go ---------- */
const pump=N.buf(),fP=N.buf(),R5=K.dice(96);
{const a=ev.crank-.92,b=ev.key+.004;blow(fP,a-.004,.034,9e-5);blow(fP,a-.0028,.02,8e-5);mark(a-.004,'key on, relay');blow(fP,b,.045,1e-4);blow(fP,b+.0013,.025,8e-5);blow(fP,b+.38,.03,1e-4);mark(b,'relay lets go');
 const M=new K.Modes([[182,.02,1],[263,.016,.8],[395,.012,.5],[770,.007,.25],[1400,.004,.12]]),e=teeth(10,R5),lp=bq('bp',520,.7);let p=0,y=0,g=0,wob=0,wv=0;for(let i=Math.round((a+K.PRE)*SR);i<Math.min(N.len,Math.round((b+.6+K.PRE)*SR));i++){const t=N.t(i),on=t<b?1:0,pr=on*(1-Math.exp(-(t-a)/.28));g+=(on-g)*(on?.0006:.00025);if((i&511)===0){wv+=.25*(R5.g()*.012-wv);}wob+=(wv-wob)*.002;const f=(118-20*pr)*g*(1+wob);p+=f*10/7/SR*1.0;const j=Math.floor(p),u=p-j,x=(1-4*u*(1-u))*(1+.3*e[j%10])+.25*e[j%10],d=x-y;y=x;pump[i]=.6*G.pump*(M.tick(d*.6*g*(.6+.5*pr)+0)*.022+lp.tick(R5.w())*.0011*g*pr);}
 const c=ring(fP,[[880,.004,.6],[1900,.003,1],[3400,.0022,1],[5600,.0016,.8],[8800,.001,.5]]);add(pump,c,.42);}
/* ---------- which way each part speaks: the top end of the tail pipe goes out behind it, the bay is open to the front and the wheel arches. Worked out for where the lens will be when it arrives ---------- */
const aim=(B,spot,dir,cut,least,q)=>{if(!G.aim)return B;const a=N.spot(spot),b=N.spot([spot[0]+dir[0],spot[1]+dir[1],spot[2]+dir[2]]),o=[0,0,0],p=[0,0,0],e=[0,0,0];let lp=0,g=.6,h=.6;const kk=1-Math.exp(-TAU*cut/SR);for(let i=0;i<B.length;i++){if(i%96===0){const t=N.t(i);a(t,o);b(t,p);let d=5;for(let r=0;r<2;r++){N.cam(clamp(t+d/K.C,0,N.dur)).eye(clamp(t+d/K.C,0,N.dur),e);d=Math.hypot(e[0]-o[0],e[1]-o[1],e[2]-o[2]);}const c=((e[0]-o[0])*(p[0]-o[0])+(e[1]-o[1])*(p[1]-o[1])+(e[2]-o[2])*(p[2]-o[2]))/d;g=least+(1-least)*Math.pow(.5+.5*c,q);}h+=(g-h)*.0012;lp+=kk*(B[i]-lp);B[i]=lp+(B[i]-lp)*h;}return B;};
aim(tipB,G.at.tip,[-1,0,0],900,.30,.8);aim(bay,G.at.bay,[.85,.15,0],1500,.38,.8);aim(inB,G.at.snorkel,[1,0,0],1800,.6,1);
if(opt.debug)opt.debug({TH,OM,TG,WS,PM,FL,UT,i0,n48,fires,parts});
const src=(name,buf,spot,size)=>({name,stem:'engine',buf,path:N.spot(spot),size});
return {sources:[src('exhaust tip',tipB,G.at.tip,.1),src('silencer shell',shell,G.at.shell,.5),src('snorkel mouth',inB,G.at.snorkel,.1),src('engine bay',bay,G.at.bay,.7),src('gearbox',box,G.at.box,.4),src('axle and shafts',axle,G.at.axle,.4),src('starter',star,G.at.starter,.2),src('key and pump',pump,G.at.pump,.2)],
  marks:{events:marks.sort((a,b)=>a.t-b.t)}};
};
module.exports.P=P;
