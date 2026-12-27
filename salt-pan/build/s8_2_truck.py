"""Step 8, part 2. The truck's finish: a painting program of its own (src/truck.glsl, src/truck.js), without the ground's part and with the film's paint, lamps,
plastic and wet rubber; the mud on it in the pan's colours, a little blue where it is fresh from the blue mud. And the lighter model a little sooner on a laptop."""
import os
HERE=os.path.dirname(os.path.abspath(__file__))
src=lambda n:open(HERE+'/src/'+n,encoding='utf8').read().rstrip('\n')
def apply(r,S):
    # ---- the shader: what is only the ground's goes, what is only the truck's comes, both only where TRUCK is set
    r("void main(){\n  /* (a degenerate normal, as on a few",src('truck.glsl')+"\nvoid main(){\n  /* (a degenerate normal, as on a few")
    r("    alb=pc;vec3 fc=floor(vL*420.);float fl=h13(fc);alb*=.975+.05*fl;\n    N=normalize(N+(vec3(fl,h13(fc+17.1),h13(fc+31.7))-.5)*.35*sat(1.-gFP/.004)*uDetail);\n    spec=.5;shin=60.;metal=.4;clear=1.;clearR=.035;dirty=true;",
      "#ifdef TRUCK\n    lnPaint(pc,alb,N,V,metal);spec=.5;shin=20.;clear=1.;clearR=.010;dirty=true;\n#else\n    alb=pc;vec3 fc=floor(vL*420.);float fl=h13(fc);alb*=.975+.05*fl;\n    N=normalize(N+(vec3(fl,h13(fc+17.1),h13(fc+31.7))-.5)*.35*sat(1.-gFP/.004)*uDetail);\n    spec=.5;shin=60.;metal=.4;clear=1.;clearR=.035;dirty=true;\n#endif")
    r("  else if(m>=40){\n    vec2 wp=Pw.xz;ground=true;","#ifndef TRUCK\n  else if(m>=40){\n    vec2 wp=Pw.xz;ground=true;")
    r("#if defined(MLSOIL) && !defined(PROBE)\n  /* Local coordinates hold the spatter","#endif\n#ifdef TRUCK\n  if(uHC>.5){lnParts(m,V,uMudOff>.01,N,Ng,alb,emc,spec,shin,metal,clear,clearR);if(m==70||m==2||m==3||m==90||m==91)ssr=0.;}\n#endif\n#if defined(MLSOIL) && !defined(PROBE)\n  /* Local coordinates hold the spatter")
    r("    soil*=variegation*mix(1.,.33,wet)*(.30+.70*ao);\n","""#ifdef TRUCK
    /* the pan's own mud and its white sand, and where it is fresh from the blue mud, specks of it still glow */
    soil=mix(mix(vec3(.225,.178,.135),vec3(.242,.091,.035),max(0.,coat.z)),vec3(.083,.062,.044),max(0.,-coat.z));soil=mix(soil,vec3(.50,.45,.36),coat.w);
    {float gl0=tyre?uCoatGl.x:mix(mix(uCoatGl.z,uCoatGl.w,side),mix(uCoatGl.x,uCoatGl.y,side),front);
     if(gl0>.004){float q=smoothstep(.35,1.0,bits),w=tyre?q*q*.55*smoothstep(.62,1.0,length(vL.xy)/uMudOff+breakup*.25):.8*q*smoothstep(.10,1.0,arch*.62+trail*.38+hatch*.20+breakup*.6-.45*max(y-.35,0.));emc+=uCoatGc*gl0*w*(glass?.2:1.);}}
#endif
    soil*=variegation*mix(1.,.33,wet)*(.30+.70*ao);
""")
    r("    metal*=1.-stain;ssr*=1.-stain;\n","    metal*=1.-stain;ssr*=1.-stain;\n#ifdef TRUCK\n    if(tyre)alb*=1.-.38*wet*(1.-stain);else if(m!=120&&uCoatGl.x+uCoatGl.y+uCoatGl.z+uCoatGl.w<.004)emc*=1.-.8*stain;\n#endif\n")
    r("*(tyre?.49:1.);","*(tyre?TYRE_WET:1.);")
    r("#define EMK (5.*uGlowK)","#define EMK (5.*uGlowK)\n#ifdef TRUCK\n#define TYRE_WET .70\n#else\n#define TYRE_WET .49\n#endif")
    r("  if(uHC>.5){if(m==7||m==83)emc=vec3(1.,.035,.02)*","#ifndef TRUCK\n  if(uHC>.5){if(m==7||m==83)emc=vec3(1.,.035,.02)*")
    r("emc=vec3(1.,.42,.05)*(.012+uLamps*.35);}\n","emc=vec3(1.,.42,.05)*(.012+uLamps*.35);}\n#endif\n")
    r("s.F0=mix(vec3(.04*sat(spec*3.)*f0k),alb,metal);\n  /* specular anti-aliasing","s.F0=mix(vec3(.04*sat(spec*3.)*f0k),alb,metal);\n#ifdef TRUCK\n  s.F0=mix(s.F0*lnK,s.F0,metal);\n#endif\n  /* specular anti-aliasing")
    r("s.ao*=mix(.10,1.,ca);s.diff*=mix(.5,1.,sat(ca*1.6));","\n#ifdef TRUCK\n    s.ao*=mix(.20,1.,ca);s.diff*=mix(.7,1.,sat(ca*1.6));\n#else\n    s.ao*=mix(.10,1.,ca);s.diff*=mix(.5,1.,sat(ca*1.6));\n#endif\n    ")
    r("#if defined(MLSOIL)&&!defined(PROBE)\n  if(uMLo.w>.5&&mlUV.x>.01","#if defined(MLSOIL)&&!defined(PROBE)&&!defined(TRUCK)\n  if(uMLo.w>.5&&mlUV.x>.01")
    r("  if(uStudio<.5&&uNight<.98){\n    vec2 fld=","#ifndef TRUCK\n  if(uStudio<.5&&uNight<.98){\n    vec2 fld=")
    r("*(1.-uRain);\n  }\n  vec3 sunlight=","*(1.-uRain);\n  }\n#endif\n  vec3 sunlight=")
    r("*filteredSun+ambient(s)+transmitted*transK;","*filteredSun+AMB_(s)+transmitted*transK;")
    r("#define TYRE_WET .70\n","#define TYRE_WET .70\n#define AMB_ lnAmb\n")
    r("#define TYRE_WET .49\n","#define TYRE_WET .49\n#define AMB_ ambient\n")
    r("  if(ssr<=0.||s.rough>.45){refl=textureLod(uProbe,reflect(-V,s.N),s.rough*uProbeLod).rgb*ew*so;ssr=0.;}\n",
      "#ifdef TRUCK\n  refl=lnEnv(reflect(-V,dot(lnN0,lnN0)>0.?lnN0:s.N),vP,s.rough)*ew*so;ssr=0.;\n#else\n  if(ssr<=0.||s.rough>.45){refl=textureLod(uProbe,reflect(-V,s.N),s.rough*uProbeLod).rgb*ew*so;ssr=0.;}\n#endif\n")
    r("    vec3 cc=textureLod(uProbe,reflect(-V,Ng),s.clearR*uProbeLod*2.).rgb;\n",
      "#ifdef TRUCK\n    /* (the horizon draws a line of light along the doors) */\n    vec3 cR=reflect(-V,Ng),cc=lnEnv(cR,vP,s.clearR)*mix(.35,1.,sat(s.ao*1.3))*1.7;{float e=cR.y-.075;cc*=mix(1.,(2.0+3.2*exp(-e*e/(e>0.?.020:.0022)))*mix(1.,.50,smoothstep(.0,-.10,cR.y)),uFin.x*(1.-.8*sat(s.clearR*6.)));}\n#else\n    vec3 cc=textureLod(uProbe,reflect(-V,Ng),s.clearR*uProbeLod*2.).rgb;\n#endif\n")
    # ---- the program
    r("const CARHOOK={c:null,skip0:false,",src('truck.js')+"\nconst CARHOOK={c:null,skip0:false,")
    r("  opaque(R,U,texs){const c=this.c;if(!c||showActive())return;const G=R.G,P=G.use(P_LAND);gl.disable(gl.CULL_FACE);G.set(P,U);G.tex(P,texs);landUniforms(P);CUR=litOf(P);\n    let tris=drawWorldCar(",
      "  opaque(R,U,texs){const c=this.c;if(!c||showActive())return;const G=R.G,P=G.use(TRUCKS.prog());gl.disable(gl.CULL_FACE);G.set(P,U);G.tex(P,texs);landUniforms(P);CUR=litOf(P);TRUCKS.use(P,U);\n    let tris=drawWorldCar(")
    r("PALMS.programs(h);}","PALMS.programs(h);TRUCKS.programs(S,h);}")
    r("old=[P_LAND,P_LANDP,P_LANDML];P_LAND=P_LANDP=P_LANDML=null;","old=[P_LAND,P_LANDP,P_LANDML],oldT=TRUCKS.P;P_LAND=P_LANDP=P_LANDML=null;")
    r("P_LAND=old[0];P_LANDP=old[1];P_LANDML=old[2];","P_LAND=old[0];P_LANDP=old[1];P_LANDML=old[2];if(TRUCKS.P!==oldT){landDrop([TRUCKS.P]);TRUCKS.P=oldT;}")
    r("  landDrop(old);R.resetTAA=true;}","  landDrop(old);if(oldT&&oldT!==TRUCKS.P)landDrop([oldT]);R.resetTAA=true;}")
    # its mud
    r("  gl.uniform1f(u.uPatBody,mlIsStock(t)?.24:0);\n}","  gl.uniform1f(u.uPatBody,mlIsStock(t)?.24:0);TRUCKS.bind(t,u);\n}")
    r("gl.uniform4f(u.uPatTread,C.tread[i],C.wet[i],q[2],q[3]);","gl.uniform4f(u.uPatTread,C.tread[i],C.wet[i],q[2],q[3]);TRUCKS.bindTread(t,w,u);")
    # on a laptop the chase view draws the 218,000 triangles, not the 790,000: the finest model is for close by
    r("if(!S.low&&!(d>6&&.002*px<.3))return S;","if(!S.low&&!(d>3.2&&.002*px<.75))return S;")
    r("Salt Pan · step 7","Salt Pan · step 8")
