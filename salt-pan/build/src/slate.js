/* THE STUDIO (Ultra, on a laptop). Drive a take, then film it: the same drive comes back as often as wanted (TAKES), any camera of the crew looks at it (CREW), through a real lens (OPTIC),
   and every picture is drawn for as long as it needs and put into a film file (REEL). Nothing here runs in the other graphics levels.
   Keys: F9 starts and ends a take, F8 opens and closes the studio, Space plays. */
const SLATE=(()=>{
const S={open:false,busy:false,play:false,size:null,shape:'screen',big:'1080',fps:30,fine:8,soft:0,ev:0,a:0,b:1,acc:0,stop:false,film:0},$i=id=>document.getElementById(id);
/* the frame: its shape, and how many dots its long side has */
const SHAPES=[['screen','Screen',0],['wide','Cinema',2.39],['tv','16:9',16/9],['square','Square',1],['phone','Phone',9/16]],BIG={'1080':1920,'1440':2560,'4K':3840};
const ratio=()=>{const r=SHAPES.find(s=>s[0]===S.shape)[2];return r||innerWidth/innerHeight;};
const dots=()=>{const r=ratio(),L=BIG[S.big];let w=r>=1?L:Math.round(L*r),h=r>=1?Math.round(L/r):L;const m=R?gl.getParameter(gl.MAX_TEXTURE_SIZE):8192,k=Math.min(1,m/Math.max(w,h));return [Math.round(w*k/2)*2,Math.round(h*k/2)*2];};
const wanted=()=>GFX.level==='ultra'&&!touchy;
const mmss=s=>{s=Math.max(0,s);return (s/60|0)+':'+String(Math.floor(s%60)).padStart(2,'0');};
/* ---------- the panel ---------- */
const CSS=`#slate{position:fixed;inset:0;z-index:9900;color:#f1e9fe;font:600 11px/1.2 var(--f);letter-spacing:.09em;user-select:none;-webkit-user-select:none}#slate[hidden],#slate [hidden]{display:none!important}
#slDrag{position:absolute;inset:0;cursor:grab;touch-action:none}#slDrag.drag{cursor:grabbing}.slBar{position:absolute;background:#07050fd9;pointer-events:none}
#slate .pan{position:absolute;background:#0d0b1ce6;border:1px solid #e7edd62b;border-radius:6px;padding:12px;transition:opacity .18s}#slDrag.drag~.pan{opacity:.25}
#slSide{top:14px;right:14px;width:236px;display:grid;gap:11px;max-height:calc(100vh - 130px);overflow:auto}#slFoot{left:14px;right:14px;bottom:14px;display:grid;gap:10px}#slFoot .row{display:flex;gap:9px;align-items:center;flex-wrap:wrap}
#slate button{appearance:none;padding:0 11px;border-radius:3px;background:#17142e;border:1px solid #e7edd638;height:32px;font:700 13px var(--fn);letter-spacing:.05em;color:#f3edfe;cursor:pointer;white-space:nowrap}#slate button:hover{border-color:#51e7f8}#slate button[aria-pressed=true]{background:#51e7f8;border-color:#51e7f8;color:#141129}
#slate button.go{background:#e0459b;border-color:#e0459b;color:#fff}#slate button.go:hover{background:#ee62ae}#slate button:disabled{opacity:.4;cursor:default}
#slCams{display:grid;grid-template-columns:1fr 1fr;gap:6px}#slCams button{padding:0 6px}#slate label{display:grid;gap:3px}#slate label span{display:flex;justify-content:space-between}#slate output{color:#82eefa;font-variant-numeric:tabular-nums}#slate input{width:100%;height:16px;margin:0;accent-color:#54e8f8}
#slate h3{margin:0;font:700 15px var(--fn);letter-spacing:.06em;display:flex;justify-content:space-between;align-items:center}#slate small{opacity:.72;font-weight:500;letter-spacing:.03em;line-height:1.35}#slSeg{display:flex;gap:5px}#slLine{flex:1;min-width:160px}
#slBusy{left:50%;top:50%;transform:translate(-50%,-50%);width:min(420px,90vw);display:grid;gap:12px;font-size:13px}#slBusy i{display:block;height:6px;border-radius:3px;background:#2b2747;overflow:hidden}#slBusy b{display:block;height:100%;width:0;background:#e0459b}
#slRec{display:flex;align-items:center;gap:7px}#slRec::before{content:'';width:11px;height:11px;border-radius:50%;background:#ff3b5c}#slRec.on::before{border-radius:2px;animation:slB 1s infinite}@keyframes slB{50%{opacity:.25}}`;
const HTML=`<div id="slDrag"></div><div class="slBar" id="slB0"></div><div class="slBar" id="slB1"></div>
<div class="pan" id="slSide"><h3>STUDIO <button id="slX" type="button" title="Back to driving (F8)">Drive on</button></h3><div id="slCams"></div>
<label id="slAtL"><span>WHERE IT STANDS <output id="slAtN"></output></span><input type="range" min="0" max="100" id="slAt"></label>
<label><span>LENS <output id="slMmN"></output></span><input type="range" min="0" max="100" id="slMm"></label>
<label><span>SOFT BACKGROUND <output id="slSoN"></output></span><input type="range" min="0" max="20" id="slSo"></label>
<label><span>LIGHT <output id="slEvN"></output></span><input type="range" min="-16" max="16" id="slEv"></label>
<label><span>TIME OF DAY <output id="slHrN"></output></span><input type="range" min="0" max="2000" id="slHr"></label>
<small>Drag the picture to move the camera, scroll to go nearer. <button id="slBack" type="button" style="height:22px;font-size:11px;margin-top:5px">Put this camera back</button></small></div>
<div class="pan" id="slFoot"><div class="row" id="slTape"><button id="slPlay" type="button">Play</button><input type="range" min="0" max="1000" value="0" id="slLine" aria-label="Where in the take"><output id="slNow"></output><button id="slIn" type="button" title="The film begins here">Begin here</button><button id="slOut" type="button" title="The film ends here">End here</button></div>
<div class="row"><span id="slSeg"></span><span id="slBig" style="display:flex;gap:5px"></span><span id="slFps" style="display:flex;gap:5px"></span><small id="slTell" style="flex:1"></small><button id="slShot" type="button">Save photo</button><button id="slGo" type="button" class="go">Make the film</button></div></div>
<div class="pan" id="slBusy" hidden><span id="slBusyT"></span><i><b id="slBusyB"></b></i><button id="slStop" type="button">Stop</button></div>`;
const seg=(el,list,get,set)=>{el.innerHTML='';for(const [v,n] of list){const b=document.createElement('button');b.type='button';b.textContent=n;b.dataset.v=v;b.onclick=()=>{set(v);sync();};el.appendChild(b);}el.sync=()=>{for(const b of el.children)b.setAttribute('aria-pressed',String(b.dataset.v===String(get())));};};
const MM=k=>Math.round(14*Math.pow(200/14,k/100)),KM=m=>Math.round(Math.log(m/14)/Math.log(200/14)*100);
let made=false;
function make(){if(made)return;made=true;const st=document.createElement('style');st.textContent=CSS;document.head.appendChild(st);const e=document.createElement('section');e.id='slate';e.hidden=true;e.setAttribute('role','dialog');e.setAttribute('aria-label','Studio');e.innerHTML=HTML;document.body.appendChild(e);
  seg($i('slCams'),CREW.VIEWS.map(v=>[v.id,v.name]),()=>CREW.S.v.id,v=>{CREW.pick(v);});seg($i('slSeg'),SHAPES,()=>S.shape,v=>{S.shape=v;});seg($i('slBig'),Object.keys(BIG).map(k=>[k,k]),()=>S.big,v=>{S.big=v;});seg($i('slFps'),[['30','30 a second'],['60','60']],()=>S.fps,v=>{S.fps=+v;});
  $i('slX').onclick=hide;$i('slBack').onclick=()=>{CREW.back();sync();};$i('slMm').oninput=()=>{CREW.lens(MM(+$i('slMm').value));sync();};$i('slAt').oninput=()=>{CREW.S.v.at=+$i('slAt').value/100;CREW.cut();sync();};
  $i('slSo').oninput=()=>{S.soft=+$i('slSo').value;sync();};$i('slEv').oninput=()=>{S.ev=+$i('slEv').value/10;HCphoto.ev=Math.pow(2,S.ev);sync();};$i('slHr').oninput=()=>{CLOCK.set(CLOCK.hourAt(+$i('slHr').value/100));S.hour=CLOCK.h;sync();};
  $i('slPlay').onclick=()=>play(!S.play);$i('slLine').oninput=()=>{S.play=false;S.want=+$i('slLine').value/1000;sync();};
  $i('slIn').onclick=()=>{S.a=TAKES.at/TAKES.n;if(S.b<=S.a+.005)S.b=1;sync();};$i('slOut').onclick=()=>{S.b=TAKES.at/TAKES.n;if(S.b<=S.a+.005)S.a=0;sync();};
  $i('slShot').onclick=()=>run(photo);$i('slGo').onclick=()=>run(film);$i('slStop').onclick=()=>{S.stop=true;};
  const d=$i('slDrag');let p=null;d.onpointerdown=v=>{d.setPointerCapture(v.pointerId);p=[v.clientX,v.clientY];d.classList.add('drag');};d.onpointerup=d.onpointercancel=()=>{p=null;d.classList.remove('drag');sync();};
  d.onpointermove=v=>{if(!p||S.busy)return;CREW.drag((v.clientX-p[0])/innerWidth,(v.clientY-p[1])/innerHeight);p=[v.clientX,v.clientY];};d.onwheel=v=>{v.preventDefault();if(!S.busy)CREW.near(Math.exp(v.deltaY*.0012));};d.oncontextmenu=v=>v.preventDefault();addEventListener('resize',()=>{if(S.open)sync();});}
/* what the panel says, and the dark bars round the part of the window the film will hold */
function sync(){if(!made)return;const V=CREW.S.v,has=TAKES.has,own=V.kind==='drive';for(const i of ['slCams','slSeg','slBig','slFps'])$i(i).sync();$i('slAtL').hidden=V.kind!=='stand'||!has;$i('slTape').hidden=!has;$i('slGo').disabled=!has;$i('slMm').disabled=own;
  $i('slMm').value=KM(V.mm||35);$i('slMmN').textContent=own?'its own':V.mm+' mm';$i('slAt').value=(V.at||0)*100;$i('slAtN').textContent=has?mmss((V.at||0)*TAKES.n/TAKES.hz):'';$i('slSo').value=S.soft;$i('slSoN').textContent=S.soft?S.soft:'off';$i('slEv').value=S.ev*10;$i('slEvN').textContent=(S.ev>0?'+':'')+S.ev.toFixed(1);
  $i('slHr').value=Math.round(CLOCK.minAt(CLOCK.h)*100);const m=Math.round(CLOCK.h*60)%1440;$i('slHrN').textContent=String(m/60|0).padStart(2,'0')+':'+String(m%60).padStart(2,'0');$i('slPlay').textContent=S.play?'Pause':'Play';
  const [w,h]=dots(),T=has?TAKES.n/TAKES.hz:0;$i('slTell').textContent=has?`${w} x ${h}. The film is ${mmss((S.b-S.a)*T)} long, from ${mmss(S.a*T)} to ${mmss(S.b*T)}, without sound.`:`${w} x ${h}. For a film, go back to driving, press the red button (F9), drive, and press it again.`;now();
  const r=ratio(),W=innerWidth,H=innerHeight,b0=$i('slB0').style,b1=$i('slB1').style;if(S.shape==='screen')b0.display=b1.display='none';else{b0.display=b1.display='';if(W/H>r){const x=Math.round((W-H*r)/2);b0.cssText=`left:0;top:0;bottom:0;width:${x}px`;b1.cssText=`right:0;top:0;bottom:0;width:${x}px`;}else{const y=Math.round((H-W/r)/2);b0.cssText=`left:0;right:0;top:0;height:${y}px`;b1.cssText=`left:0;right:0;bottom:0;height:${y}px`;}}}
function now(){if(!TAKES.has)return;$i('slNow').textContent=mmss(TAKES.at/TAKES.hz)+' / '+mmss(TAKES.n/TAKES.hz);if(S.want===undefined&&document.activeElement!==$i('slLine')||S.play)$i('slLine').value=Math.round(TAKES.at/TAKES.n*1000);}
function play(on){S.play=on&&TAKES.has;if(S.play&&TAKES.at>=TAKES.n)S.want=S.a;S.acc=0;$i('slPlay').blur();sync();}
/* ---------- in and out ---------- */
function show(){if(S.open||GAME.state!=='drive'||APP.bigMap||showActive()||MLKB.cap)return;if(TAKES.on)TAKES.stop();make();const F=HCphoto;INPUT.down.clear();INPUT.pressed.clear();INPUT.thr=INPUT.brk=INPUT.steer=0;touchLetGo();
  Object.assign(S,{open:true,was:{photo:APP.photo,hour:CLOCK.h,lights:APP.lights,disp:DISP.mode,ev:F.ev},hour:null,play:false,want:undefined,a:0,b:1,home:TAKES.home?TAKES.home():null});F.open=true;F.save=false;APP.photo=true;F.ev=Math.pow(2,S.ev);if(DISP.mode!=='clear'){DISP.mode='clear';resize();}
  document.body.classList.add('hcInspect');$i('slate').hidden=false;CREW.S.path=TAKES.has?TAKES.path:null;CREW.cut();if(ENG.audio)ENG.audio.master.gain.setTargetAtTime(0,ENG.audio.ctx.currentTime,.03);if(TAKES.has)S.want=0;sync();}
function hide(){if(!S.open||S.busy)return;const w=S.was;S.open=false;S.play=false;HCphoto.open=false;HCphoto.ev=1;APP.photo=w.photo;APP.lights=w.lights;if(S.hour!==null&&Math.abs(w.hour-CLOCK.h)>1e-6)CLOCK.set(w.hour);if(DISP.mode!==w.disp){DISP.mode=w.disp;resize();}
  document.body.classList.remove('hcInspect');$i('slate').hidden=true;if(ENG.audio)ENG.audio.master.gain.setTargetAtTime(ENG.vol,ENG.audio.ctx.currentTime,.03);if(TAKES.leave)TAKES.leave(S.home);CAM.cut=true;CAM.yaw=null;CAM.off=null;CAM.fq=null;viewCut();}
/* one picture of the studio on the screen, from the game's own beat */
function frame(dt){if(S.busy)return;if(GAME.state!=='drive'){hide();return;}
  if(S.want!==undefined&&!S.seeking){const w=S.want;S.want=undefined;S.seeking=true;Promise.resolve(TAKES.seek(Math.round(w*TAKES.n))).then(()=>{S.seeking=false;CREW.cut();sync();});}
  let d=0;if(S.play&&!S.seeking){S.acc=Math.min(.1,S.acc+dt);while(S.acc>=1/TAKES.hz){S.acc-=1/TAKES.hz;d+=1/TAKES.hz;if(TAKES.at>=Math.round(S.b*TAKES.n)||!TAKES.step()){play(false);break;}}now();}
  if(S.hour!==null&&S.hour!==undefined&&TAKES.has&&Math.abs(CLOCK.h-S.hour)>1e-6&&!S.play)CLOCK.set(S.hour);S.dt=S.play?d:dt;OPTIC.set(S.soft);render(S.play?Math.max(d,1e-4):dt);}
const view=()=>CREW.view(S.dt||0)||camUpdate(S.dt||0);
/* ---------- the work: big pictures, one after the other, as slowly as they need ---------- */
const beat=()=>new Promise(r=>{const c=new MessageChannel();c.port1.onmessage=()=>r();c.port2.postMessage(0);});
async function run(job){if(S.busy)return;S.busy=true;S.stop=false;S.play=false;const T=$i('slBusyT'),B=$i('slBusyB');$i('slBusy').hidden=false;$i('slSide').hidden=$i('slFoot').hidden=true;S.tell=(t,k)=>{T.textContent=t;B.style.width=Math.round(k*100)+'%';};S.tell('Getting ready',0);let wake=null;try{wake=navigator.wakeLock&&await navigator.wakeLock.request('screen');}catch(_){}
  const en=RESO.enabled;try{RESO.enabled=false;const [w,h]=dots();PIC.out=S.size=[w,h];cv.classList.add('film');resize();R.resize(PIC.w,PIC.h,Math.min(RESO.max,1));viewCut();await job(w,h);}catch(e){console.error(e);S.tell('That did not work: '+(e&&e.message||e),1);S.stop=false;$i('slStop').textContent='Close';await new Promise(r=>{const t=setInterval(()=>{if(S.stop){clearInterval(t);r();}},80);});$i('slStop').textContent='Stop';}
  PIC.out=S.size=null;cv.classList.remove('film');RESO.enabled=en;resize();try{wake&&wake.release();}catch(_){}S.busy=false;$i('slBusy').hidden=true;$i('slSide').hidden=$i('slFoot').hidden=false;CREW.cut();sync();}
const stamp=()=>new Date().toISOString().slice(0,19).replace(/[T:]/g,'-');
async function photo(){S.dt=0;OPTIC.set(S.soft);S.tell('Drawing the photo',.2);await beat();/* the mirrors, the eye and the shadows settle first */for(let i=0;i<14;i++){render(1/60);if(i%3===2)await beat();}S.tell('Drawing the photo',.6);await beat();OPTIC.shoot(24,()=>render(1e-4));
  const b=await new Promise(r=>cv.toBlob(r,'image/png'));if(!b)throw Error('the picture would not save');REEL.save(b,'SALT-PAN-'+stamp()+'.png');S.last={kind:'photo',size:b.size,w:cv.width,h:cv.height};}
async function film(w,h){const hz=TAKES.hz,per=hz/S.fps,a=Math.round(S.a*TAKES.n/per)*per,b=Math.floor(S.b*TAKES.n/per)*per,N=(b-a)/per;if(N<2)throw Error('that is too short for a film');const f=await REEL.open({w,h,fps:S.fps});let k=0;
  try{/* the camera and the mirrors get a run-up, so the first picture is as good as the last */const lead=Math.min(a,hz);await TAKES.seek(a-lead);CREW.cut();OPTIC.set(S.soft);S.dt=0;for(let i=0;i<6;i++)render(1/60);for(let i=0;i<lead;i++){TAKES.step();S.dt=1/hz;if(i%2)render(1/hz);else CREW.view(1/hz);if(i%8===7)await beat();}
   if(!lead)for(let i=0;i<8;i++)render(1/60);const t0=performance.now();
   for(;k<N;k++){if(S.stop)break;for(let i=0;i<per;i++)TAKES.step();/* the shutter is open for half of the picture's time */const dt=1/S.fps;let first=true;OPTIC.shoot(S.fine,x=>{TAKES.between(1-.5*per*(1-x));S.dt=first?dt:0;render(first?dt:1e-4);first=false;});TAKES.between(null);
    await f.add(cv);const left=(performance.now()-t0)/(k+1)*(N-k-1)/1000;S.tell(`Picture ${k+1} of ${N}. About ${left>90?Math.round(left/60)+' minutes':Math.max(1,Math.round(left))+' seconds'} left.`,(k+1)/N);await beat();}
   if(k<2){f.drop();return;}S.tell('Closing the film',1);const blob=await f.close();REEL.save(blob,`SALT-PAN-${CREW.S.v.name.replace(/[^A-Za-z]+/g,'-')}-${stamp()}.mp4`);S.last={kind:'film',n:k,size:blob.size,w,h,fps:S.fps,codec:f.codec};}catch(e){f.drop();throw e;}}
/* ---------- the red button, out driving ---------- */
function take(){if(!wanted()||S.open||GAME.state!=='drive'||showActive())return;if(TAKES.on){TAKES.stop();show();}else{make();TAKES.start();say('TAKE: DRIVE',1.4);}rec();}
let btn=null;function rec(){if(!wanted())return;if(!btn){const p=$i('hcPhoto');if(!p)return;make();btn=document.createElement('button');btn.type='button';btn.id='slRec';btn.className='chip';btn.title='Start or end a take (F9)';btn.onclick=()=>{take();btn.blur();};p.parentNode.insertBefore(btn,p);p.title='Studio (F8)';}
  btn.classList.toggle('on',TAKES.on);btn.textContent=TAKES.on?mmss(TAKES.n/TAKES.hz):'Take';}
function key(e){if(!wanted())return false;if(e.code==='F9'&&!e.repeat&&!S.busy){e.preventDefault();if(S.open)hide();take();return true;}if(!S.open)return false;if(S.busy){if(e.code==='Escape')S.stop=true;return true;}
  if((e.code==='Escape'||e.code==='F8')&&!e.repeat){e.preventDefault();hide();}else if(e.code==='Space'&&!e.repeat){e.preventDefault();play(!S.play);}return true;}
return Object.assign(S,{show,hide,frame,view,take,rec,key,wanted,sync,run,photo,filmIt:film,dots});
})();
