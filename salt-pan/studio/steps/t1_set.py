"""The film set (Ultra): the camera crew (src/crew.js) and the set's own hand on the game (src/set.js). Read those two first."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/../src/'
src=lambda n:open(SRC+n,encoding='utf8').read().rstrip('\n')
def apply(r,S):
    r("const BOOT={};\ntry{rutInit();",src('crew.js')+'\n'+src('set.js')+"\nconst BOOT={};\ntry{rutInit();")
    # the picture is taken by the set's camera, and only when the set says so
    r("function hcView(){\n","function hcView(){\n  if(SET.on)return SET.view();\n")
    r("function hcRefresh(dt){\n","function hcRefresh(dt){\n  if(SET.on)return;\n")
    # the light on the truck from below is worked out in the steps of the drive (src/takes.js)
    r("TRAIL.under(t,Math.min(.1,LAND.dt||1/60))","TRAIL.under(t,TAKES.film?0:Math.min(.1,LAND.dt||1/60))")
    # a film has its own size, whatever the window's
    r("VH=Math.max(2,Math.round(innerHeight*DPR));cv.width=VW;","VH=Math.max(2,Math.round(innerHeight*DPR));if(PIC.out)[VW,VH]=PIC.out;cv.width=VW;")
    r("#gl{position:fixed;inset:0;width:100%;height:100%;display:block;touch-action:none}","#gl{position:fixed;inset:0;width:100%;height:100%;display:block;touch-action:none}\n#gl.film{object-fit:contain;background:#000}\nbody.film>*:not(#gl):not(#stage){visibility:hidden!important}")
    r("if(up&&!touchy&&!navigator.webdriver&&","if(up&&!PIC.out&&!touchy&&!navigator.webdriver&&")
