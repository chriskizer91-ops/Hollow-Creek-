/* ================= THE SAME SHEET ON A LAPTOP (Medium, High and Ultra) =================
   The phone's shader (sheet.glsl) is left as it was. This one has the same order of work and the same numbers for the water's light, and spends more on what the eye looks at:
   the ripples are two squares of 40 waves, drawn out by a breeze; the mirror is looked into several times where the water is rough; the light on the floor is real, gathered by
   the waves over it; crust, mud and crumbs stand up and throw shadows; and the tyres' tracks come from a sharp picture of their own (TRAIL.tracks).
   LAP 1, 2, 3: how many looks and steps it may take */
#if LAP==1
  #define RELIEF 7
  #define SHADE_ 4
  #define LOOKS 3
  #define VEIL 5
#elif LAP==2
  #define RELIEF 11
  #define SHADE_ 7
  #define LOOKS 5
  #define VEIL 7
#else
  #define RELIEF 20
  #define SHADE_ 14
  #define LOOKS 9
  #define VEIL 12
#endif
in vec3 vP;in vec4 vCur;in vec4 vPrev;in vec4 vSl;in vec4 vN0;
layout(location=0) out vec4 oCol;layout(location=1) out vec4 oNrm;layout(location=2) out vec2 oVel;
uniform vec4 uPl,uPw,uPq,uPi;uniform vec2 uPo;                 /* as in sheet.glsl */
uniform highp sampler2D uMLs0,uMLt,uMLd,uIsl;uniform sampler2D uMLs1,uNoi,uMir;
uniform highp sampler2DArray uMat;                             /* the grounds: crust, mud, sand, grains, foam */
uniform highp sampler2DArray uRip;                             /* ripples of a hand, ripples of a truck's length, light gathered on the floor */
uniform highp sampler2DArray uWake;                            /* touched water and the blue; the tracks: slope, height, how much; pressed, crumbs, scraped */
uniform vec4 uWa,uMi,uGw;
uniform vec4 uMr;                                              /* the mirror's picture reaches past the screen's edges: where a place of the screen lies in it */
//@GROUND
//@COMMON
/* a picture read without a corner between its dots: near the lens they are bigger than the screen's, and a mirror shows every one of them */
vec4 soft4(highp sampler2DArray T,vec3 u,float f,vec2 gx,vec2 gy){float n=float(textureSize(T,0).x);if(f>1.2/n)return textureGrad(T,u,gx,gy);vec2 p=u.xy*n-.5,i=floor(p),q=p-i,q2=q*q,q3=q2*q;vec2 w0=(1.-3.*q+3.*q2-q3)/6.,w1=(4.-6.*q2+3.*q3)/6.,w3=q3/6.,w2=1.-w0-w1-w3,a=w0+w1,b=w2+w3;vec2 A=(i-.5+w1/a)/n,B=(i+1.5+w3/b)/n;
  return (textureLod(T,vec3(A.x,A.y,u.z),0.)*a.x+textureLod(T,vec3(B.x,A.y,u.z),0.)*b.x)*a.y+(textureLod(T,vec3(A.x,B.y,u.z),0.)*a.x+textureLod(T,vec3(B.x,B.y,u.z),0.)*b.x)*b.y;}
/* the same for the soil: x its value, yz how it slopes from dot to dot */
vec3 cubic(highp sampler2D T,vec2 uv,bool sl){float n=float(textureSize(T,0).x);vec2 p=uv*n-.5,i=floor(p),f=p-i,f2=f*f,f3=f2*f,w0=(1.-3.*f+3.*f2-f3)/6.,w1=(4.-6.*f2+3.*f3)/6.,w3=f3/6.,a=w0+w1,b=1.-a,d1=1.5*f2-2.*f,d3=.5*f2,d=f2-f-.5;
  vec2 A=(i-.5+w1/a)/n,B=(i+1.5+w3/b)/n,C=(i-.5+d1/d)/n,D=(i+1.5-d3/d)/n;
  #define TT(x,y) textureLod(T,vec2(x,y),0.).r
  vec3 o=vec3((TT(A.x,A.y)*a.x+TT(B.x,A.y)*b.x)*a.y+(TT(A.x,B.y)*a.x+TT(B.x,B.y)*b.x)*b.y,0.,0.);
  if(sl)o.yz=vec2(d.x*((TT(C.x,A.y)-TT(D.x,A.y))*a.y+(TT(C.x,B.y)-TT(D.x,B.y))*b.y),d.y*((TT(A.x,C.y)-TT(A.x,D.y))*a.x+(TT(B.x,C.y)-TT(B.x,D.y))*b.x));return o;}
vec2 mirAt(vec3 P,vec3 R,float D){vec4 q=uVP*vec4(P+vec3(R.x,-R.y,R.z)*D,1.);return (q.xy/max(q.w,.01)*.5+.5)*uMr.xy+uMr.zw;}
/* how high the ground's own face stands at a place beside this one: the same mix of pictures the colour is taken from */
float cr=0.,mud=0.,sa=0.,flat_=1.,rough_=0.,ka=1.;vec2 pC,pM,pS,pK;vec4 lodM;
float face(vec2 d){float h=0.;if(cr>.01)h+=(textureLod(uMat,vec3((pC+d)/16.,0.),lodM.x).r*.042-.012)*cr;if(mud>.01)h+=(textureLod(uMat,vec3((pM+d)/12.8,1.),lodM.y).r-.5)*.040*mud;if(sa>.01)h+=(textureLod(uMat,vec3((pS+d)/8.,2.),lodM.z).r-.5)*.016*sa;
  h*=flat_;if(rough_>.02){vec2 q=pK+d;h+=((textureLod(uMat,vec3(vec2(q.y,-q.x)/3.7,1.),lodM.w).r-.5)*.052*ka+(textureLod(uMat,vec3(q/2.3+.31,3.),lodM.w).r-.4)*.026)*rough_;}return h;}
void main(){
  vec2 X=vP.xz,wp=X+uPo,dx=dFdx(X),dy=dFdy(X);vec3 E=uCam-vP;float dist=length(E);vec3 V=E/dist;float fp=max(length(dx),length(dy)),fn=min(length(dx),length(dy)),t=uTime,ig=ign(gl_FragCoord.xy,uFrame);vec2 sc=gl_FragCoord.xy/uRes;
  /* ---- what lies here */
  vec4 n0=vN0,n1=texture(uNoi,wp/32.+n0.xy*.7);
  vec2 q=(X-uPl.xy)*uPl.z;float e=max(abs(q.x-.5),abs(q.y-.5)),lk=uPl.w*(1.-smoothstep(.46,.49,e)),wk=vSl.w;
  vec4 s1=vec4(0.),s0=lk<1.?spFar(X,s1):vec4(0.);vec2 sl2=vSl.xy;
  if(lk>0.){vec2 u=q+uPf.xy+(n1.xy-.5)*3.2*uPl.z;vec4 a=textureLod(uMLs0,q+uPf.xy,0.);s1=mix(s1,textureLod(uMLs1,u,0.),lk);
    /* the layer has a dot every 2.56 m; read plainly the water's edge runs in scallops */
    if(dist<500.){bool sd=s1.a>.004;vec3 c=cubic(uMLs0,q+uPf.xy,sd);float k=1.-smoothstep(350.,500.,dist);a.x+=clamp(c.x-a.x,-.05,.05)*k;if(sd)sl2=mix(sl2,c.yz/2.56,lk*k*.999*smoothstep(.004,.10,s1.a));}
    a.w=textureLod(uMLs0,u,0.).w;s0=mix(s0,a,lk);}
  vec4 w0=vec4(0.,0.,0.,-9e3),w1=vec4(0.);float g=s0.x,lev=s0.y,fill=0.;vec2 w=(X-uPl.xy)*uPw.z;
  if(wk>0.){w0=textureLod(uMLt,w,0.);w1=textureLod(uMLd,w,0.);if(w0.a<0.&&w0.a>-2.5)fill=.3*(2.+w0.a);}
  float nk=wk*(1.-smoothstep(26.,44.,dist)),rut=w0.r*wk,churn=w0.g*wk;vec2 rs=vec2(0.);
  if(nk>0.){vec3 c=cubic(uMLt,w,true);rut=mix(rut,c.x*wk,nk);rs=c.yz/uPq.y*nk;}
  /* the tracks' own sharp picture takes the soil's place where a wheel ran */
  vec4 tk=textureLod(uWake,vec3(sc,1.),0.),tq=textureLod(uWake,vec3(sc,2.),0.);float tw=clamp(tk.a,0.,1.);rut=rut*(1.-tw)+tk.b;rs=rs*(1.-tw)+tk.xy;
  if(wk>0.)g=mix(g,mix(w1.r,g,lk*smoothstep(9.,30.,dist)*(1.-smoothstep(.05,.09,abs(w1.r-g))))+w0.r,wk)+rut-w0.r*wk;else g+=rut;
  float press=max(w0.b*wk*(1.-smoothstep(40.,60.,dist))*(1.-tw),tq.r);
  /* ---- the water's face. Cat's paws: patches where the breeze touches down, drawn out along it, drifting with it; between them it is glass */
  float dep0=clamp(lev-fill-g,0.,1.2),deepK=smoothstep(.14,.60,dep0);const vec2 wd=vec2(-.5524,.8336);vec2 wq=vec2(dot(wp,wd),dot(wp,vec2(-wd.y,wd.x)));
  float g1=texture(uNoi,vec2(wq.x/360.-t*.0040,wq.y/140.)+n0.zw*.22).r,g2=texture(uNoi,vec2(wq.x/120.-t*.0140,wq.y/42.)+g1*.5).g,g3=texture(uNoi,vec2(wq.x/26.-t*.084,wq.y/11.)+.3).b,paw=smoothstep(.46,.80,g1*.52+g2*.34+g3*.14);
  float am=uWa.x*(.05+paw*(.60+.50*g2)*(1.-.6*smoothstep(500.,3000.,dist))+.30*deepK),calm=mix(1.,uMi.w,smoothstep(.30,.85,V.y));
  vec4 wa=textureLod(uWake,vec3(sc,0.),0.);float ch=wa.b,k0=(.050*am+.026*deepK*(.5+g3))*calm+.10*ch,k1=(.024*am+.0045+.022*deepK)*calm;
  vec4 r0=vec4(0.,0.,0.,1.),r1=r0;bool wet=g-lev+fill<.16;   /* (no waves are worked out where the ground stands well clear of the water) */
  if(wet)r1=soft4(uRip,vec3(wp/15.,1.),fp/15.,dx/15.,dy/15.);
  if(wet&&fp<2.){vec2 u=wp/1.7;vec4 a=soft4(uRip,vec3(u,0.),fp/1.7,dx/1.7,dy/1.7),b=soft4(uRip,vec3(vec2(u.x*.73-u.y*.52,u.x*.52+u.y*.73)*.79+.37,0.),fp/1.7,vec2(dx.x*.73-dx.y*.52,dx.x*.52+dx.y*.73)*.465,vec2(dy.x*.73-dy.y*.52,dy.x*.52+dy.y*.73)*.465);r0=vec4((a.xy+vec2(b.x*.73+b.y*.52,-b.x*.52+b.y*.73)*1.116)*.707,(a.z+b.z)*.707,.5*(a.w+b.w));}
  if(wet){/* the big square repeats: a second one, turned and wider, breaks it up */vec4 b=soft4(uRip,vec3(vec2(wp.x*.6632-wp.y*.2650,wp.x*.2650+wp.y*.6632)/15.+.41,1.),fp/21.,vec2(dx.x*.6632-dx.y*.2650,dx.x*.2650+dx.y*.6632)/15.,vec2(dy.x*.6632-dy.y*.2650,dy.x*.2650+dy.y*.6632)/15.);b.xy=vec2(b.x*.9286+b.y*.3710,-b.x*.3710+b.y*.9286);r1=vec4((r1.xy+b.xy)*.707,(r1.z+b.z)*.707,.5*(r1.w+b.w));}
  vec2 sl=r0.xy*k0+r1.xy*k1+wa.xy;
  float s2=max(r0.w-dot(r0.xy,r0.xy),0.)*k0*k0+max(r1.w-dot(r1.xy,r1.xy),0.)*k1*k1+ch*ch*.004;sl*=1.-.35*smoothstep(0.,.05,s2);
  /* ---- the ground's own face, seen through the water a little nearer than it is, and trembling with the ripples */
  vec2 bend=(n0.zw-.5)*22.,off=(-V.xz/max(sqrt(1.-.56*(1.-V.y*V.y)),.4)*.75+sl*1.3)*dep0*(1.-smoothstep(.05,.5,fp));
  cr=clamp(s0.w,0.,1.);float gm=clamp(-s0.w,0.,1.),sand=s1.a;mud=s1.r+s1.g+s1.b+gm;float tot=cr+sand+mud,green=max(1.-tot,0.);tot=max(tot,1.);cr/=tot;sand/=tot;mud/=tot;sa=sand+green;
  vec2 gx=dx,gy=dy;vec4 m=vec4(0.);float hs=.5,hd=0.,mn=float(textureSize(uMat,0).x);
  flat_=1.-.88*clamp(press*1.1+churn*.35,0.,1.);ka=1.-.82*sand;
  rough_=clamp(churn*1.15*(1.-.6*tq.r)+length(rs)*1.1*(1.-tw)+max(rut,0.)*14.+tq.g*1.1+tq.b*.5,0.,1.)*(1.-smoothstep(.02,.07,fp))*max(wk,tw)*(1.-.7*tq.r);
  pC=wp+bend+off;pM=wp+bend*.6+off;pS=wp+bend*.5+off;pK=wp;lodM=max(log2(vec4(1./16.,1./12.8,1./8.,1./3.7)*fn*mn),0.);
  /* close to the lens it really stands up: the line of sight is followed to where it meets the ground, or the water that covers it */
  vec2 po=vec2(0.);float zm=max(lev-fill-g,0.),top=((.030*cr+.020*mud+.008*sa)*flat_+.032*rough_),rl=(1.-smoothstep(7.,14.,dist))*(1.-smoothstep(.010,.035,fp)),hit=0.;
  if(rl>0.&&top>zm+.0005){float vy=max(V.y,.09)/rl,a0=(top-zm)/vy,a1=zm>0.?0.:-top/vy,st=(a0-a1)/float(RELIEF),lo=a0,e0=-(top-zm);
    for(int i=0;i<RELIEF;i++){float u=lo-st,e1=face(V.xz*u)-(zm+vy*u);if(e1>0.){float s=mix(u,lo,e1/(e1-e0)),e2=face(V.xz*s)-(zm+vy*s);s=e2>0.?mix(s,lo,e2/(e2-e0)):mix(u,s,e1/(e1-e2));po=V.xz*s;hit=1.;break;}lo=u;e0=e1;}}
  /* the blend prefers what stands higher, so that crumbs of the one lie on the other */
  if(cr>.01){vec4 a=textureGrad(uMat,vec3((pC+po)/16.,0.),gx/16.,gy/16.);m+=vec4(a.r*.042-.012,a.g,(a.ba-.5)*2.2)*cr;}
  if(mud>.01){vec4 a=textureGrad(uMat,vec3((pM+po)/12.8,1.),gx/12.8,gy/12.8);m+=vec4((a.r-.5)*.040,a.g,(a.ba-.5)*2.0)*mud;}
  if(sa>.01){vec4 a=textureGrad(uMat,vec3((pS+po)/8.,2.),gx/8.,gy/8.);m+=vec4((a.r-.5)*.016,a.g,(a.ba-.5)*1.1)*sa;hs=a.r;}
  m.x*=flat_;m.zw*=flat_;
  if(rough_>.02){vec2 p=wp+po;vec4 a=textureGrad(uMat,vec3(vec2(p.y,-p.x)/3.7,1.),vec2(gx.y,-gx.x)/3.7,vec2(gy.y,-gy.x)/3.7),b=textureGrad(uMat,vec3(p/2.3+.31,3.),gx/2.3,gy/2.3);
    m.x+=((a.r-.5)*.052*ka+(b.r-.4)*.026)*rough_;m.zw+=(vec2(-(a.a-.5),a.b-.5)*4.2*ka+(b.ba-.5)*3.0)*rough_;m.y+=((a.g-.6)*.9*ka+(b.g-.5)*.7)*rough_;}
  float gk=1.-smoothstep(.004,.016,fp);vec4 gr=vec4(.5);
  if(gk>0.){gr=textureGrad(uMat,vec3(wp+off+po,3.),gx,gy);m.zw+=(gr.ba-.5)*gk*mix(.55,1.5,clamp(churn*1.4,0.,1.))*(1.-.6*tq.r);m.x+=(gr.r-.5)*.005*gk;
    float g4=1.-smoothstep(.0006,.0028,fp);if(g4>0.){vec4 a=textureGrad(uMat,vec3((wp+off+po).yx/.23+.17,3.),gx.yx/.23,gy.yx/.23);m.zw+=(a.ab-.5)*.75*g4;m.y+=(a.g-.5)*.34*g4;}}
  /* the soil's own memory of the print, for tracks older than the sharp picture */
  float print_=press*(1.-smoothstep(.40,.85,churn))*(1.-tw);
  if(print_>.02&&fp<.03){vec2 hd2=w1.gb;float an=.5*atan(hd2.y,hd2.x);vec2 f=vec2(cos(an),sin(an));vec2 tt=vec2(dot(wp,f),dot(wp,vec2(-f.y,f.x)));float zz=abs(fract(tt.y*5.5)-.5),ph=fract(tt.x*9.5+zz*1.6),bar=smoothstep(.08,.22,ph)*(1.-smoothstep(.55,.70,ph));
    m.x+=(bar-.5)*.014*print_;m.zw-=f*(smoothstep(.02,.15,ph)*(1.-smoothstep(.15,.28,ph))-smoothstep(.50,.62,ph)*(1.-smoothstep(.62,.75,ph)))*.85*print_*(1.-smoothstep(.012,.03,fp));m.y+=(bar-.6)*.30*print_;}
  hd=m.x;
  /* the last of a wave runs up a sloping beach and back: a hand's breadth, never more */
  float shs=length(sl2),swash=(sin(t*.52+n0.x*26.+n0.y*17.)+.5*sin(t*.83+n0.y*41.))*min(.006,shs*.30)*sand*(1.-wk*smoothstep(.0,.03,abs(rut)));
  float h=g+hd*(1.-smoothstep(.12,.6,fp)),dep=lev-fill-h+swash;
  /* the water's edge wanders by a hand; and where it is deeper the bed lies in long low swells, which you see as paler and deeper blue */
  dep+=(n1.x*.6+n1.w*.4-.5)*.026*sand*(1.-smoothstep(.0,.10,abs(dep)))*(1.-smoothstep(.0,.02,abs(rut)));dep*=1.+smoothstep(.10,.35,dep)*clamp(2.6*(texture(uNoi,vec2(wp.x*.86+wp.y*.5,(wp.y*.86-wp.x*.5)*2.6)/95.+n0.xw*.35).g-.5)+1.0*(n0.y-.5),-.55,.8);
  vec2 cs=sl2+rs+m.zw*(1.-smoothstep(.10,.5,fp));
  float wdt=max(fwidth(dep)*.75,.0008)+.0012,cover=smoothstep(-wdt,wdt,-dep);dep=max(dep,0.);
  /* ---- its colour: pale and warm where it is dry, dark where it is wet, never shiny */
  float up=max(h-lev,0.),damp=max(1.-smoothstep(mix(.010,.004,sand),mix(.080+.05*n1.z,.018+.020*n1.z,sand),up),smoothstep(.45,.95,s0.z)*.85);if(wk>0.&&dist<40.){float a=textureLod(uMLt,w+(n1.zw-.5+(gr.ba-.5)*1.4)*uPq.x*3.,0.).a;if(a>0.&&uPq.w-a<90.)damp=max(damp,(1.-(uPq.w-a)/90.)*.8);}
  /* dry sand never stands steeper than it can lie */
  cs*=inversesqrt(1.+dot(cs,cs)/pow(mix(4.,.80,sa*(1.-damp)),2.));
  float shade=.62+.62*m.y;vec3 cm=mix(C_MUD,C_RED,s1.r/max(mud*tot,.01));cm=mix(cm,C_PEAT,s1.b/max(mud*tot,.01));
  vec3 alb=C_SALT*cr+cm*mud+C_SAND*vec3(1.17,1.15,1.10)*(1.+.10*(n0.y-.5))*sand;
  if(green>.01){float q0=n1.w*.42+n0.z*.26+m.y*.20+(gr.g-.5)*.22*gk+.06,q1=smoothstep(.44,.60,q0);vec3 gc=mix(C_SAND*.86,mix(C_GREEN,vec3(.27,.25,.13),n1.y*.8),q1*.80);gc*=.88+.24*n1.x;alb+=gc*green;}
  alb*=shade*mix(1.,.72+.56*gr.g,gk)*(.93+.14*n0.x);
  vec3 wetc=mix(vec3(.60,.565,.51),vec3(.34,.30,.27),clamp(mud*1.2,0.,1.));wetc=mix(wetc,vec3(.60,.59,.61),cr);alb*=mix(vec3(1.),wetc,mix(damp,.55+.45*clamp(mud*1.5,0.,1.),1.-cover)*(1.-.12*sand));
  /* pressed ground is a little darker, most of all when it is wet; fresh crumbs are a little paler */
  alb*=1.-.20*rough_*(1.-.6*sand)*(1.-tq.g)-.10*print_*damp-tq.r*(.10+.16*damp+.14*mud)-.10*tq.b;alb*=1.+.10*tq.g*(1.-damp);
  /* pale sand under a high sun: hardly a shadow falls, and yet it is not paper. The hollows of the ripples are warmer and a little darker, a slope turned from the sun is softly shaded,
     there are coarse grains as far as one can see them, and the wind has laid it finer here and coarser there */
  {float hn=uWa.z*sa*cover*(1.-.75*damp);if(hn>.01&&fp<.30){vec2 sd=uSunDir.xz/max(length(uSunDir.xz),.05);float c4=1.-smoothstep(.012,.075,fp),cg=.5;if(c4>0.)cg=mix(.5,textureGrad(uMat,vec3(wp/4.7+.21,3.),gx/4.7,gy/4.7).g,c4);
    float ho=(1.-smoothstep(.36,.58,hs))*(1.-smoothstep(.05,.30,fp))*flat_,co=smoothstep(.38,.72,n1.x*.6+n1.z*.4),
      lay=smoothstep(.36,.70,texture(uNoi,vec2(wq.x/52.,wq.y/8.)+n1.zw*.05).g);
    alb*=mix(vec3(1.),vec3(.80,.735,.64),hn*clamp(ho*.72+(cg-.5)*-1.3*(.5+co)+.34*co+.30*lay-.12,0.,1.15))*(1.+hn*clamp(dot(cs,-sd)*.62,-.24,.12));}}
  float ao=clamp(1.+rut*2.6,.50,1.)*mix(1.,.62+.76*m.y,.6)*mix(1.,.72+.56*gr.r,.5*gk*cover);
  vec3 N=normalize(vec3(-sl.x,1.,-sl.y));{float nv=dot(N,V),lo=min(V.y,.01)*.5;if(nv<lo)N=normalize(N+V*(lo-nv));}
  float sg=sqrt(s2*.5),Fr0=fres(max(dot(N,V),V.y*.5)+.55*sg),F=clamp(Fr0*mix(mix(uWa.w,1.,.72),uMi.z,smoothstep(.22,.85,V.y)),0.,1.);
  /* when the sun is low or gone the sky stays in the water right up to your feet, as on wet salt at dusk */
  {float k=1.-uWa.y;F+=(1.-F)*.30*k*k;}
  /* and at noon a lagoon seen from low down is still a mirror: what stands in it stands on its head in the turquoise */
  F+=(1.-F)*.22*uWa.z*(1.-smoothstep(.18,.66,V.y));
  /* the light the waves gather on the floor: worked out in SHEET.before by sending it through them. The deeper, the wider the net; and the rings a wheel sends out draw theirs as well */
  if(uWa.z>0.&&cover<1.&&dep>.002&&fp<.7){vec2 c=wp+off-uSunDir.xz/max(uSunDir.y,.3)*dep*.7+(n1.zw-.5)*1.1+(n0.xy-.5)*7.;float d1=smoothstep(.16,.70,dep),k=uWa.z*smoothstep(.008,.14,dep)*(1.-.45*smoothstep(.25,.80,dep))*(1.-smoothstep(1.1,2.6,dep))*(.20+.80*smoothstep(.38,.72,g2*.55+n1.y*.45))*(1.-.50*smoothstep(.015,.07,fp));
    vec2 ax=dx/4.8,ay=dy/4.8,bx=vec2(dx.x*.6-dx.y*.8,dx.x*.8+dx.y*.6)/8.3,by=vec2(dy.x*.6-dy.y*.8,dy.x*.8+dy.y*.6)/8.3;
    /* (never sharper than five dots of the picture: close to the lens a thread of light would show its corners) */
    {float fs=max(1.,5.*4.8/(float(textureSize(uRip,0).x)*max(fp,1e-5)));fs=min(fs,5.*4.8/(float(textureSize(uRip,0).x)*max(fn,1e-5)));fs=max(fs,1.);ax*=fs;ay*=fs;bx*=fs;by*=fs;}
    #if LAP>2
    vec2 cd=uSunDir.xz*dep*.02+sl*dep*.04;vec3 a=vec3(textureGrad(uRip,vec3((c-cd)/4.8,2.),ax,ay).r,textureGrad(uRip,vec3(c/4.8,2.),ax,ay).r,textureGrad(uRip,vec3((c+cd)/4.8,2.),ax,ay).r),b=vec3(textureGrad(uRip,vec3(vec2(c.x*.6-c.y*.8,c.x*.8+c.y*.6)/8.3+.3,2.),bx,by).r);vec3 ca=mix(a,b,.25+.45*d1);
    #else
    float a=textureGrad(uRip,vec3(c/4.8,2.),ax,ay).r,b=textureGrad(uRip,vec3(vec2(c.x*.6-c.y*.8,c.x*.8+c.y*.6)/8.3+.3,2.),bx,by).r;vec3 ca=vec3(mix(a,b,.25+.45*d1));
    #endif
    /* (between the threads the floor is even: only what is brighter than the rest is drawn, or the net lies over everything like a snake's skin) */
    ca=max(ca-1.12,vec3(0.));alb*=1.+(min(ca*.95,vec3(2.6))-.10)*k;
    /* (the game's own ripples are flat between their points: how the water bends is asked of places a cell and a half to either side, or every cell shows as a plate) */
    if(fp<.09&&abs(wa.x)+abs(wa.y)>.0004){float e=uGw.x;vec4 c0=uVP*vec4(vP,1.),cx=uVP[0]*e,cz=uVP[2]*e;
      #define WK(o) textureLod(uWake,vec3((c0+(o)).xy/max((c0+(o)).w,.05)*.5+.5,0.),0.).xy
      float cu=clamp((WK(cx).x-WK(-cx).x+WK(cz).y-WK(-cz).y)/(2.*e),-9.,9.)*(1.-smoothstep(.04,.09,fp));alb*=mix(1.,1./clamp(1.+cu*dep*1.7,.62,1.7),uWa.z);}}
  /* what comes through the water, and what it gives back itself: white sand, then turquoise, then blue */
  float road=dep*(1.+1./max(V.y,.33));vec3 thru=exp(-vec3(3.6,.51,.125)*2.1*pow(dep,.66)*(.92+.21/max(V.y,.28))),scat=mix(vec3(.022,.258,.332),vec3(.008,.085,.20),smoothstep(.55,1.7,dep));float mk=(mud*.55+(.25*churn*n1.y+min(ch,1.)*.45)*(1.-.6*sand))*(1.-exp(-road*4.));
  float hole=smoothstep(.08,.30,lev);mk=mix(mk,1.-exp(-road*7.),hole);thru=mix(thru,vec3(exp(-dep*6.)),hole);scat=mix(scat,cm*.36,hole);
  vec3 body=alb*thru+scat*(1.-thru.r)*uWa.y;
  /* the side of a wave that leans to you shows more of the water and a longer way through it, the side that leans away shows the sky */
  {vec2 vh=V.xz/max(length(V.xz),.05);float cl_=1.-smoothstep(8.,50.,dist),le=clamp(dot(sl,vh)*(7.+7.*cl_)*(1.-.5*V.y)-(r0.z*k0+r1.z*k1)*2.6*cl_,-.45,.62)*(1.-.62*smoothstep(.45,.9,V.y))*smoothstep(.08,.45,dep)*uWa.z;
    /* (close to the lens a ripple is a small flat pane with an edge, not a cloud) */float nf=1.-smoothstep(.006,.026,fp);if(nf>0.)le=mix(le,le*1.7/(.42+1.9*abs(le)),nf*.8);body*=mix(vec3(1.),vec3(1.+le*1.25,1.+le*.80,1.+le*.55),1.-cover);}body=mix(body,cm*.42*(1.-.5*(1.-thru.g)),clamp(mk,0.,1.)*(1.-cover));
  body=mix(dot(body,vec3(.33))*vec3(.27,.24,.36),body,smoothstep(.10,1.02,uWa.y));
  /* ---- foam: lace where the wheels churn, and one thin torn line where the water ends on sand, with the ghost of the one before */
  float foam=clamp(ch*1.15-.22,0.,1.),fl=0.;{float ed=dep/max(shs,.007),k=sand*(1.-cover)*(1.-smoothstep(30.,90.,dist))*smoothstep(.0015,.007,shs);
    if(k>.01&&ed<2.6){float br=smoothstep(.30,.62,n1.y+.25*sin(t*.4+n0.x*40.)),w1_=max(.24,fp*1.2);fl=(1.-smoothstep(w1_*.35,w1_,ed))*(.45+.55*br)+(1.-smoothstep(.0,.13+fp,abs(ed-.55-.5*n1.w-.10*sin(t*.52+n0.x*26.))))*.62*smoothstep(.40,.65,n1.x)+(1.-smoothstep(0.,2.4,ed))*.14*n1.z;fl*=k;}}
  foam=max(foam,fl);float fg=0.;if(foam>.01&&fp<.25){vec4 a=textureGrad(uMat,vec3((wp+sl*.3+vec2(t*.013,-t*.009))/2.1,4.),gx/2.1,gy/2.1),b=textureGrad(uMat,vec3((wp.yx+sl*.3)/.93+.4,4.),gx.yx/.93,gy.yx/.93);float y=max(a.r,b.r*.92),th=1.-foam;fg=a.g;foam=mix(foam*.6,smoothstep(th*.92,th*.92+.30,y),1.-smoothstep(.05,.25,fp))*min(foam*2.2,1.);}
  foam*=1.-cover*.7;body=mix(body,vec3(.72,.75,.77)*(.72+.42*fg),foam*.85);F*=1.-.8*foam;
  /* ---- light on both */
  vec3 Nc=normalize(vec3(-cs.x,1.,-cs.y));Surf s;s.P=vP+vec3(0.,.02*cover,0.);s.V=V;s.Nc=Nc;s.N=normalize(mix(N,Nc,cover));s.ao=mix(1.,ao,cover);s.clear=0.;s.clearR=.05;s.trans=0.;
  /* (what is thrown back at the surface never gets down to the sand: without this the turquoise shines through every mirror image at noon) */
  s.diff=mix(body*mix(.24,.42,smoothstep(.03,.25,uWa.y))*mix(1.,2.381,smoothstep(.10,1.02,uWa.y))*(1.-.90*F*uWa.z)*(1.-.20*uWa.z*(1.-1.3*smoothstep(.40,.85,V.y))),alb,cover);s.F0=vec3(mix(.02,.035,cover));s.rough=mix(clamp(sqrt(sqrt(4.*s2+.0002)),.055,.6),.86,cover);
  float ro=smoothstep(.004,.030,sqrt(dot(sl,sl))*.7+sg);s.spec=mix(.12+.5*ro,.25,cover);
  float occ=carOcc(vP);s.ao*=mix(1.,occ,.75);
  vec3 col=vec3(0.);if(dot(uSunCol,uSunCol)>1e-6){float sh=sunShadow(s.P,s.N,dist,gl_FragCoord.xy);
    /* the ground's own small shadows: the wall of a rut, a crumb, the rim of a salt pan */
    if(sh>0.&&zm<.05&&dist<26.&&uShK>0.){float ly=max(uSunDir.y,.07),o=0.;vec2 ld=uSunDir.xz/ly;
      if(nk>0.&&abs(rut)+length(rs)*.06>.006){float w_=(1.-smoothstep(16.,26.,dist))*nk;for(int i=0;i<SHADE_;i++){float z=.16*(float(i)+ig)/float(SHADE_);z*=z/.16*.7+.3;o=max(o,(textureLod(uMLt,w+ld*z*uPw.z,0.).r-rut-z-.006)*w_*70.);}}
      if(rl>0.&&top>hd+.001){float h0=face(po);for(int i=0;i<SHADE_;i++){float z=(top-h0)*(float(i)+ig)/float(SHADE_);o=max(o,(face(po+ld*z)-h0-z-.0006)*rl*320.);}}
      sh*=1.-clamp(o,0.,1.)*mix(.92,.60,sa*uWa.z*(1.-damp))*uShK*mix(1.,cover,.6);}
    gSunSh=sh;if(sh>0.)col+=brdfL(s,uSunDir,uSunCol*sh,uSunSoft);}
  /* (lamps light the bed under the water, not the water itself, and only a little of either: or they lie as pale puddles on a black mirror. On white salt the lamp's own warm light is kept) */
  {Surf l=s;l.diff=mix(min(alb,vec3(.42,.36,.29))*mix(vec3(1.),thru,.3)*(.55+.45*smoothstep(.10,.55,V.y)),alb,cover);l.spec*=mix(.5,1.,cover);Surf l2=l;l2.spec*=cover;vec3 dl=vec3(0.);
   /* (the small blue lamps under the truck stand for the glow of the ground: in the water they may not be seen as lamps) */
   for(int i=0;i<uNDyn;i++){vec4 A=uDyn[i*3],B=uDyn[i*3+1],C=uDyn[i*3+2];bool bl=uGw.w>0.&&B.b>B.r*5.&&B.b>B.g*1.2;if(bl)dl+=evalRec(l2,A,B,C,vec4(C.w+.12,.03,0.,0.));else dl+=evalRec(l,A,B,C,vec4(C.w+.12,.03,0.,0.));}
   dl*=mix(1.,.30,smoothstep(.6,.9,(dl.r-max(dl.g,dl.b))/max(dl.r,1e-5)));
   col+=dl*mix(.10,.16,cover)+headlights(l)*mix(.17,.34,cover);}
  col=col*mix(1.,occ,.5)+skyFill(.5+.5*Nc.y)*s.diff*s.ao*(1.-F*(1.-cover));
  /* steep places are lit by the ground beside them as well */
  if(cover>0.)col+=uSunCol*max(uSunDir.y,0.)*.27*alb*alb*(1.-Nc.y)*cover;
  /* crystals: here and there one turns the sun straight at the lens */
  if(cr*cover*gk>.02&&dist<12.){float h1=h12(floor((wp+po)*230.)+floor(V.xz*7.));col+=(uSunCol*gSunSh*.55+uAmbUp*1.4)*cr*cover*gk*(1.-.7*damp)*smoothstep(.985,1.,h1)*(1.-smoothstep(.0015,.0045,fp));}
  /* ---- the mirror: what stands on the water, and behind it the sky itself, stars and all. Where a dot covers many ripples the reflection is their crowd: a few looks, spread as they lean */
  float wm=F*(1.-cover);vec3 R=reflect(-V,N);R.y=max(abs(R.y),.0008);float D=4000.,seen=0.;
  if(wm>.003){float px=2./(uProj[1][1]*uRes.y),tx=float(textureSize(uSkyTex,0).x)*.1591549;int n=sg<.0010?1:sg<.005?(LOOKS+1)/2:LOOKS;float ls=n>1?2.2/sqrt(float(n)):1.6,j2=ign(gl_FragCoord.yx+vec2(37.,17.),uFrame),air=0.;
    /* thin mist is in the mirror's picture but does not count as a thing there (nothing says how far it is). Close to where something does count the picture's own sky is taken, mist and
       all, and as far off as that thing; further out the sharper sky: so a cloud of spray has no cut edge in the water */
    float D0=60.,veil=0.;bool th=false;vec2 mc=sc*uMr.xy+uMr.zw;if(uMi.x>.5){float A0=textureLod(uMir,mc,0.).a,A2=0.;vec2 o=1./vec2(textureSize(uMir,0));
      for(int i=0;i<VEIL;i++){float an=float(i)*2.399+ig*6.2831853,q=9.+36.*float(i)/float(VEIL);float a=textureLod(uMir,clamp(mc+vec2(cos(an),sin(an))*q*o,vec2(.001),vec2(.999)),0.).a;if(a>1.4&&a<4e4){veil+=1.;A2+=a;}}
      if(veil>0.){A2/=veil;veil=smoothstep(0.,.42,veil/float(VEIL));}if(!(A0>1.4&&A0<4e4))A0=A2;
      if(A0>1.4){D0=max(dist*max(A0/vCur.w-1.,0.),.05);th=true;}vec2 u=mirAt(vP,R,D0);float A1=textureLod(uMir,clamp(u,vec2(.001),vec2(.999)),0.).a;if(A1>1.4&&A1<4e4){D0=min(dist*max(A1/vCur.w-1.,0.),th?max(D0,1.)*3.:1e9);th=true;}}
    vec3 mir=vec3(0.);float cap=mix(400.,16.,smoothstep(.002,.02,sg)),cs_=mix(max(cap,60.),5.,smoothstep(.022,.045,sg));   /* (in torn water one look in a hundred hits the sun: held back, or it is drawn out into a dotted line at speed) */
    /* the night's helped mirror is for the sky and the stars. Mist and steel lit by the blue are bright enough: what they are brighter than the sky
       comes back as water really gives it back */
    float kT=mix(1.,clamp(Fr0*.95/max(F,.02),0.,1.),step(.001,uGw.w));vec3 cS=uSkyHor*.36+uSkyZen*.64;
    #define TAME(c) (c)-max((c)-cS,vec3(0.))*(1.-kT)*smoothstep(.25,.7,1.-(c).r/max((c).b,1e-4))
    for(int i=0;i<LOOKS;i++){if(i>=n)break;vec3 r=R;if(n>1){float a=(float(i)+ig)/float(n),rr=sqrt(-2.*log(1.-a*.955)),an=6.2831853*fract(float(i)*.61803+j2);vec2 o=sg*rr*vec2(cos(an),sin(an));vec3 Nk=normalize(vec3(-sl.x+o.x,1.,-sl.y+o.y));r=reflect(-V,Nk);r.y=max(abs(r.y),.0008);}
      /* (gt: how much of this look the mirror's picture knows. A ripple close to the lens looks past the picture's edge: there it goes over into the open sky, and is never cut) */
      float gt=0.;vec3 c3=vec3(0.);if(uMi.x>.5){vec2 u=mirAt(vP,r,D0),a=abs(u-.5)-.499;float o=max(a.x,a.y);if(o<.045){vec4 c=textureLod(uMir,clamp(u,vec2(.001),vec2(.999)),0.);c3=min(c.rgb,vec3(cap));c3=TAME(c3);
        gt=(c.a>1.4&&c.a<4e4?1.:veil)*(1.-smoothstep(0.,.045,o));if(i==0&&gt>.6)D=max(D0,.5);}}
      vec3 m=c3;if(gt<1.){vec4 k=skyDome4(r,max(log2((px*.8+sg*ls)*tx),0.));m=mix(min(skyLit(k)+skySun(r,px*.6+sg*(n>1?.45:1.2))*k.a*k.a,vec3(cs_)),c3,gt);air+=k.a*(1.-gt);}mir+=m;}
    mir/=float(n);air/=float(n);
    if(uStars>0.&&air>.1&&sg<.05){float w2=sg*1.4;mir+=starsNew(R,sqrt(px*px*.6+w2*w2),dot(mir,vec3(.33)))*air*air*(1.+1.3*smoothstep(.4,.9,V.y))*px*px/(px*px+w2*w2*2.);}
    /* and close by, the dry rim just beyond this spot, upside down */
    #if LAP>1
    if(rl>0.&&top>zm+.002&&hit<.5){float a=0.,T=min((top-zm)/max(V.y,.09),.5);for(int i=1;i<=6;i++){float u=T*(float(i)-ig)/6.;a=max(a,smoothstep(-.0008,.0012,face(-V.xz*u)-zm-V.y*u));}mir=mix(mir,alb*(uSunCol*gSunSh*.25*max(uSunDir.y,0.)+skyFill(.4)*.7),a*rl*.85);}
    #endif
    seen=dot(mir,vec3(.33))*wm-dot(col,vec3(.33))*.7;col+=mir*wm;}
  /* ---- the blue: churned glow mud, and the water over it; round it a shimmer, and its light on the ground beside it */
  if(uGw.w>0.){float J=wa.a*(1.-.25*cover*(1.-press))*mix(1.,.50+1.0*gr.r,gk*.7),H=textureLod(uWake,vec3(sc,0.),3.2).a*.15+textureLod(uWake,vec3(sc,0.),4.6).a*.18+textureLod(uWake,vec3(sc,0.),6.).a*.10;
    if(J+H>.002){vec3 gc=mix(vec3(.012,.11,.85),vec3(.045,.62,.97),smoothstep(.05,.66,J))*J+vec3(.42,.50,.42)*max(J-1.05,0.)*.8;col+=(gc+vec3(.004,.085,.75)*H*(.40+.45*wm+1.1*dot(alb,vec3(.33))*(.5+.8*m.y)))*uGw.w;}}
  col=fogOver(col,vP,dist);
  /* by night a beach far off sinks into the haze: seen from its edge it would be one pale line, ruled along the horizon */
  {float q=(1.-uWa.y)*cover*.85*smoothstep(90.,520.,dist);if(q>.003)col=mix(col,hazeCol(-V),q);}
  if(any(equal(floatBitsToUint(col)&uvec3(0x7f800000u),uvec3(0x7f800000u))))col=vec3(0.);
  oCol=vec4(min(col,vec3(6e4)),clamp(vCur.w,0.,59000.));oNrm=vec4(octEnc(normalize(mix(vec3(0,1,0),Nc,cover))),mix(.05,.86,cover),0.);
  oVel=(vCur.xy/vCur.w-vPrev.xy/vPrev.w)*.5;
  /* (a dot moves as what it shows: the mirrored thing, wherever that is the brighter of the two; or the stars down there are drawn out into streaks) */
  if(wm>.12||seen>0.){vec4 v=vec4(vP+vec3(R.x,-R.y,R.z)*D,1.),a=uVPnj*v,b=uPrevVP*v;if(a.w>.1&&b.w>.1)oVel=(a.xy/a.w-b.xy/b.w)*.5;}
}
