// Keeps SALT PAN open without a screen, for trying things and taking pictures (opening takes most of a minute, a picture seconds).
//   node set.js 7010 [page] [W] [H] [quality] [phone]        page: ../build/test.html unless named
//   curl -s --noproxy '*' --data-binary 'js in the game' 'http://127.0.0.1:7010/'            answers with what the js returns (a promise is waited for)
//   curl -s --noproxy '*' --data-binary 'SHOT.go({...})' 'http://127.0.0.1:7010/?/tmp/a.jpg'  then saves the picture there (add &ui=1 to keep the buttons)
//   'reload' as the js opens the page again (after a new build)
const http=require('http'),fs=require('fs'),path=require('path');let chromium;try{({chromium}=require('playwright'));}catch(e){({chromium}=require('/opt/node22/lib/node_modules/playwright'));}
const [,,port=7010,page=path.join(__dirname,'../build/test.html'),W=1280,H=576,quality='high',phone='']=process.argv;const LOG=[];
const KIT=()=>fs.readFileSync(path.join(__dirname,'shot.js'),'utf8');
(async()=>{
  const mesa=fs.existsSync('/usr/lib/x86_64-linux-gnu/libEGL_mesa.so.0')&&!process.env.NO_MESA;
  const env=Object.assign({},process.env,mesa?{LIBGL_ALWAYS_SOFTWARE:'1',GALLIUM_DRIVER:'llvmpipe',EGL_PLATFORM:'surfaceless'}:{});
  const b=await chromium.launch({env,args:[...(mesa?['--use-gl=angle','--use-angle=gl-egl']:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']),'--ignore-gpu-blocklist','--disable-gpu-watchdog']});
  const c=await b.newContext({viewport:{width:+W,height:+H},deviceScaleFactor:phone?2:1,isMobile:!!phone,hasTouch:!!phone});let p=null;
  const ev=s=>p.evaluate(s=>window.__ev(s),s),wait=ms=>new Promise(r=>setTimeout(r,ms));
  const open=async()=>{const t0=Date.now();if(p)await p.close();p=await c.newPage();p.setDefaultTimeout(600000);
    p.on('pageerror',e=>LOG.push('PAGE ERROR '+String(e).slice(0,700)));p.on('console',m=>{if(m.type()==='error'||/shader|program/i.test(m.text()))LOG.push('console: '+m.text().slice(0,900));});
    await p.goto('file://'+path.resolve(page)+(quality?'?quality='+quality:''),{waitUntil:'commit'});let ok=0;
    for(let i=0;i<360&&!ok;i++){await wait(500);try{ok=await p.evaluate(()=>!!window.__game&&!!__game.BOOT.photos&&__ml.MLS.prep>=2);}catch(e){}if(LOG.some(l=>l.startsWith('PAGE ERROR'))&&i>30)break;}
    if(!ok)return 'DID NOT START '+LOG.splice(0).join('\n');
    if(!process.env.TITLE){await p.evaluate(()=>document.getElementById('mlGo').click());await wait(1500);
    for(let i=0;i<240;i++){try{if(await p.evaluate(()=>{const l=__ml.land();return !!(l.soil&&l.at)||!!l.no;}))break;}catch(e){}await wait(500);}}
    await ev('__dyb.GAME.hold=true;'+KIT()+';1');return 'open '+((Date.now()-t0)/1000).toFixed(0)+' s, '+(mesa?'mesa':'chrome');};
  console.log(await open());
  http.createServer((q,r)=>{let d='';q.on('data',x=>d+=x);q.on('end',async()=>{const t=Date.now(),a=q.url.split('?')[1]||'',f=decodeURIComponent(a.split('&')[0]);let o;
    try{o=d.trim()==='reload'?await open():await ev(d);if(f){await p.screenshot({path:f,type:f.endsWith('.png')?'png':'jpeg',...(f.endsWith('.png')?{}:{quality:90})});}o=typeof o==='string'?o:JSON.stringify(o);}catch(e){o='FAIL '+String(e).slice(0,1500);}
    r.end(o+'\n['+((Date.now()-t)/1000).toFixed(1)+' s] '+LOG.splice(0).join('\n')+'\n');});}).listen(+port,'127.0.0.1');console.log('ready');
})().catch(e=>{console.log('FAIL',e);process.exit(1);});
