"""Step 10, part 2. The truck on a laptop (Medium, High, Ultra): see-through windows with somebody at the wheel, letters on the tyres, the film's mud and drops of
water, a sharper world in the paint, light that comes back from the ground, the glare of the lamps. The work is in src/truck.js and src/truck.glsl, all of it under
LAP; here it is only tied in. Mobile and Low get none of it: their programs read the same as before once the lines for LAP are left out, and no new call is made in a frame."""
def apply(r,S):
    # ---- smooth edges: which way each picture was moved
    r("po.taaU.uJit = this.jit;","po.taaU.uJit = TRUCKS.jit(this.jit);")
    # ---- the shader. In the water's picture the windows are plainly dark, no dots
    r("#ifdef MLPHONE\n    if(uHC>.5&&uSeeX<.01){op=1.;alb*=.35;}","#if defined(MLPHONE)||defined(LAP)\n    if(uHC>.5&&uSeeX<.01){op=1.;alb*=.35;}")
    r("    float stain=sat(max(build,splash)+mist)*(.81+.12*gr.b);","""    float stain=sat(max(build,splash)+mist)*(.81+.12*gr.b);
#ifdef LAP
    /* (the film's mud in place of all that, truck.glsl: how thick it lies, the veil round it, how high it stands) */
    vec3 lNl=transpose(mat3(uM))*Ng;float lG=max(max(uCoatGl.x,uCoatGl.y),max(uCoatGl.z,uCoatGl.w)),lL=max(load,.50*lG);vec4 lM=tyre?lnMudTyre(lNl,lL):lnMud(vL,lNl,gFP,lL);
    /* (nor does any of it get into the cabin) */
    if(!tyre&&abs(vL.z)<.76&&vL.x>-2.12&&vL.y>.78&&vL.y<1.90&&vL.x<.93-1.5*max(vL.y-1.42,0.)){lM=vec4(0.);wet=0.;lG=0.;}if(lG>.004)bits=lM.x*(.45+.75*pmN(vL.xy*23.+vL.z*17.))*(tyre?.88:1.);stain=sat(max(lM.x,.92*lM.y));wet=sat(wet*(.72+.45*lM.x)-.30*smoothstep(.45,.8,lM.w)*(1.-.5*lM.x));
#endif""")
    r("    float variegation=.54+.52*sp.b+.42*gr.b-.19*bits;","    float variegation=.54+.52*sp.b+.42*gr.b-.19*bits;\n#ifdef LAP\n    variegation=.72+.55*lM.w;\n#endif")
    r("    vec3 ra=cross(dPy,N),rb=cross(N,dPx);float det=dot(dPx,ra);","""#ifdef LAP
    /* (wet rubber is satin, not chrome) */
    if(tyre){clear*=mix(.42,.80-.40*uLf.z,smoothstep(.5,.75,abs(lNl.z)))*(m==12||m==72?.4:1.);clearR=max(clearR,.18+.16*stain);}
    else if(m==13||m==95||m==94||m==100||m==26||m==27||m==14){clear*=.18;clearR=max(clearR,.55);}
    if(lnDk>.5)clear*=.06;
    /* the mud stands up from the paint; the drops bend the varnish over it, each one a small lens */
    relief=0.;{vec3 qa=cross(dPy,Ng),qb=cross(Ng,dPx);float qd=dot(dPx,qa),qk=sign(qd)/max(abs(qd),1e-9),hd=tyre||stain>.9?0.:lnDrops(vL,lNl,gFP,wet>0.?max(coat.y,.92*rain):0.)*(1.-stain);
      vec3 g=(dFdx(lM.z)*qa+dFdy(lM.z)*qb)*qk,gd=(dFdx(hd)*qa+dFdy(hd)*qb)*qk;float fa=1.-smoothstep(.006,.03,gFP);N=normalize(N-g*inversesqrt(1.+.45*dot(g,g))*fa);alb*=1.-clamp(g.y*.4,-.6,.35)*stain*fa;if(lG>.004&&stain>.02){float gl1=tyre?uCoatGl.x*.8*smoothstep(.70,1.,length(vL.xy)/uMudOff+breakup*.2):mix(mix(uCoatGl.z,uCoatGl.w,side),mix(uCoatGl.x,uCoatGl.y,side),front)*smoothstep(.05,.9,arch*.62+trail*.38+hatch*.25+breakup*.5-.45*max(y-.35,0.));emc+=lnGlow(tyre?vec3(vL.xy*.8,vL.z):vL,lM.x,g.y*.6,gl1,gFP)*(glass?.2:1.);}if(hd>0.){Ng=normalize(Ng-gd*.9*inversesqrt(1.+.8*dot(gd,gd)));alb*=1.+clamp(gd.y*.5,-.4,.7)*fa;}}
#endif
    vec3 ra=cross(dPy,N),rb=cross(N,dPx);float det=dot(dPx,ra);""")
    r("vec3 cR=reflect(-V,Ng),cc=lnEnv(cR,vP,s.clearR)*mix(","#ifdef LAP\n    s.clearR=max(s.clearR,lnW);\n#endif\n    vec3 cR=reflect(-V,Ng),cc=lnEnv(cR,vP,s.clearR)*mix(")
    r("cc*=mix(1.,(2.0+3.2*exp(-e*e/(e>0.?.020:.0022)))*mix(1.,.50,smoothstep(.0,-.10,cR.y)),uFin.x*(1.-.8*sat(s.clearR*6.)));}","\n#ifdef LAP\n    /* (by day that line is broad and faint) */\n    cc*=mix(1.,(2.0+mix(3.2,1.1,uLf.z)*exp(-e*e/(e>0.?.020:mix(.0022,.030,uLf.z))))*mix(1.,mix(.50,.90,uLf.z),smoothstep(.0,-.10,cR.y)),uFin.x*(1.-.8*sat(s.clearR*6.)));}\n#else\n    cc*=mix(1.,(2.0+3.2*exp(-e*e/(e>0.?.020:.0022)))*mix(1.,.50,smoothstep(.0,-.10,cR.y)),uFin.x*(1.-.8*sat(s.clearR*6.)));}\n#endif\n")
    r("+trail*.38+hatch*.20+breakup*.6-.45*max(y-.35,0.));emc+=","+trail*.38+hatch*.20+breakup*.6-.45*max(y-.35,0.));\n#ifdef LAP\n     w=0.;   /* (lnGlow, further down) */\n#endif\n     emc+=")
    # ---- wet plastic is satin, a wet rim no plate; no place that is shut in mirrors anything
    r("    s.clear*=mix(.15,1.,smoothstep(.05,.5,ca));}","    s.clear*=mix(.15,1.,smoothstep(.05,.5,ca));\n#ifdef LAP\n    s.clear*=smoothstep(.10,.55,ca);s.F0*=mix(.25,1.,smoothstep(.05,.6,ca));\n#endif\n    }")
    # (on a phone the water mirrors a rough truck, made for shadows: some of its triangles have a corner on a lamp and one on steel, and the number of the material runs through
    #  every number between the two: they shone like embers all over the mirrored truck. Such a triangle gives no light)
    r("  vec3 col=emc*EMK;\n","#if defined(MLPHONE)&&defined(TRUCK)\n  if(uFin.z>.5&&fwidth(vMat)>.002){emc=vec3(0.);em=0.;}\n#endif\n  vec3 col=emc*EMK;\n#ifdef LAP\n  {float q=max(col.r,max(col.g,col.b));if(q>.02){float e=texelFetch(uExpo,ivec2(0),0).r*q;if(e>1.6)col*=(1.6+(e-1.6)/(1.+(e-1.6)*.22))/e;}}\n#endif\n")
    r("  vec3 sunlight=directAll(s,gl_FragCoord.xy,dist);\n","#ifdef LAP\n  vec3 sunlight=lnDirect(s,gl_FragCoord.xy,dist);\n#else\n  vec3 sunlight=directAll(s,gl_FragCoord.xy,dist);\n#endif\n")
    # ---- how sharp the small pictures of the world round the truck are: they are what its paint mirrors besides the sky
    r("probe: 192,","probe: 256,")
    r("hl: 1024, probe: 256,","hl: 1024, probe: 512,")
    r("hl: 1536, probe: 256,","hl: 1536, probe: 1024,")
    # ---- the models: their slopes, worked out beside the game; the finest wherever the truck fills a third of the picture on Ultra
    r("S.tris+=q.ni/3*(nm==='wheel'||nm==='brake'?4:1);","S.tris+=q.ni/3*(nm==='wheel'||nm==='brake'?4:1);TRUCKS.learn(S[nm],nm,q,vb,ib,S);")
    r("  HCLOW[k].S=S;hcLodMake(k,S)","  HCLOW[k].S=S;TRUCKS.learnt(S);hcLodMake(k,S)")
    r("{S[nm]=makeMesh(d);}","{S[nm]=makeMesh(d);TRUCKS.learnFine(S[nm],d,nm,I.key);}TRUCKS.learnt(S,1);")
    r("if(!S.low&&!(d>3.2&&","if(!S.low&&TRUCKS.ready(S)&&!(d>3.2&&")
    r("if(depth)return lo.sh||S;","if(depth)return TRUCKS.cast(lo)||lo.sh||S;")
    r(".002*px<.75))return S;",".002*px<.75&&!TRUCKS.close(px)))return S;")
    # ---- the film's colours, on the road and in the garage
    r("  const u=CUR.u,b=t.build,D=carD(t);\n","  const u=CUR.u,b=TRUCKS.coat(t.build),D=carD(t);\n")
    r("  const u=CUR.u,b=BUILDS[i],D=truck(i).D;\n","  const u=CUR.u,b=TRUCKS.coat(BUILDS[i]),D=truck(i).D;\n")
    # ---- the windows are laid over the picture later (TRUCKS' glass), and through them one sees who drives
    r("setM('body',Mb);drawMesh(S.body);if(!depth&&S.bodyG){","const lapG=!depth&&TRUCKS.clear(t,S,Mb,pm);setM('body',Mb);drawMesh(S.body);if(lapG){const m=TRUCKS.man(t,Mb);if(m)drawMesh(m);}else if(!depth&&S.bodyG){")
    r("if(S.hood)drawMesh(S.hood);if(!depth&&S.hoodG)drawMesh(S.hoodG);if(S.liner)","if(S.hood)drawMesh(S.hood);if(!depth&&S.hoodG&&!lapG)drawMesh(S.hoodG);if(S.liner)")
    r("  QMAX0=R.Q.maxScale;budgetApply();","  TRUCKS.init();QMAX0=R.Q.maxScale;budgetApply();")
