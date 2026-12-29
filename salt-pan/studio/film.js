// SALT PAN, the film set. Opens the game without a screen at Ultra and gives a hand on it. See STUDIO.md.
//   const {open}=require('./film');  const f=await open({W:1920,H:864});   await f.ev('js in the game');   await f.save('a.png');   await f.saveTake('a.take');  (another process: await f.loadTake('a.take'))   await f.close();
//   open({models:false}) or NO_MODELS=1: the game's own truck and plants, a minute less to open and a third of the memory (SET.film={truck:true,plants:true} brings the film's in later, with the next SET.open)
//   node film.js serve 7020 [W] [H]      keeps a set open; curl -s --noproxy '*' --data-binary 'js' 'http://127.0.0.1:7020/?/tmp/a.png' runs js and saves the picture; 'reload' opens it anew
const fs=require('fs'),path=require('path'),http=require('http'),cp=require('child_process');let chromium;try{({chromium}=require('playwright'));}catch(e){({chromium}=require('/opt/node22/lib/node_modules/playwright'));}
const HERE=__dirname,PAGE=process.env.SET_PAGE||path.join(HERE,'out/set.html'),wait=ms=>new Promise(r=>setTimeout(r,ms));
exports.build=()=>{const o=cp.execFileSync('python3',[path.join(HERE,'../build/build.py'),'--studio'],{encoding:'utf8'});return o.trim().split('\n').pop();};
exports.open=async({W=1920,H=864,quality='ultra',models=!process.env.NO_MODELS,log=()=>{},page=PAGE}={})=>{
  if(!fs.existsSync(page))log(exports.build());
  const mesa=['/usr/lib/x86_64-linux-gnu/','/usr/lib64/'].some(d=>fs.existsSync(d+'libEGL_mesa.so.0'))&&!process.env.NO_MESA;if(!mesa)log('slow renderer: apt-get install -y libegl1 libgles2 libegl-mesa0 libgl1-mesa-dri makes this five times faster');
  const env=Object.assign({},process.env,mesa?{LIBGL_ALWAYS_SOFTWARE:'1',GALLIUM_DRIVER:'llvmpipe',EGL_PLATFORM:'surfaceless'}:{});
  const b=await chromium.launch({env,args:[...(mesa?['--use-gl=angle','--use-angle=gl-egl']:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']),'--ignore-gpu-blocklist','--disable-gpu-watchdog','--js-flags=--max-old-space-size=4096']});
  const c=await b.newContext({viewport:{width:960,height:432},deviceScaleFactor:1}),p=await c.newPage();p.setDefaultTimeout(3600000);let bad=0;
  p.on('pageerror',e=>{bad++;log('PAGE ERROR '+(e.stack||String(e)).slice(0,700));});p.on('console',m=>{if(m.type()==='error')log('console: '+m.text().slice(0,700));});
  // SET.file('models/truck-body.spm.gz') in the game: any file of this folder
  await p.route('https://set.files/**',q=>{const f=path.normalize(path.join(HERE,decodeURIComponent(new URL(q.request().url()).pathname)));if(!f.startsWith(HERE)||!fs.existsSync(f))return q.fulfill({status:404,headers:{'access-control-allow-origin':'*'},body:''});return q.fulfill({status:200,headers:{'access-control-allow-origin':'*'},contentType:'application/octet-stream',path:f});});
  const ev=s=>p.evaluate(s=>window.__ev(s),s);
  await p.goto('file://'+path.resolve(page)+'?quality='+quality,{waitUntil:'commit'});let ok=false;
  for(let i=0;i<600&&!ok;i++){await wait(500);try{ok=await p.evaluate(()=>!!window.__game&&!!__game.BOOT.photos&&__ml.MLS.prep>=2);}catch(e){}if(bad&&i>60)break;}if(!ok){await b.close();throw Error('the game did not start');}
  await p.evaluate(()=>document.getElementById('mlGo').click());await wait(1500);
  for(let i=0;i<300;i++){try{if(await p.evaluate(()=>{const l=__ml.land();return !!(l.soil&&l.at)||!!l.no;}))break;}catch(e){}await wait(500);}
  await ev("GAME.hold=true;SET.file=f=>fetch('https://set.files/'+f).then(r=>{if(!r.ok)throw Error('no file '+f);return r.arrayBuffer();});SET.WH=["+W+","+H+"];1");
  if(!models)await ev("SET.film&&(SET.film={truck:false,plants:false});1");
  await ev("SET.ready().then(()=>1)");
  return {page:p,ev,W,H,save:async f=>{const s=await ev('SET.png()');fs.mkdirSync(path.dirname(path.resolve(f)),{recursive:true});fs.writeFileSync(f,Buffer.from(s,'base64'));return f;},saveTake:async f=>{fs.mkdirSync(path.dirname(path.resolve(f)),{recursive:true});fs.writeFileSync(f,Buffer.from(await ev('SET.save()'),'base64'));return f;},loadTake:async f=>JSON.parse(await p.evaluate(t=>window.__ev('SET.take('+JSON.stringify(t)+').then(r=>JSON.stringify(r))'),fs.readFileSync(f).toString('base64'))),close:()=>b.close(),pid:b.process?b.process()?.pid:0};};
if(require.main===module&&process.argv[2]==='serve')(async()=>{const [,,,port=7020,W=960,H=432]=process.argv,LOG=[];let up=false;const log=s=>{LOG.push(s);if(!up)console.log(s);};/* (what goes wrong while it opens is said at once) */let f=await exports.open({W:+W,H:+H,log});
  http.createServer((q,r)=>{let d='';q.on('data',x=>d+=x);q.on('end',async()=>{const t=Date.now(),a=decodeURIComponent((q.url.split('?')[1]||'').split('&')[0]);let o;
    try{if(d.trim()==='reload'){await f.close();f=await exports.open({W:+W,H:+H,log});o='open';}else o=await f.ev(d);if(a)await f.save(a);o=typeof o==='string'?o:JSON.stringify(o);}catch(e){o='FAIL '+String(e).slice(0,900);}
    r.end(o+'\n['+((Date.now()-t)/1000).toFixed(1)+' s] '+LOG.splice(0).join('\n')+'\n');});}).listen(+port,'127.0.0.1');up=true;console.log('ready '+LOG.splice(0).join('\n'));})().catch(e=>{console.log('FAIL',e);process.exit(1);});
