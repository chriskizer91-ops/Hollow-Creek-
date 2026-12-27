"""Step 8, part 1. The palms: where they stand (src/palms_place.js, inside the world's builder) and how they are drawn (src/palms.js): one solid palm in four sizes
that melt into each other, with a small program of its own for the picture, the shadow maps and the reflections."""
import os
HERE=os.path.dirname(os.path.abspath(__file__))
src=lambda n:open(HERE+'/src/'+n,encoding='utf8').read().rstrip('\n')
def apply(r,S):
    # where they stand: the world's builder asks mlTrees, and hands the whole list out as spPalms
    r("function mlTrees(x0,z0,x1,z1,add){}",src('palms_place.js'))
    r(",mlTrees,mlBog:",",mlTrees,spPalms,mlBog:")
    # what the truck runs into: a little wider than the trunk is drawn. The truck feels with single points, 0.8 m apart along its nose, and a thinner trunk slips in between two of them
    r("cols.push({t:'c',x,z,r:.32*sc,top:y+8*sc});}","cols.push({t:'c',x,z,r:Math.max(.42,.46*sc),top:y+8*sc});}")
    # a palm that stands on the seam between two tiles of the world is solid in both
    r("if(ML){mlTrees(x0,z0,x1,z1,addTree);","if(ML){mlTrees(x0-1,z0-1,x1+1,z1+1,addTree);")
    # the renderer's lighting and the haze, for a program of their own
    r("return RUT_SRC={","return RUT_SRC={LITFN:G.FRAME+NOISE_T+G.PACK+G.LIGHTING+G.SHADE+SKYFN,")
    # the palms themselves, before the hooks that draw them
    r("const LAND={c:null,dt:1/60,tris:0,skip0:false,",src('palms.js')+"\nconst LAND={c:null,dt:1/60,tris:0,skip0:false,")
    r("P_DEPTH=G.program('landDepth',S.DEPTH_VS,S.DEPTH_FS);}","P_DEPTH=G.program('landDepth',S.DEPTH_VS,S.DEPTH_FS);PALMS.programs(h);}")
    # the shadow maps
    r("    worldShadow(u,F,e,hl?(budgetOn()?45:90):budgetOn()?Math.min(BUDGET.shadowD,k===0?80:k===1?140:999):320,hl?'hl':'c'+k,!hl&&k>=1,VP);G.use(Pd);},",
      "    const far=hl?(budgetOn()?45:90):budgetOn()?Math.min(BUDGET.shadowD,k===0?80:k===1?140:999):320;worldShadow(u,F,e,far,hl?'hl':'c'+k,!hl&&k>=1,VP);PALMS.shade(R,VP,F,e,hl?-1:k,far);G.use(Pd);},")
    # the picture (before the ground: what a palm hides is then never shaded) and the reflections
    r("  opaque(R,U,texs){const G=R.G,P=G.use(P_LAND);gl.disable(gl.CULL_FACE);G.set(P,U);G.tex(P,texs);landUniforms(P);CUR=litOf(P);\n    const c=this.c;if(!c)return;\n    let tris=drawWorld(",
      "  opaque(R,U,texs){const pt=this.c?PALMS.scene(R,U,texs,this.c.eye):0;const G=R.G,P=G.use(P_LAND);gl.disable(gl.CULL_FACE);G.set(P,U);G.tex(P,texs);landUniforms(P);CUR=litOf(P);\n    const c=this.c;if(!c)return;\n    let tris=drawWorld(")
    r("    if(!DEVW.off.fx)tris+=fxDraw();\n    this.tris=tris;},","    if(!DEVW.off.fx)tris+=fxDraw();\n    if(RANCH.stat)RANCH.stat.trees=pt;this.tris=tris+pt;},")
    r("drawWorld({eye:[e[0]+RO[0],e[1]+RO[1],e[2]+RO[2]],VPw:toWorld(U2.uVP)},GFX.q.probeFar,true);}",
      "drawWorld({eye:[e[0]+RO[0],e[1]+RO[1],e[2]+RO[2]],VPw:toWorld(U2.uVP)},GFX.q.probeFar,true);PALMS.probe(R,U2,texs,[e[0]+RO[0],e[1]+RO[1],e[2]+RO[2]],GFX.q.probeFar);}")
    # and in the water
    r("drawWorld({eye:c.eye,VPw:toWorld(U2.uVP)},GFX.level==='mobile'?160:320,true);},","drawWorld({eye:c.eye,VPw:toWorld(U2.uVP)},GFX.level==='mobile'?160:320,true);PALMS.mirror(R,U2,texs,c.eye);},")
