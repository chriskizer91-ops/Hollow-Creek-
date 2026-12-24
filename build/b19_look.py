def apply(r,S):
    # =============== 1. STILL WATER IS A MIRROR: the clouds and the sun in it sharp, the truck and the land out to 200 m, on the phone too
    r("uniform float uHasPrev;uniform int uSteps;\nvoid main(){","""uniform float uHasPrev;uniform int uSteps;uniform sampler2D uCumulus;
/* the sky as the sky pass draws it (its base, the clouds, the sun), without the far ranges */
vec3 hcSky(vec3 d){
  float h=clamp(d.y,0.,1.),sd=clamp(dot(d,uSunDir),0.,1.),lunar=smoothstep(.6,.92,uNight),day=1.-lunar,amber=(1.-smoothstep(.16,.49,uSunDir.y))*day,cover=1.-smoothstep(.54,.98,uCloud),graze=exp(-4.1*h),dusk=(1.-smoothstep(.18,.48,uSunDir.y))*day;
  vec3 c=mix(uSkyZen,uSkyHor,graze),sun=mix(uSunCol,uSunCol*.022,lunar)*cover;
  c+=sun*(pow(sd,19.)*.082+pow(sd,4.)*.020+pow(sd,160.)*.095)+sun*vec3(1.,.56,.24)*amber*pow(sd,3.)*graze*.26+vec3(.28,.074,.038)*amber*exp(-59.*(h-.13)*(h-.13))*cover;
  vec3 air=c;
  if(d.y>.025){vec3 v=normalize(vec3(d.x,1.06*d.y,d.z));v.xz+=(vec2(sin(uTime*.0098),sin(uTime*.005+.2)-.2)*.39+uCam.xz/5700.)*(.93*h+.084);v=normalize(v);
    vec3 vol=textureLod(uCumulus,vec2(atan(v.z,v.x+.0000001)*.1591549431,asin(clamp(v.y,0.,1.))*.63661977),1.).rgb;
    float a=smoothstep(.046,.153,h)*smoothstep(.025,.34,uCloud)*mix(1.,.65,lunar),op=clamp(vol.r,0.,1.)*a,lit=min(mix(vol.g,vol.b,dusk),vol.r)*a;
    vec3 sh=mix(mix(vec3(.27,.345,.48),vec3(.165,.153,.239),dusk),vec3(.017,.025,.047),lunar),si=mix(mix(vec3(1.41,1.38,1.33),vec3(1.42,.54,.185),dusk),vec3(.064,.083,.141),lunar);
    c=c*(1.-op)+sh*op+si*lit*(1.+.36*sd)+uSunCol*(lit+.38*op)*pow(sd,48.)*mix(.22,.018,lunar);
    c+=uSunCol*(pow(sd,460.)*.23+pow(sd,2460.)*1.6)*(1.-.70*op)*day;}
  return mix(c,air,saturate(uFogDen*108.*exp(-h*5.)));}
void main(){""")
    r("  vec3 env=textureLod(uProbe,R,rough*uProbeLod).rgb;\n","""  vec3 env=textureLod(uProbe,R,rough*uProbeLod).rgb;
  bool flat_=N.y>.93&&rough<.32&&uNight<.92&&uCloud<.55&&uFogDen<.02;
  if(flat_&&R.y>.0)env=mix(env,hcSky(R),smoothstep(.0,.07,R.y)*(1.-smoothstep(.2,.32,rough)));
""")
    r("th=max(.25,t*.06);\n","th=flat_?max(.3,dt*1.15):max(.25,t*.06);\n")
    r("dt=max(.2,t*(uSteps>40?.105:.16));t+=dt;if(t>(uSteps>40?170.:80.))break;","dt=max(.2,t*(flat_?(uSteps>40?.13:.24):uSteps>40?.105:.16));t+=dt;if(t>(flat_?260.:uSteps>40?170.:80.))break;")
    r("      G.uni(Pr, \"uSteps\", Q.ssr | 0);","      G.uni(Pr, \"uSteps\", Q.ssr | 0);\n      if (this.seenRanges) G.tex(Pr, {uCumulus: this.seenRanges.uCumulus});")
    r("fogDiv: 4, ssr: 12, mb: 0,","fogDiv: 4, ssr: 26, mb: 0,")
    r("fogDiv: 4, ssr: 20, mb: 1,","fogDiv: 4, ssr: 30, mb: 1,")

    # =============== 2. THE SAND HAS SHAPE: low wind ridges, 19 m and 6 m apart, that the low sun picks out from far off; sand blowing over it
    r("vec3 hcRip(vec3 sd,vec2 wp,float ny,inout vec2 rg){","""float hcSand=0.;
vec2 hcRidge(vec2 p,out float cr){vec2 g=vec2(0.);cr=0.;
  {vec3 w=vnd(p*vec2(.013,.021)+3.1);float far=1.-smoothstep(.55,2.,gFP),ph=6.2832*(p.x/19.+1.9*w.x),sk=ph+.55*sin(ph),pt=smoothstep(.25,.75,vn(p*.0083+7.));vec2 dph=vec2(1.+1.9*19.*.013*w.y,1.9*19.*.021*w.z);
    g+=-cos(sk)*(1.+.55*cos(ph))*dph*.15*pt*far;cr+=-sin(sk)*pt*far;}
  {float far=1.-smoothstep(.2,.75,gFP);if(far>0.){vec3 w=vnd(p*vec2(.041,.06)+11.7);float ph=6.2832*(p.x/6.3+1.5*w.x),sk=ph+.5*sin(ph),pt=smoothstep(.3,.8,vn(p*.027+2.));vec2 dph=vec2(1.+1.5*6.3*.041*w.y,1.5*6.3*.06*w.z);
    g+=-cos(sk)*(1.+.5*cos(ph))*dph*.085*pt*far;cr-=.5*sin(sk)*pt*far;}}
  return g;}
vec3 hcRip(vec3 sd,vec2 wp,float ny,inout vec2 rg){""")
    r("  return sd*(1.+.10*(vn(wp*9.)-.5)","""  {float cr;vec2 q=hcRidge(wp,cr)*smoothstep(.72,.9,ny);rg+=q;sd*=1.+.055*cr;}
  return sd*(1.+.10*(vn(wp*9.)-.5)""")
    r("        gG=mix(gG,rg,dw);alb=mix(alb,sd,dw);","        hcSand=dw;gG=mix(gG,rg,dw);alb=mix(alb,sd,dw);")
    r("hcRg=rg*smoothstep(.25,.5,wsd)*(1.-smoothstep(.72,.98,moist)*.5);","hcRg=rg*smoothstep(.25,.5,wsd)*(1.-smoothstep(.72,.98,moist)*.5);hcSand=smoothstep(.3,.6,wsd)*(1.-smoothstep(.5,.75,moist));")
    # the blowing sand itself: thin veils that hug the ground and run down the wind
    r("  ssr=ssr>0.?lum(ew)*so:0.;\n","""  if(hcSand>.02&&waterK<=0.&&uRain<.3){vec2 b=vP.xz-uMLo.xy;float gu=smoothstep(.40,.72,vn(vec2(b.x*.011-uTime*.085,b.y*.017+uTime*.01))),y=b.y+1.3*vn(vec2(b.x*.09-uTime*.5,b.y*.14));
    float v=vn(vec2(b.x*.085-uTime*.95,y*.62))*.55+vn(vec2(b.x*.23-uTime*2.3,y*1.9+5.))*.45*(1.-smoothstep(.25,.9,gFP))+.22*smoothstep(.25,.9,gFP);
    v=smoothstep(.46,.86,v)*gu*hcSand*smoothstep(5.,16.,dist)*(1.-smoothstep(260.,620.,dist));
    vec3 lit=uSunCol*vec3(.80,.68,.49)*(.085+.42*pow(saturate(dot(-V,uSunDir)),6.))*(uNight>.6?.6:1.)+uAmbUp*.55;col=mix(col,lit*mix(1.,occ,.6),v*.40);}
  ssr=ssr>0.?lum(ew)*so:0.;
""")
    # =============== 3. GRASS: the wind runs over it in long bright waves, and it glows with the sun behind it
    r("void main(){\n  vec3 w,pw;vUV=aUV;","""float hcWave(vec2 p){float a=sin(p.x*.071+p.y*.029-uTime*1.25+1.7*sin(p.y*.021+p.x*.006)),b=sin(p.x*.033-p.y*.047-uTime*.85+1.3*sin(p.x*.017));return smoothstep(.35,1.45,a+.7*b);}
void main(){
  vec3 w,pw;vUV=aUV;""")
    r("vC=aCol.a>1.5?vec4(aCol.rgb,0.):vec4(iC.rgb*aCol.rgb,iC.a);vL=aPos*iB.xyz;pw=w;","""vC=aCol.a>1.5?vec4(aCol.rgb,0.):vec4(iC.rgb*aCol.rgb,iC.a);vL=aPos*iB.xyz;
    if(aMat>48.05&&aMat<48.15){float wv=hcWave(iA.xz-uMLo.xy),tp=sat01(q.y*1.6);w.xz+=vec2(.15,-.05)*wv*tp*q.y*iB.w;vC.rgb*=mix(vec3(1.),mix(vec3(.90,.93,.97),vec3(1.32,1.27,1.13),wv),tp);}
    pw=w;""")
    r("float hcWave(vec2 p){float a=sin(","float sat01(float x){return clamp(x,0.,1.);}\nfloat hcWave(vec2 p){float a=sin(")
    # =============== 4. THE AIR: clearer, the colours deeper
    r("DYB.air={fog:.46,amb:.74,key:1.62};","DYB.air={fog:.27,amb:.77,key:1.66};")
    r("cloud:.3,stars:0,night:.3,key:.19,expoRange:[.04,6],bloom:.05,grade:[1.25,1],","cloud:.3,stars:0,night:.3,key:.178,expoRange:[.04,6],bloom:.055,grade:[1.30,1.20],")
    r("bloom:.045,grade:[1.1,1.07]","bloom:.045,grade:[1.18,1.14]")
    # =============== 5. THE LENS: the sun in the picture flares a real lens, and goes when something passes in front of it
    r("uniform float uGrain;uniform vec2 uOutRes;uniform float uCA;","uniform float uGrain;uniform vec2 uOutRes;uniform float uCA;uniform vec4 uSunS;")
    r("  c*=ex;\n  c=aces(c);","""  c*=ex;
  if(uSunS.z>0.){vec2 a=vec2(uOutRes.x/uOutRes.y,1.),s=uSunS.xy;float vis=smoothstep(1.2,6.,dot(textureLod(uBloom,clamp(s,.004,.996),0.).rgb,vec3(.33))*ex)*uSunS.z;
    if(vis>.002){vec2 d=(uv-s)*a;float r2=length(d);vec3 w=vec3(1.,.78,.52);
      c+=w*vis*(.16*exp(-r2*5.5)+.045*exp(-r2*1.6));
      c+=vec3(1.,.72,.50)*vis*.20*exp(-abs(d.y)*95.)*exp(-abs(d.x)*2.1);
      vec2 ax=(vec2(.5)-s)*a,p=(uv-.5)*a;
      c+=vec3(.95,.60,.28)*vis*.030*smoothstep(.062,.050,length(p-ax*.55));
      c+=vec3(.40,.72,.55)*vis*.022*smoothstep(.034,.026,length(p-ax*.92));
      c+=vec3(.45,.50,.95)*vis*.020*smoothstep(.105,.090,length(p-ax*1.5))*smoothstep(.055,.105,length(p-ax*1.5));}}
  c=aces(c);""")
    r("      fu.uLensRain = S.lensRain || 0;","""      fu.uLensRain = S.lensRain || 0;
      {const V=U.uVP,s=U.uSunDir,c=U.uCam,x=c[0]+s[0]*4e3,y=c[1]+s[1]*4e3,z=c[2]+s[2]*4e3,w=V[3]*x+V[7]*y+V[11]*z+V[15],q=fu.uSunS||(fu.uSunS=[0,0,0,0]);q[2]=0;
        if(w>0&&(E.night||0)<.6&&(E.cloud||0)<.6){q[0]=(V[0]*x+V[4]*y+V[8]*z+V[12])/w*.5+.5;q[1]=(V[1]*x+V[5]*y+V[9]*z+V[13])/w*.5+.5;const m=Math.max(Math.abs(q[0]-.5),Math.abs(q[1]-.5));q[2]=Math.max(0,Math.min(1,(.53-m)/.05));}}""")
    # =============== 6. DUNE GRASS: real blades, not planks
    r("r(.34,.78),r(.05,.085),r(.15,.6),","r(.34,.78),r(.011,.019),r(.25,.85),")
    r("blade(B,P,D,L,.011,.1,[.5,.4,.2,2]","blade(B,P,D,L,.006,.1,[.5,.4,.2,2]")
    r("r(.09,.15),.024,.5,[.62,.5,.27,2]","r(.09,.15),.013,.5,[.62,.5,.27,2]")
    # the streaks laid along the wind are for sand close by: from afar they only smeared the big dune
    r("float f1=1.-smoothstep(.022,.075,gFP);sd*=1.+.07*(vn(wp*vec2(.06,.43)+vec2(1.7,4.4))-.5);","float f1=1.-smoothstep(.022,.075,gFP);sd*=1.+.07*(vn(wp*vec2(.06,.43)+vec2(1.7,4.4))-.5)*(1.-smoothstep(.12,.5,gFP));")
    # the Mirror and the salt lakes: a few inches of still water, stiller and brighter than any other
    r("(1.-.62*max(mir,brine*.7));","(1.-.86*max(mir,brine*.7));")
    r("spec=mix(.08,.31,ed)*(1.-.45*mud);f0k=mix(.51,.95,ed)*(1.-.62*mud*(1.-smoothstep(.4,.9,soilW.z)));","spec=mix(.08,.31,ed)*(1.-.45*mud);f0k=mix(.51,.95,ed)*(1.-.62*mud*(1.-smoothstep(.4,.9,soilW.z)))*(1.+5.5*max(mir,brine*.8)+.9*lake);transK*=1.-.42*max(mir,brine*.8);")
    # clean sand: no rock showing through steep dune faces, none of the soil's crumbs on it, and no dark blotches
    r("{float rkK=smoothstep(.86,.73,Ng.y+.10*(vn(wp*.7)-.5));","{float rkK=smoothstep(.86,.73,Ng.y+.10*(vn(wp*.7)-.5))*(1.-smoothstep(.25,.5,wsd));")
    r("        alb*=.653+.43*vn(wp*.027+9.)+.24*vn(wp*.093+2.);","        alb*=mix(.653+.43*vn(wp*.027+9.)+.24*vn(wp*.093+2.),.93+.10*vn(wp*.011+9.),smoothstep(.3,.6,wsd)*(1.-cv));")
    r("float rA=(.34-.1*moist)*(1.-cv),","float rA=(.34-.1*moist)*(1.-cv)*(1.-.88*smoothstep(.3,.6,wsd)*(1.-smoothstep(.6,.85,moist))),")
    r("      float dw=vC.r<0.?smoothstep(.02,.6,-vC.r):0.;","      float dw=vC.r<0.?smoothstep(.0,.10,-vC.r):0.;")
    r("*dph*.15*str;sd*=1.+.06*hr*str;}","*dph*.125*str;sd*=1.+.05*hr*str;}")
    # off the soil's square there is no water under a tyre: its spray is sand again at once
    r("||WG.rcHard(w.cp[0],w.cp[2])){w.mlGrip=1;","||WG.rcHard(w.cp[0],w.cp[2])){w.mlWd=w.mlWdE=-1;w.mlGrip=1;")
    # the salt: raised, broken, crusty edges to its plates, grain, and light and dark plates; not drawn lines
    r("float rr=1.-smoothstep(.012,.040+q*.6,e);sc*=1.-.17*np*smoothstep(.30,.05,e)*(1.-rr);sc=mix(sc,vec3(.95),rr*.55*np);sc*=1.-.10*np*(vn(wp*3.3)-.3);","""float jg=vn(sp*9.)*.6+vn(sp*23.)*.4,rr=1.-smoothstep(.004+.022*jg,.016+.030*jg+q*.55,e),pl=vn(sp*.31+4.),cr=vn(sp*31.);
          sc*=mix(1.,.90+.16*pl,np);sc*=1.-.20*np*smoothstep(.16,.03,e)*(1.-rr)*(.5+jg);sc=mix(sc,vec3(.93,.93,.92),rr*(.30+.45*jg)*np);sc*=1.-.16*np*(vn(sp*5.3)-.4);
          float gr=1.-smoothstep(.012,.05,q*.5);sc*=1.-.22*gr*(cr-.45);
          if(gr>0.){vec3 a1=vnd(sp*7.),a2=vnd(sp*26.);gG+=(a1.yz*.10+a2.yz*.13)*gr;}""")
    r("filteredSun=1.-.48*smoothstep(.46,.775,scud)","filteredSun=1.-mix(.34,.48,smoothstep(.2,.4,uSunDir.y))*smoothstep(.46,.775,scud)")
