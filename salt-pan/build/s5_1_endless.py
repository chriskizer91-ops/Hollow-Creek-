"""Step 5, part 1. The flats have no end: the square of soil goes along with the truck (src/endless.js), the maps keep the island's own picture, and what still
measured from the middle of the world does not any more."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/src/'
def apply(r,S):
    js=open(SRC+'endless.js',encoding='utf8').read()
    r("/* ---------- each frame, after the physics ---------- */\nconst ML_LUG={};",js+"/* ---------- each frame, after the physics ---------- */\nconst ML_LUG={};")
    # its home, and its pictures rolled up
    r("MLS.z0=A.z+A.cv-MLS.WS/2;MLS.cB=new","MLS.z0=A.z+A.cv-MLS.WS/2;MLS.hx0=MLS.x0;MLS.hz0=MLS.z0;MLS.cB=new")
    r("s0=MLS.S0,s1=MLS.S1;MLS.S0=MLS.S1=null;","s0=MLS.S0,s1=MLS.S1;MLS.S0=MLS.S1=null;FLATS.keep(s0,s1);")
    r("MLS.s0=mk(ML_U0+2,gl.CLAMP_TO_EDGE)","MLS.s0=mk(ML_U0+2,gl.REPEAT)"); r("MLS.s1=mk(ML_U0+3,gl.CLAMP_TO_EDGE)","MLS.s1=mk(ML_U0+3,gl.REPEAT)")
    r("  mlPatchBuild();mlWaterBuild();\n  MLS.ready=true;","  MLS.ready=true;   /* (the fine patch and the strips of water are not made any more: src/sheet.js draws both) */\n")
    r("if(MLP.lvl!==GFX.level)mlPatchBuild();const c=GAME.car,A=WG.mlA,","const c=GAME.car,A=WG.mlA,")
    # it steps between two slices of driving, and is there before a truck is set down
    r("mlSettle(dt);mlFillTick();mlWindow();","mlSettle(dt);mlFillTick();if(t===GAME.car)FLATS.tick(t);mlWindow();")
    r("  WORLD.rush=APP.t+4;\n  GAME.frozen=false;","  WORLD.rush=APP.t+4;FLATS.go(x,z);\n  GAME.frozen=false;")
    # the fine ground made ahead: an answer for an old corner is thrown away
    r("w.postMessage({k:'b',key,bi:i,","w.postMessage({k:'b',e:FLATS.n,key,bi:i,"); r("postMessage({blk:q.key,h,wl,td}","postMessage({blk:q.key,e:q.e,h,wl,td}")
    r("if(m.blk!==undefined){MLS.bq&&","if(m.blk!==undefined){if(m.e!==FLATS.n)return;MLS.bq&&")
    # the maps are of the island, where it always was
    s=S()
    for a,b in (("function hcSurvey(){","function hcLabel("),("function mlMapFill(","const MLMV={open")):
        i=s.index(a); j=s.index(b,i); t=s[i:j]; n=t.replace('MLS.x0','MLS.hx0').replace('MLS.z0','MLS.hz0'); assert n!=t; r(t,n); s=S()
    r("u=(A.x+V.cu-MLS.x0-V.span*.5)/MLS.CM,v=(A.z+V.cv-MLS.z0-V.span*.5)/MLS.CM","u=(A.x+V.cu-MLS.hx0-V.span*.5)/MLS.CM,v=(A.z+V.cv-MLS.hz0-V.span*.5)/MLS.CM")
    # the little map out there: the chart under the island's map; past the chart, open water
    r("  if(hcD.map){\n    c.drawImage(hcD.map,","""  if(hcD.map){
    c.fillStyle='#3f8f97';c.fillRect(-80,-80,160,160);
    if(Math.max(Math.abs(p[0]),Math.abs(p[2]))>MLS.WS/2-span*.75&&RCMAP.img){const K=RCMAP;if(!K.cv){const d=K.cv=document.createElement('canvas');d.width=d.height=K.G;d.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(K.img.buffer),K.G,K.G),0,0);}
      c.drawImage(K.cv,(p[0]-span/2-K.x0)/K.m,(p[2]-span/2-K.z0)/K.m,span/K.m,span/K.m,-79,-79,158,158);}
    c.drawImage(hcD.map,""")
    # what stopped at the edge of the old square
    r("if(WG.mlE(u,v)>A.old-30)return false;WG.mlZone(u,v,MLVZ);","WG.mlZone(u,v,MLVZ);"); r("if(WG.mlE(u,v)>A.old-30)return false;WG.mlZone(u,v,MLR_Z);","WG.mlZone(u,v,MLR_Z);"); r("if(WG.mlE(u,v)>A.old-30)continue;WG.mlZone(u,v,Z);","WG.mlZone(u,v,Z);")
    r("const k=(i+30000)*60000+(j+30000);","const k=(i+4e6)*8e6+(j+4e6);")
    # the old ground in tiles is not drawn any more: only the nine round the truck are still made (whatever asks for the ground's height away from the wheels reads them), and none of the far land
    r("mn:[x0,1e9,z0],mx:[x0+CHK,-1e9,z0+CHK],ymax:-1e9};}","mn:[x0,-6,z0],mx:[x0+CHK,26,z0+CHK],ymax:-1e9};}")
    r("if(!c.g[lod]&&!c.req[GKEY[lod]])todo.push(","if((under||!SHEET.on)&&!c.g[lod]&&!c.req[GKEY[lod]])todo.push(")
    r("  if(W.farR>0){const F=W.farR;\n","  if(W.farR>0&&!SHEET.on){const F=W.farR;\n")
    r("    if(!g){if(d<W.near*.6)holes++;continue;}\n","    if(!g&&!SHEET.on){if(d<W.near*.6)holes++;continue;}\n")
    # (and the view reaches as far as the sheet does)
    r("far=Math.max(1500,WORLD.farR+600,RANGE.list.length?48000:0)","far=Math.max(16000,RANGE.list.length?48000:0)")
    # out there: a hand of water over firm salt or sand is ground to stand on, and the winch takes a ground anchor anywhere there is no tree
    r("return !(MLR_Z.wl>MLR_Z.h-.02)&&MLR_Z.wood<.25&&MLR_Z.moist<.72&&","const sea=MLR_Z.wl>MLR_Z.h-.02;return (sea?MLR_Z.wl-MLR_Z.h<.17&&MLR_Z.crust+MLR_Z.sand>.8:MLR_Z.moist<.72||MLR_Z.crust>.8)&&MLR_Z.wood<.25&&")
    r("return !(MLVZ.wl>MLVZ.h-.02)&&MLVZ.wood<.25&&","return (!(MLVZ.wl>MLVZ.h-.02)||MLVZ.wl-MLVZ.h<.17&&MLVZ.crust+MLVZ.sand>.8)&&MLVZ.wood<.25&&")
    r("if(Z.wl>Z.h-.02||Z.h<wl+.12)continue;","if(Z.wl-Z.h>(t.mlDrowned?.3:.6))continue;")
    r("WINCH LINE TO A GROUND ANCHOR ON THE BANK, ","WINCH LINE TO A GROUND ANCHOR, ")
    r("mlrTree(t)||(t.mlDrowned?mlrShore(t):null);if(!T)return false;","mlrTree(t)||mlrShore(t);if(!T)return false;")
    r("(mlrTree(t)||t.mlDrowned&&mlrShore(t))","(mlrTree(t)||mlrShore(t))")
    r("sc=c+r/50;if(sc>bs)","sc=c+r/50-Math.max(0,Z.wl-Z.h);if(sc>bs)")
    # the speed test's card says which step it is, not the old game's number
    r("O={ver:'11',ms:{}","O={ver:'· '+ML_BUILD.split(' · ')[1],ms:{}")
    r("const ML_BUILD='Salt Pan · step 3';","const ML_BUILD='Salt Pan · step 5';")
