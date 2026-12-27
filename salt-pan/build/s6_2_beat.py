"""Step 6, part 2. An even beat on the phone: a 60 Hz touch screen starts at 30 pictures a second, sharp, and goes up only if the chip has room, instead of wobbling between the two for
half a minute first. And the speed test says more: the mirror, the blue, and how much of the slowest pictures was the processor's."""
def apply(r,S):
    r("dt>.5||APP.fpsMode&&APP.fpsMode!=='auto'||HCS.area>2)return;B.lock-=dt;","dt>.5||APP.fpsMode&&APP.fpsMode!=='auto')return;if(!B.met&&(B.w=(B.w||0)+dt)>1){B.met=true;if(touchy&&RESO.hz<85&&RESO.hz>=50){B.x=1;B.at=APP.t;}}if(HCS.area>2)return;B.lock-=dt;")
    # the processor's share of each picture of the test drive
    r("  perfEnd(dt);APP.fps=lerp(","  perfEnd(dt);if(HCST.fr)(HCST.pr||(HCST.pr=[])).push(performance.now()-JS0);APP.fps=lerp(")
    r("  if(HCST.fr&&LAST)HCST.fr.push(ts-LAST);let dt=","  if(HCST.fr&&LAST)HCST.fr.push(ts-LAST);const JS0=performance.now();let dt=")
    r("await wait(quick?1500:3000);HCST.fr=[];await wait(quick?1500:8000);","await wait(quick?1500:3000);HCST.fr=[];HCST.pr=[];await wait(quick?1500:8000);{const p=HCST.pr.slice().sort((a,b)=>b-a);O.pw=p[Math.floor(p.length*.02)]||0;HCST.pr=null;}")
    r("row('Slowest frames',f1(O.worst)+' ms')","row('Slowest frames',f1(O.worst)+' ms')+row('Of that the processor, at most',f1(O.pw||0)+' ms')")
    r("await cost('30% of the sharpness',","await cost('the mirror',()=>{SHEET.off.mirror=true;},()=>{SHEET.off.mirror=false;});await cost('30% of the sharpness',")
    r("const go=async(id,s)=>{const q=RC_STARTS.find(a=>a.id===id).at();","const go=async(id,s)=>{const q=(id==='blue'?hcAt(260,1790,1.571):RC_STARTS.find(a=>a.id===id).at)();")
    # the blue, in its mud, with tracks to paint, whatever the hour
    r("    /* the drive: the automatic resolution back on,","""    say2('The Blue Mud',.66);await go('blue',.5);TRAIL.force=1;GAME.hold=false;TEST_IN={steer:.35,thr:1,brk:0,hb:0};await wait(quick?800:3000);GAME.hold=true;flat();{const a=(await time(500)).ms;TRAIL.off.glow=true;const b=(await time(500)).ms;TRAIL.off.glow=false;O.ms['The Blue Mud']=a;O.blue=a-b;}TRAIL.force=0;
    /* the drive: the automatic resolution back on,""")
    r("f1(Math.max(0,g-b))+' ms')).join('')+","f1(Math.max(0,g-b))+' ms')).join('')+(O.blue===undefined?'':row('The blue, in its mud',f1(Math.max(0,O.blue))+' ms'))+")
    r("APP.cam=was.cam;TEST_IN=null;","TRAIL.force=0;TRAIL.off.glow=false;SHEET.off.mirror=false;HCST.fr=HCST.pr=null;APP.cam=was.cam;TEST_IN=null;")
    r("const ML_BUILD='Salt Pan · step 5';","const ML_BUILD='Salt Pan · step 6';")
