/* =====================================================================================
   THE PALMS. One palm drawn many times: the trunk's bow, its height, the size of the crown, how dry it is and how each
   leaf hangs come from the palm's own twelve numbers, so no two are the same and a hundred of them are at most four
   draws. Every leaf is solid: a folded blade whose edge is a row of pointed teeth, one triangle each; there are no
   pictures and no holes in it.
   There are four sizes of the same palm (close 36 teeth a side, near 12, middle 6, far 3) and each fits inside the next:
   the teeth of a group move together onto the one tooth of the smaller size while the camera draws away, and only when
   they lie on it exactly is the smaller mesh taken. So nothing pops, and a crown keeps its fullness at any distance.
   They have a small program of their own (the land's would cost far too much on a phone): sun, shadows, headlights,
   light from the sky above and the ground below, the sun coming through the leaves, and the land's own haze.
   On a laptop (Medium, High, Ultra) a palm is the film's: every leaf has its sixty pairs of leaflets, three thousand to a crown, hanging the more the older the
   leaf. Each leaflet carries a number that says when it may be left out: far off only some are drawn, a little broader, and more thicken in between them as the lens
   comes near. So nothing pops there either, and there is one shape for every distance. FRONDS in the programs; Mobile and Low know nothing of it.
   Where they stand: spPalms in the world's builder (palms_place.js).
   ===================================================================================== */
const PALMS={list:null,mesh:[],P:null,PP:null,PD:null,buf:null,data:null,t0:0,t1:0,tris:0,draws:0,seen:0,
  /* a size's reach in metres (on the phone, on everything else): close, near, middle; far goes on to the haze */
  reach:{mobile:[24,72,320],other:[36,110,560]},teeth:[36,12,6,3],leaves:16,dead:3,
  /* a laptop's palms: near: at how many metres every leaflet is there (twice as far: a little over half of them), least: the share that is always there; and the share
     the water's picture, the paint's and the three shadow maps get */
  fine:{medium:{near:13,least:.045,mirror:.40,cast:[.45,.18,.07]},high:{near:24,least:.06,mirror:.5,cast:[.80,.30,.10]},ultra:{near:80,least:.14,mirror:.8,cast:[1,.6,.25]}},fr:null};
/* ---------- the shapes ---------- */
function palmShapes(){
  const PI=Math.PI,TA=PI*2,cos=Math.cos,sin=Math.sin,cl=x=>Math.max(0,Math.min(1,x)),mix=(a,b,t)=>a+(b-a)*t,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x);};
  const nrm=a=>{const l=Math.hypot(a[0],a[1],a[2])||1;return [a[0]/l,a[1]/l,a[2]/l];},cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],add=(a,b,k)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k];
  const dice=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;},rnd=dice(4242);
  const N=PALMS.leaves,DEAD=PALMS.dead,ST=48,U0=.085;
  /* every leaf's midrib: a curve that starts steep and falls over with its own weight; the youngest stand up in the
     middle, the oldest hang, the last few are dead and lie against the trunk */
  const leaves=[];
  for(let i=0;i<N;i++){const dead=i>=N-DEAD,q=dead?1:i/(N-DEAD-1),age=dead?1:q*.86,az=i*2.39996+(rnd()-.5)*.34;
    const L=5.0*(dead?.60:mix(.80,1.06,ss(0,.25,q)))*(.92+.16*rnd()),side=(rnd()-.5)*.6,bend=dead?.45:mix(1.50,2.05,Math.pow(q,.6))+(rnd()-.5)*.4;
    let th=dead?-1.02-.36*rnd():mix(1.30,-.12,Math.pow(q,.78))+(rnd()-.5)*.2,p=[cos(az)*.10,.10-q*.34-(dead?.08:0),sin(az)*.10];const rib=[],twist=(rnd()<.5?-1:1)*(.15+.5*rnd());
    for(let j=0;j<=ST;j++){const u=j/ST,a=az+side*u*u,t=[cos(th)*cos(a),sin(th),cos(th)*sin(a)],s0=[-sin(a),0,cos(a)],n0=cross(s0,t),tw=twist*u*u,C=cos(tw),D=sin(tw);
      rib.push({p,t,s:[0,1,2].map(e=>s0[e]*C+n0[e]*D),n:[0,1,2].map(e=>n0[e]*C-s0[e]*D)});p=add(p,t,L/ST);th-=bend*1.55*Math.pow((j+.5)/ST,.62)/ST;}
    leaves.push({rib,age,az,dead,L,W:1.16*(dead?.62:mix(.66,1,ss(0,.35,q)))});}
  const on=(f,u)=>{const x=cl(u)*ST,j=Math.min(ST-1,Math.floor(x)),e=x-j,A=f.rib[j],B=f.rib[j+1],m=w=>[0,1,2].map(i=>mix(A[w][i],B[w][i],e));return {p:m('p'),t:nrm(m('t')),s:nrm(m('s')),n:nrm(m('n'))};};
  /* the tip of the tooth that stands at u on side sd: along the leaf and out, lifted into the fold, then drooping */
  const tip=(f,u,sd)=>{const x=cl((u-U0)/(1-U0)),a=on(f,u),l=f.W*(.34+.66*ss(-.04,.26,x))*(1-.74*Math.pow(ss(.40,1.02,x),1.3)),ph=mix(1.12,.26,Math.pow(x,.8)),V=mix(.62,.10,cl(f.age*1.3))*(1-.5*x),drop=(.75+1.6*f.age)*l*(1-.35*x);
    let d=[0,1,2].map(e=>a.t[e]*cos(ph)+(a.s[e]*sd*cos(V)+a.n[e]*sin(V))*sin(ph)),q=a.p;for(let k=0;k<3;k++){d=nrm([d[0],d[1]-drop/3*1.2,d[2]]);q=add(q,d,l/3);}return q;};
  /* the edges of n teeth along the leaf, closer together toward the tip */
  const edge=(n,i)=>U0+(1-U0)*(1-Math.pow(1-i/n,1.12));
  const rad=h=>.098+.046*(1-h)+.17*Math.exp(-h*11.5*1.75)+.045*Math.exp(-h*11.5*.45)+.02*ss(.95,1,h);
  const out=[];
  PALMS.teeth.forEach((n,k)=>{const nx=PALMS.teeth[k+1]||n,g=n/nx,V=[],I=[];let nv=0;
    /* pos.xyzw, mor.xyzw, normal, dat: what.x 0 trunk 1 leaf 2 heart; age; turn round the crown; light that gets in */
    const put=(p,w,m,mw,nn,D)=>{V.push(p[0],p[1],p[2],w,m[0],m[1],m[2],mw,nn[0],nn[1],nn[2],D[0],D[1],D[2],D[3]);return nv++;};
    /* the trunk: a turn, a height 0..1, a turn; its half width. Its bow is made in the program */
    const sides=[8,6,4,3][k],rings=[14,8,5,3][k];
    for(let j=0;j<=rings;j++){const h=j?Math.pow(j/rings,[1.35,1.35,1.3,1.15][k]):-.05;for(let i=0;i<=sides;i++){const a=(i+(j&1&&k<2?.5:0))/sides*TA,p=[cos(a),h,sin(a)];put(p,rad(Math.max(0,h)),p,i/sides,[cos(a),.06,sin(a)],[0,0,0,mix(1,.42,ss(.90,1,h))]);
      if(j&&i<sides){const b=nv-1,c=b-sides-1;I.push(c,b,c+1,c+1,b,b+1);}}}
    /* the leaves */
    leaves.forEach(f=>{const lit=u=>mix(f.dead?.42:.30,1,ss(.02,f.dead?.8:.5,u));
      for(const sd of [1,-1]){const b0=nv,R=[],T=[];
        for(let i=0;i<=n;i++){const u=edge(n,i),I0=Math.min(nx-1,Math.floor(i/g)),ua=edge(nx,I0),ub=edge(nx,I0+1),a=on(f,ua).p,b=on(f,ub).p,e=cl((u-ua)/(ub-ua));R.push({u,p:on(f,u).p,m:[0,1,2].map(j=>mix(a[j],b[j],e))});}
        for(let i=0;i<n;i++){const um=mix(edge(n,i),edge(n,i+1),.42),I0=Math.floor(i/g),uM=mix(edge(nx,I0),edge(nx,I0+1),.42);T.push({u:um,p:tip(f,um,sd),m:tip(f,uM,sd)});}
        const face=T.map((t,i)=>{let q=nrm(cross(sub(R[i+1].p,R[i].p),sub(t.p,R[i].p)));if(sd>0)q=q.map(e=>-e);return q;});
        /* (a tooth's normal eased toward its neighbours', so a blade is one surface and not a row of plates) */
        const soft=i=>{const s=[0,0,0];for(let j=-1;j<=1;j++){const q=face[Math.max(0,Math.min(n-1,i+j))];for(let e=0;e<3;e++)s[e]+=q[e];}return nrm(s);};
        R.forEach((r,i)=>put(r.p,r.u,r.m,0,soft(Math.min(n-1,i)),[1,f.age,f.az,lit(r.u)]));
        T.forEach((t,i)=>put(t.p,t.u,t.m,1,soft(i),[1,f.age,f.az,Math.min(1,lit(t.u)*1.15)]));
        for(let i=0;i<n;i++)I.push(b0+i,b0+i+1,b0+n+1+i);}});
    /* the brown heart where the leaves meet, and the nuts: they shrink to nothing before the size without them */
    const gem=(c,r,m,D)=>{const b=nv,mm=q=>k<2&&m?c:q,at=(x,y,z)=>{const q=[c[0]+x*r[0],c[1]+y*r[1],c[2]+z*r[2]];put(q,-1,mm(q),0,nrm([x,y,z]),D);};at(0,1,0);at(0,-1,0);for(let i=0;i<4;i++)at(cos(i*PI/2+.4),0,sin(i*PI/2+.4));for(let i=0;i<4;i++){const p=b+2+i,q=b+2+(i+1)%4;I.push(b,p,q,b+1,q,p);}};
    gem([0,-.12,0],[.30,.46,.30],false,[2,1,0,.34]);
    if(k<2)for(let i=0;i<(k?4:7);i++){const a=i*2.4+.5,d=.24+.04*(i%3);gem([cos(a)*d,-.40-.09*(i%3),sin(a)*d],[.12,.145,.12],k===1,[2,.2+.1*(i%4),0,.5]);}
    out.push({V:new Float32Array(V),I:new Uint16Array(I),nv});});
  return out;}
/* the laptop's shape: trunk, midribs, heart and nuts first, then the leaflets in the order in which they may go. One corner: the middle line it hangs on (w: how far
   along the leaf), how far it stands off that line (w: how far along the leaflet), which way it faces, and what it is: 0 trunk, 1 rib, a little more a leaflet and when it goes, 2 heart */
function palmFronds(){
  const PI=Math.PI,TA=PI*2,cos=Math.cos,sin=Math.sin,cl=x=>Math.max(0,Math.min(1,x)),mix=(a,b,t)=>a+(b-a)*t,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x);},len=a=>Math.hypot(a[0],a[1],a[2]);
  const nrm=a=>{const l=len(a)||1;return [a[0]/l,a[1]/l,a[2]/l];},cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],add=(a,b,k)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],E=[0,1,2];
  const dice=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;},rnd=dice(23757),evenly=i=>{let r=0,f=.5;for(let n=i;n;n>>=1){r+=f*(n&1);f/=2;}return r;};
  const V=[],I=[],leaf=[];let nv=0;const put=(p,u,b,v,n,D)=>{V.push(p[0],p[1],p[2],u,b[0],b[1],b[2],v,n[0],n[1],n[2],D[0],D[1],D[2],D[3]);return nv++;};
  const rad=h=>.098+.046*(1-h)+.17*Math.exp(-h*11.5*1.75)+.045*Math.exp(-h*11.5*.45)+.02*ss(.95,1,h),sides=12,rings=22;
  for(let j=0;j<=rings;j++){const h=j?Math.pow(j/rings,1.35):-.05;for(let i=0;i<=sides;i++){const a=(i+(j&1?.5:0))/sides*TA,p=[cos(a),h,sin(a)];put(p,rad(Math.max(0,h))*(1+.10*Math.exp(-Math.max(0,h)*24)*sin(a*5+1.7)),p,i/sides,[cos(a),.06,sin(a)],[0,0,0,mix(1,.42,ss(.90,1,h))]);
    if(j&&i<sides){const b=nv-1,c=b-sides-1;I.push(c,b,c+1,c+1,b,b+1);}}}
  const N=21,DEAD=3,ST=22;
  for(let i=0;i<N+DEAD;i++){const dead=i>=N,q=dead?1:i/(N-1),age=dead?1:q*.86,az=i*2.39996+(rnd()-.5)*.3,far=(i*7%5)*.02;
    const L=5.15*(dead?.6:mix(.74,1,ss(0,.22,q)))*(.90+.18*rnd()),side=(rnd()-.5)*.55,bend=dead?.5:mix(.95,2.0,Math.pow(q,.6))+(rnd()-.5)*.45,twist=(rnd()<.5?-1:1)*(.2+.8*rnd()),W=1.12*(dead?.6:mix(.75,1,ss(0,.25,q))),bare=dead?.38:.015+.06*q,torn=.07+.18*q,wob=rnd()*TA;
    let th=dead?-1.0-.4*rnd():mix(1.42,-.25,Math.pow(q,.85))+(rnd()-.5)*.25,p=[cos(az)*.12,.16-q*.42-(dead?.1:0),sin(az)*.12];const rib=[];
    for(let j=0;j<=ST;j++){const u=j/ST,a=az+side*u*u,t=[cos(th)*cos(a),sin(th),cos(th)*sin(a)],s=[-sin(a),0,cos(a)],n=cross(s,t),tw=twist*u*u+.1*sin(u*5+wob),C=cos(tw),D=sin(tw);rib.push({p,t,s:E.map(e=>s[e]*C+n[e]*D),n:E.map(e=>n[e]*C-s[e]*D)});p=add(p,t,L/ST);th-=bend*1.55*Math.pow((j+.5)/ST,.62)/ST;}
    const on=u=>{const x=cl(u)*ST,j=Math.min(ST-1,Math.floor(x)),e=x-j,A=rib[j],B=rib[j+1],m=w=>E.map(k=>mix(A[w][k],B[w][k],e));return {p:m('p'),t:nrm(m('t')),s:nrm(m('s')),n:nrm(m('n'))};},lit=(u,v)=>mix(dead?.42:.36,1,ss(0,.45,u*.8+v*.3));
    /* the midrib: three sides, thick at the foot */
    let last=null;for(let j=0;j<=11;j++){const u=j/11,a=on(u),w=mix(.055,.004,Math.pow(u,.55))*(1+1.5*Math.exp(-u*26)),row=[];for(let g=0;g<3;g++){const x=g/3*TA+.5,C=cos(x),D=sin(x);row.push(put(a.p,u,E.map(e=>a.s[e]*C*w+a.n[e]*D*w*.62),0,nrm(E.map(e=>a.s[e]*C*.62+a.n[e]*D)),[1,age,az,lit(u,0)]));}
      if(last)for(let g=0;g<3;g++)I.push(last[g],row[g],last[(g+1)%3],last[(g+1)%3],row[g],row[(g+1)%3]);last=row;}
    /* the leaflets, a pair at a time: out and forward, lifted into the fold, then falling over; some torn short */
    const n=dead?44:60,vs=[0,.34,.70,1];
    for(let j=0;j<n;j++)for(const sd of [-1,1]){const x=cl((j+.5+(rnd()-.5)*.7)/n),r2=rnd(),r3=rnd(),r4=rnd(),r5=rnd(),r6=rnd(),r7=rnd(),r8=rnd();if(r4<bare)continue;const u=.17+.83*Math.pow(x,.94),a=on(u);
      let l=W*(.42+.58*ss(-.04,.24,x))*(1-.72*Math.pow(ss(.42,1.02,x),1.3))*(.88+.2*r2);if(r3<torn)l*=.35+.5*r5;
      const ph=mix(1.32,.36,Math.pow(x,.85))+(r5-.5)*.16,F=mix(.62,.1,cl(age*1.3))*(1-.5*x)+(r6-.5)*.14,drop=(1.05+1.9*age)*l*(.8+.5*r7)*(1-.35*x),w0=.0245*(dead?.55:1)*(.8+.35*r8)*(.55+.45*ss(0,.2,x)*(1-.35*ss(.7,1,x))),tw=(r6-.5)*(.5+1.3*age);
      let d=E.map(e=>a.t[e]*cos(ph)+(a.s[e]*sd*cos(F)+a.n[e]*sin(F))*sin(ph)),q=E.map(e=>a.p[e]+a.s[e]*sd*.012),nn=a.n;const when=Math.max(.004,Math.min(.996,evenly(j+1)*.96+(sd>0?.02:0)+far*.2)),what=1.02+.43*when,rows=[];
      for(let k=0;k<4;k++){const v=vs[k];if(k){const h=(v-vs[k-1])*l;d=nrm([d[0],d[1]-drop*(v-vs[k-1])*1.25,d[2]]);q=add(q,d,h);}
        let b=cross(d,nn);if(len(b)<.05)b=a.t;b=nrm(b);let m=nrm(cross(b,d));const C=cos(tw*v),D=sin(tw*v),B=E.map(e=>b[e]*C+m[e]*D);m=E.map(e=>m[e]*C-b[e]*D);nn=m;const w=w0*[.6,1,.86,0][k],Q=[what,age,az,lit(u,v)];
        rows.push(k===3?[put(q,u,[0,0,0],1,m,Q)]:[-1,1].map(z=>put(q,u,E.map(e=>B[e]*z*w),v,nrm(E.map(e=>m[e]+B[e]*z*.45)),Q)));}
      const T=[];for(let k=0;k<2;k++)T.push(rows[k][0],rows[k][1],rows[k+1][0],rows[k+1][0],rows[k][1],rows[k+1][1]);T.push(rows[2][0],rows[2][1],rows[3][0]);leaf.push({when,T});}}
  const gem=(c,r,D)=>{const b=nv,m=7,n=4;for(let j=0;j<=n;j++)for(let i=0;i<=m;i++){const s=j/n*PI,a=i/m*TA,x=[sin(s)*cos(a),-cos(s),sin(s)*sin(a)];put([c[0]+x[0]*r[0],c[1]+x[1]*r[1],c[2]+x[2]*r[2]],-1,[0,0,0],0,nrm([x[0]/r[0],x[1]/r[1],x[2]/r[2]]),D);}for(let j=0;j<n;j++)for(let i=0;i<m;i++){const p=b+j*(m+1)+i,q=p+m+1;I.push(p,q,p+1,p+1,q,q+1);}};
  gem([0,-.12,0],[.27,.44,.27],[2,1,0,.34]);for(let i=0;i<10;i++){const a=i*2.1+rnd(),d=.24+.13*rnd(),r=.095+.035*rnd();gem([cos(a)*d,-.34-.26*rnd(),sin(a)*d],[r,r*1.22,r],[2,.2+.6*rnd(),0,.55]);}
  leaf.sort((a,b)=>a.when-b.when);const head=I.length,per=leaf[0].T.length;for(const f of leaf)for(const k of f.T)I.push(k);
  return {V:new Float32Array(V),I:new Uint16Array(I),nv,head,per,when:leaf.map(f=>f.when)};}
/* ---------- the programs ---------- */
const PALM_VS=`
layout(location=0) in vec4 aPos;layout(location=1) in vec4 aMor;layout(location=2) in vec3 aNrm;layout(location=3) in vec4 aDat;
layout(location=5) in vec4 iA;layout(location=6) in vec4 iB;layout(location=7) in vec4 iC;
/* iA: the foot and the turn; iB: how tall, the lean, the snake, how early it bends; iC: the crown's size, how dry, its own number, a tilt */
uniform mat4 uVP;uniform vec3 uRO;uniform vec4 uPalm;uniform vec4 uBlow;
#ifndef DEPTH
uniform mat4 uVPnj;uniform mat4 uPrevVP;uniform vec3 uCam;
out vec3 vP;out vec3 vN;out vec4 vA;out vec4 vD;out vec4 vCur;out vec4 vPrev;out float vHaze;
#endif
vec3 stem(float h){float g=max(1.-h,0.);return vec3(iB.y*(1.-pow(g+1e-5,iB.w))*(.55+.45*h)+iB.z*sin(h*5.34)*h*(1.-h)*1.6,h*iB.x,iB.z*.7*(sin(h*5.+1.)*h*(1.-h*.6)));}
vec2 turn(vec2 q){float c=cos(iA.w),s=sin(iA.w);return vec2(c*q.x+s*q.y,-s*q.x+c*q.y);}
/* where a corner is at time t in a wind of strength w. The trunk gives like a rod; each leaf nods about its foot, more
   toward its tip, a little later than its neighbour; the teeth shiver */
vec3 stand(float m,float thick,float dot1,vec2 b){
  float w=b.x,t=b.y,h=1.;vec3 p;
  if(aDat.x<.5){h=max(aPos.y,0.);p=stem(aPos.y);p.xz+=aPos.xz*thick;}
#ifdef FRONDS
  else{vec3 r=aPos.xyz+aMor.xyz*m;float u=max(aPos.w,0.);
#else
  else{vec3 r=mix(aPos.xyz,aMor.xyz,m);float u=aPos.w;
#endif
    if(aDat.x<1.5){float az=aDat.z,di=fract(sin(az*12.9898+iC.z*78.233)*43758.547),x=t*(1.0+.5*di)+az*3.3+iC.z*40.,f=.6*sin(x)+.4*sin(x*2.17+1.3),k=u*(1.4-.4*u);
      vec2 a=vec2(cos(az),sin(az)),wl=vec2(uPalm.z*cos(iA.w)-uPalm.w*sin(iA.w),uPalm.z*sin(iA.w)+uPalm.w*cos(iA.w));
      r.y+=k*(4.7*(.045*f*(.4+w)-.05*w*dot(a,wl))+(di-.5)*1.15*(1.-.6*aDat.y));
      r.xz+=k*(vec2(-a.y,a.x)*(.20*f*(.4+w)+(fract(di*7.13)-.5)*.9)+wl*w*.42);
      /* (a leaf seen from its edge far off still covers a dot: its teeth hang by that much) */
      r.y+=aMor.w*(.05*(.3+w)*sin(t*5.3+az*7.+u*11.)-dot1);}
    r.y+=iC.w*r.x;p=stem(1.)+r*iC.x;}
  p.xz=turn(p.xz);p.xz+=uPalm.zw*(.16*w+.055*sin(t*.83+iC.z*30.)*(.5+w))*pow(h,1.8)*iB.x*.09;
  return p+(iA.xyz-uRO);}
#ifdef FRONDS
/* how broad a corner stands off its line, 0 for a leaflet that is left out here. uPalm.y: where every leaflet is there, or less than 0: the share itself; uLeast */
uniform float uLeast;
float broad(float d,float dot1){float w=length(aMor.xyz)*iC.x,det=uPalm.y<0.?-uPalm.y:clamp(pow(uPalm.y/max(d,.1),.80),uLeast,1.02);if(aDat.x<.5||aDat.x>1.5)return 1.;if(w<1e-6)return 1.;
  if(aDat.x<1.01)return max(1.,dot1*.42/w);
  float ty=(aDat.x-1.02)/.43,on=1.-smoothstep(det*.84,det,ty);return on*max(1./pow(min(det,1.),.62),dot1*.32*(1.-.6*aMor.w)/w);}
#endif
void main(){
  /* (thin things never get thinner than about a dot of the picture, or they would break up into dashes) */
#ifdef DEPTH
#ifdef FRONDS
  float br=broad(1.,uPalm.x*1.2);
#else
#define br 0.
#endif
  vec3 p=stand(br,max(aPos.w*(.72+.3*iC.x),uPalm.x),uPalm.x*.6,uBlow.xy);gl_Position=uVP*vec4(p,1.);
#ifdef FRONDS
  if(br<=0.)gl_Position=vec4(2.,2.,2.,1.);
#endif
#else
  float d=distance(iA.xyz-uRO+vec3(0.,iB.x*.7,0.),uCam),m=smoothstep(uPalm.y*.78,uPalm.y*.97,d),dt=uPalm.x*d,th=max(aPos.w*(.72+.3*iC.x),dt*.44);
#ifdef FRONDS
  m=broad(d,dt);
#endif
  vec3 p=stand(m,th,dt*.9,uBlow.xy),o=stand(m,th,dt*.9,uBlow.zw);
  vP=p;vec3 n=aNrm;n.xz=turn(n.xz);vN=n;vA=vec4(aPos.w,aMor.w,aDat.x,aDat.y);vD=vec4(aDat.w,iC.y,aPos.y*iB.x,fract(iC.z*7.7+aDat.z*3.1));vHaze=iA.y-uRO.y+iB.x*.4;
  gl_Position=uVP*vec4(p,1.);vCur=uVPnj*vec4(p,1.);vPrev=uPrevVP*vec4(o,1.);
#ifdef FRONDS
  if(m<=0.)gl_Position=vec4(2.,2.,2.,1.);
#endif
#endif
}`;
const PALM_FS=`
uniform float uDrawFar;
in vec3 vP;in vec3 vN;in vec4 vA;in vec4 vD;in vec4 vCur;in vec4 vPrev;in float vHaze;layout(location=0) out vec4 oCol;
#ifndef PROBE
layout(location=1) out vec4 oNrm;layout(location=2) out vec2 oVel;
#endif
void main(){
  float u=vA.x,s1=vA.y,dist=length(uCam-vP);Surf s;s.P=vP;s.V=(uCam-vP)/max(dist,1e-3);s.N=normalize(vN);s.F0=vec3(.04);s.ao=vD.x;s.clear=0.;s.clearR=.05;s.Nc=s.N;s.spec=.3;s.trans=0.;s.rough=.5;
  vec3 thru=vec3(0.);
  if(vA.z>.5&&vA.z<1.5){
    /* a leaf: young ones light green, then deep green, then gold, the lowest dry and brown; its tips dry first */
    float age=vA.w,a1=age+.22*(vD.w-.5)+.10*(vD.y-.5);
#ifdef FRONDS
    float lr=fract(vA.z*7919.3),leaf=step(1.01,vA.z);vec3 dry_=vec3(.205,.128,.064),c=mix(vec3(.108,.142,.054),vec3(.056,.080,.038),smoothstep(0.,.30,age));c=mix(c,vec3(.205,.158,.066),smoothstep(.60,.88,a1)*(.25+.6*lr));c=mix(c,dry_,step(.93,age));
    c=mix(c,dry_*1.1,smoothstep(.70,1.,s1+.25*lr-.1)*.75*smoothstep(.05,.5,age));c*=.78+.44*lr;if(leaf<.5)c=mix(vec3(.17,.18,.06),vec3(.23,.15,.07),smoothstep(.6,.95,age));
#else
    vec3 c=mix(vec3(.105,.138,.050),vec3(.056,.084,.036),smoothstep(0.,.32,age));
    c=mix(c,vec3(.215,.165,.055),smoothstep(.52,.84,a1)*.8);c=mix(c,vec3(.185,.112,.055),smoothstep(.90,.97,age));
    c=mix(c,vec3(.20,.135,.06),smoothstep(.45,1.,s1)*smoothstep(.1,.7,age)*.55);
#ifndef PROBE
    /* the single leaflets, close by: fine dark gaps between them, bent toward the tip; and the pale midrib */
    float x=(u-.16*s1)*92.,fw=fwidth(x),g=abs(fract(x)-.5)*2.;float gap=smoothstep(.60,.98,g)*(1.-smoothstep(.30,.75,fw))*smoothstep(.0,.12,s1);
    c*=mix(1.,.36,gap);float rw=max(.045,fwidth(s1)*.8);c=mix(c,vec3(.20,.19,.075)*(age>.9?.7:1.),(1.-smoothstep(rw*.4,rw,s1))*.75*(1.-smoothstep(25.,60.,dist)));s.ao*=1.-.4*gap;
#endif
#endif
    c*=.82+.36*vD.w;if(dot(s.N,s.V)<0.)s.N=-s.N;s.diff=c;
    /* what comes through a leaf is yellower than what comes back off it */
    thru=age>.9?c*vec3(1.1,.8,.45):c*vec3(1.70,1.42,.60);
#ifdef FRONDS
    if(leaf<.5)thru=vec3(0.);
#endif
  }else if(vA.z<.5){
    /* the trunk: grey-brown, a ring for every leaf it has lost, paler and rougher toward the foot */
    float h=vD.z;vec3 c=mix(vec3(.105,.084,.067),vec3(.072,.056,.045),smoothstep(1.,9.,h));
#ifndef PROBE
    float a=abs(s1-.5)*2.,x=h/.15+.30*sin(s1*6.283+floor(h*2.))+.5*vn(vec2(a*4.+9.,h*1.7)),fw=fwidth(x),f=fract(x),near=1.-smoothstep(.25,.7,fw),fine=1.-smoothstep(3.,14.,dist);
    float n=vn(vec2(a*34.,h*3.1))*.6+vn(vec2(a*11.+5.,h*1.3))*.4;c*=mix(1.,.72+.56*n,max(near*.6,fine));
    /* each ring: a thin dark crack under a paler worn lip */
    float lip=smoothstep(.0,.10,f)*(1.-smoothstep(.10,.55,f));c*=mix(1.,.58+.40*smoothstep(.0,.14,f)+.16*lip,near);s.N=normalize(s.N+vec3(0.,(lip-.35)*.22*near,0.));
#endif
    s.diff=c*(.85+.3*vD.w);s.rough=.9;s.spec=.35;
  }else{s.diff=vA.w>.9?vec3(.085,.058,.036):mix(vec3(.13,.12,.035),vec3(.15,.075,.028),vA.w*2.);s.rough=.55;}
#ifdef FRONDS
  /* by moonlight there is no green and no gold in a leaf: a dark shape with a cool edge. (Only the headlights see its colours) */
  vec3 dayc=s.diff;float moon=smoothstep(.25,.80,uNight);if(moon>0.){float y=dot(s.diff,vec3(.30,.60,.10));s.diff=mix(s.diff,y*vec3(.40,.47,.66),moon);thru=mix(thru,dot(thru,vec3(.30,.60,.10))*vec3(.085,.105,.155),moon);}
#endif
  vec3 col=ambient(s);
  if(thru.x>0.){Surf b=s;b.N=-s.N;b.diff=thru*.5;col+=ambient(b);}
  if(dot(uSunCol,uSunCol)>1e-6){
    /* (looked up a hand's breadth toward the sun: a leaf must not lie in its own shadow, or no light would come through it) */
#ifdef PROBE
    float sh=1.;
#else
    float sh=sunShadow(vP+uSunDir*(vA.z>.5&&vA.z<1.5?.16+dist*.004:.04),s.N,dist,gl_FragCoord.xy);
#endif
    sh*=mix(.35,1.,vD.x);
    if(sh>0.){col+=brdfL(s,uSunDir,uSunCol*sh,uSunSoft);float g=dot(-s.V,uSunDir);
#ifdef FRONDS
      /* (a leaflet is thin: against the sun the whole crown lights up from inside) */
      col+=uSunCol*sh*thru*(saturate(-dot(s.N,uSunDir))*.42+.07*saturate(g+.3)+.34*pow(saturate(g),6.));
#else
      col+=uSunCol*sh*thru*(saturate(-dot(s.N,uSunDir))*.34+.22*pow(saturate(g),5.));
#endif
    }}
#ifndef PROBE
#ifdef FRONDS
  s.diff=dayc;
#endif
  col+=dynLights(s)+headlights(s);
#endif
  /* the haze: the land's own sum, so a palm goes pale as the land round it does. (The haze lies low: taken
     at the height of each corner it would eat the trunks and leave the crowns floating, so a whole palm takes one height) */
  vec3 dir=-s.V;float far=max(dist-160.,0.),fogA=1.-exp(-uFogDen*exp(-max(vHaze,0.)*uFogFall)*far),hi=smoothstep(150.,600.,uCam.y);
  if(hi>0.){float y0=max(uCam.y,0.),y1=max(vP.y,0.),od=uFogDen*abs(exp(-y0*uFogFall)-exp(-y1*uFogFall))/(uFogFall*max(abs(y0-y1),1.))*far;fogA=mix(fogA,1.-exp(-od),hi);}
  fogA=max(fogA,smoothstep(uDrawFar*.72,uDrawFar*.98,dist)*(1.-hi));fogA=max(fogA,(1.-exp(-dist*5.5e-5))*.9*hi);
  if(fogA>.002)col=mix(col,fogFar(dir,dist),fogA);
  if(any(equal(floatBitsToUint(col)&uvec3(0x7f800000u),uvec3(0x7f800000u))))col=vec3(0.);col=min(col,vec3(6e4));
  oCol=vec4(col,1.);
#ifndef PROBE
  oCol.a=clamp(vCur.w,0.,59000.);oNrm=vec4(octEnc(s.N),s.rough,0.);oVel=(vCur.xy/vCur.w-vPrev.xy/vPrev.w)*.5;
#endif
}`;
/* built with the land's programs, and again whenever those are (the lighting's precision can be changed) */
PALMS.programs=function(defs){this.fr=this.fine[GFX.level]||null;if(this.fr)defs=Object.assign({FRONDS:1},defs);const G=R.G,L=rutShaders().LITFN,old=[this.P,this.PP];
  this.P=G.program('palm',PALM_VS,L+PALM_FS,defs);this.PP=G.program('palmProbe',PALM_VS,L+PALM_FS,Object.assign({PROBE:1},defs));
  if(!this.PD)this.PD=G.program('palmDepth',PALM_VS,'out vec4 o;void main(){o=vec4(0.);}',this.fr?{DEPTH:1,FRONDS:1}:{DEPTH:1});
  landDrop(old);};
/* ---------- the meshes and the list ---------- */
PALMS.init=function(){
  this.mesh=(this.fr?[palmFronds()]:palmShapes()).map(m=>{const vao=gl.createVertexArray(),vb=gl.createBuffer(),ib=gl.createBuffer();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,m.V,gl.STATIC_DRAW);
    [[0,4,0],[1,4,16],[2,3,32],[3,4,44]].forEach(([i,n,o])=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,60,o);});
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,m.I,gl.STATIC_DRAW);gl.bindVertexArray(null);return {vao,n:m.I.length,tris:m.I.length/3,head:m.head,per:m.per,when:m.when};});
  /* each palm: its twelve numbers for the picture card, and the box it always stays inside */
  this.list=WG.spPalms().map(p=>({x:p.x,y:p.y,z:p.z,cy:p.y+p.H*.7,d:[p.x,p.y-.1,p.z,p.yaw,p.H,p.lean,p.S,p.q,p.size,p.dry,p.ph,(p.ph-.5)*.16-.05*p.lean/p.H],
    mn:[p.x-p.lean-6.2,p.y-1,p.z-p.lean-6.2],mx:[p.x+p.lean+6.2,p.y+p.H+5,p.z+p.lean+6.2]}));
  const n=this.list.length;this.data=new Float32Array(n*12);this.at=[0,1,2,3].map(()=>new Uint16Array(n));this.buf=gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER,this.buf);gl.bufferData(gl.ARRAY_BUFFER,this.data.byteLength,gl.DYNAMIC_DRAW);};
/* one pass: the palms inside F and within maxD of e (both in the world's coordinates), sorted into their sizes by size(d),
   drawn with the program P that is in use. Returns the triangles */
/* (a laptop: five lots by distance, each with as many leaflets as its nearest palm shows) */
const PALM_LOT=[.62,.36,.20,.11,0];
PALMS.layF=function(P,F,e,maxD,size,px){
  const D=this.data,T=this.list,f=this.fr,K=size.K,lot=this.lot||(this.lot=PALM_LOT.map(()=>({at:new Uint16Array(T.length),n:0,top:0}))),m=this.mesh[0];for(const l of lot)l.n=l.top=0;
  const det=d=>K>0?Math.min(1.02,Math.max(size.L,Math.pow(K/Math.max(.1,d),.8))):size.c;
  for(let i=0;i<T.length;i++){const t=T[i],d=Math.hypot(t.x-e[0],t.cy-e[1],t.z-e[2]);if(d>maxD||!boxVisible(F,t.mn,t.mx))continue;const q=det(d),l=lot[PALM_LOT.findIndex(b=>q>=b)];l.at[l.n++]=i;if(q>l.top)l.top=q;}
  let k=0,tris=0;for(const l of lot)for(let j=0;j<l.n;j++)D.set(T[l.at[j]].d,12*k++);if(!k)return 0;
  const G=R.G,U=P.u;gl.bindBuffer(gl.ARRAY_BUFFER,this.buf);gl.bufferSubData(gl.ARRAY_BUFFER,0,D,0,k*12);G.uni(P,'uRO',[RO[0],RO[1],RO[2]]);G.uni(P,'uLeast',K>0?size.L:0);gl.uniform4f(U.uPalm.loc,px,K>0?K:-size.c,.83,.56);
  gl.bindVertexArray(m.vao);gl.bindBuffer(gl.ARRAY_BUFFER,this.buf);k=0;
  for(const l of lot){if(!l.n)continue;let a=0,b=m.when.length;const top=l.top*1.03+.004;while(a<b){const c=a+b>>1;if(m.when[c]<top)a=c+1;else b=c;}const n=m.head+a*m.per;
    for(let j=0;j<3;j++){gl.enableVertexAttribArray(5+j);gl.vertexAttribPointer(5+j,4,gl.FLOAT,false,48,k*48+j*16);gl.vertexAttribDivisor(5+j,1);}
    gl.drawElementsInstanced(gl.TRIANGLES,n,gl.UNSIGNED_SHORT,0,l.n);GLC.n++;this.draws++;tris+=n/3*l.n;k+=l.n;}
  gl.bindVertexArray(null);return tris;};
PALMS.lay=function(P,F,e,maxD,size,px){
  if(!this.list)this.init();if(this.fr)return this.layF(P,F,e,maxD,size,px);const D=this.data,at=this.at,num=[0,0,0,0],T=this.list;let k=0,tris=0;
  for(let i=0;i<T.length;i++){const t=T[i],d=Math.hypot(t.x-e[0],t.cy-e[1],t.z-e[2]);if(d>maxD||!boxVisible(F,t.mn,t.mx))continue;const s=size(d);at[s][num[s]++]=i;}
  for(let s=0;s<4;s++)for(let j=0;j<num[s];j++)D.set(T[at[s][j]].d,12*k++);
  if(!k)return 0;const G=R.G,U=P.u;gl.bindBuffer(gl.ARRAY_BUFFER,this.buf);gl.bufferSubData(gl.ARRAY_BUFFER,0,D,0,k*12);
  G.uni(P,'uRO',[RO[0],RO[1],RO[2]]);k=0;
  for(let s=0;s<4;s++){const n=num[s];if(!n)continue;const m=this.mesh[s];gl.uniform4f(U.uPalm.loc,px,s<3?size.r[s]:1e6,.83,.56);
    gl.bindVertexArray(m.vao);gl.bindBuffer(gl.ARRAY_BUFFER,this.buf);for(let j=0;j<3;j++){gl.enableVertexAttribArray(5+j);gl.vertexAttribPointer(5+j,4,gl.FLOAT,false,48,k*48+j*16);gl.vertexAttribDivisor(5+j,1);}
    gl.drawElementsInstanced(gl.TRIANGLES,m.n,gl.UNSIGNED_SHORT,0,n);GLC.n++;this.draws++;tris+=m.tris*n;k+=n;}
  gl.bindVertexArray(null);return tris;};
/* the wind: it comes and goes slowly, never stops and never storms */
const palmWind=t=>.42+.22*Math.sin(t*.21)+.16*Math.sin(t*.47+1.1);
/* the reach of each size for this lens: a long lens brings a palm nearer, and a phone that is short of time lets go sooner */
const PALM_SZ=d=>{const r=PALM_SZ.r;return d<r[0]?0:d<r[1]?1:d<r[2]?2:3;};PALM_SZ.r=[0,0,0];
PALMS.size=function(tan){const b=this.reach[budgetOn()?'mobile':'other'],k=HCSELF.k*Math.min(4,.55/Math.max(.05,tan));for(let i=0;i<3;i++)PALM_SZ.r[i]=b[i]*k;if(this.fr){PALM_SZ.K=this.fr.near*k;PALM_SZ.L=this.fr.least;}return PALM_SZ;};
/* the picture itself; also right for a mirror (its own U, with a coarser size) */
PALMS.scene=function(R,U,texs,e){if(DEVW.off.trees){this.tris=0;return 0;}const G=R.G,P=G.use(this.P);gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);G.set(P,U);G.tex(P,texs);G.uni(P,'uDrawFar',worldFar());
  if(this.t1!==APP.t){this.t0=this.t1;this.t1=APP.t;}const a=Math.abs(this.t1-this.t0)<.2?this.t0:this.t1;this.draws=0;
  G.uni(P,'uBlow',[palmWind(this.t1),this.t1,palmWind(a),a]);const tan=1/U.uProj[5];
  return this.tris=this.lay(P,frustum(toWorld(U.uVP)),e,e[1]-RO[1]>150?1e5:worldFar(),this.size(tan),2*tan/U.uRes[1]);};
/* standing on their heads in the water (src/sheet.js draws that picture first): a size smaller than in the picture itself */
PALMS.mirror=function(R,U,texs,e){if(DEVW.off.trees)return;const G=R.G,P=G.use(this.P);gl.disable(gl.CULL_FACE);G.set(P,U);G.tex(P,texs);G.uni(P,'uDrawFar',worldFar());
  G.uni(P,'uBlow',[palmWind(this.t1),this.t1,palmWind(this.t1),this.t1]);const tan=1/U.uProj[5];this.lay(P,frustum(toWorld(U.uVP)),e,worldFar(),this.size(this.fr?tan/this.fr.mirror:tan*2.4),2*tan/U.uRes[1]);};
/* what the reflections in the paint see: the smallest shape, nearby only */
PALMS.probe=function(R,U,texs,e,maxD){if(DEVW.off.trees)return;const G=R.G,P=G.use(this.PP);gl.disable(gl.CULL_FACE);G.set(P,U);G.tex(P,texs);G.uni(P,'uDrawFar',worldFar());
  G.uni(P,'uBlow',[palmWind(this.t1),this.t1,palmWind(this.t1),this.t1]);this.lay(P,frustum(toWorld(U.uVP)),e,Math.min(maxD||150,150),PALM_FAR,.004);};
const PALM_FAR=()=>3;PALM_FAR.r=[0,0,0];PALM_FAR.c=.10;
/* the shadow maps: k the sun's cascade 0..2, -1 the headlights'. Each map takes the size its dots can show, and no trunk
   thinner than a dot and a half of it */
const PALM_CAST=[1,2,3].map(s=>{const f=()=>s;f.r=[1e6,1e6,1e6];return f;});
PALMS.shade=function(R,VP,F,e,k,maxD){if(DEVW.off.trees)return 0;const G=R.G,P=G.use(this.PD);G.uni(P,'uVP',VP);G.uni(P,'uBlow',[palmWind(this.t1),this.t1,0,0]);
  if(this.fr)PALM_CAST.forEach((f,i)=>{f.c=this.fr.cast[i];});return this.lay(P,F,e,maxD,PALM_CAST[k<0?1:k],k<0?0:1.5/(Math.hypot(VP[0],VP[4],VP[8])*(R.Q.csm||1024)));};
