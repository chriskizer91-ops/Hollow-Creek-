/* WATER THAT THE WHEELS MOVE. No noise with a volume knob: everything here is a sum of single things that happen, each at its own moment.
     the hit       a tyre's face meets still water: its first lugs slap one after the other (a very sharp edge, then the weight of the water), the air caught between them booms, and the wave goes up into the arch
     the sheet     the water a tyre squeezes out flies as a thin skin that runs out into jets, a hand apart. They are THE SAME JETS the picture draws (same dice, same metre of tread: src/throw.js).
                   Each tears in patches: a hole opens and runs, and all its threads snap within a few thousandths of a second, bead after bead. Few holes are large, many are small. Every snap is one
                   small push on the air, short for a thin thread, longer for a thick one: ten thousands of them a second are the bright hiss, the patches its spitting, the strong and weak jets its flutter.
                   Near the tyre the skin tears first; further out patches tear in flight, each heard from where it flies, left and right of the lens; the finest threads are a mist that goes with the wheel
     the lugs      every lug squeezes out a spit of its own (their distances differ, as on a real tyre, so they do not hum)
     the roar      air beaten under water: bubbles of 1 to 11 mm ring (Minnaert: 3.26 / radius in metres, in Hz) and fall silent as bubbles in froth do, the large ones soonest; under it the slow thuds of the bow wave
     the arches    what the tread carries up drums on the liners, the floor and the sills: thousands of soft knocks on damped panels
     falling back  the drops fly as in the picture (same speeds, same brake of the air) and are heard where and when they come down: a click, and for some the note of the bubble they pull under.
                   What is thick comes down in lumps: a slap, a push, a crown that flies apart and falls once more as small plinking drops. That is the patter behind the truck, and it thins out by itself
     the wake      the furrow closes over its air and gurgles; the foam behind fizzes out
     after         the bow wave runs on by itself, comes back and laps at the tyres, ever smaller: a wash of hundreds of tiny bubbles, a soft clap under the rubber, a trickle; water runs off the truck where the picture lets it run; the wake's ripples arrive at the sides
   Loudness follows the work done on the water: depth x width x speed^3. */
'use strict';
const SET={
  level:.8,                                    /* one hand on everything at the wheels (sheet, roar, hit, arches); drops, foam and small water keep theirs */
  ref:{v:12,wd:.073},                          /* the numbers below are for this speed and depth */
  tear:{a:1.66,clusters:210,rips:2.0,snap:.0020,bead:.00030,w:[11.5e-6,210e-6],pow:2.22},   /* the skin at the tyre. a: Pa of a middling snap at 1 m; threads for a middling jet; seconds from bead to bead; how short and long a snap is; how fast thick ones get rare */
  veil:{a:3.65,clusters:120,bead:.00042,w:[11e-6,100e-6],pow:2.2},     /* the finest threads further out: a mist of snaps that goes with the wheel */
  rip:{a:2.85,n:12,life:.17},                  /* patches of skin that tear in flight, each where it flies: Pa at 1 m, how many for a middling jet, seconds until most are torn */
  lug:{n:21,tyre:2.95,a:.55,snaps:26},         /* lugs on each side of the tread, metres round */
  roar:{a:.245,rate:3000,r:[.0010,.011],pow:2.1},
  thud:{a:1.28,rate:46},
  arch:{a:.020,rate:1500},
  hit:{a:15,slow:.060,more:3.6,boom:14},
  fall:{a:47,strings:95,heavy:75},            /* a: how loud a drop comes down (x radius x speed^3); how many threads and heavy drops a wheel throws in a sixtieth of a second */
  clump:{a:2.6,n:.75},                         /* water that comes down in lumps (5 to 15 mm): Pa of a middling one at 1 m, how many a middling jet carries */
  wake:{fizz:9,fizzA:.020,ring:10,ringA:.030,life:1.0},
  creep:{a:.056},                              /* thin water under a slow wheel */
  lap:{a:.0065,speed:.8,n:40,fade:1.9},        /* waves coming back: Pa of a small bubble, metres a second in this depth, how many, seconds to fade */
  run:{a:.095},                                 /* what runs off the truck, against a drop of the spray */
  wind:1.5,high:1.15,wide:1};
module.exports=(K,N,opt={})=>{
const S=Object.assign({},SET,opt.set),{SR,TAU,clamp:cl,ss}=K,HZ=60,H1=1/HZ,S2=2*SR,D=K.dice(opt.seed||41017),G=[],marks=[],B0=S.ref;
/* ---------- the picture's own dice and shapes (src/throw.js) ---------- */
const mix=(a,b)=>{let h=Math.imul(a^Math.imul(b+1,0x9E3779B1),0x85EBCA6B);h^=h>>>13;h=Math.imul(h,0xC2B2AE35);return h^h>>>16;},H=(n,k)=>(mix(n,k)>>>8)/16777216,N1=(x,k)=>{const i=Math.floor(x);let f=x-i;f=f*f*(3-2*f);const a=H(i,k);return a+(H(i+1,k)-a)*f;};
const hard=v=>1.147*(1-Math.exp(-v/13)),drag=r=>{const d=Math.min(20.4,r*2000);return 9.81/(9.5*(1-Math.exp(-Math.pow(Math.max(.005,d)/1.77,1.15))))*.9;},brake=r=>drag(r)*(.42+.38*Math.min(1,r*1000));
const crest=(m,k)=>.60+.52*N1(m*.15,k)+.18*N1(m*.47,k+1),rise=(h,k)=>{const a=Math.sqrt(19.62*h);return a*(1+.067*k*a*.51*.98);},JT=6.3;
const nT=N.throwN,raw=Buffer.from(N.E.throw||'','base64'),TH=new Float32Array(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.length)),tread=i=>TH[cl(i,0,nT)*80+16];   /* metres of tread, as the picture counts them */
/* what one wheel does in one step */
const WH=[0,1,2,3].map(k=>{const L=[];for(let i=0;i<=nT;i++){const w=N.thrown(i,k),n=N.thrown(Math.min(i+1,nT),k),fr=k<2,side=k&1?1:-1,rx=-w.hz,rz=w.hx,v=Math.max(w.v,.5),r=(w.vx*rx+w.vz*rz)*side,vh=w.vx*w.hx+w.vz*w.hz,slip=Math.abs(w.tread)-Math.abs(vh),wet=Math.min(w.wet,1);let dx=n.x-w.x,dz=n.z-w.z;if(dx*dx+dz*dz>4)dx=dz=0;
  L.push({t:N.ti(i),m:tread(i),dm:cl(tread(i+1)-tread(i),0,3.9),x:w.x,z:w.z,dx,dz,hx:w.hx,hz:w.hz,rx,rz,vx:w.vx,vz:w.vz,v:w.v,sp:Math.abs(w.tread),wet,wd:Math.max(0,w.wd),lev:w.lev,fr,side,r,vh,lead:ss(.12,.60,r/v),trail:ss(.10,.60,-r/v),a:hard(w.v),b:1.8*(1+.30*cl(w.wet-1,0,1)),slip,on:w.on,wind:w.wind,wsd:w.wetSides,
    wS:wet*ss(3,10,w.v),wT:wet*cl(.35*ss(5,18,w.v)+.85*ss(2,11,slip),0,1),deep:.35+.65*Math.min(1.15,Math.max(0,w.wd)/B0.wd)});}return L;});
const Q=[0,0,0,0,0];
/* the water a tyre pushes aside: e 0 at the water .. 1 the crest, ly 1 flat .. .35 steep, tread metre m -> its speed in Q[0..2], where it leaves in Q[3],Q[4] */
function sheet(E,k,m,e,ly,n2,n3,u,inn){const n=crest(m,k*20),b=E.b,L=E.lead,s=E.side,sg=inn?-.6:1;let cU=rise(S.high*.5*Math.pow(b,2.33)*E.a*E.a*(n*n*(1-L)+(.70+.22*(n*n-.70))*L)*(1+1.35*L)*(1-.8*E.trail)*(E.fr?1:.6),1.7);if(inn)cU=Math.min(cU*.5,2.4);
  const cO=S.wide*26*(1-Math.exp(-E.v/26))*Math.sqrt(b/1.8)*(.55+.33*n)*(1-.28*L)*(1-.5*L)*(1-.5*E.trail),pe=e*(1.12-.12*e),vr=E.r*L*(.30+1.06*ss(0,.55,e))*sg,vh=E.vh*(.35+.30*e)*L+(n2*5+n3*1.5)*L*e,o=cO*ly*(.22+.78*e+.26*n2+.10*n3)*sg,f=(.20+.20*e)*(1-L);
  Q[0]=E.vx*f+E.rx*s*(vr+o)+E.hx*vh;Q[2]=E.vz*f+E.rz*s*(vr+o)+E.hz*vh;Q[1]=cU*(1+(1-ly)*.16)*pe*(1+.20*n2+.07*n3)+.25*e;const a=E.fr?.25+(e-1)*.30:.10+(e-1)*.26,q=s*(inn?-.10:.13);Q[3]=E.x+E.dx*u+E.rx*q+E.hx*a;Q[4]=E.z+E.dz*u+E.rz*q+E.hz*a;}
/* where and when a drop thrown from height h over the water comes down: {t, x, z, u: how fast}. kd: the brake of the air */
const LAND={};function land(px,h,pz,vx,vy,vz,kd,wind){const g=9.81/kd,w=S.wind*wind,WX=.83*w,WZ=.56*w;let t=(vy+Math.sqrt(vy*vy+19.62*Math.max(0,h)))/9.81*.85+.004;for(let q=0;q<7;q++){const e=Math.exp(-kd*t),y=h+(vy+g)*(1-e)/kd-g*t,u=(vy+g)*e-g;if(u>-.02){t*=1.4;continue;}t-=y/u;if(!(t>0))return null;}const e=Math.exp(-kd*t),f=(1-e)/kd;
  LAND.t=t;LAND.x=px+vx*f+WX*(t-f);LAND.z=pz+vz*f+WZ*(t-f);LAND.u=Math.hypot(vx*e+WX*(1-e),(vy+g)*e-g,vz*e+WZ*(1-e));LAND.dn=Math.abs((vy+g)*e-g);return LAND;}
/* ---------- one push on the air ----------
   x(2-x)e^-x: up at once, through nought, dies away; no lasting pressure. Its middle pitch is .225 / w. Tables for 36 lengths, each on 8 places between two samples (96 kHz) */
const PW0=11e-6,PQ=1.16,PN=36,PF=8,PT=[];for(let i=0;i<PN;i++){const w=PW0*Math.pow(PQ,i)*S2,n=Math.ceil(w*10)+2,row=[];for(let f=0;f<PF;f++){const a=new Float32Array(n);for(let j=0;j<n;j++){const x=(j-f/PF)/w;a[j]=x>0?x*(2-x)*Math.exp(-x)*2.17:0;}row.push(a);}PT.push(row);}
const wi=w=>cl(Math.round(Math.log(w/PW0)/Math.log(PQ)),0,PN-1);
const push=(B,t,w,a)=>{const s=(t+K.PRE)*S2,i=Math.ceil(s);if(!(i>1))return;const p=PT[wi(w)][((i-s)*PF|0)?PF-((i-s)*PF|0):0],n=Math.min(p.length,B.length-i);for(let j=0;j<n;j++)B[i+j]+=a*p[j];};
/* the same, any length (seconds), for the slow heavy ones */
const heave=(B,t,w,a)=>{const s=(t+K.PRE)*S2,n=w*S2*11|0,i=Math.round(s);if(i<1)return;for(let j=0;j<n&&i+j<B.length;j++){const x=j/S2/w;B[i+j]+=a*x*(2-x)*Math.exp(-x)*2.17;}};
/* a bubble: its note, how soon it is silent (heat and sound and the water's thickness take it: van den Doel), a little rise as it nears the top */
const note=r=>3.26/r,still=r=>1/(.13/r+.0072*Math.pow(r,-1.5));
/* under a wheel it rings in froth, not in clear water: the larger it is, the sooner the froth chokes it. (Clear 200 Hz bubbles by the dozen made a hum) */const foam=r=>Math.min(1,Math.pow(.0022/r,.7));
const ring=(B,t,r,a,up)=>{const f=note(r)*TAU/SR,d=still(r)*foam(r)*SR,n=Math.min(d*6,9600)|0,i=Math.round((t+K.PRE)*SR);if(i<1||i+n>=B.length)return;let e=a,ph=0;const q=Math.exp(-1/d),c=up/d;for(let j=0;j<n;j++){ph+=f*(1+c*j);e*=q;B[i+j]+=e*Math.sin(ph);}};
const pw=(r,a,b,p)=>{const u=r();if(Math.abs(p-1)<1e-3)return a*Math.pow(b/a,u);const q=1-p;return Math.pow(Math.pow(a,q)+u*(Math.pow(b,q)-Math.pow(a,q)),1/q);};   /* a power law between a and b */
const size=(r,a,b,p)=>{const x=pw(r,a,b,p)*Math.exp(.30*r.g());return x>b?b*(.40+.95*r()):x;};   /* (bubbles: no crowd at the largest size, or that one's note would stand out) */
/* turbulence: a strength that wavers at every pace at once (a cascade: each finer layer multiplies) */
const waver=(seed,amt=.32,f0=2.3,n=7)=>{const s=seed*131;return t=>{let g=0;for(let j=0,f=f0;j<n;j++,f*=2.17)g+=(N1((t+9)*f,s+j)-.5)*2;return Math.exp(g*amt*1.6-amt*amt*n*.42);};};
const src=[],add=(name,buf,path,o)=>{for(let i=0;i<buf.length;i++)buf[i]*=S.level;K.bq('hp',26,.7071).run(buf);src.push(Object.assign({name,stem:'water',buf,path},o));return buf;};
/* where each wheel comes into the water at speed */
const HITS=[];for(let k=0;k<4;k++){let dry=0;for(let i=1;i<=nT;i++){const E=WH[k][i];if(E.wet<.5){dry++;continue;}if(dry>6&&E.v>2.5){const h={t:N.ti(i)-.5*H1,k,v:E.v,x:E.x,z:E.z};HITS.push(h);marks.push({t:h.t,what:'water hit, wheel '+['front left','front right','rear left','rear right'][k]});}dry=0;}}
const fresh=(k,t)=>{let g=1;for(const h of HITS)if(h.k===k&&t>=h.t-.004)g+=S.hit.more*Math.exp(-(t-h.t)/S.hit.slow);return g;};
/* =========================================================== AT EACH WHEEL =========================================================== */
const pitch=(()=>{const r=K.dice(7),P=[];let s=0;for(let i=0;i<S.lug.n;i++){const l=[.86,1,1.15][r()*3|0]*(1+.03*r.w());P.push(s);s+=l;}return P.map(p=>p/s);})();   /* where the lugs stand on the tread: three lengths, shuffled */
const POS=[1.53,-1.36],RIPS=[],LUMPS=[];
for(let k=0;k<4;k++){const r=D.fork(k+1),L=WH[k],A=new Float32Array(N.len*2),V=new Float32Array(N.len*2),R=N.buf(),tu=waver(k+3,.20),tv=waver(k+13,.13,1.4,6),fr=k<2,am=fr?1:.70,side=k&1?1:-1;
  /* a thread that snaps bead by bead */
  const thread=(B,t,o,a,w0)=>{const nb=2+r.exp()*4.5|0;let s=t,q=a*(r()<.5?-1:1);for(let j=0;j<nb;j++){push(B,s,w0*(.75+.6*r()),q*(.35+.9*r()));s+=o.bead*r.exp()*(w0/3e-5);q*=.93*(r()<.35?-1:1);}};
  for(let i=0;i<nT;i++){const E=L[i];if(E.t>N.dur+.3||E.t<-.9||E.wet<.02||E.wS<.004||E.dm<.0005)continue;
    /* the jets of the picture that leave in this step */
    const m0=E.m*JT,m1=(E.m+E.dm)*JT;for(let j=Math.floor(m0)-1;j<=m1;j++){const c=j+.15+.7*H(j,k*8+301);if(c<m0||c>=m1)continue;const t=E.t+(c-m0)/(m1-m0)*H1,m=c/JT,st=H(j,k*8+302),n=crest(m,k*20),f=fresh(k,t),
        jl=H(j,k*8+305),br=Math.pow(2,1.5*(H(j,k*8+306)-.5)),long=.5+1.6*jl*jl,str=(.07+3.1*Math.pow(st,4.6)*(.4+1.2*H(j,k*8+303)))*n*n*1.25,vv=E.v/B0.v,g=Math.pow(vv,1.35)*Math.sqrt(E.wS)*am*Math.sqrt(f)*tu(t),wk=Math.pow(1/Math.max(.25,vv),.45),nc=S.tear.clusters*str*vv*E.deep*(.6+.4*f);
      /* a hole opens in the skin and runs: all its threads snap within a few thousandths. A few large holes, many small ones */
      const W=[];let sum=0;for(let z=1+r.pois(S.tear.rips*(.5+.5*str));z>0;z--){const u=r(),w=Math.min(18,Math.pow(r()+.02,-1));sum+=w;W.push([u,w,.003+(.026*u*u+.018*r()*r.exp())*long,.6+.8*r(),.8+.5*r()]);}
      for(const [u,w,dl,lo,br2] of W){const ta=S.tear.snap*Math.sqrt(w)*(.8+.7*r());for(let q=r.pois(nc*w/sum);q>0;q--)thread(A,t+dl+ta*r.exp(),S.tear,S.tear.a*g*lo*Math.pow(r()+.05,-.42)*.62,pw(r,...S.tear.w,S.tear.pow)*wk*br*br2*(1.35-.6*u));}
      /* and the patches that fly on and tear out there, over the water and round the lens: each a place of its own */
      for(let q=r.pois(S.rip.n*str*Math.sqrt(vv)*E.deep*(.6+.4*f)),d0=0,left=0,big=1;q>0;q--){const inn=r()<.12,uu=(c-m0)/(m1-m0);if(left--<=0){left=r.exp()*5|0;d0=.030+S.rip.life*r.exp()*(.5+.5*long);big=.45*Math.pow(r()+.05,-.5);}const dl=d0+.007*r.exp();if(dl>.8)continue;
        sheet(E,k,m,Math.pow(r(),.7),r()<.72?.46+.26*r():.27+.76*r(),N1(m*.9+r(),k*20+5)-.5,N1(m*2.3+r(),k*20+6)-.5,uu,inn);const e1=(1-Math.exp(-1.6*dl))/1.6,y=E.lev+.05+Q[1]*e1-4.9*dl*dl*.9;if(y<E.lev+.02)continue;
        RIPS.push({t:t+dl,x:Q[3]+Q[0]*e1,y,z:Q[4]+Q[2]*e1,a:S.level*S.rip.a*g*Math.min(1.7,big*Math.pow(r()+.03,-.5)*.5)*Math.exp(-dl*1.6),q:cl(wk*br*(.8+.5*r()),.6,2.4),stem:'water'});}
      /* a strong jet carries lumps */
      if(st>.3)for(let q=r.pois(S.clump.n*str*vv*E.deep*(.6+.4*f));q>0;q--)LUMPS.push([E,k,m,(c-m0)/(m1-m0),r()]);
      const nv=S.veil.clusters*str*vv*E.deep*(.6+.4*f);for(let z=1+r.pois(3+4*str),nz=z;z>0;z--){const u=r(),dl=(.045+.38*Math.pow(u,1.5)*long)*(.85+.3*r()),w=.25*Math.pow(r()+.03,-.5),lo=S.veil.a*g*(.6+.8*r())*.62*Math.pow(1-u*.8,1.1),ta=.004+.006*r();for(let q=r.pois(nv/nz*w*1.75);q>0;q--)thread(V,t+dl+ta*r.exp(),S.veil,lo*Math.pow(r()+.06,-.45),pw(r,...S.veil.w,S.veil.pow)*wk*br);}
      /* the root of a strong jet: a gulp of thick water, low */
      if(st>.45)push(A,t+.002,(3.0e-4+4e-4*r())*wk,S.tear.a*g*2.3*Math.sqrt(str)*(r()<.5?-1:1));}
    }
  /* the lugs, by how far the tread has turned */
  let turn=r()*S.lug.tyre;for(let i=0;i<nT;i++){const E=L[i],d=E.sp*H1;if(E.wet>.05&&d>1e-4&&E.t>-.9&&E.t<N.dur+.3){for(let q=0;q<2*S.lug.n;q++){const p=((pitch[q>>1]+(q&1?.5/S.lug.n:0))*S.lug.tyre-turn%S.lug.tyre+2*S.lug.tyre)%S.lug.tyre;if(p>=d)continue;
        const t=E.t+(p/d)*H1+.0006*r.g(),vv=Math.max(E.sp,E.v)/B0.v,on=ss(1.2,5,Math.max(E.sp,E.v)),g=S.lug.a*Math.pow(vv,1.15)*Math.sqrt(E.deep*E.wet)*am*on*tu(t)*Math.pow(r()+.04,-.3);if(!(on>0))continue;
        push(A,t,(2.0e-4+3.5e-4*r())/Math.sqrt(Math.max(vv,.2)),g*1.1*(r()<.5?-1:1));for(let z=r.pois(S.lug.snaps*vv);z>0;z--)thread(A,t+.0045*r()*r.exp()/Math.max(vv,.3),S.tear,g*.42,pw(r,...S.tear.w,1.4)*1.25);}}
    turn+=d;}
  /* the roar: bubbles beaten under, and the thuds of the wave before the tyre */
  for(let i=0;i<nT;i++){const E=L[i];if(E.wet<.05||E.t<-.9||E.t>N.dur+.3||E.v<.25)continue;const vv=E.v/B0.v,p=E.deep*E.wet,f=fresh(k,E.t),w=tv(E.t),lo=1+.12*(1-Math.min(1,vv));   /* (slower water rolls over larger bubbles) */
    for(let q=r.pois(S.roar.rate*H1*Math.pow(vv,.8)*p*w*(.5+.5*f));q>0;q--){const rb=size(r,S.roar.r[0]*lo,S.roar.r[1]*lo,S.roar.pow);ring(R,E.t+r()*H1,rb,S.roar.a*am*ss(.02,.25,vv)*Math.pow(vv,.95)*Math.pow(rb/.004,.75)*Math.pow(r()+.03,-.38)*Math.sqrt(f)*(r()<.5?-1:1),.02+.08*r());}
    for(let q=r.pois(S.thud.rate*H1*(.35+.65*vv)*w);q>0;q--)heave(A,E.t+r()*H1,(.0009+.0030*r()*r())/Math.pow(Math.max(vv,.15),.35),S.thud.a*am*Math.pow(vv,1.25)*Math.sqrt(p)*w*Math.exp(.55*r.g()-.15)*(r()<.5?-1:1));}
  /* the hit: the first lugs slap one after the other */
  for(const h of HITS)if(h.k===k){const p=S.hit.a*Math.pow(h.v/10.5,2)*(fr?1:.72);let t=h.t,g=1;for(let j=0;j<5;j++){for(const [w,q] of [[2.6e-5,1.1],[6e-5,1.3],[1.5e-4,1.25],[3.6e-4,1.15],[.0011,1.0],[.0031,.6]])heave(A,t+3e-4*r(),w*(.8+.4*r()),p*g*q*(j?.8+.4*r():1));for(let z=0;z<120;z++)thread(A,t+.004*r()*r.exp(),S.tear,p*g*.44*Math.pow(r()+.04,-.3),pw(r,...S.tear.w,1.5));t+=(.0065+.006*r())*10.5/h.v;g*=.60+.14*r();}
    for(let j=0;j<9;j++)ring(R,h.t+.002+.028*r()*r(),.0075+.013*r(),S.hit.boom*(h.v/10.5)*(fr?1:.7)*(.4+.6*r()),.08);}
  const near=K.half(A),X=N.buf();for(let i=0;i<N.len;i++)X[i]=near[i]+R[i];
  add('sheet '+k,X,N.spot([POS[k>>1]+.22,.30,side*1.12]),{size:.55,ground:.25});add('threads '+k,K.half(V),N.spot([POS[k>>1]-.65,.80,side*2.05]),{size:.9,ground:0});}
/* =========================================================== THE ARCHES =========================================================== */
for(let ax=0;ax<2;ax++){const r=D.fork(20+ax),F=N.buf(),P=new Float32Array(N.len*2),tw=waver(31+ax,.3,3.1,6);
  for(let k=ax*2;k<ax*2+2;k++){let turn=0;for(let i=0;i<nT;i++){const E=WH[k][i];turn+=E.sp*H1;if(E.wet<.05||E.t<-.9||E.t>N.dur+.3)continue;const up=.35*E.wS+E.wT,vv=Math.max(E.v,E.sp)/B0.v,f=fresh(k,E.t-.012);if(up<.01)continue;
      for(let q=r.pois(S.arch.rate*H1*up*E.deep*tw(E.t)*f);q>0;q--){const t=E.t+r()*H1+.010,a=S.arch.a*vv*vv*Math.pow(r()+.03,-.45)*.6,s=(t+K.PRE)*SR|0,n=8+r()*30|0;if(s<1||s+n>=F.length)continue;for(let j=0;j<n;j++)F[s+j]+=a*Math.sin(Math.PI*(j+.5)/n)/Math.sqrt(n)*2.2;push(P,t,(5e-5+1.6e-4*r()),a*7*(r()<.5?-1:1));}}
    for(const h of HITS)if(h.k===k){for(let z=0;z<90;z++){const s=(h.t+.008+.05*r()*r.exp()+K.PRE)*SR|0,n=30+r()*150|0,a=S.arch.a*6*(h.v/10.5)*(z?r():2.4)*(ax?.75:1);for(let j=0;j<n;j++)F[s+j]+=a*Math.sin(Math.PI*(j+.5)/n)/Math.sqrt(n)*2;}}}
  const z=ax?.89:1,M=new K.Modes([[58,.040,.8],[83,.036,1],[121,.030,.95],[167,.026,.85],[236,.021,.75],[329,.017,.62],[452,.013,.52],[640,.010,.42],[905,.007,.33],[1370,.0045,.26],[2150,.0028,.2]].map(([f,d,a])=>[f*z,d,a])),p=K.half(P),X=N.buf();for(let i=0;i<N.len;i++)X[i]=M.tick(F[i])*.62+p[i];
  add('arches '+(ax?'rear':'front'),X,N.spot([POS[ax],.70,0]),{size:1.1,ground:.4});}
/* =========================================================== DROPS THAT COME DOWN =========================================================== */
/* small shapes that many use (96 kHz). A thread lands bead after bead; a few of the beads pull a bubble under (a tick at 6 to 16 kHz); the foam: skins that burst */
const lib=(n,sec,f)=>{const r=D.fork(60+n),A=[];for(let i=0;i<n;i++){const w=new Float32Array(Math.ceil(sec(r)*S2)+400);f(w,r);let e=0;for(let j=0;j<w.length;j++)e=Math.max(e,Math.abs(w[j]));for(let j=0;j<w.length;j++)w[j]/=e||1;const q=200;for(let j=0;j<q;j++)w[w.length-1-j]*=j/q;A.push(w);}return A;};
const put=(W,s,w,a)=>{const p=PT[wi(w)][s*PF%PF|0],i=s|0;for(let j=0;j<p.length&&i+j<W.length;j++)W[i+j]+=a*p[j];},tick=(W,s,r,a,k=1)=>{const f=note(r)*TAU/S2,q=Math.exp(-1/(still(r)*k*S2));let e=a;for(let j=0,i=s|0;j<still(r)*k*S2*6&&i<W.length;j++,i++){e*=q;W[i]+=e*Math.sin(f*j*(1+.00002*j));}};
const STR=lib(420,r=>.007+.030*r()*r.exp()*.6,(W,r)=>{const n=W.length-400,nb=3+r()*17|0;let s=0;put(W,1,2.8e-5+4.5e-5*r(),1);for(let j=1;j<nb;j++){s=Math.pow(r(),1.3)*n;const z=.25+.75*r()*r();put(W,s,1.3e-5+5.5e-5*z*r(),z*(r()<.5?-1:1)*(.3+.6*r()));if(r()<.16)tick(W,s+r()*300,.00021+.00035*r()*r(),.30*z+.1);}});
const FIZ=lib(160,r=>.03+.08*r(),(W,r)=>{for(let j=6+r()*26|0;j>0;j--){const s=r()*(W.length-300),z=Math.pow(r()+.02,-.5)*.3;put(W,s,1.2e-5+3e-5*r()*r(),z*(r()<.5?-1:1));if(r()<.5)tick(W,s+8,.00024+.0006*r()*r(),z*.7);}});
/* a mouthful of water that moves as one: slow and soft */const SLO=lib(40,r=>.05+.05*r(),(W,r)=>{for(let j=0;j<5;j++){const w=(.00045+.0009*r())*S2,s=r()*W.length*.4,a=r.w();for(let i=s|0;i<W.length;i++){const x=(i-s)/w;if(x>0&&x<12)W[i]+=a*x*x*(3-x)*Math.exp(-x);}}});
/* a patch of skin that tears in flight: it opens at once and runs out, thread after thread */
const RIP=lib(260,r=>.005+.030*r()*r.exp()*.8,(W,r)=>{const n=W.length-400,k=.8+.9*r(),ta=n*(.16+.16*r());for(let j=14+n/60*(.6+.8*r())|0;j>0;j--){let s=Math.min(n,ta*r.exp()),a=Math.pow(r()+.03,-.45)*Math.exp(-s/n*1.5)*(r()<.5?-1:1);const w=pw(r,11e-6,75e-6,2.25)*k;for(let b=1+r.exp()*3|0;b>=0&&s<n;b--){put(W,s,w*(.75+.6*r()),a*(.35+.9*r()));s+=40*r.exp()*w/3e-5;a*=.9*(r()<.35?-1:1);}}});
/* a lump comes down: the slap of its face, the heavy push under it, the crown that flies apart, and a mouthful of air of every size, choked by its own foam */
const SPLAT=lib(90,r=>.05+.06*r(),(W,r)=>{const n=W.length-400;for(let j=0;j<7;j++)put(W,1+130*r()*r.exp(),2.2e-5+7e-5*r(),(.4+.6*r())*(r()<.5?-1:1));const w=(.00022+.00040*r())*S2;for(let i=0;i<w*12&&i<n;i++){const x=i/w;W[i]+=1.1*x*(2-x)*Math.exp(-x)*2.17;}
  for(let j=40+60*r()|0;j>0;j--){const s=300+n*.16*r.exp();if(s<n)put(W,s,1.3e-5+5e-5*r()*r(),.36*Math.pow(r()+.06,-.35)*Math.exp(-s/n*2)*(r()<.5?-1:1));}
  for(let j=10+14*r()|0;j>0;j--){const s=250+n*.22*r.exp(),b=pw(r,.0004,.0042,1.7);if(s<n)tick(W,s,b,.16*Math.pow(b/.002,.4)*Math.pow(r()+.1,-.3)*(r()<.5?-1:1),.55);}});
/* a small wave under the curve of the tyre: it shuts on a little air. Soft, wide, no note */
const CLAP=lib(70,r=>.030+.030*r(),(W,r)=>{const n=W.length-400;for(let j=5+5*r()|0;j>0;j--){const w=(.00016+.00055*r()*r())*S2,s=n*.10*r.exp(),a=r.w();for(let i=s|0;i<n;i++){const x=(i-s)/w;if(x>0&&x<12)W[i]+=a*x*(2-x)*Math.exp(-x)*2.2;}}
  for(let j=16+20*r()|0;j>0;j--){const s=n*.22*r.exp(),b=pw(r,.0004,.0022,1.9);if(s<n)tick(W,s,b,.22*Math.pow(r()+.15,-.3)*(r()<.5?-1:1),.6);}for(let j=12;j>0;j--){const s=n*.25*r.exp();if(s<n)put(W,s,2e-5+6e-5*r(),.16*r.w());}});
for(const g of RIPS){if(g.t>N.dur+.05)continue;const q=g.q;delete g.q;g.w=RIP[D()*RIP.length|0];g.r=2/q*(.85+.3*D());G.push(g);}
const ONE=lib(48,()=>.0012,(W,r)=>{put(W,1+r(),1.6e-5*Math.pow(6,r()),1);if(r()<.6)put(W,20+r()*60,2e-5+4e-5*r(),-.5*r());});ONE.sort((a,b)=>{const z=w=>{let s=0,e=0;for(let j=1;j<w.length;j++){s+=(w[j]-w[j-1])**2;e+=w[j]**2;}return s/e;};return z(b)-z(a);});   /* sharpest first */
const TIN=lib(60,()=>.022,(W,r)=>{const m=new K.Modes([[520+300*r(),.006,.7],[1150+600*r(),.004,.8],[2300+900*r(),.0025,.7],[4300+1500*r(),.0014,.5]],S2),n=10+r()*14|0;for(let j=0;j<W.length;j++)W[j]=m.tick(j<n?Math.sin(Math.PI*j/n):0);});
const loud=(r,u)=>Math.min(.42,S.fall.a*4.2*r*u*u*u/36);   /* the push of a landing grows with the radius and the cube of the speed */
/* one drop comes down at (x,z) at t: r its radius, u its speed. b: how readily it pulls a bubble under */
const plop=(t,x,y,z,r,u,q,b,g=1)=>{const a=loud(r,u)*g;if(t>N.dur+.2||a<2e-5)return;G.push({t,x,y,z,a,w:ONE[cl((r-.0002)/.0032*46+q()*6-3|0,0,47)],r:2*(.8+.4*q()),stem:'water'});
  if(q()<b){const tiny=r<.00058,rb=tiny?.000205+.00005*q():r*(.22+.55*q()*Math.sqrt(q()));G.push({t:t+.001+.012*q()*Math.min(1,r/.002),x,y,z,a:a*(tiny?1.1:.55+1.5*q()*q()),f:note(rb),d:still(rb),up:.01+.04*q(),rise:.00006,stem:'water'});}};
const last=[0,0,0,0];
for(let k=0;k<4;k++){const r=D.fork(80+k),L=WH[k];for(let i=0;i<nT;i++){const E=L[i];if(E.wS<.02||E.t>N.dur)continue;const am=E.wS*(E.fr?1:.45),many=S.fall.strings*am,few=S.fall.heavy*am,f=fresh(k,E.t);
    for(let q=r.pois((many+few)*(.6+.4*f));q>0;q--){const big=r()<few/(many+few);let u=r();
      /* most flies in the picture's jets */
      if(r()<.82&&E.dm>.004){const j=Math.floor((E.m+E.dm*u)*JT),st=H(j,k*8+302);if(r()>.10+1.1*st*st)continue;u=cl((((j+.15+.7*H(j,k*8+301))+(r()-.5)*.24)/JT-E.m)/E.dm,-1.5,2.5);}
      const m=E.m+E.dm*u,inn=r()<.14,ly=r()<.72?.46+.26*r():.27+.76*r(),e=Math.pow(r(),.8),n2=N1(m*.9+e*1.7,k*20+5)-.5,n3=N1(m*2.3+e*3.1,k*20+6)-.5,rad=big?Math.min(.0045,.0009*Math.pow(1-r()*.992,-.40)):Math.min(.0016,.00045*Math.pow(1-r()*.997,-.36));sheet(E,k,m,e,ly,n2,n3,u,inn);const j=big?.5:.35;
      const l=land(Q[3],.01,Q[4],Q[0]+(r()-.5)*j,Q[1]+(r()-.5)*j,Q[2]+(r()-.5)*j,drag(rad)*(big?.8:.7),E.wind);if(!l||l.t<.03)continue;const t=E.t+u*H1+l.t;if(t>N.dur+.2)continue;last[k]=Math.max(last[k],t);
      if(big)plop(t,l.x,E.lev,l.z,rad,l.u,r,.36);else G.push({t,x:l.x,y:E.lev,z:l.z,a:loud(rad*1.15,l.u)*.80*Math.pow(r()+.04,-.38),w:STR[r()*STR.length|0],r:2*(.72+.6*r()),stem:'water'});}
    /* some of it against the doors and sills */
    for(let q=r.pois(5*E.wS*E.v/B0.v*f);q>0;q--){const t=E.t+r()*H1+.02,o=N.spot([POS[k>>1]-.35-1.3*r(),.55+.6*r()*r(),E.side*.95])(t,[0,0,0]);G.push({t,x:o[0],y:o[1],z:o[2],a:.05*E.v/B0.v*Math.pow(r()+.05,-.4),w:TIN[r()*TIN.length|0],r:2*(.7+.6*r()),stem:'water'});}}}
/* the lumps, and what they throw up again: small drops that go up a hand and come down with a clear plink a little later. This is the patter that thins out behind the truck */
{const r=D.fork(100);for(const [E,k,m,u,z] of LUMPS){const rad=pw(r,.0045,.013,2.4),n=()=>r()-.5;sheet(E,k,m,Math.pow(r(),.7),r()<.72?.46+.26*r():.27+.76*r(),n(),n(),u,r()<.1);const l=land(Q[3],.01,Q[4],Q[0]*(.85+.3*r()),Q[1]*(.8+.3*r()),Q[2]*(.85+.3*r()),drag(rad)*.6,E.wind);if(!l||l.t<.05)continue;const t=E.t+u*H1+l.t,x=l.x,q=l.z,v=l.u,h=rad/.008*Math.pow(v/6,1.6);if(t>N.dur)continue;
    G.push({t,x,y:E.lev+.01,z:q,a:S.clump.a*h*(.6+.8*r()),w:SPLAT[r()*SPLAT.length|0],r:2*Math.pow(.008/rad,.5)*(.85+.3*r()),stem:'water'});
    for(let j=r.pois(15*h);j>0;j--){const vy=.8+2.3*r()*Math.sqrt(r.exp()),ph=r()*TAU,o=.15+.9*r();const l2=land(x,.02,q,Math.cos(ph)*o,vy,Math.sin(ph)*o,.5,E.wind*.5);if(l2)plop(t+.01+l2.t,l2.x,E.lev,l2.z,.0006+.0013*r()*r(),Math.max(l2.u,2.6),r,.75,.5);}}}
/* =========================================================== THE WAKE =========================================================== */
for(let k=0;k<4;k++){const r=D.fork(90+k);for(let i=0;i<nT;i++){const E=WH[k][i];if(E.wet<.3||E.v<.8||E.t<-.9||E.t>N.dur)continue;const vv=E.v/B0.v,s=vv*E.deep;
    for(let q=r.pois(S.wake.fizz*s);q>0;q--){const o=(r()+r()-1)*.55+E.side*.25,g=r();G.push({t:E.t+g*H1+.08+S.wake.life*.75*r.exp(),x:E.x+E.dx*g+E.rx*o,y:E.lev,z:E.z+E.dz*g+E.rz*o,a:S.wake.fizzA*Math.pow(r()+.03,-.4)*Math.sqrt(vv),w:FIZ[r()*FIZ.length|0],r:2*(.7+.65*r()),stem:'water'});}
    for(let q=r.pois(S.wake.ring*s);q>0;q--){const rb=size(r,.0008,.0060,2.1),o=(r()-.5)*.6;G.push({t:E.t+.05+.30*r.exp(),x:E.x+E.rx*o,y:E.lev,z:E.z+E.rz*o,a:S.wake.ringA*Math.pow(rb/.003,.45)*Math.pow(r()+.04,-.4)*Math.sqrt(vv),f:note(rb),d:still(rb),up:.01+.05*r(),stem:'water'});}}}
/* =========================================================== SMALL WATER =========================================================== */
const bub=(t,x,z,rb,a,up)=>G.push({t,x,y:0,z,a,f:note(rb),d:still(rb)*1.15,up,stem:'water'});
/* a hollow that fills: the same bubble again and again, a little higher each time */
const glug=(r,t,x,z,rb,a)=>{let s=t,b=rb;for(let j=2+r()*5|0;j>0;j--){bub(s,x+.03*r.w(),z+.03*r.w(),b*(1+.05*r.w()),a*(.6+.6*r()),.02+.06*r());s+=.014+.045*r()*r.exp();b*=.95-.05*r();a*=.86;}};
/* a small wave against something: it runs up in a wash of hundreds of tiny bubbles, none of them heard by itself, claps softly once or twice under the curve of the rubber, runs back in trickles */
const lap=(r,t,x,z,q,wide=.25,heap=0)=>{const long=(.30+.45*r())*(.7+.3*Math.min(1.5,q)),n=(60+190*Math.min(q,1.6))*(.7+.6*r())|0,a=S.lap.a*Math.pow(q,.8);
  for(let j=0;j<n;j++){const g=(r()+r()+r())/3*(.6+.8*r()),h=Math.sin(Math.PI*cl(g,.03,.97)),b=size(r,.00026,.0019,1.7);G.push({t:t+long*g,x:x+wide*r.w(),y:0,z:z+wide*r.w(),a:a*h*Math.pow(b/.001,.6)*Math.pow(r()+.35,-.4),f:note(b),d:still(b)*.8,up:.01+.05*r(),stem:'water'});}
  for(let j=(20+60*Math.min(q,1.6))*(.7+.6*r());j>0;j--){const g=(r()+r())/2;G.push({t:t+long*g,x:x+wide*r.w(),y:.01,z:z+wide*r.w(),a:a*.8*Math.sin(Math.PI*g)*Math.pow(r()+.2,-.4),w:FIZ[r()*FIZ.length|0],r:.8+.9*r(),stem:'water'});}
  for(let j=heap<0?0:1+r.pois(.4+.9*Math.min(q,1.5));j>0;j--)G.push({t:t+long*(.25+.45*r()),x:x+wide*.6*r.w(),y:.02,z:z+wide*.6*r.w(),a:a*3.9*(.35+.9*r()),w:CLAP[r()*CLAP.length|0],r:2*(.65+.7*r()),stem:'water'});
  for(let j=r.pois(3+7*q);j>0;j--)G.push({t:t+long*(.55+.9*r()*r.exp()),x:x+wide*r.w(),y:.01,z:z+wide*r.w(),a:a*.9*Math.pow(r()+.12,-.35),w:STR[r()*STR.length|0],r:.6+.6*r(),stem:'water'});
  /* a whole heap of water going by has weight: larger bubbles choked in froth, and slow soft pushes */
  if(heap>0){for(let j=90*heap*(.7+.6*r());j>0;j--){const g=(r()+r()+r())/3,b=size(r,.0010,.0065,1.7);G.push({t:t+long*g,x:x+wide*r.w(),y:0,z:z+wide*r.w(),a:a*1.3*Math.pow(b/.002,.6)*Math.pow(r()+.2,-.4),f:note(b),d:still(b)*foam(b)*.8,up:.01+.05*r(),stem:'water'});}
    for(let j=6+8*r()|0;j>0;j--)G.push({t:t+long*r(),x:x+wide*r.w(),y:.02,z:z+wide*r.w(),a:a*3*heap*(.3+r()),w:SLO[r()*SLO.length|0],r:2*(.55+.9*r()),stem:'water'});}
  if(r()<.10)glug(r,t+long*(.6+.6*r()),x+wide*r.w(),z+wide*r.w(),.0010+.0009*r(),a*.8);};
/* thin water under a slow wheel: every lug that lifts pulls a film up until it snaps, and lets the water run back under */
{const r=D.fork(110);for(let k=0;k<4;k++){let turn=0,next=.05,wetT=0;for(let i=0;i<nT;i++){const E=WH[k][i],t=E.t;if(t<-.5||t>N.dur)continue;const d=E.sp*H1,wd=E.wd,slow=1-ss(4,7.5,Math.max(E.v,E.sp));turn+=d;if(wd>.004)wetT=1;else wetT*=Math.exp(-d/3.2);if(turn<next)continue;next=turn+S.lug.tyre/S.lug.n*(.40+.25*r());if(d<2e-4)continue;const vv=Math.max(.25,Math.min(5,E.sp)),o=()=>(r()-.5)*.3,bx=E.x-E.hx*.17,bz=E.z-E.hz*.17;
      if(wd>.004&&slow>.02){const q=Math.min(1,wd/.03)*slow*Math.pow(vv,.7);for(let j=r.pois(14*q+1);j>0;j--)bub(t+.05*r.exp(),bx+o(),bz+o(),size(r,.0006,.0045,1.9),S.creep.a*q*Math.pow(r()+.05,-.4)*.8,.01+.07*r());for(let j=r.pois(5*q);j>0;j--)G.push({t:t+.04*r(),x:bx+o(),y:.02,z:bz+o(),a:S.creep.a*.8*q*(.4+r()),w:STR[r()*STR.length|0],r:.8+1.1*r(),stem:'water'});if(r()<.14*q)glug(r,t+.02*r(),bx+o(),bz+o(),.0013+.0018*r(),S.creep.a*q);}
      else if(wetT>.05&&E.v>.3&&E.on)for(let j=r.pois(5*wetT);j>0;j--)G.push({t:t+.012*r(),x:bx+o(),y:.03+.1*r()*r(),z:bz+o(),a:.012*wetT*Math.sqrt(vv)*Math.pow(r()+.05,-.4)*.7,w:r()<.5?STR[r()*STR.length|0]:FIZ[r()*FIZ.length|0],r:2*(.7+.7*r()),stem:'water'});}}}
/* when it stops: what it pushed before it runs on, out and back */
{const r=D.fork(120);let was=0;for(let i=1;i<nT;i++){const E=WH[0][i];was=Math.max(was*.996,E.v);if(!(E.v<.9&&WH[0][i-1].v>=.9&&was>2.5&&E.wet>.5))continue;const t0=E.t;marks.push({t:t0,what:'the bow wave runs on'});
    /* first the slosh: the heap of water rolls through under the truck and past the tyres */
    for(let k=0;k<4;k++)for(let j=0;j<6;j++){const W=WH[k][i];lap(r,t0-.15+.16*k*r()+j*.17*(.6+.8*r()),W.x+W.hx*.4+W.rx*.3*r.w(),W.z+W.hz*.4+W.rz*.3*r.w(),(k<2?2.6:2.0)*Math.pow(.72,j)*(.7+.6*r()),.45,1.15*Math.pow(.60,j));}
    /* then the waves that come back, each to its own tyre, at no even pace */
    let t=t0+.55;for(let j=0;j<S.lap.n;j++){t+=(.10+.21*r.exp())*(1+j*.012);if(t>N.dur)break;const k=r()*4|0,W=WH[k][Math.min(nT,i+40)],q=1.5*Math.exp(-(t-t0)/S.lap.fade/1.25)*(.30+1.1*r()*r())+(.24+.75*r()*r())*Math.exp(-(t-t0)/9),ph=r()*TAU;lap(r,t,W.x+Math.cos(ph)*.45,W.z+Math.sin(ph)*.45,q);if(j<3)marks.push({t,what:'a wave laps back'});}
    break;}}
/* the ripples of the wake come out to the sides, at the pace of waves in this depth */
{const r=D.fork(130);for(let i=0;i<nT;i+=6){const E=WH[(i/6&1)][i];if(E.wet<.5||E.v<3||r()<.35)continue;const o=(1.6+2.4*r())*(r()<.35?1.6:1),t=E.t+o/S.lap.speed*(.85+.3*r());if(t<N.dur)lap(r,t,E.x+E.rx*E.side*o,E.z+E.rz*E.side*o,.14+.34*r()*r(),.5,-1);}}
/* ---------- running off the truck: the picture's own strings (drips in src/throw.js), each drop heard where it comes down ---------- */
{const LIP=[];for(let q=0;q<64;q++){const c=q&1?-1:1,x=H(q,601),z=H(q,602);LIP.push((q<40?[-1.95+3.9*x,.615,c*(.90+.05*z)]:q<54?[-2.17,.60,c*.85*z]:[2.02,.63,c*.8*z]));}const SP=LIP.map(l=>N.spot(l)),o=[0,0,0],r=D.fork(140);
  for(let i=0;i<nT;i++){const E=WH[0][i],w=E.wsd;if(!(w>.03)||E.t<0||E.t>N.dur)continue;const wet=Math.max(...WH.map(q=>q[i].wet))>.3;if(!wet)continue;const part=E.v>2?.07:.60;for(let q=r.pois(46*Math.min(1,w*1.1)*part);q>0;q--){const l=r()*64|0;if(H(l*7+Math.floor(i/14+H(l,603)),604)>.25+.75*w)continue;const n=2+(r()*13*w|0),v0=.05+.5*r(),r1=.0010+.0018*r()*r(),t0=E.t+r()*H1;SP[l](t0,o);const x=o[0],y=o[1]-E.lev,z=o[2];
      for(let j=0;j<n;j++){const rad=r1*(j?.35+.5*r():1.2),l2=land(x,y,z,E.vx*.97+.17*r.w(),-v0,E.vz*.97+.17*r.w(),drag(rad)*.5,E.wind*.3);if(!l2)continue;const t=t0+j*(.004+.010*r())+l2.t,a=loud(rad,l2.u)*S.run.a;if(a<1e-5)continue;G.push({t,x:l2.x,y:E.lev,z:l2.z,a,w:ONE[cl(rad/.0032*46+r()*6|0,0,47)],r:2*(.8+.4*r()),stem:'water'});
        if(r()<.42){const rb=rad*(.30+.65*r());G.push({t:t+.002+.010*r(),x:l2.x,y:E.lev,z:l2.z,a:a*(.8+1.6*r()*r()),f:note(rb),d:still(rb),up:.01+.05*r(),stem:'water'});}}}}}
G.sort((a,b)=>a.t-b.t);marks.sort((a,b)=>a.t-b.t);
if(opt.log)opt.log({grains:G.length,hits:HITS,last});
return {sources:src,grains:G,marks};};
