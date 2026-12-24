def apply(r,S):
    # lamps on the real truck: glass by day, lit only when they are on
    r("  /* ---------- light it ---------- */\n  Surf s;","  if(uHC>.5){if(m==7||m==83)emc=vec3(1.,.035,.02)*(.010+uLamps*.30+uBrake*.85);else if(m==10||m==82)emc=vec3(1.,.42,.05)*(.012+uLamps*.35);}\n  /* ---------- light it ---------- */\n  Surf s;")
    # windows: on the phone solid dark glass with a clean reflection, no see-through speckle
    r("if(uHC>.5&&uSeeX<.01)op=mix(op,1.,.62);","\n#ifdef MLPHONE\n    if(uHC>.5&&uSeeX<.01){op=1.;alb*=.35;}\n#else\n    if(uHC>.5&&uSeeX<.01)op=mix(op,1.,.74);\n#endif\n    ")
    # grass: the green of real grass in shade, not paint
    r("  return mix(st,gr,g)*(.62+.64*vn(wp*.065)+.11*pa);}","  {float gl=dot(gr,vec3(.3,.6,.1));gr=mix(vec3(gl)*vec3(1.10,1.02,.50),gr,.36)*.80;}\n  st*=vec3(.68,.79,.46);return mix(st,gr,g)*(.66+.50*vn(wp*.065)+.11*pa);}")
    # splashes: water, not paper
    r("smoothstep(.59,.92,grain);a*=.74;","smoothstep(.59,.92,grain);c*=.52;a*=.50+.32*band;")
    r("(glint+.2*lip);a*=.72;","(glint+.2*lip);c*=.6;a*=.55;")
    r("PUFF_BUF[o+4]=p.s*(p.kind==='water'?.58:","PUFF_BUF[o+4]=p.s*(p.kind==='water'?.34:")
    import os
    if os.environ.get('LEAN'): r("(GFX.level==='mobile'||GFX.level==='low');\nfunction landDefs()","(GFX.level==='low');\nfunction landDefs()")
    # dust: the colour of dry earth in the air, thinner
    r("      c*=vec3(.6,.625,.65)*(.78+.59*facing);","      c=mix(vec3(dot(c,vec3(.3,.6,.1))),c,.58)*vec3(.44,.44,.42)*(.78+.59*facing);a*=.80;")
