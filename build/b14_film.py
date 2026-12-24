def apply(r,S):
    # ---- slow motion: by itself while you fly, or held on with SLOW in the film cameras (U on a keyboard)
    r("  const dt=Math.min(.05,LAST?(ts-LAST)/1000:1/60);LAST=ts;if(!HCphoto.open)APP.t+=dt;","  let dt=Math.min(.05,LAST?(ts-LAST)/1000:1/60);LAST=ts;if(!HCphoto.open){dt*=hcSlow(dt);APP.t+=dt;}")
    r("const CAMS=['Chase','Far',","""/* HOLLOW CREEK 3: SLOW MOTION. In the film cameras (and the jump camera) time drops to about a third while the SUV is properly in the
   air and for a moment after it lands; SLOW holds it there for as long as you like. Driving from Chase is never slowed */
const HCSLO={k:1,man:false,air:0,hold:0},HC_FILMC=new Set([3,8,9,10,12,13,14,15]);
function hcSlow(dt){const S=HCSLO,t=GAME.car;let to=1;const film=HC_FILMC.has(APP.cam)&&!APP.orbit;
  if(GAME.state==='drive'&&t&&!t.rt&&!TEST_IN){const up=!t.wheels.some(w=>w.contact);S.air=up?S.air+dt:0;const jc=typeof JUMP!=='undefined'&&JUMP.on;
    if((film||jc)&&S.air>.10&&t.speed>7)S.hold=.55;else if(S.hold>0)S.hold-=dt;
    if(S.hold>0)to=.36;if(film&&S.man)to=.28;}else S.hold=0;
  if(!film)S.man=false;S.k+=(to-S.k)*Math.min(1,dt*(to<S.k?16:5));if(Math.abs(S.k-1)<.01&&to===1)S.k=1;
  const b=document.body,on=film&&GAME.state==='drive';if(S.cls!==on){S.cls=on;b.classList.toggle('hcfilm',on);}
  const B=$('tSlow');if(B&&B._on!==S.man){B._on=S.man;B.classList.toggle('on',S.man);B.setAttribute('aria-pressed',String(S.man));}
  return S.k;}
addEventListener('keydown',e=>{if(e.code==='KeyU'&&!e.repeat&&GAME.state==='drive'&&HC_FILMC.has(APP.cam))HCSLO.man=!HCSLO.man;});
const CAMS=['Chase','Far',""")
    r('<button class="tb" data-k="reset" type="button">RESET</button>','<button class="tb" data-k="reset" type="button">RESET</button><button class="tb" id="tSlow" type="button" aria-label="Slow motion">SLOW</button>')
    r("#touch .tside #tNos{order:3}","#touch .tside #tNos{order:3}\n#tSlow{display:none}body.hcfilm #tSlow{display:block}#tSlow.on{background:#ffb14a!important;color:#1a1206!important}\nbody.hcfilm #hcInstruments,body.hcfilm #rcTask{opacity:0;transition:opacity .4s}body.hcfilm #touch .tb,body.hcfilm #touch .pedal,body.hcfilm #touch .stk{opacity:.42}body.hcfilm #tSlow,body.hcfilm #touch .tb[data-k=cam]{opacity:.9!important}")
    r("const hcPanel=$('hcInstruments')","{const b=$('tSlow');if(b)b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();HCSLO.man=!HCSLO.man;buzz(12);});}\nconst hcPanel=$('hcInstruments')")
    # golden hour is where it starts
    r("lights:true,tod:'day',steer:'slide'","lights:true,tod:'golden',steer:'slide'")
    # ---- shallow water at speed: the tyres skim it instead of ploughing it (only under about 9 inches, only from a jog up)
    r("const Af=1.9*imm+4*t.c.tyreW*wh,","const Af=1.9*imm+4*t.c.tyreW*wh*(1-.80*sst(3.5,12,Math.abs(vf))*sst(.30,.13,wh)),")
