// SALT PAN, the film set. Opens the game without a screen at Ultra and gives a hand on it. See STUDIO.md.
//   const {open}=require('./film');  const f=await open({W:1920,H:864});   await f.ev('js in the game');   await f.save('a.png');   await f.saveTake('a.take');  (another process: await f.loadTake('a.take'))   await f.close();
//   Every hand on it may fail: when the page crashes, the graphics process dies or a job takes longer than it may (f.ev(js,ms)), it throws an error that begins with LOST. Then f.close() clears away what this set started, and only that
//   open({models:false}) or NO_MODELS=1: the game's own truck and plants, a minute less to open and a third of the memory (SET.film={truck:true,plants:true} brings the film's in later, with the next SET.open)
//   node film.js serve 7020 [W] [H]      keeps a set open. In another window:  node film.js ask 7020 "js" [a.png]  runs js (or what stands in a file js.txt) and saves the picture; the word reload opens it anew
//                                        (the same by hand, on Linux: curl -s --noproxy '*' --data-binary 'js' 'http://127.0.0.1:7020/?/tmp/a.png')
// Which browser and which graphics card, and all that is different on Windows: machine.js
const fs=require('fs'),path=require('path'),http=require('http'),cp=require('child_process'),zlib=require('zlib'),{pathToFileURL}=require('url'),M=require('./machine');
const HERE=__dirname,PAGE=process.env.SET_PAGE||path.join(HERE,'out/set.html'),wait=ms=>new Promise(r=>setTimeout(r,ms));
exports.build=()=>{const py=M.python();if(!py)throw Error('Python is missing: the set is put together with it');const o=cp.execFileSync(py[0],[...py.slice(1),path.join(HERE,'../build/build.py'),'--studio'],{encoding:'utf8',env:M.pyenv});return o.trim().split('\n').pop().trim();};
/* the way the truck went, out of the file of a drive (src/takes_file.js): x, z and where it looks, step after step */
const way=f=>{const u=zlib.inflateRawSync(fs.readFileSync(f).subarray(8)),n=u.readUInt32LE(0),q=JSON.parse(u.toString('utf8',8,8+n)).xy.b,at=(8+n+7&~7)+q[0];return new Float64Array(u.buffer.slice(u.byteOffset+at,u.byteOffset+at+q[1]));};
exports.open=async({W=1920,H=864,quality='ultra',models=!process.env.NO_MODELS,log=()=>{},page=PAGE}={})=>{
  if(!fs.existsSync(page))log(exports.build());
  const {browser:b,how,pid}=await M.launch({W,H,log});
  const c=await b.newContext({viewport:{width:960,height:432},deviceScaleFactor:1}),p=await c.newPage();p.setDefaultTimeout(0);let bad=0;
  // (a crash is told to whoever is waiting for an answer: else they would wait for ever)
  let lost=null,cry;const dead=new Promise((_,no)=>{cry=w=>{if(!lost){lost=Error('LOST: '+w);no(lost);}};});dead.catch(()=>{});p.on('crash',()=>cry('the page has crashed'));p.on('close',()=>cry('the page is gone'));b.on('disconnected',()=>cry('the browser is gone'));
  const safe=(q,ms)=>{let t=0;const L=[q,dead];if(ms)L.push(new Promise((_,no)=>{t=setTimeout(()=>{cry('no answer for '+Math.round(ms/1000)+' s');no(lost);},ms);}));return Promise.race(L).finally(()=>clearTimeout(t));};
  // the browser is asked to go; what is still there ten seconds later is stopped, by its number
  const close=async()=>{const L=pid?M.under(pid):[];await Promise.race([b.close().catch(()=>{}),wait(10000)]);for(const q of L)if(M.running(q))M.stop(q);};
  p.on('pageerror',e=>{bad++;log('PAGE ERROR '+(e.stack||String(e)).slice(0,700));});p.on('console',m=>{if(m.type()==='error')log('console: '+m.text().slice(0,700));});
  // SET.file('models/truck-body.spm.gz') in the game: any file of this folder
  await p.route('https://set.files/**',q=>{const f=path.normalize(path.join(HERE,decodeURIComponent(new URL(q.request().url()).pathname)));if(!f.startsWith(HERE)||!fs.existsSync(f))return q.fulfill({status:404,headers:{'access-control-allow-origin':'*'},body:''});return q.fulfill({status:200,headers:{'access-control-allow-origin':'*'},contentType:'application/octet-stream',path:f});});
  const ev=(s,ms)=>safe(p.evaluate(s=>window.__ev(s),s),ms);
  await p.goto(pathToFileURL(path.resolve(page)).href+'?quality='+quality,{waitUntil:'commit'});let ok=false;
  try{for(let i=0;i<600&&!ok;i++){if(lost)throw lost;await wait(500);try{ok=await p.evaluate(()=>!!window.__game&&!!__game.BOOT.photos&&__ml.MLS.prep>=2);}catch(e){}if(bad&&i>60)break;}if(!ok)throw Error('the game did not start');
  await p.evaluate(()=>document.getElementById('mlGo').click());await wait(1500);
  for(let i=0;i<300;i++){try{if(await p.evaluate(()=>{const l=__ml.land();return !!(l.soil&&l.at)||!!l.no;}))break;}catch(e){}await wait(500);}
  await ev("cv.addEventListener('webglcontextlost',()=>{window.__lost=1;});GAME.hold=true;SET.file=f=>fetch('https://set.files/'+f).then(r=>{if(!r.ok)throw Error('no file '+f);return r.arrayBuffer();});SET.WH=["+W+","+H+"];1");
  if(!models)await ev("SET.film&&(SET.film={truck:false,plants:false});1");
  await ev("SET.ready().then(()=>1)");}catch(e){await close();throw e;}
  // is the graphics process still the one it began with, and has it refused nothing?
  const well=async()=>{const e=await ev("window.__lost||gl.isContextLost()?-1:gl.getError()");if(e===-1)cry('the graphics process has died');else if(e===0x505)cry('the graphics memory is full');else if(e)log('GL error '+e);if(lost)throw lost;return true;};
  if(!how.renderer)try{await ev('window.__filmgl=gl;1');const q=await M.look(p);how.renderer=q.renderer;how.units=q.units;}catch(e){}
  const whole=(f,d)=>{fs.mkdirSync(path.dirname(path.resolve(f)),{recursive:true});fs.writeFileSync(f+'.new',d);M.rename(f+'.new',f);return f;};
  return {page:p,ev,well,W,H,how,save:async f=>{const d=Buffer.from(await ev('SET.png()',600000),'base64');if(d.length<200||d.toString('latin1',1,4)!=='PNG'||!d.includes('IEND',d.length-12,'latin1'))throw Error('no picture to save');return whole(f,d);},
    saveTake:async f=>whole(f,Buffer.from(await ev('SET.save()'),'base64')),
    /* a drive out of a file is driven once more from its hands, and every step is compared with the file. In another browser a sum may end in another last digit (on Windows Math.pow does, once in two thousand times), and then the truck comes out a little beside.
       slack: how many metres of that are let pass (0: none at all). Gives {seconds, off: the first step that was not the same to the last digit, beside: metres at the worst} */
    loadTake:async(f,{slack=0}={})=>{const r=JSON.parse(await safe(p.evaluate(t=>window.__ev('(async t=>{if(SET.on)SET.close();const r=await TAKES.load(t);if(r.ok&&r.off)r.xy=Array.from({length:r.n+1},(_,i)=>{const q=TAKES.path(i/r.n);return [q.x,q.z];});r.seconds=r.n/TAKES.hz;return JSON.stringify(r);})('+JSON.stringify(t)+')'),fs.readFileSync(f).toString('base64')))),was=r.xy&&way(f);
      const beside=was?Math.max(...r.xy.map(([x,z],i)=>Math.hypot(x-was[i*3],z-was[i*3+1]))):0;if(!r.ok||r.off&&!(beside<=slack))throw Error('the take did not come over: '+r.why+(was?', and up to '+beside.toFixed(3)+' m beside':''));return {seconds:r.seconds,off:r.off,beside};},

    // megabytes: the graphics process, the page
    memory:()=>M.memory(pid),close,pid};};
if(require.main===module&&process.argv[2]==='serve')(async()=>{const [,,,port=7020,W=960,H=432]=process.argv,LOG=[];let up=false;const log=s=>{LOG.push(s);if(!up)console.log(s);};/* (what goes wrong while it opens is said at once) */let f=await exports.open({W:+W,H:+H,log});
  http.createServer((q,r)=>{let d='';q.on('data',x=>d+=x);q.on('end',async()=>{const t=Date.now(),a=decodeURIComponent((q.url.split('?')[1]||'').split('&')[0]);let o;
    try{if(d.trim()==='reload'){await f.close();f=await exports.open({W:+W,H:+H,log});o='open';}else o=await f.ev(d);if(a)await f.save(a);o=typeof o==='string'?o:JSON.stringify(o);}catch(e){o='FAIL '+String(e).slice(0,900);}
    r.end(o+'\n['+((Date.now()-t)/1000).toFixed(1)+' s] '+LOG.splice(0).join('\n')+'\n');});}).listen(+port,'127.0.0.1');up=true;console.log('ready '+LOG.splice(0).join('\n'));})().catch(e=>{console.log('FAIL',e);process.exit(1);});
if(require.main===module&&process.argv[2]==='ask'){const [,,,port,js='1',pic='']=process.argv,body=/^[^\n]{1,250}$/.test(js)&&fs.existsSync(js)?fs.readFileSync(js):js;
  const q=http.request({host:'127.0.0.1',port:+port,method:'POST',path:'/'+(pic?'?'+encodeURIComponent(path.resolve(pic)):'')},r=>{r.setEncoding('utf8');r.on('data',d=>process.stdout.write(d));});q.on('error',e=>{console.log('no set answers at '+port+' ('+e.code+'). First, in a window of its own: node film.js serve '+port);process.exitCode=1;});q.end(body);}
