// SALT PAN, the film set. Opens the game without a screen at Ultra and gives a hand on it. See STUDIO.md.
//   const {open}=require('./film');  const f=await open({W:1920,H:864});   await f.ev('js in the game');   await f.save('a.png');   await f.saveTake('a.take');  (another process: await f.loadTake('a.take'))   await f.close();
//   Every hand on it may fail: when the page crashes, the graphics process dies or a job takes longer than it may (f.ev(js,ms)), it throws an error that begins with LOST. Then f.close() clears away what this set started, and only that
//   open({models:false}) or NO_MODELS=1: the game's own truck and plants, a minute less to open and a third of the memory (SET.film={truck:true,plants:true} brings the film's in later, with the next SET.open)
//   node film.js serve 7020 [W] [H]      keeps a set open; curl -s --noproxy '*' --data-binary 'js' 'http://127.0.0.1:7020/?/tmp/a.png' runs js and saves the picture; 'reload' opens it anew
const fs=require('fs'),path=require('path'),http=require('http'),cp=require('child_process');let chromium;try{({chromium}=require('playwright'));}catch(e){({chromium}=require('/opt/node22/lib/node_modules/playwright'));}
const mark=()=>Math.random().toString(36).slice(2)+process.pid,running=p=>{try{process.kill(p,0);return !/\) Z/.test(fs.readFileSync('/proc/'+p+'/stat','utf8'));}catch(e){return false;}};
// the browser's own process, known by a word that only this set was started with; and all that came out of it
const born=m=>{for(const p of fs.readdirSync('/proc'))if(/^\d+$/.test(p))try{const c=fs.readFileSync('/proc/'+p+'/cmdline','utf8');if(c.includes('--film-set='+m)&&!c.includes('--type='))return +p;}catch(e){}return 0;};
const under=q=>{const kin={},L=[q];try{for(const p of fs.readdirSync('/proc'))if(/^\d+$/.test(p))try{const s=fs.readFileSync('/proc/'+p+'/stat','utf8'),pp=+s.slice(s.lastIndexOf(')')+4).split(' ')[0];(kin[pp]||(kin[pp]=[])).push(+p);}catch(e){}}catch(e){}for(let i=0;i<L.length;i++)L.push(...(kin[L[i]]||[]));return L;};
const HERE=__dirname,PAGE=process.env.SET_PAGE||path.join(HERE,'out/set.html'),wait=ms=>new Promise(r=>setTimeout(r,ms));
exports.build=()=>{const o=cp.execFileSync('python3',[path.join(HERE,'../build/build.py'),'--studio'],{encoding:'utf8'});return o.trim().split('\n').pop();};
exports.open=async({W=1920,H=864,quality='ultra',models=!process.env.NO_MODELS,log=()=>{},page=PAGE}={})=>{
  if(!fs.existsSync(page))log(exports.build());
  const mesa=['/usr/lib/x86_64-linux-gnu/','/usr/lib64/'].some(d=>fs.existsSync(d+'libEGL_mesa.so.0'))&&!process.env.NO_MESA;if(!mesa)log('slow renderer: apt-get install -y libegl1 libgles2 libegl-mesa0 libgl1-mesa-dri makes this five times faster');
  const env=Object.assign({},process.env,mesa?{LIBGL_ALWAYS_SOFTWARE:'1',GALLIUM_DRIVER:'llvmpipe',EGL_PLATFORM:'surfaceless'}:{});
  const me=mark(),b=await chromium.launch({env,args:['--film-set='+me,...(mesa?['--use-gl=angle','--use-angle=gl-egl']:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']),'--ignore-gpu-blocklist','--disable-gpu-watchdog','--js-flags=--max-old-space-size=4096']});
  const c=await b.newContext({viewport:{width:960,height:432},deviceScaleFactor:1}),p=await c.newPage();p.setDefaultTimeout(0);let bad=0;const pid=born(me);
  // (a crash is told to whoever is waiting for an answer: else they would wait for ever)
  let lost=null,cry;const dead=new Promise((_,no)=>{cry=w=>{if(!lost){lost=Error('LOST: '+w);no(lost);}};});dead.catch(()=>{});p.on('crash',()=>cry('the page has crashed'));p.on('close',()=>cry('the page is gone'));b.on('disconnected',()=>cry('the browser is gone'));
  const safe=(q,ms)=>{let t=0;const L=[q,dead];if(ms)L.push(new Promise((_,no)=>{t=setTimeout(()=>{cry('no answer for '+Math.round(ms/1000)+' s');no(lost);},ms);}));return Promise.race(L).finally(()=>clearTimeout(t));};
  // the browser is asked to go; what is still there ten seconds later is stopped, by its number
  const close=async()=>{const L=pid?under(pid):[];await Promise.race([b.close().catch(()=>{}),wait(10000)]);for(const q of L)if(running(q))try{process.kill(q,'SIGKILL');}catch(e){}};
  p.on('pageerror',e=>{bad++;log('PAGE ERROR '+(e.stack||String(e)).slice(0,700));});p.on('console',m=>{if(m.type()==='error')log('console: '+m.text().slice(0,700));});
  // SET.file('models/truck-body.spm.gz') in the game: any file of this folder
  await p.route('https://set.files/**',q=>{const f=path.normalize(path.join(HERE,decodeURIComponent(new URL(q.request().url()).pathname)));if(!f.startsWith(HERE)||!fs.existsSync(f))return q.fulfill({status:404,headers:{'access-control-allow-origin':'*'},body:''});return q.fulfill({status:200,headers:{'access-control-allow-origin':'*'},contentType:'application/octet-stream',path:f});});
  const ev=(s,ms)=>safe(p.evaluate(s=>window.__ev(s),s),ms);
  await p.goto('file://'+path.resolve(page)+'?quality='+quality,{waitUntil:'commit'});let ok=false;
  try{for(let i=0;i<600&&!ok;i++){if(lost)throw lost;await wait(500);try{ok=await p.evaluate(()=>!!window.__game&&!!__game.BOOT.photos&&__ml.MLS.prep>=2);}catch(e){}if(bad&&i>60)break;}if(!ok)throw Error('the game did not start');
  await p.evaluate(()=>document.getElementById('mlGo').click());await wait(1500);
  for(let i=0;i<300;i++){try{if(await p.evaluate(()=>{const l=__ml.land();return !!(l.soil&&l.at)||!!l.no;}))break;}catch(e){}await wait(500);}
  await ev("cv.addEventListener('webglcontextlost',()=>{window.__lost=1;});GAME.hold=true;SET.file=f=>fetch('https://set.files/'+f).then(r=>{if(!r.ok)throw Error('no file '+f);return r.arrayBuffer();});SET.WH=["+W+","+H+"];1");
  if(!models)await ev("SET.film&&(SET.film={truck:false,plants:false});1");
  await ev("SET.ready().then(()=>1)");}catch(e){await close();throw e;}
  // is the graphics process still the one it began with, and has it refused nothing?
  const well=async()=>{const e=await ev("window.__lost||gl.isContextLost()?-1:gl.getError()");if(e===-1)cry('the graphics process has died');else if(e===0x505)cry('the graphics memory is full');else if(e)log('GL error '+e);if(lost)throw lost;return true;};
  const whole=(f,d)=>{fs.mkdirSync(path.dirname(path.resolve(f)),{recursive:true});fs.writeFileSync(f+'.new',d);fs.renameSync(f+'.new',f);return f;};
  return {page:p,ev,well,W,H,save:async f=>{const d=Buffer.from(await ev('SET.png()',600000),'base64');if(d.length<200||d.toString('latin1',1,4)!=='PNG'||!d.includes('IEND',d.length-12,'latin1'))throw Error('no picture to save');return whole(f,d);},
    saveTake:async f=>whole(f,Buffer.from(await ev('SET.save()'),'base64')),loadTake:async f=>JSON.parse(await safe(p.evaluate(t=>window.__ev('SET.take('+JSON.stringify(t)+').then(r=>JSON.stringify(r))'),fs.readFileSync(f).toString('base64')))),
    // megabytes: the graphics process, the page
    memory:()=>{const o={gpu:0,page:0};for(const q of under(pid))try{const c=fs.readFileSync('/proc/'+q+'/cmdline','utf8'),s=fs.readFileSync('/proc/'+q+'/status','utf8'),n=k=>+(s.match(RegExp(k+':\\s+(\\d+)'))||[0,0])[1]/1024,k=c.includes('gpu-process')?'gpu':c.includes('--type=renderer')?'page':0;if(k)o[k]+=Math.round(n('VmRSS')+n('VmSwap'));}catch(e){}return o;},close,pid};};
if(require.main===module&&process.argv[2]==='serve')(async()=>{const [,,,port=7020,W=960,H=432]=process.argv,LOG=[];let up=false;const log=s=>{LOG.push(s);if(!up)console.log(s);};/* (what goes wrong while it opens is said at once) */let f=await exports.open({W:+W,H:+H,log});
  http.createServer((q,r)=>{let d='';q.on('data',x=>d+=x);q.on('end',async()=>{const t=Date.now(),a=decodeURIComponent((q.url.split('?')[1]||'').split('&')[0]);let o;
    try{if(d.trim()==='reload'){await f.close();f=await exports.open({W:+W,H:+H,log});o='open';}else o=await f.ev(d);if(a)await f.save(a);o=typeof o==='string'?o:JSON.stringify(o);}catch(e){o='FAIL '+String(e).slice(0,900);}
    r.end(o+'\n['+((Date.now()-t)/1000).toFixed(1)+' s] '+LOG.splice(0).join('\n')+'\n');});}).listen(+port,'127.0.0.1');up=true;console.log('ready '+LOG.splice(0).join('\n'));})().catch(e=>{console.log('FAIL',e);process.exit(1);});
