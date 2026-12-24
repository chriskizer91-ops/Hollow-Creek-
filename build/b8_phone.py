def apply(r,S):
    # the phone: the same trees with fewer limbs, full detail nearer in
    r("mobile:{detail:.6,far:420,near:540,farR:1800,lodD:[115,270],propD:340,treeNear:70,","mobile:{detail:.6,far:420,near:460,farR:1500,lodD:[115,270],propD:260,treeNear:70,treeFull:26,grass:290,")
    r("const BUDGET_DEF={scale:.75,shadowD:320,treeD:340,treeNear:70,","const BUDGET_DEF={scale:.68,shadowD:190,treeD:260,treeNear:70,")
    # the picture: rebuilt to four times the dots it had (it was made at 1.25 dots per point of screen and stretched)
    r("maxScale: 0.75, dpr: 1.25,","maxScale: 0.68, dpr: 1.75,")
    r("RESO=new SL3.DRS({min:.5,","RESO=new SL3.DRS({min:touchy?.4:.5,")
    r("Array.from({ length: 8 }, (_, i) => [HALTON","Array.from({ length: 32 }, (_, i) => [HALTON")
    r("JIT[this.frameN % 8]","JIT[this.frameN % (this.scale < .8 ? 32 : 8)]")
    # plants on the ground a little further out
    r("const R=mobile?23:","const R=mobile?31:"); r("const foot=mobile?.72:","const foot=mobile?.85:")
    # each shadow map only asks for the trees that can reach it
    r("hl?90:budgetOn()?BUDGET.shadowD:320,","hl?(budgetOn()?45:90):budgetOn()?Math.min(BUDGET.shadowD,k===0?80:k===1?140:999):320,")

    # no loading lines across a phone's screen
    r("&&!MLS.noSoilFS&&GAME.state==='drive'){MLS.soilWait=true;","&&!MLS.noSoilFS&&GAME.state==='drive'){if(GAME.touch||GFX.level==='mobile')return;MLS.soilWait=true;")
    r("if(!lay&&MLS.prep<2&&GAME.state==='drive'){lay=true;","if(!lay&&MLS.prep<2&&GAME.state==='drive'&&!GAME.touch){lay=true;")

    r("'THE GROUND\\'S DETAIL IS STILL BEING BUILT BY THE GRAPHICS DRIVER: PLAIN GROUND UNTIL IT\\'S READY (SLOW THE FIRST TIME ON A LAPTOP)',6)","'GROUND DETAIL LOADING',3)")
