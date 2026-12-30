/* =====================================================================================
   THE SOUND KIT. What every sound here shares. No recording anywhere: a sound is worked out from what happens.

   How it hangs together
     notes.json   what the truck did, 240 times a second, and where the lens was (notes.js)
     a source     something that sounds: {name, stem, buf, path}. buf is the pressure it makes one metre away, IN PASCAL (1 Pa = 94 dB), one number for each sample of the film's time,
                  beginning PRE seconds before the film. path(t,o) writes where it is into o, in metres (o[0] east, o[1] up from the water, o[2] south)
     a grain      a short sound with a place of its own (a drop, a crumb of salt, a tick): {t, x,y,z, a, ...}. Two kinds:
                    ring:  f Hz, d seconds to fall to 1/e, a Pa at one metre, up (how much the pitch climbs by its end: a closing bubble), n (a part of noise in its first moment)
                    wave:  w (a Float32Array), r (how fast it is played), a
     the ear      two capsules at the lens (hear() below). Everything reaches them through the air: the way there takes time, so pitch falls as a thing goes by, left hears a thing on the left
                  first, and the ground gives the sound back once more. Nothing of this is painted on: it is only distance over 343
     a module     engine.js, ground.js, water.js, body.js: module.exports=(K,N,opt)=>({sources:[...],grains:[...]})
   Levels are true ones, so the parts stand to each other as they would out there; one hand on the fader, the same for all, comes at the very end (mix.js).
   Every die is seeded: the same film gives the same sound to the last bit.
   ===================================================================================== */
'use strict';
const fs=require('fs'),path=require('path');
const SR=48000,PRE=1,POST=.5,C=343,TAU=Math.PI*2;
const clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t,ss=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);},dB=x=>Math.pow(10,x/20),spl=d=>2e-5*Math.pow(10,d/20);   /* spl(94) = 1 Pa (rms) */
/* ---------- dice ---------- */
function dice(seed){let s=(seed>>>0)||1;const r=()=>{s=(s+0x6D2B79F5)|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296;};
  r.w=()=>r()*2-1;                                                              /* white, -1..1 */
  r.g=()=>Math.sqrt(-2*Math.log(1-r()*.999999999))*Math.cos(TAU*r());           /* bell-shaped, sd 1 */
  r.exp=()=>-Math.log(1-r()*.999999999);                                        /* waiting time, mean 1 */
  r.pois=m=>{if(m<=0)return 0;if(m>40)return Math.max(0,Math.round(m+Math.sqrt(m)*r.g()));let L=Math.exp(-m),k=0,p=1;do{k++;p*=r();}while(p>L);return k-1;};
  r.fork=k=>dice(Math.imul(seed^Math.imul(k+1,0x9E3779B1),0x85EBCA6B)>>>0);return r;}
/* ---------- filters ---------- */
class Biquad{constructor(){this.b0=1;this.b1=this.b2=this.a1=this.a2=this.z1=this.z2=0;}
  /* type lp hp bp(peak 1) peak ls hs notch; g in dB for the last ones */
  set(type,f,q=.7071,sr=SR,g=0){const w=TAU*clamp(f,2,sr*.49)/sr,c=Math.cos(w),s=Math.sin(w),al=s/(2*q),A=Math.pow(10,g/40);let b0,b1,b2,a0=1+al,a1=-2*c,a2=1-al;
    if(type==='lp'){b1=1-c;b0=b2=b1/2;}else if(type==='hp'){b1=-(1+c);b0=b2=-b1/2;}else if(type==='bp'){b0=al;b1=0;b2=-al;}else if(type==='notch'){b0=b2=1;b1=a1;}
    else if(type==='peak'){b0=1+al*A;b1=a1;b2=1-al*A;a0=1+al/A;a2=1-al/A;}
    else{const r=2*Math.sqrt(A)*al,k=type==='ls'?1:-1;b0=A*((A+1)-k*(A-1)*c+r);b1=k*2*A*((A-1)-k*(A+1)*c);b2=A*((A+1)-k*(A-1)*c-r);a0=(A+1)+k*(A-1)*c+r;a1=-k*2*((A-1)+k*(A+1)*c);a2=(A+1)+k*(A-1)*c-r;}
    this.b0=b0/a0;this.b1=b1/a0;this.b2=b2/a0;this.a1=a1/a0;this.a2=a2/a0;return this;}
  tick(x){const y=this.b0*x+this.z1;this.z1=this.b1*x-this.a1*y+this.z2;this.z2=this.b2*x-this.a2*y;return y;}
  run(X){for(let i=0;i<X.length;i++)X[i]=this.tick(X[i]);return X;}}
const bq=(type,f,q,sr,g)=>new Biquad().set(type,f,q,sr,g);
/* one pole, for control signals: k(seconds) */
const pole=(sec,sr=SR)=>1-Math.exp(-1/(sec*sr));
/* pink noise (Kellet), about unit rms */
class Pink{constructor(r){this.r=r;this.b=new Float64Array(7);}tick(){const w=this.r.w()*1.732,b=this.b;b[0]=.99886*b[0]+w*.0555179;b[1]=.99332*b[1]+w*.0750759;b[2]=.969*b[2]+w*.153852;b[3]=.8665*b[3]+w*.3104856;b[4]=.55*b[4]+w*.5329522;b[5]=-.7616*b[5]-w*.016898;const y=b[0]+b[1]+b[2]+b[3]+b[4]+b[5]+b[6]+w*.5362;b[6]=w*.115926;return y*.33;}}
/* a bank of resonances: what a panel, a disc, a chain link does when it is struck. modes [[Hz, seconds to 1/e, how loud], ...]. tick(force) */
class Modes{constructor(m,sr=SR){this.m=m.filter(q=>q[0]<sr*.46).map(([f,d,a])=>{const r=Math.exp(-1/(d*sr)),w=TAU*f/sr;return {b:a*Math.sin(w),c:2*r*Math.cos(w),d:r*r,y1:0,y2:0};});}
  tick(x){let s=0;for(const q of this.m){const y=q.b*x+q.c*q.y1-q.d*q.y2;q.y2=q.y1;q.y1=y;s+=y;}return s;}}
/* half the rate, with a long clean filter (for what is worked out at 96 or 192 kHz) */
const HB=(()=>{const n=95,h=new Float64Array(n),m=(n-1)/2;let s=0;for(let i=0;i<n;i++){const x=i-m,w=.42-.5*Math.cos(TAU*i/(n-1))+.08*Math.cos(2*TAU*i/(n-1));h[i]=(x===0?.46:Math.sin(Math.PI*.46*x)/(Math.PI*x))*w;s+=h[i];}return h.map(v=>v/s);})();
const half=X=>{const n=X.length>>1,o=new Float32Array(n),m=HB.length,c=(m-1)/2;for(let i=0;i<n;i++){let s=0;const j=2*i-c;for(let k=0;k<m;k++){const q=j+k;if(q>=0&&q<X.length)s+=HB[k]*X[q];}o[i]=s;}return o;};
/* =====================================================================================
   THE PIPES: from the Digital Engine Synth (Waveguide in engine-dsp.js), the pulse running to and fro in a real pipe. The same scattering, the length kept to a fraction of a sample, and the
   gas's own speed of sound as it cools on the way. sec=[[length m, bore m, packing 0..1, speed of sound], ...] from the valve outward
   ===================================================================================== */
class Pipe{
  constructor(sec,sr,rPort=.7,rEnd=-.8,c0=500){const n=this.n=sec.length;this.rPort=rPort;this.rEnd=rEnd;this.R=[];this.L=[];this.p=0;const F=k=>new Float64Array(k);
    this.m=new Int32Array(n);this.fr=F(n);this.a=F(n);this.g=F(n);this.K=F(n);this.yr=F(n);this.yl=F(n);this.ar=F(n);this.al=F(n);this.nr=F(n);this.nl=F(n);this.apR=F(n);this.apL=F(n);
    for(let i=0;i<n;i++){const [l,,pk,c]=sec[i],d=Math.max(2.5,l/(c||c0)*sr),k=Math.floor(d-.5);this.m[i]=k;const f=d-k;this.fr[i]=(1-f)/(1+f);const x=48000/sr,a48=Math.min(.75,1-Math.min(.9,.6*pk));this.a[i]=1-Math.pow(1-a48,x);this.g[i]=.985-.08*pk;this.R.push(F(k));this.L.push(F(k));}
    this.q=new Int32Array(n);for(let i=0;i<n-1;i++){const A1=sec[i][1]**2,A2=sec[i+1][1]**2;this.K[i]=(A1-A2)/(A1+A2);}
    this.tip=0;this.u1=0;this.dn=1e-20;this.kt=1-Math.pow(.5,48000/sr);this.sr=sr;}
  /* x: flow pushed in at the valve. Gives what the open end radiates (the change of its flow) */
  tick(x){const n=this.n,{a,g,ar,al,nr,nl,R,L,q,yr,yl,K,m,fr,apR,apL}=this;
    for(let i=0;i<n;i++){const k=q[i];let v=R[i][k],o=fr[i]*v+apR[i];apR[i]=v-fr[i]*o;yr[i]+=a[i]*(o-yr[i]);ar[i]=yr[i]*g[i];v=L[i][k];o=fr[i]*v+apL[i];apL[i]=v-fr[i]*o;yl[i]+=a[i]*(o-yl[i]);al[i]=yl[i]*g[i];}
    this.back0=al[0];this.dn=-this.dn;nr[0]=this.rPort*al[0]+x+this.dn;
    for(let i=0;i<n-1;i++){const k=K[i];nr[i+1]=(1+k)*ar[i]-k*al[i+1];nl[i]=k*ar[i]+(1-k)*al[i+1];}
    this.tip+=this.kt*(ar[n-1]-this.tip);const back=this.rEnd*this.tip,u=ar[n-1]-back;nl[n-1]=back;const out=(u-.6*this.u1);this.u1=u;this.flow=u;
    for(let i=0;i<n;i++){const k=q[i];R[i][k]=nr[i];L[i][k]=nl[i];q[i]=k+1>=m[i]?0:k+1;}return out;}}
/* =====================================================================================
   THE NOTES. N=notes(file). Times are seconds of the FILM (0 its first picture); the notes reach a little before it and behind it
     N.dur            how long the film is          N.len     samples in every buf (PRE + film + POST)          N.i(t)   the sample of a moment
     N.at(name,t)     a number of the truck at a moment: N.at('speed',3.2), N.at('w2_slipV',7). The names stand in ear.js. w0 front left, w1 front right, w2 rear left, w3 rear right
     N.track(name,{med,sig})   the whole of it at 240 Hz, freed of single wild steps (med: seconds) and rounded (sig: seconds). name may be a function (i=>number) of the raw row number
     N.up(track)      a 240 Hz track drawn out to one number for each sample
     N.spot([f,u,r])  a path for a source: a spot of the truck, metres ahead of its middle, up from the ground it stands on, to its right. Exhaust tip [-2.30,.66,.55], snorkel's mouth [.25,2.05,1]
     N.foot(k)        a path: where tyre k meets the ground                      N.still(x,y,z)  a path that stays
     N.thrown(i,k)    what the picture's own spray knows of wheel k in its step i (60 a second, N.ti(i) its moment): {x,y,z,hx,hz,vx,vz,v,tread,wet,dry,gnd,on,soil,wd,lev,wind}
     N.events         {crank, catch, run, off, gears:[[t,from,to]], ...}  worked out from the notes
     N.cams           the shots: {id,a,b,eye(t,o),fwd(t,o)}
   ===================================================================================== */
function notes(file){const D=JSON.parse(fs.readFileSync(file)),E=D.truck,nc=E.cols.length,n=E.n,b=Buffer.from(E.rows,'base64'),A=new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)),ix=Object.fromEntries(E.cols.map((c,i)=>[c,i]));
  const cams=D.cam,T0=cams[0].at-cams[0].a,dur=cams[cams.length-1].b,len=Math.round((PRE+dur+POST)*SR),hz=E.hz;for(const s of cams)if(Math.abs(s.at-s.a-T0)>1e-6||s.speed!==1)throw Error('the shots do not follow the drive in one go');
  const row=t=>(t+T0)*hz-1,raw=(name,i)=>A[clamp(i,0,n-1)*nc+ix[name]];   /* (row i is the truck AFTER step i: the moment (i+1)/hz of the drive) */
  const N={D,E,T0,dur,len,hz,n,cols:E.cols,cams:[],spec:E.spec,dsp:E.dsp,car:E,i:t=>Math.round((t+PRE)*SR),t:i=>i/SR-PRE,raw,row,trackT:i=>(i+1)/hz-T0};
  N.at=(name,t)=>{const x=clamp(row(t),0,n-1),i=Math.floor(x),f=x-i,c=ix[name];if(c===undefined)throw Error('no such note: '+name);const a=A[i*nc+c],q=A[Math.min(n-1,i+1)*nc+c];return a+(q-a)*f;};
  const cache=new Map();
  N.track=(name,{med=0,sig=0}={})=>{const key=typeof name==='string'?name+'/'+med+'/'+sig:null;if(key&&cache.has(key))return cache.get(key);if(typeof name==='string'&&ix[name]===undefined)throw Error('no such note: '+name);let X=new Float32Array(n);for(let i=0;i<n;i++)X[i]=typeof name==='function'?name(i):A[i*nc+ix[name]];
    if(med>0){const h=Math.max(1,Math.round(med*hz/2)),Y=new Float32Array(n),w=[];for(let i=0;i<n;i++){w.length=0;for(let j=Math.max(0,i-h);j<=Math.min(n-1,i+h);j++)w.push(X[j]);w.sort((a,b)=>a-b);Y[i]=w[w.length>>1];}X=Y;}
    if(sig>0){const h=Math.ceil(sig*hz*3),g=[];for(let j=-h;j<=h;j++)g.push(Math.exp(-.5*(j/hz/sig)**2));const Y=new Float32Array(n);for(let i=0;i<n;i++){let s=0,q=0;for(let j=-h;j<=h;j++){const k=i+j;if(k<0||k>=n)continue;s+=g[j+h]*X[k];q+=g[j+h];}Y[i]=s/q;}X=Y;}
    if(key)cache.set(key,X);return X;};
  N.of=(X,t)=>{const x=clamp(row(t),0,n-1),i=Math.floor(x),f=x-i;return X[i]+(X[Math.min(n-1,i+1)]-X[i])*f;};
  N.up=X=>{const o=new Float32Array(len);for(let i=0;i<len;i++){const x=clamp(row(i/SR-PRE),0,n-1),k=Math.floor(x),f=x-k;o[i]=X[k]+(X[Math.min(n-1,k+1)]-X[k])*f;}return o;};
  /* the body's place and turn, gently rounded (5 ms): a step in the position would click in the air's delay */
  const P=['x','y','z','m0','m1','m2','m3','m4','m5','m6','m7','m8'].map(k=>N.track(k,{sig:.006}));
  N.spot=q=>{const f=q[0]-E.cg[0],u=q[1]-E.cg[1],r=q[2];return (t,o)=>{const x=clamp(row(t),0,n-1),i=Math.floor(x),g=x-i,j=Math.min(n-1,i+1),v=k=>P[k][i]+(P[k][j]-P[k][i])*g;o[0]=v(0)+v(3)*f+v(4)*u+v(5)*r;o[1]=v(1)+v(6)*f+v(7)*u+v(8)*r;o[2]=v(2)+v(9)*f+v(10)*u+v(11)*r;return o;};};
  const FT=[0,1,2,3].map(k=>['x','y','z'].map(c=>N.track('w'+k+'_'+c,{med:.03,sig:.012})));N.foot=k=>(t,o)=>{for(let j=0;j<3;j++)o[j]=N.of(FT[k][j],t);return o;};
  N.still=(x,y,z)=>(t,o)=>{o[0]=x;o[1]=y;o[2]=z;return o;};
  /* what the wheels throw, as the picture has it */
  const tb=Buffer.from(E.throw||'','base64'),TH=new Float32Array(tb.buffer.slice(tb.byteOffset,tb.byteOffset+tb.length)),O=E.origin;N.throwN=E.throwN;N.ti=i=>i/60-T0;N.stepOf=t=>clamp(Math.round((t+T0)*60),0,E.throwN);
  N.thrown=(i,k)=>{const o=clamp(i,0,E.throwN)*80,q=o+26+k*13;return {x:TH[q]-O[0],y:TH[q+1]-O[1],z:TH[q+2]-O[2],hx:TH[q+3],hz:TH[q+4],tread:TH[q+5],wet:TH[q+6],dry:TH[q+7],glow:TH[q+8],gnd:TH[q+9]-O[1],on:TH[q+10],soil:TH[q+11],wd:TH[q+12],vx:TH[o+12],vy:TH[o+13],vz:TH[o+14],v:Math.hypot(TH[o+12],TH[o+14]),lev:TH[o+15]-O[1],wind:TH[o+24],wetSides:TH[o+25],rx:TH[o+5],rz:TH[o+11]};};
  /* the moments things happen */
  const ST=N.track('st'),GR=N.track('gear'),first=(f,a=0)=>{for(let i=a;i<n;i++)if(f(i))return i;return -1;},ev=N.events={};const on=first(i=>ST[i]===1),ca=first(i=>ST[i]===2),ru=first(i=>ST[i]===3),sp=first(i=>ST[i]===4,ru),of=first(i=>ST[i]===0,sp);const tt=i=>i<0?null:N.trackT(i);
  Object.assign(ev,{crank:tt(on),catch:tt(ca),run:tt(ru),key:tt(sp),off:tt(of),gears:[]});for(let i=1;i<n;i++)if(GR[i]!==GR[i-1])ev.gears.push([tt(i),GR[i-1],GR[i]]);const V=N.track('speed');ev.away=tt(first(i=>V[i]>.1,ru));ev.stop=tt((()=>{let i=n-1;while(i>0&&V[i]<.05)i--;return i;})());
  ev.water=tt(first(i=>N.trackT(i)>ev.away+1.5&&Math.max(raw('w0_wdE',i),raw('w1_wdE',i))>.006));
  /* the shots. Between pictures the lens glides; before the first and after the last it goes on the same way */
  for(const s of cams){const p=s.pics.slice(1),m=p.length,T=p.map(q=>(q.from+q.T)/2-T0),get=(key)=>(t,o)=>{let x=(t-T[0])/(T[m-1]-T[0])*(m-1);x=clamp(x,0,m-1.0001);const i=Math.floor(x),f=x-i,a=p[Math.max(0,i-1)][key],b=p[i][key],c=p[Math.min(m-1,i+1)][key],d=p[Math.min(m-1,i+2)][key];
      for(let k=0;k<3;k++){const c1=.5*(c[k]-a[k]),c2=a[k]-2.5*b[k]+2*c[k]-.5*d[k],c3=.5*(d[k]-a[k])+1.5*(b[k]-c[k]);o[k]=((c3*f+c2)*f+c1)*f+b[k];}return o;};N.cams.push({id:s.id,a:s.a,b:s.b,eye:get('eye'),fwd:get('fwd'),pics:p});}
  N.cam=t=>N.cams.find(s=>t<s.b)||N.cams[N.cams.length-1];
  N.buf=()=>new Float32Array(len);return N;}
/* =====================================================================================
   THE EAR. Two capsules 17 cm apart, turned 55 degrees out to each side (the way real stereo microphones for film stand), at the lens. For each capsule the way from the source is worked out,
   straight and once over the ground; the sound arrives that much later, weaker by the distance, duller by the air and by the capsule's back. At a cut the ears jump with the lens (a short melt).
   ===================================================================================== */
const EAR={gap:.085,turn:55*Math.PI/180,near:.35,melt:.016,ground:.82};
function capsules(cam,t,w){const e=w.e||(w.e=[0,0,0]),f=w.f||(w.f=[0,0,0]);cam.eye(t,e);cam.fwd(t,f);const l=Math.hypot(f[0],f[2])||1,fx=f[0]/l,fz=f[2]/l,rx=-fz,rz=fx,c=Math.cos(EAR.turn),s=Math.sin(EAR.turn);
  w.L=[e[0]-rx*EAR.gap,e[1],e[2]-rz*EAR.gap,fx*c-rx*s,fz*c-rz*s];w.R=[e[0]+rx*EAR.gap,e[1],e[2]+rz*EAR.gap,fx*c+rx*s,fz*c+rz*s];return w;}
/* how a capsule takes a sound from a direction: cosine to its front -> level, and how dull (0 bright, 1 dull) */
const take=c=>.55+.45*c;
/* arrival at one capsule: {d metres, g gain, dull 0..1} straight (h=1) or by the ground (h=-1) */
function reach(cap,x,y,z,h,o,size=0){const dx=x-cap[0],dy=h*y-cap[1],dz=z-cap[2],d=Math.sqrt(dx*dx+dy*dy+dz*dz)+1e-9,c=(dx*cap[3]+dz*cap[4])/d;o.d=d;o.g=take(c)/Math.max(EAR.near,Math.sqrt(d*d+size*size));o.dull=.5-.5*c;return o;}
/* air and capsule in one: a one-pole's coefficient. At 1 m from the front nothing, at 30 m from the back plainly duller */
const dullK=(d,dull)=>1-Math.exp(-TAU*clamp(23000/(1+d/55)*(1-.62*dull),900,23000)/SR);
const HM=(a,b,c,d,f)=>{const c1=.5*(c-a),c2=a-2.5*b+2*c-.5*d,c3=.5*(d-a)+1.5*(b-c);return ((c3*f+c2)*f+c1)*f+b;};
/* one source into a stereo pair (added). src.size: how large it is, metres (no louder than that when the lens is inside it). src.ground: how much the ground gives back (0..1) */
function hear(N,src,out){const X=src.buf,B=48,p=[0,0,0],w={},o={},gr=src.ground===undefined?EAR.ground:src.ground,n0=N.i(0),nT=Math.round(N.dur*SR);
  for(const cam of N.cams){const m=Math.round(EAR.melt*SR),i0=Math.max(0,Math.round(cam.a*SR)-(cam.a>0?m>>1:0)),i1=Math.min(nT,Math.round(cam.b*SR)+(m>>1));
    const nb=Math.ceil((i1-i0)/B)+1,W=[];for(let q=0;q<4;q++)W.push({d:new Float64Array(nb),g:new Float64Array(nb),k:new Float64Array(nb)});let te=[0,0,0,0];
    for(let b=0;b<nb;b++){const t=(i0+b*B)/SR;capsules(cam,t,w);for(let q=0;q<4;q++){const cap=q&1?w.R:w.L,h=q<2?1:-1;let d=te[q];for(let it=0;it<4;it++){src.path(t-d/C,p);reach(cap,p[0],p[1],p[2],h,o,src.size||0);d=o.d;}te[q]=d;W[q].d[b]=d/C*SR;W[q].g[b]=o.g*(h<0?gr:1);W[q].k[b]=dullK(d,o.dull)*(h<0?.8:1);}}
    for(let q=0;q<4;q++){if(q>1&&!gr)continue;const O=out[q&1],{d,g,k}=W[q];let y=0;for(let i=i0;i<i1;i++){const r=i-i0,b=(r/B)|0,f=(r-b*B)/B,dl=d[b]+(d[b+1]-d[b])*f,x=n0+i-dl,j=Math.floor(x);if(j<2||j>=X.length-3)continue;const v=HM(X[j-1],X[j],X[j+1],X[j+2],x-j);y+=(k[b]+(k[b+1]-k[b])*f)*(v-y);
        let e=1;if(cam.a>0&&r<m)e=Math.sin(Math.PI/2*r/m);if(cam.b<N.dur&&i1-i<=m)e*=Math.cos(Math.PI/2*(1-(i1-i)/m));O[i]+=y*(g[b]+(g[b+1]-g[b])*f)*e;}}}
  return out;}
/* grains into a stereo pair. Each has a place of its own, and is heard when its sound has come over */
function hearGrains(N,G,out){const w={},o={},nT=Math.round(N.dur*SR);let n=0;
  for(const cam of N.cams){let tw=-9;for(const g of G){if(g.t<cam.a-.25||g.t>cam.b+.05)continue;if(Math.abs(g.t-tw)>.01){capsules(cam,clamp(g.t,cam.a,cam.b),w);tw=g.t;}
      for(let q=0;q<2;q++){reach(q?w.R:w.L,g.x,g.y,g.z,1,o);const at=(g.t+o.d/C)*SR,i0=Math.ceil(at),lo=Math.round(cam.a*SR),hi=Math.min(nT,Math.round(cam.b*SR)),O=out[q],a=g.a*o.g*(g.y<.12?1.6:1.25);if(!(a>1e-7)||i0>=hi)continue;const k=dullK(o.d,o.dull);n++;
        if(g.w){const r=g.r||1,W=g.w,m=Math.floor((W.length-2)/r);let y=0;for(let i=Math.max(0,lo-i0);i<m;i++){const s=i0+i;if(s>=hi)break;const x=(i+i0-at)*r,j=x|0,f=x-j;y+=k*(W[j]+(W[j+1]-W[j])*f-y);O[s]+=y*a;}}
        else{const d=g.d||.004,L=Math.min(Math.ceil(d*7*SR),SR),e=Math.exp(-1/(d*SR)),up=g.up||0;let A=a,ph=(i0-at)*g.f/SR,y=0,at_=1-Math.exp(-1/((g.rise||.00008)*SR)),en=0;for(let i=0;i<L;i++){const s=i0+i;ph+=g.f*(1+up*i/L*3)/SR;A*=e;en+=at_*(1-en);if(s<lo)continue;if(s>=hi)break;y+=k*(Math.sin(TAU*ph)*A*en-y);O[s]+=y;}}}}}
  return n;}
/* ---------- files ---------- */
/* WAV, 24 bit unless told (or 32: whole floats) */
function writeWav(file,ch,sr=SR,bits=24){const n=ch[0].length,m=ch.length,by=bits/8,b=Buffer.alloc(44+n*m*by);b.write('RIFF',0);b.writeUInt32LE(36+n*m*by,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(bits===32?3:1,20);b.writeUInt16LE(m,22);b.writeUInt32LE(sr,24);b.writeUInt32LE(sr*m*by,28);b.writeUInt16LE(m*by,32);b.writeUInt16LE(bits,34);b.write('data',36);b.writeUInt32LE(n*m*by,40);
  let o=44;const r=dice(77);for(let i=0;i<n;i++)for(let c=0;c<m;c++){const v=ch[c][i];if(bits===32)b.writeFloatLE(v,o);else{const q=Math.pow(2,bits-1)-1;b.writeIntLE(clamp(Math.round(v*q+(bits===16?r()-r():0)),-q-1,q),o,by);}o+=by;}fs.mkdirSync(path.dirname(path.resolve(file)),{recursive:true});fs.writeFileSync(file,b);return file;}
const rms=(X,a=0,b=X.length)=>{let s=0;for(let i=a;i<b;i++)s+=X[i]*X[i];return Math.sqrt(s/Math.max(1,b-a));},peak=X=>{let m=0;for(let i=0;i<X.length;i++){const v=Math.abs(X[i]);if(v>m)m=v;}return m;},toSpl=x=>20*Math.log10(Math.max(1e-9,x)/2e-5);
module.exports={SR,PRE,POST,C,TAU,clamp,lerp,ss,dB,spl,toSpl,dice,Biquad,bq,pole,Pink,Modes,half,Pipe,notes,EAR,capsules,reach,hear,hearGrains,writeWav,rms,peak};
