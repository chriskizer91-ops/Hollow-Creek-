/* =====================================================================================
   SALT PAN: THE FILM SET (Ultra). The game stands still and does only what it is told, from outside (studio/film.js):
     await SET.drive({u,v,yaw,hour,hands})   a drive, written down as a take. u,v metres from the island's middle, yaw 0 east, a quarter turn north. hands: a list
                                    [{s:seconds, thr, brk, steer, hb}, ...] or a function (seconds, truck) that gives them, or null at the end
     await SET.open(W,H)            the camera comes in: every picture W by H dots
     SET.cam=...                    'side' and the others of the crew (crew.js), a view of your own like the ones listed there ({kind:'ride',d,az,el,mm,k,aim,hand}),
                                    or a function (T seconds, dt, truck) => ({eye,fwd or at,up,mm}) in the world, or => a view
     SET.hour=7.2                   another time of day than the one driven in (null: as driven);   await SET.sky() waits for it
     await SET.at(T)                the truck, the ruts, the water and the spray as they were T seconds into the take, camera fresh
     SET.picture({fps,sub,soft,shutter,speed})   goes one picture further (1/fps seconds) and draws it out of sub pictures; soft 0..20 how soft the background is; speed .25: slow motion
     SET.skip(n,{fps,speed})        goes n pictures further without drawing them
   For a film (stage.js does it): the same picture wherever a worker begins, in whatever process
     await SET.jump(T)              to the second T of the take without drawing anything. Then SET.skip, and SET.warm({fps,sub,...}): draws the first and the last sub picture of the next picture
     await SET.land()               waits until all that stands about where the lens is now has come in (a number below 0: it did not come). Before the first picture of a piece
                                    and goes past it. What a picture takes from the one before (which way things went, how far off the lens looked) is there then: the one after it counts
     SET.curve=s=>number            how bright, for the picture at s seconds of SET.s: worked out beforehand and written down (F.light in stage.js), so no picture has to know what the eye saw in those before it.
                                    null: the eye goes along as in the game (then SET.at, which lets it come to rest). SET.eye=number goes before both
     await SET.look()               how bright the eye would have the moment that is set (after jump or skip), at a small size
     SET.still({sub,soft})          draws the moment again without going on
     await SET.png()                what was drawn
     SET.close()                    back in the game
     await SET.save()               the drive as text; await SET.take(text) puts it into another page, which then drives it again and has the same take, to the last digit
     SET.load.push(async()=>{...})  something the set needs before it is ready (a model); film.js waits for all of them. SET.file('models/x.spm.gz') gives a file of studio/
     SET.each.push((i,n)=>{...})    something to be done before every sub picture, i of n
   A film made twice comes out the same; two processes can each make a part of it. */
const SLATE={open:false,hour:null};   /* (src/takes.js asks here whether the hour is ours) */
const SET=(()=>{
const S={on:false,cam:'side',size:null,curve:null,s:0,WH:[1920,864],load:[],each:[],T:0,dt:0,last:null,get hour(){return SLATE.hour;},set hour(h){SLATE.hour=h;if(h!==null)CLOCK.set(h,true);}};
const wait=ms=>new Promise(r=>setTimeout(r,ms));
S.sky=async()=>{for(let i=0;i<400&&CLOCK.jump!=null;i++){CLOCK.tick(0);await wait(25);}return CLOCK.h;};
/* ---------- the drive ---------- */
S.drive=async o=>{if(S.on)S.close();const A=WG.mlA;GAME.hold=true;TAKES.drop();if(o.hour!==undefined){CLOCK.set(o.hour,true);await S.sky();}
  if(o.u!==undefined){__dyb.placeCar(A.x+o.u,A.z+o.v,o.yaw||0);}const inp=q=>__dyb.setTestInput(Object.assign({steer:0,thr:0,brk:0,hb:0},q));
  /* it settles on its springs, and the land comes in */
  for(let i=0;i<(o.settle??90);i++){inp({hb:1});APP.t+=1/60;step(1/60);if(i%4===3)await wait(4);}
  if(o.before)o.before();if(!TAKES.start())throw Error('no take: '+(TAKES.why||GAME.state));
  let list=o.hands,f=typeof list==='function'?list:(()=>{const L=list.slice();let e=0,q=0;return t=>{while(q<L.length&&t>=e+L[q].s-1e-9)e+=L[q++].s;return q<L.length?L[q]:null;};})();
  for(let i=0;i<TAKES.max*60&&TAKES.on;i++){const h=f(i/60,GAME.car);if(!h)break;inp(h);APP.t+=1/60;TAKES.drive(1/60);TAKES.between(null);if(i%3===2)await wait(4);}
  if(TAKES.on)TAKES.stop();inp({brk:1});return {seconds:TAKES.n/TAKES.hz,MB:Math.round(TAKES.bytes/1e6),why:TAKES.why};};
/* the driving itself in one number: the truck, the tyres, the soil, the water and the land it goes over. While it is the same a drive that is saved stays good, whatever the set makes of the picture */
S.law=()=>{const bare=f=>String(f).replace(/\/\*[\s\S]*?\*\//g,'').replace(/\s+/g,''),L=[];for(const f of [Vehicle.prototype.step,tyreForce,hc7Wheel,hc7Of,mlStepCar,hcPlane,mlFillTick,mlHeight,mlWL,step,pollInput])L.push(bare(f));
  for(const k of ['crawler','stock'])L.push(JSON.stringify(buildChassis(rigBuild('suv',presetRig(k)),null)));L.push(JSON.stringify([HC7L,HC7M,ML_INTAKE,WSEED]));
  for(let j=0;j<40;j++)for(let i=0;i<40;i++){const Z={};WG.mlZone(i*123-2400,j*123-2400,Z);L.push([Z.h,Z.silt,Z.peat,Z.clay,Z.sand].map(v=>+(+v||0).toFixed(5)).join());}let h=2166136261;for(const s of L)for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),16777619);return (h>>>0).toString(16);};
/* a drive from another page. It is driven once more here (about as long as it lasted, on a free computer), and every step is compared with the file: if one is off, the film would jump where two parts meet */
S.save=()=>TAKES.save(true);
S.take=async t=>{if(S.on)S.close();const r=await TAKES.load(t);if(!r.ok||r.off)throw Error('the take did not come over: '+r.why);return {seconds:r.n/TAKES.hz};};
/* ---------- the camera comes in ---------- */
S.ready=async()=>{for(const f of S.load)await f();};
S.open=async(w=S.WH[0],h=S.WH[1])=>{if(!TAKES.has)throw Error('no take');const F=HCphoto;S.was={photo:APP.photo,ev:F.ev,en:RESO.enabled,hour:CLOCK.h};S.on=SLATE.open=true;GAME.hold=true;F.open=true;F.save=false;APP.photo=true;F.ev=1;TAKES.home();
  document.body.classList.add('hcInspect','film');RESO.enabled=false;PIC.out=S.size=[w,h];cv.classList.add('film');resize();R.resize(PIC.w,PIC.h,1);CREW.S.path=TAKES.path;await S.jump(0);return [cv.width,cv.height,R.iw,R.ih];};
S.close=()=>{if(!S.on)return;S.on=SLATE.open=false;SLATE.hour=S.curve=null;HCphoto.open=false;HCphoto.ev=S.was.ev;APP.photo=S.was.photo;OPTIC.set(0);OPTIC.free&&OPTIC.free();TAKES.leave(null);PIC.out=S.size=null;cv.classList.remove('film');document.body.classList.remove('hcInspect','film');RESO.enabled=S.was.en;resize();CAM.cut=true;viewCut();};
S.view=()=>{const t=GAME.car;let q=S.cam,v=null;if(typeof q==='string'){if(CREW.S.v.id!==q)CREW.pick(q);v=CREW.S.v;}else{if(typeof q==='function')q=q(S.T,S.dt,t);if(q&&q.kind)v=CREW.S.v=q;}
  if(v)q=CREW.view(S.dt);else{if(q.at)q.fwd=norm2(sub2(q.at,q.eye));q={eye:q.eye,fwd:q.fwd,up:q.up||[0,1,0],fov:q.fov||CREW.fov(q.mm||35,PIC.w/PIC.h)};}
  S.dt=0;return S.last=q||camUpdate(0);};
S.cut=()=>{CREW.cut();S.fresh=true;};
/* SET.at and SET.settle, where the eye comes to rest by looking, come with the light (src/light.js) */
/* the world as it was at second w of the take. Only forwards; in between two steps too, so that slow motion is smooth */
const run=w=>{const k=Math.max(1,Math.ceil(w*TAKES.hz-1e-6));if(k>TAKES.n)return false;while(TAKES.at<k)if(!TAKES.step())return false;TAKES.between(w*TAKES.hz-(k-1));return true;};
S.picture=({fps=30,sub=32,soft=0,shutter=.5,speed=1,only=null}={})=>{const dt=1/fps,to=S.T+dt*speed;if(Math.ceil(to*TAKES.hz-1e-6)>TAKES.n)return false;if(S.fresh&&!only&&!S.curve)S.settle();OPTIC.set(soft);const from=Math.max(0,to-dt*speed*shutter);let i=0;S.shut=to-from;/* (how long the shutter is open: THROW asks) */rig(from,dt);
  /* the light the eye has been told for this picture lies ready before the first look: what is white, what glitters and how much a dot counts goes by it */
  const had=S.eye,e=had!==null?+had:S.curve?S.curve(S.s):null;if(e!==null){S.eye=e;hold(e);}
  try{OPTIC.shoot(sub,x=>{const w=from+(to-from)*x;run(w);S.T=w;TRUCKS.wt=wet();for(const f of S.each)f(i,sub);render(i++?1e-4:dt);},to,only);}finally{S.eye=had;}
  S.T=to;S.fresh=false;if(!only)keep();TAKES.between(null);return true;};
S.warm=o=>{const n=Math.max(1,o.sub||32);return S.picture(Object.assign({},o,{only:n>1?[0,n-1]:[0]}));};
/* how wet it is under the truck (its lamps throw less light on water). The game lets it follow from picture to picture: that would go by how many were drawn. Here it is the last half second of the way */
const wet=()=>{let a=0;for(let k=0;k<8;k++){const p=TAKES.path((TAKES.at-k*4)/TAKES.n),w=p?mlWL(p.x,p.z):-99;if(w>-90&&w+MLS.h0>mlHeight(p.x,p.z)+.004)a++;}return a/8;};
/* what stands about in the land comes from another thread, a few pieces with every picture. Here it is waited for: all that belongs to where the lens is now */
S.land=async()=>{const e=S.last&&S.last.eye||GAME.car.p;for(let i=0;i<600;i++){worldUpdate(e,GAME.car);if(!WORLD.st.queue&&!WORLD.pend.size)return i;await wait(60);}return -1;};
const hold=e=>{for(const f of R.expoFB){R.G.bind(f);gl.clearBufferfv(gl.COLOR,0,[e,.2/e,0,1]);}R.G.bind(null);};
/* to step i of the take, and no picture drawn. (It waits until the truck is complete: what is still being worked out for it goes in here, and not by and by with the pictures) */
S.jump=async T=>{if(!S.whole){for(let i=0,q=0;i<3600&&q<2;i++){TRUCKS.all();q=TRUCKS.wants()?0:q+1;await wait(25);}S.whole=true;}const i=Math.max(0,Math.min(TAKES.n,Math.round(T*TAKES.hz)));await TAKES.seek(i);
  if(SLATE.hour!==null&&Math.abs(CLOCK.h-SLATE.hour)>1e-6)CLOCK.set(SLATE.hour,true);await S.sky();
  /* (the clock puts the lamps on by the way it came from. At an hour that was chosen they are on when the sun is this low, whatever was filmed before) */if(SLATE.hour!==null)APP.lights=CLOCK.elAt(SLATE.hour)<2.3;SKY.lightsOn=APP.lights?1:0;S.cut();S.T=i/TAKES.hz;return S.T;};
/* the camera's run-up: as many steps as there are, so that what follows the truck softly is on its way already */
S.runup=n=>{for(let k=0;k<n&&TAKES.at<TAKES.n;k++){TAKES.step();S.dt=1/TAKES.hz;S.T=TAKES.at/TAKES.hz;S.view();}};
/* what the eye would come to rest at here. A quarter of the size does: it only looks at 64 patches (LIGHT.lower: how often the picture is halved) */
S.look=()=>{const q=PIC.h>=1200?3:PIC.h>=600?2:PIC.h>300?1:0,had=S.curve,e=S.eye;S.curve=null;S.eye=null;OPTIC.set(0);const one=()=>{R.prevVP=null;LIGHT.quick=true;LIGHT.snap=true;try{OPTIC.shoot(1,()=>render(1e-4));}finally{LIGHT.quick=LIGHT.snap=false;}};
  if(q){LIGHT.lower=q;R.resize(PIC.w>>q,PIC.h>>q,1);}try{S.dt=0;if(S.fresh){one();one();S.fresh=false;}one();return LIGHT.eye();}finally{S.curve=had;S.eye=e;if(q){LIGHT.lower=0;R.resize(PIC.w,PIC.h,1);R.prevVP=null;}}};
/* where the camera is for a picture goes by the moment its shutter opens, and once for each picture, drawn or not: so it is the same whether the ones before were drawn or only counted */
const rig=(from,dt)=>{run(from);S.T=from;S.dt=dt;S.view();};
S.skip=(n,{fps=30,shutter=.5,speed=1}={})=>{const dt=1/fps;for(let j=0;j<n;j++){const to=S.T+dt*speed;if(Math.ceil(to*TAKES.hz-1e-6)>TAKES.n)return false;rig(Math.max(0,to-dt*speed*shutter),dt);S.T=to;TAKES.between(null);}return true;};
S.still=({sub=32,soft=0}={})=>{if(S.fresh)S.settle();OPTIC.set(soft);S.dt=S.shut=0;let i=0;OPTIC.shoot(sub,()=>{TRUCKS.wt=wet();for(const f of S.each)f(i,sub);i++;render(1e-4);},S.T);keep();return true;};
/* the browser wipes the picture as soon as it has shown it: it is taken off the canvas the moment it is drawn */
const keep=()=>{const w=cv.width,h=cv.height;if(!S.pix||S.pix.length!==w*h*4)S.pix=new Uint8ClampedArray(w*h*4);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.pixelStorei(gl.PACK_ALIGNMENT,1);gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(S.pix.buffer));S.pw=w;S.ph=h;};
S.png=async()=>{if(!S.pix)return '';const w=S.pw,h=S.ph,row=w*4,o=new Uint8ClampedArray(S.pix.length);for(let y=0;y<h;y++)o.set(S.pix.subarray((h-1-y)*row,(h-y)*row),y*row);for(let i=3;i<o.length;i+=4)o[i]=255;
  const k=new OffscreenCanvas(w,h);k.getContext('2d').putImageData(new ImageData(o,w,h),0,0);const a=new Uint8Array(await (await k.convertToBlob({type:'image/png'})).arrayBuffer());let t='';for(let i=0;i<a.length;i+=32766)t+=btoa(String.fromCharCode.apply(null,a.subarray(i,i+32766)));return t;};
return S;})();
