/* ================= SALT PAN: THE SPRAY =================
   The film's way of making water (lantern-engine, drive/parts/spray.js) in the game. Nothing here is moved from picture to picture: every bit of water has a
   number, and the number says when it left its wheel, how fast and which way; where it is now follows from that. All it needs is where the truck has been: a small
   table, 192 columns a sixtieth of a second apart, that the graphics program reads. Nothing of it is read by the driving.
   curtains (sheets of water off the front wheels), tails (what a turning tyre carries up), drops, haze, and a crown where a wheel comes down */
const SPRAY=(()=>{
const NC=192,HZ=60,ROWS=5,MAXC=6;
/* cells of a curtain, how many curtains, drops in the air, puffs of haze, how big the soft picture is, does the water shade itself, lamps */
const LV={mobile:{gr:[48,7],two:false,drops:30000,puffs:90,half:.5,tau:false,nl:4,crown:420},low:{gr:[56,8],two:false,drops:36000,puffs:110,half:.5,tau:false,nl:4,crown:600},
  medium:{gr:[80,10],two:true,drops:48000,puffs:160,half:.5,tau:true,nl:6,crown:1200},high:{gr:[120,13],two:true,drops:60000,puffs:240,half:.5,tau:true,nl:7,crown:2500}};
const lv=()=>LV[GFX.level]||LV.high;
const S={on:true,ready:false,off:false,k:1,mist:.7,sheet:.5,at:-99,crowns:[],n:0,area:0};
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lum=c=>c[0]*.2126+c[1]*.7152+c[2]*.0722;
const FSV='out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.-1.,1.,1.);}';
/* R long combed streaks, G broader ones, B clouds, A torn clouds */
const NOI=T=>`in vec2 vT;out vec4 o;${T}
float tm(vec2 m,vec2 n,float k){vec2 p=m*n,i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);
  #define Q(x,y) hh(mod(i+vec2(x,y),n),997.,k)
  return mix(mix(Q(0.,0.),Q(1.,0.),u.x),mix(Q(0.,1.),Q(1.,1.),u.x),u.y);}
void main(){vec2 m=vT;vec2 w=vec2(tm(m,vec2(4.),1.)-.5,tm(m,vec2(4.),2.)-.5)*.10;float a=tm(m,vec2(4.,61.),3.)*.5+tm(m,vec2(9.,127.),4.)*.5,b=tm(m,vec2(3.,17.),5.)*.6+tm(m,vec2(6.,37.),6.)*.4;
  float c=0.,k=.5,r=0.;vec2 n=vec2(4.);for(int i=0;i<5;i++){float q=tm(m+w,n,7.+float(i));c+=k*q;r+=k*(1.-abs(2.*q-1.));k*=.5;n*=2.;}o=vec4(a,b,c,r);}`;
const HEAD=`#define saturate(x) clamp(x,0.,1.)
uniform mat4 uM,uProj;uniform vec3 uCam;uniform float uNear,uFar;uniform vec3 uSunDir,uSunCol,uAmbUp,uAmbDn,uFogCol,uFogAmb;uniform float uFogDen;uniform vec3 uSkyZen,uSkyHor;
uniform float uSkyOn,uSkyGain,uSkyTurn;uniform vec3 uSkyFlash;uniform sampler2D uSkyTex;uniform sampler2D uNoi;uniform float uDt;uniform vec3 uRt,uUp,uVcam;uniform vec2 uKn;
vec3 skyDome(vec3 d,float lod){float e=asin(clamp(d.y,-1.,1.))*.63661977;vec2 q=vec2(atan(d.z,d.x)*.1591549431+uSkyTurn,sqrt(max(e,0.)));vec4 c=textureLod(uSkyTex,q,lod);return c.rgb*uSkyGain+uSkyFlash*(1.-.7*c.a);}
/* how far up a sheet the water gets at tread metre m, 1 the crest; lod: how much of that is smeared away */
float cutR(float m,float w,float lod){float b=textureLod(uNoi,vec2(w*.173+.11,m*.17),lod).b;return mix(.52,1.10,smoothstep(.26,.74,b));}
`;
const FLY=`uniform highp sampler2D uHis;uniform vec4 uHt;uniform vec4 uWh[4];uniform vec4 uHit[${MAXC}],uHiv[${MAXC}],uHix[${MAXC}];
/* a number 0..1 for a thing's own number n, and noise along a line */
float H(int n,int k){uint h=(uint(n)^(uint(k+1)*0x9E3779B1u))*0x85EBCA6Bu;h^=h>>13;h*=0xC2B2AE35u;h^=h>>16;return float(h>>8)/16777216.;}
float N1(float x,int k){float i=floor(x),f=x-i;f=f*f*(3.-2.*f);int n=int(i);return mix(H(n,k),H(n+1,k),f);}
/* wheel k as it was so many seconds ago: p its foot, V how the truck goes over the ground, h the way the wheel turns, r to the truck's right, v the speed, w how much
   it is in the water, sp how much faster its tread runs than the ground, m metres of tread, g how brightly the mud glows under it, lev the water's height, md how muddy */
struct E{vec3 p;vec2 V,h,r;float v,w,sp,m,g,lev,md;};
E em(float age,int k){float u=min(uHt.y+age*${HZ}.,uHt.z);int i=int(u),c0=(int(uHt.x)-i+${NC*2})%${NC},c1=(c0+${NC-1})%${NC};float f=u-float(i);
#define ROW(r) mix(texelFetch(uHis,ivec2(c0,r),0),texelFetch(uHis,ivec2(c1,r),0),f)
  vec4 a=ROW(0),b=ROW(1),W=uWh[k];E e;vec2 h=vec2(cos(b.x),sin(b.x));e.r=vec2(-h.y,h.x);vec2 o=W.x*h+W.y*e.r;e.lev=b.y;e.p=vec3(a.x+o.x,b.y+.01,a.y+o.y);e.V=a.zw;e.v=length(a.zw);
  e.w=ROW(2)[k];float s=ROW(3)[k];e.sp=abs(s);e.h=s<0.?-h:h;e.m=b.z+W.x*.9;e.md=b.w;e.g=ROW(4)[k];return e;}
/* where something thrown from p at v, slowed by the air at rate k, is after t seconds; and how fast it goes then */
vec3 fly(vec3 p,vec3 v,float k,float t){float e=exp(-k*t),f=(1.-e)/k,g=9.81/k;return vec3(p.x+v.x*f,p.y+(v.y+g)*f-g*t,p.z+v.z*f);}
vec3 flyV(vec3 v,float k,float t){float e=exp(-k*t),g=9.81/k;return vec3(v.x*e,(v.y+g)*e-g,v.z*e);}
/* how hard a wheel throws at v metres a second, 1 at 27: it soon has all the water there is */
float hard(float v){return 1.147*(1.-exp(-v/13.));}
#define FING 2.6
/* the crest of a curtain: long heaves, lumps, and fingers every 40 cm */
float finger(float m,int k,out float dm){float x=m*FING,i=floor(x),f=x-i;int n=int(i);float c=.32+.36*H(n,k+2),d=clamp((f-c)/.31,-1.,1.);d=1.-d*d;dm=(c-f)/FING;return d*d*(.35+.65*H(n,k+3));}
float crest(float m,int k){return .60+.52*N1(m*.15,k)+.18*N1(m*.47,k+1);}
/* a sheet is light: it leaves fast, and the air soon stops it. How fast it must leave to come h metres high */
float leadOf(E q,float sd){return smoothstep(.12,.60,dot(q.V,q.r*sd)/max(q.v,.5));}
float airS(E q,float sd){return mix(3.3,1.7,leadOf(q,sd));}
float rise(float h,float k){float a=sqrt(19.62*h);return a*(1.+.067*k*a*.51*.98);}
/* deep water: more of it, and higher */
float bigOf(E q){return uKn.x*(1.+.30*clamp(q.w-1.,0.,1.));}
/* the water a wheel pushes aside. e: 0 at the water, 1 the crest, more: fingers beyond it. ly 0 the outer curtain, 1 a steeper one inside it */
vec3 vSheet(E q,float e,int ly,int wh){vec4 W=uWh[wh];vec2 r=q.r*W.z;float sl=dot(q.V,r)/max(q.v,.5),lead=leadOf(q,W.z),trail=smoothstep(.10,.60,-sl),a=hard(q.v),b=bigOf(q);int k=wh*20+ly*7;
  float n=crest(q.m,k),n2=N1(q.m*.9+e*1.7,k+5)-.5,n3=N1(q.m*2.3+e*3.1,k+6)-.5,kd=mix(3.3,1.7,lead),up=rise(.50*pow(b,2.33)*a*a*mix(n*n,.70+.22*(n*n-.70),lead)*(1.+1.35*lead*clamp((b-1.)*1.25,0.,1.))*mix(1.,.62+.38*smoothstep(1.,1.5,b),lead)*(1.-.8*trail)*mix(.68,1.,step(0.,W.x)),kd),out_=4.3*pow(b,1.07)*a*(.65+.5*n)*mix(1.,.72,lead);
  if(ly==1){up*=1.10;out_*=.42;}
  float pe=e*(1.12-.12*e);float vr=dot(q.V,r),vh=dot(q.V,q.h);vec2 H2=q.V*(.20+.20*e)*(1.-lead)+(r*vr*mix(.30,1.36,smoothstep(0.,.55,e))+q.h*vh*(.35+.30*e))*lead+r*out_*(.22+.78*e+.26*n2+.10*n3)*mix(1.,.50,lead)*(1.-.5*trail)+q.h*(n2*5.+n3*1.5)*lead*e;
  return vec3(H2.x,up*pe*(1.+.20*n2+.07*n3)+.25*e,H2.y);}
/* what a turning tyre carries up and lets go: a 0 low and far .. 1 steep, s -1..1 across the tread */
vec3 vTail(E q,float a,float s,int wh){vec4 W=uWh[wh];int k=wh*20+13;float b=bigOf(q),w=q.sp,U=(2.2*pow(b,1.46)*hard(q.v)+.32*min(w,22.)*pow(b,1.2))*(.66+.42*N1(q.m*.30,k)+.14*N1(q.m*.9,k+1)),th=mix(.26,1.22,a),bk=(.30*q.v+.50*w)*cos(th);
  vec2 H2=q.V*.62-q.h*bk+q.r*(s*(.7+.05*U)+W.z*.35);return vec3(H2.x,U*sin(th),H2.y);}
float wetS(E q){return min(q.w,1.)*smoothstep(3.5,11.,q.v);}
float wetT(E q,int wh){return min(q.w,1.)*clamp(.30*smoothstep(7.,22.,q.v)+.85*smoothstep(2.,11.,q.sp),0.,1.)*mix(1.,.35,step(0.,uWh[wh].x));}
`;
const LIT=`uniform int uNL;uniform vec4 uLp[21];uniform vec3 uGnd,uMudC;uniform float uCap,uAk;uniform vec4 uGl;
#ifdef TAUON
uniform sampler2D uTau;
/* how much spray lies over a place, as the camera sees it: a small rough picture made beforehand */
float tau(vec3 P){vec4 c=uM*vec4(P,1.);if(c.w<.1)return 0.;return textureLod(uTau,c.xy/c.w*.5+.5,0.).r;}
#else
float tau(vec3 P){return 0.;}
#endif
float p5(float x){x=clamp(1.-x,0.,1.);float q=x*x;return .02+.98*q*q*x;}   /* how much water mirrors, seen at this slant (1 straight on) */
float hg(float m,float g){return (1.-g*g)/pow(1.+g*g-2.*g*m,1.5)*.0796;}
/* the world as a drop sees it: the sky, and under the horizon the water that mirrors it */
vec3 env(vec3 d,float lod){float y=abs(d.y);vec3 s=uSkyOn>.5?skyDome(vec3(d.x,max(y,.004),d.z),lod):mix(uSkyHor,uSkyZen,y);if(d.y<0.){float p=1.-y,q=p*p;p=.08+.9*q*q*p;s=s*p+uGnd*(1.-p);}return s;}
/* THE LIGHT IN THE SPRAY at P, seen from V away. A: what comes from all round, a cloud of drops gives nearly all of it back; darker deep inside and low down.
   F: from the sun and the lamps; little of it comes back, most goes on nearly the way it was going, so spray before a lamp is bright, and brightest where it is thin */
void light(vec3 P,vec3 V,out vec3 A,out vec3 F){float t0=tau(P),tu=tau(P+vec3(0.,.55,0.)),op=exp(-.62*tu-.10*t0);
  vec3 thr=uSkyOn>.5?skyDome(normalize(vec3(-V.x,.10+.8*max(-V.y,0.),-V.z)),6.5):mix(uSkyHor,uSkyZen,.2);
  A=((thr*.44+uAmbUp*.50)*mix(.36,1.,op)+uAmbDn*.22)*uAk+uSunCol*(.14*saturate(uSunDir.y)*exp(-.4*tu));   /* and what the light ground and the other drops throw back under a high sun */
  float mu=dot(-V,uSunDir),ts=(t0+tau(P+uSunDir*.6)+tau(P+uSunDir*1.5))*.333;F=uSunCol*(.055+.42*hg(mu,.72)+.10*hg(mu,.93))*exp(-.62*ts);
  vec3 c=vec3(0.);for(int i=0;i<uNL;i++){vec4 a=uLp[i*3],b=uLp[i*3+1],d=uLp[i*3+2];vec3 L=a.xyz-P;float ty=b.w,d2=dot(L,L),x=d2/(a.w*a.w);if(x>1.)continue;L*=inversesqrt(d2);bool sp=ty>.5&&ty<1.5;float at=1.-x*x;at=at*at/(d2+(sp?3.:.5));
    if(sp){float q=dot(-L,d.xyz),w=max(.5+.5*q,0.);w*=w;at*=smoothstep(d.w,d.w+.14,q)+.10*w*w;/* (the lit mist lights what stands beside the beam) */}if(at<=1e-5)continue;
    float m=dot(-V,L);c+=b.rgb*at*(.050+.30*hg(m,.70))*exp(-t0*mix(.25,.75,saturate(m)));}
  /* it never drowns the picture: how bright it may get follows how bright the evening is */
  F+=c/(1.+dot(c,vec3(.25,.65,.10))/uCap);}
/* the glow of fresh water: weak light goes over into a deeper blue, as it does on the ground; and how strong it is by its age */
vec3 glowC(float I){return uGl.rgb*vec3(mix(.25,1.,smoothstep(.2,1.4,I)),mix(.50,.88,smoothstep(.1,1.1,I)),1.)*uGl.w*I;}
float glowAt(float t){return exp(-t*2.7)*(1.-smoothstep(.60,1.15,t));}
float muddy(float md){return pow(md,.6);}
`;
const SOFT=`uniform highp sampler2D uDepth;uniform vec2 uOutRes;uniform float uIn;
float linz(float d){float z=d*2.-1.;return 2.*uNear*uFar/(uFar+uNear-z*(uFar-uNear));}
float soft(float vz,float r){return uIn>.5?1.:saturate((linz(textureLod(uDepth,gl_FragCoord.xy/uOutRes,0.).r)-vz)/r+.5);}
vec3 haze(vec3 c,float d){return mix(c,uFogCol+uFogAmb,1.-exp(-uFogDen*d*.8));}
`;
/* ---------- curtains, tails and crowns ---------- */
const SHV=HEAD+LIT+FLY+`uniform ivec2 uGr;uniform vec4 uLy[16];uniform vec2 uCo;out vec3 vP,vN,vA,vF,vG;out vec4 vQ;out vec3 vR;flat out vec3 vL;
/* uLy: what (0 1 curtains, 2 a tail, 3 a crown), its number, which wheel or crown, how strong */
vec3 pS(float ag,float e,int ly,float no,int k,out E q){q=em(ag,k);vec3 v=ly==2?vTail(q,.12+.80*e,no,k):vSheet(q,e,ly,k);vec3 p=q.p;if(ly==2){p.xz+=q.r*no*.13;p.y+=.05+.25*e;}else p.xz+=q.h*(e-1.)*.30;return fly(p,v,ly==2?1.9:airS(q,uWh[k].z),max(ag,0.));}
/* a crown: a round wall that leaves the water over a tenth of a second, its rim first, and opens as it rises. uHit: x z strength age, uHiv: vx vz number level */
vec3 pC(vec4 h,vec4 hv,float L,float w,float e){float q=h.z,sq=sqrt(q),sd=hv.z*97.,ph=w*6.2831853,c=cos(ph),d=sin(ph);
  float nn=clamp(.52+.20*sin(ph*3.+sd+L)+.12*sin(ph*7.+sd*1.7+L*2.),0.,1.),x=ph*(9.+floor(sq*5.))+sd+.8*sin(ph*4.+sd);nn+=.10*(.5+.5*sin(x))*e*e+.04*sin(x*2.7+1.)*e;
  float t=h.w-(1.-e)*.11*sq-L*.03,o=(1.4+2.9*sq)*(L>.5?.52:1.)*(.50+.50*e)*(.72+.55*nn),u=(1.2+3.9*sq)*(L>.5?1.15:.74)*(.28+.72*e)*(.55+.80*nn);vec3 p=vec3(h.x+c*.16*sq,hv.w,h.y+d*.16*sq);if(t<=0.)return p-vec3(0.,.02,0.);return fly(p,vec3(c*o+hv.x,u,d*o+hv.y),1.2,t);}
void main(){int i=gl_VertexID/uGr.y,j=gl_VertexID-i*uGr.y;vec4 L=uLy[gl_InstanceID];int ty=int(L.x),k=int(L.z);float e=float(j)/float(uGr.y-1),t,am,m,lh=.05,lev,gw,md,run=0.;vec3 a,b;bool cr=ty==3;
  if(cr){float w=float(i)/float(uGr.x-1);vec4 h=uHit[k],hv=uHiv[k];float q=min(h.z,4.),e1=e*1.06;t=h.w;vP=pC(h,hv,L.y,w,e1);a=pC(h,hv,L.y,w+.004,e1)-vP;b=pC(h,hv,L.y,w,e1+.02)-vP;am=min(1.,q*1.6);m=abs(2.*w-1.)*4.6*sqrt(q)+hv.z*7.;e=e1;vQ=vec4(m,e,t/(.36+.17*sqrt(q)),am);run=uDt*4.;lev=hv.w;gw=uHix[k].x;md=uHix[k].y;}
  else{t=max((uCo.x+float(i)-1.)*uCo.y,0.);E q,q2;e*=1.10;vP=pS(t,e,ty,L.y,k,q);a=pS(t+uCo.y*.5,e,ty,L.y,k,q2)-vP;b=pS(t,e+.05,ty,L.y,k,q2)-vP;am=ty==2?wetT(q,k)*.8:wetS(q)*(ty==1?.8:1.);
    /* run: how far the water runs past the lens while the shutter is open */
    float ld=leadOf(q,uWh[k].z);vec2 g=(ty==2?q.V*.62-q.h*(.25*q.v+.4*q.sp):q.V*mix(.30,.85,ld))-uVcam.xz;run=(length(g)+2.)*uDt;
    /* where a sheet comes down on the water again it is torn already: it thins out over a hand to a forearm, never along a line */
    lh=mix(.05,.14+.42*N1(q.m*1.9,k*20+ty*3+9),smoothstep(.05,.30,t));m=q.m;vQ=vec4(m,e,t/.80,am);lev=q.lev;gw=q.g;md=q.md;}
  vN=cross(a,b);float l=length(vN);vN=l>1e-7?vN/l:vec3(0.,1.,0.);
  vQ.w*=smoothstep(-.01,lh,vP.y-lev)*(cr?1.:smoothstep(0.,.016,t)*smoothstep(1.,.72,vQ.z))*L.w;vP.y=max(vP.y,lev-.02);
#ifndef TAU
  vec3 V=normalize(uCam-vP);light(vP,V,vA,vF);vG=glowC(glowAt(t)*gw*(cr?1.:1.35-.75*min(e,1.)));
#endif
  vec4 c=uM*vec4(vP,1.);vR=vec3(c.w,run,muddy(md));vL=vec3(L.xy,float(k));gl_Position=c;}`;
const TAUF=`in vec4 vQ;out vec4 o;uniform float uFade;void main(){float e=vQ.y;o=vec4(vQ.w*uFade*.55*(1.-smoothstep(.75,1.,e))*(1.-.6*vQ.z));}`;
const SHF=HEAD+LIT+SOFT+`in vec3 vP,vN,vA,vF,vG;in vec4 vQ;in vec3 vR;flat in vec3 vL;out vec4 o;uniform float uFade;
void main(){float m=vQ.x,e=vQ.y,u=vQ.z,fa=vQ.w,vZ=vR.x,md=vR.z;if(fa<.004||fa>1.05||e<-.01||e>1.14||u<-.01||u>1.05||vZ<.05)discard;   /* (slivers: the renderer's sums run away there) */
  /* a sheet that rushes by while the shutter is open: only its long streaks are left */
  float cr=vL.x>2.5?1.:0.,ta=vL.x>1.5&&vL.x<2.5?1.:0.,wn=mix(vL.z+vL.x*.37+vL.y*.71,vL.y*3.1,cr),mt=mix(m*.80,m,cr)+wn*3.7;vec2 p=vec2(mt,e*.92+vL.y*.31),px=dFdx(p),py=dFdy(p);
  float fp=max(length(px),length(py)),fm=max(abs(px.x),abs(py.x)),run=smoothstep(.03,.15,vR.y),far=smoothstep(3.2,5.2,log2(max(fp*1024.,1.)));
  vec3 V=normalize(uCam-vP),N=normalize(vN);if(dot(N,V)<0.)N=-N;float sd=soft(vZ,.12);if(sd<=0.)discard;
  /* jets run up the sheet from the wheel to the crest; what the shutter smears runs along it */
  float lj=log2(max(max(fm,vR.y*.6)*512.*.13,1.)),lc=log2(max(max(fm,vR.y*.6)*512.*.17,1.)),cu=cr>.5?.46+.58*cutR(m*1.6,wn,max(lc,3.)):cutR(m,wn,lc);if(e>cu*1.02+.50)discard;
  vec2 J2=textureLod(uNoi,vec2(e*.16+wn*.137,mt*.13+e*.05),lj).rg,S2=textureLod(uNoi,vec2(mt*.045+wn*.21,e*.62+wn*.37),log2(max(fp*512.*.6,1.))).rg,C2=textureLod(uNoi,vec2(mt*.16+wn*.21,e*.34+mt*.02),log2(max(fp*512.*.3,1.))).ba;
  float J3=textureLod(uNoi,vec2(e*.31+wn*.21,mt*.37-e*.04),lj+1.5).r,jet=smoothstep(.26,.74,J2.x*.34+J2.y*.38+J3*.28),st=smoothstep(.25,.75,S2.x*.5+S2.y*.5),clump=smoothstep(.25,.75,C2.x*.6+C2.y*.4),comb=mix(jet,st,run*.5)*.62+clump*.38,rope=comb;
  /* thick at the wheel, torn into jets towards the crest */
  float th=mix(-.04,1.,smoothstep(.05,.92,u+.16*(e-.5))),ds=(cu-e)*1.25+(comb-.52)*1.15-th*.62,body=smoothstep(-.05,.42,ds)*mix(.14+.36*far,1.,smoothstep(.12,.74,comb))*mix(1.,.70,ta);
  /* no straight cuts: a tail frays out below as it does above, a smeared sheet thins out before its last row, and none reaches the glass of the lens */
  float lo=smoothstep(0.,mix(mix(.30,.05,cr),.46,ta),e-mix(.16*(1.-cr),.30,ta)*(1.-comb)),hi=1.-smoothstep(.80,1.07-.03*cr,e+.12*(1.-comb));
  float al=min(body*lo*hi*fa*sd*uFade*(1.+.45*md),1.)*(uIn>.5?1.:smoothstep(.30,1.40,vZ));al*=smoothstep(.02,.38,abs(dot(N,V)));   /* where a rushing sheet folds away from the eye it thins out: else its fold is a line drawn with a ruler */
  if(al<.003)discard;
  float nv=max(dot(N,V),.02),F=p5(nv),foam=clamp((.62+.55*smoothstep(.25,.75,rope))*mix(1.,.72,smoothstep(.2,.9,u))*(1.+.6*md),0.,1.),as=al*foam,ag=al*(1.-foam)*.19;
  vec3 c=vA*(.42+rope)+vF*(1.55-1.05*rope);c=mix(c,c*uMudC,md);vec3 rl=vec3(0.),bg=vA*.55;
#ifdef TAUON
  if(ag>.02){vec3 R=reflect(-V,N);float sp=max(dot(R,uSunDir),0.);rl=env(R,4.5)*F*1.15+uSunCol*(pow(sp,120.)*2.2+pow(sp,14.)*.06);}
#endif
  c+=bg*.42*(1.-.6*rope)*(1.-md);bg*=mix(vec3(1.),uMudC*1.4,md*.85);
  vec3 col=c*as+(bg*(1.-F)+rl+vF*.10)*ag;float A=as+ag;col+=vG*al*(.22+1.05*rope*rope);if(A>1.){col/=A;A=1.;}
  col=mix(col,(uFogCol+uFogAmb)*A,1.-exp(-uFogDen*vZ*.8));
#ifdef MIR
  /* in the mirror's picture the fourth number says how far a thing is: it is painted in a second go, where there is enough water to be seen */
  if(uIn>1.5){if(A<.10)discard;o=vec4(0.,0.,0.,vZ);return;}
#endif
  o=vec4(col,A);}`;
/* ---------- drops: a point of light far away, a lens near by ---------- */
const DRV=HEAD+LIT+FLY+`uniform float uFr,uRate,uFade,uLife,uRmin,uRmul,uOutW;uniform int uN0;uniform vec2 uPix;
flat out vec4 vD;flat out vec4 vE;flat out vec3 vA,vF,vG;flat out float vM;out vec2 vQ;out float vZ;
void off(){gl_Position=vec4(2.,2.,2.,1.);vD=vE=vec4(0.);vA=vF=vG=vec3(0.);vQ=vec2(0.);vZ=1.;vM=0.;}
/* puts a drop of radius r at P going at v on the picture: drawn as long as it flies while the shutter is open */
void put(vec3 P,vec3 v,float r,float al,float glow,float k,float md,int cv){vec3 rel=(v-uVcam)*uDt*.5;vec4 a=uM*vec4(P-rel,1.),b=uM*vec4(P+rel,1.),c=uM*vec4(P,1.);if(a.w<.06||b.w<.06||abs(c.x)>c.w*1.25||abs(c.y)>c.w*1.3){off();return;}
  vec2 A=a.xy/a.w*uPix*.5,B=b.xy/b.w*uPix*.5,d=B-A;float l=length(d);vec2 t=l>.01?d/l:vec2(0.,1.);float w=r*abs(uProj[1][1])*uPix.y*.5/c.w,Wd=max(w,.60);l=min(l,uPix.x*.07);
  al*=pow(min(1.,w/Wd),1.15)*pow((2.*Wd)/(2.*Wd+l),mix(.62,1.05,smoothstep(1.,4.,Wd)))*smoothstep(.10,.35,c.w)*(1.-smoothstep(2.5,8.,Wd)*smoothstep(1.,3.5,l/Wd))*(1.-.6*smoothstep(5.,13.,Wd*1920./uPix.x));if(al<.004){off();return;}
  vec3 V=normalize(uCam-P),La,Lf;light(P,V,La,Lf);float h=l*.5+Wd+.75;
  vec2 q=vec2((cv&1)==1?1.:-1.,(cv&2)==2?1.:-1.),n=vec2(-t.y,t.x),C=c.xy/c.w*uPix*.5+n*q.x*(Wd+.75)+t*q.y*h;gl_Position=vec4(C/(uPix*.5)*c.w,c.z,c.w);vQ=vec2(q.x*(Wd+.75),q.y*h);
  /* what one small drop shows of the world: one bit of it, always the same */
  float q1=H(int(k*65535.),31),q2=H(int(k*65535.),32)*6.283,dl=q1*1.15;vec3 rd=normalize(-V*cos(dl)-(uRt*cos(q2)+uUp*sin(q2))*sin(dl)),e=env(rd,5.);
  vA=mix(La*(.85+1.3*q1),e,.25);vF=Lf*(.45+4.2*k*k*k);vA=mix(vA,vA*uMudC*.8,md);vF=mix(vF,vF*uMudC,md);float fg=1.-exp(-uFogDen*c.w*.8);vA=mix(vA,uFogCol,fg);vF*=1.-fg;
  vG=glowC(glow*(.55+2.0*k*k));vD=vec4(t,l*.5,Wd);vE=vec4(V,al*uFade);vZ=c.w;vM=md;}
#ifdef CROWN
void main(){int n=gl_VertexID>>2,cv=gl_VertexID&3,k=gl_InstanceID;vec4 h=uHit[k],hv=uHiv[k];float q=h.z,sq=sqrt(q),sd=floor(hv.z*97.);int s=int(hv.z*7919.)*8;
  float a=H(n+s,1),b=H(n+s,2),c=H(n+s,3),e=H(n+s,4),t=h.w-.10*sq*c;if(t<=0.){off();return;}float ph=a*6.2831853,nk=9.+floor(sq*5.),fi=floor(ph*nk/6.2831853+H(n+s,5)*.3+.5)/nk*6.2831853,an=b<.6?fi+(fract(a*37.)-.5)*.10:ph,
    nn=clamp(.5+.34*sin(an*3.+sd)+.16*sin(an*7.+sd*1.7)+.12*sin(an*17.+sd*2.3),0.,1.),o=(.6+4.2*sq)*(.2+.95*b)*(.5+nn),up=(1.+5.*sq)*(.10+.75*c*(.35+.65*e)+.25*(1.-b))*(.5+nn),kd=1.+2.*(1.-e)*(1.-e);vec3 v=vec3(cos(an)*o+hv.x,up,sin(an)*o+hv.y),
    P=fly(vec3(h.x+cos(an)*.2*sq,hv.w,h.y+sin(an)*.2*sq),v,kd,t);if(P.y<hv.w){off();return;}
  put(P,flyV(v,kd,t),min(.0019*min(8.,pow(1.-e*.99,-.52))*uRmul,.013),.95*smoothstep(1.8,1.3,h.w),glowAt(t)*uHix[k].x,H(n+s,9),muddy(uHix[k].y),cv);}
#else
void main(){int id=gl_VertexID>>2,cv=gl_VertexID&3,k=gl_InstanceID;int n=(uN0-id)*4+k;float t=(uFr+float(id))/uRate;if(t<=0.||t>uLife){off();return;}
  E q=em(t,k);if(q.w<.01){off();return;}float side=uWh[k].z;bool fr=uWh[k].x>0.;
  float a=H(n,0),b=H(n,1),c=H(n,2),d=H(n,3),z=H(n,4),f=H(n,5),wT=wetT(q,k)*(fr?.40:.50),wS=wetS(q)*(1.-(fr?.16:.46));int kk=k*20;bool tail=a<wT;if(!tail&&a>wT+wS){off();return;}
  /* the water comes off in clots and strings, not evenly: what leaves together flies together */
  float g1=N1(q.m*.62,kk+15),g2=N1(q.m*3.1,kk+16);if(d>(.16+1.25*g1*g2+.30*g2)*uKn.y){off();return;}
  vec3 v,p;float kd,al=1.;
  if(tail){float th=c*.92+.08*f;/* off the tread's blocks, one arc after the other */float x=q.m*3.6,fx=fract(x);t=max(t+(fx-.5)*.75/3.6/max(q.v+.4*q.sp,2.),0.);q=em(t,k);v=vTail(q,.10+.90*th*cutR(q.m,float(k)+.74,1.),(b+f-1.)*1.3,k)*(.78+.34*z);p=q.p;p.xz+=q.r*(b-.5)*.30;p.y+=.04+.30*th;kd=1.9*(.45+1.3*(1.-z)*(1.-z));}
  else{float dm,e;finger(q.m,kk,dm);bool rim=c<.62;if(rim){t-=dm*(.55+.42*d)/max(q.v+.4*q.sp,2.);if(t<=0.){off();return;}q=em(t,k);e=.72+.46*b*(.5+.5*f);}else e=sqrt(b)*.96+.02;e*=cutR(q.m,float(k)+(f<.36?1.08:0.),1.);
    v=vSheet(q,e,f<.36?1:0,k)*(.93+.16*z);p=q.p;kd=airS(q,side)*(.42+1.15*(1.-z)*(1.-z));al=rim?1.:.75*smoothstep(.02,.22,t);}
  vec3 jit=vec3(H(n,6),H(n,7),H(n,8))-.5;v+=jit*(.35+.055*length(v));
  /* one in forty is thumb thick */
  bool fat=id%40==0;float r0=fat?.0030:uRmin,r=min(r0*pow(max(1.-z*.997,1e-4),-.50),r0*13.)*(fat?1.:uRmul);r=min(r,max(.0085,uRmin*2.5));
  vec3 P=fly(p,v,kd,t);if(P.y<q.lev){off();return;}al*=smoothstep(0.,.02,t)*smoothstep(uLife,uLife*.8,t);
  put(P,flyV(v,kd,t),r,al,glowAt(t)*q.g,H(n,9),muddy(q.md),cv);}
#endif`;
const DRF=HEAD+LIT+SOFT+`flat in vec4 vD;flat in vec4 vE;flat in vec3 vA,vF,vG;flat in float vM;in vec2 vQ;in float vZ;out vec4 o;
void main(){vec2 p=vQ;float L=vD.z,Wd=vD.w,al=vE.w,y=max(abs(p.y)-L,0.)*sign(p.y),d=length(vec2(p.x,y)),cov=saturate(Wd-d+.5);cov*=1.-.95*smoothstep(.25,1.,abs(p.y)/(L+Wd))*smoothstep(.5,2.5,L/Wd);if(cov*al<.003)discard;
  float a=cov*al*soft(vZ,.05);vec3 c=vA+vF;
  if(Wd>1.7){float k=smoothstep(1.7,3.4,Wd);vec2 q=vec2(p.x,y)/Wd,sd=vec2(-vD.y,vD.x)*q.x+vD.xy*q.y;float r=min(length(sd),.985),dl=2.*(asin(r)-asin(r*.752));vec3 V=vE.xyz,rad=uRt*sd.x+uUp*sd.y;rad-=V*dot(rad,V);rad/=max(length(rad),1e-4);vec3 rd=normalize(-V*cos(dl)-rad*sin(dl)),N=V*sqrt(1.-r*r)+rad*r,rl=reflect(-V,N);
    /* the world upside down */
    float F=p5(sqrt(1.-r*r)),lod=clamp(6.5-log2(Wd),3.,6.);vec3 w=env(rd,lod);float sg=max(dot(rd,uSunDir),0.),sr=max(dot(rl,uSunDir),0.);
    vec3 b=w*(1.-F)*(1.-.35*r*r)+env(rl,lod)*F*1.6+uSunCol*(pow(sg,60.)*3.+pow(sr,300.)*9.)+vF*(.25+2.2*pow(max(1.-r,0.),3.))+vA*.12;b=mix(b,(vA+vF*.6)*(.30+.62*max(dot(N,normalize(vec3(0.,1.,0.)+V*.7)),0.)),vM*.97);c=mix(c,b,k);a*=mix(1.,.96,k);
    c+=vG*(k*(.4+1.4*pow(max(1.-r,0.),1.5))+1.-k);}
  else c+=vG;
  o=vec4(c*a,a);}`;
/* ---------- haze: what is too fine to see, and hangs for a second or two ---------- */
const MIV=HEAD+LIT+FLY+`uniform float uMf,uMr,uMs;uniform int uM0;out vec2 vQ,vS;flat out vec3 vA,vF,vG;flat out vec4 vD;out vec3 vZ;
void off(){gl_Position=vec4(2.,2.,2.,1.);vQ=vS=vec2(0.);vA=vF=vG=vZ=vec3(0.);vD=vec4(0.);}
void main(){int id=gl_InstanceID,k=id&3,j=id>>2,n=(uM0-j)*4+k;float t=(uMf+float(j))/uMr,a=H(n,31),b=H(n,32),c=H(n,33),e=H(n,34),L=1.1+1.3*a,u=t/L;if(u>=1.||t<=0.){off();return;}E q=em(t,k);if(q.w<.05){off();return;}
  bool fr=uWh[k].x>0.;vec2 r=q.r*uWh[k].z;float big=bigOf(q),lead=leadOf(q,uWh[k].z),h=hard(q.v);bool tl=!fr&&e<.6*smoothstep(2.,11.,q.sp);vec2 v;float vy;
  if(tl){float U=(1.5*pow(big,1.43)*h+.23*min(q.sp,22.)*pow(big,1.15))*(.5+.7*b),th=.3+.95*c,bk=(.3*q.v+.5*q.sp)*cos(th);v=q.V*.62-q.h*bk+r*(a-.4);vy=U*sin(th);}
  else{v=q.V*mix(.3,.7,lead)+r*4.*pow(big,1.08)*h*(.2+.8*a);vy=3.2*pow(big,1.45)*h*(1.+.5*lead)*b;}
  float f=(1.-exp(-2.2*t))/2.2,am=min(q.w,1.)*max(smoothstep(4.,17.,q.v),tl?smoothstep(3.,12.,q.sp):0.),sz=(.24+.18*h)*(1.+a*.5)+.68*sqrt(t)*(.55+.45*sqrt(big))*(.7+.5*c);
  vec3 P=vec3(q.p.x+v.x*f,max(q.lev+.10+vy*f-.06*t*t,q.lev+sz*.30),q.p.z+v.y*f);float al=.145*uMs*am*min(t*9.,1.)*pow(1.-u,1.35)*(fr?.75:1.)*(.70+.50*N1(float(n)*.11,9));if(al<.002){off();return;}
  int w=gl_VertexID;vec2 s=vec2((w&1)==1?1.:-1.,(w&2)==2?1.:-1.);float an=b*6.28+t*(c-.5)*.6;vS=vec2(cos(an)*s.x-sin(an)*s.y,sin(an)*s.x+cos(an)*s.y);vec3 X=P+(uRt*s.x+uUp*s.y)*sz,V=normalize(uCam-P);vec4 g=uM*vec4(X,1.);vQ=s;
#ifndef TAU
  light(P,V,vA,vF);vG=glowC(exp(-t*2.2)*.20*q.g);
#endif
  vD=vec4(al*smoothstep(.5,4.5,g.w),b*7.3,c+b*3.1,t);vZ=vec3(g.w,X.y-q.lev,muddy(q.md));gl_Position=g;}`;
const MTF=`in vec2 vQ;flat in vec4 vD;out vec4 o;void main(){float r=dot(vQ,vQ);if(r>1.)discard;r=1.-r;o=vec4(vD.x*r*r*1.8);}`;
const MIF=HEAD+LIT+SOFT+`in vec2 vQ,vS;flat in vec3 vA,vF,vG;flat in vec4 vD;in vec3 vZ;out vec4 o;
void main(){float r=dot(vQ,vQ);if(r>1.)discard;vec2 p=vS*.13+vD.yz;float n=texture(uNoi,p).b*.62+texture(uNoi,p*2.7+.3).a*.38,b=1.-r;b*=b;float a=vD.x*b*smoothstep(.34,.78,n+.24*b)*1.5*soft(vZ.x,.5)*smoothstep(0.,.22,vZ.y);if(a<.0015)discard;
  vec3 c=vA*(.72+.42*n+.16*vQ.y)+vF*1.5*(.6+.8*(1.-b));c=mix(c,c*uMudC,vZ.z*.75)+vG*(.5+n);o=vec4(haze(c,vZ.x)*a,a);}`;
const LAYF='in vec2 vT;out vec4 o;uniform sampler2D uSrc;void main(){o=textureLod(uSrc,vT,0.);if(o.a+o.g<.0015)discard;}';
/* ---------- made once ---------- */
let G,noi,his,quads,grid,P={},made='',tau,tauF,lay,layF,layW='';
const el=a=>{const v=gl.createVertexArray(),b=gl.createBuffer();gl.bindVertexArray(v);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,b);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,a,gl.STATIC_DRAW);gl.bindVertexArray(null);return {vao:v,b,n:a.length};};
const own=(n,v,f,d)=>{const p=G.program('spray '+n,v,f,d);p.own=true;return p;};
function init(TILE,full){G=R.G;noi=G.texture(512,512,'rgba8',{mips:true,wrap:'repeat',aniso:4});const f=G.target([noi]),B=G.program('spray noise',FSV,NOI(TILE));full(B,f);gl.bindTexture(gl.TEXTURE_2D,noi.t);gl.generateMipmap(gl.TEXTURE_2D);G.delTarget(f);
  const i=G.programs.indexOf(B);if(i>=0)G.programs.splice(i,1);gl.deleteProgram(B.p);his=G.texture(NC,ROWS,'rgba32f',{filter:'nearest'});
  const q=new Uint16Array(16000*6);for(let k=0,o=0;k<16000;k++){const a=k*4;q[o++]=a;q[o++]=a+1;q[o++]=a+2;q[o++]=a+2;q[o++]=a+1;q[o++]=a+3;}quads=el(q);programs();S.ready=true;}
function programs(){const q=lv(),d=q.tau?{TAUON:1}:{};for(const k in P){const i=G.programs.indexOf(P[k]);if(i>=0)G.programs.splice(i,1);gl.deleteProgram(P[k].p);}
  P={sheet:own('sheet',SHV,SHF,d),drops:own('drops',DRV,DRF,d),crown:own('crown',DRV,DRF,Object.assign({CROWN:1},d)),haze:own('haze',MIV,MIF,d),mir:own('sheet, mirrored',SHV,SHF,{MIR:1}),lay:own('lay',FSV,LAYF)};if(q.tau){P.sheetT=own('sheet thickness',SHV,TAUF,{TAU:1});P.hazeT=own('haze thickness',MIV,MTF,{TAU:1});}
  const [w,h]=q.gr,a=[];for(let i=0;i<w-1;i++)for(let j=0;j<h-1;j++){const v=i*h+j;a.push(v,v+h,v+1,v+1,v+h,v+h+1);}if(grid){gl.deleteVertexArray(grid.vao);gl.deleteBuffer(grid.b);}grid=el(new Uint16Array(a));made=GFX.level;}
/* ---------- where the truck has been ---------- */
const A=new Float32Array(NC*ROWS*4),X=new Float64Array(NC*3),wh=new Float32Array(16),air=[0,0,0,0],vy=[0,0,0,0];
let head=-1,valid=0,T=null,last=-1,yaw=0,met=0,lev=0,px=0,pz=0,mud=0,mudC=[1,1,1];
const wet=[0,0,0,0],spn=[0,0,0,0],glo=[0,0,0,0];
function reset(t,now){head=Math.floor(now*HZ);valid=0;T=t;last=now;met=0;yaw=Math.atan2(t.M[6],t.M[0]);for(let i=0;i<4;i++){air[i]=vy[i]=0;}A.fill(0);S.at=-99;S.crowns.length=0;}
function column(c,t,d){const i=((c%NC)+NC)%NC,v=t.v;X[i*3]=t.p[0]+v[0]*d;X[i*3+1]=lev;X[i*3+2]=t.p[2]+v[2]*d;const s=Math.hypot(v[0],v[2]),o=r=>(r*NC+i)*4;
  A[o(0)+2]=v[0];A[o(0)+3]=v[2];A[o(1)]=yaw;A[o(1)+2]=met+(s+.4*Math.max(Math.abs(spn[2]),Math.abs(spn[3]))+.3)*d;A[o(1)+3]=mud;for(let k=0;k<4;k++){A[o(2)+k]=wet[k];A[o(3)+k]=spn[k];A[o(4)+k]=glo[k];}}
/* once in every slice of driving, after the soil */
function car(t){if(!S.on||t!==GAME.car)return;const now=GAME.time,dt=now-last;if(t!==T||dt<0||dt>.5||Math.hypot(t.p[0]-px,t.p[2]-pz)>12+dt*80)reset(t,now);px=t.p[0];pz=t.p[2];if(dt<=0)return;last=now;
  const v=t.v,M=t.M,sp=Math.hypot(v[0],v[2]),fl=Math.hypot(M[0],M[6])||1,fx=M[0]/fl,fz=M[6]/fl;let y=Math.atan2(M[6],M[0]);y+=Math.round((yaw-y)/6.2831853)*6.2831853;yaw=y;
  const wl=mlWL(t.p[0],t.p[2]);let L=-1e9,md=0,mk=null,any=0;
  t.wheels.forEach((w,i)=>{if(i>3)return;const on=w.contact||w.hcIm>.008,wd=on?Math.max(w.mlWdE||0,w.hcIm>.008?.05:0):0,cp=w.cp;
    if(w.contact){const dx=cp[0]-t.p[0],dz=cp[2]-t.p[2],a=dx*fx+dz*fz,b=-dx*fz+dz*fx,sd=b<0?-1:1,o=i*4;wh[o]=a+(w.front?.10:-.16);wh[o+1]=b+sd*.13;wh[o+2]=sd;wh[o+3]=i;}
    wet[i]=on?sst(.006,.045,wd)+.9*sst(.22,.60,wd):0;const tr=w.w*w.R,g=Math.max(0,Math.abs(tr)-Math.abs(w.vl));spn[i]=tr<-.3?-Math.max(g,.01):g;glo[i]=w.contact?w.mlGlow||0:0;
    if(wet[i]>.01){any=1;L=Math.max(L,wl>-90?wl+MLS.h0:cp[1]+wd);const Q=mlWeights(cp[0],cp[2],MW),hole=Q.clay+Q.peat>.3||wl>.05&&Q.silt>.3;md=Math.max(md,hole?.25+.70*Math.min(1,Q.clay+Q.silt+Q.peat):.03+.08*Q.silt);if(hole)mk=hcsCol(w)||(Q.peat>Q.clay&&Q.peat>Q.silt?HCS_COL.peat:Q.clay>Q.silt?HCS_COL.gumbo:HCS_COL.mud);}
    /* a wheel comes down in the water: a crown */
    if(!on){air[i]+=dt;vy[i]=Math.min(v[1],air[i]>.05?vy[i]:0);}else{if(air[i]>.14&&vy[i]<-1.3&&wd>.012){const q=Math.pow(vy[i]/7.7,2)*(.6+.4*sst(.02,.10,wd));if(S.crowns.length>=MAXC)S.crowns.shift();S.crowns.push({x:cp[0],z:cp[2],y:wl>-90?wl+MLS.h0:cp[1]+wd,at:now,q:Math.min(q*1.5,5),v:[v[0]*.42,v[2]*.42],seed:(now*7.31+i*.37)%1,g:glo[i],md:md});S.at=now;}air[i]=vy[i]=0;}});
  if(L>-1e8)lev=L;else if(!any&&now-S.at>1)lev=t.wheels[0].cp[1];if(any){mud+=(md-mud)*Math.min(1,dt*6);if(mk)mudC=mk;if(sp>3||Math.abs(spn[2])>2||Math.abs(spn[3])>2)S.at=now;}
  met+=(sp+.4*Math.max(Math.abs(spn[2]),Math.abs(spn[3]))+.3)*dt;if(met>40000&&now-S.at>3.2)met=0;
  const c=Math.floor(now*HZ);for(let k=Math.max(head,c-NC+4);k<=c;k++)column(k,t,k/HZ-now);valid=Math.min(NC-3,valid+Math.max(0,c+1-head));head=c+1;column(head,t,head/HZ-now);}
const MW={};
/* ---------- the numbers for the painters ---------- */
const eye0=[0,0,0],vcam=[0,0,0];let camT=-1,camCut=0;
const lp=new Float32Array(84);let nl=0;
function lamps(U,c,most){const L=[],D=U.uDyn,add=(q,k)=>{const d=Math.hypot(q[0]-c[0],q[1]-c[1],q[2]-c[2]);if(d<q[3]+4)L.push([lum([q[4],q[5],q[6]])*k/(d*d+3),q]);};for(let i=0;i<U.uNDyn;i++)add(D.subarray(i*12,i*12+12),1);
  const h=U.uHL;if(h&&h[3]>0)add([(h[0]+h[4])/2,(h[1]+h[5])/2,(h[2]+h[6])/2,h[19],h[16]*.6,h[17]*.6,h[18]*.6,1,h[8],h[9],h[10],.80],1);L.sort((a,b)=>b[0]-a[0]);nl=Math.min(most,L.length);for(let i=0;i<nl;i++)lp.set(L[i][1],i*12);}
const uHt=new Float32Array(4),uKn=new Float32Array(2),uHit=new Float32Array(MAXC*4),uHiv=new Float32Array(MAXC*4),uHix=new Float32Array(MAXC*4),uLy=new Float32Array(64),uGl=[.05,.55,1,0],uMudC=[0,0,0],uGnd=[0,0,0],uCo=[0,0],DT=.006;
let nLy=0,now=0,far=8,ppm=90;
function numbers(R,U){const q=lv(),t=T,B=R.camBasis,C=U.uCam;now=last;
  for(let i=0;i<NC;i++){A[i*4]=X[i*3]-RO[0];A[i*4+1]=X[i*3+2]-RO[2];A[(NC+i)*4+1]=X[i*3+1]-RO[1];}G.upload(his,A);
  uHt[0]=((head%NC)+NC)%NC;uHt[1]=Math.max(0,head-now*HZ);uHt[2]=Math.max(0,valid-1.001);
  const film=HC_FILMC.has(APP.cam)&&!APP.orbit,cam=CAMS[APP.cam];S.big=S.force||(film?1.8:cam==='Hood'?1.0:1.45);uKn[0]=S.big;S.sheet=film?.75:.46;uKn[1]=S.k;
  /* the lens: how it goes over the ground, for the streaks */
  const ex=C[0]+RO[0],ey=C[1]+RO[1],ez=C[2]+RO[2],d=now-camT;if(d>.004){const a=(ex-eye0[0])/d,b=(ey-eye0[1])/d,c=(ez-eye0[2])/d;if(d<.3&&Math.hypot(a,b,c)<90){vcam[0]=a;vcam[1]=b;vcam[2]=c;}else{vcam[0]=t.v[0];vcam[1]=0;vcam[2]=t.v[2];}eye0[0]=ex;eye0[1]=ey;eye0[2]=ez;camT=now;}else if(d<0)camT=now;
  far=Math.max(2.5,Math.hypot(ex-t.p[0],ey-t.p[1],ez-t.p[2]));ppm=R.H*.5*Math.abs(U.uProj[5])/far;lamps(U,[t.p[0]-RO[0],lev+.5-RO[1],t.p[2]-RO[2]],q.nl);
  const night=lum(U.uSkyHor);uGl[3]=SHEET.glow*1.35;S.cap=.10+1.9*night;S.ak=1.25+.65*(1-sst(.01,.15,night));for(let i=0;i<3;i++){uMudC[i]=cl(.07+(mudC[i]||.07)*3.5);uGnd[i]=U.uAmbUp[i]*(.27*(1-mud)+mud*(mudC[i]||.07)*1.1);}
  /* the sheets there are to paint: the curtains and tails of four wheels, then the crowns */
  nLy=0;const sheet=(a,b,c,d)=>{uLy.set([a,b,c,d],nLy++*4);};if(now-S.at<1)for(let i=0;i<4;i++){if(i<2){sheet(0,0,i,1);if(q.two)sheet(1,1,i,1);}else{sheet(2,.35,i,1);if(q.two)sheet(0,2,i,1);}}
  for(let i=S.crowns.length-1;i>=0;i--)if(now-S.crowns[i].at>1.8||now<S.crowns[i].at)S.crowns.splice(i,1);
  S.crowns.forEach((c,i)=>{const o=i*4,s=c.q*Math.min(S.big,1.6),tt=now-c.at;uHit.set([c.x-RO[0],c.z-RO[2],s,tt],o);uHiv.set([c.v[0],c.v[1],c.seed,c.y-RO[1]],o);uHix.set([c.g,c.md,0,0],o);if(tt<.36+.17*Math.sqrt(s)&&nLy<16){sheet(3,0,i,1);if(q.two&&nLy<16)sheet(3,1,i,1);}});
  const hc=.80/(q.gr[0]-3);uCo[1]=hc;uCo[0]=now/hc-Math.floor(now/hc);
  /* how much of the picture it covers, roughly, in whole pictures: a big splash must not make the automatic quality step down */
  const s=Math.hypot(t.v[0],t.v[2]),h=.5*Math.pow(S.big,2.33)*Math.pow(1.147*(1-Math.exp(-s/13)),2)+.3,K=U.uProj[0]*U.uProj[5]*.25/(far*far);S.area=now-S.at<1?Math.min(3,(s*.4+1)*h*K*nLy*.6):0;for(const c of S.crowns)S.area+=Math.min(1.5,c.q*5*K*Math.max(0,1-(now-c.at)));}
function set(p,U,M,w,h,mir){G.use(p);G.set(p,U);const B=R.camBasis,u=(k,v)=>G.uni(p,k,v);u('uM',M);u('uIn',mir||0);u('uOutRes',[w,h]);u('uPix',[w,h]);u('uDt',DT);u('uVcam',vcam);u('uRt',B.r);u('uUp',B.up);u('uKn',uKn);u('uHt',uHt);u('uWh',wh);u('uHit',uHit);u('uHiv',uHiv);u('uHix',uHix);
  u('uNL',nl);u('uLp',lp);u('uGnd',uGnd);u('uMudC',uMudC);u('uCap',S.cap);u('uAk',S.ak);u('uGl',uGl);u('uGr',lv().gr);u('uLy',uLy);u('uCo',uCo);u('uFade',p===P.drops||p===P.crown?1:S.sheet);
  G.tex(p,R.seenRanges);G.tex(p,{uHis:his,uNoi:noi,uDepth:R.dT});if(tau)G.tex(p,{uTau:tau});return p;}
const sheets=(p,U,M,w,h,m)=>{if(!nLy)return;set(p,U,M,w,h,m);gl.bindVertexArray(grid.vao);gl.drawElementsInstanced(gl.TRIANGLES,grid.n,gl.UNSIGNED_SHORT,0,nLy);GLC.n++;S.n+=grid.n/3*nLy;};
const hazes=(p,U,M,w,h)=>{const q=lv(),r=q.puffs/4/2.4;set(p,U,M,w,h);G.uni(p,'uM0',Math.floor(now*r));G.uni(p,'uMf',now*r-Math.floor(now*r));G.uni(p,'uMr',r);G.uni(p,'uMs',S.mist*Math.sqrt(40/r));gl.bindVertexArray(empty());gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,q.puffs);GLC.n++;S.n+=q.puffs*2;};
let ev;const empty=()=>ev||(ev=gl.createVertexArray());
/* (a third fewer drops when the automatic quality has nothing else left to give up) */
function drops(U,M,w,h){const q=lv(),n=Math.min(16000,Math.round(q.drops/4*(HCSELF.step>=3?.66:1))),life=1.25,r=n/life;gl.bindVertexArray(quads.vao);
  if(now-S.at<life){const p=set(P.drops,U,M,w,h);G.uni(p,'uRate',r);G.uni(p,'uN0',Math.floor(now*r));G.uni(p,'uFr',now*r-Math.floor(now*r));G.uni(p,'uLife',life);G.uni(p,'uRmin',cl(.14/ppm,.0011,.006));G.uni(p,'uRmul',Math.pow(Math.max(1,60000/r),.36));gl.bindVertexArray(quads.vao);gl.drawElementsInstanced(gl.TRIANGLES,n*6,gl.UNSIGNED_SHORT,0,4);GLC.n++;S.n+=n*8;}
  if(S.crowns.length){const p=set(P.crown,U,M,w,h);G.uni(p,'uRmul',Math.pow(2500/q.crown,.30));gl.bindVertexArray(quads.vao);gl.drawElementsInstanced(gl.TRIANGLES,q.crown*6,gl.UNSIGNED_SHORT,0,S.crowns.length);GLC.n++;S.n+=q.crown*2*S.crowns.length;}}
const over=()=>{gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.disable(gl.CULL_FACE);gl.disable(gl.DEPTH_TEST);gl.disable(gl.SCISSOR_TEST);gl.depthMask(false);};
/* after the picture is finished and before its glare: soft things into a picture half the size, that laid over; then the drops, sharp */
let done=-1;const awake=()=>S.on&&!S.off&&S.ready&&!showActive()&&!DEVW.off.fx&&!reduce&&T&&T===GAME.car&&!T.rt&&(last-S.at<2.5||S.crowns.length>0);
function once(R,U){if(made!==GFX.level)programs();if(done!==GFX.frame){done=GFX.frame;numbers(R,U);}}
/* the curtains once more, upside down, into the picture of what stands on the water */
function mirror(R,U2,M,w,h){if(!awake())return;once(R,R.U);if(!nLy)return;gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);gl.disable(gl.CULL_FACE);gl.colorMask(true,true,true,false);sheets(P.mir,U2,M,w,h,1);gl.disable(gl.BLEND);gl.colorMask(false,false,false,true);sheets(P.mir,U2,M,w,h,2);gl.colorMask(true,true,true,true);gl.depthMask(true);}
function particles(R,U){S.n=0;if(!awake())return;const hz=last-S.at<2.5;once(R,U);
  const q=lv(),M=U.uVPnj,w=Math.max(64,Math.round((R.iw||R.W)*q.half)),h=Math.max(32,Math.round((R.ih||R.H)*q.half)),key=w+'x'+h+q.tau;
  if(layW!==key){layW=key;for(const x of [lay,tau])if(x)G.del(x);for(const x of [layF,tauF])if(x)G.delTarget(x);tau=tauF=null;lay=G.texture(w,h,'rgba16f');layF=G.target([lay]);if(q.tau){tau=G.texture(Math.max(8,w>>2),Math.max(8,h>>2),'r16f');tauF=G.target([tau]);}}
  over();gl.clearColor(0,0,0,0);
  if(q.tau){G.bind(tauF);gl.clear(gl.COLOR_BUFFER_BIT);gl.blendFunc(gl.ONE,gl.ONE);if(hz)hazes(P.hazeT,U,M,w>>2,h>>2);sheets(P.sheetT,U,M,w>>2,h>>2);over();}
  if(hz||nLy){G.bind(layF);gl.clear(gl.COLOR_BUFFER_BIT);if(hz)hazes(P.haze,U,M,w,h);sheets(P.sheet,U,M,w,h);G.bind(R.mbFB);G.use(P.lay);G.tex(P.lay,{uSrc:lay});gl.bindVertexArray(empty());G.fullscreen();GLC.n++;}else G.bind(R.mbFB);
  drops(U,M,R.W,R.H);gl.bindVertexArray(null);gl.depthMask(true);HCS.area+=S.area;}
return Object.assign(S,{init,car,particles,mirror,programs,data:()=>({A,X,wh,uHt,vcam,uLy,nLy,nl,lp,wet,spn,glo,head,valid,lev,mud,mudC,uMudC,far,ppm})});})();
