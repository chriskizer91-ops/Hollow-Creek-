"""The ground and the water close to the lens (src/ground.js, src/ground.glsl): the sheet's own net made finer and raised to the true heights near the lens, and its painter told what lies there.
Everything asks uGdK.y, which is above 0 only on the set and only in the picture itself."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/../src/'
def apply(r,S):
    gl=open(SRC+'ground.glsl',encoding='utf8').read().rstrip('\n'); part=lambda n:gl.split('//@'+n+'\n')[1].split('\n//@')[0]
    js,hand=open(SRC+'ground.js',encoding='utf8').read().rstrip('\n').split('\n//@SET\n')
    r("const BOOT={};\ntry{rutInit();",js.replace('@@GROUND_GLSL@@',gl)+"\n"+hand+"\nconst BOOT={};\ntry{rutInit();")
    # ---- how far each wheel had turned and which side it is on, kept with the places of its track: the print is the tyre's own
    r("XT[2]=load;}","XT[2]=load;XT[3]=(w.ang||0)+(w.hp[2]<0?100:0);}")
    r("const XT=[0,0,0],","const XT=[0,0,0,0],")
    r("A[o+14]=XT[2];A[o+15]=0;","A[o+14]=XT[2];A[o+15]=XT[3];")
    r("data:()=>({A,X,N,NN,F})});})();","data:()=>({A,X,N,NN,F}),send,inner:()=>({vao,tear,N,NN,NR})});})();")
    # ---- the sheet's net: finer near the lens (gdNear), raised to the plates
    r("uniform vec4 uPf;                                              /* the layer's pictures are rolled up: by how much */",part('READ')+"\nuniform vec4 uPf;                                              /* the layer's pictures are rolled up: by how much */")
    r("  float d=min(length(vec3(p.x-uCam.x,uCam.y-uPq.z,p.y-uCam.z)),","  float d=min(gdNear(length(vec3(p.x-uCam.x,uCam.y-uPq.z,p.y-uCam.z))),")
    r("  p-=mod(aG,2.)*c*k;\n","  p-=mod(aG,2.)*c*k;if(uGdK.y>.5)p+=vec2(uGdM[1].w,uGdM[2].w)*(d/uPc.x)*(1.-smoothstep(10.,24.,d));\n")
    r("  vP=vec3(p.x,uPq.z+max(g.x,g.y),p.y);\n","  float gy=uPq.z+g.x;if(uGdK.y>.5){float w;vec4 a=gdGet(uGdA,p,c*(1.+k)*.5,w)*uGdM[0].w;w*=uGdM[0].w;gy=gy*(1.-w)+a.x+uGdK.x*w;}\n  float lv=g.y;if(uGdK.y>.5&&gy<uPq.z+lv+.12){float w;vec4 a=gdGet(uGdE,p,c*(1.+k)*.5,w);lv+=a.x*uGdM[0].w;}\n  vP=vec3(p.x,max(gy,uPq.z+lv),p.y);vDry=gy-uPq.z-lv;\n")
    r("void main(){\n  float c=aI.z/16.;vec2 p=aI.xy+aG*c;","out float vDry;/* over 0: dry ground, under 0: water stands on it */\nvoid main(){\n  float c=aI.z/16.;vec2 p=aI.xy+aG*c;")
    r("return Math.min(Math.hypot(dx,e[1],dz),Math.hypot(tx,tz)+o);}","return Math.min(GROUND.far(Math.hypot(dx,e[1],dz)),Math.hypot(tx,tz)+o);}")
    r("mx[1]=ho+(isl?16:1.2);if(F&&","mx[1]=ho+(isl?16:1.2);if(s<=4)GROUND.box(x+s/2,z+s/2,s,mn,mx);if(F&&")
    r("uPt[2]=o;S.squares=pick(frustum(toWorld(U.uVP)),[c.eye[0],c.eye[1]-ho,c.eye[2]],[t.p[0],t.p[2]],o,q.K,q.fin,12000,ho);","uPt[2]=o;GROUND.sees(true);S.squares=pick(frustum(toWorld(U.uVP)),[c.eye[0],c.eye[1]-ho,c.eye[2]],[t.p[0],t.p[2]],o,q.K,GROUND.live()?GROUND.fin:q.fin,12000,ho);GROUND.sees(false);")
    r("uMir:mT||blank,uMat:mat,uIsl:FLATS.islT||blank});}","uMir:mT||blank,uMat:mat,uIsl:FLATS.islT||blank});GROUND.give(P,P===S.P);}")
    r("uniforms(S.P,U,texs,q.K);gl.enable(gl.CULL_FACE);gl.cullFace(gl.BACK);draw();","uniforms(S.P,U,texs,q.K);gl.enable(gl.CULL_FACE);gl.cullFace(gl.BACK);draw();GROUND.stay(R);")
    r("lv,lap,pick,pics:","give:uniforms1,nums:()=>({uPl,uPw,uPq,uPf,uPi}),texts:()=>({GL,GLL}),lv,lap,pick,pics:")
    r("function draw(){gl.bindVertexArray(vao);","const uniforms1=(P,U,texs)=>uniforms(P,U,texs,34);\nfunction draw(){gl.bindVertexArray(vao);")
    # ---- the same moment, the same sky: a take asked for a new sky picture by the hour it had last asked for itself. If the clock had hung another one since (another hour chosen, a take
    #      put down and another begun), the old one stayed, and the truck and the water mirrored it. Now it goes by the sky that hangs there, and after a seek by the very hour
    r("  start(){if(APP.hour>=0","  get hung(){return baked?baked.h:-9;},\n  start(){if(APP.hour>=0")
    r("if(Math.abs(CLOCK.h-baked)>.008){baked=CLOCK.h;CLOCK.redo=true;}}","if(Math.abs(CLOCK.h-CLOCK.hung)>.008)CLOCK.redo=true;}")
    r("if(me!==job)return;}}light(i);recam();};","if(me!==job)return;}}light(i);if(!chosen()&&CLOCK.h!==CLOCK.hung)CLOCK.redo=true;recam();};")
    r("{CLOCK.set(T.hr[i],true);baked=T.hr[i];}","CLOCK.set(T.hr[i],true);")
    r("let baked=-1;\nfunction light(i)","function light(i)")
    # ---- and the same truck: how open each corner of it stands is worked out beside the game, and laid onto it a quarter of a megabyte with every picture drawn. So the first pictures of a page showed
    #      another truck than the later ones. The set waits until all of it is there (SET.at in ground.js)
    r("S.ready=o=>!lv()||!wk||S.bad||!!o.body.open;","S.ready=o=>!lv()||!wk||S.bad||!!o.body.open;S.wants=()=>!!wk&&!S.bad&&(S.up.length>0||wait.some(q=>q))||Object.values(HCLOW).some(q=>!q.bad&&!(q.S&&q.S.far));S.all=()=>{while(S.up.length)take();};")
    # ---- the painter (only the set's own, sheet_lap.glsl): where the plates are, height, slope and shade of the ground come from them
    P=S(); i=P.index("/* ================= THE SAME SHEET ON A LAPTOP"); L0=L=P[i:P.index('`',i)]
    def q(a,b):
        nonlocal L
        if L.count(a)!=1: raise SystemExit(f't6_ground, the painter: MISMATCH {L.count(a)} : {a[:160]!r}')
        L=L.replace(a,b)
    q("//@COMMON\n/* a picture read without","//@COMMON\n"+part('ONCE')+"\n"+part('MARCH')+"\n/* a picture read without")
    L=L.replace("texture(uNoi,","once(uNoi,")
    q("in vec4 vN0;\n","in vec4 vN0;in float vDry;uniform vec2 uPc;\n"+part('KEPT')+"\n")
    q("vec2 X=vP.xz,wp=X+uPo,dx=dFdx(X),dy=dFdy(X);vec3 E=uCam-vP;float dist=length(E);vec3 V=E/dist;","vec2 X=vP.xz,dx=dFdx(X),dy=dFdy(X);vec3 E=uCam-vP;float dist=length(E);vec3 V=E/dist;\n"+part('KEEP')+"\n"+part('HIT')+"\n  vec2 wp=X+uPo;")
    q("*dep0*(1.-smoothstep(.05,.5,fp));\n  cr=clamp(s0.w,0.,1.);","""*dep0*(1.-smoothstep(.05,.5,fp));
  float gw=0.,ew=0.,gf=dist*2./(uProj[1][1]*uRes.y);vec4 ga=vec4(0.),gb=ga,gc4=vec4(.5,.5,1.,0.);vec2 GX=X;vec4 gE=vec4(0.);
  if(uGdK.y>.5&&dist<70.){/* (through the water the line of sight is bent, and followed to where it meets the bed) */
    gdJ=fract(ign(gl_FragCoord.xy,uFrame+5)+uFLi);vec2 es;if(lev-g>-.30)gE=gdWat(X,gf,ew,es);if(ew>0.){sl+=es/max(1.,length(es)*.45);lev+=gE.x;gdUp=gE.x;}
    vec2 gu=-V.xz/max(sqrt(1.-.56*(1.-V.y*V.y)),.4)*.75+sl*1.3;float dp=dep0;/* (no dice on dry ground: it leaves a comb of dots along a hard edge) */if(lev-fill<g-.05)gdJ=-1.;ga=gdGet(uGdA,X+gu*dp,gf,gw);
    if(gw>0.&&lev-fill>g-.05)for(int i=0;i<3;i++){float d=clamp(uPq.z+lev-fill-(uGdK.x+ga.x/max(gw,.01)),0.,1.2);dp=mix(dp,d,.8);ga=gdGet(uGdA,X+gu*dp,gf,gw);}
    if(gw>0.){GX=X+gu*dp;off=mix(off,gu*dp,gw);float w;ga/=gw;gb=gdGet(uGdB,GX,gf,w)/max(w,.01);gc4=gdGet(uGdC,GX,gf,w)/max(w,.01);
      /* (what was pressed, crumbled, torn: the plates know it better than the track drawn in the picture) */gw*=(1.-smoothstep(40.,70.,dist))*uGdM[0].w;tq=mix(tq,vec4(gb.rgb,1.),gw);press=mix(press,gb.r,gw);}}
  cr=clamp(s0.w,0.,1.);""")
    # (a steep wall has its grain laid on from the side: seen only from above it would run down the wall in streaks)
    q("gr=textureGrad(uMat,vec3(wp+off+po,3.),gx,gy);","gr=textureGrad(uMat,vec3(wp+off+po,3.),gx,gy);{float st=gw*smoothstep(.40,.95,length(ga.yz));if(st>.01){vec2 w=ga.yz*ga.yz,p=wp+off+po,a=vec2(gf*1.3,0.);w*=w;w/=w.x+w.y+1e-6;float y=uGdK.x+ga.x;gr=mix(gr,textureGrad(uMat,vec3(p.y,y,3.),a,a.yx)*w.x+textureGrad(uMat,vec3(p.x,y,3.),a,a.yx)*w.y,st);}}")
    q("rl=(1.-smoothstep(7.,14.,dist))*(1.-smoothstep(.010,.035,fp)),hit=0.;","rl=(1.-smoothstep(7.,14.,dist))*(1.-smoothstep(.010,.035,fp))*(1.-step(.001,gw)),hit=0.;")
    for a in ("if(cr>.01){vec4 a=textureGrad(uMat,vec3((pC+po)/16.,0.)","if(mud>.01){vec4 a=textureGrad(uMat,vec3((pM+po)/12.8,1.)"): q(a,a.replace(">.01){",">.01&&gw<.99){"))
    q("if(rough_>.02){vec2 p=wp+po;","if(rough_>.02&&gw<.99){vec2 p=wp+po;")
    q("  float print_=press*(1.-smoothstep(.40,.85,churn))*(1.-tw);\n","  float print_=press*(1.-smoothstep(.40,.85,churn))*(1.-tw);m=mix(m,vec4(0.,ga.w,0.,0.),gw);print_*=1.-gw;\n")
    q("  float h=g+hd*(1.-smoothstep(.12,.6,fp)),dep=lev-fill-h+swash;","  swash*=1.-gw;float h=mix(g+hd*(1.-smoothstep(.12,.6,fp)),ga.x+uGdK.x-uPq.z,gw),dep=lev-fill-h+swash;")
    q("dep+=(n1.x*.6+n1.w*.4-.5)*.026*sand*","dep+=(n1.x*.6+n1.w*.4-.5)*.026*sand*(1.-gw)*")
    q("vec2 mirAt(vec3 P,vec3 R,float D){vec4 q=uVP*vec4(P+vec3(R.x,-R.y,R.z)*D,1.);",part('UP')+"\nvec2 mirAt(vec3 P,vec3 R,float D){vec4 q=uVP*vec4(P+vec3(R.x,-R.y,R.z)*D-vec3(0.,2.*gdUp,0.),1.);")
    q("float wdt=max(fwidth(dep)*.75,.0008)+.0012,","float wdt=max(min(fwidth(dep)*.75,mix(1e9,gf*2.5,step(.01,gw))),.0008)+.0012,")
    q("  vec2 cs=sl2+rs+m.zw*(1.-smoothstep(.10,.5,fp));\n","  vec2 cs=mix(sl2+rs+m.zw*(1.-smoothstep(.10,.5,fp)),ga.yz+(gr.ba-.5)*(.6+.7*cr+1.3*smoothstep(.5,1.3,length(ga.yz)))*gk,gw);\n")
    q("cs*=inversesqrt(1.+dot(cs,cs)/pow(mix(4.,.80,sa*(1.-damp)),2.));","cs*=mix(inversesqrt(1.+dot(cs,cs)/pow(mix(4.,.80,sa*(1.-damp)),2.)),1.,gw);")
    q("  vec3 N=normalize(vec3(-sl.x,1.,-sl.y));{float nv=","  ao=mix(ao,gc4.z*mix(1.,.72+.56*gr.r,.3*gk*cover),gw);\n  vec3 N=normalize(vec3(-sl.x,1.,-sl.y));{float nv=")
    q("s.P=vP+vec3(0.,.02*cover,0.);","s.P=vP+vec3(0.,.02*cover*(1.-gw),0.);")
    q("if(sh>0.&&zm<.05&&dist<26.&&uShK>0.){","if(sh>0.&&gw>.002&&uShK>0.&&dep<.25){float w;gdJ=-1.;sh*=1.-(1.-gdGet(uGdZ,GX,gf*(1.+2.*smoothstep(.5,1.4,length(ga.yz))),w).r/max(w,.01))*gw*uShK*(1.-smoothstep(.10,.25,dep));}\n    if(sh>0.&&gw<.99&&zm<.05&&dist<26.&&uShK>0.){")
    q("  vec3 Nc=normalize(vec3(-cs.x,1.,-cs.y));Surf s;","  /* (foam is lit as it lies on the water, not as the bed under it) */cs=mix(cs,sl*1.2,clamp(foam*1.5,0.,1.)*(1.-cover)*ew);vec3 Nc=normalize(vec3(-cs.x,1.,-cs.y));Surf s;")
    q("+skyFill(.5+.5*Nc.y)*flOpen(vP,normalize(mix(vec3(0,1,0),Nc,.7)))*s.diff*s.ao*(1.-F*(1.-cover));","+mix(vec3(skyFill(.5+.5*Nc.y)),skyFill(1.)*gdSky(Nc,vec4(mix(gc4.xy,vec2(.5),clamp(foam*1.5,0.,1.)*(1.-cover)),1.,1.)),gw)*flOpen(vP,normalize(mix(vec3(0,1,0),Nc,.7)))*s.diff*s.ao*(1.-F*(1.-cover));")
    q("foam*=1.-cover*.7;body=mix(body,vec3(.72,.75,.77)*(.72+.42*fg),foam*.85);","foam=max(foam*mix(1.,.85,ew),max(gE.b/max(ew,.01),fl*.6)*ew);/* (over the blue hardly any: it would lie on the light like the land on a map) */if(uGw.w>0.)foam*=1.-.9*smoothstep(.03,.30,wa.a)*ew;foam*=1.-cover*.7;body=mix(body,vec3(.72,.75,.77)*(.72+.42*fg),foam*.85);")
    q("  /* ---- the mirror: what stands on the water, and behind it",part('SKIN')+"\n  /* ---- the mirror: what stands on the water, and behind it")
    q("+textureLod(uWake,vec3(sc,0.),6.).a*.10;\n","+textureLod(uWake,vec3(sc,0.),6.).a*.10;\n"+part('BLUE')+"\n")
    q("smoothstep(.985,1.,h1)*(1.-smoothstep(.0015,.0045,fp));}","smoothstep(.985,1.,h1)*(1.-smoothstep(.0015,.0045,fp))*(1.-gw);}")
    q("  float ro=smoothstep(.004,.030,","  s.diff=mix(s.diff,mix(vec3(.72,.75,.78),vec3(.40,.68,.73),.4*uWa.z*(1.-smoothstep(.3,1.,foam)*.6))*(.52+.62*fg),foam*mix(.30,.85,uWa.y)*ew);\n  float ro=smoothstep(.004,.030,")
    q("  alb*=shade*mix(1.,.72+.56*gr.g,gk)","""  {float sp=(1.-smoothstep(.0009,.003,fp))*gw*sa;if(sp>.01){vec2 G=GX+uPo;if(dot(ga.yz,ga.yz)>.5)G=vec2(abs(ga.y)>abs(ga.z)?G.y:G.x,uGdK.x+ga.x);float h=h12(floor(G*900.)),h2=h12(floor(G.yx*620.)+9.7);alb*=1.+sp*(-.42*smoothstep(.965,.975,h)+.45*smoothstep(.975,.985,h2)+.22*(h-.5));}
   /* (a piece of shell, washed pale) */if(gb.a>.01)alb=mix(alb,mix(vec3(.80,.74,.67),vec3(.70,.52,.46),smoothstep(.55,.9,ga.w))/max(shade,.3),gb.a*gw*.85);alb*=1.-.20*mud*gw*max(gb.r,gb.b*.7);}
  alb*=shade*mix(1.,.72+.56*gr.g,gk)""")
    q("    seen=dot(mir,vec3(.33))*wm-",part('RIM')+"\n    seen=dot(mir,vec3(.33))*wm-")
    r(L0,L)
