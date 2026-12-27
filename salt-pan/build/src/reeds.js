/* =====================================================================================
   THE REEDS. Two loose belts of tall thin reeds and marsh grass in ankle-deep water: the west shore of the lagoon and the
   rim of the Black Bog. Nothing else grows on the island but the palms.
   They are only for the eye: no truck feels them, and nothing here is read by the physics or asks Math.random.
   A clump is a few dozen blades, each a thin ribbon that turns its face to the lens and bends as an arc, so its own arch,
   the breeze and a truck that pushes through simply add up. The blades have a rank. How many of them stand depends on how
   wide a dot of the picture is out there: with the distance the last ranks sink into the water one by one, and those that
   stay are as wide as a dot. So nothing pops, a far belt is a few clean lines and not a hedge, and the phone draws less.
   The light is worked out at the corners and not at every dot: a blade is a dot or two wide, there is nothing to see inside.
   One picture: at most two draws (close by, farther off) and one in the water's mirror; none when no belt is near.
   ===================================================================================== */
const REEDS={
  /* where. u0,u1,v0,v1: the piece of the island (metres from its middle), deep [least, most] water in metres,
     step the grid they are shaken out of, full how much of it is covered, ring [u,v,ru,rv]: not inside that oval, so the middle stays
     an open mirror. The gaps between the patches are for driving */
  plan:[{name:'the lagoon',u0:262,u1:372,v0:-300,v1:-112,deep:[.03,.20],step:1.5,full:.30},
        {name:'the black bog',u0:-48,u1:74,v0:-262,v1:-168,deep:[.03,.20],step:1.5,full:.34,ring:[40,-215,60,30]}],
  /* nothing grows here: the way from the lagoon's landing down to the water */
  clear:[[286,-166,9],[276,-161,9],[266,-157,9]],
  /* how far they are seen, in metres; and how wide a blade counts: where a dot of the picture is wider than this, the ranks thin out */
  far:{mobile:150,other:240},fit:.009,
  list:null,P:null,buf:null,data:null,near:0,all:0,seen:-1,t0:0,t1:0,awake:0,tris:0,draws:0,off:false};
/* ---------- the shape: one clump, its blades in the order of their rank ---------- */
function reedShape(){
  const TA=Math.PI*2,dice=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;},rnd=dice(9021),P=(a,b)=>a+(b-a)*rnd(),dir=(a,l)=>[Math.cos(a)*l,Math.sin(a)*l],E=[];
  /* a blade: where its foot is, how long, how it leans and arches (angles), half its width, its rank; sub: it hangs on
     another blade at that height: [height 0..1, its length, which way, how far it droops], up: that blade's rank */
  const add=(o,rows)=>E.push(Object.assign({rows,id:rnd()*.98},o));
  const S=11,G=17;
  for(let i=0;i<S;i++){const r=.44*Math.sqrt((i*7%S+.4)/S),b=i*2.4+rnd()*.7,a=b+P(-.8,.8),k=(i+.3)/S*.92,s={r:dir(b,r),h:P(1.75,2.5)*(1-.18*r),lean:dir(a,P(.01,.06)+r*.10),arch:dir(a+P(-.9,.9),P(.04,.20)),w:P(.0030,.0042),kind:1,rank:k,up:k};add(s,4);
    /* the plume: a few soft strands that fall to one side; the first is there as long as the reed is */
    const side=rnd()*TA;if(i%5!==4)for(let j=0;j<4;j++)add(Object.assign({},s,{sub:[.990-.040*j,P(.24,.34)-.02*j,side+P(-.6,.6),P(.30,.90)],w:P(.0048,.0078),kind:2,rank:j?Math.min(.985,.40+.15*j+k*.25):k}),2);
    /* two or three leaves on the reed itself */
    for(let j=0;j<3;j++)add(Object.assign({},s,{sub:[P(.34,.80),P(.34,.62),rnd()*TA,P(.7,1.5)],w:P(.0060,.0090),kind:3,rank:Math.min(.985,Math.max(k*1.05,.16+.27*j+.2*rnd()))}),4);}
  for(let i=0;i<G;i++){const r=.46*Math.sqrt(rnd()),b=rnd()*TA,a=b+P(-.9,.9),k=Math.min(.97,(i+.65)/G);add({r:dir(b,r),h:P(.75,1.75)*(1-.2*r),lean:dir(a,P(.03,.14)+r*.14),arch:dir(a+P(-.4,.4),P(.45,1.25)),w:P(.0045,.0070),kind:0,rank:k,up:k},4);}
  E.sort((a,b)=>a.rank-b.rank);
  const V=[],fine=[],thin=[],upF=[],upT=[];let nv=0;
  for(const e of E){const R=e.rows,q=e.sub||[0,0,0,0],b=nv,blunt=e.kind===1;
    for(let j=0;j<=R;j++)for(const s of j<R||blunt?[-1,1]:[0]){V.push(e.r[0],e.r[1],e.h,j/R,e.lean[0],e.lean[1],e.arch[0],e.arch[1],e.w,s,e.rank,e.kind+e.id,q[0],q[1],q[2],q[3],e.up);nv++;}
    /* all the rows, and for farther off only every other one */
    for(const [I,d] of [[fine,1],[thin,R/2]])for(let j=0;j<R;j+=d){const a=b+j*2,c=b+(j+d)*2;I.push(a,a+1,c);if(j+d<R||blunt)I.push(a+1,c+1,c);}
    upF.push(fine.length);upT.push(thin.length);}
  return {V:new Float32Array(V),I:new Uint16Array(fine.concat(thin)),start:fine.length,ranks:E.map(e=>e.rank),upF,upT};}
/* ---------- the programs ---------- */
const REED_VS=`
layout(location=0) in vec4 a0;layout(location=1) in vec4 a1;layout(location=2) in vec4 a2;layout(location=3) in vec4 a3;layout(location=4) in float a4;
/* iP: the foot and the turn; iQ: size, its own number, how much of it is reed (0 only grass), nothing; iW: how far a truck has bent it, now and in the picture before */
layout(location=5) in vec4 iP;layout(location=6) in vec4 iQ;layout(location=7) in vec4 iW;
uniform vec3 uRO;uniform vec4 uBlow;uniform vec4 uReed;
out vec3 vCol;out vec3 vN;out float vS;out vec4 vCur;out vec4 vPrev;
/* the way a blade points once it has turned by the angles a */
vec3 way(vec2 a){float l=length(a);if(l>1.6){a*=1.6/l;l=1.6;}return vec3(a*(l>1e-3?sin(l)/l:1.),cos(l)).xzy;}
float stay(float rank,float det){return 1.-smoothstep(det*.78,det,rank);}
/* a corner of the ribbon's middle line and the way it runs there, in the breeze b (strength, clock) and bent over by w */
void blade(vec2 b,vec2 w,float hp,float ln,vec2 lean,vec2 arch,vec2 root,out vec3 p,out vec3 t){
  float kind=floor(a2.w),di=fract(a2.w),sub=step(1.5,kind),v=mix(a0.w,a3.x,sub),k=min(length(w)/1.5,1.);
  /* the breeze runs over the belt in slow waves; each blade answers a little differently */
  float x=dot(iP.xz,uReed.zw),q=x*.42-b.y*1.55+iQ.y*1.7;
  vec2 g=uReed.zw*b.x*(.10+.13*sin(q)+.05*sin(q*2.3+1.))+vec2(sin(b.y*(2.1+di*1.6)+di*40.),cos(b.y*(1.7+di)+di*23.))*.030*(.4+b.x);
  g*=kind>.5?.75:1.25;vec2 base=(lean+g*.3)*(1.-.8*k)+w*.88,turn=(arch+g)*(1.-.8*k)+w*.2*(.6+.8*di);
  p=(way(base)+4.*way(base+turn*v*.5)+way(base+turn*v))*(hp*v/6.);t=way(base+turn*v);
  if(sub>.5){float c=a3.z+iP.w;vec2 d=normalize(vec2(cos(c),-sin(c))*.6+uReed.zw*(.35+b.x)+w*.8);float s=a0.w,an=.35+a3.w*(.3+s)+g.x*2.;
    vec3 f=vec3(d*sin(an),cos(an)).xzy;p+=(normalize(t+.001)*.35+f)*(ln*s*.78);t=f;}
  p.xz+=root;p*=iQ.x;p.y=max(p.y,.02*iQ.x);}
void main(){
  vec3 P0=iP.xyz-uRO;float d=max(distance(P0+vec3(0.,1.,0.),uCam),.3),dot1=uReed.x*d;
  /* how many ranks stand: enough to keep the clump's weight when each is a dot wide */
  float det=clamp(pow(uReed.y/dot1,.85),.035,1.03),kind=floor(a2.w),di=fract(a2.w),leaf=kind<.5?1.:0.;
  float hp=a0.z*stay(a4,det)*mix(iQ.z,mix(.62,.80,iQ.z),leaf)*(.74+.42*fract(di*7.7+iQ.y*5.3)),ln=a3.y*stay(a2.z,det)*(kind<2.5?iQ.z:.4+.6*iQ.z);
  float c=cos(iP.w),s=sin(iP.w);mat2 T=mat2(c,-s,s,c);vec2 lean=T*a1.xy,arch=T*a1.zw,root=T*a0.xy;
  vec3 p,t,o,t2;blade(uBlow.xy,iW.xy,hp,ln,lean,arch,root,p,t);blade(uBlow.zw,iW.zw,hp,ln,lean,arch,root,o,t2);p+=P0;o+=P0;
  vec3 V=uCam-p;float vd=max(length(V),.05);V/=vd;vec3 e=cross(t,V);float l=length(e);e=l>1e-3?e/l:vec3(1.,0.,0.);
  /* each blade has a flat side of its own: seen from its edge it is narrower, and it takes the light its own way */
  float ya=di*6.283+iQ.y*6.283,v=a0.w;vec3 own=normalize(cross(t,vec3(cos(ya),.2,sin(ya)))+vec3(0.,1e-3,0.));if(dot(own,V)<0.)own=-own;
  float prof=kind<.5?(1.-v*v*.9)*(.55+.45*smoothstep(0.,.2,v)):kind<1.5?1.-.5*v:kind<2.5?.35+1.3*v*(1.-.4*v):.5+1.2*v*(1.-v);
  float w=a2.x*iQ.x*prof*(kind>.5&&kind<2.5?1.:.35+.65*abs(dot(own,V)))/sqrt(max(det,.45)),up=hp*(kind>1.5?ln*8.:1.);
  /* (right before the lens they grow thin and are gone: nobody wants a leaf over the whole picture) */
  w=max(w,dot1*.30)*smoothstep(0.,.05,up)*smoothstep(.3,1.2,vd);p+=e*a2.y*w;o+=e*a2.y*w;
  /* the colours: green, olive and straw side by side, dark and wet at the foot, the plumes a dusty mauve brown */
  float y=max(p.y-iP.y+uRO.y,0.),ra=fract(di*7.13+iQ.y*3.),rb=fract(di*13.7+iQ.y);
  vec3 a=mix(vec3(.118,.148,.052),vec3(.178,.176,.068),ra);a=mix(a,vec3(.320,.250,.112),smoothstep(.62,.95,rb)*.9);
  if(kind<.5)a=mix(a,vec3(.26,.20,.09),smoothstep(.55,1.,v)*.6*ra);
  else if(kind<1.5)a=mix(vec3(.165,.160,.070),vec3(.290,.230,.122),rb);
  else if(kind<2.5)a=mix(vec3(.215,.150,.122),vec3(.300,.225,.165),ra);
  a*=mix(.55,1.,smoothstep(.02,.35,y));
  /* the light. ao: down among the others it is darker */
  float ao=mix(.48,1.,smoothstep(.0,1.3,y))*mix(.75,1.,di);
  /* (under the moon there is hardly any colour; what the lamps hit keeps its own) */
  vec3 tint=a;a=mix(vec3(lum(a))*vec3(.52,.58,.78),a,smoothstep(.4,3.,lum(uSunCol)+lum(uSkyHor)*4.));vec3 thru=a*vec3(1.25,1.1,.6)*(kind>.5&&kind<1.5?.35:1.);
  vec3 col=mix(uAmbDn,uAmbUp,own.y*.5+.55)*a*ao;
  if(dot(uSunCol,uSunCol)>1e-6){float sh=1.;
    if(uCSMOn>0.){int k=vd<uCSMS.x?0:vd<uCSMS.y?1:2;vec3 m=(uCSMM[k]*vec4(p+uSunDir*.1,1.)).xyz*.5+.5;
      if(vd<uCSMS.z&&all(greaterThan(m,vec3(.002)))&&all(lessThan(m,vec3(.998)))){m.z-=.0004;sh=k==0?textureLod(uCSM0,m,0.):k==1?textureLod(uCSM1,m,0.):textureLod(uCSM2,m,0.);if(k==2)sh=mix(sh,1.,smoothstep(uCSMS.z*.8,uCSMS.z,vd));sh=mix(1.,sh,uShK);}}
    float n=dot(own,uSunDir),b=saturate(-dot(V,uSunDir));col+=uSunCol*ao*(sh*((a*max(n,0.)+thru*max(-n,0.))*(1./PI)+thru*.10*b*b*b*b)+a*max(uSunDir.y,0.)*.50);}
  /* the lamps: thin things send their light every way, a little more straight on */
  for(int i=0;i<uNDyn;i++){vec4 A=uDyn[i*3],B=uDyn[i*3+1],C=uDyn[i*3+2];vec3 q=A.xyz-p;float d2=dot(q,q);if(d2>A.w*A.w)continue;q*=inversesqrt(d2);float f=falloff(d2,A.w);if(int(B.w+.5)==1)f*=smoothstep(C.w,C.w+.12,-dot(q,C.xyz));col+=B.rgb*f*tint*.13;}
  if(uHL[0].w>0.){vec3 q=(uHL[0].xyz+uHL[1].xyz)*.5-p;float d2=dot(q,q);if(d2<uHL[4].w*uHL[4].w){q*=inversesqrt(d2);col+=uHL[4].rgb*2.*uHL[0].w*beam(-q,uHL[2].xyz,uHL[3].xyz,cross(uHL[3].xyz,uHL[2].xyz),uHL[1].w)*falloff(max(d2,4.),uHL[4].w)*tint*vec3(1.1,.95,1.05)*.105*mix(.6,1.,ao);}}
  /* the land's own haze, which begins at 160 m */
  float far=max(vd-160.,0.);if(far>0.)col=mix(col,fogFar(-V,vd),1.-exp(-uFogDen*far));
  vCol=min(col,vec3(6e4));vN=own;vS=a2.y;vCur=uVPnj*vec4(p,1.);vPrev=uPrevVP*vec4(o,1.);gl_Position=uVP*vec4(p,1.);
}`;
const REED_FS=`
in vec3 vCol;in vec3 vN;in float vS;in vec4 vCur;in vec4 vPrev;
layout(location=0) out vec4 oCol;layout(location=1) out vec4 oNrm;layout(location=2) out vec2 oVel;
void main(){
  /* close by a blade is folded along its middle: one half lies a little more in the light */
  float k=1.-smoothstep(.2,.9,fwidth(vS)),a=abs(vN.x)+abs(vN.y)+abs(vN.z);vec3 n=vN/max(a,1e-4);
  oCol=vec4(vCol*(1.+k*(.30*smoothstep(-.12,.12,vS)-.15-.12*(1.-smoothstep(0.,.25,abs(vS))))),clamp(vCur.w,0.,59000.));
  oNrm=vec4(n.z>=0.?n.xy:(1.-abs(n.yx))*vec2(n.x>=0.?1.:-1.,n.y>=0.?1.:-1.),.9,0.);oVel=(vCur.xy/vCur.w-vPrev.xy/vPrev.w)*.5;
}`;
REEDS.programs=function(defs){const old=[this.P];this.P=R.G.program('reeds',rutShaders().LITFN+REED_VS,REED_FS,defs);landDrop(old);};
/* ---------- where they stand ---------- */
REEDS.init=function(){
  const m=reedShape(),A=WG.mlA,o={},L=[],hs=(i,j,k)=>{let h=Math.imul(i,73856093)^Math.imul(j,19349663)^Math.imul(k,83492791);h=Math.imul(h^h>>>13,0x85EBCA6B);h=Math.imul(h^h>>>16,0xC2B2AE35);return((h^h>>>15)>>>0)/4294967296;};
  const nz=(x,y,k)=>{const i=Math.floor(x),j=Math.floor(y),f=x-i,g=y-j,a=f*f*(3-2*f),b=g*g*(3-2*g);return(hs(i,j,k)*(1-a)+hs(i+1,j,k)*a)*(1-b)+(hs(i,j+1,k)*(1-a)+hs(i+1,j+1,k)*a)*b;};
  this.belts=this.plan.map((b,n)=>{const from=L.length,bx={x0:1e9,x1:-1e9,z0:1e9,z1:-1e9};
    for(let i=0;b.u0+i*b.step<b.u1;i++)for(let j=0;b.v0+j*b.step<b.v1;j++){const u=b.u0+(i+(hs(i,j,1+n)-.5)*1.3)*b.step,v=b.v0+(j+(hs(i,j,11+n)-.5)*1.3)*b.step;
      /* patches of six to twelve metres with open water between them, thinner toward their edges */
      const p=.72*nz(u/13+9,v/13,21+n)+.28*nz(u/4.5,v/4.5+7,31+n)+.5*(b.full-.5),in1=Math.min(1,Math.max(0,(p-.5)/.12));if(hs(i,j,41+n)>=in1)continue;
      if(b.ring&&Math.hypot((u-b.ring[0])/b.ring[2],(v-b.ring[1])/b.ring[3])<1)continue;
      if(this.clear.some(c=>Math.hypot(u-c[0],v-c[1])<c[2]))continue;
      const z=WG.mlZone(u,v,o),d=z.wl-z.h;if(z.wl<-90||d<b.deep[0]||d>b.deep[1]||z.trail<4)continue;
      const x=A.x+u,w=A.z+v,r=hs(i,j,51+n),reed=in1*.75+.45*hs(i,j,61+n)>.62?.72+.28*hs(i,j,71+n):0;
      L.push([x,WG.mlLevel()+z.wl-.05,w,r*6.283,(reed?.92+.26*hs(i,j,81+n):.62+.34*hs(i,j,81+n)),hs(i,j,91+n),reed,hs(i,j,101+n)]);
      bx.x0=Math.min(bx.x0,x);bx.x1=Math.max(bx.x1,x);bx.z0=Math.min(bx.z0,w);bx.z1=Math.max(bx.z1,w);}
    return Object.assign(bx,{from,to:L.length});});
  const n=L.length;this.list=L;this.m=m;this.data=new Float32Array(n*12);this.at=[new Uint16Array(n),new Uint16Array(n)];this.size=new Float32Array(n);this.st=new Float32Array(n*6);
  /* the shape once, and the clumps of one picture one after the other */
  this.vao=gl.createVertexArray();gl.bindVertexArray(this.vao);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,m.V,gl.STATIC_DRAW);
  [[0,4,0],[1,4,16],[2,4,32],[3,4,48],[4,1,64]].forEach(([i,k,at])=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,k,gl.FLOAT,false,68,at);});
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,m.I,gl.STATIC_DRAW);
  this.buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,this.buf);gl.bufferData(gl.ARRAY_BUFFER,this.data.byteLength,gl.DYNAMIC_DRAW);for(let i=5;i<8;i++){gl.enableVertexAttribArray(i);gl.vertexAttribDivisor(i,1);}gl.bindVertexArray(null);};
/* ---------- a truck that pushes through ----------
   st: six numbers a clump: how far it is bent (an angle, as a direction on the ground), how fast that changes, and how far it
   was bent in the picture before. Under and before the bumper it is pressed over, beside the truck it gives way, then it
   springs back through the upright and comes to rest */
const REED_ON=[null,null];
REEDS.bend=function(dt){const st=this.st,T=REED_ON;T[0]=GAME.car;T[1]=MLR.other!==T[0]?MLR.other:null;let awake=0;
  for(const b of this.belts){let by=0;for(const t of T)if(t&&t.p[0]>b.x0-7&&t.p[0]<b.x1+7&&t.p[2]>b.z0-7&&t.p[2]<b.z1+7)by=1;if(!by&&!b.awake)continue;b.awake=0;
    for(let i=b.from;i<b.to;i++){const c=this.list[i],k=i*6;let gx=0,gz=0,on=0;
      if(by)for(const t of T){if(!t)continue;const dx=c[0]-t.p[0],dz=c[2]-t.p[2];if(dx*dx+dz*dz>42)continue;
        const q=t.q;let fx=1-2*(q[1]*q[1]+q[2]*q[2]),fz=2*(q[0]*q[2]-q[3]*q[1]);const fl=Math.hypot(fx,fz)||1;fx/=fl;fz/=fl;
        /* (felt a little ahead of a moving truck: the bend must be there when the bumper is) */
        const go=t.v[0]*fx+t.v[2]*fz,sp=Math.hypot(t.v[0],t.v[2]),a=dx*fx+dz*fz-go*.045,s=-dx*fz+dz*fx,La=2.3+Math.abs(go)*.045,Ls=.95,qa=a/La,qs=s/Ls,pen=Math.min(La-Math.abs(a),Ls-Math.abs(s));
        if(pen<-3)continue;const pr=Math.min(1,Math.max(0,(pen+.32)/1.0)),press=1.5*pr*pr*(3-2*pr),dr=Math.min(1,Math.max(0,(pen+3)/2.7)),draft=.34*Math.min(1,sp/14)*dr*dr*(1-pr);
        /* which way: out of the truck's outline (the end that drives away from it does not push), and more and more the way it drives */
        const oa=qa*qa*qa/La*(a*go<0?1-Math.min(1,Math.abs(go)/3):1),os=qs*qs*qs/Ls;let ox=fx*oa-fz*os,oz=fz*oa+fx*os;const ol=Math.hypot(ox,oz)+.02;ox/=ol;oz/=ol;const m=Math.min(1,sp/3)*(.4+1.4*pr);if(sp>.05){ox+=t.v[0]/sp*m;oz+=t.v[2]/sp*m;}const l=Math.hypot(ox,oz)+.05,f=(press+draft)/l;gx+=ox*f;gz+=oz*f;on=Math.max(on,pr);}
      st[k+4]=st[k];st[k+5]=st[k+1];
      /* pushed over it follows at once; let go it comes back in its own time */
      const g=Math.hypot(gx,gz),p=g>1e-3?Math.min(1,Math.max(0,(g-(st[k]*gx+st[k+1]*gz)/g)/.12))*Math.min(1,on*2):0,w=4.6+19*p,z=2*w*(.34+.58*p),n=Math.max(1,Math.ceil(dt*120)),h=dt/n;
      if(g<1e-3&&Math.abs(st[k])+Math.abs(st[k+1])+Math.abs(st[k+2])+Math.abs(st[k+3])<.002){for(let j=0;j<6;j++)st[k+j]=0;continue;}
      for(let j=0;j<n;j++){st[k+2]+=((gx-st[k])*w*w-st[k+2]*z)*h;st[k+3]+=((gz-st[k+1])*w*w-st[k+3]*z)*h;st[k]+=st[k+2]*h;st[k+1]+=st[k+3]*h;}
      b.awake=1;awake++;}}
  this.awake=awake;};
/* ---------- once a picture: who is in sight, and the numbers for the card ---------- */
REEDS.gather=function(){
  if(this.seen===R.frameN)return this.all;this.seen=R.frameN;this.all=this.near=0;if(!this.list)this.init();
  this.t0=this.t1;this.t1=APP.t;const dt=Math.min(.1,Math.max(0,this.t1-this.t0));if(dt>0)this.bend(dt);
  const U=R.U,ex=U.uCam[0]+RO[0],ez=U.uCam[2]+RO[2],F=frustum(toWorld(U.uVP)),tan=1/U.uProj[5],far=(budgetOn()?this.far.mobile:this.far.other)*HCSELF.k*Math.min(4,.55/Math.max(.05,tan));
  /* mid: how far the finer rows are worth it */
  const px=2*tan/U.uRes[1],mid=this.fit/px*2.2,D=this.data,at=this.at,Q=this.size,L=this.list,st=this.st,ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x);};let a=0,c=0;this.min=1e9;
  for(const b of this.belts){if(Math.hypot(Math.max(b.x0-ex,0,ex-b.x1),Math.max(b.z0-ez,0,ez-b.z1))>far)continue;
    for(let i=b.from;i<b.to;i++){const p=L[i],d=Math.hypot(p[0]-ex,p[2]-ez);
      /* the belt ends softly; and far off whole clumps go too, some sooner than others, or the last blades of many would stand like a comb */
      const keep=Math.min(1.4,Math.max(.25,Math.pow(.05/(px*Math.max(1,d)),.7))),q=(1-ss(far*(.78-.12*p[5]),far*(1-.12*p[5]),d))*ss(0,.25*keep,keep-p[7]);if(q<.02)continue;
      /* (sideways and ahead only: one that is over the picture's edge may still stand in the water below it) */
      let s=1;for(let j=0;j<5;j++){if(j===2||j===3)continue;const f=F[j];if(f[0]*p[0]+f[1]*p[1]+f[2]*p[2]+f[3]<-2.6){s=0;break;}}if(!s)continue;
      Q[i]=q;if(d<mid)at[0][a++]=i;else at[1][c++]=i;if(d<this.min)this.min=d;}}
  const n=a+c;for(let j=0;j<n;j++){const i=j<a?at[0][j]:at[1][j-a],p=L[i],k=i*6,e=j*12;
    D[e]=p[0];D[e+1]=p[1];D[e+2]=p[2];D[e+3]=p[3];D[e+4]=p[4]*Q[i];D[e+5]=p[5];D[e+6]=p[6];D[e+7]=0;D[e+8]=st[k];D[e+9]=st[k+1];D[e+10]=st[k+4];D[e+11]=st[k+5];}
  if(n){gl.bindBuffer(gl.ARRAY_BUFFER,this.buf);gl.bufferSubData(gl.ARRAY_BUFFER,0,D,0,n*12);}
  this.mid=mid;this.near=a;return this.all=n;};
/* how many of the sorted blades can still stand at that distance (the same sum as in the program) */
REEDS.count=function(d,px,up){const m=this.m,det=Math.min(1.03,Math.max(.035,Math.pow(this.fit/(px*Math.max(.3,d)),.85)));let n=0;while(n<m.ranks.length&&m.ranks[n]<det)n++;return n?up[n-1]:0;};
REEDS.draw=function(U,from,n,fine,d){if(!n)return 0;const m=this.m,px=2/U.uProj[5]/U.uRes[1],k=this.count(d,px,fine?m.upF:m.upT);if(!k)return 0;
  gl.bindVertexArray(this.vao);gl.bindBuffer(gl.ARRAY_BUFFER,this.buf);for(let j=0;j<3;j++)gl.vertexAttribPointer(5+j,4,gl.FLOAT,false,48,from*48+j*16);
  gl.drawElementsInstanced(gl.TRIANGLES,k,gl.UNSIGNED_SHORT,fine?0:m.start*2,n);gl.bindVertexArray(null);GLC.n++;this.draws++;return k/3*n;};
REEDS.use=function(U,texs){const G=R.G,P=G.use(this.P),a=Math.abs(this.t1-this.t0)<.2?this.t0:this.t1;gl.enable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);G.set(P,U);G.tex(P,texs);
  G.uni(P,'uRO',RO);G.uni(P,'uBlow',[palmWind(this.t1),this.t1,palmWind(a),a]);G.uni(P,'uReed',[2/U.uProj[5]/U.uRes[1],this.fit,.83,.56]);};
/* the picture itself */
REEDS.scene=function(U,texs){this.draws=this.tris=0;if(this.off||DEVW.off.trees||!GAME.car||!this.gather())return 0;this.use(U,texs);
  return this.tris=this.draw(U,0,this.near,true,this.min)+this.draw(U,this.near,this.all-this.near,false,this.mid);};
/* and on their heads in the water, the simpler blades only */
REEDS.mirror=function(U,texs){if(this.off||DEVW.off.trees||!GAME.car||!this.gather())return;this.use(U,texs);this.draw(U,0,this.all,false,this.min);};
/* they are drawn wherever the palms are */
{const p=PALMS.programs,s=PALMS.scene,m=PALMS.mirror;
PALMS.programs=function(h){p.call(this,h);REEDS.programs(h);};
PALMS.scene=function(R,U,texs,e){return s.call(this,R,U,texs,e)+REEDS.scene(U,texs);};
PALMS.mirror=function(R,U,texs,e){m.call(this,R,U,texs,e);REEDS.mirror(U,texs);};}
