def apply(r,S):
    # ---- under the trees: less sky, greener light (how wooded the ground is, looked up round each spot, up to the crowns)
    r("  float occ=carOcc(vP);s.ao*=occ;\n","""  float occ=carOcc(vP);s.ao*=occ;float hcShade=0.;
#if defined(MLSOIL)&&!defined(PROBE)
  if(uMLo.w>.5&&mlUV.x>.01&&mlUV.y>.01&&mlUV.x<.99&&mlUV.y<.99){
    float d9=9.*uMLo.z,wd;
#ifdef MLPHONE
    wd=2.*(max(-textureLod(uMLs0,mlUV+vec2(d9,d9*.4),0.).a,0.)+max(-textureLod(uMLs0,mlUV-vec2(d9,d9*.4),0.).a,0.));
#else
    wd=max(-textureLod(uMLs0,mlUV+vec2(d9,d9*.4),0.).a,0.)+max(-textureLod(uMLs0,mlUV+vec2(-d9,-d9*.4),0.).a,0.)+max(-textureLod(uMLs0,mlUV+vec2(-d9*.4,d9),0.).a,0.)+max(-textureLod(uMLs0,mlUV+vec2(d9*.4,-d9),0.).a,0.);
#endif
    float hh=vP.y-uMLq.z-textureLod(uMLs0,mlUV,0.).r;
    hcShade=smoothstep(.5,2.6,wd)*(1.-smoothstep(4.,13.,hh))*(1.-smoothstep(90.,220.,dist)*.5);
    s.ao*=1.-.42*hcShade;s.diff*=mix(vec3(1.),vec3(.97,1.03,.86),hcShade);}
#endif
""")
    # ---- creek water: clear and tea-brown in the shallows, dark green-black where it is deep; far less milk and foam
    r("        vec3 deep=mix(vec3(.008,.052,.058),vec3(.018,.094,.10),.43*river+.36*pool);","        vec3 deep=mix(vec3(.007,.013,.009),vec3(.017,.027,.017),.43*river+.36*pool);")
    r("        deep=mix(deep,vec3(.165,.088,.034),mud);","        deep=mix(deep,vec3(.112,.066,.031),mud);")
    r("transmitted=under.rgb*mix(vec3(1.),mix(vec3(.48,.82,.84),vec3(.83,.59,.31),mud),1.-exp(-optic*2.6))*lens;","transmitted=under.rgb*mix(vec3(1.),mix(mix(vec3(.66,.70,.48),vec3(.50,.86,.84),lake),vec3(.80,.57,.31),mud),1.-exp(-optic*2.2))*lens;")
    r("        medium+=vec3(.014,.033,.03)*agitation*(1.-mud);","        medium+=vec3(.012,.015,.011)*agitation*(1.-mud);")
    r("+line*.31*smoothstep(.34,.75,ch+.17*streak)+riffle*river*smoothstep(.50,.84,streak)*.20;","+line*.13*smoothstep(.45,.85,ch+.17*streak)+riffle*river*smoothstep(.60,.90,streak)*.17;")
    r("        f0k=mix(.51,.95,ed);","        f0k=mix(.51,1.,ed);") if S().count("        f0k=mix(.51,.95,ed);")==1 else None
    # reflections reach further, in finer steps, on the laptop's levels
    r("for(int i=0;i<30;i++){if(i>=uSteps)break;","for(int i=0;i<56;i++){if(i>=uSteps)break;")
    r("    dt=max(.2,t*.16);t+=dt;if(t>80.)break;","    dt=max(.2,t*(uSteps>40?.105:.16));t+=dt;if(t>(uSteps>40?170.:80.))break;")
    r("fogLights: 14, fogDiv: 2, ssr: 30,","fogLights: 14, fogDiv: 2, ssr: 52,"); r("fogLights: 20, fogDiv: 2, ssr: 30,","fogLights: 20, fogDiv: 2, ssr: 56,")
    # ---- the light: a clear morning, the sun lower, softer colour, haze enough to show the sun through the trees
    r("  day:{name:'High noon',sun:V3.norm([-.52,.5,.4]),sunCol:[6.2,5.8,5.2],","  day:{name:'Morning',sun:V3.norm([-.60,.47,.42]),sunCol:[7.4,6.35,5.0],")
    r("ambUp:[.58,.64,.76],ambDn:[.3,.22,.14],","ambUp:[.50,.55,.60],ambDn:[.20,.19,.10],")
    r("cloud:.25,stars:0,night:0,key:.23,expoRange:[.02,3],bloom:.035,grade:[1.3,1]","cloud:.22,stars:0,night:0,key:.245,expoRange:[.02,3],bloom:.045,grade:[1.1,1.07]")
    r("DYB.air={fog:.3,amb:.65,key:1.8};","DYB.air={fog:.46,amb:.74,key:1.62};")
    # leaves: a warmer green
    r("      alb*=bough*2.05;","      alb*=bough*vec3(2.05,1.86,1.42);")

    # the grass: less neon where it is damp
    r("mix(vec3(.52,.775,.95),vec3(.88,1.07,.89),smoothstep(.24,.79,a));","mix(vec3(.60,.70,.80),vec3(.86,.90,.76),smoothstep(.24,.79,a));")

    # ---- one sand everywhere: pale gold; the salt's edge as white as the salt
    r("mlUV.y<1.?vec3(0.589,0.159,0.033):vec3(.80,.77,.70);","mlUV.y<1.?vec3(.80,.66,.45):vec3(.80,.66,.45);")
    r("const vec3 sd0=vec3(.80,.77,.70);","const vec3 sd0=vec3(.80,.66,.45);")
    r("vec3 gold=vec3(.9,.74,.52)*(","vec3 gold=vec3(1.0,.93,.82)*(")
    r("cD=mlG(vec3(0.589,0.159,0.033),T_SAND,wp)*vec3(.74,1.09,1.48);cD=mix(cD,cD*.5,smoothstep(.3,.8,moist));","cD=photoGrainG(vec3(.80,.66,.45)*(.9+.12*vn(wp*.012)+.05*vn(wp*.37)),T_SAND,wp.yx,.8);cD=mix(cD,cD*vec3(.60,.54,.47),smoothstep(.70,.95,moist));")
    r("a=mlGr(mix(vec3(.38,.33,.26),vec3(.45,.39,.3),n1),T_PLAYA,wp,1.);","a=mlGr(mix(mix(vec3(.38,.33,.26),vec3(.45,.39,.3),n1),vec3(.80,.785,.74),(1.-smoothstep(.12,.30,moist))*hcWh),T_PLAYA,wp,1.);")
    r("cCt=mix(vec3(.46,.4,.31),b*mix(.5,.65,n2),k);}","cCt=mix(mix(vec3(.46,.4,.31),vec3(.74,.72,.66),(1.-smoothstep(.12,.30,moist))*hcWh),b*mix(.5,.65,n2),k);b=b;}")
    # red gumbo is red
    r("b=mlGr(vec3(.19,.16,.125),T_MUD,wp,.4);cC=mix(a,b,k);","b=mlGr(vec3(.235,.098,.045)*(.8+.4*n1),T_MUD,wp,.4);cC=mix(a,b,k);")
    # ---- the water knows where the lakes are now
    r("vec2 p=vP.xz-uMLo.xy-vec2(768.);","vec2 p=vP.xz-uMLo.xy-vec2(819.2);")
    r("vec2 home=vP.xz-uMLo.xy-vec2(768.,1398.);","vec2 home=vP.xz-uMLo.xy-vec2(819.2,1449.2);")
    r("float lake=1.-smoothstep(1.05,1.24,length((p-vec2(1250.,1930.))/vec2(390.,235.)));","""vec2 lq=p-vec2(470.,-265.);lq=vec2(lq.x*.913-lq.y*.408,lq.x*.408+lq.y*.913);float lake=1.-smoothstep(1.1,1.35,length(lq/vec2(235.,135.)));
        float mir=1.-smoothstep(1.1,1.3,length((p-vec2(-470.,-330.))/vec2(200.,135.))),brine=smoothstep(-585.,-605.,p.y),oasis=1.-smoothstep(1.2,1.5,length((p-vec2(560.,330.))/vec2(50.,40.)));
        lake=max(lake,max(brine,max(oasis,mir*.75)));""")
    r("vec2 outDir=normalize((p-vec2(1250.,1930.))*vec2(.42,1.)+vec2(.0001));","vec2 outDir=normalize((p-vec2(470.,-265.))*vec2(.42,1.)+vec2(.0001));")
    r("        slope*=ed/(1.+fp*2.8);","        slope*=ed/(1.+fp*2.8)*(1.-.62*max(mir,brine*.7));")
    r("deep=mix(deep,vec3(.006,.071,.102),lake);","deep=mix(deep,mix(vec3(.005,.066,.098),vec3(.02,.17,.17),brine),lake);")

    r("        vec3 cT=vec3(0.);\n        if(cv>.004)","        vec3 cT=vec3(0.);\n        if(cv>.004)")
    r("float n1=vn(wp*.35),n2=vn(wp*17.);mlTf=","float hcWh=max(smoothstep(-420.,-540.,wp.y-819.2),smoothstep(690.,760.,abs(wp.x-819.2))*smoothstep(60.,-20.,wp.y-819.2));\n        float n1=vn(wp*.35),n2=vn(wp*17.);mlTf=")
    # one set of wind ripples for all the sand, on the phone too
    r("in vec3 vP;in vec3 vN;in vec4 vC;in float vMat;in vec3 vL;in vec4 vCur;in vec4 vPrev;in vec2 vUV;\nuniform float uHC;","""vec3 hcRip(vec3 sd,vec2 wp,float ny,inout vec2 rg){float f1=1.-smoothstep(.022,.075,gFP);sd*=1.+.07*(vn(wp*vec2(.06,.43)+vec2(1.7,4.4))-.5);
  if(f1>0.){vec3 w1=vnd(wp*vec2(.085,.11)+vec2(3.7,9.2)),w2=vnd(wp*vec2(.7,1.6)+vec2(41.,7.));float ph=36.*(wp.x+1.5*w1.x+.12*w2.x),sk=ph+.45*sin(ph),hr=-sin(sk);
    vec2 dph=vec2(1.+1.5*.085*w1.y+.12*.7*w2.y,1.5*.11*w1.z+.12*1.6*w2.z);float str=(.3+1.*vn(wp*.19+vec2(7.3,2.1)))*smoothstep(.80,.9,ny)*f1;rg=-cos(sk)*(1.+.45*cos(ph))*dph*.15*str;sd*=1.+.06*hr*str;}
  return sd*(1.+.10*(vn(wp*9.)-.5)+.10*(h12(floor(wp*70.))-.5)*(1.-smoothstep(.006,.02,gFP)));}
in vec3 vP;in vec3 vN;in vec4 vC;in float vMat;in vec3 vL;in vec4 vCur;in vec4 vPrev;in vec2 vUV;
uniform float uHC;""")
    r("sd=white?photoGrainG(sd,T_SAND,wp.yx,.8):photoG(sd,T_SAND,wp);","sd=hcRip(sd,wp,N.y,rg);")
    r("cD=photoGrainG(vec3(.80,.66,.45)*(.9+.12*vn(wp*.012)+.05*vn(wp*.37)),T_SAND,wp.yx,.8);","{vec2 rg=vec2(0.);cD=hcRip(vec3(.80,.66,.45)*(.9+.12*vn(wp*.012)+.05*vn(wp*.37)),wp,N.y,rg);hcRg=rg*smoothstep(.25,.5,wsd)*(1.-smoothstep(.72,.98,moist)*.5);}")
    r("        vec3 cL=vec3(0.),cC=vec3(0.),cCt=","        vec2 hcRg=vec2(0.);vec3 cL=vec3(0.),cC=vec3(0.),cCt=")
    r("        float gl=smoothstep(.75,1.,moist)*(1.-cv);spec=","        gG+=hcRg*(1.-cv);float gl=smoothstep(.75,1.,moist)*(1.-cv);spec=")
    r("float cover=mix(1.-.68*cv,1.,press),","float cover=mix(1.-.68*cv,1.,press)*(1.-.85*smoothstep(.2,.5,wsd)),")

    # sand over a firm base: wherever there is a good share of sand it is sand you see
    r("          cSo=cL*wlm+cC*wc+cS*ws+cP*wq+cD*wsd;}","          cL=mix(cL,cD,smoothstep(.22,.42,wsd));cSo=cL*wlm+cC*wc+cS*ws+cP*wq+cD*wsd;}")

    # each mud's water is its own: red over gumbo, black over peat
    r("        deep=mix(deep,vec3(.112,.066,.031),mud);","        deep=mix(deep,mix(mix(vec3(.128,.072,.034),vec3(.175,.056,.021),smoothstep(.4,.9,soilW.x)),vec3(.014,.010,.007),smoothstep(.4,.9,soilW.z)),mud);")

    # the open salt is white, and on the phone it has its cracked pans close by too
    r("        vec3 sc=mix(vec3(.42,.38,.32),vec3(.60,.585,.55),smoothstep(.32,.78,big*.85+mid*.3))*.93;","""        vec3 sc=mix(vec3(.60,.57,.52),vec3(.84,.83,.80),smoothstep(.22,.66,big*.85+mid*.3));

#ifndef PROBE
        {float np=1.-smoothstep(.06,.26,fwidth(wp.x)+fwidth(wp.y));if(np>0.){vec2 sp=mlUV*1638.4;float e=cellEdge(sp*.52+.24*vec2(vn(sp*.83+vec2(2.,9.)),vn(sp*.83+vec2(31.,4.)))),q=max(fwidth(wp.x)+fwidth(wp.y),.02);
          float rr=1.-smoothstep(.012,.040+q*.6,e);sc*=1.-.17*np*smoothstep(.30,.05,e)*(1.-rr);sc=mix(sc,vec3(.95),rr*.55*np);sc*=1.-.10*np*(vn(wp*3.3)-.3);}}
#endif
""")
    r("vec3 sc=mix(vec3(.42,.38,.32),vec3(.60,.585,.55),smoothstep(.32,.78,big*.85+mid*.3))*(.93+.1*fine*near(.6));","vec3 sc=mix(vec3(.60,.57,.52),vec3(.84,.83,.80),smoothstep(.22,.66,big*.85+mid*.3))*(.93+.1*fine*near(.6));")

    # nothing is written across the picture in the film cameras
    r("  for(let i=GAME.msgs.length-1;i>=0;i--){const m=GAME.msgs[i];m.a=APP.t-m.t0;if(m.a>m.k){GAME.msgs.splice(i,1);continue;}","  for(let i=GAME.msgs.length-1;i>=0;i--){const m=GAME.msgs[i];m.a=APP.t-m.t0;if(m.a>m.k){GAME.msgs.splice(i,1);continue;}if(HCSLO.cls)continue;")

    # the salt's big soft patches laid out from the land's own corner, so no straight seam where the detail starts afresh
    r("if(sw>.004){float big=fbmS(wp*.0035),mid=vn(wp*.045);","""if(sw>.004){
#ifdef PROBE
        float big=fbmS(wp*.0035),mid=vn(wp*.045);
#else
        float big=fbmS(mlUV*5.7+40.),mid=vn(mlUV*74.+90.);
#endif
""")

    # the field reads as grass between and beyond the tussocks, not as sand
    r("cv=smoothstep(pn-.14,pn+.14,cov*1.5-.15);","cv=smoothstep(pn-.14,pn+.14,cov*1.5-.15+.55*smoothstep(.22,.6,wg));")
    # muddy water: thick, its own colour, and a duller mirror than clear water
    r("float mud=clamp(.25*soilW.y+","float mud=clamp(.85*soilW.y+")
    r("spec=mix(.08,.31,ed);f0k=mix(.51,.95,ed);","spec=mix(.08,.31,ed)*(1.-.45*mud);f0k=mix(.51,.95,ed)*(1.-.62*mud*(1.-smoothstep(.4,.9,soilW.z)));")

    r("        mlSpec=mix(.4,.2,cv);","        mlSpec=mix(.4,.05,cv);shin=mix(shin,2.6,cv);hcDry=1.-smoothstep(.55,.80,moist)*(1.-.8*cv);")

    # dry ground does not mirror the sky at a low angle
    r("  else col+=refl;\n  if(waterK>0.){","  else col+=refl*(ground&&waterK<=0.&&ssr<=0.?.22+.78*mlSpec:1.);\n  if(waterK>0.){")

    r("float mlSpec=1.;","float mlSpec=1.,hcDry=0.;")
    r("s.spec=mlSpec;s.trans=trans;","s.spec=mlSpec*(ground?1.-.94*hcDry:1.);s.trans=trans;")

    # the stand-in ground of the first seconds is matt too
    r("gc=photoG2(gc,T_GRASS,T_GRASS2,wp);alb=mix(alb,gc,gw);}","gc=photoG2(gc,T_GRASS,T_GRASS2,wp);alb=mix(alb,gc*vec3(.80,.88,.70),gw);}hcDry=max(gw,dw*.6);mlSpec=.45;")
