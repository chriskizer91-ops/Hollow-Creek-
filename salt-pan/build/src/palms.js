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
   Where they stand: spPalms in the world's builder (palms_place.js).
   ===================================================================================== */
const PALMS={list:null,mesh:[],P:null,PP:null,PD:null,buf:null,data:null,t0:0,t1:0,tris:0,draws:0,seen:0,
  /* a size's reach in metres (on the phone, on everything else): close, near, middle; far goes on to the haze */
  reach:{mobile:[24,72,320],other:[36,110,560]},teeth:[36,12,6,3],leaves:16,dead:3};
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
  else{vec3 r=mix(aPos.xyz,aMor.xyz,m);float u=aPos.w;
    if(aDat.x<1.5){float az=aDat.z,di=fract(sin(az*12.9898+iC.z*78.233)*43758.547),x=t*(1.0+.5*di)+az*3.3+iC.z*40.,f=.6*sin(x)+.4*sin(x*2.17+1.3),k=u*(1.4-.4*u);
      vec2 a=vec2(cos(az),sin(az)),wl=vec2(uPalm.z*cos(iA.w)-uPalm.w*sin(iA.w),uPalm.z*sin(iA.w)+uPalm.w*cos(iA.w));
      r.y+=k*(4.7*(.045*f*(.4+w)-.05*w*dot(a,wl))+(di-.5)*1.15*(1.-.6*aDat.y));
      r.xz+=k*(vec2(-a.y,a.x)*(.20*f*(.4+w)+(fract(di*7.13)-.5)*.9)+wl*w*.42);
      /* (a leaf seen from its edge far off still covers a dot: its teeth hang by that much) */
      r.y+=aMor.w*(.05*(.3+w)*sin(t*5.3+az*7.+u*11.)-dot1);}
    r.y+=iC.w*r.x;p=stem(1.)+r*iC.x;}
  p.xz=turn(p.xz);p.xz+=uPalm.zw*(.16*w+.055*sin(t*.83+iC.z*30.)*(.5+w))*pow(h,1.8)*iB.x*.09;
  return p+(iA.xyz-uRO);}
void main(){
  /* (thin things never get thinner than about a dot of the picture, or they would break up into dashes) */
#ifdef DEPTH
  vec3 p=stand(0.,max(aPos.w*(.72+.3*iC.x),uPalm.x),uPalm.x*.6,uBlow.xy);gl_Position=uVP*vec4(p,1.);
#else
  float d=distance(iA.xyz-uRO+vec3(0.,iB.x*.7,0.),uCam),m=smoothstep(uPalm.y*.78,uPalm.y*.97,d),dt=uPalm.x*d,th=max(aPos.w*(.72+.3*iC.x),dt*.44);
  vec3 p=stand(m,th,dt*.9,uBlow.xy),o=stand(m,th,dt*.9,uBlow.zw);
  vP=p;vec3 n=aNrm;n.xz=turn(n.xz);vN=n;vA=vec4(aPos.w,aMor.w,aDat.x,aDat.y);vD=vec4(aDat.w,iC.y,aPos.y*iB.x,fract(iC.z*7.7+aDat.z*3.1));vHaze=iA.y-uRO.y+iB.x*.4;
  gl_Position=uVP*vec4(p,1.);vCur=uVPnj*vec4(p,1.);vPrev=uPrevVP*vec4(o,1.);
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
    vec3 c=mix(vec3(.105,.138,.050),vec3(.056,.084,.036),smoothstep(0.,.32,age));
    c=mix(c,vec3(.215,.165,.055),smoothstep(.52,.84,a1)*.8);c=mix(c,vec3(.185,.112,.055),smoothstep(.90,.97,age));
    c=mix(c,vec3(.20,.135,.06),smoothstep(.45,1.,s1)*smoothstep(.1,.7,age)*.55);
#ifndef PROBE
    /* the single leaflets, close by: fine dark gaps between them, bent toward the tip; and the pale midrib */
    float x=(u-.16*s1)*92.,fw=fwidth(x),g=abs(fract(x)-.5)*2.;float gap=smoothstep(.60,.98,g)*(1.-smoothstep(.30,.75,fw))*smoothstep(.0,.12,s1);
    c*=mix(1.,.36,gap);float rw=max(.045,fwidth(s1)*.8);c=mix(c,vec3(.20,.19,.075)*(age>.9?.7:1.),(1.-smoothstep(rw*.4,rw,s1))*.75*(1.-smoothstep(25.,60.,dist)));s.ao*=1.-.4*gap;
#endif
    c*=.82+.36*vD.w;if(dot(s.N,s.V)<0.)s.N=-s.N;s.diff=c;
    /* what comes through a leaf is yellower than what comes back off it */
    thru=age>.9?c*vec3(1.1,.8,.45):c*vec3(1.70,1.42,.60);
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
    if(sh>0.){col+=brdfL(s,uSunDir,uSunCol*sh,uSunSoft);float g=dot(-s.V,uSunDir);col+=uSunCol*sh*thru*(saturate(-dot(s.N,uSunDir))*.34+.22*pow(saturate(g),5.));}}
#ifndef PROBE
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
PALMS.programs=function(defs){const G=R.G,L=rutShaders().LITFN,old=[this.P,this.PP];
  this.P=G.program('palm',PALM_VS,L+PALM_FS,defs);this.PP=G.program('palmProbe',PALM_VS,L+PALM_FS,Object.assign({PROBE:1},defs));
  if(!this.PD)this.PD=G.program('palmDepth',PALM_VS,'out vec4 o;void main(){o=vec4(0.);}',{DEPTH:1});
  landDrop(old);};
/* ---------- the meshes and the list ---------- */
PALMS.init=function(){
  this.mesh=palmShapes().map(m=>{const vao=gl.createVertexArray(),vb=gl.createBuffer(),ib=gl.createBuffer();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,m.V,gl.STATIC_DRAW);
    [[0,4,0],[1,4,16],[2,3,32],[3,4,44]].forEach(([i,n,o])=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,60,o);});
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,m.I,gl.STATIC_DRAW);gl.bindVertexArray(null);return {vao,n:m.I.length,tris:m.I.length/3};});
  /* each palm: its twelve numbers for the picture card, and the box it always stays inside */
  this.list=WG.spPalms().map(p=>({x:p.x,y:p.y,z:p.z,cy:p.y+p.H*.7,d:[p.x,p.y-.1,p.z,p.yaw,p.H,p.lean,p.S,p.q,p.size,p.dry,p.ph,(p.ph-.5)*.16-.05*p.lean/p.H],
    mn:[p.x-p.lean-6.2,p.y-1,p.z-p.lean-6.2],mx:[p.x+p.lean+6.2,p.y+p.H+5,p.z+p.lean+6.2]}));
  const n=this.list.length;this.data=new Float32Array(n*12);this.at=[0,1,2,3].map(()=>new Uint16Array(n));this.buf=gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER,this.buf);gl.bufferData(gl.ARRAY_BUFFER,this.data.byteLength,gl.DYNAMIC_DRAW);};
/* one pass: the palms inside F and within maxD of e (both in the world's coordinates), sorted into their sizes by size(d),
   drawn with the program P that is in use. Returns the triangles */
PALMS.lay=function(P,F,e,maxD,size,px){
  if(!this.list)this.init();const D=this.data,at=this.at,num=[0,0,0,0],T=this.list;let k=0,tris=0;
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
PALMS.size=function(tan){const b=this.reach[budgetOn()?'mobile':'other'],k=HCSELF.k*Math.min(4,.55/Math.max(.05,tan));for(let i=0;i<3;i++)PALM_SZ.r[i]=b[i]*k;return PALM_SZ;};
/* the picture itself; also right for a mirror (its own U, with a coarser size) */
PALMS.scene=function(R,U,texs,e){if(DEVW.off.trees){this.tris=0;return 0;}const G=R.G,P=G.use(this.P);gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);G.set(P,U);G.tex(P,texs);G.uni(P,'uDrawFar',worldFar());
  if(this.t1!==APP.t){this.t0=this.t1;this.t1=APP.t;}const a=Math.abs(this.t1-this.t0)<.2?this.t0:this.t1;this.draws=0;
  G.uni(P,'uBlow',[palmWind(this.t1),this.t1,palmWind(a),a]);const tan=1/U.uProj[5];
  return this.tris=this.lay(P,frustum(toWorld(U.uVP)),e,e[1]-RO[1]>150?1e5:worldFar(),this.size(tan),2*tan/U.uRes[1]);};
/* standing on their heads in the water (src/sheet.js draws that picture first): a size smaller than in the picture itself */
PALMS.mirror=function(R,U,texs,e){if(DEVW.off.trees)return;const G=R.G,P=G.use(this.P);gl.disable(gl.CULL_FACE);G.set(P,U);G.tex(P,texs);G.uni(P,'uDrawFar',worldFar());
  G.uni(P,'uBlow',[palmWind(this.t1),this.t1,palmWind(this.t1),this.t1]);const tan=1/U.uProj[5];this.lay(P,frustum(toWorld(U.uVP)),e,worldFar(),this.size(tan*2.4),2*tan/U.uRes[1]);};
/* what the reflections in the paint see: the smallest shape, nearby only */
PALMS.probe=function(R,U,texs,e,maxD){if(DEVW.off.trees)return;const G=R.G,P=G.use(this.PP);gl.disable(gl.CULL_FACE);G.set(P,U);G.tex(P,texs);G.uni(P,'uDrawFar',worldFar());
  G.uni(P,'uBlow',[palmWind(this.t1),this.t1,palmWind(this.t1),this.t1]);this.lay(P,frustum(toWorld(U.uVP)),e,Math.min(maxD||150,150),PALM_FAR,.004);};
const PALM_FAR=()=>3;PALM_FAR.r=[0,0,0];
/* the shadow maps: k the sun's cascade 0..2, -1 the headlights'. Each map takes the size its dots can show, and no trunk
   thinner than a dot and a half of it */
const PALM_CAST=[1,2,3].map(s=>{const f=()=>s;f.r=[1e6,1e6,1e6];return f;});
PALMS.shade=function(R,VP,F,e,k,maxD){if(DEVW.off.trees)return 0;const G=R.G,P=G.use(this.PD);G.uni(P,'uVP',VP);G.uni(P,'uBlow',[palmWind(this.t1),this.t1,0,0]);
  return this.lay(P,F,e,maxD,PALM_CAST[k<0?1:k],k<0?0:1.5/(Math.hypot(VP[0],VP[4],VP[8])*(R.Q.csm||1024)));};
