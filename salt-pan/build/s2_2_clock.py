"""Step 2, part 2. One clock instead of three fixed lights (src/clock.js): sun, moon and stars cross the film's skies, the shadows with them. The title, the menu and photo mode
choose among its stops, and the small sun or moon in the corner of the screen goes on to the next. The hour is kept in the save."""
import json,os,base64,re
HERE=os.path.dirname(os.path.abspath(__file__)); ART=HERE+'/art/skies/'
def apply(r,S):
    L=json.load(open(ART+'light.json'))
    info={k:{a:([round(x,5) for x in b] if isinstance(b,list) else round(b,5) if isinstance(b,float) else b) for a,b in v.items()} for k,v in L.items() if k[0]!='_'}
    pic={f[:-5]:base64.b64encode(open(ART+f,'rb').read()).decode() for f in sorted(os.listdir(ART)) if f.endswith('.webp')}
    r("const SKY={};\n","const SKY={};\nconst SKYINFO="+json.dumps(info,separators=(',',':'))+";\nconst SKYPIC="+json.dumps(pic,separators=(',',':'))+";\n"+open(HERE+'/src/clock.js',encoding='utf8').read())
    # the three fixed lights go
    s=S(); a=s.index("const TOD={\n  day:{name:'Morning'"); b=s.index("/* (the game opens under the full moon",a); r(s[a:b],'')
    s=S(); a=s.index("/* (the game opens under the full moon, as Wide Open did"); b=s.index("/* the flicker slots the lamps can follow",a); r(s[a:b],'')
    s=S(); a=s.index("Object.assign(TOD.day,ML_DAY);"); b=s.index("window.__mllook={ML_DAY};",a); r(s[a:b],"{const AIR={fog:1,amb:1,key:1};Object.defineProperty(DYB,'air',{get(){return AIR;},configurable:true});}\n")
    r("if(TOD[s.tod])APP.tod=s.tod;","APP.hour=+s.hour;if(s.hour===undefined)APP.hour=-1;APP.pace=s.pace;")
    r("store.set('rt-game',JSON.stringify({car:F?F.car:APP.car,level:APP.level,cam:APP.cam,tod:APP.tod,","CLOCK.save();store.set('rt-game',JSON.stringify({car:F?F.car:APP.car,level:APP.level,cam:APP.cam,hour:APP.hour,pace:APP.pace,")
    r("  applyTod(APP.tod);APP.lights=!!((TOD[APP.tod]||TOD.day).beams??(TOD[APP.tod]||TOD.day).lightsOn);gfxLabel();","  CLOCK.start();gfxLabel();\n  setInterval(()=>{if(GAME.state==='drive'&&!GAME.hold&&!document.hidden)saveGame();},20000);addEventListener('visibilitychange',()=>{if(document.hidden&&GAME.state==='drive')saveGame();});")
    r("landPrograms();FXP.init();displayPrograms();","landPrograms();FXP.init();displayPrograms();CLOCK.init();")
    r("  if(showActive()){renderShow(dt);return;}\n  hClear();","  if(showActive()){renderShow(dt);return;}\n  CLOCK.tick(HCphoto.open||GAME.hold||GAME.state!=='drive'?0:dt);\n  hClear();")
    r("  if(SKY.night>.5){WORLD.near=Math.min(WORLD.near,560);WORLD.farR=GFX.level==='mobile'||GFX.level==='low'?0:Math.min(WORLD.farR,1800);WORLD.propD=Math.min(WORLD.propD,420);}\n","")
    r("const hk=1.5*LOOK.hl;","const hk=1.5*LOOK.hl*CLOCK.hl;")
    r("E.expoBias=HCphoto.open?HCphoto.ev:1;","E.expoBias=(HCphoto.open?HCphoto.ev:1)*(CLOCK.ev||1);")
    # the shadows: they fade out before the sun's lamp turns into the broad glow, and each map keeps the matrix it was drawn with
    r("uniform mat4 uCSMM[3];uniform vec4 uCSMS;uniform float uCSMOn;","uniform mat4 uCSMM[3];uniform vec4 uCSMS;uniform float uCSMOn;uniform float uShK;")
    r("  if(k==2)s=mix(s,1.0,smoothstep(uCSMS.z*.8,uCSMS.z,vd));\n  return s;","  if(k==2)s=mix(s,1.0,smoothstep(uCSMS.z*.8,uCSMS.z,vd));\n  return mix(1.,s,uShK);")
    r("return csmTap(k,vec3(p.xy,p.z-.0004));}\n  return 1.0;}","return mix(1.,csmTap(k,vec3(p.xy,p.z-.0004)),uShK);}\n  return 1.0;}")
    r("U.uCSMOn = Math.max(E.sunCol[0], E.sunCol[1], E.sunCol[2]) > 2e-3 ? 1 : 0;","{const on = U.uShK > .004 && Math.max(E.sunCol[0], E.sunCol[1], E.sunCol[2]) > 2e-3 ? 1 : 0;\n      if (on && !this.sunOn || S.cut) this.shadowAll = true;\n      U.uCSMOn = this.sunOn = on;}")
    r("      for (let k = 0; k < 3; k++) {\n        const n = splits[k], fa = splits[k + 1],","      const fe = this.Q.farCSM || 2;\n      for (let k = 0; k < 3; k++) {\n        /* (Salt Pan: the sun moves, so a map that is not drawn this frame keeps the matrix it was drawn with) */\n        if (!this.shadowAll && (k === 1 && (this.frameN + 1) % 2 || k === 2 && (this.frameN + 2) % fe)) continue;\n        const n = splits[k], fa = splits[k + 1],")
    r("rad = Math.ceil(Math.sqrt(hx * hx + hy * hy + hz * hz) * 1.04);","rad = Math.ceil(Math.sqrt(hx * hx + hy * hy + hz * hz) * (k ? 1.08 : 1.04));")
    r("      U.uTime = S.time;\n","      U.uTime = S.time;\n      U.uSkyOn = this.skyOn && U.uStudio < .5 ? 1 : 0;\n")
    r("{const V=U.uVP,s=U.uSunDir,c=U.uCam,x=c[0]+s[0]*4e3","{const V=U.uVP,s=U.uDiscDir||U.uSunDir,c=U.uCam,x=c[0]+s[0]*4e3")
    # the menu
    r('<section class="row2"><div><h2>Time of day</h2><div class="seg" id="mTod" role="group" aria-label="Time of day"></div></div>','<section><h2>Time of day</h2><div class="seg" id="mTod" role="group" aria-label="Time of day"></div></section>\n      <section class="row2"><div><h2>A whole day lasts</h2><div class="seg" id="mPace" role="group" aria-label="A whole day lasts"></div></div>')
    r("for(const el of $('mTod').children)el.setAttribute('aria-pressed',String(el.dataset.v===APP.tod));","{const p=CLOCK.part();for(const el of $('mTod').children)el.setAttribute('aria-pressed',String(el.dataset.v===p));}for(const el of $('mPace').children)el.setAttribute('aria-pressed',String(+el.dataset.v===CLOCK.pace));")
    r("segButtons($('mTod'),Object.entries(TOD).map(([k,v])=>[k,v.name]),id=>{APP.tod=id;applyTod(id);APP.lights=!!(TOD[id].beams??TOD[id].lightsOn);saveGame();syncTouch();});","segButtons($('mTod'),CLOCK.STOPS.map(s=>[s[0],s[2]]),id=>{CLOCK.set(CLOCK.STOPS.find(s=>s[0]===id)[1]).then(saveGame);CLOCK.tick(0);});\n  segButtons($('mPace'),[[20,'20 minutes'],[40,'40 minutes'],[0,'Stand still']],v=>{CLOCK.pace=v;saveGame();});")
    # the title
    r("""clock.innerHTML='<button data-at="day">Morning</button><button data-at="golden">Golden hour</button><button data-at="night">Full moon</button>';""","clock.innerHTML=CLOCK.STOPS.map(s=>'<button type=\"button\" data-at=\"'+s[0]+'\">'+s[2]+'</button>').join('');")
    r("for(const b of clock.children)b.classList.toggle('on',b.dataset.at===APP.tod);","{const p=CLOCK.pick||CLOCK.part();for(const b of clock.children)b.classList.toggle('on',b.dataset.at===p);}")
    r("if(!id)return;APP.tod=id;applyTod(id);APP.lights=!!(TOD[id].beams??TOD[id].lightsOn);syncTouch();saveGame();refresh();});","if(!id)return;CLOCK.pick=id;CLOCK.h=CLOCK.STOPS.find(s=>s[0]===id)[1];CLOCK.want(CLOCK.h);saveGame();refresh();});")
    # photo mode: the clock stands, and a slider runs through the day
    r('<select id="hcPhotoClock" aria-label="Lighting preview"><option value="day">Afternoon</option><option value="golden">Golden hour</option><option value="night">Full moon</option></select>','<label class="wide"><span>TIME <output id="hcPhotoHour"></output></span><input type="range" min="0" max="2000" value="0" id="hcPhotoClock" aria-label="Time of day"></label>')
    r("Object.assign(F,{photo:APP.photo,tod:APP.tod,","Object.assign(F,{photo:APP.photo,hour:CLOCK.h,")
    r("$('hcPhotoClock').value=APP.tod;","$('hcPhotoClock').value=Math.round(CLOCK.minAt(CLOCK.h)*100);hcHour();")
    r("APP.photo=F.photo;APP.tod=F.tod;applyTod(F.tod);APP.lights=F.lights;","APP.photo=F.photo;if(Math.abs(F.hour-CLOCK.h)>1e-6)CLOCK.set(F.hour);APP.lights=F.lights;")
    r(" $('hcPhotoClock').onchange=e=>{const id=e.target.value;APP.tod=id;applyTod(id);APP.lights=!!(TOD[id].beams??TOD[id].lightsOn);viewCut();};"," $('hcPhotoClock').oninput=()=>{const h=CLOCK.hourAt(+$('hcPhotoClock').value/100);CLOCK.set(h);hcHour(h);};")
    r("function hcControls(zoom){","function hcHour(h=CLOCK.h){const m=Math.round(h*60)%1440;$('hcPhotoHour').textContent=String(m/60|0).padStart(2,'0')+':'+String(m%60).padStart(2,'0');}\nfunction hcControls(zoom){")
    r(",tod:'golden',steer:'slide'",",hour:-1,pace:20,steer:'slide'")
    # the small sun or moon in the corner
    r('<button id="hcPhoto" type="button" class="chip" title="Photo mode" aria-label="Photo mode">','<button id="spTime" type="button" class="chip" title="On to the next time of day" aria-label="On to the next time of day"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"></svg></button><button id="hcPhoto" type="button" class="chip" title="Photo mode" aria-label="Photo mode">')
    r("#hcPhoto{display:grid;place-items:center;width:36px;padding:0}\n#hcPhoto svg{pointer-events:none}","#hcPhoto,#spTime{display:grid;place-items:center;width:36px;padding:0}\n#hcPhoto svg,#spTime svg{pointer-events:none}\n#spTime{color:#ffd9ef}\nbody.touch #spTime{width:46px}")
    s=S(); s=s.replace('body:has(>#mlMenu:not([hidden])) #hcPhoto{display:none}','')
    r("body:has(>#mlMenu:not([hidden])) #hcPhoto{display:none}","body:has(>#mlMenu:not([hidden])) #hcPhoto,body:has(>#menu:not([hidden])) #spTime,body:has(>#mlMenu:not([hidden])) #spTime,body.hcInspect #spTime{display:none}")
    r(" $('hcPhoto').addEventListener('click',()=>hcInspect(true));"," $('hcPhoto').addEventListener('click',()=>hcInspect(true));\n $('spTime').addEventListener('click',()=>{const s=CLOCK.next();say(s[2],1.6);$('spTime').blur();});\n addEventListener('keydown',e=>{if(e.code==='Comma'&&!e.repeat&&GAME.state==='drive'&&!HCphoto.open){const s=CLOCK.next();say(s[2],1.6);}});")
    r('RESO(){return RESO;},SKY,TOD,compile','RESO(){return RESO;},SKY,CLOCK,compile')
    r("/* the time of day's light (59_daynight's TOD, put here by applyTod); 55_gfx's envNow adds the weather */","/* the light of the hour, written afresh every frame by the CLOCK below; 55_gfx's envNow adds the weather */")
    r('get DRONE(){return DRONE;},applyTod,','get DRONE(){return DRONE;},')
    r('setDetail,applyTod,TOUCH,','setDetail,TOUCH,')
    # after a jump in time or place the mirror box round the truck is drawn whole, all six sides, or half of it still shows the hour before
    r("if (S.probePos && (this.frameN % (Q.probeEvery || 1) === 0 || this.probeFilled < 1)) this.probePass(S);","if (S.probePos && S.cut) {this.probeFace = 0; for (let i = 0; i < 6; i++) this.probePass(S);} else if (S.probePos && (this.frameN % (Q.probeEvery || 1) === 0 || this.probeFilled < 1)) this.probePass(S);")
    # the six times of day on the title: two rows of three
    r("#mlTitle #hcClock button:last-child{border-right-width:1px}\n","#mlTitle #hcClock button:nth-child(3n){border-right-width:1px}#mlTitle #hcClock button:nth-child(-n+3){border-bottom-width:0}\n")
    r("#mlTitle #hcClock button{font-size:11.5px}","#mlTitle #hcClock button{font-size:11.5px;height:calc(var(--unit) * .74)}")
