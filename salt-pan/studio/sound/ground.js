/* =====================================================================================
   THE GROUND: what four tyres do to it, and it to them. Nothing here is a bed of noise. Everything is counted out: this lug of this tyre comes down at this moment on this hand of salt.

   What happens, and how it is worked out
     the lugs     a mud tyre is not round: 19 pitches of uneven length, two rows of shoulder lugs and two of blocks in the middle, 76 lugs a turn. The angle the wheel has truly turned (notes) says when each one
                  comes down and when it is pulled out again. A wheel that spins brings them faster; a locked one brings none
     dry crust    a brittle plate of salt over damp sand. Under a lug it crumbles: a first crack, then a shower of after-cracks that thins out as 1/time (as in all brittle things, up to earthquakes). At speed that
                  runs together into a dry roar. How strong the salt is changes over the ground at every scale from a hand to a room
     whole plates stand out of the roar one by one, four to twelve a second. Each is worked out by itself (never the same twice) and has a place of its own under or beside the tyre: 4 to 15 mm thick, it breaks at its own
                  bending length on the soft sand. The crack leaps from crystal to crystal (the glass in it), the halves ring as free plates (thickness / length squared: 1 to 8 kHz), the air under a hollow
                  one goes "pock" through the slit (300 to 900 Hz), chips follow. How loud: a power law, many small, few great. A slow wheel gives the crack time to run, so its plates come away larger. Wet salt
                  still breaks, but dull and softer: towards the water the roar goes first and single cracks are left. A ridge between two plates (2 cm high, taken from the true height of the wheel) is a
                  hollow tent: it caves in at a blow, and the tyre thumps over it at the same moment
     crumbs       ground against each other under the lug (hundreds of small knocks each metre), and thrown: they fly, land, skip two or three times, or hit the wheel arch
     chips        pinched out from under the tyre's edge: glassy, they skip over the pan to the side, quicker and quicker; the lens riding beside the wheel goes right through them, so they pass left and right of it
     wet sand     no cracks. Sand gives way in small slides (each a few dozen to hundreds of grains rubbing), muffled by the water between them; and every lug leaves a hole that is sealed by the film: air has to
                  break in. That is worked out as it goes: a hollow with suction in it, a neck that tears open, flutters shut and opens again. Its note climbs as the neck widens: the squelch
     under water  dark, heard through the tyre and a hand of water. Every lug shoves the bed. A tyre that slips ploughs: the sand gives way wedge by wedge, one for every 1.5 cm it slips (the rule for ploughs in soil:
                  .365 of the depth and .75 cm more), so it growls, about 120 Hz on the brakes and falling with the slip; when the wheels lock it barks once more. When they stand, the last slides come singly
     the tyre     every lug's blow and every breaking plate pushes on the tyre: a skin of rubber (50 to 250 Hz, quickly dead) round a ring of air (152 and 161 Hz: 2.2 m once round, two notes because the load
                  squeezes the ring), and small stiff blocks (400 to 900 Hz)
   opt.ground changes any of the numbers in P (whole groups at a time); opt.look(o) is handed the parts of each wheel, for looking at them.
   Needs from the notes: w0_ to w3_ x y z fx fz Fz slipV vl w ang R crust moist wd bed.   Gives four sources (one for each wheel, at the ground under it) and grains.
   ===================================================================================== */
'use strict';
const P={seed:4021,
  tyre:{pitch:19,uneven:.16,patch:.24,entry:.045,rows:[[-.13,1,0],[-.045,.8,.31],[.045,.8,.77],[.13,1,.5]],          /* rows: metres to the right, how much lug, how far round (of a pitch) */
    skin:[[47,.024,.55],[68,.022,.9],[91,.020,1],[116,.017,.9],[139,.014,.8],[152,.026,.36],[161,.024,.31],[189,.012,.7],[238,.010,.6],[307,.016,.22],[402,.0065,.42],[585,.0045,.36],[840,.003,.3]]},
  dry:{main:2.3,after:3.2,omori:.0011,reach:.030,level:.20,down:-.24,many:2,wild:.75,most:3.5,grind:260,grindLevel:.105,thrown:20,air:6,arch:.26,land:.06},
  /* often: breaks a metre; least: the smallest, Pa at 1 m; law: how fast the loud ones get rarer; most: where it levels off; slow: louder under a slow wheel; kick: chips a metre */
  plate:{often:1.2,least:1.45,law:1.25,most:8.5,slow:3,stiff:6e9,heavy:1700,bed:5e7,hollow:.65,chips:5,kick:.42,kickLevel:.95},
  wet:{slides:38,level:.16,stuck:3.2,squelch:.6,release:3},
  deep:{slides:5,slip:1.5,level:.38,lp:900,leak:.27,most:2.4,shove:.5,wedge:.0155,wedgePush:1.25,wedgeGrit:.55},
  settle:{rate:46,level:.013},
  body:{radiate:.015,lug:.92,crack:.5,ridge:6.5,plough:.5},
  field:[[4.6,.30],[1.7,.34],[.62,.40],[.23,.42]]};       /* how the salt's strength varies: [metres, how much] */
module.exports=(K,N,opt)=>{const p=Object.assign({},P,opt&&opt.ground),{SR,TAU,clamp,lerp,ss,dice}=K,D=dice(p.seed),hz=N.hz,rows=N.n,grains=[],marks=[];
  /* ---------- small waves, made once at 96 kHz, each kind in many sizes and castings ---------- */
  const S2=96000,fin=(X,norm=true)=>{const Y=K.half(X),n=Y.length,f=Math.max(8,n>>2);let m=0;for(let i=0;i<f;i++)Y[n-1-i]*=.5-.5*Math.cos(Math.PI*i/f);for(let i=0;i<4;i++)Y[i]*=i/4;let s=0;for(const v of Y)s+=v;s/=n;for(let i=0;i<n;i++)Y[i]-=s*Math.sin(Math.PI*i/(n-1))*Math.PI/2;for(const v of Y)m=Math.max(m,Math.abs(v));if(norm&&m>0)for(let i=0;i<n;i++)Y[i]/=m;return Y;};
  /* a piece of salt breaking free. f1 its first note */
  const PL=[[1,1],[1.46,.75],[1.81,.65],[2.6,.6],[4.5,.4]];                      /* the notes of a free square plate, against its lowest, and how loud */
  const NC=18,F0=420,FR=Math.pow(13500/F0,1/(NC-1)),fOf=c=>F0*Math.pow(FR,c),crack=[];
  {const r=D.fork(1);for(let c=0;c<NC;c++){crack.push([]);for(let v=0;v<14;v++){const f=fOf(c)*(1+.12*r.w()),Q=(v%3===2?7+13*r():2.2+3.6*r()),tau=Q/(Math.PI*f),n=Math.ceil((tau*6+.0012)*S2),X=new Float32Array(n+96),
      M=new K.Modes(PL.map(([q,a],i)=>[f*q*(1+.05*r.w()),tau/Math.pow(q,1.2),i?a*r.w()*1.2:1]),S2),k=1+r.pois(1.6),hit=new Float32Array(n+96);
      for(let j=0;j<k;j++){const at=8+(j?r()*Math.min(.9/f,.0035)*S2:0),w=Math.max(1.6,Math.min(.11/f,.00016)*S2*(.5+r())),a=(j?r.w():1);for(let i=0;i<w*2;i++)hit[Math.floor(at)+i]+=a*Math.sin(Math.PI*i/(w*2))/w;}
      let y=0;for(let i=0;i<X.length;i++){const m=M.tick(hit[i]);X[i]=m+.22*(hit[i]-y);y=hit[i];}crack[c].push(fin(X));}}}
  /* a whole plate breaking, worked out anew for each one. h its thickness (m), wet 0..1, hol: how far it stood off the sand (0..1). It breaks where a plate on a soft bed breaks: at about its own bending length.
     The crack runs in one to four starts, each frees two pieces that ring as free plates; the air shut in under it goes "pock" through the slit, and a moment later the tyre has pushed it shut */
  const stiff=Math.sqrt(p.plate.stiff/(11.28*p.plate.heavy)),noteOf=(h,L)=>clamp(2.149*h/L/L*stiff,420,14000),bend=h=>Math.pow(4*p.plate.stiff*h*h*h/11.28/p.plate.bed,.25);
  const level=X=>{let m=1e-9;for(const v of X)m=Math.max(m,Math.abs(v));for(let i=0;i<X.length;i++)X[i]/=m;return X;};
  const plate=(r,h,wet,hol)=>{const lc=bend(h),n=Math.ceil((.017+.012*hol)*S2),X=new Float32Array(n+96),q=1+Math.min(3,r.pois(.9));let at=6;
    for(let j=0;j<q;j++){if(j)at+=(.0004+.0022*r.exp())*S2;if(at>n*.45)break;const a=(j?.3+.6*r():1)*(j&&r()<.5?-1:1),m=[],i0=Math.floor(at),hit=new Float32Array(X.length-i0);
      /* the crack does not run through in one go: it leaps from crystal to crystal (2 to 6 mm), every leap a blow of a few hundred-thousandths of a second. That is the glass in it. Water in the pores rounds it off */
      const leaps=6+r.pois(2.2*lc*2/.012);let y=0;for(let c=0;c<leaps;c++){const w=(9+26*r()+(c?0:14))*1e-6*S2*(1+3*wet),g=(c?r.w()*1.3*Math.exp(-2.2*c/leaps):1),k=Math.floor(y);for(let i=0;i<2*w;i++)if(k+i<hit.length)hit[k+i]+=g*Math.sin(Math.PI*(i+.5)/(2*w))/w;y+=lc*2/leaps/(500+700*r())*S2*(.3+2.2*r.exp());}
      for(let c=0;c<2;c++){const f=noteOf(h,lc*(.62+.75*r())),Q=(6+12*r()*r()+5*r())*(1-.62*wet);PL.forEach(([k,g],i)=>m.push([f*k*(1+.05*r.w()),Q/(Math.PI*f*Math.pow(k,1.2)),(c?.75:1)*g*Math.sqrt(k)*(i?r.w()*1.4:1)*(1-wet*Math.min(.8,.2*i))]));}
      for(let c=0;c<3;c++){const f=5200*Math.pow(2.6,r());m.push([f,(5+9*r())*(1-.6*wet)/(Math.PI*f),1.5*r.w()*(1-.8*wet)]);}                                 /* splinters along its edge */
      const M=new K.Modes(m,S2);for(let i=0;i<hit.length;i++)X[i0+i]+=a*(M.tick(hit[i])+.3*hit[i]);}
    K.bq('hp',750,.6,S2).run(X);level(X);
    if(hol>.05){const slit=.0012+.0022*r(),V=lc*lc*4*(.006+.02*hol*r()),f=clamp(343/TAU*Math.sqrt(2*lc*slit/(V*(h+.8*Math.sqrt(slit*lc)))),290,980),Q=3+3*r(),M=new K.Modes([[f,Q/(Math.PI*f),1],[f*(2.1+.5*r()),Q*.6/(Math.PI*f*2.2),.35]],S2),w=.32/f*S2,shut=(.0035+.006*r())*S2,Y=new Float32Array(X.length);
      for(let i=6;i<X.length;i++){const u=i-6,v=u-shut;Y[i]=M.tick((u<w?Math.sin(Math.PI*u/w)/w*2:0)-(v>0&&v<w*1.5?Math.sin(Math.PI*v/w/1.5)/w*.8:0));}K.bq('hp',170,.6,S2).run(Y);level(Y);for(let i=0;i<X.length;i++)X[i]+=(.12+.30*hol)*Y[i];}
    return fin(X);};
  /* a chip that has come off clean and lands on the crust: glassy and small, and the hollow plate under it answers like a drum skin */
  const chip=[];{const r=D.fork(6);for(let v=0;v<72;v++){const h=.0018+.004*r()*r(),f=noteOf(h,.010+.022*r()),Q=11+20*r(),fd=520+900*r(),n=Math.ceil(Math.max(.006,5*Q/(Math.PI*f))*S2),X=new Float32Array(n+96),M=new K.Modes([...PL.map(([k,a],i)=>[f*k*(1+.04*r.w()),Q/(Math.PI*f*Math.pow(k,1.2)),a*(i?r.w()*1.3:1)]),[fd,4/(Math.PI*fd),.16+.3*r()]],S2),q=1+r.pois(.8);
      let at=6;const hit=new Float32Array(n+96);for(let j=0;j<q;j++){const w=(30+60*r())*1e-6*S2;for(let i=0;i<w;i++)if(at+i<hit.length)hit[Math.floor(at)+i]+=(j?.6*r.w():1)*Math.sin(Math.PI*i/w)/w*2;at+=(.0002+.0014*r())*S2;}for(let i=0;i<X.length;i++)X[i]=M.tick(hit[i])+.15*hit[i];chip.push(fin(X));}}
  /* crumb on crumb: a knock of 40 to 150 millionths of a second and what little the two ring */
  const knock=[];{const r=D.fork(2);for(let v=0;v<90;v++){const f=1700*Math.pow(7.4,r()),n=Math.ceil(.0022*S2),X=new Float32Array(n),M=new K.Modes([[f,(1.2+2.5*r())/(Math.PI*f),1],[f*(1.7+r()),(1+2*r())/(Math.PI*f*2),.6*r.w()]],S2),w=(35+110*r())*1e-6*S2;for(let i=0;i<n;i++)X[i]=M.tick(i>4&&i<4+w?Math.sin(Math.PI*(i-4)/w):0);knock.push(fin(X));}}
  /* a small slide of sand: grains rubbing, many at first, then fewer. grit: how coarse; the water between them takes the top */
  const slide=(r,ms,n,f0,f1,lp)=>{const L=Math.ceil((ms*1.6+3)*S2/1000),X=new Float32Array(L),T=ms*S2/1000;for(let j=0;j<n;j++){const u=r(),at=T*(.08*r.exp()+u*u*u*1.25)+6,f=f0*Math.pow(f1/f0,r()),w=S2/f/2,a=Math.pow(1-r()*.985,-.55)*(r()<.5?-1:1),d=Math.exp(-1.7*at/T);const i0=Math.floor(at),m=Math.ceil(w*2);for(let i=0;i<m&&i0+i<L;i++){const x=i/m;X[i0+i]+=a*d*Math.sin(TAU*x)*Math.sin(Math.PI*x);}}
    K.bq('lp',lp,.6,S2).run(X);return fin(X);};
  const sand=[],grit=[];{const r=D.fork(3);for(let v=0;v<64;v++){const m=3+30*r()*r();sand.push(slide(r,m,Math.round(24+m*9*(.5+r())),700,6500,3800+2600*r()));}for(let v=0;v<64;v++){const m=4+38*r()*r();grit.push(slide(r,m,Math.round(6+m*2.2*(.5+r())),130,2600,2200));}}
  /* the squelch. A hollow (V) under suction, its neck (area a) tearing open through a film that flutters. U the air rushing in; what we hear is how fast U changes */
  const squelch=[];{const r=D.fork(4),rho=1.2,c2=343*343;for(let q=0;q<4;q++){squelch.push([]);for(let v=0;v<22;v++){const To=[.011,.026,.058,.11][q]*(.75+.5*r()),V0=[2.2e-5,3e-5,6e-5,2.4e-4][q]*(.6+.9*r()),am=[1.5e-4,1.7e-4,2.1e-4,4.5e-4][q]*(.5+r()),ps=900+1500*r(),n=Math.ceil((To*1.7+.012)*S2),X=new Float32Array(n);
      let P_=-ps,U=0,shut=0,gate=1,next=.0015*S2,open=0;for(let i=0;i<n;i++){const t=i/S2/To;if(i>next){if(shut){shut=0;next=i+(.0012+.005*r.exp()*Math.min(1,t+.25))*S2;}else{shut=t<1?1:0;next=i+(.0008+.0032*r.exp())*S2;}}
        gate+=((shut?.02:1)-gate)*(shut?.010:.022);open+=.004*(r.w()*3-open);const a=Math.max(2e-8,am*Math.pow(Math.min(t,1.4),1.6)*gate*(1+.16*open)),l=.007+.55*Math.sqrt(a),V=V0*(1+1.8*t);
        const f=a/(rho*l)*(-P_),z=.65*Math.abs(U)/(a*l)+300;let U1=(U+f/S2)/(1+z/S2);const dU=(U1-U)*S2;U=U1;P_+=rho*c2/V*(U-(t<1?V0*1.8/To*.02:0))/S2;if(P_<-ps)P_=-ps;X[i]=rho/(4*Math.PI)*dU*(t>1.2?Math.max(0,1-(t-1.2)/.5):1);}
      K.bq('lp',5200,.6,S2).run(X);const Y=fin(X,false);squelch[q].push(Y);}
      /* (their true strength is kept against each other: suction 1 to 2.4 kPa in a hollow of a few spoons) */}}
  /* what crumbs hit under the truck: the arch's plastic, the sill's sheet steel */
  const ping=[];{const r=D.fork(5);for(let v=0;v<36;v++){const steel=v%3===0,n=Math.ceil((steel?.07:.035)*S2),X=new Float32Array(n),b=steel?780:260,m=[];for(let j=0;j<(steel?9:7);j++){const f=b*Math.pow(1+j,1.12+.1*r())*(.85+.3*r());m.push([f,(steel?.011:.0055)/(1+j*.32)*(.6+.8*r()),(j<2?.7:1)*(.4+.6*r())*(r()<.5?-1:1)]);}
      const M=new K.Modes(m,S2),w=(steel?70:130)*1e-6*S2*(.6+r());for(let i=0;i<n;i++)X[i]=M.tick(i>4&&i<4+w?Math.sin(Math.PI*(i-4)/w):0);ping.push(fin(X));}}
  /* ---------- laying a small wave into the long one, at its own exact moment and a little faster or slower ---------- */
  const put=(B,W,t,a,r=1)=>{const x0=(t+K.PRE)*SR,i0=Math.ceil(x0),n=Math.floor((W.length-3)/r);if(i0<2||i0+n>=B.length||!(a!==0))return;let x=(i0-x0)*r+1;for(let i=0;i<n;i++,x+=r){const j=x|0,f=x-j,A=W[j-1]||0,b=W[j],c=W[j+1],d=W[j+2],c1=.5*(c-A),c2=A-2.5*b+2*c-.5*d,c3=.5*(d-A)+1.5*(b-c);B[i0+i]+=a*(((c3*f+c2)*f+c1)*f+b);}};
  /* a push on the tyre: s seconds long */
  const push=(B,t,s,a)=>{const i0=Math.round((t+K.PRE)*SR),n=Math.max(4,Math.round(s*SR));if(i0<0||i0+n>=B.length)return;for(let i=0;i<n;i++)B[i0+i]+=a*(.5-.5*Math.cos(TAU*(i+.5)/n));};
  /* how strong the salt is here (both wheels of a side cross the same salt): about e^(sd .7) */
  const h2=(i,j,s)=>{let h=Math.imul(i,0x27d4eb2d)^Math.imul(j,0x165667b1)^Math.imul(s,0x9e3779b1);h=Math.imul(h^h>>>15,0x85ebca6b);h=Math.imul(h^h>>>13,0xc2b2ae35);return ((h^h>>>16)>>>0)/4294967296;};
  const vn=(x,y,s)=>{const i=Math.floor(x),j=Math.floor(y),f=x-i,g=y-j,u=f*f*(3-2*f),v=g*g*(3-2*g);return lerp(lerp(h2(i,j,s),h2(i+1,j,s),u),lerp(h2(i,j+1,s),h2(i+1,j+1,s),u),v)*2-1;};
  const field=(x,z)=>{let s=0;p.field.forEach(([m,g],i)=>s+=g*2.1*vn(x/m+i*17.3,z/m-i*9.1,i+41));return Math.exp(s);};
  const pick=r=>{let a=Math.pow(1-r()*.997,-1/2.3);return a;};                        /* a power law: most are 1 to 2, one in a hundred is 7 */
  if(opt&&opt.look)opt.look({tables:{crack,knock,sand,grit,squelch,ping}});
  const sources=[],foot=[0,1,2,3].map(N.foot),q=[0,0,0],F0z=6500,sm={med:.03,sig:.012};
  for(let k=0;k<4;k++){const r=D.fork(20+k),T=(n,o=sm)=>N.track('w'+k+'_'+n,o),Fz=T('Fz'),sl=T('slipV',{med:.04,sig:.012}),vl=T('vl'),om=T('w'),R=N.at('w'+k+'_R',0),crust=T('crust'),moist=T('moist'),wd=T('wd',{med:.03,sig:.02}),ang=T('ang',{}),X=T('x'),Z=T('z'),fx=T('fx'),fz=T('fz'),side=k&1?1:-1,rear=k>1;
    const rel=N.track(i=>N.raw('w'+k+'_y',i)-N.raw('w'+k+'_bed',i)),dry=N.buf(),soft=N.buf(),deep=N.buf(),force=N.buf(),out=N.buf(),L=p.tyre;
    /* the ridges: how far this spot stands over the ground around it (the wheel's own height, against the quarter second round it) */
    const low=new Float32Array(rows),heap=new Float32Array(rows),h=Math.round(.16*hz);{const w=[];for(let i=0;i<rows;i++){w.length=0;for(let j=Math.max(0,i-h);j<=Math.min(rows-1,i+h);j+=2)w.push(rel[j]);w.sort((a,b)=>a-b);low[i]=w[Math.floor(w.length*.3)];}for(let i=0;i<rows;i++)heap[i]=clamp((rel[i]-low[i]-.002)/.014,0,1.3);}
    /* the state under the wheel at each step: b brittle, u under water, s soft (they add up to one), g the strength of this salt */
    const b=new Float32Array(rows),u=new Float32Array(rows),s=new Float32Array(rows),g=new Float32Array(rows),vs=new Float32Array(rows),slip=new Float32Array(rows),Fr=new Float32Array(rows);let rolled=0,rest=Math.abs(om[0])*R<.05?9:0,stuckAt=-9;const stuck=new Float32Array(rows);
    for(let i=0;i<rows;i++){u[i]=ss(.022,.058,wd[i]);b[i]=clamp(crust[i]*(1-.97*ss(.42,.96,moist[i]))*(1-ss(-.014,.004,wd[i])),0,1);b[i]=Math.min(1,b[i]*1.03);s[i]=Math.max(0,1-b[i]-u[i]);g[i]=field(X[i],Z[i]);vs[i]=Math.abs(om[i])*R;slip[i]=Math.abs(sl[i])<.12&&vs[i]>1?0:Math.abs(sl[i]);Fr[i]=clamp(Fz[i]/F0z,0,2);
      if(vs[i]<.05&&Math.abs(vl[i])<.05){rest+=1/hz;stuck[i]=0;if(rest>1)stuckAt=rolled;}else{if(vs[i]>.05)rest=0;rolled+=vs[i]/hz;stuck[i]=Math.exp(-Math.max(0,rolled-stuckAt)/.16);}}
    const seat=(t,o,out=0,back=0)=>{foot[k](t,o);const i=clamp(Math.round(N.row(t)),0,rows-1),a=fx[i],c=fz[i];o[0]+=-c*out-a*back;o[2]+=a*out-c*back;return o;};
    const amp=(r)=>Math.exp(p.dry.wild*r.g()-.3);
    /* one break of crust: the first crack and its shower */
    const shatter=(t,A,size,span,n2)=>{const c=clamp(Math.round((1-Math.pow(r(),size))*(NC-1)),0,NC-1),a0=A*pick(r)*Math.pow(fOf(c)/1500,-p.dry.down),a=a0/(1+a0/p.dry.most)*(r()<.5?-1:1);put(dry,crack[c][r()*14|0],t,a,.85+.3*r());if(c<9)push(force,t,.004+.5/fOf(c),Math.abs(a)*p.body.crack*(r()<.7?-1:1));
      const m=r.pois(n2);for(let j=0;j<m;j++){const v=r(),dt=Math.min(span,p.dry.omori*(Math.pow(1-v*.985,-1.25)-1)*(.5+r())),c2=clamp(c+1+Math.floor(r()*(NC-c)),0,NC-1),d=.8*Math.pow(1+dt/.002,-.45);put(dry,crack[c2][r()*14|0],t+dt,a*Math.pow(FR,-(c2-c)*p.dry.down)*d*(.3+.9*r()),.85+.3*r());}};
    /* every lug of this tyre, each row: uneven pitch, no two lugs quite alike */
    for(let ro=0;ro<4;ro++){const [,area,ph]=L.rows[ro],n=L.pitch,at=[],am=[];let sum=0;for(let j=0;j<n;j++){const w=1+L.uneven*Math.sin(j*2.4+1.1)+L.uneven*.7*Math.sin(j*5.3)+.05*r.w();at.push(sum);sum+=w;am.push(area*(1+.14*r.w()));}for(let j=0;j<n;j++)at[j]=(at[j]+ph)/sum*TAU+k*1.7;
      for(let j=0;j<n;j++)for(const way of [0,1]){let i=1,th=at[j]+(way?L.patch/R:0);while(th>ang[0])th-=TAU;th+=TAU;for(;;){while(i<rows&&ang[i]<th)i++;if(i>=rows)break;const t=N.trackT(i-1)+(th-ang[i-1])/Math.max(1e-9,ang[i]-ang[i-1])/hz;th+=TAU;if(t<-.9||t>N.dur+.3)continue;
          const v=Math.max(.12,vs[i]),span=L.entry/v,F=Fr[i],sp=slip[i],hp=heap[i];
          if(!way){/* it comes down */
            /* its blow on the tyre: hard on salt, soft on sand; ploughing sand pushes unevenly */
            const hard=b[i]*(1+.8*hp)+.22*s[i]+.30*u[i];push(force,t,clamp(span*.75*(b[i]>.5?1:1.9),.0016,.05),am[j]*F*hard*p.body.lug*(.45+.75*r())*(1+.35*Math.min(sp,3)));
            if(b[i]>.02){const G=g[i],m=r.pois(p.dry.main*b[i]*Math.pow(G,.6)*F*am[j]*(1+.28*sp+1.4*hp)*(rear?.85:1)),A=p.dry.level*b[i]**.9*Math.pow(G,.7)*Math.pow(F,.6)*amp(r)*(.55+.45*Math.min(1.6,v/6))*(1+.42*sp+.9*hp);
              for(let q=0;q<m;q++){const w=r();shatter(t+span*w*w,A,p.dry.many,Math.max(p.dry.reach,span*1.5),p.dry.after);}
              /* a spinning lug sticks and tears loose, over and over, while it is down */
              if(sp>.7){const T0=.0013+.0019*r(),z=2+r.pois(1.2*Math.min(sp,5));let y=t+.002*r();for(let q=0;q<z;q++){put(dry,crack[1+(r()*8|0)][r()*14|0],y,A*2.9*Math.min(1.5,sp/2.5)*(.3+r())*(r()<.5?-1:1),.85+.3*r());y+=T0*(.65+.7*r());}}}
            if(s[i]>.03&&r()<.9){const m=r.pois(1.1*s[i]);for(let q=0;q<m;q++)put(soft,sand[r()*64|0],t+span*r(),p.wet.level*s[i]*F*(.4+.6*Math.min(2,v/2)*Math.min(1,5/v))*amp(r)*(r()<.5?-1:1)*1.1,.75+.5*r());}}
          if(!way&&u[i]>.03){/* under water: it bites into the bed and shoves it */
            const m=r.pois(1.25*u[i]*am[j]*(1+.5*sp)),A=p.deep.level*Math.pow(F,.8)*(.4+.45*Math.min(1,v/8)+.42*Math.min(1.8,sp))*amp(r);push(force,t,clamp(span*1.5,.004,.06),p.deep.shove*u[i]*Math.pow(F,.8)*am[j]*(.8+.4*r())*Math.min(1,.25+v/8));for(let q=0;q<m;q++){const a0=A*pick(r)*.5,a=a0/(1+a0/p.deep.most)*(r()<.5?-1:1),y=t+span*r();put(deep,grit[r()*64|0],y,a,.6+.8*r());push(force,y,.003+.010*r(),a*p.body.plough*(r()<.5?-1:1));}}
          if(way&&s[i]+.35*u[i]>.04){/* it is pulled out: the hole sucks */
            const wet=(s[i]*ss(.5,.95,moist[i])+.12*u[i]),st=stuck[i],To=.022/v;if(r()<.35*wet+.6*st){const c=To<.018?0:To<.04?1:2,W=squelch[c][r()*22|0];put(soft,W,t,p.wet.squelch*wet*am[j]*(.5+.6*F)*(1+p.wet.stuck*st)*Math.exp(.6*r.g()-.15)*(.55+.45*Math.min(1.5,v/2.5)),.72+.6*r());}}}}}
    /* what goes on all the time a wheel turns or slips: a throw of the dice for each step, more the further it went */
    let ph=0,wasRest=vs[0]<.05,moved=false,since=0,lastHeap=0,wedgeL=p.deep.wedge,wedge=wedgeL*r();for(let i=1;i<rows-1;i++){const t=N.trackT(i);if(t<-.95||t>N.dur+.3)continue;const d=vs[i]/hz,sd=slip[i]/hz,F=Fr[i],G=g[i],tt=()=>t+(r()-.5)/hz,dt=1/hz;
      if(b[i]>.02&&d+sd>1e-5){
        const m=r.pois(p.dry.grind/3.2*b[i]*(d+2.2*sd)*Math.pow(G,.5)*(1+1.6*heap[i])),A=p.dry.grindLevel*Math.sqrt(b[i])*Math.pow(G,.75)*F*(.35+.65*Math.min(1.4,vs[i]/8));for(let q=0;q<m;q++){const n=1+r.pois(2.2),a=A*Math.min(14,Math.pow(1-r()*.9985,-1/1.7));let y=tt();for(let j=0;j<n;j++){put(dry,knock[r()*90|0],y,(j?.2+.7*r():1)*a*(r()<.5?-1:1),.7+.7*r());y+=.0002+.0016*r.exp();}}
        /* the crust itself gives way: under the tyre's edge or up to 80 cm beside it, a place of its own. Loud ones are rare (a power law); a loud one is a thick one, and so a lower one */
        const wet=ss(.42,.95,moist[i]),slow=1+p.plate.slow*Math.exp(-vs[i]/4),snap=(t0,least,hol)=>{const P=p.plate,a0=least*Math.pow(1-r()*.999,-1/P.law),a1=a0*Math.pow(G,.35)*slow,a=a1/Math.pow(1+Math.pow(a1/P.most,3),1/3)*(1-.33*wet),h=.0042*Math.pow(a0/P.least,.32)*(.85+.35*r()),x=[0,0,0];
          seat(t0,x,(r()<.72?side:-side)*(.12+.65*r()*r()),.35*r.w());grains.push({stem:'ground',t:t0,x:x[0],y:x[1]+.01,z:x[2],a,w:plate(r,Math.min(h,.015),wet,hol),r:1});if(a0>2*P.least)push(force,t0,.004+.004*r(),a*.28);
          /* and what comes off it, over in a tenth of a second: many at once, then fewer and fewer */
          const n=r.pois(P.chips*(1-.5*wet)*Math.min(2.2,.5+.5*a/P.least));for(let j=0;j<n;j++){const v=r(),dt=Math.min(.12,.0022*(Math.pow(1-v*.99,-1.1)-1)+.0008*r()),c2=clamp(5+(r()*13|0),0,NC-1),sp=.05+dt*3;grains.push({stem:'ground',t:t0+dt,x:x[0]+sp*r.w(),y:x[1]+.01,z:x[2]+sp*r.w(),a:Math.min(1.6,a)*(.08+.42*r()*r())*Math.pow(1+dt/.004,-.35),w:r()<.45*(1-wet)?chip[r()*72|0]:crack[c2][r()*14|0],r:.8+.4*r()});}};
        const m2=r.pois(p.plate.often*Math.sqrt(b[i])*d*(rear?.7:1)*Math.pow(G,.7)*(1+1.5*heap[i])*(1+.8*Math.exp(-vs[i]/4)));for(let q=0;q<m2;q++)snap(tt(),p.plate.least,r()<p.plate.hollow?.25+.75*r():0);
        /* a ridge is two plates leaning on each other, hollow underneath: when the tyre climbs it, it caves in at a blow and the rest follows */
        if(heap[i]>.45&&lastHeap<=.45&&b[i]>.2){const z=2+r.pois(1.6),w=.13/Math.max(1,vs[i]);let y=t-.2*w;for(let q=0;q<z;q++){snap(y,p.plate.least*(q?1:3.6)*(.5+.5*Math.min(1,vs[i]/6)),q?.3+.4*r():1);y+=w*(.15+.6*r());}}
        /* chips pinched out from under the tyre's edge shoot off to the side, flat over the pan, and skip: the skips come quicker and quicker, each somewhere else (at speed the lens rides through them) */
        const m4=r.pois(p.plate.kick*b[i]*(1-wet)*d*Math.min(1.5,vs[i]/6));for(let q=0;q<m4;q++){const x=[0,0,0],out=r()<.8?side:-side,big=Math.pow(1-r()*.97,-1/2.4);let y=tt(),vo=out*(.8+vs[i]*(.10+.42*r())),vf=vl[i]*(.05+.95*r()),uy=.9+2.4*r(),e=.3+.3*r();seat(y,x,out*.16,0);
          for(let j=0;j<9;j++){const f=2*uy/9.81;y+=f;if(y>N.dur||f<.002)break;x[0]+=(fx[i]*vf-fz[i]*vo)*f;x[2]+=(fz[i]*vf+fx[i]*vo)*f;grains.push({stem:'ground',t:y,x:x[0],y:x[1]+.01,z:x[2],a:Math.min(2.4,p.plate.kickLevel*big*Math.pow(uy/2,.8)*(.6+.7*r())),w:chip[r()*72|0],r:(.8+.35*r())*Math.pow(big,-.2)});uy*=e*(.75+.5*r());vf*=.62+.25*r();vo*=.62+.25*r();}}
        /* thrown: up behind the lug, over in an arc, down on the salt (where it skips), or into the arch */
        const m3=r.pois(p.dry.thrown*b[i]*(d+2.5*sd)*Math.pow(G,.6)*Math.min(2,vs[i]/5));for(let q=0;q<m3;q++){const t0=tt(),big=Math.pow(1-r()*.995,-1/2.1),uy=vs[i]*(.07+.36*r()*r()),x=[0,0,0],lat=r.w()*.16+side*.05;seat(t0,x,lat,.12);
            if(uy>1.6&&r()<.34){const f=.55/uy,y=t0+f;seat(y,x,lat*2,.25*r.w());grains.push({stem:'ground',t:y,x:x[0],y:x[1]+.62+.25*r(),z:x[2],a:Math.min(1.5,p.dry.arch*big*uy/3)*(.5+r()),w:ping[r()*36|0],r:.75+.6*r()});continue;}
            let f=2*uy/9.81,y=t0,vx=(vl[i]*.25-vs[i]*.12*r())*(.4+r()),ls=r.w()*1.4+side*.5,a=p.dry.land*big*Math.sqrt(uy+.4);for(let j=0;j<5&&a>.004;j++){y+=f;if(y>N.dur)break;x[0]+=(fx[i]*vx-fz[i]*ls)*f;x[2]+=(fz[i]*vx+fx[i]*ls)*f;grains.push({stem:'ground',t:y,x:x[0],y:Math.max(-.02,x[1]),z:x[2],a:Math.min(.6,a*(.5+r())),w:r()<.7||j?knock[r()*90|0]:crack[8+(r()*9|0)][r()*14|0],r:(.6+.7*r())*Math.pow(big,-.18)});f*=.30+.25*r();vx*=.6;ls*=.6;a*=.35+.3*r();}}}
      if(s[i]>.03&&d+sd>1e-5){const m=r.pois(p.wet.slides*s[i]*(d+2*sd));for(let q=0;q<m;q++)put(soft,sand[r()*64|0],tt(),p.wet.level*(.3+.7*Math.min(1.6,vs[i]/3)*Math.min(1,5/Math.max(1,vs[i])))*F*pick(r)*.6*(r()<.5?-1:1),.7+.6*r());}
      if(u[i]>.03&&d+sd>1e-6){const m=r.pois(u[i]*(p.deep.slides*d+p.deep.slip*sd)),A=p.deep.level*Math.pow(F,.8)*(.35+.4*Math.min(1,vs[i]/8)+.42*Math.min(1.8,slip[i]));for(let q=0;q<m;q++){const a0=A*pick(r)*.55,a=a0/(1+a0/p.deep.most)*(r()<.5?-1:1),t0=tt();put(deep,r()<.3?sand[r()*64|0]:grit[r()*64|0],t0,a,.65+.8*r());push(force,t0,.003+.012*r(),a*p.body.plough*(r()<.5?-1:1));}}
      /* a tyre that slips under water shears the bed like a plough: a wedge of sand holds, gives way, the next one holds. One wedge every 1.5 cm of slip or so, so the growl is as high as the slip is fast */
      if(u[i]>.1&&sd>1e-6){wedge-=sd;while(wedge<=0){const T=wedgeL/Math.max(.15,slip[i]),t0=t+r()/hz*.3,A=u[i]*Math.pow(F,.8)*Math.min(1.3,Math.pow(slip[i]/1.5,2.2))*(.75+.5*r());push(force,t0,clamp(T*.55,.004,.030),A*p.deep.wedgePush);const m=2+r.pois(2);for(let q=0;q<m;q++)put(deep,grit[r()*64|0],t0+T*.4*r()*r(),A*p.deep.wedgeGrit*(.35+.8*r()),.7+.7*r());wedgeL=p.deep.wedge*(1+.10*r.w())*(1+.10*vn(t*7,k*3.1,7))*(1+.03*(k-1.5));wedge+=wedgeL;}}
      /* a ridge between two plates: the whole tyre climbs a heap of broken salt */
      if(heap[i]>.45&&lastHeap<=.45&&b[i]>.2){push(force,t,clamp(.10/Math.max(1,vs[i]),.008,.05),p.body.ridge*b[i]*F*Math.min(1.5,vs[i]/6));marks.push({t:+t.toFixed(4),what:'ridge under wheel '+k});}lastHeap=heap[i];
      /* standing, or nearly: when the weight on it moves, the sand under it gives a little */
      if(vs[i]<.6){const dF=Math.abs(Fz[i+1]-Fz[i-1])*hz/2/F0z,m=r.pois(p.settle.rate*Math.max(0,dF-.02)*dt*(1-ss(.2,.6,vs[i]))*(moved&&wasRest?Math.exp(-since/.5):1));for(let q=0;q<m;q++){const a=p.settle.level*pick(r)*Math.min(2.5,.5+dF)*(r()<.5?-1:1);put(soft,sand[r()*64|0],tt(),a*(1-.55*u[i]),.5+.5*r());if(u[i]>.3)put(deep,grit[r()*64|0],tt(),a*2,.7+.5*r());}}
      /* the wheel leaves the bed it stood in: the holes under its patch let go one after the other */
      if(stuck[i]>0&&wasRest&&vs[i]>.05){wasRest=false;moved=true;const wet=s[i]*ss(.5,.95,moist[i])+.6*u[i],z=5+r.pois(2);if(wet>.05){let way=.004;for(let q=0;q<z;q++){way+=(.02+.045*r());let j=i,go=0;while(j<rows-1&&go<way)go+=vs[j++]/hz;if(!q)marks.push({t:+N.trackT(j).toFixed(4),what:'suction lets go under wheel '+k});const big=q<3||r()<.3;put(soft,squelch[big?3:2][r()*22|0],N.trackT(j)+.004*r(),p.wet.release*wet*(.45+.8*r())*Math.pow(.86,q),.75+.55*r());push(force,N.trackT(j),.012+.012*r(),.8*wet);}}}
      if(vs[i]<.03&&Math.abs(vl[i])<.05){if(!wasRest){wasRest=true;since=0;marks.push({t:+t.toFixed(4),what:'wheel '+k+' at rest'});}since+=dt;/* and the bed trickles on for a while, less and less */const m=r.pois(9*dt*Math.exp(-since/.35)/(1+since*4));for(let q=0;q<m;q++)put(u[i]>.3?deep:soft,(u[i]>.3?grit:sand)[r()*64|0],tt(),.02*pick(r)*Math.exp(-since/.5)*(r()<.5?-1:1),.8+.5*r());}}
    /* ---------- out of the ground, through the tyre ---------- */
    /* the wedge between tyre and ground is a horn: it helps what is about as long as it is deep, round 900 Hz */
    K.bq('peak',950,.75,SR,4.5).run(dry);K.bq('hp',110,.6).run(dry);/* (small pieces lie on top and are not smothered) */K.bq('hs',3600,.6,SR,p.dry.air).run(dry);
    K.bq('peak',620,.7,SR,3).run(soft);K.bq('hs',5200,.7,SR,-5).run(soft);
    {const l1=K.bq('lp',p.deep.lp,.62),l2=K.bq('lp',p.deep.lp*2.1,.6),hp=K.bq('hp',55,.6),c=[K.bq('bp',152,6),K.bq('bp',330,4)];for(let i=0;i<deep.length;i++){const x=hp.tick(deep[i]);deep[i]=l2.tick(l1.tick(x)*1.25+p.deep.leak*x)+.7*c[0].tick(x)+.35*c[1].tick(x);}}
    const de=(1+.05*r.w()),M=new K.Modes(p.tyre.skin.map(([f,d,a])=>[f*de*(1+.02*r.w()),d,a*p.body.radiate])),hp=K.bq('hp',46,.7);let y1=0;for(let i=0;i<out.length;i++){const x=force[i]-y1;y1=force[i];out[i]=dry[i]+soft[i]+deep[i]+hp.tick(M.tick(x*3+force[i]*.12));}
    if(opt&&opt.look)opt.look({k,dry,soft,deep,force,b,u,s,g,heap});
    sources.push({name:'tyre '+['front left','front right','rear left','rear right'][k],stem:'ground',buf:out,path:foot[k],size:.25});}
  for(const e of N.events.gears||[])marks.push({t:e[0],what:'gear '+e[2]});
  marks.sort((a,b)=>a.t-b.t);return {sources,grains,marks};};
