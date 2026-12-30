/* =====================================================================================
   THE SMALL THINGS (stem 'details'): the air, the shore, the truck's body on its springs, the brakes, and what is left when the engine is off.
   Nothing here is a noise with a curve over it. Each sound is the sum of the events that make it, and each event is worked out:
     AIR       Air that runs over salt ridges, a roof rack, a damper's holes rolls up into eddies. An eddy of size d carried along at U gives one short breath at .2 U/d turns a second, as strong as U
               cubed. eddies() lets go of them one by one, a few hundred thousand of them. U itself comes from gusts inside gusts (a cascade from 5 seconds down to 50 ms, the slow ones by far the strongest: the wind
               breathes, it does not flicker) laid over the picture's own wind; a gust is heard on one side first and wanders over. Wires and straps on the roof sigh in the same gusts, some hundred turns a second.
     LAPPING   Small waves of several lengths run over the shallow (at the speed of water that deep). Where one stands high enough at a stone of salt or a tyre it topples, and shuts in air: bubbles, each
               ringing at 3.26 / radius, dying as bubbles do. Then the water runs back through the grains. Waves come in sets: the film begins in a lull, and the first lap falls when it has had time to be quiet.
     BODY      Loose things (shackles, cases, tools, the links in their bushes) are a mass in a gap. The gap is shaken by the truck's own acceleration out of the notes; whenever the mass meets an end
               it strikes, with the speed it has, and steel rings. Weight holds it down: it speaks only on the bumps. Each corner of the truck is built of its own arm, spring, seat and worn bolt, and each
               shackle has its own notes. Bushes creak: rubber sticks, is dragged on by the spring's travel, and lets go every third of a millimetre or so.
     BRAKES    Pads grate over a wet disc that is not quite true (once a turn), and at the very end grab and let go: a mass on a spring against dry friction, stuck or sliding, worked out step by step: the groan,
               88 jerks a second at most, slower as the disc slows, and single ones at the last.
     AFTER     The hot exhaust shrinks. Each joint of it gathers pull as it cools, holds, and slips: a tick, with a thin pipe's own pitches (ring modes of a tube). A joint keeps its voice and its beat, and the beat slows
               down; a large slip may wake a neighbour. Water that falls on it boils away in thousands of tiny bursts. Water runs off the body from fixed places, each with its own slowing beat. Most drops go in with a dull
               small tap; a clear note comes only when a bubble is shut in (Phillips, Agarwal, Jordan 2018), and which drops can do that is worked out from their size and speed.
   All moments come from the notes. Levels are in P: dB one metre away.
   ===================================================================================== */
'use strict';
const P={
  seed:4107,
  wind:{gusts:2777,base:1.45,gain:1.15,sig:.17,small:.045,level:34,buffet:34,side:1.5},  /* metres a second = base + gain * the picture's wind (0..1); how uneven the large gusts are, and the small ones; dB at the lens in a middling wind */
  rack:{level:41,at:[-.2,1.95,.3],wires:[.0008,.0013,.0022,.0034,.0055]},     /* thin things on the roof, metres across: a tie wire, a strap's edge, the antenna, a rope, a tube */
  rush:{level:66,at:[.6,1.3,0]},                                              /* air round the body at 12 m/s */
  lap:{level:3.4,places:5,near:1.7,far:4.4,depth:.03,thr:.8,wash:2.2,first:[.66,.9]},        /* places on the shore round the lens, metres from it; wash: seconds in which the truck's own waves calm down; first: when the film's first lap comes */
  damper:{level:58,at:.3},                                                    /* dB at that many m/s of the spring */
  knock:{gap:.0011,free:5.5,level:93,steel:.8},                               /* links in their bushes: slack in metres; how hard they must be shaken to let go, m/s2; dB of a plain blow; how much steel against rubber */
  creak:{step:.00034,level:1},                                                /* a bush lets go every so many metres */
  brake:{rub:69,groan:83,r:.15,hz:[88,103],grip:.00085},                                 /* r: where the pads sit on the disc; grip: how far friction stretches the pads' spring, metres */
  tick:{n:24,lo:68,hi:81,cool:[1.8,4.5]},                                     /* how many (about), smallest and largest in dB, seconds in which the joints cool */
  sizzle:{n:6,level:46,cool:2.6},
  drip:{level:58}
};
/* where things are on the truck: ahead, up, to the right */
const SPOTS={shackleF:[[2.42,.62,.42],[2.42,.62,-.42]],shackleR:[[-2.36,.6,.45],[-2.36,.6,-.45]],cases:[[-.55,1.98,.3],[.25,1.98,-.25]],tools:[-1.7,1.0,.2],spade:[-.2,1.95,.62],cabin:[.1,1.35,-.4],
  silencer:[-1.2,.6,.5],
  /* joints of the exhaust: place, bore radius, wall (metres), how much of it shrinks, muffled by what is round it (0 open .. 1) */
  joints:[[[-2.25,.66,.55],.045,.0015,1.2,0],[[-1.95,.72,.55],.038,.0015,1,.1],[[-1.62,.62,.52],.038,.0015,1.1,.1],[[-1.35,.6,.5],.1,.0012,1.3,0],[[-1.05,.6,.5],.1,.0012,1,.05],[[-.78,.6,.48],.038,.0015,1.1,.15],[[-.2,.58,.42],.035,.0015,.8,.25],
    [[.45,.6,.4],.035,.0015,.8,.35],[[1.0,.72,.42],.028,.002,1.1,.5],[[1.2,.82,.42],.024,.002,1.2,.5],[[1.42,.84,.42],.024,.002,1,.5],[[1.2,.82,-.42],.024,.002,.9,.65],[[1.0,.72,-.42],.028,.002,.8,.65]],
  /* where water runs off: place, first beat (s), how fast it slows, size of the drop it lets go (mm: a broad edge 5, a bolt 3.5, a thin one 2.7), how loud (dB), what it falls on */
  drips:[[[-2.38,.52,.78],.34,1.30,4.9,1],[[-2.4,.5,.1],.52,1.36,3.6,0],[[-2.36,.53,-.6],.41,1.33,5.2,1],[[-2.0,.44,.97],.27,1.31,3.1,-2],[[-1.75,.55,.93],.62,1.27,4.6,0],[[-1.05,.47,1.0],.45,1.32,2.7,-1],[[-.3,.46,1.02],.58,1.35,5.0,1],
    [[.55,.46,1.02],.39,1.34,3.9,-1],[[1.0,.55,.97],.48,1.31,2.9,-2],[[-1.45,.62,.1],.7,1.25,4.2,-3,.36],[[-.6,.45,.55],.7,1.28,4.4,0],[[-1.1,.47,-1.0],.54,1.33,3.3,-2],[[2.3,.62,.6],.6,1.3,3.8,-3,.47],[[.9,.4,-.1],.64,1.29,5.1,0]]};
/* what a thing rings with when it is struck: three places to hit it, [Hz, seconds to 1/e, how loud] */
const RING={
  /* a forged bow with its pin loose in it: each note is a close pair, for it is not quite even */
  shackle:[[[1890,.034,.8],[1921,.026,.5],[3260,.038,1],[3318,.029,.6],[4930,.022,.8],[7420,.012,.5],[10900,.006,.25],[640,.009,.18]],[[2210,.030,.7],[2258,.022,.5],[3740,.035,1],[3795,.03,.7],[6100,.017,.7],[9300,.009,.4],[410,.011,.16]],[[1420,.026,.4],[2870,.040,.9],[2921,.031,.7],[5480,.021,.9],[8350,.010,.5],[12100,.005,.25],[890,.008,.15]]],
  /* a tin case: its lid, and the latch on it */
  box:[[[132,.03,.5],[246,.02,.6],[415,.016,.7],[930,.012,.6],[1610,.009,.4],[2350,.014,.4],[3910,.010,.3]],[[164,.024,.45],[305,.017,.7],[618,.015,.7],[1480,.011,.5],[2740,.013,.4],[3620,.009,.25]],[[98,.03,.3],[221,.02,.6],[522,.016,.8],[1130,.012,.6],[2080,.010,.4],[4900,.007,.25]]],
  /* spanners on each other, in a bag */
  tools:[[[905,.018,.5],[2130,.026,1],[2168,.021,.6],[3350,.022,.8],[5210,.014,.5],[188,.02,.25]],[[1240,.02,.6],[2680,.028,1],[4120,.018,.7],[240,.018,.2],[6800,.009,.35]],[[620,.018,.4],[1690,.024,.9],[2960,.024,.9],[2991,.02,.5],[5900,.011,.4],[150,.02,.2]]],
  plate:[[[395,.045,.5],[1010,.034,.9],[1830,.028,1],[3120,.020,.7],[5650,.010,.4]],[[610,.036,.7],[1370,.032,.9],[2490,.024,.9],[4310,.014,.5],[240,.04,.2]],[[520,.04,.4],[1660,.030,1],[2870,.021,.8],[6900,.007,.3],[820,.03,.6]]],
  creak:[[[270,.007,1],[455,.006,.9],[810,.005,.7],[1260,.0035,.6],[2150,.002,.4]],[[330,.006,.8],[590,.006,1],[1010,.004,.7],[1720,.0025,.5],[3200,.0012,.25]],[[215,.008,.7],[510,.005,.8],[930,.004,.8],[1480,.003,.5],[2650,.0015,.3]]],
  disc:[[[940,.0022,.7],[1730,.0015,1],[2650,.0011,.9],[4180,.0007,.8],[6350,.0005,.8]],[[1180,.0018,.6],[2140,.0013,.9],[3310,.0009,1],[5200,.0006,.8],[8900,.0003,.8]],[[620,.0028,.4],[1490,.0016,.7],[2960,.001,.9],[7300,.0004,.9],[11500,.00025,.7]]]};
module.exports=(K,N,opt={})=>{
const {SR,TAU,PRE,clamp,lerp,ss,dB,spl,dice,Modes,bq,rms,peak}=K,Q=Object.assign({},P,opt),D=dice(Q.seed),len=N.len,ev=N.events,sources=[],grains=[],marks={},pk=d=>2e-5*Math.pow(10,d/20),mark=(k,t,what)=>(marks[k]||(marks[k]=[])).push({t:+t.toFixed(4),what}),G=g=>{g.stem='details';grains.push(g);},
  src=(name,buf,path,o={})=>sources.push(Object.assign({name,stem:'details',buf,path},o)),only=opt.parts?new Set(opt.parts):null,on=k=>!only||only.has(k),end=N.t(len-1);
/* ---------- slow numbers: a thousand a second ---------- */
const CR=1000,nc=Math.ceil(len/SR*CR)+3,slow=f=>{const a=new Float32Array(nc);for(let i=0;i<nc;i++)a[i]=f(i/CR-PRE);return a;},rd=(A,i)=>{const x=i*CR/SR,j=x|0,f=x-j;return j>=nc-1?A[nc-1]:A[j]+(A[j+1]-A[j])*f;},rt=(A,t)=>rd(A,clamp((t+PRE)*SR,0,len-1));
/* gusts within gusts, 5 seconds down to 50 ms: sd of the logarithm at each size. The large ones (over .6 s: what one hears as breathing) come from seed a and pass by later (late s); the small ones are the place's own, and weak: near the ground the air's quick unrest is small against its slow one */
const wob=(seed,T)=>{const h=j=>{const r=dice(Math.imul(seed,7919)^Math.imul(j+5000,104729));r();return r.g();};let j0=-1e9,v=[0,0,0,0];return t=>{const x=t/T+100,j=Math.floor(x),f=x-j;if(j!==j0){v=[h(j-1),h(j),h(j+1),h(j+2)];j0=j;}const [a,b,c,d]=v,c1=.5*(c-a),c2=a-2.5*b+2*c-.5*d,c3=.5*(d-a)+1.5*(b-c);return ((c3*f+c2)*f+c1)*f+b;};};
const cascade=(a,own,late,sig,small=sig*.72)=>{const w=[4.7,2.5,1.35,.72,.37,.19,.097,.049].map((T,k)=>{const big=T>.6,g=big?sig:small;return [wob((big?a:own)*31+k,T),big?late:0,g];}),v=w.reduce((s,q)=>s+q[2]*q[2],0);return slow(t=>{let s=0;for(const [f,l,g] of w)s+=g*f(t-l);return Math.exp(s-1.5*v);});};
/* ---------- the eddies ----------
   U: metres a second (slow number), sizes [[d m, strength], ...]. Each eddy: about two turns of its own, soft at both ends. ov: how many are there at once in each size */
const WT=(()=>{const L=[];for(const [n,p] of [[1.6,0],[2.1,1.1],[2.6,2.2],[2.1,3.7]]){const a=new Float32Array(1026);let s=0;for(let i=0;i<=1024;i++){const x=i/1024,w=Math.sin(Math.PI*x)**2;a[i]=w*Math.sin(TAU*n*(x-.5)+p);s+=a[i];}for(let i=0;i<=1024;i++)a[i]-=s/1025*2*Math.sin(Math.PI*i/1024)**2;L.push([n,a]);}return L;})();
const eddies=(b,U,sizes,{pow=3,u0=2,ov=2.6,St=.2,lo=18,hi=17000,amp=null,min=.05},r)=>{for(const [d,s] of sizes){let t=r()*400;while(t<len-4){const u=rd(U,t);if(u<min){t+=240;continue;}const f=St*u/d*(.8+.45*r());if(f<lo){t+=480;continue;}const [n,W]=WT[(r()*4)|0],L=n*SR/f;t+=r.exp()*L*.42/ov;if(f>hi)continue;
    const A=s*Math.pow(u/u0,pow)*Math.exp(.45*r.g())*(r()<.5?-1:1)*(amp?rd(amp,t):1),i0=Math.ceil(t),i1=Math.min(len-1,Math.floor(t+L)),k=1024/L;if(!(Math.abs(A)>1e-9))continue;for(let i=i0;i<=i1;i++){const x=(i-t)*k,j=x|0;b[i]+=A*(W[j]+(W[j+1]-W[j])*(x-j));}}}return b;};
const level=(b,t0,t1,want)=>{const g=spl(want)/Math.max(1e-12,rms(b,N.i(t0),N.i(t1)));for(let i=0;i<b.length;i++)b[i]*=g;return b;};
const ladder=(a,b,n,f)=>Array.from({length:n},(_,i)=>{const d=a*Math.pow(b/a,i/(n-1));return [d,f(d)];});
/* ---------- the notes, made fit ---------- */
const V=slow((T=>t=>Math.max(0,N.of(T,t)))(N.track('speed',{med:.02,sig:.02}))),WI=slow((T=>t=>N.of(T,t))(N.track('wind'))),RPM=N.track('rpm',{med:.03,sig:.012});
/* =====================================================================================
   1  THE AIR
   ===================================================================================== */
const Uw=t=>Q.wind.base+Q.wind.gain*rt(WI,t);
if(on('wind')){const w=Q.wind,ref=w.base+w.gain*.45;
  /* three pieces of ground: to the left, to the right, ahead. Each has ridges from a third of a millimetre to a hand; the lens' own edge; and the soft push of the air on the capsules */
  const place=[[-1,.35,-.25,0],[1,.45,-.25,1.3],[-.15,1.9,-.3,.6]].map(([sx,f,up,late],q)=>{const c=cascade(w.gusts,40+q,late,w.sig,w.small),U=slow(t=>Uw(t)*c[Math.min(nc-1,Math.round((t+PRE)*CR))]),b=N.buf(),r=D.fork(10+q),hump=[.00062,.00125,.0009][q];
    /* strength by size: loudest where the ridges are thickest on the ground (a thumb), and never quite nothing in the smallest. On each side one size of edge stands closest (hump), so the breath has a colour that climbs and sinks with the gust */
    eddies(b,U,ladder(.00003,.0035,18,d=>{const f=.2*2/d;return Math.pow(1+(f/520)**2,-.36)*Math.pow(1+(150/f)**2,-.5)*Math.pow(1+(f/9000)**2,-.2)*(1+1.7*Math.exp(-.5*(Math.log(d/hump)/.24)**2));}),{ov:1.9,u0:2},r);level(b,0,end,w.level-(q===2?4:0));
    if(q<2){const l=N.buf();eddies(l,U,ladder(.009,.05,7,d=>Math.pow(d/.03,.55)),{pow:2.4,ov:1.3,St:.5,lo:19,hi:220},r.fork(3));level(l,0,end,w.buffet);for(let i=0;i<len;i++)b[i]+=l[i];}
    return {b,sx,f,up};});
  /* it goes with the lens; each shot has its own copy, so that nothing jumps at the cut */
  for(const c of N.cams)for(const [q,s] of place.entries()){const b=N.buf(),a=c===N.cams[0]?-9:c.a,z=c===N.cams[N.cams.length-1]?99:c.b,i0=Math.max(0,N.i(a)-1500),i1=Math.min(len,N.i(z)+1500);for(let i=i0;i<i1;i++)b[i]=s.b[i]*Math.min(1,(a<-5?1:(i-i0)/600),(z>90?1:(i1-i)/600));
    const e=[0,0,0],f=[0,0,0],d=w.side;src('wind '+c.id+' '+'LRF'[q],b,(t,o)=>{const x=clamp(t,c.a,c.b);c.eye(x,e);c.fwd(x,f);const l=Math.hypot(f[0],f[2])||1,fx=f[0]/l,fz=f[2]/l;o[0]=e[0]+d*(-fz*s.sx+fx*s.f);o[1]=e[1]+s.up;o[2]=e[2]+d*(fx*s.sx+fz*s.f);return o;},{ground:0});}
}
if(on('rack')){/* the roof rack, a strap, the antenna: the air leaves them left, right, left, right. Not in step along their length: three cells each, and each loses its place all the time: a sigh, no whistle */
  const b=N.buf(),r=D.fork(30);let m=0;const much=[1.5,1.7,1.5,.7,.6];for(const [wi,d] of Q.rack.wires.entries())for(let c=0;c<3;c++){const ca=cascade(Q.wind.gusts,60+m,1.1+c*.13,Q.wind.sig*.85,.05),U=slow(t=>1.35*Uw(t)*rt(ca,t)+.9*rt(V,t));m++;let ph=r(),w=0,a=0;const kw=K.pole(.006),ka=K.pole(.04);let an=0;
    for(let i=0;i<len;i++){if(i%24===0)an=Math.exp(.6*r.g());const u=rd(U,i);w+=kw*(r.w()-w);a+=ka*(an-a);const f=.2*u/d;ph+=f*(1+9*w)/SR;const uu=Math.min(u,5.5);/* (cube of the wind, and the same for thick and thin: a thin one pushes less but quicker) */b[i]+=Math.pow(uu/2.6,3)*a*Math.sin(TAU*ph)*much[wi];}}
  level(b,0,3,Q.rack.level-1.5);src('roof rack in the air',b,N.spot(Q.rack.at));}
if(on('rush')){const c=cascade(77,78,0,.05),U=slow(t=>rt(V,t)*rt(c,t)),b=N.buf();eddies(b,U,ladder(.0004,.03,14,d=>{const f=.2*12/d;return Math.pow(1+(f/420)**2,-.42)*Math.pow(1+(110/f)**2,-.6);}),{ov:1.8,u0:12,lo:30,min:1},D.fork(33));
  let a=0,t9=0;for(let i=0;i<nc;i++)if(V[i]>a){a=V[i];t9=i/CR-PRE;}if(a>3)level(b,t9-.3,t9+.3,Q.rush.level+60*Math.log10(a/12));src('air round the body',b,N.spot(Q.rush.at),{size:1.2});}
/* =====================================================================================
   2  THE SHORE
   ===================================================================================== */
/* a bubble of r millimetres: its pitch, how fast it dies (van den Doel 2005), climbing as it nears the top */
const bubble=(t,x,y,z,r,a,o={})=>{const m=r/1000,dec=.13/m+.0072*Math.pow(m,-1.5);G({t,x,y,z,f:Math.min(17000,3.26/m),d:(o.long||1)/dec,a:a,up:o.up||0,rise:o.rise||.00006});};
const lapAt=(r,t,q,s,kind,far)=>{const [x,y,z]=q,dir=q[3]||0,cx=Math.cos(dir),cz=Math.sin(dir),L=(.25+.7*r())*(kind==='tyre'?.45:1),run=(.75+1.3*r())*(r()<.5?-1:1),T=L/Math.abs(run)+.12,g=Q.lap.level*Math.pow(s,1.25)*(far||1);
  const n=Math.round((22+105*s)*(.6+.8*r())),lean=.25+.35*r();
  /* it leans over somewhere, the fold runs along it, and is gone: few at first, most a little before the middle, then thinning. Water this small shuts in bubbles of half a millimetre to four */
  for(let i=0;i<n;i++){const a=r(),b=r(),u=Math.max(a,b)*lean+Math.min(a,b)*(1-lean),w=(u-.5)*L*Math.sign(run),rad=.42*Math.pow(1-r()*.975,-.6);G0(r,t-.04+u*T,x+cx*w+.12*r.w(),y,z+cz*w+.12*r.w(),rad,g*pk(37+5.5*Math.log2(rad))*Math.exp(.6*r.g()));}
  /* the hollow under the fold: one to three fat ones, a soft 'glop'. They climb a little, not an octave: they are gone before they are up */
  const k=1+r.pois(.7*s);for(let i=0;i<k;i++){const rad=kind==='tyre'?4.5+7*r():3.2+4.5*r();bubble(t+T*(.15+.6*r()),x+cx*(r()-.5)*L,y,z+cz*(r()-.5)*L,rad,g*pk((kind==='tyre'?37:40)+7*r()),{up:.015+.09*r()*r(),long:.8,rise:.0007+.001*r()});}
  /* and back it runs, through the grains: tiny drops and grains, fewer and fewer */
  if(kind!=='tyre'||r()<.6){const m=Math.round((8+30*s)*(.5+r()));for(let i=0;i<m;i++){const w=(r()-.5)*L,e=r.exp()*.3;if(e>1.6)continue;const rad=.26+.55*r()*r();bubble(t+T*.6+.05+e,x+cx*w,y,z+cz*w,rad,g*pk(25+11*r())*Math.exp(-e*1.1),{up:.08*r()});}}};
const G0=(r,t,x,y,z,rad,a)=>bubble(t,x,y,z,rad,a,{up:r()<.1?.12*r():.02*r(),long:1});
if(on('lap')){const L=Q.lap,r=D.fork(50),c0=Math.sqrt(9.81*L.depth),lapN=[];
  /* the waves: seven lengths, directions within a fan, and the wind's hand on them */
  const W=[];for(let j=0;j<7;j++){const T=.62*Math.pow(3.9,(j+r()*.8)/7),a=2.1+1.1*r.w();W.push({w:TAU/T,kx:TAU/T/c0*Math.cos(a),kz:TAU/T/c0*Math.sin(a),p:r()*TAU,a:.55+.5*r(),g:wob(900+j,2.6)});}
  let late=0;const eta=(x,z,t0)=>{const t=t0+late;let s=0;for(const q of W)s+=q.a*(1+.5*q.g(t))*Math.cos(q.kx*x+q.kz*z-q.w*t+q.p);return s/2.1;};
  const still=t=>rt(V,t)<.06,o=[0,0,0],high=(q,a,b,am,f,step=.01)=>{let e1=-9,e2=-9;for(let t=a;t<b;t+=step){const e=eta(q[0],q[2],t);if(e1>e2&&e1>=e){const s=(e1-L.thr*(q[4]||1))*1.15*am(t);if(s>.06)f(t,s);}e2=e1;e1=e;}},lap=(q,kind,a,b,am,far)=>high(q,a,b,am,(t,s)=>{lapAt(r,t-.01+.02*r.w(),q,Math.min(1,s),kind,far);lapN.push(+(t-.01).toFixed(2));if(s>.3)mark('lap',t,kind);});
  for(const c of N.cams){const a=c===N.cams[0]?c.a-.4:c.a;/* does the truck stand still in this shot, and when */let t0=null,t1=null;for(let t=a;t<c.b;t+=.02)if(still(t)){if(t0===null)t0=t;t1=t;}else if(t0!==null)break;if(t0===null||t1-t0<1)continue;
    const before=t0<=a+.05,am=before?()=>1.6:t=>.38+.55*Math.exp(-(t-t0)/L.wash)*ss(0,.8,t-t0);
    const all=[];if(before){/* salt standing out of the water round the lens */const e=[0,0,0],f=[0,0,0];c.eye(a,e);c.fwd(Math.max(a,0),f);const h=Math.atan2(f[2],f[0]);for(let k=0;k<L.places;k++){const w=h+(k/(L.places-1)-.5)*3.3+.12*r.w(),d=L.near+(L.far-L.near)*r();all.push([[e[0]+d*Math.cos(w),.01,e[2]+d*Math.sin(w),w+1.57+.5*r.w(),.9+.45*r()],'shore',t0,Math.min(c.b,(ev.away??99)+.5)]);}}
    for(let k=0;k<4;k++){N.foot(k)((t0+t1)/2,o);if(N.at('w'+k+'_wdE',(t0+t1)/2)<.008)continue;for(const s of [-1,1])all.push([[o[0]+.16*s,.012,o[2]+.3*s,1.8,1.15+.3*r()],'tyre',t0,before?Math.min(t1,c.b):t1]);}
    if(before){/* waves come in sets. The film begins in the lull before one: of the next minutes of this water, that moment is looked for at which nothing falls until first[0], the first good lap comes before first[1],
         and until the starter there are few, well apart */
      let best=-1e9,pick=0;for(late=0;late<70;late+=.1){const H=[];for(const [q] of all)high(q,t0,3.1,am,(t,s)=>H.push([t,s]),.02);H.sort((a,b)=>a[0]-b[0]);const f=H.find(q=>q[1]>.12);if(!f||f[0]<L.first[0]||f[0]>L.first[1]||H.some(q=>q[0]<L.first[0]-.03))continue;let gap=0;for(let i=1;i<H.length;i++)gap+=Math.min(.7,H[i][0]-H[i-1][0]);
        const sc=gap-.8*Math.abs(H.length-5)-1.5*Math.abs(f[1]-.55)-1.2*Math.abs(H.reduce((s,q)=>s+Math.min(1,q[1]),0)-3)-(H[H.length-1][0]<2?1:0);if(sc>best){best=sc;pick=late;}}
      late=pick;}
    for(const [q,kind,a,b] of all)lap(q,kind,a,b,am,before?2.5:1);if(opt.talk)console.log('laps from',late.toFixed(2),lapN.slice().sort((a,b)=>a-b).join(' '));late=0;
    /* foam that goes on popping by itself, here and there */
    const e=[0,0,0];let t=t0;while(t<t1){t+=r.exp()/(before?9:9);c.eye(clamp(t,c.a,c.b),e);const w=r()*TAU,d=1+3*Math.sqrt(r());bubble(t,e[0]+d*Math.cos(w),.005,e[2]+d*Math.sin(w),.24+.5*r()**2,pk(24+11*r()),{up:.1*r()});}}}
/* =====================================================================================
   3  THE BODY ON ITS SPRINGS
   ===================================================================================== */
/* how a spot of the truck is shaken, along the truck's own axes (ahead, up, right), 240 a second */
const v3=['vx','vy','vz','wx','wy','wz'].map(k=>N.track(k,{med:.021,sig:.010})),M9=[0,1,2,3,4,5,6,7,8].map(k=>N.track('m'+k,{sig:.012})),cg=N.E.cg;
const shaken=(q,ax)=>{const n=N.n,f=q[0]-cg[0],u=q[1]-cg[1],r=q[2],v=[0,1,2].map(()=>new Float32Array(n));for(let i=0;i<n;i++){const a=M9[0][i]*f+M9[1][i]*u+M9[2][i]*r,b=M9[3][i]*f+M9[4][i]*u+M9[5][i]*r,c=M9[6][i]*f+M9[7][i]*u+M9[8][i]*r,[X,Y,Z]=[v3[3][i],v3[4][i],v3[5][i]];v[0][i]=v3[0][i]+Y*c-Z*b;v[1][i]=v3[1][i]+Z*a-X*c;v[2][i]=v3[2][i]+X*b-Y*a;}
  const o=new Float32Array(n);for(let i=1;i<n-1;i++){let s=0;for(let k=0;k<3;k++)s+=(v[k][i+1]-v[k][i-1])*N.hz/2*M9[k*3+ax][i];o[i]=s;}return N.up(o);};
/* the finer shaking that comes through tyres and springs: every ridge of the crust is met by the front wheel and, a wheelbase later, by the rear one, on that side */
const rough=(()=>{const S=new Float64Array(nc);for(let i=1;i<nc;i++)S[i]=S[i-1]+V[i]/CR;const o=[0,1].map(()=>N.buf());let j=0;const at=s=>{let a=0,b=nc-1;while(b-a>1){const m=a+b>>1;S[m]<s?a=m:b=m;}return (a+(s-S[a])/Math.max(1e-9,S[b]-S[a]))/CR-PRE;};
  for(let sd=0;sd<2;sd++){const r=D.fork(70+sd);let s=.3;while(s<S[nc-1]-.05){const h=Math.exp(.75*r.g());for(let ax=0;ax<2;ax++){const sx=s+(ax?0:-N.E.wb);if(sx<.02||sx>S[nc-1]-.05)continue;const t=at(sx),v=rt(V,t),k=ax*2+sd;if(v<.3||t>end-.1)continue;const dry=1-.8*ss(.005,.04,Math.max(0,N.at('w'+k+'_wdE',t))),A=2.1*h*dry*Math.pow(v/11,1.4)*(ax?1:.7),n=Math.round(clamp(.11/v,.004,.05)*SR),i0=N.i(t),X=o[ax];for(let i=0;i<n*2&&i0+i<len;i++)X[i0+i]+=A*Math.sin(Math.PI*i/n)*(i<n?1:.45);}s+=.14+.36*r.exp();}}
  /* and what the notes know: how hard each wheel is thrown up or dropped (the change of its spring's speed). A part of it goes through the damper into the frame: so a shackle speaks on the very ridge that crunches */
  for(let k=0;k<4;k++){const X=N.track('w'+k+'_xd',{med:.03,sig:.008}),a=new Float32Array(N.n);for(let i=1;i<N.n-1;i++)a[i]=(X[i+1]-X[i-1])*N.hz/2;const A=N.up(a),q=o[k>>1];for(let i=0;i<len;i++)q[i]+=.2*A[i];}
  return o;})();
/* the engine on its mounts: it rocks when it catches, when it is cut off, at every pull (7 a second, dying), and trembles with its turning */
const rock=(()=>{const o=N.buf(),R=N.up(RPM),w=TAU*7.2,z=.13;let x=0,v=0,ph=0;for(let i=1;i<len;i++){const dr=(R[i]-R[i-1])*SR;v+=(-w*w*x-2*z*w*v+dr)/SR;x+=v/SR;ph+=R[i]/60/SR;const run=ss(300,560,R[i]);o[i]=.0011*(-w*w*x-2*z*w*v+dr)+run*(.55*Math.sin(TAU*ph*.5)+.5*Math.sin(TAU*ph+1)+.35*Math.sin(TAU*ph*4+2))*(.6+R[i]/3000);}return o;})();
/* a loose thing: mass kg in a gap (metres), held to one end by b (m/s2). Every strike goes into three places of it */
const strike=(F,i,J,ms,r)=>{const n=Math.max(2,Math.round(ms*.001*SR)),k=Math.PI/2/n;let w=[r(),r(),r()];const s=Math.hypot(...w)+1e-9;for(let q=0;q<3;q++){const a=J*w[q]/s*k;for(let j=0;j<n&&i+j<len;j++)F[q][i+j]+=a*Math.sin(Math.PI*(j+.5)/n);}};
const forces=()=>[0,1,2].map(()=>N.buf());
const ring=(F,bank,o=N.buf(),g=1)=>{for(let q=0;q<3;q++){const m=new Modes(bank[q]),X=F[q];let quiet=0;for(let i=0;i<len;i++){if(X[i]!==0)quiet=0;else if(++quiet>SR*.6)continue;o[i]+=g*m.tick(X[i]);}}return o;};
const loose=(A,{g,b,e=.42,m=1,ms=.25,min=.004,seed})=>{const r=D.fork(seed),F=forces(),hit=[];let x=0,v=0,rest=true;for(let i=0;i<len;i++){const a=-A(i)-b;if(rest){if(a<=0)continue;rest=false;}v+=a/SR;x+=v/SR;if(x<=0||x>=g){const lo=x<=0,s=Math.abs(v);x=lo?0:g;if(lo?v<0:v>0){if(s>min){strike(F,i,m*s*(1+e)*(.8+.4*r()),ms*(.8+.5*r()),r);hit.push([i/SR-PRE,s]);v=-v*e*(.75+.5*r());}else{v=0;if(lo&&a<=0)rest=true;}}}}return {F,hit};};
const both=(...p)=>{const n=p.length/2;return i=>{let s=0;for(let k=0;k<n;k++)s+=p[2*k][i]*p[2*k+1];return s;};};
/* (b: the weight and the rubbing that hold a thing down, m/s2: it speaks only when it is shaken harder than that. Last: dB at one metre of a blow at a quarter of a metre a second) */
const LOOSE=[
  ['shackle front right',SPOTS.shackleF[0],0,'shackle',{g:.006,b:4.1,e:.34,ms:.09,m:1,min:.03},.45,.5,.35,91],['shackle front left',SPOTS.shackleF[1],0,'shackle',{g:.007,b:4.4,e:.31,ms:.1,m:1,min:.03},.4,.45,.35,90],
  ['shackle rear right',SPOTS.shackleR[0],0,'shackle',{g:.0065,b:3.7,e:.35,ms:.09,m:1,min:.03},.1,.8,.28,92],['shackle rear left',SPOTS.shackleR[1],2,'shackle',{g:.0055,b:3.9,e:.33,ms:.1,m:1,min:.03},.1,.8,.25,90],
  ['case on the rack',SPOTS.cases[0],1,'box',{g:.003,b:4.9,e:.24,ms:.42,m:1,min:.03},.3,.7,.3,84],['second case',SPOTS.cases[1],0,'box',{g:.004,b:4.3,e:.22,ms:.55,m:1,min:.03},.5,.4,.3,83],
  ['tools in the back',SPOTS.tools,1,'tools',{g:.006,b:5.6,e:.3,ms:.14,m:1,min:.03},.1,.9,.2,88],['spade on the rack',SPOTS.spade,2,'plate',{g:.0025,b:4.7,e:.33,ms:.16,m:1,min:.03},.3,.6,.35,84]];
if(on('rattle'))LOOSE.forEach(([name,at,ax,bank,o,kf,kr,ke,top],n)=>{const {F,hit}=loose(both(shaken(at,ax),1,rough[0],kf,rough[1],kr,rock,ke),Object.assign({seed:80+n},o)),own=(r=>{const z=.88+.24*r();return RING[bank].map(m=>m.map(([f,d,a])=>[f*z*(1+.05*r.w()),d*(.8+.4*r()),a*(.6+.8*r())]));})(D.fork(90+n)),b=ring(F,own);
  /* level: a strike at a quarter of a metre a second has the peak told */
  const m=RING[bank].reduce((s,q)=>s+q.reduce((z,k)=>z+k[2]*Math.min(1,.55/(k[0]*o.ms*.001*1.6)),0),0)/3,k=pk(top)/(o.m*.25*1.4*m*.6);for(let i=0;i<len;i++)b[i]*=k;src(name,b,N.spot(at));if(opt.talk)console.log(name,'strikes',hit.length,'peak',K.toSpl(peak(b)).toFixed(1),hit.slice(0,8).map(h=>h[0].toFixed(2)+':'+h[1].toFixed(2)).join(' '));});
/* the links in their bushes, wheel by wheel: thrown from one side of the slack to the other when the wheel is pushed up or drops, or when drive turns to drag */
const XD=[0,1,2,3].map(k=>N.track('w'+k+'_xd',{med:.03,sig:.010})),hub=k=>(t,o)=>{N.foot(k)(t,o);o[1]+=.5;return o;};
/* what a corner is built of. The arm is a tube: it bends in halves, thirds, quarters (pitch: 1.57 * 5100 * turning radius / length squared, times n squared), and its rubber ends quieten the low ones; no two arms are quite alike.
   The spring's coils run a wave up and down (62 to 80 times a second, and all its multiples): a faint boing. The seat is a plate under rubber. And where the rubber is worn through, the sleeve meets the bolt: small hard steel */
const corner=k=>{const r=D.fork(130+k),rear=k>1,mix=(list)=>[0,1,2].map(()=>list.map(([f,d,a])=>[f,d,a*Math.abs(Math.sin(1+r()*9))*(.7+.6*r())])),L=(rear?1.06:.84)*(1+.05*r.w()),f1=1.57*5100*(rear?.0135:.0118)/L/L;
  const arm=[1,2,3,4,5].map(n=>[f1*n*n*(1+.02*r.w()),1/(Math.PI*f1*n*n*(.13/n+.018)),[.75,1,.8,.5,.3][n-1]]),fs=(rear?63:78)*(1+.04*r.w()),coil=[1,2,3,4,5,6,7,9,11].map(n=>[fs*n*Math.sqrt(1+.012*n*n),.085/Math.sqrt(n)*(.8+.4*r()),.17/Math.pow(n,.35)]);
  const p=.9+.2*r(),seat=[[142*p,.013,1],[236*p*(1+.05*r.w()),.012,.8],[515*p*(1+.06*r.w()),.012,.75],[870*p*(1+.06*r.w()),.010,.6],[1390*p,.007,.45]];
  const c=.85+.3*r(),bolt=[[980*c,.009,.7],[1540*c*(1+.05*r.w()),.008,1],[2310*c*(1+.05*r.w()),.0065,.9],[3480*c*(1+.05*r.w()),.0045,.6],[5150*c,.003,.35]];
  return {seat:mix(seat.concat(coil)),arm:mix(arm.concat([[118*p,.014,.6]])),bolt:mix(bolt)};};
if(on('knock'))for(let k=0;k<4;k++){const r=D.fork(100+k),kn=Q.knock,n=N.n,X=XD[k],Fx=N.track('w'+k+'_Fx',{med:.05,sig:.014}),CO=corner(k),Fs=forces(),Fa=forces(),Fb=forces();
  /* two of them at each wheel: the strut's seat, thrown by the spring; the long arm, which the drive leans on one side (it swings over when drive turns to drag) */
  for(const [up,dr,free,gap,F] of [[1,0,kn.free,kn.gap,Fs],[.35,.0016,kn.free*1.1,kn.gap*1.5,Fa]]){const a=new Float32Array(n);for(let i=1;i<n-1;i++)a[i]=(X[i+1]-X[i-1])*N.hz/2*up+dr*Fx[i];const A=N.up(a);
    /* (stuck to its side by friction until shaken harder than free; then it flies over the slack) */
    let side=-1,x=0,v=0,fly=false,last=-1e9;for(let i=0;i<len;i++){const f=A[i]*side;if(!fly){if(f>-free||i-last<.03*SR)continue;fly=true;x=0;v=0;}v+=Math.abs(A[i])/SR;x+=v/SR;if(x>=gap){const s=v*clamp(Math.abs(A[i])/10,.4,2);
      /* the rubber takes the blow, a third of a thousandth of a second to a whole one; when it is squeezed flat, the sleeve strikes the bolt, and chatters once or twice */
      strike(F,i,s,.32+.5*r()/Math.max(.6,s*8),r);const hard=kn.steel*Math.min(1.6,s*8)*(.6+.8*r());let j=i+Math.round((.0004+.0012*r())*SR),h=hard;for(let q=0;q<3&&h>.12;q++){strike(Fb,j,s*h,.09+.08*r(),r);j+=Math.round((.002+.006*r())*SR);h*=.2+.45*r();}
      /* the far bush of the same arm */strike(F,i+Math.round((.004+.009*r())*SR),s*.4*r(),.25,r);if(Math.abs(A[i])>7)mark('knock',i/SR-PRE,'wheel '+k);side=-side;fly=false;last=i;if(opt.talk>1)console.log('  knock',k,up,(i/SR-PRE).toFixed(3),A[i].toFixed(1),s.toFixed(2));}}}
  const b=ring(Fs,CO.seat);ring(Fa,CO.arm,b);ring(Fb,CO.bolt,b,.9);const g=pk(kn.level)/.15;for(let i=0;i<len;i++)b[i]*=g;src('links wheel '+k,b,hub(k));if(opt.talk)console.log('links',k,'peak',K.toSpl(peak(b)).toFixed(1));}
/* oil through the dampers' holes */
if(on('damper'))for(let a=0;a<2;a++){const U=slow(t=>{let s=0;for(const k of [2*a,2*a+1])s=Math.max(s,Math.abs(N.of(XD[k],t)));return s*36;}),b=N.buf();eddies(b,U,ladder(.00025,.0035,10,d=>Math.pow(d/.001,.25)),{pow:2,u0:Q.damper.at*36,ov:.9,lo:300,hi:13000,min:1.2},D.fork(110+a));const g=spl(Q.damper.level)/.9;for(let i=0;i<len;i++)b[i]*=g;src('dampers '+(a?'rear':'front'),b,a?N.spot([-1.3,.75,0]):N.spot([1.5,.75,0]),{size:.8});}
/* bushes: they are dragged by the travel of the spring, hold, and let go. Fast, they slide without a sound; and only some parts of the travel are dry */
const creak=(F,vel,r,step,patch,g)=>{let run=r()*step,x=0,th=step,mem=0;for(let i=0;i<len;i++){const v=vel(i),s=Math.abs(v)/SR;x+=v/SR;run+=s;if(run>th){run=0;mem=.75*mem+.25*r.g();th=step*Math.max(.25,1+.9*mem+.28*r.g());const q=Math.exp(-((v/.085)**2))*ss(.0006,.012,Math.abs(v))*ss(-.35,1.1,patch(x*160));if(q>.02)strike(F,i,g*th/step*q*Math.exp(.35*r.g()),.12+.2*r(),r);}}};
if(on('creak'))for(let a=0;a<2;a++){const F=forces();for(const k of [2*a,2*a+1]){const w=N.up(N.track('w'+k+'_xd',{med:.03,sig:.022}));creak(F,i=>w[i],D.fork(120+k),Q.creak.step*(1+.23*k),wob(1200+k,1),1);}
  const b=ring(F,RING.creak);const g=Q.creak.level*pk(a?66:64);for(let i=0;i<len;i++)b[i]*=g/1.1;src('bushes creak '+(a?'rear':'front'),b,a?N.spot([-1.4,.7,.35]):N.spot([1.45,.75,.35]));if(opt.talk)console.log('creak',a,K.toSpl(peak(b)).toFixed(1));}
/* =====================================================================================
   4  THE BRAKES
   ===================================================================================== */
if(on('brake'))for(let a=0;a<2;a++){const B=Q.brake,r=D.fork(140+a),F=forces(),mo=N.buf();for(const k of [2*a,2*a+1]){const w=N.up(N.track('w'+k+'_w',{med:.04,sig:.016})),tb=N.up(N.track(i=>Math.abs(N.raw('w'+k+'_Tb',i)),{med:.04,sig:.016}));let top=1;for(let i=0;i<len;i++)top=Math.max(top,tb[i]);
    /* the face of the disc: 40 places, some rougher, some rusted, and not quite true */
    const face=new Float32Array(41);for(let i=0;i<40;i++)face[i]=Math.exp(.55*r.g()+.5*Math.sin(TAU*i/40+k));face[40]=face[0];let an=r(),t=0;
    /* the pads grate: single grains and ridges catch, one after the other */
    let next=0;for(let i=0;i<len;i++){const v=Math.abs(w[i])*B.r;an+=w[i]/TAU/SR;if(i<next)continue;const n=tb[i]/top;if(v<.02||n<.02){next=i+48;continue;}const p=(an-Math.floor(an))*40,j=p|0,f=face[j]+(face[j+1]-face[j])*(p-j),lam=5200*Math.min(1,.12+v/1.6)*f;next=i+Math.max(1,Math.round(r.exp()*SR/lam));strike(F,i,Math.pow(v,.65)*Math.sqrt(n)*f*Math.exp(.55*r.g())*(r()<.5?-1:1),.025+.05*r(),r);}
    /* and grab: the pad and its carrier on their spring. The disc drags them along (stuck) until the spring pulls harder than dry friction can hold; they fly back, friction drops while they slide, and they are caught again.
       The slower the disc, the longer each pull lasts: so the groan sinks and breaks up into single jerks at the end */
    const loud=[.95,.33,.28,.8][k];/* (no two brakes groan alike: one in front leads, one behind answers) */
    const w0=TAU*B.hz[a]*(1+.035*(k&1?1:-1)),A=B.grip*w0*w0,h=1/SR,z=1+.06*r.w();let x=0,xv=0,stuck=true,hold=1.75,fl=0,g=0,live=0;const kg=1-Math.exp(-TAU*7/SR);
    /* (each jerk of the friction kicks the carrier, the steering knuckle, the dirt shield and the disc: these are what one hears) */
    const M=new Modes([[B.hz[a]*1.02,.016,.3],[186*z,.010,.5],[268*z,.009,.8],[437*z,.008,1],[655*z,.007,.95],[930*z,.006,.8],[1340*z,.005,.6],[1960*z,.004,.42],[2870*z,.003,.25]]);
    for(let i=0;i<len;i++){const vd=Math.abs(w[i])*B.r,n=tb[i]/top;let fr=0;g+=kg*(r.w()-g);if(n<.03||vd>.9||vd<.0006){if(live<=0){x=xv=0;continue;}live--;xv+=(-w0*w0*x-.3*w0*xv)*h;x+=xv*h;stuck=true;}
      else{live=SR>>2;const N1=A*n*Math.max(.3,1+8*g)*ss(.9,.55,vd);if(stuck){xv=vd;fr=w0*w0*x+.04*w0*xv;if(fr>hold*N1){stuck=false;fr=hold*N1;}}
        if(!stuck){const rel=vd-xv;fr=N1*(1+.75*Math.exp(-Math.max(0,rel)/.02));xv+=(fr-w0*w0*x-.04*w0*xv)*h;if(rel<=0&&xv>vd){stuck=true;hold=1.75*Math.exp(.09*r.g());xv=vd;}}x+=xv*h;}
      mo[i]+=loud*M.tick(fr-fl);fl=fr;}}
  const b=bq('hp',420,.6).run(ring(F,RING.disc)),p=a?N.spot([-1.445,.47,0]):N.spot([1.445,.47,0]);const z=rms(b,N.i(ev.stop-2.3),N.i(ev.stop-1));if(z>0)for(let i=0;i<len;i++)b[i]*=spl(B.rub-a*3)/z;let bst=0;for(let i=0;i+4800<len;i+=2400)bst=Math.max(bst,rms(mo,i,i+4800));if(bst>0)for(let i=0;i<len;i++)mo[i]*=spl(B.groan-a*2)/bst;
  src('pads on the disc '+(a?'rear':'front'),b,p,{size:.9});src('brake groan '+(a?'rear':'front'),mo,p,{size:.9});if(!a)mark('brake',ev.stop-.35,'groan');}
/* clicks in the cabin: the key, the parking brake. Heard through a door */
const cabin=(t,d,seed,f=1)=>{const r=dice(seed),w=wave(.05,96000,[[410*f,.006,.8],[880*f,.005,1],[1650*f,.004,.7],[2700*f,.0025,.35],[4300*f,.0015,.15],[190*f,.012,.5]].map(m=>[m[0]*(.93+.14*r()),m[1],m[2]*(.5+r())]),[[0,1],[.0021+.002*r(),.45*r()]],.00025);spotG(SPOTS.cabin,t,w,d);};
/* one strike at a fixed place, as a wave 96 kHz: modes, blows [[s, how hard]], width of a blow in s */
function wave(T,sr,modes,blows,width){const n=Math.ceil(T*sr),o=new Float32Array(n+2),m=new Modes(modes,sr),w=Math.max(1,Math.round(width*sr));for(let i=0;i<n;i++){let f=0;for(const [t,a] of blows){const j=i-Math.round(t*sr);if(j>=0&&j<w)f+=a*Math.sin(Math.PI*(j+.5)/w)/w;}o[i]=m.tick(f);}const z=Math.round(.15*n);for(let i=0;i<z;i++)o[n-1-i]*=i/z;const p=peak(o)||1;for(let i=0;i<n;i++)o[i]/=p;return o;}
const O3=[0,0,0];function spotG(at,t,w,d,dx=0){N.spot(at)(t,O3);G({t,x:O3[0]+dx,y:O3[1],z:O3[2]+dx,w,r:2,a:pk(d)});}
if(on('cabin')){const r=D.fork(160);if(ev.crank!==null)cabin(ev.crank-.02,58,161);if(ev.key!==null){cabin(ev.key,58,162,.9);cabin(ev.key+.11,49,163,1.2);}
  const H=N.track('hb');for(let i=1;i<N.n;i++){if(H[i]>.5&&H[i-1]<=.5){let t=N.trackT(i)+.03;if(t<0)continue;mark('brake',t,'parking brake');for(let q=0;q<6;q++){cabin(t,54+q*.8+2*r.w(),170+q,.82+.05*q);t+=.036+.009*q+.012*r();}}if(H[i]<.5&&H[i-1]>=.5){const t=N.trackT(i);cabin(t-.05,54,180,1.1);cabin(t,63,181,.55);}}}
/* =====================================================================================
   5  AFTER THE KEY
   ===================================================================================== */
const off=ev.off;
/* a thin pipe struck: it goes oval, three-cornered, four-cornered ... (n), each a pitch of its own: h/R2 * 5100/sqrt(12*.91)/2pi * n(n2-1)/sqrt(n2+1). It is never quite round, so each is a close pair. A slip is short and
   small: it wakes the high ones; the low ones hardly, and what is bolted, sooted and hung in rubber rings short. Each joint is worked out once and keeps its voice; only where and how hard it slips changes from tick to tick */
const tube=(R,h,r,muf)=>{const c=h/R/R*5100/Math.sqrt(12*.91)/TAU,m=[],eta=.013+.022*r()*r()+.012*muf,hi=4200+4200*r();for(let n=2;n<16;n++){const f=c*n*(n*n-1)/Math.sqrt(n*n+1)*(1+.03*r.w());if(f<700||f>19000)continue;const a=(.15+.85*r())*Math.pow(1+(2300/f)**2,-1.1)*Math.pow(1+(f/hi)**2,-1)*(muf?Math.pow(1+(f/3000)**2,-muf):1),d=Math.min(.02,1/(Math.PI*f*eta)+.0006),s=.004+.016*r();m.push([f*(1-s/2),d,a],[f*(1+s/2),d*(.7+.5*r()),a*(.3+.7*r())]);}
  /* the length of it, bending; and now and then a loose thin thing beside it that sings a little longer: a clamp, a heat shield */
  for(let i=0;i<3;i++)m.push([1900+5200*r(),.002+.005*r(),.55*r()*(1-.6*muf)]);if(r()<.45)m.push([2600+2600*r(),.012+.016*r(),.35+.4*r()]);return m;};
if(on('tick')&&off!==null){const T=Q.tick,r=D.fork(200),J=SPOTS.joints.map(([at,R,h,much,muf],i)=>{const q=D.fork(210+i);return {at,muf,much:much*(.25+1.5*q()*q()),s:.1+.8*q(),every:.7+.6*q(),th:1,from:.33+(i*5+2)%13*.075,tau:lerp(T.cool[0],T.cool[1],q()),m:tube(R,h,q,muf)};}),sum=J.reduce((s,j)=>s+j.much/j.every,0),hits=[];const dt=.001;
  /* the gas stops, the heat needs a moment to turn round: nothing for a third of a second, then the pull grows, fastest at first. A joint slips at nearly the same pull each time: so each has its own beat, that slows down */
  for(let t=off+.05;t<Math.min(end,off+30);t+=dt)J.forEach((j,i)=>{const x=t-off;j.s+=dt*T.n*1.5*j.much/sum*Math.exp(-x/j.tau)/j.tau*ss(.12,.8,x);if(j.kick&&t>=j.kick[0]){j.s+=j.kick[1];j.kick=null;}if(j.s<j.th*j.every||x<j.from)return;
    /* it slips. How far: mostly little, now and then a lot; how much pull is left decides when it comes again */
    const u=r(),size=Math.min(1,.11*Math.pow(1-u*.995,-.62)),a=T.lo+(T.hi-T.lo)*Math.min(1,Math.log(size/.11)/Math.log(9.1))-3*(1-Math.exp(-x/2));j.s-=j.th*j.every*(.8+.2*r());j.th=Math.exp(.16*r.g());
    /* a large one loads its neighbours: one of them may follow */if(size>.3)for(const n of [i-1,i+1])if(J[n]&&r()<.4)J[n].kick=[t+.03+.2*r()*r(),.35*J[n].every];
    const bl=[[0,1]];if(r()<.35)bl.push([.0015+.006*r(),.15+.4*r()]);if(size>.5&&r()<.5)bl.push([.01+.015*r(),.25*r()]);
    const w=wave(.07+.09*size,96000,j.m.map(([f,d,q])=>[f,d,q*Math.exp(.5*r.g())]),bl,.00003+.00006*(1-size)*r()+.0001*j.muf);spotG(j.at,t,w,a-4*j.muf);hits.push([t,a,i]);if(a>53)mark('tick',t,'tick');});
  if(opt.talk)console.log('ticks',hits.length,hits.map(h=>h[2]+'@'+(h[0]-off).toFixed(2)+':'+h[1].toFixed(0)).join(' '));}
/* water on hot steel: a drop spreads, boils from below, thousands of tiny bursts, and is gone */
const boil=(T,rate,env,r)=>{const sr=96000,n=Math.ceil(T*sr),o=new Float32Array(n+2);let t=0;while(t<n-40){const e=env(t/n);t+=r.exp()*sr/Math.max(60,rate*e);const i0=Math.round(t),w=2+Math.pow(r(),1.6)*9,a=Math.pow(1-r()*.997,-.45)*Math.pow(e,.35)*(r()<.5?-1:1),m=Math.ceil(w*3.2);if(i0-m<0||i0+m>=n)continue;for(let j=-m;j<=m;j++){const q=(j/w)**2;o[i0+j]+=a*(1-q)*Math.exp(-q/2);}}
  const p=rms(o)||1;for(let i=0;i<n;i++)o[i]/=p;return o;};   /* (its level is an rms, not a peak) */
if(on('sizzle')&&off!==null){const S=Q.sizzle,r=D.fork(300),at=SPOTS.silencer;let t=off+.28;const list=[];for(let i=0;i<S.n;i++){const x=t-off,hot=Math.exp(-x/S.cool),T=(.10+.55*r()*r())*(.45+.55*hot),p=[at[0]+.45*r.w(),at[1]+.08,at[2]+.08*r.w()];if(t<end-.1){
      /* it wets the steel, boils hardest at once, then in fits, as it shrinks and is thrown about; the last of it only spits */
      const fl=wob(3000+i,.075),f2=wob(3040+i,.021),w=boil(T,2600+5200*hot,u=>Math.min(1,u*T/.006)*Math.exp(-3.4*u)*(1-u)*Math.exp(1.0*fl(u*T)+.7*f2(u*T)),r);spotG(p,t+.002,w,S.level+4*r.w()-5*(1-hot));
      spotG(p,t,wave(.02,96000,[[700+300*r(),.004,1],[2300+900*r(),.003,.6],[5200,.0015,.4]],[[0,1]],.0003),S.level+3*r());list.push(t);mark('sizzle',t,'sizzle');}t+=(.3+.42*r.exp())*(1+.35*x);if(t>end-.3)break;}
  /* the wet silencer steams by itself for a while */
  const fl=wob(3100,.21),T=Math.min(3.2,end-off-.1);spotG(at,off+.02,boil(T,2600,u=>Math.exp(-u*T/.85+.8*fl(u*T))*Math.min(1,u*30),r.fork(9)),S.level-14);if(opt.talk)console.log('sizzles',list.map(v=>(v-off).toFixed(2)).join(' '));}
/* DRIPS. A drop hangs from an edge until it is too heavy, falls, goes into a hand of water. That itself is a dull small 'tp': a crater opens, its rim throws a crown of specks. A clear note comes only from air shut in under the crater,
   and that wants the right size at the right speed (Pumphrey and Elmore 1990: Weber number between 41 Fr^.18 and 48 Fr^.25). Drops as heavy as these fall too hard for it: one in five shuts in something, at random, of any size.
   But behind most of them comes a small one, torn out of the neck as it let go: that is often just right, and rings: high, clean, short. The bubble dies as bubbles do; nothing draws it out */
const crater=(r,Dm,v,wet)=>{const n=Math.round(.03*SR),o=new Float32Array(n+2),T=Dm/1000/v,w=T*(.3+.2*r())*SR,c=3*w+2;for(let i=0;i<n;i++){const q=(i-c)/w;if(q<5)o[i]+=.2*q*Math.exp(-q*q/2)*1.65;}
  const m=3+r.pois(4+2.2*Dm);for(let k=0;k<m;k++){const t0=c+SR*(.0002+.006*r()*r()+.004*r()*r()*r()),f=2200*Math.pow(5.5,r()),d=SR*(.35+1.1*r())/f*1.6,a=.5*Math.exp(.75*r.g())*Math.pow(2600/f,.35)*wet,ph=TAU*r();for(let i=Math.ceil(t0);i<n&&i<t0+d*7;i++){const x=i-t0;o[i]+=a*Math.exp(-x/d)*Math.min(1,x/2)*Math.sin(TAU*f*x/SR+ph);}}
  const p=peak(o)||1;for(let i=0;i<n;i++)o[i]/=p;return o;};
if(on('drip')&&ev.stop!==null){const r0=D.fork(400),o=[0,0,0];let n=0,clear=0,all=0;const list=[];const shuts=(d,v)=>{const We=1000*v*v*d/1000/.072,Fr=v*v/9.81/(d/1000);return We>41.3*Math.pow(Fr,.179)&&We<48.3*Math.pow(Fr,.247);};
  SPOTS.drips.forEach(([at,T0,slower,big,db,on_],k)=>{const r=r0.fork(k),path=N.spot(at);let T=T0*(1.05+.6*r()),t=ev.stop-.5+T*r();while(t<end-.05){path(t,o);const h=Math.max(.05,o[1]-(on_||0)),v=Math.sqrt(2*9.81*h),ti=t+v/9.81,x=o[0]+.012*r.w(),z=o[2]+.012*r.w(),d=big*(.9+.2*r()),y=on_?on_:.004,a=pk(Q.drip.level+db+20*Math.log10(d/4)+3.2*r.g()),w=ti-ev.stop;all++;
      if(on_){/* this one falls on the axle, or on the step: a flat wet tap on steel */G({t:ti,x,y,z,w:wave(.03,SR,RING.plate[k%3].map(([f,q,c])=>[f*(.98+.04*r()),q*.12,c*(.5+r())]),[[0,1],[.0008+.002*r(),.3*r()]],.0004+.0004*r()),r:1,a:a*.8});}
      else{const Rc=d*.95*Math.pow(v*v/9.81/(d/1000),.25)/1000,shut=1.5*Math.sqrt(Rc/9.81)*(.85+.3*r());G({t:ti,x,y,z,w:crater(r,d,v,.55+.9*r()),r:1,a:a*(.5+.4*r())});
        /* a bubble by chance, of any size; two out of three are half drowned in the crater's own splash */
        if(shuts(d,v)||r()<.2){const R=clamp(1.15*Math.exp(.5*r.g()),.45,3.2),good=r()<.4;bubble(ti+shut,x,.004,z,R,a*(good?.7+.4*r():.22+.25*r()),{long:.9+.2*r(),up:.004+.03*r()*r(),rise:.00015});if(good)clear++;if(w>1&&good)mark('drip',ti+shut,'drip');}
        /* the small one behind it: a third as wide or less, a little later, because the air holds it back and it left later */
        if(r()<.65){const e=d*(.2+.16*r()),ve=v*(1-.35/(1+2*e)),t2=ti+.010+.022*r(),b=a*Math.pow(e/1.3,1.4);if(shuts(e,ve)){const R=.38*e*(.85+.3*r());bubble(t2+.011*Math.sqrt(e),x+.004*r.w(),.004,z,R,b*(.55+.4*r()),{long:1.05,up:.01*r(),rise:.00008});clear++;if(w>1)mark('drip',t2,'drip');}else G({t:t2,x,y,z,w:crater(r,e,ve,.5),r:1,a:b*.25});}
        /* and the jet that shoots up out of the crater drops a slow one: a soft plip, sometimes */
        if(r()<.16)bubble(ti+shut+.09+.1*r(),x+.01,.004,z,.7+1.1*r(),a*(.15+.3*r()),{long:.9,up:.03*r()});}
      list.push(ti);n++;T*=1+(slower-1)*(.5+r());t+=T*Math.max(.35,1+.2*r.g());if(r()<.1)t+=T*.6;}});if(opt.talk)console.log('drips',n,'with a clear note',clear,'after 17 s',list.filter(t=>t>17).length);}
/* the last creak: the load has settled; a rubber mount under the cab, still warm, gives a little, holds, gives */
if(on('last')&&off!==null&&off+2.6<end){const r=D.fork(500);let t=off+2.35+.5*r(),gap=.085;const n=5+(r()*3|0);for(let i=0;i<n;i++){const u=i/n,w=wave(.05,96000,RING.creak[i%3].concat([[170,.012,.25]]).map(m=>[m[0]*(1.02+.05*u),m[1]*1.4,m[2]*(.6+.8*r())]),[[0,1],[.0009+.0015*r(),.4*r()]],.00012);spotG([-.4,.85,.45],t,w,41+8*Math.sin(Math.PI*Math.pow(u+.1,.8))+4*r.w());gap*=u<.5?.72:1.45;t+=gap*(.55+.9*r());}mark('creak',off+2.6,'last creak');}
for(const s of sources){const h=bq('hp',16,.7071);h.run(s.buf);}
return {sources,grains:grains.filter(g=>g.t<end),marks};};
module.exports.P=P;module.exports.SPOTS=SPOTS;