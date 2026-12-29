/* SALT PAN: the ground and the water close to the lens, on the film set (src/ground.js says how it goes). Pieces, each after its //@NAME */
//@READ
/* ---- the ground near the lens, known to the millimetre: four plates, each 2.5 times as wide and as coarse as the one before, laid flat over the land (src/ground.js).
   A: height over uGdK.x, slope x and z, how light. B: pressed, crumbs, torn open, a shell or a stone. C: which way the open sky lies, how much of it is left, how deep the cut.
   E: how far the water stands over its level, and what of that is small (rims, bubbles, the wave before a tyre), foam, the blue. Z: how much of the sun's disc stands clear of the ground round about ---- */
uniform highp sampler2DArray uGdA,uGdE;uniform sampler2DArray uGdB,uGdC,uGdZ;
uniform vec4 uGdO[4],uGdM[4],uGdK;/* corner x z, 1/width, a dot; middle x z, how far from it a plate counts, and (the first) how much they count at all: from high up they fade out; (the next two) the net's own push, another one in each sub picture: a steep wall is cut at other places each time, and its steps add up to a clean edge; the height, is it on, how near squares are finer */
float gdWin(int l,vec2 X){vec2 a=abs(X-uGdM[l].xy);return 1.-smoothstep(.86,.97,max(a.x,a.y)/uGdM[l].z);}
/* what a plate says at X for a spot f wide. w: how much of the answer the plates know; the rest is left out of the sum */
/* (gdJ: a dice. From 0 on, one of the two mips is asked, more often the nearer one: over a picture's sub pictures that is the same as a mix of both, for half the work) */
float gdJ=-1.;float gdLod(float f,int l){float m=max(log2(f/uGdO[l].w),0.);return gdJ<0.?m:floor(m+gdJ);}
vec4 gdGet(highp sampler2DArray T,vec2 X,float f,out float w){vec4 o=vec4(0.);w=0.;for(int l=0;l<4;l++){float q=(1.-w)*gdWin(l,X);if(q>.002){o+=q*textureLod(T,vec3((X-uGdO[l].xy)*uGdO[l].z,l),gdLod(f,l));w+=q;}if(w>.99)break;}return o;}
/* the water at X: how far over its level, foam, the blue; and how its small part leans */
vec4 gdWat(vec2 X,float f,out float w,out vec2 s){vec4 a=gdGet(uGdE,X,f*.5,w);s=vec2(0.);if(w>.01){float d=max(f,uGdO[0].w*2.),k;s=vec2(gdGet(uGdE,X+vec2(d,0.),f*.5,k).g-gdGet(uGdE,X-vec2(d,0.),f*.5,k).g,gdGet(uGdE,X+vec2(0.,d),f*.5,k).g-gdGet(uGdE,X-vec2(0.,d),f*.5,k).g)/(2.*d);}return a;}
float gdNear(float d){return uGdK.y>.5?d*mix(uGdK.z,1.,smoothstep(5.,26.,d)):d;}
//@MARCH
/* which way it is open to the sky, as the light of the sky from there against that on a level place */
vec3 gdSky(vec3 N,vec4 c){vec3 b=normalize(N+vec3(c.x*2.-1.,0.,c.y*2.-1.)*1.3);return texture(uFLE,b).rgb/max(texture(uFLE,vec3(0.,1.,0.)).rgb,vec3(1e-6))*c.z;}
/* a grain with a flat face: one at most in a cell of 1/f metres, leaning its own way, bright only when it throws the sun into the lens. A point, never wider than a dot of the film */
float gdGlint(vec2 X,float f,vec3 n0,vec3 h,float lean,float fp){vec2 p=X*f,c=floor(p),q=vec2(h12(c+.5),h12(c.yx+71.3));float s=smoothstep(.9950,.9995,dot(normalize(n0+vec3(q.x-.5,0.,q.y-.5)*lean),h));if(s<=0.)return 0.;
  vec2 o=(p-c-.25-.5*vec2(h12(c+9.1),h12(c.yx+33.7)))/f;float r=max(.00024,fp*.60);return s*exp(-dot(o,o)/(r*r))*.00024/r;}
//@ONCE
/* ground seen at a slant: a dot of the picture lies on it as a long thin strip, and the card would look up to sixteen times along the strip. Here it looks once, somewhere along it, by dice that go all the way round
   in the many pictures that make one: together they have looked everywhere. All the pictures of the soil are asked at the same spot, as an eye would */
float gJ=.5;
vec2 strip(vec2 a,vec2 b,float n,out float l){float A=dot(a,a),B=dot(b,b),h=max(A,B);l=.5*log2(max(max(min(A,B),h/256.)*n*n,1e-12));return (A>B?a:b)*(gJ-.5);}
vec4 once(highp sampler2DArray T,vec3 u,vec2 a,vec2 b){float l;vec2 d=strip(a,b,float(textureSize(T,0).x),l);return textureLod(T,vec3(u.xy+d,u.z),l);}
vec4 once(sampler2D T,vec2 u){float l;vec2 d=strip(dFdx(u),dFdy(u),float(textureSize(T,0).x),l);return textureLod(T,u+d,l);}
#define textureGrad once
//@KEPT
uniform vec4 uKp;uniform vec3 uKpT;uniform mat4 uKpM;uniform sampler2D uKpC,uKpN;uniform highp sampler2D uKpD;
//@KEEP
  if(uFrame<0)gJ=ign(gl_FragCoord.xy,uFrame+9);
  /* the many pictures that make one follow each other by a hair's breadth. So in each of them only every other little block of dots is worked out, and the rest is taken from the one before, wherever that saw this
     very spot of the ground. The blocks take turns (which is first is drawn by lot: in rows they would be a weave in dark water), and the dice, which go all the way round in the whole row of pictures, go round in every half of it as well: what comes out in the end is the same */
  if(uKp.x>.5&&(int(fract(sin(dot(floor(gl_FragCoord.xy*vec2(.25,.5)),vec2(12.9898,78.233)))*43758.5453)*uKp.x)+int(uKp.y))%int(uKp.x)!=0){float no=1.;vec4 n=vec4(0.),c=n;ivec2 e=ivec2(uRes)-1;
    #define KPW(p) (uKp.w/(texelFetch(uKpD,p,0).r*2.-1.+uKp.z))
    #define KPS(n) ((floatBitsToUint(n.w)>>31)==1u)
    /* (only the sheet writes a zero, or less, with a minus before it.) Is it a mirror there? Then not the water is looked for but what stands in it, as far below as it is far away: that lies still, or it goes along with the truck */
    ivec2 p=ivec2(gl_FragCoord.xy);n=texelFetch(uKpN,p,0);if(KPS(n)&&n.w<-.16){vec3 v=vP-V*max(texelFetch(uKpC,p,0).a-KPW(p),0.),t=(uFLw*vec4(v.x,2.*vP.y-v.y,v.z,1.)).xyz-uFLa.xyz;if(dot(t,t)<uFLa.w*uFLa.w)v-=uKpT;
      vec4 k=uKpM*vec4(v,1.);p=ivec2((k.xy/k.w*.5+.5)*uRes);if(k.w>.05&&p.x>=0&&p.y>=0&&p.x<=e.x&&p.y<=e.y){n=texelFetch(uKpN,p,0);if(KPS(n)&&n.w<-.12&&abs(KPW(p)-vCur.w)<.06*vCur.w)no=0.;}}
    else{vec4 k=uKpM*vec4(vP,1.);p=ivec2((k.xy/k.w*.5+.5)*uRes);if(k.w>.05&&p.x>=0&&p.y>=0&&p.x<=e.x&&p.y<=e.y){n=texelFetch(uKpN,p,0);if(KPS(n)&&n.w>-.05&&abs(KPW(p)-k.w)<.004*dist+dist*3./(uProj[1][1]*uRes.y*max(V.y,.02)))no=0.;}}
    float a=no+abs(dFdx(no));a+=abs(dFdy(a));if(a==0.){oCol=texelFetch(uKpC,p,0);oNrm=n;oVel=(vCur.xy/vCur.w-vPrev.xy/vPrev.w)*.5;
      if(n.w<-.12){vec4 v=vec4(vP-V*max(oCol.a-vCur.w,0.),1.),a=uVPnj*v,b=uPrevVP*v;if(a.w>.1&&b.w>.1)oVel=(a.xy/a.w-b.xy/b.w)*.5;}return;}}
//@HIT
  /* (over an edge the next dot is far away: a dot never counts as wider than it is on level ground, or the edges get dark points of the farthest mip, and of water) */
  if(uGdK.y>.5&&dist<30.){float k=min(1.,dist*3./(uProj[1][1]*uRes.y*max(V.y,.05))/max(max(length(dx),length(dy)),1e-9));dx*=k;dy*=k;}
  /* the net is coarser than the plates: near the lens the line of sight is followed to where it really meets the ground. So every dot of a wall has its own place on the wall, and its own light */
  if(uGdK.y>.5&&vDry>-.002&&dist<18.){float c=gdNear(dist)/uPc.x,f=dist*2./(uProj[1][1]*uRes.y),a=1.8*c/max(length(V.xz),.30),w,t1=a,e1=0.;vec4 h=gdGet(uGdA,X+V.xz*a,f,w);
    if(w>.98){e1=vP.y+V.y*a-uGdK.x-h.x;if(e1>0.)for(int i=1;i<9;i++){float t=a*(1.-float(i)*.3125),e=vP.y+V.y*t-uGdK.x-gdGet(uGdA,X+V.xz*t,f,w).x;
      if(e<0.){for(int j=0;j<3;j++){float m=mix(t1,t,clamp(e1/(e1-e),.12,.88)),q=vP.y+V.y*m-uGdK.x-gdGet(uGdA,X+V.xz*m,f,w).x;if(q<0.){t=m;e=q;}else{t1=m;e1=q;}}X+=V.xz*mix(t1,t,e1/(e1-e));break;}t1=t;e1=e;}}}
//@UP
/* how far the water stands over its level here: a place that stands higher sees the mirror's picture from higher up, by twice that */
float gdUp=0.;
//@SUN
/* how much of the sun a place sees over the ground that stands between: the highest edge on the way there against the disc, so a shadow is as sharp as what throws it is near. Worked out once with the plate, not looked for with a dice
   in each sub picture: that left a comb of dots along every edge */
/*=FAR=*/
/* (what is farther than 40 dots is looked at with dots of four and more: that part is worked out for every fourth dot only, FAR, with how high it stands, how near it is and seen from how high up) */
in vec2 vT;out vec4 o;uniform highp sampler2DArray uGdA,uGdF;uniform vec4 uGdO[4],uGdM[4],uGo,uSu;uniform float uGl;/* uSu: the way to the sun over the ground, how high it stands, half its disc (angles) */
float win(int l,vec2 X){vec2 a=abs(X-uGdM[l].xy);return max(a.x,a.y)/uGdM[l].z;}
void main(){vec2 X=uGo.xy+vT*uGo.z;int l=int(uGl);float h=-9.,qh=0.,q=1.3*uGo.w;int i=0,n=44;
  #ifdef FAR
  vec4 a=textureLod(uGdA,vec3(vT,l),2.),f;if(a.w<.01){o=vec4(0.);return;}i=18;q*=30.9127;
  #else
  vec4 a=texelFetch(uGdA,ivec3(gl_FragCoord.xy,l),0),f=textureLod(uGdF,vec3(vT,l),0.);if(a.w<.01){o=vec4(1.);return;}if(f.w>.2)n=18;
  #endif
  float tn=tan(max(uSu.z-uSu.w,.01)),top=tan(min(uSu.z+uSu.w,1.5));
  for(;i<n;i++){if(q*tn>.34||h>top)break;vec2 p=X+uSu.xy*q;while(l<3&&win(l,p)>.95)l++;if(win(l,p)>.97)break;vec4 b=textureLod(uGdA,vec3((p-uGdO[l].xy)*uGdO[l].z,l),floor(max(log2(q*.11/uGdO[l].w),0.)+.5));if(b.w>.04){float e=(b.x-a.x-.12*uGo.w)/q;if(e>h){h=e;qh=1./q;}}q*=1.21;}
  #ifdef FAR
  o=vec4(max(h,-.3),qh,a.x,1.);return;
  #else
  if(n==18){f/=f.w;h=max(h,f.x+(f.z-a.x)*f.y);}
  #endif
  o=vec4(smoothstep(-1.,1.,(uSu.z-atan(h))/uSu.w));}
//@DICE
/* how wide a dot of the film is at X, and towards the rim of a plate as wide as the next one's dots: every detail fades by this one number, so that no plate ends with its detail (src/ground.js: place) */
uniform vec4 uGf[4],uGe;float tF=0.;float gdDot(vec2 X){float a=0.,k=1.;for(int l=0;l<3;l++){vec2 r=abs(X-uGf[l].xy);k*=smoothstep(.60,.82,max(r.x,r.y)/uGf[l].z);a+=k;}return max(uGe.w*length(vec3(X-uGe.xy,uGe.z)),uGf[0].w*pow(2.5,a));}
uint hs(ivec2 c,int k){uint h=uint(c.x)*0x27d4eb2du^uint(c.y)*0x165667b1u^uint(k)*0x9e3779b1u;h=(h^(h>>15))*0x85ebca6bu;return h^(h>>13);}
float hf(uint h){return float(h&0xffffu)/65535.;}
/* f cells to a metre, a power of two; it comes back after 64 m */
float vn(vec2 p,float f,int k){p*=f;vec2 i=floor(p),q=p-i,u=q*q*(3.-2.*q);ivec2 c=ivec2(i),m=ivec2(int(f*64.)-1);float a=hf(hs(c&m,k)),b=hf(hs((c+ivec2(1,0))&m,k)),d=hf(hs((c+ivec2(0,1))&m,k)),e=hf(hs((c+1)&m,k));return mix(mix(a,b,u.x),mix(d,e,u.x),u.y)-.5;}
//@TILEV
/* the tiles of a plate that are looked at */
layout(location=0) in vec2 aT;uniform float uGt;out vec2 vT;void main(){vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1);vT=(aT+q)/uGt;gl_Position=vec4(vT*2.-1.,0.,1.);}
//@TREADV
/* the tyre's tread rolled out flat: how much nearer to the axle than its outermost blocks */
layout(location=0) in vec3 aP;uniform vec3 uMn,uSz;uniform float uShift;out float vR;out vec2 vZ;
void main(){vec3 p=aP*uSz+uMn;float a=atan(p.y,p.x)/6.2831853+uShift;vR=length(p.xy);vZ=vec2(a,p.z);gl_Position=vec4(a*2.-1.,p.z/.18,1.-vR*2.,1.);}
//@TREADF
in float vR;in vec2 vZ;out vec4 o;uniform float uR;void main(){if(fwidth(vZ.x)>.2)discard;o=vec4(max(uR-vR,0.),0.,0.,1.);}
//@LUGF
/* (no model of the tyre there: the game's own print) */
in vec2 vT;out vec4 o;float lug(vec2 q){float a=abs(q.x),s=q.x>0.?.5:0.,ph=fract(q.y/.098+a*.50+s),b=smoothstep(0.,.05,ph)*(1.-smoothstep(.60,.65,ph))*smoothstep(.05,.08,a)*(1.-smoothstep(.47,.50,a)),p2=fract(q.y/.098+.3+s-a*.18);return max(b,smoothstep(0.,.05,p2)*(1.-smoothstep(.50,.55,p2))*smoothstep(.58,.62,a)*(1.-smoothstep(.99,1.03,a)));}
void main(){float z=(vT.y*2.-1.)*.18,e=max(abs(z)-.135,0.);o=vec4((1.-lug(vec2(z/.159,vT.x*2.9400)))*.013+e*e*22.+max(abs(z)-.166,0.)*9.,0.,0.,1.);}
//@TRKV
/* the band a wheel has left, seen straight from above: the places are TRAIL's own */
layout(location=0) in vec4 a0;layout(location=1) in vec4 b0;layout(location=2) in vec4 c0;layout(location=3) in vec4 a1;layout(location=4) in vec4 b1;layout(location=5) in vec4 c1;layout(location=6) in vec4 d0;layout(location=7) in vec4 d1;
uniform vec4 uGo,uK;out vec4 vA;out vec4 vB;out vec4 vC;out vec2 vW;flat out float vS,vZ;
void main(){float e=float(gl_VertexID&1),sd=float(gl_VertexID>>1)*2.-1.;vec4 a=mix(a0,a1,e),b=mix(b0,b1,e),c=mix(c0,c1,e),d=mix(d0,d1,e);float old=uK.x-a1.w;
  if(gl_InstanceID%NN==NL||c1.w<.5||old>uK.y||old<-.5){gl_Position=vec4(2.,2.,2.,1.);vA=vB=vC=vec4(0.);vW=vec2(0.);vS=vZ=0.;return;}
  float hw=c.z*(1.+.85*min(abs(d.x),1.)),x=sd*(hw+.30);vec2 q=a.xz+b.xy*x;
  /* (how far the wheel had turned: between two places it went on by about as much as it rolled) */
  vS=d0.w>50.?-1.:1.;float r=(b1.z-b0.z)/.47,t0=d0.w,dt=d1.w-t0-r;dt-=floor(dt/6.2831853+.5)*6.2831853;
  gl_Position=vec4((q-uGo.xy)/uGo.z*2.-1.,0.,1.);vA=vec4(x,clamp(uK.x-a.w,0.,uK.y),b.z,hw);vB=vec4(b.xy,float(gl_InstanceID/NN)*.731,c.z);vZ=abs(dt/max(abs(r),.01));vC=vec4(d.xyz,t0+(r+dt)*e);vW=q;}
//@TRKF
in vec4 vA;in vec4 vB;in vec4 vC;in vec2 vW;flat in float vS,vZ;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;uniform sampler2D uTear;uniform highp sampler2D uMLt,uMLs0,uTrd;uniform sampler2D uMLs1;uniform vec4 uK,uPl,uPw,uPf,uGo;
/*=DICE=*/
float band(float d,float c,float w,float s){return smoothstep(-s,s,d-c+w)-smoothstep(-s,s,d-c-w);}
void main(){float d=vA.x,t=vA.y,m=vA.z,sk=clamp(vC.x,-1.,1.),ask=abs(sk),spin=vC.y,k=1.-smoothstep(uK.y*.72,uK.y,t),fw=uGo.w;vec2 n=normalize(vB.xy+1e-5);if(k<=.003)discard;
  /* what the soil says about the middle of the track: how deep, and is it pressed at all (raked, driven over, filled: it knows) */
  vec2 c=vW-n*d,o=abs(c-uPw.xy);float in_=uPw.w>0.?1.-smoothstep(uPw.w-9.,uPw.w-2.,max(o.x,o.y)):0.;vec4 s0=textureLod(uMLt,(c-uPl.xy)*uPw.z,0.),s1=textureLod(uMLt,(c+n*vA.w*.45-uPl.xy)*uPw.z,0.),s2=textureLod(uMLt,(c-n*vA.w*.45-uPl.xy)*uPw.z,0.);
  k*=mix(1.,smoothstep(.06,.34,max(s0.b,max(s1.b,s2.b))),in_);if(k<=.003)discard;
  vec2 lu=(vW-uPl.xy)*uPl.z+uPf.xy;vec4 L0=textureLod(uMLs0,lu,0.),L1=textureLod(uMLs1,lu,0.);
  /* how well it holds together: dry sand runs, wet sand stands, mud stands steepest */
  float up=L0.x-L0.y,soft=clamp(L1.r+L1.g+L1.b+max(-L0.w,0.),0.,1.),coh=clamp(max(1.-smoothstep(.10,.34,up)*(1.-.75*soft),soft*.8),.12,1.);
  float lm=log2(max(fw,1e-5)*float(textureSize(uTear,0).x));
  #define TE(u,s) textureLod(uTear,u,max(lm+s,0.))
  vec4 e1=TE(vec2(m*.085+vB.z,vB.z*.29+.1),-3.6),e2=TE(vec2(m*.31+vB.z*.7,vB.z*.19+.6),-1.7),e3=TE(vec2(m*1.3+vB.z*.3,d*1.3+vB.z),.4),e4=TE(vec2(m,d)*4.1+vB.z*.6,2.);
  float hw=vA.w,Sd=d>0.?1.:-1.,D=mix(.010,clamp(-(s0.r*.5+s1.r*.25+s2.r*.25),0.,.30),in_);
  /* the tyre's own face, turned off on the ground. Its shoulders cut the walls. Where the soil runs, the print is soft; where the wheel spins or slides, it is drawn out along the way it went */
  float da=d+((e2.r-.5)*.016+(e3.r-.5)*.010+(e4.r-.5)*.004)*smoothstep(.5,1.,abs(d)/hw),z=da*vB.w/hw*vS,ph=(vS*(vC.w-(vS<0.?100.:0.))-1.5707963)/6.2831853,l0=max(log2(fw/.00072),mix(4.4,.4,coh)),kt=(1.-smoothstep(.10,.45,ask))*(1.-.85*smoothstep(.05,.35,vZ))*(1.-.5*spin);/* (vZ: how much faster it turned than it went) */
  vec2 u=vec2(ph,z/.36+.5);float g=textureLod(uTrd,u,l0).r,gm=(textureLod(uTrd,vec2(ph+.013,u.y),5.).r+textureLod(uTrd,vec2(ph-.021,u.y),5.).r+textureLod(uTrd,vec2(ph+.034,u.y),5.).r)/3.,ge=textureLod(uTrd,vec2(ph+.0024,u.y),l0).r;
  float g0=g;g=mix(gm,g,kt);
  float ins=1.-smoothstep(.0,.05,max(g,g0)-.012-max(D,.004))*step(.7,abs(d)/hw),lo=-D*(1.+.10*(e2.r-.5));
  /* (what the grooves leave standing: nearly all in wet ground, half of it in dry; it does not come up higher than it lay, but for a little that is squeezed) */
  float h=min(lo+g*mix(.55,.97,coh),.0025*coh*(e4.r-.2)*smoothstep(.0,.01,D));
  /* the lug that leaves takes some of the wall with it, back and up */
  h+=max(g-ge,0.)*kt*coh*.35*smoothstep(.45,.75,e3.r)*step(abs(d),hw);
  /* a sideways wheel shoves the ground out over one side and hardly any over the other; what is pushed up is lumps and crumbs */
  float ou=smoothstep(.05,.45,ask),q1=Sd>0.?e2.r*.75+e1.r*.30:TE(vec2(m*.29+vB.z+.5,.337),-1.8).r*.75+e1.r*.30,oS=sk*Sd>0.?ou:0.,H=(.002+.42*D)*smoothstep(.12,.74,q1)*(sk*Sd>0.?1.+.8*ou:1.-.7*ou);H=min(H,.07);
  /* the wall: here it stands as the shoulder cut it, there a piece has broken out of it and lies at its foot, and behind it a crack says where the next will go */
  float m1=m+Sd*17.3+vB.z*9.,nA=vn(vec2(m1,Sd*3.),4.,5),nB=vn(vec2(m1,d*2.),16.,6),nC=vn(vec2(m1,d),32.,7)+.5*vn(vec2(m1,d),64.,8),E=max(nA*1.1+nB*.55+nC*.22-.06,0.)*(.004+.95*min(D,.12))*2.2*(1.-.5*oS);
  float lx=d*Sd-hw+.012*nB+.006*nC,bt=clamp(lx/max(E,1e-4),0.,1.),brk=step(0.,lx)*step(lx,E)*smoothstep(.002,.008,E);h=mix(h,min(h,-D*(.86-.36*bt-.5*smoothstep(.70,1.,bt))+nC*.010*min(D*20.,1.)),brk);float foot=smoothstep(.006,.02,E)*(1.-smoothstep(0.,.05+E,-lx))*step(lx,E);lx-=E;
  float ck=(1.-smoothstep(.0012,.0034,abs(lx-.022-.02*nB-.012*nC)))*smoothstep(.06,.24,nA+.6*nB+.03)*coh*smoothstep(.012,.04,D);
  float lip=smoothstep(-.022,.012,lx)*(1.-smoothstep(.035+.05*oS,.115+.09*oS,lx+(e3.r-.5)*.05)),up_=H*lip*(.55+.9*e3.r);
  h=max(h,min(h,0.)+up_);h-=ck*.012;
  /* scratches the way it went, where it slid or spun */
  float scr=clamp(max(.55*spin,smoothstep(.08,.5,ask)),0.,1.)*ins;if(scr>.01){vec2 q=vec2(m*.55+vB.z,d*1.55);q.y+=(e2.r-.5)*.10;h+=(textureLod(uTear,q,max(lm+.6,0.)).a-.5)*scr*(.002+.10*D)*.6;}
  float w=min(1.,k*1.4)*band(d,0.,hw+.125+.05*oS,.06),torn=clamp(ins*clamp(g*90.,0.,1.)+smoothstep(.3,1.,lip)*.5+brk+foot*.6,0.,1.);
  o0=vec4(h,D,torn,1.)*w;o1=vec4(ins*(1.-.55*clamp(g*70.,0.,1.)*kt),max(lip*smoothstep(.001,.008,H+.004*spin),foot*.8),scr,1.)*w;}
//@HGT
/* ---- a plate's heights: the land, the soil the wheels have worked, the track, and on it the stuff itself ---- */
in vec2 vT;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;
uniform vec4 uPl,uPw,uPq,uPi;uniform vec2 uPo;uniform highp sampler2D uMLs0,uMLt,uMLd,uIsl;uniform sampler2D uMLs1,uNoi;uniform highp sampler2DArray uMat;uniform highp sampler2D uGdT,uGdU;
uniform vec4 uGo,uGr;uniform vec4 uWh[8];/* uGr: the world's own place, rolled up every 64 m, so that a millimetre is a millimetre everywhere */
/*=LAND=*/
/*=CUBIC=*/
/*=DICE=*/
/* noise as long as it is not finer than the plate */
float vf(vec2 p,float f,int k){float s=1.-smoothstep(.22,.5,tF*f);return s>0.?vn(p,f,k)*s:0.;}
/* the same, turned (3, 4, 5: so it still comes back after 64 m), f a multiple of 5: one across the other hides the squares of both */
float vr(vec2 p,float f,int k){float s=1.-smoothstep(.22,.5,tF*f);if(s<=0.)return 0.;p=vec2(p.x*.8-p.y*.6,p.x*.6+p.y*.8)*f;vec2 i=floor(p),q=p-i,u=q*q*q*(q*(q*6.-15.)+10.);int M=int(f*12.8+.5);ivec2 c=((ivec2(i)%M)+M)%M,e=(c+1)%M;return (mix(mix(hf(hs(c,k)),hf(hs(ivec2(e.x,c.y),k)),u.x),mix(hf(hs(ivec2(c.x,e.y),k)),hf(hs(e,k)),u.x),u.y)-.5)*s;}
vec4 mat_(vec2 u,float l,float w){/* a ground's picture (w metres wide) without a corner between its dots */float n=float(textureSize(uMat,0).x),c=uGo.w*n/w;if(c>1.2)return textureLod(uMat,vec3(u,l),log2(c));vec2 p=u*n-.5,i=floor(p),q=p-i,q2=q*q,q3=q2*q;vec2 w0=(1.-3.*q+3.*q2-q3)/6.,w1=(4.-6.*q2+3.*q3)/6.,w3=q3/6.,w2=1.-w0-w1-w3,a=w0+w1,b=w2+w3;vec2 A=(i-.5+w1/a)/n,B=(i+1.5+w3/b)/n;
  return (textureLod(uMat,vec3(A.x,A.y,l),0.)*a.x+textureLod(uMat,vec3(B.x,A.y,l),0.)*b.x)*a.y+(textureLod(uMat,vec3(A.x,B.y,l),0.)*a.x+textureLod(uMat,vec3(B.x,B.y,l),0.)*b.x)*b.y;}
/* small bodies strewn about, one at most in a cell of 1/f metres: x how high, y its number, z how much of it. dens: how many of the cells have one. Lumps, not balls */
vec3 lump(vec2 p,float f,int k,float dens,float sz){float fa=1.-smoothstep(.16,.34,tF*f);if(dens<=.004||fa<=0.)return vec3(0.);p=vec2(p.x*.8-p.y*.6,p.x*.6+p.y*.8)*f;/* (turned, so that its cells do not lie as the noise's do; f a multiple of 5 that comes back with the 64 m) */vec2 i=floor(p);int M=int(f*12.8+.5);ivec2 c=((ivec2(i)%M)+M)%M;uint h=hs(c,k);if(hf(h)>dens)return vec3(0.);uint h2=hs(c,k+77),h3=hs(c,k+99);float r=(.16+.20*hf(h2>>8)*hf(h2>>16))*sz;vec2 q=p-i-(.38+.24*vec2(hf(h2),hf(h3)));
  float a=hf(h3>>9)*6.28;q=vec2(q.x*cos(a)-q.y*sin(a),q.x*sin(a)+q.y*cos(a));q.x*=.72+.3*hf(h3>>4);float an=atan(q.y,q.x),e=1.+.16*sin(an*3.+a*5.)+.10*sin(an*5.+a*9.)+.05*sin(an*9.+a*3.),s=length(q)/(r*e);if(s>=1.)return vec3(0.);
  /* (broken, not rolled: three or four flat faces, and a rough skin) */
  float y=sqrt(1.-s*s);for(int j=0;j<4;j++){float b=float(j)*1.7+a*3.+hf(h2>>(j*4+1))*1.2;y=min(y,.50+.42*hf(h3>>(j*5+2))-dot(q,vec2(cos(b),sin(b)))/r*(.35+.75*hf(h>>(j*3+3))));}
  y=max(y,0.);return vec3(y*r/f*1.05*fa,hf(h3),smoothstep(1.,.85,s)*fa);}
/* the plain broken into plates. x how far to the nearest edge, y that edge's number, z is this plate the upper one there; mr: the way to the plate's middle, id: its numbers. (M: a power of two less 1, the cells that come back after 64 m) */
vec3 vor(vec2 u,int M,int k,out vec2 mr,out uint id){vec2 i0=floor(u),f=u-i0,mg=vec2(0.);float md=9.,ed=9.,sd=0.,up=1.;mr=mg;ivec2 c=ivec2(i0);
  for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){uint h=hs((c+ivec2(i,j))&M,k);vec2 r=vec2(i,j)+.15+.7*vec2(hf(h),hf(h>>15))-f;float d=dot(r,r);if(d<md){md=d;mr=r;mg=vec2(i,j);}}
  ivec2 m=(c+ivec2(mg))&M;id=hs(m,k+4);for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){if(i==0&&j==0)continue;ivec2 n=(c+ivec2(mg)+ivec2(i,j))&M;uint h=hs(n,k);vec2 r=mg+vec2(i,j)+.15+.7*vec2(hf(h),hf(h>>15))-f,q=r-mr;float e=dot(.5*(mr+r),q)*inversesqrt(dot(q,q));if(e<ed){ed=e;sd=hf(hs(m+n,k+2));up=id>hs(n,k+4)?1.:-1.;}}
  return vec3(ed,sd,up);}
/* (read by hand: between two dots the machine counts in steps of 1/255, and that is 4 cm where it bends the ground's pictures) */
vec4 noi(vec2 u){ivec2 n=textureSize(uNoi,0);vec2 p=u*vec2(n)-.5,i=floor(p),f=p-i;ivec2 a=((ivec2(i)%n)+n)%n,b=(a+1)%n;return mix(mix(texelFetch(uNoi,a,0),texelFetch(uNoi,ivec2(b.x,a.y),0),f.x),mix(texelFetch(uNoi,ivec2(a.x,b.y),0),texelFetch(uNoi,b,0),f.x),f.y);}
void main(){vec2 X=uGo.xy+vT*uGo.z,wp=X+uPo,lp=X+uGr.xy;tF=max(gdDot(X),uGo.w*.9);
  vec4 n0=noi(wp/256.),n1=noi(wp/32.+n0.xy*.7);
  vec2 q=(X-uPl.xy)*uPl.z;float e=max(abs(q.x-.5),abs(q.y-.5)),lk=uPl.w*(1.-smoothstep(.46,.49,e));vec2 ow=abs(X-uPw.xy);float wk=uPw.w>0.?1.-smoothstep(uPw.w-9.,uPw.w-1.,max(ow.x,ow.y)):0.;
  vec4 s1=vec4(0.),s0=lk<1.?spFar(X,s1):vec4(0.);
  if(lk>0.){vec2 u=q+uPf.xy+(n1.xy-.5)*3.2*uPl.z;vec4 a=textureLod(uMLs0,q+uPf.xy,0.);s1=mix(s1,textureLod(uMLs1,u,0.),lk);a.x+=clamp(cubic(uMLs0,q+uPf.xy,false).x-a.x,-.05,.05);a.w=textureLod(uMLs0,u,0.).w;s0=mix(s0,a,lk);}
  float g=s0.x,lev=s0.y;vec4 w0=vec4(0.);float rut=0.;
  if(wk>0.){vec2 w=(X-uPl.xy)*uPw.z;w0=textureLod(uMLt,w,0.);rut=cubic(uMLt,w,false).x*wk;g=mix(g,cubic(uMLd,w,false).x,wk);}
  ivec2 ip=ivec2(gl_FragCoord.xy);vec4 tk=texelFetch(uGdT,ip,0),tq=texelFetch(uGdU,ip,0);float tw=clamp(tk.a,0.,1.),D=tk.g,torn=tk.b;rut=rut*(1.-tw)+tk.r;
  float churn=w0.g*wk,press=max(w0.b*wk*(1.-tw),tq.r),up=g-lev,moist=max(1.-smoothstep(.02,.30,up),smoothstep(.45,.95,s0.z)*.85);
  /* which grounds, and how much of each: the painter's own sums (sheet_lap.glsl), so that the plates lie in its pattern */
  float cr=clamp(s0.w,0.,1.),gm=clamp(-s0.w,0.,1.),sand=s1.a,mud=s1.r+s1.g+s1.b+gm,tot=cr+sand+mud,green=max(1.-tot,0.);tot=max(tot,1.);cr/=tot;sand/=tot;mud/=tot;float sa=sand+green;
  float fl=1.-.88*clamp(press*1.1+churn*.35,0.,1.),ka=1.-.82*sand,rough_=clamp(churn*1.15*(1.-.6*tq.r)+max(rut,0.)*14.+tq.g*1.1+tq.b*.5,0.,1.)*max(wk,tw)*(1.-.7*tq.r);
  vec2 bend=(n0.zw-.5)*22.;float hd=0.,li=0.,sh=0.,crumb=0.,rdg=0.;
  if(cr>.01){vec2 u=(wp+bend)/16.;vec4 a=textureLod(uMat,vec3(u,0.),max(log2(uGo.w*float(textureSize(uMat,0).x)/16.),0.));float b=0.;for(int i=0;i<8;i++){float w=float(i)*.7854;b+=textureLod(uMat,vec3(u+vec2(cos(w),sin(w))*(i%2==0?.0009:.0017),0.),1.5).r;}rdg=b/8.;{float m=0.;for(int i=0;i<6;i++){float w=float(i)*1.0472+.3;m+=textureLod(uMat,vec3(u+vec2(cos(w),sin(w))*.0032,0.),3.).r/6.;}/* (a ridge, not a row of peaks) */rdg=m*1.12+(rdg-m)*(rdg>m?.42:.8);}{float q=mix(rdg,a.r,.45);q=.10+.40*tanh((q-.10)/.40);hd+=(q*.042-.012)*cr;}li+=a.g*cr;}
  if(mud>.01){vec4 a=mat_((wp+bend*.6)/12.8,1.,12.8);hd+=(a.r-.5)*.040*mud;li+=a.g*mud;}
  if(sa>.01){vec4 a=mat_((wp+bend*.5)/8.,2.,8.);hd+=(a.r-.5)*.016*sa;li+=a.g*sa;}
  hd*=fl;
  if(rough_>.02){vec4 a=mat_(vec2(wp.y,-wp.x)/3.7,1.,3.7),b=mat_(wp/2.3+.31,3.,2.3);hd+=((a.r-.5)*.052*ka+(b.r-.4)*.026)*rough_;li+=((a.g-.6)*.9*ka+(b.g-.5)*.7)*rough_;}
  /* ---- the stuff itself */
  float p1=vn(lp,.5,1)+.5,p2=vn(lp,2.,2)+.5,p3=vn(lp,8.,3)+.5,dry=1.-moist;
  /* sand: grains, pellets, now and then a worm's cast or a piece of shell, where the water leaves them */
  if(sa>.02){float v=vf(lp,64.,11)*.6+vr(lp,60.,19)*.6+vf(lp,128.,12)*.55+vr(lp,240.,13)*.62+vf(lp,512.,14)*.60+vr(lp,960.,15)*.46,k=sa*mix(1.,.42,press)*(.75+.5*dry);hd+=v*.0013*k;li+=(vf(lp,256.,16)*.20+vf(lp,512.,17)*.34+vf(lp,1024.,18)*.36)*k;
    vec3 b=lump(lp,30.,21,.006+.05*smoothstep(.62,.85,p2)*p1+.60*tq.g+.22*torn+.35*churn,1.),c=lump(lp+.37,60.,22,.012+.09*smoothstep(.55,.85,p2)*p1+.75*tq.g+.35*torn+.4*churn,1.),d=lump(lp+.11,120.,23,.03+.16*p3*p2+.6*tq.g+.4*torn+.4*churn,1.1);b*=1.-.8*press*(1.-torn);
    vec3 z=lump(lp+.71,15.,24,.16*tq.g*tq.g*(1.-press)+.10*torn*smoothstep(.02,.07,D),.95),e=lump(lp+.05,240.,25,.06*p3+.65*tq.g+.4*torn+.4*churn,1.15);z*=1.-.8*press;float top=max(z.x,max(b.x,c.x));
    hd+=(top*.85+d.x*.8+e.x*.8)*sa;li+=(max(b.z,c.z)*.05+(b.y-.5)*.16*b.z+(c.y-.5)*.14*c.z+(d.y-.5)*.12*d.z+(z.y-.5)*.12*z.z)*sa;crumb=max(crumb,max(z.z,max(b.z,c.z))*sa);
    /* (a worm's cast: a string of wet sand laid in coils) */
    if(up<.30&&up>-.6){float n=smoothstep(.52,.74,p1)*sa*(1.-press);vec2 u=lp*2.,i=floor(u);uint h=hs(ivec2(i)&127,31);if(hf(h)<n*.55){uint h2=hs(ivec2(i)&127,32);vec2 r=(u-i-.2-.6*vec2(hf(h2),hf(h2>>12)))*.5;float R=.011+.010*hf(h>>9),l=length(r),a=atan(r.y,r.x);if(l<R*1.3){float w=l+.0016*sin(a*3.+hf(h2>>5)*6.)+.0010*sin(a*7.),co=abs(sin((w/.0042+a/6.2831853)*3.1415926)),f=1.-smoothstep(R*.75,R*1.25,w);hd+=f*(.35*R*(1.-w*w/(R*R*1.6))+.0021*sqrt(co));li-=.10*f;crumb=max(crumb,f*.5);}}
      u=lp*4.+7.3;i=floor(u);h=hs(ivec2(i)&255,41);if(hf(h)<(.02+.10*smoothstep(.50,.80,p2))*sa){uint h2=hs(ivec2(i)&255,42);float a=hf(h2>>7)*6.28;vec2 r=(u-i-.2-.6*vec2(hf(h2),hf(h2>>12)))*.25;r=vec2(r.x*cos(a)-r.y*sin(a),r.x*sin(a)+r.y*cos(a));float R=.004+.010*hf(h>>8)*hf(h>>4),f=length(r*vec2(1.,1.25+.5*hf(h>>12)))/R;/* a fan with ribs, broken off here and there */float br=step(hf(h2>>3)*.7,.55+.5*sin(a*3.+r.x/R*2.));
        if(f<1.&&r.y>-R*(.30+.6*br)){float th=atan(r.x,r.y+R*.95),c=sqrt(1.-f*f);sh=1.;hd=max(hd,hd*.4+R*.32*c+.00045*sin(th*34.)*smoothstep(1.,.7,f));li=mix(li,1.05+.25*hf(h2>>11)-.16*sin(th*17.)*.5-.18*smoothstep(.6,1.,f),.9);}}}}
  /* mud: a wet skin over lumps; where a lug has pulled out it is torn */
  if(mud>.02){float v=vf(lp,16.,51)*1.2+vr(lp,20.,57)*.9+vf(lp,32.,52)*.7+vr(lp,60.,53)*.55,s=abs(vf(lp,32.,54))*2.,k=mud*mix(1.,.35,press*(1.-torn)),f=vf(lp,128.,55)*.8+vr(lp,240.,56)*.55+vf(lp,512.,58)*.25;hd+=(v*.0045*(.4+rough_+torn)+f*(.0010+.0026*max(torn,rough_)))*k;li+=(f*.18+v*.05)*k;
    float dn=.85*tq.g+.55*torn*smoothstep(.02,.08,D)+.8*churn*(1.-press);vec3 b=lump(lp,15.,61,dn*.55,1.),c=lump(lp+.53,30.,62,.04*p2+dn*.8,1.05),d=lump(lp+.21,60.,63,.05*p3+dn,1.1);hd+=(max(b.x,c.x*.95)+d.x*.6*(1.-b.z))*.80*k;li+=((b.y-.5)*.10*b.z+(c.y-.5)*.10*c.z)*k;crumb=max(crumb,max(b.z,c.z)*mud);}
  /* the salt's crust. The plains are nearly flat and grainy; popcorn of crystals grows along the ridges and here and there in a patch. The crust is broken into plates a hand or two wide: at an edge one
     of the two has curled up, thin, with a dark gap under it, the other lies low; and along a ridge it is broken small, the pieces shoved over one another */
  if(cr>.02){float rd=smoothstep(.22,.50,rdg),k=cr*fl;vec2 lw=lp+vec2(vf(lp,32.,86),vr(lp,30.,87))*.016;float v=vr(lw,40.,71)*.55+vf(lw,64.,88)*.45,w=vr(lw,80.,72)*.6+vf(lw,128.,89)*.4,x=vr(lw,240.,73),y=vf(lw,512.,74),z=vr(lp,960.,75),pop=smoothstep(.14,.44,(p2-.5)*.6+(p3-.5)*.6+v*.6+rd*.42)*smoothstep(.25,.60,p1*.8+rd*.7);
    hd+=(v*.0008+w*.0007+x*.0009+y*.0013+z*.0010+pop*(w*.0016+x*.0020+.0008))*k;li+=(v*.08+x*.14+y*.22+z*.26+pop*.10)*k;
    float pf=1.-smoothstep(.016,.050,tF);if(pf>0.){vec2 mr;uint id;vec2 wr=vec2(vf(lp,32.,78),vf(lp,32.,79)),ws=vec2(vr(lp,80.,95),vf(lp,64.,96));vec3 e=vor(lp*4.+vec2(vn(lp,4.,76),vn(lp,4.,77))*.9+wr*.14+ws*.030,255,81,mr,id);float ed=e.x*.25,on=smoothstep(.36,.60,p2*.55+e.y*.55)*pf*k,cw=max(.0010+.0018*p3,tF*.45),cu=1.-smoothstep(0.,.022+.030*e.y,ed);
      /* (and crystals have grown on it) */pop=max(pop,cu*on*smoothstep(.30,.62,p3*.6+v*.5+.25)*.9);hd+=(e.z>0.?cu*cu*(.0105*e.y*e.y+.0010)*(.45+1.1*(v+.5))-.0008*cu:-(1.-smoothstep(cw*.5,cw*2.2,ed))*.0085-cu*.0010)*on;li+=(e.z>0.?cu*cu*.20:-(1.-smoothstep(cw,cw*2.6,ed))*.42)*on;
      float rs=rd*pf*k*(1.-smoothstep(.010,.028,tF));if(rs>.01){e=vor(lp*16.+wr*.8+ws*.35,1023,97,mr,id);vec2 h=vec2(hf(id),hf(id>>13));float up_=hf(id>>7);hd+=((dot(-mr,h-.5)*.075+(up_-.42)*.017)*step(.22,h.x*.5+up_*.5)-(1.-smoothstep(.02,.09,e.x))*.007*e.y)*rs;li+=((up_-.5)*.16-(1.-smoothstep(.02,.08,e.x))*.20)*rs;}}
    vec3 b=lump(lp,30.,91,.10*rd+.03*pop+.5*tq.g+.3*torn,.95),c=lump(lp+.4,60.,92,.20*rd+.14*pop+.75*tq.g+.4*torn,1.),d=lump(lp+.2,120.,93,.02+.55*pop+.4*tq.g,1.15),f=lump(lp+.6,240.,94,.10+.70*pop+.4*tq.g,1.2);hd+=(max(b.x,c.x)*.85+d.x*.8+f.x*.7)*k;li+=(max(b.z,c.z)*.08+(d.y-.4)*.16*d.z+(f.y-.4)*.18*f.z)*k;crumb=max(crumb,max(b.z,c.z)*cr);}
  float y=g+rut+hd;
  /* ---- the tyres stand in it: none of it comes through the rubber */
  for(int i=0;i<4;i++){vec4 A=uWh[i*2],B=uWh[i*2+1];if(A.w<=0.)continue;vec2 r=X-A.xy;float v=dot(r,B.xy),u=dot(r,vec2(B.y,-B.x));if(abs(u)>A.w||abs(v)>B.z+.004)continue;float s=max(abs(v)-B.z+.036,0.),yb=A.z-min(sqrt(max(A.w*A.w-u*u,0.)),A.w-B.w)+s*s*34.;y=min(y,yb-uPq.z-.0015);}
  o0=vec4(y+uPq.z-uGr.z,clamp(li,.02,2.),D*tw,lev+uPq.z-uGr.z);
  /* (how steep it can stand: twice the slope, a tenth of it; a shell: 1) */float sg=(mix(1.9,4.2,moist)*sa+5.2*mud+6.5*cr)/max(sa+mud+cr,.01)+1.2*crumb;o1=vec4(press,max(crumb,tq.g),torn*tw,sh>0.?1.:clamp(sg*.1,.1,.8));}
//@REST0
/* ---- nothing stands steeper than its stuff holds. From above a wall is a single dot wide, and every dot of it would be drawn out into a hair: here each step is laid over to the slope its ground can stand at.
   lo: as high as the lowest places round it allow, up: as low as the highest ones do; the middle of both is the ground. (A place that is not made has no say) */
out vec4 o;uniform highp sampler2DArray uGdH;uniform sampler2DArray uGdN;uniform float uGl;
void main(){ivec3 p=ivec3(gl_FragCoord.xy,uGl);vec4 h=texelFetch(uGdH,p,0);float k=texelFetch(uGdN,p,0).a;o=h.y<.01?vec4(1e9,-1e9,1.,1.):vec4(h.xx,k>.9?6.:k*10.,1.);}
//@REST
out vec4 o;uniform highp sampler2D uR;uniform vec4 uGo;uniform float uSt;
void main(){ivec2 p=ivec2(gl_FragCoord.xy),z=textureSize(uR,0)-1;int s=int(uSt);vec4 a=texelFetch(uR,p,0);float d=uSt*uGo.w*a.z;
  #define T(i,j,k) {vec2 b=texelFetch(uR,clamp(p+ivec2(i,j)*s,ivec2(0),z),0).rg;a.r=min(a.r,b.r+d*k);a.g=max(a.g,b.g-d*k);}
  T(1,0,1.)T(-1,0,1.)T(0,1,1.)T(0,-1,1.)T(1,1,1.41421)T(-1,1,1.41421)T(1,-1,1.41421)T(-1,-1,1.41421)
  o=a;}
//@REST1
out vec4 o;uniform highp sampler2D uR;void main(){vec4 a=texelFetch(uR,ivec2(gl_FragCoord.xy),0);o=vec4((a.x+a.y)*.5,0.,0.,0.);}
//@WAT
/* ---- the water near the lens as a shape: the waves the game has worked out, and on them what is too small for it ---- */
in vec2 vT;out vec4 o;uniform highp sampler2DArray uGdH;uniform float uGl;uniform highp sampler2D uRp;uniform sampler2D uGdP;uniform vec4 uGo,uGr,uRq,uGc;uniform vec4 uWh[8],uWv[4];/* uRq: the worked out waves, their corner, 1/a cell, are there any; uGc: how far the foam has drifted, the clock, is there water at all */
/*=DICE=*/
float vf(vec2 p,float f,int k){float s=1.-smoothstep(.22,.5,tF*2.*f);return s>0.?vn(p,f,k)*s:0.;}
float rp(vec2 X){vec2 p=(X-uRq.xy)*uRq.z,i=floor(p),q=p-i,q2=q*q,q3=q2*q;ivec2 z=textureSize(uRp,0),c=ivec2(i);if(c.x<1||c.y<1||c.x>z.x-3||c.y>z.y-3)return 0.;vec4 wx=vec4(1.-3.*q.x+3.*q2.x-q3.x,4.-6.*q2.x+3.*q3.x,1.+3.*q.x+3.*q2.x-3.*q3.x,q3.x)/6.,wy=vec4(1.-3.*q.y+3.*q2.y-q3.y,4.-6.*q2.y+3.*q3.y,1.+3.*q.y+3.*q2.y-3.*q3.y,q3.y)/6.;float a=0.;
  for(int j=0;j<4;j++)a+=wy[j]*dot(wx,vec4(texelFetch(uRp,c+ivec2(-1,j-1),0).r,texelFetch(uRp,c+ivec2(0,j-1),0).r,texelFetch(uRp,c+ivec2(1,j-1),0).r,texelFetch(uRp,c+ivec2(2,j-1),0).r));return a;}
/* a bubble at most in a cell: a dome, its foot drawn up a little by the water's skin. It is there as long as the foam round it is thick enough for its number: so each bursts once, by itself */
vec2 bub(vec2 p,float f,int k,float dens){float fa=1.-smoothstep(.24,.40,tF*2.*f);if(dens<=.004||fa<=0.)return vec2(0.);vec2 u=vec2(p.x*.6-p.y*.8,p.x*.8+p.y*.6)*f,i=floor(u);int M=int(f*12.8+.5);ivec2 c=((ivec2(i)%M)+M)%M;uint h=hs(c,k);if(hf(h)>dens)return vec2(0.);uint h2=hs(c,k+7);float R=.10+.24*hf(h>>8)*hf(h2>>14)*hf(h>>3);vec2 q=u-i-.44-.12*vec2(hf(h2),hf(h2>>9));float s=length(q)/R;
  if(s>1.35)return vec2(0.);float y=s<1.?.62*sqrt(max(1.-s*s,0.))+.10:.10*smoothstep(1.35,1.,s);return vec2(y*R/f,smoothstep(1.12,.98,s))*fa;}
void main(){vec2 X=uGo.xy+vT*uGo.z;ivec2 ip=ivec2(gl_FragCoord.xy);vec4 a=texelFetch(uGdH,ivec3(ip*2,int(uGl)),0),pt=textureLod(uGdP,vT,0.);float d=a.w-a.x;if(uGc.w<.5||d<-.12){o=vec4(0.,0.,0.,pt.a);return;}
  tF=max(gdDot(X),uGo.w*.9);vec2 lp=X+uGr.xy,lf=X+uGc.xy;float hb=0.,sm=0.,fo=0.;if(uRq.w>.5){hb=rp(X);if(abs(hb)>.008){/* (the game's waves know no breaking: here they do not pile up over a hand, and where one stands up steep it is rough, and white along its crest) */
    float e=.05,st=length(vec2(rp(X+vec2(e,0.)),rp(X+vec2(0.,e)))-hb)/e,n1=vn(lf,4.,131),n2=vn(lf,8.,132),n3=vf(lp,16.,133),n4=vf(lp,32.,134),n5=vf(lp,64.,135),k=smoothstep(.012,.075,abs(hb))*smoothstep(.04,.35,st+.05);hb=.085*tanh(hb/.085);
    sm+=(n1*.020+n2*.015+(.25-abs(n3))*.014+(.25-abs(n4))*.007+n5*.003)*k;fo=smoothstep(.030,.075,hb+n1*.030+n2*.020)*smoothstep(.16,.42,st)*(.45+.9*(n3+.5));}}
  float ch=clamp(pt.b,0.,1.5);
  for(int i=0;i<4;i++){vec4 A=uWh[i*2],B=uWh[i*2+1],W=uWv[i];if(A.w<=0.)continue;vec2 r=X-A.xy;if(dot(r,r)>9.)continue;float up=a.w+uGr.z-A.z,dw=up+A.w;if(dw<.006||up>A.w)continue;/* (dw: how deep the tyre stands in it) */
    float c=sqrt(max(A.w*A.w-up*up,1e-4)),v=length(W.xy);vec2 g=vec2(B.y,-B.x);if(v>.05){vec2 t=W.xy/v;g=dot(t,g)<0.?-g:g;}float su=dot(r,g),sv=dot(r,B.xy),av=abs(sv)-B.z;
    /* the water's skin climbs the rubber by a hair */
    float e=length(max(vec2(abs(su)-c-.002,av-.011),0.));sm+=.0036*exp(-e/.0042)*(1.-smoothstep(.5,3.,v));
    if(v>.12&&dw>.012){float n1=vn(lp,8.,101),n2=vn(lp,16.,102),n3=vf(lp,32.,103),n4=vf(lp,64.,104),n0=vn(lp,2.,105),n5=vn(lp,4.,106),q=(n0*.7+n5*.8+n1*.6+n2*.35+n3*.25+n4*.16);
      float am=min(min(v*v*.034,dw*.40+.010),.066),x=su-c-.02,wd=.038+.75*am,side=exp(-pow(max(av+.02,0.)/(.07+.9*am),2.));
      /* before the tyre it piles up and rolls over; from the two edges a wave runs out and back; behind it a trench stands open for a moment and falls shut */
      float bow=am*max(1.+1.3*q,.1)*side*(x>0.?exp(-x*x/(wd*wd)):exp(-x*x*30.))*step(-.6*c,su);
      float be=max(c*.6-su,0.),wi=.35+.25*exp(-v*.2),ln=av-.012-be*wi*(1.+.35*n5)+(n1*.05+n2*.02)*min(be*2.,1.),ww=.030+.75*am+.12*be,arm=am*.62*max(1.+1.7*q,.05)*exp(-be/(.35+.10*v))*exp(-pow(ln/(ln>0.?ww*.7:ww*1.3),2.))*step(0.,c*.6-su+.12)*smoothstep(0.,.10,be+.05);
      float ba=max(-su-c*.55,0.),L=.05+.055*v,tr=-min(dw,.9*am+.25*dw)*exp(-pow(ba/L,2.))*smoothstep(.035,-.03,av+ba*.10+.02*n2)*step(su,-c*.55)*smoothstep(0.,.03,ba+.02),jet=am*.42*(1.-smoothstep(.20,.42,dw))*exp(-pow((ba-1.9*L)/(.8*L),2.))*exp(-pow(sv/(B.z*.55),2.))*(1.+1.6*q);
      float cap=x>0.&&v<2.4?.0016*smoothstep(.15,.4,v)*(1.-smoothstep(1.2,2.4,v))*sin(x*560./(1.+.3*n1))*exp(-x/.05)*side:0.;
      sm+=(bow+arm+tr+jet)*smoothstep(.10,.5,v)+cap;fo=max(fo,smoothstep(.8,3.,v)*clamp((bow*1.1+arm*.9+jet*1.6)/max(am,1e-3)*.62*(.45+1.7*(q+.2))+.55*smoothstep(.05,0.,abs(av+ba*.10))*smoothstep(0.,.06,ba)*exp(-ba/(L*2.)),0.,1.)*smoothstep(.01,.04,am));}}
  /* foam torn to lace, thinner and thinner; bubbles that stay when it has gone, and drift */
  /* (TRAIL's churn dies away by the second: its logarithm tells how long ago the wheel was here. Dense for a moment, then lace, after three or four seconds a last thread) */
  float age=clamp(1.04+.25*log(max(ch,1e-3)),0.,1.)*smoothstep(.012,.05,ch),th=clamp(max(age*age*(.55+.45*age),fo),0.,1.)*(1.-.45*smoothstep(.15,.7,pt.a));
  if(th>.01){float f1=vn(lf,8.,111)+.6*vn(lf,16.,112),l1=1.-2.2*abs(vn(lf+f1*.02,16.,113)),l2=1.-2.*abs(vf(lf+f1*.012,32.,114)),l3=1.-2.*abs(vf(lf,64.,115)),l4=vf(lf,128.,116)+.5*vf(lf,256.,117),y=l1*.42+l2*.30+l3*.18+l4*.30+.10+f1*.18;fo=smoothstep(1.02-th*1.05,1.22-th*.95,y)*min(1.,th*2.5);sm+=fo*(.0016+.0022*l3+.0030*l4)*(.4+.6*th);}else fo=0.;
  float bd=clamp(.55*smoothstep(.0,.45,age)+ch*.4+fo*.2,0.,1.)*(1.-.4*smoothstep(.15,.7,pt.a));if(bd>.01){vec2 b=bub(lf,15.,121,bd*.20),c=bub(lf+.31,30.,122,bd*.42),e=bub(lf+.77,60.,123,bd*.62),f=bub(lf+.13,120.,124,bd*.75);float y=max(max(b.x,c.x),max(e.x,f.x)),k=max(max(b.y,c.y),max(e.y,f.y));sm+=y;fo=mix(fo,.30+.5*fo,k*.8);}
  /* where the water ends on the ground it draws up into a thin rim, and lies thinner than its level says */
  sm+=.0011*exp(-abs(d+sm)/.0022)*step(-.004,d);
  o=vec4(clamp(hb,-.4,.4)*smoothstep(-.02,.03,d+.02)+sm,sm,fo,pt.a);}
//@FIN
in vec2 vT;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;uniform highp sampler2DArray uGdH;uniform sampler2DArray uGdN;uniform float uGl;uniform vec4 uGo;
void main(){ivec2 p=ivec2(gl_FragCoord.xy),z=textureSize(uGdH,0).xy-1;int l=int(uGl);
  #define H(x,y) texelFetch(uGdH,ivec3(clamp(p+ivec2(x,y),ivec2(0),z),l),0).r
  /* (the slope of a wall is asked of places further apart: the grains on it must not turn into stripes down it) */
  vec4 a=texelFetch(uGdH,ivec3(p,l),0);vec2 s1=vec2(H(1,0)-H(-1,0),H(0,1)-H(0,-1))/(2.*uGo.w),s3=vec2(H(3,0)-H(-3,0)+H(3,4)-H(-3,4)+H(3,-4)-H(-3,-4),H(0,3)-H(0,-3)+H(4,3)-H(4,-3)+H(-4,3)-H(-4,-3))/(18.*uGo.w);
  o0=vec4(a.x,mix(s1,s3,.9*smoothstep(.40,1.0,length(s3))),a.y);o1=texelFetch(uGdN,ivec3(p,l),0);o1.a=step(.95,o1.a);}
//@OPEN
/* how much of the sky a place sees over what stands round it, and which way most of it lies: the highest edge in each of eight ways, counted from the slope the place itself has */
in vec2 vT;out vec4 o;uniform highp sampler2DArray uGdH;uniform float uGl;uniform vec4 uGo;
void main(){ivec2 p=ivec2(gl_FragCoord.xy)*2,z=textureSize(uGdH,0).xy-1;int l=int(uGl);
  #undef H
  #define H(x,y) texelFetch(uGdH,ivec3(clamp(p+ivec2(x,y),ivec2(0),z),l),0).r
  float y=H(0,0);vec2 sl=vec2(H(3,0)-H(-3,0),H(0,3)-H(0,-3))/(6.*uGo.w),b=vec2(0.);float a=0.,cav=0.;
  for(int i=0;i<8;i++){float w=(float(i)+.5)*.7853982;vec2 d=vec2(cos(w),sin(w));float t=0.,s=dot(sl,d),r=2.2;for(int k=0;k<7;k++){vec2 q=d*r;ivec2 c=p+ivec2(round(q));if(any(lessThan(c,ivec2(0)))||any(greaterThan(c,z)))break;vec4 f=texelFetch(uGdH,ivec3(c,l),0);if(f.y<.01)break;t=max(t,(f.x-y)/(r*uGo.w)-s);r*=2.15;}
    float sn=t*t/(1.+t*t);a+=1.-sn;b-=d*sqrt(sn);}
  o=vec4(clamp(b/8.*.5+.5,0.,1.),a/8.,clamp(texelFetch(uGdH,ivec3(p,l),0).z*4.,0.,1.));}

//@SKIN
  if(gw>.002){
    /* wet mud, and the print in wet sand, have a skin that takes a little of the sky: in patches, the rest has drunk its water already */
    float wk_=gw*cover*damp*clamp(mud*(.05+.13*max(gb.r,gb.b*.6)*smoothstep(.30,.70,n1.w*.6+n1.x*.4))+sand*(.03+.45*gb.r)+cr*.05,0.,1.)*(1.-.75*gb.g);if(wk_>.01){float f=min(fres(max(dot(Nc,V),.03))*.85+.02,.18);vec3 q=normalize(reflect(-V,normalize(Nc+vec3(0.,.35,0.)))+vec3(0.,.03,0.));/* (only as much of it as the truck and the walls leave open; in a single sub picture that may be under 0, and on an edge the others do not make up for it) */col+=wk_*f*skyLit(skyDome4(q,4.5))*clamp(flOpen(vP,q),0.,1.3)*gc4.z*gc4.z;}
    /* grains of quartz, faces of salt crystals: here and there one lies so that it throws the sun into the lens; many faint, a few strong */
    if(gSunSh>.01&&fp<.004){vec2 G=GX+uPo;vec3 h=normalize(V+uSunDir);float gn=sa*cover*(1.-smoothstep(.0008,.0030,fp))*gw,gc=cr*cover*(1.-.6*damp)*(1.-smoothstep(.0012,.0040,fp))*gw,g=0.;
      if(gn>.01)g+=gn*.9*gdGlint(G,1100.,Nc,h,1.7,fp);if(gc>.01)g+=gc*(1.6*gdGlint(G,900.,Nc,h,1.5,fp)+4.5*gdGlint(G+.37,310.,Nc,h,1.9,fp));col+=uSunCol*gSunSh*g;}
    /* a wave is clear water: where it stands up you look through it at what is behind, and a low sun comes through its crest */
    float wv=clamp(gE.y/max(ew,.01),0.,.2),k=smoothstep(.004,.045,wv)*(1.-cover)*(1.-foam)*ew;if(k>.004){vec3 q=refract(-V,N,.75);q.y=abs(q.y)*.6+.03;vec4 b=skyDome4(normalize(q),3.5);float th_=exp(-wv*9.);/* (what stands behind it, a tyre, takes that light away: there the wave stays as dark as the water it comes from) */float op=clamp(dot(flOpen(vP,normalize(vec3(q.x,q.y*.4,q.z))),vec3(.3333)),0.,1.);op=smoothstep(.50,.95,op);col=mix(col,skyLit(b)*mix(vec3(.42,.66,.64),vec3(.86,.95,.93),th_)*(.40+.30*th_),k*.72*op);
      col+=uSunCol*gSunSh*k*th_*vec3(.22,.26,.23)*(.08+pow(max(dot(-V,uSunDir),0.),6.));}}
//@BLUE
    if(gw>.002&&uGw.w>0.){/* it comes out of the cut: out of what is deep, fresh and torn, and through the thin edges; what lies on top is dark against it */
      /* (held back where it is brightest, or the print drowns in it: the grooves and the torn walls shine, a pressed face has a third of that) *//* (asked a finger wide: light in mud has no cut edges) */float w_;vec4 g2=gdGet(uGdB,GX,.022,w_);g2/=max(w_,.01);float s_=(1.18-.62*smoothstep(.25,.95,mix(g2.r,gb.r,.35)))*(1.+.5*g2.b*(1.-g2.g))*(.72+1.5*(1.-gc4.z))*(.62+.42*ga.w)*(1.-.45*g2.g)*(.8+.35*smoothstep(.004,.10,gc4.w));J=mix(J,1.75*tanh(J/(1.+.50*J)*s_),gw);
      /* and falls on what stands round it, from the side it comes from */
      float h=0.;/* (from close by and from further off, turn about) */bool near_=ign(gl_FragCoord.xy,uFrame+21)<.5;{float e=near_?.035:.15,k;float a=gdGet(uGdE,GX,e,k).a,x=gdGet(uGdE,GX+vec2(e,0.),e,k).a-gdGet(uGdE,GX-vec2(e,0.),e,k).a,z=gdGet(uGdE,GX+vec2(0.,e),e,k).a-gdGet(uGdE,GX-vec2(0.,e),e,k).a;vec3 l=vec3(x,.18*a+.05,z);h+=(a+.45*length(vec2(x,z)))*max(dot(mix(vec3(0.,1.,0.),Nc,cover),l)/max(length(l),1e-4),0.)*(near_?1.1:1.5);}
      H=mix(H,h*(.35+.65*gc4.z),gw);}
//@RIM
    /* close by, what stands round a puddle or beside the wheel's trench, upside down in it: looked for in the plates along the way the mirror looks */
    if(gw>.3&&dist<14.&&cover<.99){float a=0.,l=max(length(R.xz),1e-3),y0=uPq.z+lev-uGdK.x,q=.003+gf*1.5,j=fract(ign(gl_FragCoord.xy,uFrame+11)+uFLi);vec2 d=R.xz/l;vec4 hit_=vec4(0.);float aw=0.,fw_=0.;for(int i=0;i<5;i++){float e=q*pow(2.6,float(i)+j),w,t=e*R.y/l;if(t>.30)break;vec4 b=gdGet(uGdA,GX*0.+X+d*e,max(e*.12,gf),w);float k=smoothstep(.0,.0015+e*.03,b.x-(y0+t)*w)*w;if(k>a){a=k;hit_=b;}
        /* (and the wave that stands before the tyre: water, dark against what it hides, white where it is torn) */}
      if(ew>.3&&dist<9.){float w;vec4 c=gdGet(uGdE,X+d*.28,.24,w);if(abs(c.x)+c.b*.02>.0008)for(int i=0;i<8;i++){float e=.62*(float(i)+j)/8.+.004,t=e*R.y/l;if(t>.11)break;c=gdGet(uGdE,X+d*e,max(e*.05,gf),w);float k=smoothstep(.0,.003+e*.012,c.x-gE.x-t)*w;if(k>aw){aw=k;fw_=c.b;}}}
      if(aw>.01)mir=mix(mir,vec3(.10,.15,.16)*skyFill(.6)*2.+vec3(.72,.75,.77)*fw_*fw_*(skyFill(.7)*.6+uSunCol*gSunSh*.05),aw*.85);
      if(a>.01){vec3 n=normalize(vec3(-hit_.y,1.,-hit_.z)),g=mix(cm,C_SAND*1.1,clamp(sand,0.,1.))*(.62+.62*hit_.w);g=mix(g,C_SALT,cr);mir=mix(mir,g*(uSunCol*gSunSh*.35*max(dot(n,uSunDir),0.)+skyFill(.5+.5*n.y)*.8),a);}}
//@BERMV
/* the ground round each wheel for the sun's own close map: the berm shades the tyre that stands behind it. A finger wide a square and a centimetre too low, so that it never shades itself: its small shadows are looked for in the plates */
uniform mat4 uVP;uniform vec4 uWh[8];const int N_=80;
void main(){int k=gl_InstanceID/N_;vec4 A=uWh[k*2];vec2 q=vec2(float(gl_VertexID>>1),float(gl_InstanceID%N_+(gl_VertexID&1)))/float(N_)-.5;float w;vec2 X=A.xy+q*1.5;vec4 a=gdGet(uGdA,X,.015,w);if(A.w<=0.||w<.6){gl_Position=vec4(2.,2.,2.,1.);return;}gl_Position=uVP*vec4(X.x,uGdK.x+a.x/w-.010,X.y,1.);}
