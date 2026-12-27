"""Step 4, part 1. The ground and the water become one sheet (src/sheet.js, src/sheet.glsl) that reaches the horizon, with the mirror picture of what stands on the water. The land's old
pieces, the fine patch under the truck, the water strips and the copy of the half-drawn picture are no longer drawn; the soil the wheels work in (MLS) stays as it is."""
import os,json
SRC=os.path.dirname(os.path.abspath(__file__))+'/src/'
def apply(r,S):
    js=open(SRC+'sheet.js',encoding='utf8').read(); gl=open(SRC+'sheet.glsl',encoding='utf8').read()
    assert '`' not in gl and '\\' not in gl and '${' not in gl
    js=js.replace("'@@SHEET_GLSL@@'",'`'+gl+'`')
    r("return RUT_SRC={SKY_FS,VS,FS,","return RUT_SRC={HEAD:G.FRAME+NOISE_T+G.PACK+G.LIGHTING+G.SHADE+SKYFN,SKY_FS,VS,FS,")
    r("/* the renderer once, at the boot: its world (none of its own",js+"\n/* the renderer once, at the boot: its world (none of its own")
    r("R.extra.push(CARHOOK,LAND,FXP,GLASSHOOK);\n  landPrograms();","R.extra.push(CARHOOK,LAND,SHEET,FXP,GLASSHOOK);\n  landPrograms();SHEET.init();")
    # a moment before the picture begins: the mirror, the ripples, the touched water
    r("      G.bind(this.mainFB);\n      gl.clearColor(0, 0, 0, 0);\n      gl.clearDepth(1);","      for (const h of this.extra) h.before && h.before(this, S);\n      G.bind(this.mainFB);\n      gl.clearColor(0, 0, 0, 0);\n      gl.clearDepth(1);")
    r("function landRebuild(){if(!P_LAND||!R)return;","function landRebuild(){if(!P_LAND||!R)return;if(SHEET.ready)SHEET.programs();")
    # the land's own pieces are not drawn any more
    r("  vis.sort(byVd);","  if(SHEET.on)for(const c of vis)c.vg=null;\n  vis.sort(byVd);")
    r("const c=vis[i],g=c.vg;atM(u,c.x0,0,c.z0);drawMesh(g.m);","const c=vis[i],g=c.vg;if(!g)continue;atM(u,c.x0,0,c.z0);drawMesh(g.m);")
    r("if(c.st&&c.st.roads&&c.vd<near-20)","if(!SHEET.on&&c.st&&c.st.roads&&c.vd<near-20)")
    r("  if(!probe)tris+=mlPatchDraw(u);","  if(!probe&&!SHEET.on)tris+=mlPatchDraw(u);")
    r("tris+=hcWaterDraw(u);}","if(!SHEET.on)tris+=hcWaterDraw(u);}")
    r("  if(W.farR>0&&!probe&&!DEVW.off.far&&","  if(!SHEET.on&&W.farR>0&&!probe&&!DEVW.off.far&&")
    r("  if(!probe&&!DEVW.off.far&&(!maxD||SKY.night)&&","  if(!SHEET.on&&!probe&&!DEVW.off.far&&(!maxD||SKY.night)&&")
    # what stands on the land, for the mirror picture
    r("  probe(R,U2,texs){if(!this.c)return;const G=R.G,P=G.use(P_LANDP);","""  mirror(R,U2,texs,q){if(!this.c)return;const G=R.G,P=G.use(P_LAND),c=this.c;gl.disable(gl.CULL_FACE);G.set(P,U2);G.tex(P,texs);landUniforms(P);CUR=litOf(P);drawWorld({eye:c.eye,VPw:toWorld(U2.uVP)},GFX.level==='mobile'?160:320,true);},
  probe(R,U2,texs){if(!this.c)return;const G=R.G,P=G.use(P_LANDP);""")
    r("if(depth)return lo.sh||S;","if(depth)return lo.sh||S;if(SHEET.mirroring)return lo.far||lo;")
