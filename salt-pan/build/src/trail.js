/* ================= SALT PAN: WHAT THE WHEELS LEAVE BEHIND =================
   Every wheel keeps a row of places, 25 a second, for as long as the blue glows. From them two bands are painted into one small picture that the sheet reads
   (red, green: the slope of the fine waves that run out from the track; blue: how churned the water is; alpha: how brightly the mud glows there).
   Nothing here is read by the driving. The solved ripples round the truck (MLRP) stay what they were.
   On a laptop (Medium and up) the rows are longer, and a third band is painted from them into two more pictures: the track itself, sharp to the centimetre
   (tracks(), further down), where the soil the driving reads has one number every 8 cm */
const TRAIL=(()=>{
const GLOW_LEN=9;                                         /* seconds until the last of the blue is gone: the one number for its length */
const NR=8,WL=3,WT=7;let N=Math.ceil(GLOW_LEN*26)+4,NN=N+1,F=12,A=new Float32Array(NN*NR*F),X=new Float64Array(NN*NR*2);
const S={LEN:GLOW_LEN,ready:false,on:true,rows:[],lit:new WeakMap(),glowing:-99,waving:-99,off:{wave:false,glow:false},k:1,up:5.5,lap:0,KEEP:0};
let vao,vb,pW,pG,pT,tear,line,rox=0,roz=0,d0=1e9,d1=-1;
for(let r=0;r<NR;r++)S.rows.push({t:null,w:null,h:-1,m:0,at:-99,c:-99,n:0});
for(let i=0;i<NN*NR;i++)A[i*F+11]=-1;
const BANDV=()=>`layout(location=0) in vec4 a0;layout(location=1) in vec4 b0;layout(location=2) in vec4 c0;layout(location=3) in vec4 a1;layout(location=4) in vec4 b1;layout(location=5) in vec4 c1;
uniform mat4 uVP;uniform vec4 uK;uniform vec2 uPx;out vec4 vA;out vec4 vB;
/* a: x, y, z, born. b: across the track (x, z), metres gone, depth. c: strength of the wave, of the glow, half a tyre's width, joined to the one before */
void main(){float e=float(gl_VertexID>>1),sd=float(gl_VertexID&1)*2.-1.;vec4 a=mix(a0,a1,e),b=mix(b0,b1,e),c=mix(c0,c1,e);float age=uK.x-a.w,old=uK.x-a1.w;
  if(gl_InstanceID%${NN}==${N}||c1.w<.5||old>uK.y||old<-.5||max(c0[int(uK.z)],c1[int(uK.z)])<=.002){gl_Position=vec4(2.,2.,2.,1.);vA=vB=vec4(0.);return;}
  float t=clamp(age,0.,uK.y),hw=uK.z<.5?min(${WL}.,.42+.52*t):c.z*(1.25+1.5*sqrt(t))+${S.lap?'.80':'.10'};
  vec4 p=uVP*vec4(a.xyz,1.),q=uVP*vec4(a.xyz+vec3(b.x,0.,b.y)*sd*hw,1.);float dim=1.;
  /* a line thinner than a dot would flicker: it is kept at least that wide, and is dimmer instead */
  if(uK.z>.5&&p.w>.2&&q.w>.2){vec2 s=(q.xy/q.w-p.xy/p.w)*uPx;float l=length(s),m=1.7;if(l<m){vec2 u=l>1e-4?s/l:vec2(0.,sd);q=p;q.xy+=u*m/uPx*p.w;dim=pow(max(l,.02)/m,.55);}}
  gl_Position=q;vA=vec4(sd*hw,t,b.z,b.w);vB=vec4(b.xy*sd,c[int(uK.z)]*dim,c.z);}`;
/* the waves, and the churned middle torn into threads */
const WAVEF=`in vec4 vA;in vec4 vB;out vec4 o;uniform highp sampler2DArray uL;uniform sampler2D uTear;
void main(){float d=vA.x,t=max(vA.y,0.),m=vA.z,amp=vB.z,s=sign(d);vec2 n=normalize(vB.xy+1e-5);
  /* no two hand's breadths of the track press alike: the lines run uneven, break and fade */
  vec4 q=textureLod(uTear,vec2(m*.19,s*.21+.31),1.5),q2=textureLod(uTear,vec2(m*.047+.4,s*.17+.6),0.);
  float a=abs(d)+(q.r-.5)*.16*smoothstep(0.,.5,t)+(q2.r-.5)*.30*smoothstep(.3,3.,t);
  /* worked out for three depths of water, mixed by the depth under the wheel */
  float z=vA.w<.15?smoothstep(.03,.15,vA.w):1.+smoothstep(.15,.40,vA.w);vec2 u=vec2(a/${WL}.,t/${WT}.);float z0=min(floor(z),1.);vec2 l=mix(texture(uL,vec3(u,z0)).rg,texture(uL,vec3(u,z0+1.)).rg,z-z0);
  float k=amp*(.45+1.1*q.r)*(.55+.9*q2.r)*(1.-smoothstep(${(WL-.6).toFixed(1)},${WL}.,abs(d)))*(1.-smoothstep(${WT-2}.,${WT}.,t))*smoothstep(0.,.07,t);
  float ch=exp(-d*d/((.20+.17*t)*(.20+.17*t)))*exp(-t*.75);o=vec4(n*l.r*k,ch*min(amp*.9,1.)*(.15+1.4*smoothstep(.35,.75,texture(uTear,vec2(m*.42,d*.42)).r*.6+q2.r*.4)),0.);}`;
/* the blue. First a white-hot line under the tyre; then the whole track boils with light, brightest along its two edges; it tears into threads that lie the way
   the wheel went, and those go out one by one; last a deep blue rests along the edges of the rut */
const GLOWF=`in vec4 vA;in vec4 vB;out vec4 o;uniform sampler2D uTear;uniform float uLen;   /* (an age a hair below nought has no root: one such dot blinked as a dark box) */
void main(){float d=vA.x,t=max(vA.y,0.),m=vA.z,g=vB.z,w=vB.w,fw=fwidth(d),near=1.-smoothstep(.10,.40,fw),fine=1.-smoothstep(.03,.14,fw),L=uLen;if(g<=0.)discard;
  vec4 e=texture(uTear,vec2(m*.42,d*.42)),e2=texture(uTear,vec2(m*.15+.3,d*.62+m*.021)),e3=texture(uTear,vec2(m*.061+.7,d*.23+.2+m*.008));
  float old=min(t*1.4,1.),wob=(e3.r-.5)*.60+(e2.r-.5)*.45,hw=w*(1.+.42*sqrt(t))*(1.+wob*old),da=abs(d+(e3.g-.4)*.06*old),W=max(w*.7,.6*fw);
  float hot=exp(-d*d/(W*W))*exp(-t*5.)*2.1;
  float lump=mix(.5,e.r*.34+e2.r*.40+e3.r*.26,near),th=mix(.12,.60,smoothstep(0.,L*.42,t)),soft=mix(.9,.30,near),live=smoothstep(th,th+soft,lump+.12);
  float body=exp(-pow(da/max(hw*1.08,fw),4.)),edw=max(.030+.028*t,fw*.7),ed=exp(-pow((da-hw)/edw,2.))*near,thr=mix(.45,smoothstep(.42,.80,e2.a*.55+e.r*.45),near);
  float mid=live*(body*(.05+1.15*mix(thr*thr,thr*.6,exp(-t*3.))+.40*e.g*thr*fine)+ed*(.35+.80*e2.r))*(.60*exp(-t/(L*.06))+.95*exp(-t/(L*.26)))*(1.-smoothstep(L*.42,L*.72,t));
  /* sparks, near by only: a few points that stay a moment longer than what is round them */
  float sp=e.b*smoothstep(.55,.85,e2.g)*exp(-pow(da/(hw*1.5),2.))*exp(-t/(L*.20))*fine*.8;
  float rest=(ed*.62+body*mix(.45,.16+.55*e3.r*e2.r,near))*.17*smoothstep(.2,1.4,t)*(1.-smoothstep(L*.55,L,t));
  o=vec4(0.,0.,0.,(hot+mid+sp+rest)*g);}`;
/* ---- the track, sharp (laptop) ----
   How deep the wheel sank is asked of the soil itself, in the middle of the track, so it fills, dries and is driven over as the soil is; the shape round it is drawn here:
   a flat floor with the tyre's own print, steep walls, two lips of crumbs, and where the truck slides a scraped band with the ground heaped up on its outer side.
   The band has several columns, and each point of it stands on the ground or the water it covers, as the sheet does */
const COLS=()=>[0,6,10,14][S.lap],TRACKV=()=>`layout(location=0) in vec4 a0;layout(location=1) in vec4 b0;layout(location=2) in vec4 c0;layout(location=3) in vec4 a1;layout(location=4) in vec4 b1;layout(location=5) in vec4 c1;layout(location=6) in vec4 d0;layout(location=7) in vec4 d1;
uniform mat4 uVP;uniform vec4 uK,uPl,uPw;uniform highp sampler2D uMLt,uMLd;out vec4 vA;out vec4 vB;out vec4 vC;out vec2 vW;
void main(){float e=float(gl_VertexID&1),sd=float(gl_VertexID>>1)/${COLS().toFixed(1)}*2.-1.;vec4 a=mix(a0,a1,e),b=mix(b0,b1,e),c=mix(c0,c1,e),d=mix(d0,d1,e);float old=uK.x-a1.w;
  if(gl_InstanceID%${NN}==${N}||c1.w<.5||old>uK.y||old<-.5){gl_Position=vec4(2.,2.,2.,1.);vA=vB=vC=vec4(0.);vW=vec2(0.);return;}
  float hw=c.z*(1.+.85*min(abs(d.x),1.)),x=sd*(hw+.27);vec3 q=a.xyz+vec3(b.x,0.,b.y)*x;vec2 o=abs(q.xz-uPw.xy);
  if(uPw.w>0.&&max(o.x,o.y)<uPw.w-2.){vec2 w=(q.xz-uPl.xy)*uPw.z;float g=textureLod(uMLd,w,0.).r+textureLod(uMLt,w,0.).r;q.y=b.w>0.?max(g,q.y):g;}
  gl_Position=uVP*vec4(q,1.);vA=vec4(x,clamp(uK.x-a.w,0.,uK.y),b.z,hw);vB=vec4(b.xy,float(gl_InstanceID/${NN})*.731,c.w);vC=d;vW=q.xz;}`;
const TRACKF=()=>`in vec4 vA;in vec4 vB;in vec4 vC;in vec2 vW;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;uniform sampler2D uTear;uniform highp sampler2D uMLt;uniform vec4 uK,uPl,uPw;
/* a band of half width w round c, its edges as soft as s */
float band(float d,float c,float w,float s){return smoothstep(-s,s,d-c+w)-smoothstep(-s,s,d-c-w);}
float D,H,hw,sf,oS,Sd;
float prof(float d){return -D*band(d,0.,hw-.010,.020+sf)+H*band(d*Sd,hw+.050+.05*oS,.022+.03*oS,.045+.05*oS+sf);}
/* a mud tyre: two rows of blocks in the middle, set askew, and the big lugs of the shoulders */
float lug(vec2 q,float w){float a=abs(q.x),s=q.x>0.?.5:0.,ph=fract(q.y/.098+a*.50+s),b=smoothstep(0.,.10+w,ph)*(1.-smoothstep(.60,.72+w,ph))*smoothstep(.03,.10,a)*(1.-smoothstep(.46,.53,a)),p2=fract(q.y/.098+.3+s-a*.18);
  return max(b,smoothstep(0.,.10+w,p2)*(1.-smoothstep(.50,.62+w,p2))*smoothstep(.57,.64,a)*(1.-smoothstep(.97,1.05,a)));}
void main(){float d=vA.x,t=vA.y,m=vA.z,sk=clamp(vC.x,-1.,1.),ask=abs(sk),spin=vC.y,k=1.-smoothstep(uK.y*.72,uK.y,t),fd=fwidth(d),fm=fwidth(m),fw=max(fd,fm);vec2 n=normalize(vB.xy+1e-5),tg=vec2(n.y,-n.x);if(k<=.003)discard;
  /* what the soil says about the middle of the track: how deep, and is it pressed at all (raked, driven over, filled: it knows) */
  vec2 c=vW-n*d,o=abs(c-uPw.xy);float in_=uPw.w>0.?1.-smoothstep(uPw.w-9.,uPw.w-2.,max(o.x,o.y)):0.;vec4 s0=textureLod(uMLt,(c-uPl.xy)*uPw.z,0.),s1=textureLod(uMLt,(c+n*vA.w*.45-uPl.xy)*uPw.z,0.),s2=textureLod(uMLt,(c-n*vA.w*.45-uPl.xy)*uPw.z,0.);
  k*=mix(1.,smoothstep(.06,.34,max(s0.b,max(s1.b,s2.b))),in_);if(k<=.003)discard;
  float lm=log2(max(fm,1e-5)*float(textureSize(uTear,0).x));
  #define TE(u,s) textureLod(uTear,u,max(lm+s,0.))
  vec4 e1=TE(vec2(m*.085+vB.z,vB.z*.29+.1),-3.6),e2=TE(vec2(m*.31+vB.z*.7,vB.z*.19+.6),-1.7);
  sf=.5*fd;Sd=d>0.?1.:-1.;hw=vA.w*(1.+.14*(e1.r-.5)+.10*(e2.r-.5));D=mix(.006,clamp(-(s0.r*.5+s1.r*.25+s2.r*.25),0.,.30),in_);
  /* a sideways wheel shoves the ground out over one side and hardly any over the other */
  float ou=smoothstep(.05,.45,ask),q1=Sd>0.?e2.r*.75+e1.r*.30:TE(vec2(m*.29+vB.z+.5,.337),-1.8).r*.75+e1.r*.30;oS=sk*Sd>0.?ou:0.;
  H=(.002+.42*D)*smoothstep(.12,.74,q1)*(sk*Sd>0.?1.+.8*ou:1.-.7*ou);H=min(H,.07);
  float ee=max(.006,sf),h=prof(d),sx=(prof(d+ee)-prof(d-ee))/(2.*ee),sm=0.,ins=band(d,0.,hw,.018+sf),lip=band(d*Sd,hw+.048+.05*oS,.040+.03*oS,.035+.04*oS+sf)*smoothstep(.001,.008,H+.004*spin);
  float fi=1.-smoothstep(.012,.045,fw),pd=mix(.0035,.013,smoothstep(.002,.030,D))*(1.-.40*spin)*(1.-smoothstep(.10,.45,ask))*ins*fi;
  if(pd>.0002){vec2 q=vec2(d/hw,m);float w=clamp(fm*5.,0.,.25),f=lug(q,w),fx=lug(q+vec2(.05,0.),w)-lug(q-vec2(.05,0.),w),fy=lug(q+vec2(0.,.004),w)-lug(q-vec2(0.,.004),w);h+=(.35-f)*pd;/* (where a block stood the ground is pressed harder, and darker: that still reads when no slope does) */ins*=1.+(f-.42)*.55*fi*(1.-.5*spin);sx-=fx/(.10*hw)*pd;sm-=fy/.008*pd;}
  /* scratches the way it went, where it slid or spun */
  float scr=clamp(max(.55*spin,smoothstep(.08,.5,ask)),0.,1.)*ins*fi;if(scr>.01){vec2 q=vec2(m*.55+vB.z,d*1.55);q.y+=(e2.r-.5)*.10;float l0=max(log2(max(max(fm*.55,fd*1.55),1e-5)*float(textureSize(uTear,0).x))-.5,0.),a=textureLod(uTear,q,l0).a,b=textureLod(uTear,q+vec2(0.,.0085),l0).a,w=scr*(.002+.10*D)*.6;h+=(a-.5)*w;sx+=(b-a)/.0055*w;}
  /* what is pushed up is lumps and crumbs */
  if(lip>.004&&fi>.01){vec2 q=vec2(m,d)*2.1+vB.z;float l0=max(log2(max(fw,1e-5)*2.1*float(textureSize(uTear,0).x))-.3,0.),a=textureLod(uTear,q,l0).r,b=textureLod(uTear,q+vec2(.0126,0.),l0).r,l=textureLod(uTear,q+vec2(0.,.0126),l0).r,w=lip*(.35*H+.004)*2.*fi;h+=(a-.5)*w;sm+=(b-a)/.006*w;sx+=(l-a)/.006*w;}
  float w=min(1.,k*1.4)*band(d,0.,hw+.115+.05*oS,.06+sf);vec2 sl=clamp(n*sx+tg*sm,-3.,3.);
  o0=vec4(sl,h,1.)*w;o1=vec4(ins,lip,scr,1.)*w;}`;
/* the blue on a laptop. Behind the tyre one white-hot band; then it parts into five veins, two broad and deep blue at the sides, three narrow and pale between them, that wander,
   tear and leave dark gaps, each at its own pace; last the two outer ones rest where the edges of the rut are. A vein is worked out from the metres along the track alone, so the
   tears are there from every side, also where the track is seen so flat that it is only a few dots wide */
const GLOWL=`in vec4 vA;in vec4 vB;out vec4 o;uniform sampler2D uTear;uniform float uLen;
/* where a vein runs across the track (-1 to 1), how wide it is, how soon it tears, how bright */
const vec4 ST[5]=vec4[5](vec4(-1.04,.24,-.05,.30),vec4(-.60,.09,.02,.46),vec4(.02,.27,-.04,1.20),vec4(.54,.10,.03,.50),vec4(1.02,.27,-.04,.28));
float sq(float x){return x*x;}
void main(){float d=vA.x,t=max(vA.y,0.),m=vA.z,g=vB.z,w=vB.w,fw=fwidth(d),near=1.-smoothstep(.14,.46,fw),fine=1.-smoothstep(.02,.10,fw),L=uLen;if(g<=0.)discard;
  float rt=sqrt(t),old=1.-exp(-t*5.5),hw=w*(1.35+1.75*rt-.34*t),lm=log2(max(fwidth(m),1e-5)*float(textureSize(uTear,0).x)),W0=max(w*.62,.6*fw);
  #define AL(k,r) textureLod(uTear,vec2(m*(k),r),max(lm+log2(k),1.))
  vec4 e4=texture(uTear,vec2(m*.17,d*1.15+.5)),e=texture(uTear,vec2(m*.42,d*.42));
  /* threads as fine as a hair, the way of the wheel: only close to the lens */
  float hair=mix(1.,.38+1.24*smoothstep(.25,.80,e4.a*.75+e4.r*.25),fine*.85),th=mix(.45,.61,smoothstep(0.,L*.40,t)),br=smoothstep(.36,.60,AL(.10,.83).r);
  float hot=exp(-sq(d/W0))*(exp(-t*13.)*1.9+exp(-t*5.)*.30*(.4+1.2*e4.a*fine))*mix(1.,.72+.56*e4.a,fine),J=0.,rest=0.;
  for(int i=0;i<5;i++){float f=float(i);vec4 v=ST[i],q=AL(.052+.008*f,.11+.19*f),p=AL(.155+.031*f,.43+.17*f);
    float c=v.x*hw*(.66+.30*old)+(q.r-.5)*(w*2.1*old+.12*rt),wi=w*v.y*(.86+.50*rt),W=max(wi,fw*.8),ln=exp(-sq((d-c)/W))*wi/W,tr=p.r*.62+q.a*.38,on=mix(1.,smoothstep(th+v.z-.10,th+v.z+.14,tr),smoothstep(.01,.18,t));
    J+=ln*v.w*on*(i==2?.30+1.5*p.g*p.g*2.:.40+1.2*q.g);if(i==0||i==4)rest+=exp(-sq((d-c)/max(W*.55,fw*.8)))*wi/W*(.35+.65*smoothstep(.42,.56,tr));}
  float body=exp(-sq(sq(d/max(hw*1.05,fw)))),late=(.55*exp(-t/(L*.055))+.92*exp(-t/(L*.27)))*(1.-smoothstep(L*.46,L*.80,t));
  /* (and now and then all five draw breath together) */J*=mix(1.,.10+1.12*br,smoothstep(.02,.20,t));
  float mid=(J*hair+body*(.03+.16*e4.a*e4.a*near)*exp(-t*1.4)+body*fine*e.g*e.g*.22*smoothstep(.1,.5,t)*exp(-t*.6))*late;
  /* sparks, near by only: a few points that stay a moment longer than what is round them */
  float sp=e.b*smoothstep(.55,.85,e.r+.2)*exp(-sq(d/(hw*1.5)))*exp(-t/(L*.20))*fine*.7;
  /* what it throws into the water and on the ground beside it */
  float a=abs(d)/w,halo=(.078/(1.+a*a*.30)+.030*exp(-abs(d)*1.6))*(1.-smoothstep(w*2.2+.1,w*1.25+w*1.5*rt+.80,abs(d)))*(exp(-t/(L*.10))*.7+.75*exp(-t/(L*.30)))*(1.-smoothstep(L*.5,L*.9,t))*smoothstep(0.,.10,t);
  o=vec4(0.,0.,0.,clamp((hot+mid+sp+rest*.16*smoothstep(.2,1.4,t)*(1.-smoothstep(L*.60,L,t))+halo)*g,0.,6.));}`;
const TEAR=T=>`in vec2 vT;out vec4 o;${T}
void main(){vec2 m=vT;vec2 w=(vec2(tn(m,7.,1.),tn(m,7.,2.))-.5)*.10;float f=tn(m,6.,3.)*.42+tn(m,14.,4.)*.28+tn(m,31.,5.)*.18+tn(m,66.,6.)*.12;
  vec3 a=pans(m+w,11.,5.,.35),b=pans(m+w*1.4,27.,6.,.35);float web=max(1.-smoothstep(.02,.17,a.x),.75*(1.-smoothstep(.02,.20,b.x)));
  float d=0.;for(int k=0;k<3;k++){float n=k==0?22.:k==1?43.:76.;vec2 p=m*n,i=floor(p),q=fract(p)-.5;vec2 r=(h2(i,n,7.+float(k))-.5)*.6;float s=.10+.24*pow(hh(i,n,8.+float(k)),2.);d=max(d,(1.-smoothstep(s*.55,s,length(q-r)))*step(.35,hh(i,n,9.+float(k))));}
  /* long threads the way of the wheel */
  vec2 v=vec2(m.x*4.,m.y*38.),i=floor(v),u=fract(v);u=u*u*(3.-2.*u);
  #define Q(x,y) hh(mod(i+vec2(x,y),vec2(4.,38.)),64.,12.)
  float s1=mix(mix(Q(0.,0.),Q(1.,0.),u.x),mix(Q(0.,1.),Q(1.,1.),u.x),u.y);v=vec2(m.x*9.,m.y*90.);i=floor(v);u=fract(v);u=u*u*(3.-2.*u);
  #define Q2(x,y) hh(mod(i+vec2(x,y),vec2(9.,90.)),128.,13.)
  float s2=mix(mix(Q2(0.,0.),Q2(1.,0.),u.x),mix(Q2(0.,1.),Q2(1.,1.),u.x),u.y);o=vec4(f,web,d,s1*.55+s2*.45);}`;
/* The waves a pressed line sends out over water this deep, worked out from how fast each length of wave runs (gravity, surface tension, the bottom) and how
   soon it dies: the slope away from the line for every distance and every moment since */
function waves(){const nx=384,ny=96,K=150,dk=1.05,D=[.05,.15,.40],half=mlHalf,h=new Uint16Array(nx*ny*2*3),SN=new Float32Array(nx*K),B=new Float32Array(K);
  for(let i=0;i<nx;i++)for(let j=0;j<K;j++)SN[i*K+j]=Math.sin((j+.5)*dk*(i+.5)/nx*WL);
  D.forEach((H,z)=>{const o=new Float32Array(nx*ny);let pk=0;for(let t=0;t<ny;t++){const T=(t+.5)/ny*WT;
      for(let j=0;j<K;j++){const k=(j+.5)*dk,w=Math.sqrt((9.81*k+7.3e-5*k*k*k)*Math.tanh(k*H)),a=k*.030,b=a*.35;B[j]=(a*Math.exp(-a)+.10*b*Math.exp(-b))*Math.cos(w*T)*Math.exp(-(.30+.0016*k+2.4e-6*k*k)*T)*k;}
      for(let i=0;i<nx;i++){let s=0;for(let j=0,q=i*K;j<K;j++)s+=B[j]*SN[q+j];o[t*nx+i]=-s;if(T>.25)pk=Math.max(pk,Math.abs(s));}}
    for(let i=0;i<nx*ny;i++)h[(z*nx*ny+i)*2]=half(o[i]/pk);});
  const G=R.G,T=G.texture(nx,ny,'rg16f',{layers:3});gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D_ARRAY,T.t);gl.pixelStorei(gl.UNPACK_ALIGNMENT,4);gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,0,nx,ny,3,gl.RG,gl.HALF_FLOAT,h);return T;}
/* (Medium and up: rows long enough for the tracks, and four more numbers a place: how far sideways it slid, how much it spun, the load) */
function long_(){S.lap=SHEET.lap();if(!S.lap)return;S.KEEP=[0,26,48,110][S.lap];N=Math.ceil(S.KEEP*26)+4;NN=N+1;F=16;A=new Float32Array(NN*NR*F);X=new Float64Array(NN*NR*2);for(let i=0;i<NN*NR;i++)A[i*F+11]=-1;for(const q of S.rows){q.t=q.w=null;q.h=-1;q.at=-99;}}
function init(FSV,TILE,full){const G=R.G,tn=SHEET.lap()?1024:512;long_();tear=G.texture(tn,tn,'rgba8',{mips:true,wrap:'repeat',aniso:tn>512?8:4});const f=G.target([tear]),P=G.program('trail tear',FSV,TEAR(TILE));full(P,f);gl.bindTexture(gl.TEXTURE_2D,tear.t);gl.generateMipmap(gl.TEXTURE_2D);G.delTarget(f);
  const i=G.programs.indexOf(P);if(i>=0)G.programs.splice(i,1);gl.deleteProgram(P.p);line=waves();
  vb=gl.createBuffer();vao=gl.createVertexArray();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,A,gl.DYNAMIC_DRAW);
  for(let k=0;k<6;k++){gl.enableVertexAttribArray(k);gl.vertexAttribPointer(k,4,gl.FLOAT,false,F*4,(k%3)*16+(k>2?F*4:0));gl.vertexAttribDivisor(k,1);}if(S.lap)for(let k=6;k<8;k++){gl.enableVertexAttribArray(k);gl.vertexAttribPointer(k,4,gl.FLOAT,false,F*4,48+(k>6?F*4:0));gl.vertexAttribDivisor(k,1);}gl.bindVertexArray(null);
  /* (on a laptop each wheel's track is uneven in its own way) */const V=S.lap?BANDV().replace('t,b.z,b.w)','t,b.z+float(gl_InstanceID/'+NN+')*7.31,b.w)'):BANDV();
  pW=G.program('trail waves',V,WAVEF);pG=G.program('trail glow',V,S.lap?GLOWL:GLOWF);if(S.lap)pT=G.program('trail tracks',TRACKV(),TRACKF());S.ready=true;}
const XT=[0,0,0],E0=new Float64Array(NR).fill(1e9),E1=new Float64Array(NR).fill(-1),mark=q=>{const r=(q/NN)|0;if(q<E0[r])E0[r]=q;if(q>E1[r])E1[r]=q;};
/* one place of one row, and its double where the row closes */
function put(r,s,x,y,z,born,nx,nz,m,dep,wv,gl_,hw,join){const w=q=>{const o=q*F;X[q*2]=x;X[q*2+1]=z;A[o]=x-rox;A[o+1]=y;A[o+2]=z-roz;A[o+3]=born;A[o+4]=nx;A[o+5]=nz;A[o+6]=m;A[o+7]=dep;A[o+8]=wv;A[o+9]=gl_;A[o+10]=hw;A[o+11]=join;if(F>12){A[o+12]=XT[0];A[o+13]=XT[1];A[o+14]=XT[2];A[o+15]=0;mark(q);}if(q<d0)d0=q;if(q>d1)d1=q;};w(r*NN+s);if(s===0)w(r*NN+N);}
const cut=(r,s)=>{const w=q=>{A[q*F+11]=-1;if(F>12)mark(q);if(q<d0)d0=q;if(q>d1)d1=q;};w(r*NN+s);if(s===0)w(r*NN+N);};
/* at speed a tyre goes further in one slice than it is long, and its print would come out as dashes: the print alone (how flat, which way, how wet) is drawn on
   between two places. The heights, which the driving reads, are not touched */
function print(x0,z0,x1,z1,ux,uz,hw,wet){const C=MLS.C,d=Math.hypot(x1-x0,z1-z0),n=Math.ceil(d/C*1.3),m=Math.ceil(hw/C*1.3),th=2*Math.atan2(uz,ux),hc=Math.round(127.5+127*Math.cos(th)),hs=Math.round(127.5+127*Math.sin(th)),wt=wet>.05?MLS.clock-(1-wet)*90:-9999,lim=MLS.N-3;
  for(let a=1;a<n;a++)for(let b=-m;b<=m;b++){const f=a/n,g=b/m*hw,i=Math.floor((x0+(x1-x0)*f-uz*g-MLS.x0)/C),j=Math.floor((z0+(z1-z0)*f+ux*g-MLS.z0)/C);if(i<2||j<2||i>lim||j>lim)continue;const T=mlTile(i>>6,j>>6,true),k=((j&63)<<6)|(i&63);if(T.pr[k]>=200)continue;
    T.pr[k]=205;T.dr[k*2]=hc;T.dr[k*2+1]=hs;if(wt>T.wt[k])T.wt[k]=wt;mlDirtyT(T,k);}}
/* a wheel, once in every slice of driving */
function wheel(t,w,W,wd){if(!S.on)return;const now=MLS.clock;let r=w.__trail,q=S.rows[r];if(!q||q.w!==w){r=0;for(let i=1;i<NR;i++)if(S.rows[i].at<S.rows[r].at)r=i;q=S.rows[r];q.t=t;q.w=w;w.__trail=r;q.at=-99;if(q.h<0)q.h=0;}
  const cp=w.cp,p=t.p,v=t.v,Wv=t.w,ry=cp[1]-p[1],qx=cp[0]-p[0],qz=cp[2]-p[2];let ux=v[0]+(Wv[1]*qz-Wv[2]*ry),uz=v[2]+(Wv[0]*ry-Wv[1]*qx),sp=Math.hypot(ux,uz);
  if(sp<.4){const l=Math.hypot(w.f[0],w.f[2])||1;ux=w.f[0]/l;uz=w.f[2]/l;}else{ux/=sp;uz/=sp;}
  const back=ux*w.f[0]+uz*w.f[2]<0&&sp<.4?-1:1,nx=-uz*back,nz=ux*back,slip=Math.abs(w.w*w.R-w.vl),side=sp*Math.sqrt(Math.max(0,1-Math.pow((ux*w.f[0]+uz*w.f[2])/(Math.hypot(w.f[0],w.f[2])||1),2)));
  const load=Math.min(1.35,Math.max(.35,w.Fz/6200)),dep=Math.max(0,wd),move=sst(.25,3.5,sp),work=Math.min(1,.55*move+.5*sst(.8,6,slip)+.35*sst(.8,5,side));
  /* water: fine crests where a finger or a hand of it lies; the deeper it is, the more the solved ripples carry alone */
  const wv=dep>.004?sst(.4,4,sp)*(.5+.5*Math.min(1,sp/18))*(1-.6*sst(.10,.45,dep))*sst(.004,.03,dep):0,g=W.glow>.02?sst(.02,.45,W.glow)*load*work*(1-.5*sst(.35,1,dep)):0;
  if(F>12){const l=Math.hypot(w.f[0],w.f[2])||1;XT[0]=(w.f[0]*uz-w.f[2]*ux)/l*back*sst(.3,1.5,sp);XT[1]=sst(.8,7,slip);XT[2]=load;}
  const y=dep>0?W.wl:cp[1]-MLS.h0+.01,hw=(w.front?t.c.tyreW:t.c.tyreWR)*.5,far=now-q.at>.07||Math.hypot(cp[0]-q.x,cp[2]-q.z)>1+sp*.1;if(!far){const g=Math.hypot(cp[0]-q.x,cp[2]-q.z);if(g>.3&&slip<3+sp*.2)print(q.x,q.z,cp[0],cp[2],ux,uz,hw,w.mlWet||0);}q.at=now;q.x=cp[0];q.z=cp[2];
  if(g>.02)S.glowing=now;if(wv>.02)S.waving=now;{const L=S.lit.get(t)||[0,0];if(g>L[w.front?0:1])L[w.front?0:1]=g;S.lit.set(t,L);}
  if(far){const s=(q.h+1)%N;cut(r,(s+2)%N);put(r,s,cp[0],y,cp[2],now,nx,nz,q.m,dep,wv,g,hw,-1);q.h=(s+1)%N;q.cx=cp[0];q.cz=cp[2];q.c=now;q.nx=nx;q.nz=nz;put(r,q.h,cp[0],y,cp[2],now,nx,nz,q.m,dep,wv,g,hw,1);cut(r,(q.h+1)%N);return;}
  const d=Math.hypot(cp[0]-q.cx,cp[2]-q.cz),turn=nx*q.nx+nz*q.nz;if(d<.02&&now-q.c<.5){if(g>q.g)q.g=g;return;}
  put(r,q.h,cp[0],y,cp[2],now,nx,nz,q.m+d,dep,wv,g,hw,1);
  if(d>.10&&(now-q.c>=.0385||turn<.993)||now-q.c>=.5){q.m=(q.m+d)%4096;q.cx=cp[0];q.cz=cp[2];q.c=now;q.nx=nx;q.nz=nz;q.h=(q.h+1)%N;put(r,q.h,cp[0],y,cp[2],now,nx,nz,q.m,dep,wv,g,hw,1);cut(r,(q.h+1)%N);}}
const MW={};
function car(t){if(S.on)for(const w of t.wheels)if(w.contact&&w.mlOn){const W=mlWeights(w.cp[0],w.cp[2],MW);wheel(t,w,W,w.mlWd);}}
/* the rows to the card: only the few places that are new, row by row */
function send(){const now=MLS.clock;
  if(rox!==RO[0]||roz!==RO[2]){rox=RO[0];roz=RO[2];for(let i=0;i<NN*NR;i++){A[i*F]=X[i*2]-rox;A[i*F+2]=X[i*2+1]-roz;}d0=0;d1=NN*NR-1;}
  gl.bindVertexArray(vao);if(d1>=d0&&S.lap){/* (long rows: of each only the stretch that is new) */gl.bindBuffer(gl.ARRAY_BUFFER,vb);const all=d1-d0>=NN*NR-1;for(let r=0;r<NR;r++){const a=all?r*NN:E0[r],b=all?r*NN+NN-1:E1[r];if(b>=a)gl.bufferSubData(gl.ARRAY_BUFFER,a*F*4,A,a*F,(b-a+1)*F);E0[r]=1e9;E1[r]=-1;}d0=1e9;d1=-1;}
  if(d1>=d0){gl.bindBuffer(gl.ARRAY_BUFFER,vb);
    /* only the few places that are new, row by row */
    if(d1-d0>NN*2)for(let r=0;r<NR;r++){const q=S.rows[r];if(d1-d0>=NN*NR-1||q.at>now-.2){const a=r*NN;gl.bufferSubData(gl.ARRAY_BUFFER,a*F*4,A,a*F,NN*F);}}else gl.bufferSubData(gl.ARRAY_BUFFER,d0*F*4,A,d0*F,(d1-d0+1)*F);d0=1e9;d1=-1;}}
/* the picture: called with the target bound and empty. True if anything was painted */
function paint(U,w,h,gate){if(!S.ready||!S.on)return false;const now=MLS.clock,wv=!S.off.wave&&now-S.waving<WT,gw=!S.off.glow&&gate>0&&now-S.glowing<GLOW_LEN;if(now<S.glowing-1)S.glowing=-99;if(now<S.waving-1)S.waving=-99;if(!wv&&!gw)return false;
  send();gl.bindVertexArray(vao);
  const G=R.G,Y=MLS.h0-RO[1],M=U.uVP;for(let i=0;i<16;i++)mat[i]=M[i];for(let i=0;i<4;i++)mat[12+i]+=M[4+i]*Y;
  gl.disable(gl.DEPTH_TEST);gl.depthMask(false);gl.disable(gl.CULL_FACE);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);const go=(P,k,len,tx)=>{G.use(P);G.uni(P,'uVP',mat);G.uni(P,'uK',[now,len,k,0]);G.uni(P,'uPx',[w*.5,h*.5]);if(k)G.uni(P,'uLen',GLOW_LEN);G.tex(P,tx);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,NN*NR-1);GLC.n++;};
  if(wv)go(pW,0,WT,{uL:line,uTear:tear});if(gw)go(pG,1,GLOW_LEN,{uTear:tear});
  gl.disable(gl.BLEND);gl.depthMask(true);gl.enable(gl.DEPTH_TEST);gl.bindVertexArray(null);return true;}
const mat=new Float32Array(16);
/* the tracks, into two pictures (bound and empty): slope, height and how much of it there is; pressed, crumbs, scraped. Old under new, the front wheels under the back ones.
   k: the sheet's own numbers for the soil's window */
function tracks(U,k){if(!S.ready||!S.on||!pT||!MLS.ready)return false;const now=MLS.clock;let any=false;for(const q of S.rows)if(now-q.at<S.KEEP&&now>=q.at)any=true;if(!any)return false;
  send();const G=R.G,Y=MLS.h0-RO[1],M=U.uVP;for(let i=0;i<16;i++)mat[i]=M[i];for(let i=0;i<4;i++)mat[12+i]+=M[4+i]*Y;gl.bindVertexArray(vao);
  gl.disable(gl.DEPTH_TEST);gl.depthMask(false);gl.disable(gl.CULL_FACE);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);G.use(pT);G.uni(pT,'uVP',mat);G.uni(pT,'uK',[now,S.KEEP,2,0]);G.uni(pT,'uPl',k.uPl);G.uni(pT,'uPw',k.uPw);G.tex(pT,{uTear:tear});
  gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,2*COLS()+2,NN*NR-1);GLC.n++;gl.disable(gl.BLEND);gl.depthMask(true);gl.enable(gl.DEPTH_TEST);gl.bindVertexArray(null);return true;}
/* the light on the truck from below: how much its front and its back axle glow now, quickly up and slowly down */
const seen=new WeakMap();
/* (the soil's clock stands still in the photo mode and in a pause: then the light stays as it was; after a gap it starts from nothing) */
function under(t,dt){const L=S.lit.get(t),now=MLS.clock;let q=seen.get(t);if(!q)seen.set(t,q=[0,0]);if(q.at===now)return q;if(!(now-q.at<.5)||now<q.at){q[0]=q[1]=0;if(L)L[0]=L[1]=0;}q.at=now;for(let i=0;i<2;i++){const a=L?L[i]:0;q[i]+=(a-q[i])*(1-Math.exp(-dt/(a>q[i]?.06:.28)));if(L)L[i]=0;}return q;}
return Object.assign(S,{init,car,paint,tracks,under,rows:S.rows,data:()=>({A,X,N,NN,F})});})();
