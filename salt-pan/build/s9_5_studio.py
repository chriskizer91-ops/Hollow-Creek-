"""Step 9, part 5. The graphics level Ultra is a studio: drive a take, film it again with any camera (src/crew.js), every picture drawn for as long as it needs, into a film file (src/reel.js).
The panel and the work are in src/slate.js; what brings a drive back exactly is in src/takes.js, the lens in src/optic.js (their own steps). The other levels keep the photo mode as it was."""
import os
HERE=os.path.dirname(os.path.abspath(__file__))
src=lambda n:open(HERE+'/src/'+n,encoding='utf8').read().rstrip('\n')
def apply(r,S):
    # (nothing of it goes in before its two other parts are there)
    if not all(os.path.exists(HERE+'/src/'+n) for n in ('takes.js','optic.js')):return
    r("const BOOT={};\ntry{rutInit();",src('reel.js')+'\n'+src('crew.js')+'\n'+src('slate.js')+"\nconst BOOT={};\ntry{rutInit();")
    # the photo mode's doors lead to the studio on Ultra
    r("function hcView(){\n","function hcView(){\n  if(SLATE.open)return SLATE.view();\n")
    r("function hcRefresh(dt){\n","function hcRefresh(dt){\n  if(SLATE.open){SLATE.frame(dt);return;}\n")
    r("function hcInspect(on){\n","function hcInspect(on){\n  if(on&&SLATE.wanted()){SLATE.show();return;}if(!on&&SLATE.open){SLATE.hide();return;}\n")
    r("  if(e.metaKey||e.altKey||e.ctrlKey)return;\n  if(F.open){","  if(e.metaKey||e.altKey||e.ctrlKey)return;\n  if(SLATE.key(e)){e.stopImmediatePropagation();return;}\n  if(F.open){")
    r("$('stat').textContent=fmt(APP.tris/1000)+","SLATE.rec();$('stat').textContent=fmt(APP.tris/1000)+")
    # a film has its own size, whatever the window's
    r("VH=Math.max(2,Math.round(innerHeight*DPR));cv.width=VW;","VH=Math.max(2,Math.round(innerHeight*DPR));if(PIC.out)[VW,VH]=PIC.out;cv.width=VW;")
    r("#gl{position:fixed;inset:0;width:100%;height:100%;display:block;touch-action:none}","#gl{position:fixed;inset:0;width:100%;height:100%;display:block;touch-action:none}\n#gl.film{object-fit:contain;background:#000}")
    # in the menu
    r("['ultra','Ultra','For a fast desktop: 3072 shadow maps, 28 fog steps, the render scale up to 1.25, the land drawn furthest.']",
      "['ultra','Ultra','The studio, for a strong graphics card. Drive a take with the red button (F9), then film it again with any camera and save it as a film file or a big photo. It drives slower than High.']")
    # (a film takes its time over a picture: that is no graphics card giving up)
    r("if(up&&!touchy&&!navigator.webdriver&&","if(up&&!PIC.out&&!touchy&&!navigator.webdriver&&")
