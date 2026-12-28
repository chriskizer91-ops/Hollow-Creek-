/* ---- the vertex shader: squares of 16 x 16 cells, each as big as it is far away. A square's points slide onto the next coarser grid before the coarser square takes
   over (uv: which corner, k: how far it has slid), so there is no crack and nothing pops ---- */
//@VS
layout(location=0) in vec2 aG;layout(location=1) in vec4 aI;
uniform mat4 uVP,uVPnj,uPrevVP;uniform vec3 uCam;uniform vec4 uPl,uPw,uPq,uPi,uPt;uniform vec2 uPc;
uniform highp sampler2D uMLs0,uMLt,uMLd,uIsl;uniform sampler2D uNoi;uniform float uTime;uniform vec2 uPo;
out vec3 vP;out vec4 vCur;out vec4 vPrev;out vec4 vSl;out vec4 vN0;
//@GROUND
void main(){
  float c=aI.z/16.;vec2 p=aI.xy+aG*c;
  float d=min(length(vec3(p.x-uCam.x,uCam.y-uPq.z,p.y-uCam.z)),length(p-uPt.xy)+uPt.z),r=c*uPc.x,k=smoothstep(.84,.995,d/r);
  p-=mod(aG,2.)*c*k;
  float wk;vec4 g=spGround(p,wk,c*(1.+k));vec2 wp=p+uPo;
  float e=max(2.56,c);vSl=vec4(spLayer(p+vec2(e,0.)).x-spLayer(p-vec2(e,0.)).x,spLayer(p+vec2(0.,e)).x-spLayer(p-vec2(0.,e)).x,0.,wk);vSl.xy/=2.*e;
  float lo=log2(max(c,1.));vN0=textureLod(uNoi,wp/256.,lo);
  vSl.z=smoothstep(.50,.80,textureLod(uNoi,wp/340.+vec2(-.0016,.0024)*uTime,lo).x*.55+textureLod(uNoi,wp/90.+vec2(-.006,.009)*uTime,lo+1.5).y*.45);
  vP=vec3(p.x,uPq.z+max(g.x,g.y),p.y);
  vec4 w=vec4(vP,1.);gl_Position=uVP*w;vCur=uVPnj*w;vPrev=uPrevVP*w;
}
//@GROUND_
/* the ground at a place, over the level h0: x how high it lies, y the water's level there, z how moist, w crust (over 0) or glow mud (under 0); wk: is it inside the
   square of soil the wheels write in. Where the layer ends the island's own small picture stands in, and beyond it the bed of the flats, worked out here by the
   very sums of src/flats.js (whole numbers in the noise: it comes out the same) */
uniform vec4 uPf;                                              /* the layer's pictures are rolled up: by how much */
float ss1(float a,float b,float x){float t=clamp((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t);}
float spH(ivec2 c,int k){uint h=uint(c.x)*0x27d4eb2du^uint(c.y)*0x165667b1u^uint(k)*0x9e3779b1u;h=(h^(h>>15))*0x85ebca6bu;h=(h^(h>>13))*0xc2b2ae35u;h^=h>>16;return float(h)*2.3283064365386963e-10;}
float spV(vec2 p,int k){vec2 i=floor(p),f=p-i,u=f*f*(3.-2.*f);ivec2 c=ivec2(i);float a=spH(c,k),b=spH(c+ivec2(1,0),k),d=spH(c+ivec2(0,1),k),e=spH(c+ivec2(1,1),k);return a+(b-a)*u.x+(d-a)*u.y+(a-b-d+e)*u.x*u.y;}
/* x how high, y crust, z pan mud, w glowing mud */
vec4 spFlats(vec2 p){float u=p.x,v=p.y;
  float a=u+74.*sin(v/190.+1.3)+27.*sin((u+v)/83.),b=v+74.*sin(u/230.+.4)+27.*sin((u-v)/97.);
  vec2 q=vec2(a/1250.+.31,b/1250.-.17),i=floor(q),f=q-i,s=f*f*(3.-2.*f),ds=6.*f*(1.-f);ivec2 c=ivec2(i);
  float q0=spH(c,967),q1=spH(c+ivec2(1,0),967)-q0,q2=spH(c+ivec2(0,1),967)-q0,q3=spH(c+ivec2(1,1),967)-q0-q1-q2,gx=ds.x*(q1+q3*s.y),gz=ds.y*(q2+q3*s.x),
    d=1250.*abs(q0+q1*s.x+q2*s.y+q3*s.x*s.y-.5)/(.12+sqrt(gx*gx+gz*gz)),
    n2=spV(vec2((a*.8+b*.6)/420.+7.3,(b*.8-a*.6)/150.-2.1),968),n3=spV(vec2((a*.84-b*.54)/520.-3.4,(a*.54+b*.84)/520.+5.2),969);
  float r=length(p);vec2 g=(p-vec2(260.,1790.))/vec2(360.,250.);float field=ss1(1.12,.86,length(g)+.5*(n3-.5)+.3*(n2-.5)),open=1.-field,
    ch=ss1(1000.,1350.,r)*open*ss1(.10,.36,.5+.5*sin((u-.6*v)/410.+2.*n3)),w=15.+10.*n2,D=.44+.52*ss1(.40,.85,n2);
  float clear=(1.-ch*ss1(w+95.,w+40.,d))*open,hole=0.,drop=0.;
  ivec2 hc=ivec2(floor(p/1500.));float k=spH(hc,970);
  if(k<.36&&r>1500.){vec2 h=p-(vec2(hc)+.32+.36*vec2(spH(hc,971),spH(hc,972)))*1500.;float R=15.+22.*k,e=length(h);if(e<R+90.){hole=ss1(R+38.,R+16.,e)*open;drop=ss1(R+3.,R*.35,e)*open;clear*=ss1(R+40.,R+90.,e);}}
  float deep=ss1(.80,.92,n3)*open,shelf=ch*ss1(w+44.,w+18.,d),bar=ss1(.63,.76,n2)*ss1(.66,.56,n3)*clear;
  float h=-.047-.010*n2-.045*ss1(.58,.70,n3)*open-.29*deep;h+=(.072-h)*bar;
  h+=.006*sin(u/9.5+v/23.+2.*n3)+.005*sin(v/11.-u/31.);
  h-=.33*shelf+D*ch*ss1(w+5.,w*.4,d)+.36*hole+1.24*drop;
  float mud=max(deep,max(shelf,hole)),glow=max(field,shelf*ss1(.35,.6,.5+.5*sin((u+.7*v)/260.))),crust=max(bar,ss1(.50,.40,n3))*(1.-mud)*(1.-glow);
  vec2 e=max(vec2(0.),vec2(abs(u-300.)-60.,max(-2760.-v,v+1560.)));float el=length(e);if(el<200.){float t=ss1(40.+150.*n2,8.,el);h+=(.10-h)*t;crust+=(1.-crust)*t;mud*=1.-t;glow*=1.-t;}
  return vec4(h,crust,mud*(1.-glow),glow);}
/* m: how much red clay, mud, black peat and sand lies there (as in uMLs1) */
vec4 spFar(vec2 p,out vec4 m){vec2 q=(p-uPi.xy)*uPi.z;float e=max(abs(q.x-.5),abs(q.y-.5)),k=uPi.w*(1.-smoothstep(.465,.495,e));vec4 a=vec4(0.);m=vec4(0.);
  if(k<1.){vec4 f=spFlats(p+uPo);a=vec4(f.x,0.,1.-.60*ss1(.005,.055,f.x)-.17*ss1(.08,.6,f.x),f.y>=f.w?f.y:-f.w);m=vec4(0.,f.z,0.,max(1.-f.y-f.z-f.w,0.));}
  if(k>0.){vec4 t=textureLod(uIsl,q,0.);float h=t.x;a=mix(a,vec4(h,0.,1.-.60*ss1(.005,.055,h)-.17*ss1(.08,.6,h),t.w),k);m=mix(m,vec4(0.,t.y,0.,t.z),k);}
  return a;}
vec4 spLayer(vec2 p){vec2 q=(p-uPl.xy)*uPl.z;float e=max(abs(q.x-.5),abs(q.y-.5)),k=uPl.w*(1.-smoothstep(.46,.49,e));vec4 m,a=k<1.?spFar(p,m):vec4(0.);if(k>0.)a=mix(a,textureLod(uMLs0,q+uPf.xy,0.),k);return a;}
vec4 spGround(vec2 p,out float wk,float cell){vec4 a=spLayer(p);vec2 o=abs(p-uPw.xy);wk=uPw.w>0.?1.-smoothstep(uPw.w-9.,uPw.w-1.,max(o.x,o.y)):0.;
  if(wk>0.){vec2 w=(p-uPl.xy)*uPw.z;float f=1.-smoothstep(.3,.7,cell);a.x=mix(a.x,textureLod(uMLd,w,0.).r+(f>0.?textureLod(uMLt,w,0.).r*f:0.),wk);}
  return a;}
//@FS
in vec3 vP;in vec4 vCur;in vec4 vPrev;in vec4 vSl;in vec4 vN0;
layout(location=0) out vec4 oCol;
#ifndef PROBE
layout(location=1) out vec4 oNrm;layout(location=2) out vec2 oVel;
#endif
uniform vec4 uPl,uPw,uPq,uPi;uniform vec2 uPo;                 /* the layer's corner, the window, 1/dots cell h0 clock, the island; the world's place of the moving origin */
uniform highp sampler2D uMLs0,uMLt,uMLd,uIsl;uniform sampler2D uMLs1,uNoi,uRip,uWake,uMir;uniform highp sampler2DArray uMat;
uniform vec4 uWa;                                              /* the water: breeze, light it gives back by day, bright threads, how much of a mirror */
uniform vec4 uMi;                                              /* the mirror picture: is there one, its level; how much of a mirror when looked at from above */
uniform vec4 uGw;                                              /* the blue: colour, strength */
//@GROUND
/* how much of the sky water gives back; a little helped when looking down at it */
float fres(float c){float p=1.-clamp(c,0.,1.),q=p*p;return .040+.96*q*q*mix(p,1.,.35);}
vec3 skyFill(float up){return mix(uAmbDn,mix(uAmbUp,uSkyHor*.36+uSkyZen*.64,.55),up);}
vec3 fogOver(vec3 c,vec3 P,float vd){float h=max(uCam.y-P.y,0.)*max(uFogFall,.004),far=max(vd-160.,0.)*(1.-exp(-h))/max(h,1e-3);
  float a=1.-exp(-uFogDen*exp(-max(P.y,0.)*uFogFall)*far);if(a<=.002)return c;return mix(c,fogFar((P-uCam)/vd,vd),a);}
/* the soils' own colours, dry and wet: sand, salt, pan mud, red mud, black mud, the low green ground */
const vec3 C_SAND=vec3(.80,.735,.61),C_SALT=vec3(.86,.85,.82),C_MUD=vec3(.34,.275,.21),C_RED=vec3(.36,.155,.075),C_PEAT=vec3(.105,.080,.058),C_GREEN=vec3(.150,.185,.062);
#ifdef PROBE
/* in the little box of pictures round the truck, which its paint mirrors: only the colours */
void main(){vec3 E=uCam-vP;float d=length(E);vec3 V=E/d;float wk;vec4 g=spGround(vP.xz,wk,1.);float dep=g.y-g.x;
  vec4 m=textureLod(uMLs1,(vP.xz-uPl.xy)*uPl.z+uPf.xy,0.);float cr=max(g.w,0.);
  vec3 al=C_SAND*m.a+C_MUD*m.g+C_RED*m.r+C_PEAT*m.b+C_SALT*cr;float t=dot(m,vec4(1.))+cr;al=(al+C_GREEN*max(1.-t,0.))/max(t,1.)*(dep>0.?.62:1.);
  Surf s;s.P=vP;s.V=V;s.N=vec3(0,1,0);s.Nc=s.N;s.diff=al;s.F0=vec3(.02);s.rough=.6;s.ao=1.;s.clear=0.;s.clearR=.05;s.spec=0.;s.trans=0.;
  if(dep>0.){vec3 th=exp(-vec3(2.3,.42,.12)*2.1*pow(dep,.62));s.diff=al*th+mix(vec3(.022,.27,.32),vec3(.008,.085,.20),smoothstep(.55,1.7,dep))*(1.-th.r)*uWa.y;s.diff=mix(s.diff,C_MUD*.5,max(clamp(m.g+m.r+m.b,0.,1.)*.55,smoothstep(.08,.30,g.y)*.9)*(1.-exp(-dep*12.)));}
  vec3 c=directAll(s,gl_FragCoord.xy,d)+skyFill(1.)*s.diff;if(dep>0.){vec3 R=reflect(-V,vec3(0,1,0));c=mix(c,skyDome(R,2.),clamp(fres(V.y)*uWa.w,0.,1.));}
  oCol=vec4(fogOver(c,vP,d),1.);}
#else
vec2 mirAt(vec3 P,vec3 R,float D){vec4 q=uVP*vec4(P+vec3(R.x,-R.y,R.z)*D,1.);return q.xy/max(q.w,.01)*.5+.5;}
void main(){
  vec2 X=vP.xz,wp=X+uPo,dx=dFdx(X),dy=dFdy(X);vec3 E=uCam-vP;float dist=length(E);vec3 V=E/dist;float fp=max(length(dx),length(dy)),fn=min(length(dx),length(dy));
  /* ---- what lies here */
  vec4 n0=vN0,n1=texture(uNoi,wp/32.+n0.xy*.7);                       /* slow and quick unevenness, four numbers each */
  vec2 q=(X-uPl.xy)*uPl.z;float e=max(abs(q.x-.5),abs(q.y-.5)),lk=uPl.w*(1.-smoothstep(.46,.49,e)),wk=vSl.w;
  vec4 s1=vec4(0.),s0=lk<1.?spFar(X,s1):vec4(0.);
  if(lk>0.){vec2 u=q+uPf.xy+(n1.xy-.5)*3.2*uPl.z;vec4 a=textureLod(uMLs0,q+uPf.xy,0.);a.w=textureLod(uMLs0,u,0.).w;s0=mix(s0,a,lk);s1=mix(s1,textureLod(uMLs1,u,0.),lk);}   /* where two grounds meet, the seam wanders */
  vec4 w0=vec4(0.,0.,0.,-9e3),w1=vec4(0.);float g=s0.x,lev=s0.y,fill=0.;vec2 w=(X-uPl.xy)*uPw.z;
  if(wk>0.){w0=textureLod(uMLt,w,0.);w1=textureLod(uMLd,w,0.);if(w0.a<0.&&w0.a>-2.5)fill=.3*(2.+w0.a);g=mix(g,w1.r+w0.r,wk);}
  float rut=w0.r*wk,churn=w0.g*wk,press=w0.b*wk*(1.-smoothstep(40.,60.,dist));
  /* its slope: near by from the soil itself, with every rut; further off from the layer */
  vec2 sl2=vSl.xy;
  float nk=wk*(1.-smoothstep(26.,44.,dist));vec2 rs=vec2(0.);
  if(nk>0.){float st=uPq.x,c=uPq.y;vec2 a=textureLod(uMLt,w+vec2(st,0.),0.).rg,b=textureLod(uMLt,w+vec2(0.,st),0.).rg,a2=textureLod(uMLt,w-vec2(st,0.),0.).rg,b2=textureLod(uMLt,w-vec2(0.,st),0.).rg;
    rs=vec2(a.x-a2.x,b.x-b2.x)/(2.*c)*nk;}
  /* ---- the ground's own face: salt crust, mud, sand, each from its picture (height, shade, slope), seen through the water a little nearer than it is */
  vec2 bend=(n0.zw-.5)*22.;float dep0=clamp(lev+0.-g,0.,1.2);
  vec2 off=-V.xz/max(sqrt(1.-.56*(1.-V.y*V.y)),.4)*.75*dep0*(1.-smoothstep(.05,.5,fp));
  float cr=clamp(s0.w,0.,1.),gm=clamp(-s0.w,0.,1.),sand=s1.a,mud=s1.r+s1.g+s1.b+gm,tot=cr+sand+mud,green=max(1.-tot,0.);tot=max(tot,1.);cr/=tot;sand/=tot;mud/=tot;
  vec2 gx=dx,gy=dy;vec4 m=vec4(0.);float hd=0.;
  /* the blend prefers what stands higher, so that crumbs of the one lie on the other */
  if(cr>.01){vec4 a=textureGrad(uMat,vec3((wp+bend+off)/16.,0.),gx/16.,gy/16.);m+=vec4(a.r*.042-.012,a.g,(a.ba-.5)*2.2)*cr;}
  if(mud>.01){vec4 a=textureGrad(uMat,vec3((wp+bend*.6+off)/12.8,1.),gx/12.8,gy/12.8);m+=vec4((a.r-.5)*.040,a.g,(a.ba-.5)*2.0)*mud;}
  if(sand+green>.01){vec4 a=textureGrad(uMat,vec3((wp+bend*.5+off)/8.,2.),gx/8.,gy/8.);m+=vec4((a.r-.5)*.016,a.g,(a.ba-.5)*1.1)*(sand+green);}
  float flat_=1.-.85*clamp(press*1.1+churn*.35,0.,1.);m.x*=flat_;m.zw*=flat_;
  /* where a wheel has dug, thrown up a lip or broken an edge the ground lies in lumps and crumbs */
  float rough_=clamp(churn*1.15+length(rs)*1.3+max(rut,0.)*14.,0.,1.)*(1.-smoothstep(.02,.07,fp))*wk;
  if(rough_>.02){vec4 a=textureGrad(uMat,vec3(vec2(wp.y,-wp.x)/3.7,1.),vec2(gx.y,-gx.x)/3.7,vec2(gy.y,-gy.x)/3.7),b=textureGrad(uMat,vec3(wp/2.3+.31,3.),gx/2.3,gy/2.3);
    float ka=1.-.82*sand;/* (sand falls in crumbs and does not crack) */m.x+=((a.r-.5)*.052*ka+(b.r-.4)*.026)*rough_;m.zw+=(vec2(-(a.a-.5),a.b-.5)*4.2*ka+(b.ba-.5)*3.0)*rough_;m.y+=((a.g-.6)*.9*ka+(b.g-.5)*.7)*rough_;}
  float gk=1.-smoothstep(.004,.016,fp);vec4 gr=vec4(.5);
  if(gk>0.){gr=textureGrad(uMat,vec3(wp+off,3.),gx,gy);m.zw+=(gr.ba-.5)*gk*mix(.55,1.5,clamp(churn*1.4,0.,1.));m.x+=(gr.r-.5)*.005*gk;}
  /* the tyre's print: bars across the way it rolled */
  float print_=press*(1.-smoothstep(.40,.85,churn));
  if(print_>.02&&fp<.03){vec2 hd2=w1.gb;float an=.5*atan(hd2.y,hd2.x);vec2 f=vec2(cos(an),sin(an));vec2 t=vec2(dot(wp,f),dot(wp,vec2(-f.y,f.x)));float zz=abs(fract(t.y*5.5)-.5),ph=fract(t.x*9.5+zz*1.6),bar=smoothstep(.08,.22,ph)*(1.-smoothstep(.55,.70,ph));
    m.x+=(bar-.5)*.014*print_;m.zw-=f*(smoothstep(.02,.15,ph)*(1.-smoothstep(.15,.28,ph))-smoothstep(.50,.62,ph)*(1.-smoothstep(.62,.75,ph)))*.85*print_*(1.-smoothstep(.012,.03,fp));m.y+=(bar-.6)*.30*print_;}
  hd=m.x;
  float h=g+hd*(1.-smoothstep(.12,.6,fp)),dep=lev-fill-h;
  vec2 cs=sl2+rs+m.zw*(1.-smoothstep(.10,.5,fp));
  float wdt=max(fwidth(dep)*.75,.0008)+.0015,cover=smoothstep(-wdt,wdt,-dep);dep=max(dep,0.);
  /* ---- its colour: pale and warm where it is dry, dark where it is wet, never shiny */
  float up=max(h-lev,0.),damp=max(1.-smoothstep(.012,.085+.05*n1.z,up),smoothstep(.45,.95,s0.z)*.85);if(wk>0.&&dist<40.){float a=textureLod(uMLt,w+(n1.zw-.5+(gr.ba-.5)*1.4)*uPq.x*3.,0.).a;if(a>0.&&uPq.w-a<90.)damp=max(damp,(1.-(uPq.w-a)/90.)*.8);}
  float shade=.62+.62*m.y;vec3 cm=mix(C_MUD,C_RED,s1.r/max(mud*tot,.01));cm=mix(cm,C_PEAT,s1.b/max(mud*tot,.01));
  vec3 alb=C_SALT*cr+cm*mud+C_SAND*(1.+.10*(n0.y-.5))*sand;
  if(green>.01){/* low creepers on sand: a thin olive net in patches, never a lawn */float q0=n1.w*.42+n0.z*.26+m.y*.20+(gr.g-.5)*.22*gk+.06,q1=smoothstep(.44,.60,q0);vec3 gc=mix(C_SAND*.86,mix(C_GREEN,vec3(.27,.25,.13),n1.y*.8),q1*.80);gc*=.88+.24*n1.x;alb+=gc*green;}
  alb*=shade*mix(1.,.72+.56*gr.g,gk)*(.93+.14*n0.x);
  vec3 wetc=mix(vec3(.60,.565,.51),vec3(.34,.30,.27),clamp(mud*1.2,0.,1.));wetc=mix(wetc,vec3(.74,.73,.74),cr);alb*=mix(vec3(1.),wetc,mix(damp,.55+.45*clamp(mud*1.5,0.,1.),1.-cover)*(1.-.35*sand));
  alb*=1.-.20*rough_*(1.-.6*sand)-.10*print_*damp;
  float ao=clamp(1.+rut*2.6,.50,1.)*mix(1.,.75+.5*m.y,.6);
  /* ---- the water's face: nearly still, with cat's paws where the breeze touches down */
  float t=uTime,paw=vSl.z;
  float deepK=smoothstep(.15,1.,dep),am=uWa.x*(.05+paw*.95+.35*deepK),calm=mix(1.,uMi.w,smoothstep(.30,.85,V.y)),k0=.050*am*calm,k1=(.020*am+.0045+.012*deepK)*calm;
  vec4 r0=fp<1.2?texture(uRip,wp/2.):vec4(0.,0.,0.,1.),r1=texture(uRip,vec2(wp.y,-wp.x)/14.6+.37);vec2 r1s=vec2(-r1.y,r1.x);
  vec4 wa=textureLod(uWake,gl_FragCoord.xy/uRes,0.);float ch=wa.b;
  vec2 sl=r0.xy*(k0+.10*ch)+r1s*k1+wa.xy;
  float s2=max(r0.w-dot(r0.xy,r0.xy),0.)*k0*k0+max(r1.w-dot(r1.xy,r1.xy),0.)*k1*k1+ch*ch*.004;sl*=1.-.35*smoothstep(0.,.05,s2);
  vec3 N=normalize(vec3(-sl.x,1.,-sl.y));{float nv=dot(N,V),lo=min(V.y,.01)*.5;if(nv<lo)N=normalize(N+V*(lo-nv));}
  float sg=sqrt(s2*.5),F=clamp(fres(max(dot(N,V),V.y*.5)+.55*sg)*mix(uWa.w,uMi.z,smoothstep(.22,.85,V.y)),0.,1.);
  /* bright threads of sunlight on the floor */
  if(uWa.z>0.&&cover<1.&&fp<.12){float c1=texture(uRip,wp/3.1+t*vec2(.010,.006)).z,c2=texture(uRip,vec2(wp.y,-wp.x)/2.3-t*vec2(.009,.012)).z,c=c1+c2;alb*=mix(1.,.80+1.05*pow(clamp(.5+c*.055,0.,1.),4.),uWa.z*smoothstep(.02,.18,dep)*(1.-smoothstep(.9,2.4,dep))*(1.-smoothstep(.05,.12,fp)));}
  /* what comes through it, and what it gives back itself: white sand, then turquoise, then blue */
  float road=dep*(1.+1./max(V.y,.33));vec3 thru=exp(-vec3(3.6,.51,.125)*2.1*pow(dep,.66)*(.92+.21/max(V.y,.28))),scat=mix(vec3(.022,.258,.332),vec3(.008,.085,.20),smoothstep(.55,1.7,dep));float mk=(mud*.55+(.25*churn*n1.y+min(ch,1.)*.45)*(1.-.6*sand))*(1.-exp(-road*4.));
  /* the holes up on the land hold still water that has stood on its mud: as brown, red or black as that is */
  float hole=smoothstep(.08,.30,lev);mk=mix(mk,1.-exp(-road*7.),hole);thru=mix(thru,vec3(exp(-dep*6.)),hole);scat=mix(scat,cm*.36,hole);
  vec3 body=alb*thru+scat*(1.-thru.r)*uWa.y;
  /* by day the side of a wave that leans to you shows more of the water and a longer way through it, the side that leans away shows the sky */
  if(uWa.z>0.&&dep>.08){float cl_=1.-smoothstep(8.,50.,dist),le=clamp(dot(sl,V.xz/max(length(V.xz),.05))*(7.+7.*cl_)*(1.-.5*V.y)-(r0.z*k0+r1.z*k1)*2.6*cl_,-.45,.62)*(1.-.62*smoothstep(.45,.9,V.y))*smoothstep(.08,.45,dep)*uWa.z;body*=vec3(1.+le*1.25,1.+le*.80,1.+le*.55);}
  body=mix(body,cm*.42*(1.-.5*(1.-thru.g)),clamp(mk,0.,1.)*(1.-cover));
  body=mix(dot(body,vec3(.33))*vec3(.27,.24,.36),body,smoothstep(0.,.6,uWa.y));   /* (as the sun goes the bed goes dark and violet under the mirror) */
  float foam=clamp(ch*1.1-.25,0.,1.)*smoothstep(.35,.75,n1.x*.35+gr.g*.65)*(1.-cover*.7);{float ln=(1.-smoothstep(0.,.010+.010*n1.w,dep))*(1.-cover)*sand*smoothstep(.35,.65,n1.y+.25*sin(t*.7+n0.x*40.));foam=max(foam,ln*.55*(1.-smoothstep(12.,40.,dist)));}
  body=mix(body,vec3(.72,.75,.77),foam*.8);F*=1.-.8*foam;
  /* ---- light on both */
  vec3 Nc=normalize(vec3(-cs.x,1.,-cs.y));Surf s;s.P=vP+vec3(0.,.02*cover,0.);s.V=V;s.Nc=Nc;s.N=normalize(mix(N,Nc,cover));s.ao=mix(1.,ao,cover);s.clear=0.;s.clearR=.05;s.trans=0.;
  s.diff=mix(body,alb,cover);s.F0=vec3(mix(.02,.035,cover));s.rough=mix(clamp(sqrt(sqrt(4.*s2+.0002)),.06,.6),.86,cover);
  float ro=smoothstep(.004,.030,sqrt(dot(sl,sl))*.7+sg);s.spec=mix(.12+.5*ro,.25,cover);
  float occ=carOcc(vP);s.ao*=mix(1.,occ,.75);
  /* (lamps light the bed under the water, not the water itself, and only a little of either: or they lie as pale puddles on a black mirror) */
  vec3 col=vec3(0.);if(dot(uSunCol,uSunCol)>1e-6){float sh=sunShadow(s.P,s.N,dist,gl_FragCoord.xy);gSunSh=sh;if(sh>0.)col+=brdfL(s,uSunDir,uSunCol*sh,uSunSoft);}
  {Surf l=s;l.diff=mix(alb*vec3(.62,.60,.56)*mix(vec3(1.),thru,.3),alb,cover);vec3 dl=dynLights(l);dl*=mix(1.,.30,smoothstep(.6,.9,(dl.r-max(dl.g,dl.b))/max(dl.r,1e-5)));   /* (the tail lamps' red: a breath of it) */
   col+=clusterLights(l)*.3+dl*mix(.10,.16,cover)+headlights(l)*mix(.22,.34,cover);}
  col=col*mix(1.,occ,.5)+skyFill(.5+.5*Nc.y)*s.diff*s.ao*(1.-F*(1.-cover));
  /* ---- the mirror: what stands on the water, and behind it the sky itself, stars and all */
  float wm=F*(1.-cover);vec3 R=reflect(-V,N);R.y=max(abs(R.y),.0008);float D=4000.;
  if(wm>.003){float px=2./(uProj[1][1]*uRes.y);vec4 k=skyDome4(R,max(log2((px*.8+sg*1.6)*float(textureSize(uSkyTex,0).x)*.1591549),0.));vec3 mir=skyLit(k);
    if(uStars>0.&&k.a>.1&&sg<.05){float w2=sg*1.4;mir+=starsNew(R,sqrt(px*px*.6+w2*w2),dot(mir,vec3(.33)))*k.a*k.a*px*px/(px*px+w2*w2*2.);}
    mir+=skySun(R,px*.6+sg*1.2)*k.a*k.a;
    if(uMi.x>.5){vec2 u0=gl_FragCoord.xy/uRes;float A0=textureLod(uMir,u0,0.).a,D0=A0>1.4&&A0<4e4?dist*max(A0/vCur.w-1.,0.):60.;vec2 u=mirAt(vP,R,D0);if(u.x>.001&&u.x<.999&&u.y>.001&&u.y<.999){vec4 c=textureLod(uMir,u,0.);if(c.a>1.4&&c.a<4e4){/* (a glint on the truck's steel is one dot of that small picture, a white square in the water: what is brighter than the sky is held back, all but the red of the tail lamps) */mir=min(c.rgb,vec3(60.));float mx=max(mir.r,max(mir.g,mir.b)),lm=(1.4+3.*uWa.y)*dot(uSkyHor*.36+uSkyZen*.64,vec3(.33));if(mx>lm)mir*=mix(1.,lm/mx,smoothstep(.10,.28,max(mir.g,mir.b)/max(mir.r,1e-4)));D=max(D0,.5);}}}
    col+=mir*wm;}
  /* ---- the blue: churned glow mud, and the water over it */
  if(uGw.w>0.){float J=wa.a*(1.-.25*cover*(1.-press))*mix(1.,.62+.76*gr.r,gk*.8),H=textureLod(uWake,gl_FragCoord.xy/uRes,3.2).a*.16+textureLod(uWake,gl_FragCoord.xy/uRes,4.6).a*.20;
    /* turquoise where it is strong, a deep blue where it is weak, nearly white where the wheel has only just been; and round it a shimmer in the water */
    if(J+H>.002){vec3 g=mix(vec3(.015,.13,.85),vec3(.045,.62,.95),smoothstep(.05,.62,J))*J+vec3(.42,.50,.42)*max(J-1.05,0.)*.8;col+=(g+vec3(.004,.085,.75)*H*(.55+.45*wm))*uGw.w;}}
  col=fogOver(col,vP,dist);
  /* by night a beach far off sinks into the haze: seen from its edge it would be one pale line, ruled along the horizon */
  {float q=(1.-uWa.y)*cover*.85*smoothstep(90.,520.,dist);if(q>.003)col=mix(col,hazeCol(-V),q);}
  if(any(equal(floatBitsToUint(col)&uvec3(0x7f800000u),uvec3(0x7f800000u))))col=vec3(0.);
  oCol=vec4(min(col,vec3(6e4)),clamp(vCur.w,0.,59000.));oNrm=vec4(octEnc(normalize(mix(vec3(0,1,0),Nc,cover))),mix(.05,.86,cover),0.);
  /* what is mirrored moves as the thing mirrored moves, the ground as the ground */
  oVel=(vCur.xy/vCur.w-vPrev.xy/vPrev.w)*.5;
  if(wm>.12){vec4 v=vec4(vP+vec3(R.x,-R.y,R.z)*D,1.),a=uVPnj*v,b=uPrevVP*v;if(a.w>.1&&b.w>.1)oVel=(a.xy/a.w-b.xy/b.w)*.5;}
}
#endif
