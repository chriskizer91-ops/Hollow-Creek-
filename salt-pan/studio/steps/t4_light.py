"""True light on the film set (src/light.js, src/light.glsl): the sun as a disc with a close shadow map, the whole sky's light with what is in its way, the light the ground throws back,
the ground and the plants in the paint, the water's mirror at full size, the eye. All of it asks uFL.x, which is above 0 only while the set is open."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/../src/'
def apply(r,S):
    gl=open(SRC+'light.glsl',encoding='utf8').read().rstrip('\n'); sun,sky=gl.split('//@SUN\n')[1].split('//@SKY\n')
    js,hand=open(SRC+'light.js',encoding='utf8').read().rstrip('\n').split('\n//@SET\n')
    r("\nfunction worldGL(){","\n"+js+"\nfunction worldGL(){"); r("\nconst BOOT={};\ntry{rutInit();","\n"+hand+"\nconst BOOT={};\ntry{rutInit();")
    # ---- the shaders that all share
    # (both of them ask it: the phone's sunShadow and the laptop's, build/s10_3_light.py, which is the set's)
    r("float sunShadow(vec3 P,vec3 N,float vd,vec2 px){\n  if(uCSMOn<=0.0)return 1.0;\n","float sunShadow(vec3 P,vec3 N,float vd,vec2 px){\n  if(uFL.x>.5){float q=flSun(P,N,ign(px,uFrame)*6.283);if(q>=0.)return q;}\n  if(uCSMOn<=0.0)return 1.0;\n",2)
    # the laptop's soft edges are guessed from one place of the sun; here the sun itself goes over its disc from one sub picture to the next. So its maps are read hard: four looks a dot apart, lifted by two of
    # the map's dots, whatever stands there. And the one round the truck is not drawn at all: the close map does its work, eight times as fine
    r("  vec4 q=k==0?uCSMN*vec4(Q,1.):uCSMM[k-1]*vec4(Q,1.);vec3 p=","  bool fl=uFL.x>.5;if(fl){Q=P+N*tex*2.2;b0=tex*.7;}\n  vec4 q=k==0?uCSMN*vec4(Q,1.):uCSMM[k-1]*vec4(Q,1.);vec3 p=")
    r("float n=0.,a=dice.x*6.2831853;\n  for(int i=0;i<SH_LOOK;i++)","float n=0.,a=dice.x*6.2831853;\n  if(fl){for(int i=0;i<4;i++){a+=1.5707963;n+=shTap(k,vec3(clamp(p.xy+vec2(cos(a),sin(a))*tex*.85*uv,lo,hi),p.z-b0/T.y));}return n*.25;}\n  for(int i=0;i<SH_LOOK;i++)")
    r("float s=shMap(0,P,N,dice),v=","float s=uFL.x>.5?-1.:shMap(0,P,N,dice),v=")
    r("if(all(greaterThan(p,vec3(.001)))&&p.x<.499&&p.y<.999&&p.z<.999)return mix(1.,textureLod(uCSM0","if(uFL.x<.5&&all(greaterThan(p,vec3(.001)))&&p.x<.499&&p.y<.999&&p.z<.999)return mix(1.,textureLod(uCSM0")
    r("for (const h of this.extra) h.shadow && h.shadow(this, P, this.csmN, \"sun\", 0);","if (!LIGHT.film) for (const h of this.extra) h.shadow && h.shadow(this, P, this.csmN, \"sun\", 0);")
    # (far away the disc's edge is a dot wide: the two far maps take turns, each with the matrix it was drawn with)
    r("if (!this.shadowAll && (k === 1","if (LIGHT.rest(k) || !this.shadowAll && (k === 1")
    r("          if (k === 1 && (this.frameN + 1) % (this.Q.mid || 2)) continue;","          if (LIGHT.rest(k) || k === 1 && (this.frameN + 1) % (this.Q.mid || 2)) continue;")
    r("for(int i=0;i<4+2*FINE;i++){a+=2.3999632;s+=textureLod(uHLSh,vec3(p.xy+vec2(cos(a),1.35*sin(a))*g*sqrt((float(i)+.5)/float(4+2*FINE)),p.z-b),0.);}return s/float(4+2*FINE);}","int m=uFL.x>.5?4:4+2*FINE;for(int i=0;i<m;i++){a+=2.3999632;s+=textureLod(uHLSh,vec3(p.xy+vec2(cos(a),1.35*sin(a))*g*sqrt((float(i)+.5)/float(m)),p.z-b),0.);}return s/float(m);}")
    r("/* ---- headlights: two lamps share one shadow map;",sun+"/* ---- headlights: two lamps share one shadow map;")
    # (the game's own maps lift a place by a hand's breadth, so that nothing speckles. On the set by two of the map's dots)
    r("  vec4 q=uCSMM[k]*vec4(P+N*(.02+.03*float(k)*float(k)),1.0);vec3 p=q.xyz*.5+.5;","  float dt=uFL.x>.5?uCSMS.w*1.3333/length(vec3(uCSMM[k][0][0],uCSMM[k][1][0],uCSMM[k][2][0])):0.;vec4 q=uCSMM[k]*vec4(P+N*(uFL.x>.5?dt*2.2:.02+.03*float(k)*float(k)),1.0);vec3 p=q.xyz*.5+.5;")
    r("  float b=.0002*(1.0+float(k)*1.5);float tx=uCSMS.w;float s=0.0;","  float b=uFL.x>.5?dt*.7*length(vec3(uCSMM[k][0][2],uCSMM[k][1][2],uCSMM[k][2][2])):.0002*(1.0+float(k)*1.5);float tx=uCSMS.w;float s=0.0;")
    r("uniform float uSunSoft;float gSunSh=1.;\n",sky+"uniform float uSunSoft;float gSunSh=1.;\n")
    # (what faces away from the lens or is bent by paint only: the shadow goes by the true face)
    r("float sh=sunShadow(s.P,s.N,vd,px);gSunSh=sh;if(sh>0.0)c+=","vec3 fn=s.N;\n#ifdef FLFACE\n    if(uFL.x>.5){vec3 g=cross(dFdx(s.P),dFdy(s.P));float l=dot(g,g);if(l>1e-20)fn=g*inversesqrt(l)*(dot(g,s.V)<0.?-1.:1.);if(dot(fn,uSunDir)<0.)fn=-fn;}\n#endif\n    float sh=sunShadow(s.P,fn,vd,px);gSunSh=sh;if(sh>0.0)c+=")
    r("vec3 lnDirect(Surf s,vec2 px,float vd){vec3 c=vec3(0.);if(dot(uSunCol,uSunCol)>1e-6){float sh=sunShadow(s.P,s.N,vd,px);","vec3 lnDirect(Surf s,vec2 px,float vd){vec3 c=vec3(0.);if(dot(uSunCol,uSunCol)>1e-6){vec3 fn=s.N;if(uFL.x>.5){vec3 g=cross(dFdx(s.P),dFdy(s.P));float l=dot(g,g);if(l>1e-20)fn=g*inversesqrt(l)*(dot(g,s.V)<0.?-1.:1.);if(dot(fn,uSunDir)<0.)fn=-fn;}float sh=sunShadow(s.P,fn,vd,px);")
    r("vec3 ambient(Surf s){\n","vec3 ambient(Surf s){\n  if(uFL.x>.5)return flAmb(s.P,s.N)*s.diff*s.ao;\n")
    DOT="#define FLPX gl_FragCoord.xy\\n"
    r("const FS=G.FRAME+NOISE_T+G.PACK+G.LIGHTING+","const FS='"+DOT+"#define FLFACE\\n'+G.FRAME+NOISE_T+G.PACK+G.LIGHTING+")
    r("L=rutShaders().LITFN,old=[this.P,this.PP];","L='"+DOT+"'+rutShaders().LITFN,old=[this.P,this.PP];")
    r("S.P=G.program('sheet',V,H.HEAD+stars+FM,dm);S.PP=G.program('sheetProbe',V,H.HEAD+stars+FS,","const FD='"+DOT+"'+H.HEAD+stars;S.P=G.program('sheet',V,FD+FM,dm);S.PP=G.program('sheetProbe',V,FD+FS,")
    # ---- adding up. Light below nothing goes through to the end (light.glsl, flSkyN), the shade that was painted over the finished picture is off, and a glint on something that turns or runs past is
    # shared out over the dots round it: seen in one sub picture and missed in the next it would be a string of sparks and no streak
    r("  if(n.z>.105)c*=hcOcclusion(vT,octDec(n.xy));","  if(n.z>.105&&uFLs<.5)c*=hcOcclusion(vT,octDec(n.xy));")
    r("  o=vec4(max(c,vec3(0)),1.0);","  o=vec4(max(c,vec3(uFLs>.5?-3e4:0.)),1.0);")
    r("uniform vec4 uDive;\nvec3 hcPoint","uniform vec4 uDive;uniform float uFLs;uniform vec2 uFLx;float flKeep(float l){return mix(l,.3*uFLx.x,smoothstep(1.5,3.,l/uFLx.x));}\nvec3 hcPoint")
    # a glint finer than a dot (the edge of a door against the low sun, a wet lug) is met by two of the sub pictures here and by none there: a string of beads where a line of light should be. On what is
    # solid it is shared out over the dots round it. What is bright and broad, a lamp, the sun in a bumper, stays what it is. uFLx: what is white for the eye (a glint is half as bright again), and how much of a glint there can be
    r("  vec3 c=texture(uCol,vT).rgb;vec4 n=texture(uNrm,vT);\n","""  vec3 c=texture(uCol,vT).rgb;vec4 n=texture(uNrm,vT);
  if(uFLx.x>0.&&n.w>=0.&&texture(uDepth,vT).r<1.){vec3 e=vec3(0.);float k=0.,l;ivec2 p=ivec2(gl_FragCoord.xy),z=textureSize(uCol,0)-1;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){ivec2 q=clamp(p+ivec2(i,j),ivec2(0),z);vec3 a=texelFetch(uCol,q,0).rgb;l=max(max(a.r,a.g),a.b);
      if(l<=1.5*uFLx.x||texelFetch(uNrm,q,0).w<0.||texelFetch(uDepth,q,0).r>=1.)continue;k+=1.;e+=a*((min(l,uFLx.y)-flKeep(l))/l);}
    if(k>0.){l=max(max(c.r,c.g),c.b);c=mix(c*(l>1.5*uFLx.x?flKeep(l)/l:1.)+e/9.,c,smoothstep(3.5,6.5,k));}}
""")
    r("vec4 q=texture(uSrc,vT);vec3 c=min(q.rgb,vec3(3e4));float g=gain();oS=vec4(c,1.)*uW;","""vec4 q=texture(uSrc,vT);vec3 c=min(q.rgb,vec3(3e4));float g=gain();if(q.a>.02){vec3 e=vec3(0.);ivec2 p=ivec2(gl_FragCoord.xy),z=textureSize(uSrc,0)-1;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){vec4 n=texelFetch(uSrc,clamp(p+ivec2(i,j),ivec2(0),z),0);n.rgb=min(n.rgb,vec3(3e4));e+=(n.rgb-cap(n.rgb,g,1.5))*min(n.a*2.,1.);}c+=e/9.-(c-cap(c,g,1.5))*min(q.a*2.,1.);}oS=vec4(c,1.)*uW;""")
    r("o=vec4(texture(uS,vT).rgb,1.);oV=vec4(toLight(texture(uL,vT).rgb,gain())+texture(uM,vT).rgb,1.);","o=vec4(max(texture(uS,vT).rgb,0.),1.);oV=vec4(max(toLight(texture(uL,vT).rgb,gain())+texture(uM,vT).rgb,0.),1.);")
    r("vec3 l=toLook(c+b.rgb,g);","vec3 l=toLook(max(c+b.rgb,0.),g);")
    # ---- the renderer: the light before anything looks at it, the small pictures after its shadow maps, the eye held
    r("OPTIC.light(S, this.sub.i, this.sub.n);","OPTIC.light(S, this.sub.i, this.sub.n);\n      LIGHT.begin(this, S);")
    r("      this.shadowPass(S);\n","      this.shadowPass(S);\n      LIGHT.after(this, S);\n")
    r("eu.uReset = this.frameN < 2 || S.cut ? 1 : 0;","eu.uReset = this.frameN < 2 || S.cut || LIGHT.held() ? 1 : 0;")
    r("po.expoTex.uSrc = this.bl[Math.min(3, this.bl.length - 1)].t;","po.expoTex.uSrc = this.bl[Math.min(3 - LIGHT.lower, this.bl.length - 1)].t;")
    r("eu.uDt = S.dt || 1 / 60;","eu.uDt = LIGHT.since(S.dt) || 1 / 60;")
    # ---- the truck
    r("vec3 lnN0=vec3(0.);float lnK=1.;","vec3 lnN0=vec3(0.),lnNg=vec3(0.,1.,0.);float lnK=1.;")
    r("vec3 lnEnv(vec3 R,vec3 P,float rough){","""vec3 lnEnv(vec3 R,vec3 P,float rough){
  /* (on the set the ground is seen where it is, with its light and the truck's shadow, the plants stand in the box of mirrors, and the truck gets in its own way) */
  if(uFL.x>.5){vec3 b;if(R.y<-.012){float t=min((P.y-uFLg.w)/-R.y,400.);b=flFloor(P,R,rough*rough*2.+.004,textureLod(uProbe,normalize(P+R*t-uFloor.xyz+vec3(0.,1e-3,0.)),rough*uProbeLod).rgb);}else b=textureLod(uProbe,R,rough*uProbeLod).rgb;
    return flMirror(P,lnNg,R,rough,b);}
  """)
    r("  refl=lnEnv(","  lnNg=Ng;if(s.clear>.3)flShine=s.clearR;refl=lnEnv(")
    r("vec3 lnAmb(Surf s){","vec3 lnAmb(Surf s){if(uFL.x>.5)return flAmb(s.P,s.N)*s.diff*s.ao*uFLm.y*mix(1.+uFLm.z,1.,sat(lum(s.diff)*4.));")
    r("    s.ao*=mix(.20,1.,ca);s.diff*=mix(.7,1.,sat(ca*1.6));","    if(uFL.x>.5)s.ao*=mix(.62,1.,sat(ca*1.4));else{s.ao*=mix(.20,1.,ca);s.diff*=mix(.7,1.,sat(ca*1.6));}")
    # (the laptop's truck asks many pictures, and with the light's own there are more than thirteen: they step over the three places that the body's own, baked ones always have)
    r("tc>=0?13+tc:n++,l=gl","tc>=0?13+tc:(n===13&&(n=16),n++),l=gl")
    # (the truck stands in the light of the tail lamps and the torches like anything else)
    #  (dynLights itself: light.glsl, flDyn. Here the two painters that go through the lamps by themselves)
    r("    c+=evalRec(s,A,B,C,vec4(C.w+.12,.03,0,0))*k;}\n  return c;}\n#endif","    c+=flShade(s,A.xyz,evalRec(s,A,B,C,vec4(C.w+.12,.03,0,0))*k);}\n  return c;}\n#endif")
    r("else dl+=evalRec(l,A,B,C,vec4(C.w+.12,.03,0.,0.));}","else dl+=flShade(l,A.xyz,evalRec(l,A,B,C,vec4(C.w+.12,.03,0.,0.)));}")
    # ---- the ground and the water
    r("+skyFill(.5+.5*Nc.y)*s.diff*s.ao*","+skyFill(.5+.5*Nc.y)*flOpen(vP,normalize(mix(vec3(0,1,0),Nc,.7)))*s.diff*s.ao*",2)
    r("uniform vec4 uGw;","uniform float uFLo;/* is this the picture of the ground from above that lights the truck (src/light.js)? */\nuniform vec4 uGw;")
    r("Surf s;s.P=vP;s.V=V;s.N=vec3(0,1,0);s.Nc=s.N;","Surf s;s.P=uFLo>.5?vec3(vP.x,uPq.z+max(g.x,g.y)+.004,vP.z):vP;s.V=V;s.N=vec3(0,1,0);s.Nc=s.N;")
    r("+skyFill(1.)*s.diff;if(dep>0.)","+skyFill(1.)*s.diff*flOpen(s.P,s.N);if(dep>0.)")
    r("  oCol=vec4(fogOver(c,vP,d),1.);}\n#else\nvec2 mirAt","""  if(uFLo>.5&&uGw.w>0.){float J=textureLod(uWake,gl_FragCoord.xy/uRes,0.).a;c+=(mix(vec3(.015,.13,.85),vec3(.045,.62,.95),smoothstep(.05,.62,J))*J+vec3(.42,.50,.42)*max(J-1.05,0.)*.8)*uGw.w*uFLm.w;}
  /* (one broken dot here would darken the whole truck: its light is the mean of all of them) */if(uFLo>.5&&any(equal(floatBitsToUint(c)&uvec3(0x7f800000u),uvec3(0x7f800000u))))c=vec3(0.);
  oCol=vec4(fogOver(c,vP,d),1.);}
#else
vec2 mirAt""")
    # the water's mirror, in the set's own painter (sheet_lap.glsl). A game's picture looks nine times where the waves throw the line, and asks in twelve places what is near: here every sub picture throws anew
    # (flDice), so two looks and four places are enough. How far away and what colour from one and the same dot, or a line of the sky's colour runs round what is mirrored; and where the water is rough
    # the light of eight dots round it with it, about a third as far away as the waves throw the line from one sub picture to the next: a glint one dot wide that they meet now and then, or a gap the sky
    # shows through, would be a heap of white specks. cv: how many of them show something and not the sky
    r("vec2 mirAt(vec3 P,vec3 R,float D){vec4 q=uVP*vec4(P+vec3(R.x,-R.y,R.z)*D,1.);return (q.xy/max(q.w,.01)*.5+.5)*uMr.xy+uMr.zw;}","vec2 mirAt(vec3 P,vec3 R,float D){vec4 q=uVP*vec4(P+vec3(R.x,-R.y,R.z)*D,1.);return (q.xy/max(q.w,.01)*.5+.5)*uMr.xy+uMr.zw;}\nfloat mirA(vec2 u){ivec2 z=textureSize(uMir,0);return texelFetch(uMir,clamp(ivec2(u*vec2(z)),ivec2(0),z-1),0).a;}")
    r("float A0=textureLod(uMir,mc,0.).a,A2=0.;","float A0=mirA(mc),A2=0.;")
    r("float a=textureLod(uMir,clamp(mc+vec2(cos(an),sin(an))*q*o,vec2(.001),vec2(.999)),0.).a;","float a=mirA(mc+vec2(cos(an),sin(an))*q*o);")
    r("float A1=textureLod(uMir,clamp(u,vec2(.001),vec2(.999)),0.).a;if(A1>1.4&&A1<4e4){D0=min(dist*","float A1=mirA(u);if(A1>1.4&&A1<4e4){D0=min(dist*")
    r("float ls=n>1?2.2/sqrt(float(n)):1.6,","bool fl=uFL.x>.5;vec4 h4=fl?flDice():vec4(0.);float ls=fl&&uFL.w<.5?.55:n>1?2.2/sqrt(float(n)):1.6,")
    r("vec3 r=R;if(n>1){float a=(float(i)+ig)/float(n),rr=sqrt(-2.*log(1.-a*.955)),an=6.2831853*fract(float(i)*.61803+j2);","vec3 r=R;if(n>1||fl&&sg>1e-5){float a=fl?fract(h4.x+float(i)*.7548777):(float(i)+ig)/float(n),rr=sqrt(-2.*log(1.-a*.955)),an=6.2831853*fract(fl?h4.y+float(i)*.5698403:float(i)*.61803+j2);")
    r("float o=max(a.x,a.y);if(o<.045){vec4 c=","float o=max(a.x,a.y);if(fl&&o<.045){ivec2 z=textureSize(uMir,0),q=ivec2(clamp(u,vec2(0.),vec2(.9999))*vec2(z));float w=sg*1.1*D0/((dist+D0)*px),cv=0.;int m=w<.6?1:9;w=min(w,5.);vec3 a3=vec3(0.),s3=a3;\n          for(int j=0;j<m;j++){float f=float(j)*2.3999632;vec4 k=texelFetch(uMir,clamp(q+ivec2(round(vec2(cos(f),sin(f))*w*1.3*sqrt(float(j)*.13))),ivec2(0),z-1),0);k.rgb=min(k.rgb,vec3(min(cap,60.)));if(k.a>1.4&&k.a<4e4){a3+=k.rgb;cv+=1.;}else s3+=k.rgb;}\n          float g3=cv+veil*(float(m)-cv);if(g3>0.){c3=(a3+s3*veil)/g3;c3=TAME(c3);}gt=g3/float(m)*(1.-smoothstep(0.,.045,o));if(i==0&&cv>.45*float(m))D=max(D0,.5);}\n        else if(o<.045){vec4 c=")
    # fewer looks and steps in each: the dice are thrown anew every time
    r("  #define RELIEF 20\n  #define SHADE_ 14\n  #define LOOKS 9\n  #define VEIL 12\n","  #define RELIEF 9\n  #define SHADE_ 5\n  #define LOOKS 2\n  #define VEIL 4\n")
    r("st=(a0-a1)/float(RELIEF),lo=a0,e0=-(top-zm);\n    for(int i=0;i<RELIEF;i++){float u=lo-st,","st=(a0-a1)/(float(RELIEF)-.999),lo=a0,e0=-(top-zm);\n    for(int i=0;i<RELIEF;i++){float u=lo-st*(i==0?ig+.001:1.),")
    # (the air in three steps: in all the sub pictures together seventy and more, evenly. Each stands for the whole stretch it was thrown into; reckoned from the place before, the last stretch would be missing)
    r("fogSteps: 56, fogLights: 20, fogDiv: 1,","fogSteps: 3, fogLights: 20, fogDiv: 2,")
    r("float dt=t-tPrev;tPrev=t;","float dt=uFL.x>.5?tMax*(2.*float(i)+1.)/float(N*N):t-tPrev;tPrev=t;")
    # the smaller sizes of the touched water's picture are asked for the glow round the blue ruts only, and that is so soft that one for all the sub pictures does. By day nobody asks
    r("const mip=()=>{gl.activeTexture(gl.TEXTURE0);gl.bindTexture(T2,wkT.t);gl.generateMipmap(T2);};","const mip=()=>{if(LIGHT.film&&(!(S.glow>0)||R.sub&&R.sub.i))return;gl.activeTexture(gl.TEXTURE0);gl.bindTexture(T2,wkT.t);gl.generateMipmap(T2);};")
    r("{if(fresh){gl.activeTexture(gl.TEXTURE0);gl.bindTexture(T2,wkT.t);gl.generateMipmap(T2);}return;}","{if(fresh&&!LIGHT.film){gl.activeTexture(gl.TEXTURE0);gl.bindTexture(T2,wkT.t);gl.generateMipmap(T2);}return;}")
    # the small squares of waves and the light they gather are made once for a picture: between two of its sub pictures they move by a millimetre
    r("    if(lap())lapWaves();else{","    if(lap()){if(!LIGHT.film||!(R.sub&&R.sub.i))lapWaves();}else{")
    r("draw();uPt[2]=o0;}};","""draw();uPt[2]=o0;},
  /* the ground from above with all its light, for the film set (src/light.js). wk: the blue in the mud, seen from there */
  floor(U,texs,wk){const e=U.uCam,t=GAME.car,ho=uPq[2]+RO[1],o0=uPt[2];uPt[2]=1e5;pick(null,[e[0]+RO[0],e[1]+RO[1]-ho,e[2]+RO[2]],[t.p[0],t.p[2]],1e5,34,6,40,ho);uniforms(S.PP,U,texs,34);R.G.tex(S.PP,{uWake:wk});gl.disable(gl.CULL_FACE);draw();uPt[2]=o0;}};""")
    # ---- the palms: only half the painted shade where the true one is known (that one is too coarse for the shade a frond's leaves throw on each other)
    r("s.F0=vec3(.04);s.ao=vD.x;","s.F0=vec3(.04);s.ao=mix(mix(.45,1.,vD.x),vD.x,flFar(vP));")
    r("uSunDir*(vA.z>.5&&vA.z<1.5?.16+dist*.004:.04)","uSunDir*(uFL.x>.5?.03+dist*.0012:vA.z>.5&&vA.z<1.5?.16+dist*.004:.04)")
    r("    sh*=mix(.35,1.,vD.x);\n","    sh*=mix(uFL.x>.5?mix(.42,.35,flFar(vP)):.35,1.,vD.x);\n")
    # ---- low cameras: the game lifts a lens to 70 cm over the water's level, also where the sand beside it is dry, and turns it to the truck. On the set it may go down to a hand's breadth
    r("  const y=wl+MLS.h0+.7;if(c.eye[1]<y)","  const y=wl+MLS.h0+(SLATE.open?.08:.7);if(c.eye[1]<y)")
    # ---- panes: a dot is either glass or what is behind it, by a fixed pattern that stays as a fine weave, and in the water's mirror, where the waves carry every sub picture to another dot, never
    # settles at all. On the set the whole pane takes its turn: in so many of the sub pictures it is there, in the others it is not
    r("uView:mul(U.uView,Y),uRes:[w,h]});","uView:mul(U.uView,Y),uRes:[w,h],uFL:LIGHT.mirrored(U.uFL)});")
    r("    if(ign(gl_FragCoord.xy,uFrame)>op*(1.-uSeeX))discard;em=0.;}","    if((uFL.x>.5&&uFL.w<.5?uFLi:ign(gl_FragCoord.xy,uFrame))>op*(1.-uSeeX))discard;em=0.;}")
    # a worker that begins in the middle of a shot draws twenty pictures for the eye alone: the light's small pictures need not be made anew for each of them
    r("if(j<n-draw)S.view();else warm(dt,dt);","if(j<n-draw)S.view();else{LIGHT.quick=true;try{warm(dt,dt);}finally{LIGHT.quick=false;}}")
