def apply(r,S):
    r("const GFXW={t:0,said:false};\nfunction gfxWatch(dt){","""const GFXW={t:0,said:false};
/* HOLLOW CREEK: it tunes itself. When the picture has had to go soft for a few seconds (the automatic resolution well down) or the frame
   rate falls short, the woods are drawn a little simpler, one step at a time, for this start only. HCSELF.k scales the undergrowth's reach */
const HCSELF={step:0,t:0,k:1,wait:6,fps:0,sc:0};
function hcTune(dt){if(GAME.state!=='drive'||!RESO||!RESO.enabled||HCphoto.open||GAME.hold||dt>.5)return;const f=APP.fps||0;if(f>3){HCSELF.fps=HCSELF.fps?HCSELF.fps+(f-HCSELF.fps)*Math.min(1,dt*.4):f;HCSELF.sc=RESO.scale/RESO.max;}
  if(HCSELF.wait>0){HCSELF.wait-=dt;return;}if(HCSELF.step>=3)return;const low=RESO.scale<RESO.max*.80,bad=low||RESO.scale<=RESO.min+.001&&f<RESO.target*.85;
  HCSELF.t=bad?HCSELF.t+dt:Math.max(0,HCSELF.t-dt*1.5);if(HCSELF.t<4)return;HCSELF.t=0;HCSELF.wait=5;HCSELF.step++;const q=GFX.q,n=HCSELF.step;
  q.treeHero=n>1?0:(q.treeHero||0)*.6;q.treeFull*=.72;q.treeNear*=.74;q.propD*=n>1?.82:1;BUDGET.treeNear=q.treeNear;BUDGET.treeD*=n>1?.8:.92;BUDGET.shadowD*=.72;HCSELF.k*=.82;}
function gfxWatch(dt){hcTune(dt);""")
    r("const R=mobile?31:low?27:med?33:GFX.level==='ultra'?66:56;","const R=(mobile?31:low?27:med?33:GFX.level==='ultra'?66:56)*HCSELF.k;")
    r("say(i>0?'Slow: try Graphics '+GFX_LEVELS[i-1][1]+' in Settings':'Slow: try the LED dots display in Settings',4);","say(i>0?'Slow: try Graphics '+GFX_LEVELS[i-1][1]+' in Settings':'Running slow: closing other apps helps',4);")
    r("the picture is the same, the motion less smooth.`;}","the picture is the same, the motion less smooth.${HCSELF.fps?` Last drive: ${Math.round(HCSELF.fps)} frames a second, sharpness ${Math.round(HCSELF.sc*100)}%, detail step ${HCSELF.step} of 3 (0 is the fullest).`:''}`;}")
