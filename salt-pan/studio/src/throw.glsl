/* ================= SALT PAN: SPRAY, DUST AND MUD ON THE FILM SET (src/throw.js) ================= */
//@COMMON
uniform mat4 uM,uM1;uniform vec3 uOff,uRt,uUp,uGlo,uMud;uniform vec4 uTh;/* seconds since the picture's first moment, since the last sub picture; dots for a metre at one metre; the water */uniform vec2 uPix;uniform float uGn,uWh,uSt;
uniform highp sampler2D uDepth;uniform highp sampler3D uVol,uLoc,uNz;uniform vec4 uCu;uniform vec3 uVo,uVs,uLs,uDst;uniform float uAir,uMd;
float linz(float d){return uNear*uFar/(uFar+uNear-(d*2.-1.)*(uFar-uNear))*2.;}
/* how a small ball of water sends light on, m 1: straight on. (The sum over all directions is 1; close to what the rays through a ball of water do) */
float hgw(float m){const float g=.66,h=.88;return .0796*(.72*(1.-g*g)/pow(1.+g*g-2.*g*m,1.5)+.28*(1.-h*h)/pow(1.+h*h-2.*h*m,1.5));}
/* is the sun there */
float sunIn(vec3 P){vec4 q=uFLn*vec4(P,1.);vec3 p=q.xyz*.5+.5;if(any(lessThan(p.xy,vec2(.002)))||any(greaterThan(p.xy,vec2(.998))))return 1.;return textureLod(uFLN,vec3(p.xy,min(p.z,.99999)-uFLt.z),0.);}
/* the head lamps, straight through it and round about */
vec3 lampIn(vec3 P,vec3 D){if(uHL[0].w<=0.)return vec3(0.);vec3 F=uHL[2].xyz,R=uHL[3].xyz,U=cross(R,F),c=vec3(0.);float g=uHL[4].w;if(dot(P-uHL[0].xyz,F)<0.)return c;for(int i=0;i<2;i++){vec3 v=uHL[i].xyz-P;float d=dot(v,v);if(d>g*g)continue;vec3 L=v*inversesqrt(d);float b=beam(-L,F,R,U,uHL[1].w);if(b>0.)c+=uHL[4].rgb*b*falloff(d,g)*(hgw(dot(D,L))+.05);}return c*uHL[0].w;}
/* all that shines on a small drop at P, seen along D (away from the lens): the sun through it, the sun that all the others hand on, the sky and the ground behind it */
vec3 dropLight(vec3 P,vec3 D,float sun,float sky,float own){vec3 up=texture(uFLE,vec3(0.,1.,0.)).rgb,dn=texture(uFLE,vec3(0.,-1.,0.)).rgb;float v=sunIn(P),mu=dot(D,uSunDir);
  vec3 through=skyDome(normalize(vec3(D.x,abs(D.y)*.8+.05,D.z)),6.);
  /* (the straight light dims fast, what one hands on to the other far less: white water is never black inside) */return uSunCol*(v*sun*hgw(mu)*(.6+.8*own)+(.10+.90*v)*pow(sun,.45)*.21*uWh)+(up*.40+dn*.26+through*.45)*(.30+.70*sky)+lampIn(P,D);}
/* a grain: light and dark side in one, a little of the sun through its edge */
vec3 grainLight(vec3 P,vec3 D,float sun,float sky,float own,vec3 c){float mu=dot(D,uSunDir);vec3 up=texture(uFLE,vec3(0.,1.,0.)).rgb,dn=texture(uFLE,vec3(0.,-1.,0.)).rgb;return c*(.7+.6*own)*(uSunCol*sunIn(P)*sun*(.3183*(.30+.35*(1.-mu)*.5)+.10*hgw(mu))+(up*.6+dn*.4)*sky*.8);}
vec3 near_(vec3 P){return uAir>.5?textureLod(uLoc,(P-uVo)*uLs,0.).rgb:vec3(0.);}
/* what is seen in the direction v from a drop or a torn edge: the picture as it stands behind, where that is in it, else the sky, or the water with the sky in it */
uniform sampler2D uSc;vec3 seen(vec3 v,float lod){vec3 o=v.y>0.?skyDome(v,3.):mix(skyDome(normalize(vec3(v.x,-v.y*.7+.02,v.z)),5.)*.38,uFogCol+uFogAmb,.12);vec4 h=uM*vec4(uCam+v*7.,1.);if(h.w<.2)return o;vec2 q=h.xy/h.w*.5+.5,e=smoothstep(vec2(-.02),vec2(.05),q)*(1.-smoothstep(vec2(.95),vec2(1.02),q));return mix(o,textureLod(uSc,clamp(q,.003,.997),lod).rgb,e.x*e.y);}
/* the sun in a bent or shining place: as large as a dot is there, or it is hit by one sub picture in twenty and stands there as a spark. w how far a dot reaches, as an angle */
float glint(vec3 v,float w,float a){w=w*w+3e-4;return exp(-(1.-dot(v,uSunDir))*2./w)*a*3e-4/w;}
vec3 far_(vec3 c,float d){return mix(c,uFogCol+uFogAmb,1.-exp(-uFogDen*d*.8));}
//@FULLV
out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.-1.,1.,1.);}
//@AIRF
in vec2 vT;layout(location=0) out vec4 o;layout(location=1) out vec4 oD;uniform ivec2 uSh;uniform float uStp;uniform mat4 uInv;
/* the way from the lens to what stands there is gone through in a few steps, thrown anew in every sub picture */
void main(){ivec2 px=min(ivec2(gl_FragCoord.xy)*2+uSh,ivec2(uPix)-1);
#ifdef MIR
  float zz=texelFetch(uDepth,px,0).a,d=.5;
#else
  float d=texelFetch(uDepth,px,0).r;
#endif
vec2 s=(vec2(px)+.5)/uPix*2.-1.;vec4 a=uInv*vec4(s,-1.,1.),b=uInv*vec4(s,1.,1.);vec3 D=normalize(b.xyz/b.w-a.xyz/a.w);o=vec4(0.);
#ifdef MIR
  float cf=1.,end=zz<1.?1e4:zz;oD=vec4(end);
#else
  float cf=dot(D,cross(uUp,uRt)),zl=d>=1.?1e4:linz(d);oD=vec4(zl);
  vec3 fw=normalize(cross(uUp,uRt));cf=abs(dot(D,fw));float end=zl/max(cf,.05);
#endif
  vec3 iD=1./(D+vec3(equal(D,vec3(0.)))*1e-6),t1=(uVo-uCam)*iD,t2=(uVo+1./uVs-uCam)*iD,lo=min(t1,t2),hi=max(t1,t2);float n=max(max(lo.x,lo.y),max(lo.z,.05)),f=min(min(hi.x,hi.y),min(hi.z,end));if(f<=n)return;
  /* first how thick it is along the way, evenly; then a few looks at its light, there where it is thick and still seen */
  const int NQ=10;float st=(f-n)/float(NQ),c[NQ],T=0.,mu=dot(D,uSunDir),ph=hgw(mu),pd=hgw(mu)*.55+.0796*.45;vec4 h=flDice();
  for(int i=0;i<NQ;i++){float t=n+(float(i)+h.x)*st;vec3 P=uCam+D*t;vec2 v=textureLod(uVol,(P-uVo)*uVs,0.).xy;v*=v*6.;float r=v.x+v.y;if(r>.002){/* curls finer than a cell: they eat into it where it is thin */vec3 w=P+uCu.xyz;float a=textureLod(uNz,w*.3704,0.).r,b=textureLod(uNz,w.zxy*1.1111+a*.22,0.).r,e=(a*.62+b*.38-.44)*uCu.w;r*=clamp(1.+e*3.4/(.45+.5*min(r*.6,1.4)),.0,2.6)*smoothstep(.2,3.2,t);T+=r*st;}c[i]=T;}
  float A=1.-exp(-T);if(A<.003)return;vec3 S=vec3(0.),up=texture(uFLE,vec3(0.,1.,0.)).rgb,dn=texture(uFLE,vec3(0.,-1.,0.)).rgb,bh=skyDome(normalize(vec3(D.x,abs(D.y)*.8+.05,D.z)),6.),am=up*.42+dn*.18+bh*.40;int N=int(uStp),i=0;
  for(int l=0;l<N;l++){float g=min(-log(1.-A*(float(l)+h.y)/float(N)),T*.9999);while(i<NQ-1&&c[i]<g)i++;float p=i>0?c[i-1]:0.,t=n+(float(i)+(g-p)/max(c[i]-p,1e-5))*st;vec3 P=uCam+D*t;vec4 v=textureLod(uVol,(P-uVo)*uVs,0.);v.xy*=v.xy;float r=v.x+v.y+1e-5,sn=sunIn(P),q=v.z*v.z;
    /* the straight light dims fast, what the drops hand on to each other far less; in dust less gets through */
    vec3 w=uSunCol*sn*(ph*q+.16*uWh*pow(v.z,.7))+am*(.35+.65*v.w),u=(uSunCol*sn*(pd*q+uWh*(.19*q+.035))+am*(.16+.84*v.w*v.w))*uDst;S+=far_((w*mix(vec3(1.),uMud,uMd)*v.x+u*v.y)/r+near_(P)*.085+lampIn(P,D),t*cf);}
  o=vec4(S/float(N)*A,A);}
//@LAYF
in vec2 vT;out vec4 o;uniform sampler2D uHz,uHzD;uniform ivec2 uSh;uniform mat4 uInv;uniform float uCast;
/* the plume's own shadow on what stands or lies beyond it: how much light is left where the way to the sun enters the block */
float plumeSh(ivec2 p,float d){/* (the slope first: it needs all four dots of a block, whatever stands there) */vec4 a=uInv*vec4((vec2(p)+.5)/uPix*2.-1.,d*2.-1.,1.);vec3 P=a.xyz/a.w,S=uSunDir,n=cross(dFdx(P),dFdy(P));if(d>=1.||uCast<=0.)return 0.;n=normalize(n);float nl=abs(dot(n,S))*step(0.,dot(n,S)*dot(n,uCam-P));if(!(nl>=.02))return 0.;
  vec3 iD=1./(S+vec3(equal(S,vec3(0.)))*1e-6),t1=(uVo-P)*iD,t2=(uVo+1./uVs-P)*iD,lo=min(t1,t2),hi=max(t1,t2);float e=max(max(lo.x,lo.y),max(lo.z,0.)),f=min(min(hi.x,hi.y),hi.z);if(f<=e+.02)return 0.;float z=textureLod(uVol,(P+S*(e+.12)-uVo)*uVs,0.).z,k=(1.-z*z)*smoothstep(.02,.25,nl);if(k<.01)return 0.;return k*sunIn(P)*uCast*(P.y<uTh.w+.03?.35:1.);}
/* it was made at half the size: a dot takes it from that neighbour that lies as far off as it does itself */
void main(){ivec2 p=ivec2(gl_FragCoord.xy),q=(p-uSh)/2,z=textureSize(uHz,0)-1;float d=texelFetch(uDepth,p,0).r,l=d>=1.?1e4:linz(d);vec2 f=fract(vec2(p-uSh)*.5);vec4 c=vec4(0.);float w=0.;for(int j=0;j<2;j++)for(int i=0;i<2;i++){ivec2 t=clamp(q+ivec2(i,j),ivec2(0),z);float e=abs(texelFetch(uHzD,t,0).r-l),k=(i==1?f.x:1.-f.x)*(j==1?f.y:1.-f.y)+.02;k*=1./(1e-3+e/(l*.02+.02)*e/(l*.02+.02)+.05);c+=texelFetch(uHz,t,0)*k;w+=k;}o=c/w;float s=plumeSh(p,d);o.a+=s*(1.-o.a);if(o.a<.0008)discard;}
//@DROPV
layout(location=0) in vec4 a0;layout(location=1) in vec4 a1;layout(location=2) in vec4 a2;layout(location=3) in vec4 a3;
flat out vec4 vC,vS;flat out vec2 vZ;flat out vec4 vD;uniform sampler2D uHz;
void off(){gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;vC=vS=vec4(0.);vZ=vec2(0.);vD=vec4(0.);}
/* what it is: 0 a drop, 1 a soft body of many, 2 a grain, 3 a crumb of mud, 4 5 the shine of a lump in the air, on the ground, 6 7 a dab of water dust, of sand (a0.w how wide, a2.x how much light it takes away) */
void main(){int kd=int(a3.z*255.+.5);float t=uTh.x-a1.w;if(t<0.){off();return;}vec3 P=a0.xyz+uOff+a1.xyz*t-(kd==5?vec3(0.):vec3(0.,4.905*t*t,0.));if(P.y<uTh.w-.005){off();return;}
  vec4 c=uM*vec4(P,1.);if(c.w<.12||abs(c.x)>c.w*1.1||abs(c.y)>c.w*1.15){off();return;}vec2 s=c.xy/c.w;
  float r=a0.w*uTh.z/c.w;
#ifndef MIR
  float zs=linz(textureLod(uDepth,s*.5+.5,0.).r);if(zs<c.w-max(a0.w*2.,.01)){off();return;}
#endif
  /* as long as it flies from one sub picture to the next: they lay the rest of the streak themselves (DROPF) */
  vec4 b=uM1*vec4(P-a1.xyz*uTh.y,1.);vec2 d=b.w>.05?(s-b.xy/b.w)*uPix*.5*uSt:vec2(0.);float L=min(length(d),90.);d=L>.05?d/L:vec2(0.,1.);
  /* (never narrower than .55 dots, or it would come out as a row of them.) How strong: a drop by its own area. One that is far off stands for some of its like as well, the more the larger it is */
  L=max(L,.05);bool soft=kd==1||kd==4||kd==5,veil=kd>5;float pm=uTh.z/c.w,sg=soft?r*.55:veil?sqrt(r*r*.25+.30):sqrt(r*r*.30+.30),ar=veil?a2.x*4e-4*pm*pm:3.1416*r*r*(1.+uGn*clamp(pow(280.*uPix.y/(800.*pm),1.4),.0,1.)*exp(-r*1.5)),k=soft?1.:1.-exp(-min(ar/(6.2832*sg*sg+2.5066*sg*L),veil?.45:9.)),al=soft?a2.x:veil?k:a2.x*k;
#ifdef MIR
  al=1.-pow(1.-al,3.);
#endif
  al*=soft&&kd==1?smoothstep(.7,4.,c.w):veil?1.-smoothstep(.0010,.0026,r*.5/uPix.y):smoothstep(.12,.55,c.w);if(al<.002){off();return;}
  vec3 D=normalize(P-uCam),C=kd<2||kd==6?dropLight(P,D,a2.y,a2.z,a2.w):kd<4||kd==7?grainLight(P,D,a2.y,a2.z,a2.w,kd==3?uMud*.35:uDst):vec3(0.);vD=vec4(D,a3.y);
#ifndef MIR
  /* (one drop by itself is clear: mostly it is what stands behind it, and only the sun lights it up, now and then with a flash) */
  if(kd==0){vec3 up=texture(uFLE,vec3(0.,1.,0.)).rgb;C=mix(textureLod(uSc,clamp(s*.5+.5+vec2(0.,.03),.01,.99),4.5).rgb*(.55+.30*a2.z),C,.22+.35*a3.y)+uSunCol*sunIn(P)*a2.y*(hgw(dot(D,uSunDir))*(.9+1.7*a2.w)+.08*uWh+.9*pow(a2.w,14.))+up*.10*a2.z;}
#endif
  if(kd<2||kd==6)C=mix(C,C*uMud,a3.y);C+=near_(P)*.14+uGlo*a3.x*4.*(.36+.75*a2.w*a2.w);C=far_(C,c.w);
  /* the mist that hangs before it */
  if(uAir>.5&&a3.w<.995){vec4 h=textureLod(uHz,s*.5+.5,0.);C=C*a3.w+h.rgb*min((1.-a3.w)/max(h.a,.004),1.);}
  if(kd==0&&r>1.3){/* so near that it has a face of its own */sg=r*.5;al=smoothstep(.12,.40,c.w);}
  float e=2.3*sg;vC=vec4(C,al);vS=vec4(d.x,-d.y,L*.5,.5/(sg*sg));vZ=vec2(c.w,soft?a0.w:kd==0&&r>1.3?-r:0.);
#ifdef MIR
  gl_Position=c;if(soft)vZ.y=0.;
#else
  gl_Position=vec4(s,0.,1.);
#endif
  gl_PointSize=2.*(e+L*.5)+1.;}
//@DROPF
flat in vec4 vC,vS;flat in vec2 vZ;flat in vec4 vD;out vec4 o;
void main(){vec2 p=(gl_PointCoord-.5)*(2.*(1.6263/sqrt(vS.w)+vS.z)+1.);float u=dot(p,vS.xy),x=p.x*vS.y-p.y*vS.x;
#ifndef MIR
  if(vZ.y<0.){/* a little lens: the rays bend as in a ball of water, so what stands behind is in it upside down and small, its rim takes in what lies far to the side, and the sun comes to a point */
    /* (it flies on while the sub picture lasts: how long it stands before this dot, and one of the places it has then. So the sun's point in it draws a line, not a row of dots) */
    float R=-vZ.y,g=max(vS.z,.05),m=R*R-x*x;if(m<=0.)discard;m=sqrt(m);float a0=max(u-m,-g),a1=min(u+m,g);if(a1<=a0)discard;float ed=smoothstep(0.,1.4/R,1.-abs(x)/R)*(a1-a0)/(2.*g),lg=g/R,lo=log2(1.+lg*3.),di=fract(gl_FragCoord.x*.7549+gl_FragCoord.y*.5698+uTh.x*7919.);
    /* what is in it is drawn out as well. One place of the way for each dot, by dice, was a row of single bright dots, and red ones where a lamp stood far behind: so one that goes by its own width is looked at in four places */
    vec3 C=vec3(0.);int N=lg>.4?4:1;for(int i=0;i<N;i++){float t=mix(a0,a1,(float(i)+di)/float(N));vec2 q=(p-vS.xy*t)/R;{float w=atan(q.y,q.x+1e-12);q*=1.+.11*sin(w*2.+vC.r*91.+vZ.x*7.)+.06*sin(w*3.+vC.g*77.+vZ.x*13.);}float d=dot(q,q),b=min(sqrt(d),.998),e=2.*(asin(b)-asin(b*.752));vec3 D=vD.xyz,s=(uRt*q.x-uUp*q.y)/max(b,1e-3),v=normalize(D*cos(e)-s*sin(e)),n=normalize(s*b-D*sqrt(1.-b*b)),rf=reflect(D,n);
    float f=.02+.98*pow(1.-sqrt(1.-b*b),5.),sn=sunIn(uCam+D*vZ.x);vec3 c=seen(v,min(2.2+lo,6.))*(1.-f)+seen(rf,min(3.5+lo,6.))*f;c+=uSunCol*sn*(glint(v,.55/R+.25*min(lg,3.),45.)+glint(rf,1.3/R+.25*min(lg,3.),8.));C+=c/float(N);}
    C=mix(C,vC.rgb,.05+.85*min(vD.w*1.3,1.));float k=vC.a*ed;o=vec4(C*k,k);return;}
#endif
  /* (the end of one streak and the beginning of the next go over into each other so that both together are as bright there as anywhere on the way: or it is a string of beads) */
  float s=1.2032*sqrt(vS.w)*2.,h=vS.z,y=(1./(1.+exp(min((u-h)*s,60.)))-1./(1.+exp(min((u+h)*s,60.))))*(1.+.8862/(h*sqrt(vS.w))),a=min(vC.a*exp(-x*x*vS.w)*y,1.);if(a<.002)discard;
#ifndef MIR
  if(vZ.y>0.)a*=clamp((linz(texelFetch(uDepth,ivec2(gl_FragCoord.xy),0).r)-vZ.x)/vZ.y*.5+.5,0.,1.);
#endif
  o=vec4(vC.rgb*a,a);}
//@SKINV
layout(location=0) in vec4 a0;layout(location=1) in vec4 a1;layout(location=2) in vec4 a2;layout(location=3) in vec4 a3;out vec4 vA;out vec3 vP;out vec2 vB;out vec4 vN;
void main(){float t=uTh.x,a=a0.w+t,q=a>0.?min(a,t):0.;vec3 P=a0.xyz+uOff+a1.xyz*q-vec3(0.,4.905*q*q,0.);vP=P;vA=vec4(a1.w,a2.x,a,a2.y);vB=a2.zw;vN=a3;gl_Position=uM*vec4(P,1.);gl_Position.z=0.;}
//@SKINF
in vec4 vA;in vec3 vP;in vec2 vB;in vec4 vN;out vec4 o;uniform sampler2D uHz;uniform vec4 uSk;
float skh(vec2 p){p=fract(p*vec2(.1031,.1030)+.137*p.yx);p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*7.13);}
float skn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(skh(i),skh(i+vec2(1,0)),f.x),mix(skh(i+vec2(0,1)),skh(i+vec2(1,1)),f.x),f.y);}
/* f threads to a metre: what goes by whole within one step is only seen as its middle */
float thr(float n,float f){return mix(n,.5,smoothstep(.35,1.2,uSk.x*f));}
void main(){float ag=vA.z,e=vA.y,md=vB.y,z=dot(vP-uCam,cross(uUp,uRt));if(ag<0.||vA.w<.01||z<.1)discard;bool bow=vN.w<0.;
  /* where it touches the tyre or the water it goes over into them, without a line */
  float so=smoothstep(0.,bow?.05:.03,linz(texelFetch(uDepth,ivec2(gl_FragCoord.xy),0).r)-z);if(so<=0.)discard;
  /* its folds, threads and holes run with the water, and that is a hand further on from one sub picture to the next: each dot takes one place of that way, by dice, and together they draw it out */
  float j=(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+uSk.y)-.5)*uSk.x,m=vA.x+(bow?0.:j),q=ag*vN.w,k,a,b,c,rim;
  if(bow){vec2 p=vec2(vA.x,e*.12-(uSk.z+j)*.25);a=skn(p*vec2(26.,9.));b=skn(p*vec2(71.,24.)+3.);c=skn(p*vec2(11.,5.)+7.);q=e;float T=.42+.58*(c*.5+a*.3+b*.2);k=(1.-smoothstep(T*.35,T,e))*smoothstep(0.,.18,e)*.62;rim=smoothstep(T*.3,T,e);}
  else{a=skn(vec2(m*24.,e*5.));b=thr(skn(vec2(m*67.+3.,e*14.)),67.);c=skn(vec2(m*7.+9.,e*2.6));float d=thr(skn(vec2(m*150.,e*33.)),150.),
    /* each strand of it holds out for its own while, the crest the shortest: so the rim is fingers, and between them it is open first */
    T=(.22+1.05*(c*.34+a*.36+b*.20+d*.10))*(1.-.62*smoothstep(.30,.95,e)),h=thr(skn(vec2(m*41.+e*6.,e*17.+5.)),41.);
    k=(1.-smoothstep(T*.30,T,q))*smoothstep(0.,.10,q)*smoothstep(.02,.16,e)*(1.-smoothstep(.70,.95,e+.12*(a-.5)))*smoothstep(q*.95-.22,q*.95+.12,h);rim=smoothstep(T*.25,T*.9,q);}
  vec3 V=normalize(vP-uCam),n=normalize(vN.xyz);if(dot(n,V)>0.)n=-n;float nv=abs(dot(n,V));
  /* (seen along its own edge a net has a line where the water has none: there it fades) */
  k*=so*min(vA.w*1.3,1.)*smoothstep(.01,.22,nv);if(k<.004)discard;
  n=normalize(n+uRt*((a-.5)*.55+(b-.5)*.35)+uUp*((c-.5)*.40+(b-.5)*.25));nv=max(dot(n,-V),.10);float fr=.02+.60*pow(1.-nv,5.);vec3 rf=reflect(V,n);
  /* clear where it leaves the ground, and what stands behind it is seen through it, bent; thinner and thinner, and white with air, to where it tears */
  vec2 nn=vec2(dot(n,uRt),dot(n,uUp));vec3 v=normalize(V-(uRt*nn.x+uUp*nn.y)*.14),bk=seen(v,2.);float th=(1.-rim)*(1.-rim),
  tk=clamp(.16+.34*rim+.45*a*b+.25*c*rim+md*.4,0.,.9),sn=sunIn(vP);vec3 W=(uSunCol*sn*(min(hgw(dot(V,uSunDir)),.8)*.35+.20*uWh)+(texture(uFLE,vec3(0.,1.,0.)).rgb*.40+texture(uFLE,vec3(0.,-1.,0.)).rgb*.26)*.9+lampIn(vP,V))*(.55+.35*(n.y*.5+.5)+.5*a*b)+near_(vP)*.14+uGlo*vB.x*1.1;W=far_(mix(W,W*uMud,md),z);
  /* (how much each hides: the white, the shine, and the clear water by how thick it is) */
  float cw=(1.-tk)*(1.-fr)*(.15+.75*th);vec3 C=W*tk+(1.-tk)*fr*skyDome(normalize(vec3(rf.x,abs(rf.y)+.02,rf.z)),3.5)+cw*bk*.97+uSunCol*sn*(glint(rf,.10+.6*length(fwidth(rf)),40.)+glint(v,.10+.6*length(fwidth(v)),40.));
  o=vec4(C*k,k*min(tk+(1.-tk)*fr+cw,1.));}
//@MLAYF
in vec2 vT;out vec4 o;uniform sampler2D uHz;uniform float uK;void main(){vec4 c=textureLod(uHz,gl_FragCoord.xy*.5/vec2(textureSize(uHz,0)),0.);if(c.a<.004)discard;o=uK>0.?vec4(c.a>.06?uK:0.):c;}
//@RINGV
layout(location=0) in vec4 a0;out vec2 vL;flat out vec3 vR;
void main(){float t=a0.z+uTh.x,f=.02+.30*pow(t,.75),l=.020+.024*t,R=f+l*2.2;vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;vL=c*R;vR=vec3(f,l,a0.w*(1.-smoothstep(.45,1.15,t))*smoothstep(0.,.03,t)*.09/(.09+f));gl_Position=uM*vec4(a0.x+uOff.x+vL.x,uTh.w+.002,a0.y+uOff.z+vL.y,1.);}
//@RINGF
in vec2 vL;flat in vec3 vR;out vec4 o;uniform float uRn;
void main(){float r=length(vL),x=(r-vR.x)/vR.y,w=fwidth(r)/vR.y,s=sin(x*6.2832)*exp(-x*x*.9)*vR.z*(1.-smoothstep(.25,.7,w));o=vec4(vL/max(r,1e-4)*s*.5*uRn,vR.z*.35*uRn*exp(-r*r/(vR.y*vR.y*1.4)),0.);}
//@COPYF
in vec2 vT;out vec4 o;uniform sampler2D uHz;void main(){o=textureLod(uHz,vT,0.);}
//@LENSV
layout(location=0) in vec4 a0;layout(location=1) in vec4 a1;flat out vec4 vL;flat out vec2 vK;
void main(){gl_Position=vec4(a0.xy*2.-1.,0.,1.);gl_PointSize=min(a0.z*uPix.y*2.4*a0.w,250.);vL=vec4(a0.xy,a0.z*uPix.y,a0.w);vK=a1.xy;}
//@LENSF
flat in vec4 vL;flat in vec2 vK;out vec4 o;uniform sampler2D uHz;
void main(){vec2 p=(gl_PointCoord-.5)*vec2(1.,-1.)*2.4*vL.w;p.y/=mix(1.,vL.w,step(0.,p.y)*.8+.2);float w=atan(p.y,p.x+1e-12),d=length(p)/(1.+.10*sin(w*2.+vK.y*40.)+.06*sin(w*3.+vK.y*91.)),k=(1.-smoothstep(.66,1.08,d))*vK.x;if(k<.004)discard;
  /* (they lie far before the sharp distance: soft at the edge, and what they show is soft as well) */
  vec2 q=vec2(vL.x,vL.y)-p*vL.z/uPix*mix(5.,9.,d)-p*vec2(.05,.09);vec3 c=textureLod(uHz,clamp(q,.002,.998),2.6).rgb;c*=mix(1.12,.62,smoothstep(.45,1.,d));k*=.90;o=vec4(c*k,k);}
