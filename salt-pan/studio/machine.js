// SALT PAN, the film set: whatever differs from one computer to the next stands in this file, and nowhere else in the studio. Linux without a graphics card, and Windows 11 with one.
//   launch({W,H,log,probe}) -> {browser, how, mark, pid}     opens a browser that can draw. how = {channel, head, angle, renderer, units:{MAX_...}}
//       Linux: Playwright's own Chromium on Mesa's software drawing, as always. (how.renderer is only filled in there when probe is asked for; film.js fills it in later from the game's own picture)
//       Windows: tries one way after the other and keeps the first that draws on the NVIDIA card and offers 32 textures to a shader: Chrome, then Edge, then Playwright's own; hidden first,
//       then in a window; OpenGL, then Vulkan, then Direct3D 11 (that one has 16 textures and no more). Without an NVIDIA card another real one will do. Drawing by software only with ALLOW_SOFTWARE=1.
//       The way that worked is written into machine.json, so the next opening is direct. Delete that file to have it searched anew.
//       FILM_BROWSER (chrome, msedge, chromium or the path of an .exe), FILM_HEAD (hidden or window) and FILM_ANGLE (gl, vulkan, d3d11 ...) in the environment go before all that, on Linux too
//   python() -> [command, ...first arguments]   the Python there is (the one that has numpy and pillow, if there are several); null if there is none.  pyenv: the environment to start it with
//   running(pid) says(pid) under(pid) born(mark) memory(pid) stop(pid)     about processes. rename(a,b): over a file that another program looks at just now.  card(): what the NVIDIA card says of itself
const fs=require('fs'),path=require('path'),os=require('os'),cp=require('child_process');
const WIN=process.platform==='win32',HERE=__dirname,NEED=+(process.env.FILM_UNITS||32),NOTE=process.env.FILM_MACHINE||path.join(HERE,'machine.json');
const wait=ms=>new Promise(r=>setTimeout(r,ms)),nap=ms=>Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,ms);
exports.windows=WIN;

/* ---------- Playwright: node looks for it from this folder upwards, so node_modules may lie beside salt-pan ---------- */
exports.playwright=()=>{const L=['playwright','playwright-core','/opt/node22/lib/node_modules/playwright'];for(const n of L)try{return require(n).chromium;}catch(e){if(e.code!=='MODULE_NOT_FOUND')throw e;}
  throw Error('Playwright is missing. It should lie in '+path.join(HERE,'..','..','node_modules','playwright-core')+' ; if it does not: go to '+path.join(HERE,'..','..')+' and type  npm install playwright-core@1.63.0');};

/* ---------- processes ---------- */
/* (Windows has no /proc. PowerShell tells the same, but takes a second for it: it is asked when a set opens or closes and once a minute in between, never for a picture. No double quotes in what it is told: they get lost on the way) */
const SYS=process.env.SystemRoot||'C:\\Windows',POWER=path.join(SYS,'System32','WindowsPowerShell','v1.0','powershell.exe'),HOW=s=>['-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-Command',"$ProgressPreference='SilentlyContinue';[Console]::OutputEncoding=[Text.Encoding]::UTF8;"+s];
const quiet={encoding:'utf8',windowsHide:true,maxBuffer:1<<28,timeout:30000,stdio:['ignore','pipe','ignore']};
exports.power=s=>{try{return cp.execFileSync(POWER,HOW(s),quiet).trim();}catch(e){return '';}};
/* (a line for each, tabs between: number, parent, bytes, when it began, its words) */
const ALL="Get-CimInstance Win32_Process -Property ProcessId,ParentProcessId,CommandLine,PrivatePageCount,CreationDate|ForEach-Object{[string]$_.ProcessId+[char]9+$_.ParentProcessId+[char]9+$_.PrivatePageCount+[char]9+$_.CreationDate.Ticks+[char]9+($_.CommandLine -replace '\\s',' ')}";
const table=s=>String(s).split(/\r?\n/).map(l=>l.split('\t')).filter(q=>q.length>4).map(([pid,up,bytes,born,...cmd])=>({pid:+pid,up:+up,cmd:cmd.join(' '),MB:bytes/1048576,born}));
const list=()=>table(exports.power(ALL));
/* a process and all that came out of it. (a number is used again after a while: a child is never older than its parent) */
const tree=(L,q)=>{const o=L.filter(p=>p.pid===q);for(let i=0;i<o.length;i++)o.push(...L.filter(p=>p.up===o[i].pid&&p.pid!==p.up&&(p.born.length>o[i].born.length||p.born.length===o[i].born.length&&p.born>=o[i].born)&&!o.includes(p)));return o;};
exports.running=p=>{try{process.kill(p,0);return WIN||!/\) Z/.test(fs.readFileSync('/proc/'+p+'/stat','utf8'));}catch(e){return WIN&&e.code==='EPERM';}};
/* the words a process was started with */
exports.says=p=>{if(!exports.running(p))return '';try{return WIN?(list().find(q=>q.pid===p)||{cmd:''}).cmd:fs.readFileSync('/proc/'+p+'/cmdline','utf8');}catch(e){return '';}};
/* the browser's own process, known by a word that only this set was started with; and all that came out of it */
exports.born=m=>{if(WIN)return (list().find(p=>p.cmd.includes('--film-set='+m)&&!p.cmd.includes('--type='))||{pid:0}).pid;
  for(const p of fs.readdirSync('/proc'))if(/^\d+$/.test(p))try{const c=fs.readFileSync('/proc/'+p+'/cmdline','utf8');if(c.includes('--film-set='+m)&&!c.includes('--type='))return +p;}catch(e){}return 0;};
exports.under=q=>{if(!q)return [];if(WIN){const L=tree(list(),q);for(const p of L)met.set(p.pid,p.born);return L.length?L.map(p=>p.pid):[q];}
  const kin={},L=[q];try{for(const p of fs.readdirSync('/proc'))if(/^\d+$/.test(p))try{const s=fs.readFileSync('/proc/'+p+'/stat','utf8'),pp=+s.slice(s.lastIndexOf(')')+4).split(' ')[0];(kin[pp]||(kin[pp]=[])).push(+p);}catch(e){}}catch(e){}for(let i=0;i<L.length;i++)L.push(...(kin[L[i]]||[]));return L;};
/* (on Windows only if it is still the one that under() met) */
const met=new Map();
exports.stop=p=>{if(WIN&&met.has(p)){const q=list().find(q=>q.pid===p);if(q&&q.born!==met.get(p))return;}try{process.kill(p,'SIGKILL');}catch(e){}};
/* megabytes: the graphics process, the page; on Windows also what is taken of the card's memory, by whomever, and how much it has. There the answer is the one of a minute ago, and asking makes the next one */
const mem={gpu:0,page:0,card:0,of:0};let asked=0;
const share=L=>{const o={gpu:0,page:0};for(const p of L){const k=p.cmd.includes('gpu-process')?'gpu':p.cmd.includes('--type=renderer')?'page':0;if(k)o[k]+=Math.round(p.MB);}return o;};
exports.memory=q=>{if(WIN){if(q&&Date.now()-asked>30000){asked=Date.now();cp.execFile(POWER,HOW(ALL),quiet,(e,s)=>{if(!e)Object.assign(mem,share(tree(table(s),q)));});cp.execFile(SMI(),ASK,quiet,(e,s)=>{const c=!e&&smi(s);if(c)Object.assign(mem,{card:c.used,of:c.total});});}return Object.assign({},mem);}
  const L=[];for(const p of exports.under(q))try{const c=fs.readFileSync('/proc/'+p+'/cmdline','utf8'),s=fs.readFileSync('/proc/'+p+'/status','utf8'),n=k=>+(s.match(RegExp(k+':\\s+(\\d+)'))||[0,0])[1]/1024;L.push({cmd:c,MB:n('VmRSS')+n('VmSwap')});}catch(e){}return share(L);};
/* what the driver of an NVIDIA card says: {name,driver,total,used,busy}, megabytes and percent. null without one */
const ASK=['--query-gpu=name,driver_version,memory.total,memory.used,utilization.gpu','--format=csv,noheader,nounits'];
const SMI=()=>WIN?[path.join(SYS,'System32','nvidia-smi.exe'),path.join(process.env.ProgramFiles||'C:\\Program Files','NVIDIA Corporation','NVSMI','nvidia-smi.exe')].find(f=>fs.existsSync(f))||'nvidia-smi':'nvidia-smi';
const smi=s=>{const q=String(s).trim().split('\n')[0].split(',').map(x=>x.trim());return q.length>4?{name:q[0],driver:q[1],total:+q[2]||0,used:+q[3]||0,busy:+q[4]||0}:null;};
exports.card=()=>{try{return smi(cp.execFileSync(SMI(),ASK,quiet));}catch(e){return null;}};
/* the same every two seconds, as long as something is drawn: stop() gives {used: the most, busy: the middle one} */
exports.watch=()=>{const L=[];let c=null,rest='';try{c=cp.spawn(SMI(),[...ASK,'-l','2'],{windowsHide:true,stdio:['ignore','pipe','ignore']});c.on('error',()=>{});c.stdout.on('data',d=>{const s=(rest+d).split('\n');rest=s.pop();for(const l of s){const q=smi(l);if(q)L.push(q);}});}catch(e){}
  return {stop:()=>{try{c.kill();}catch(e){}if(!L.length)return null;return {used:Math.max(...L.map(q=>q.used)),total:L[0].total,busy:L.map(q=>q.busy).sort((a,b)=>a-b)[L.length>>1]};}};};
/* the computer does not fall asleep while this process lives (the screen may; and closing the lid is another matter). Nothing in its settings is changed */
exports.awake=()=>{if(!WIN)return;try{const c=cp.spawn(POWER,HOW("$k=Add-Type -PassThru -Name Awake -Namespace Film -MemberDefinition ('[DllImport('+[char]34+'kernel32.dll'+[char]34+')]public static extern uint SetThreadExecutionState(uint f);');[void]$k::SetThreadExecutionState([uint32]2147483649);Wait-Process -Id "+process.pid),{windowsHide:true,stdio:'ignore'});c.on('error',()=>{});c.unref();}catch(e){}};

/* ---------- files ---------- */
/* Windows does not let a file be replaced while another program has it open (a virus scanner has every new file open for a moment): it is tried for some seconds */
exports.rename=(a,b)=>{for(let i=0;;i++)try{return fs.renameSync(a,b);}catch(e){if(!WIN||i>40||!['EPERM','EACCES','EBUSY'].includes(e.code))throw e;nap(25+i*10);}};

/* ---------- Python ---------- */
exports.pyenv=Object.assign({},process.env,{PYTHONUTF8:'1'});
let py;
exports.python=(again=false)=>{if(py!==undefined&&!again)return py;const L=[];if(process.env.FILM_PYTHON)L.push([process.env.FILM_PYTHON]);
  if(WIN){L.push(['python'],['py','-3'],['python3']);/* (just installed: a window that was open before does not know the way to it yet) */
    for(const d of [path.join(process.env.LOCALAPPDATA||'','Programs','Python'),process.env.ProgramFiles||'C:\\Program Files'])try{for(const f of fs.readdirSync(d).filter(f=>/^Python3\d+/.test(f)).sort().reverse())L.push([path.join(d,f,'python.exe')]);}catch(e){}}
  else L.push(['python3'],['python']);
  /* (Windows has a python.exe that is none and only opens the shop: so each has to work something out) */let first=null;
  for(const c of L)try{const o=cp.execFileSync(c[0],[...c.slice(1),'-c',"import sys,importlib.util as u;print('py',sys.version_info[0]*100+sys.version_info[1],*[int(u.find_spec(m) is not None) for m in ('numpy','PIL')])"],Object.assign({},quiet,{env:exports.pyenv})).match(/py (\d+) (\d) (\d)/);
    if(!o||+o[1]<308)continue;if(o[2]==='1'&&o[3]==='1')return py=c;first=first||c;}catch(e){}
  return py=first;};

/* ---------- the browser ---------- */
const mark=()=>Math.random().toString(36).slice(2)+process.pid,SOFT=/swiftshader|llvmpipe|softpipe|basic render|software|warp/i,CARD=/nvidia|geforce|quadro/i;
exports.soft=r=>!r||SOFT.test(r);exports.nvidia=r=>CARD.test(r||'')&&!SOFT.test(r);
const NUM=['MAX_TEXTURE_IMAGE_UNITS','MAX_COMBINED_TEXTURE_IMAGE_UNITS','MAX_VERTEX_TEXTURE_IMAGE_UNITS','MAX_FRAGMENT_UNIFORM_VECTORS','MAX_VERTEX_UNIFORM_VECTORS','MAX_VARYING_VECTORS','MAX_DRAW_BUFFERS','MAX_COLOR_ATTACHMENTS','MAX_SAMPLES','MAX_TEXTURE_SIZE','MAX_ARRAY_TEXTURE_LAYERS','MAX_3D_TEXTURE_SIZE','MAX_UNIFORM_BLOCK_SIZE'];
/* what draws in this page. (gl: the game's own, if there is one already) */
const look=N=>{const gl=window.__filmgl||document.createElement('canvas').getContext('webgl2',{powerPreference:'high-performance',antialias:false,alpha:false,depth:false});if(!gl)return {renderer:'',units:{},agent:navigator.userAgent};const x=gl.getExtension('WEBGL_debug_renderer_info'),units={};for(const k of N)units[k]=gl.getParameter(gl[k]);
  const r={renderer:String(gl.getParameter(x?x.UNMASKED_RENDERER_WEBGL:gl.RENDERER)),units,agent:navigator.userAgent};if(!window.__filmgl){const l=gl.getExtension('WEBGL_lose_context');if(l)l.loseContext();}return r;};
exports.look=(p,ms=60000)=>Promise.race([p.evaluate(look,NUM),wait(ms).then(()=>{throw Error('no answer');})]);
const probe=async b=>{const c=await b.newContext(),p=await c.newPage();try{return await exports.look(p,30000);}finally{await Promise.race([c.close().catch(()=>{}),wait(5000)]);}};
const FLAGS=m=>['--film-set='+m],MORE=['--ignore-gpu-blocklist','--disable-gpu-watchdog','--js-flags=--max-old-space-size=4096'];
/* (the first line: which of two cards. The second: a window that is covered, or none at all, works as fast as one in front) */
const REAL=['--mute-audio','--force_high_performance_gpu','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding'];
/* one way of opening it. A laptop with two cards: SHIM_MCCOMPAT is what the driver's own "run with the NVIDIA processor" sets for a program that draws with OpenGL */
async function way(w,ms=45000){const m=mark(),own=w.channel==='chromium',file=/[\\/]|\.exe$/i.test(w.channel);
  const b=await exports.playwright().launch({headless:w.head!=='window',timeout:ms,...(file?{executablePath:w.channel}:own&&!WIN?{}:{channel:w.channel}),env:Object.assign({},process.env,WIN?{SHIM_MCCOMPAT:'0x800000001'}:{}),
    args:[...FLAGS(m),'--use-gl=angle','--use-angle='+w.angle,...MORE,...REAL,...(w.angle==='swiftshader'?['--enable-unsafe-swiftshader']:[]),...(w.head==='window'?['--window-size=980,560','--window-position=40,40']:[])]});
  try{const q=await probe(b);return {browser:b,mark:m,how:Object.assign({},w,{renderer:q.renderer,units:q.units,version:b.version()||(/Chrome\/([\d.]+)/.exec(q.agent)||[])[1]})};}catch(e){await Promise.race([b.close().catch(()=>{}),wait(8000)]);const p=exports.born(m);if(p)for(const q of exports.under(p))exports.stop(q);throw e;}}
/* 5: the NVIDIA card with all the textures the film's shaders ask for, 4: with fewer, 3 and 2: another real card, 1: by software */
const worth=h=>exports.soft(h.renderer)?1:(exports.nvidia(h.renderer)?4:2)+(h.units.MAX_TEXTURE_IMAGE_UNITS>=NEED?1:0);
exports.enough=h=>!!h&&(h.units||{}).MAX_TEXTURE_IMAGE_UNITS>=NEED;exports.need=NEED;
const short=e=>String(e&&e.message||e).replace(/\x1b\[\d+m/g,'').split('\n')[0].slice(0,160),NAME={hidden:'hidden',window:'in a window'};
exports.tell=h=>`${path.basename(h.channel||'')} ${NAME[h.head]||h.head||''}, ${h.angle}`;
async function search(log){const E=process.env,soft=E.ALLOW_SOFTWARE==='1',said=[],kept=(()=>{try{const k=JSON.parse(fs.readFileSync(NOTE,'utf8'));return k.computer===os.hostname()&&k.how;}catch(e){return null;}})();
  const heads=E.FILM_HEAD?[/window|headed/.test(E.FILM_HEAD)?'window':'hidden']:['hidden','window'],angles=E.FILM_ANGLE?[E.FILM_ANGLE]:['gl','vulkan','d3d11',...(soft?['swiftshader']:[])],names=E.FILM_BROWSER?[E.FILM_BROWSER]:WIN?['chrome','msedge','chromium']:['chromium'];
  const fits=k=>k&&heads.includes(k.head)&&angles.includes(k.angle)&&names.includes(k.channel);
  if(fits(kept))try{const r=await way(kept);if(worth(r.how)>=worth(kept)&&(soft||!exports.soft(r.how.renderer)))return r;await r.browser.close();log('the way that worked last time gives another card now: '+r.how.renderer+'. Looking for the best way again');}catch(e){log('the way that worked last time does not open any more: '+short(e)+'. Looking for another');}
  const nv=exports.card()||(WIN&&CARD.test(exports.power('(Get-CimInstance Win32_VideoController).Name'))),good=nv?5:3;let best=null;const gone=new Set();
  const keep=h=>{if(E.FILM_HEAD||E.FILM_ANGLE||E.FILM_BROWSER)return;/* (tried once by hand is not kept) */try{fs.writeFileSync(NOTE,JSON.stringify({computer:os.hostname(),how:h},null,1));}catch(e){}};
  for(const channel of names)for(const head of heads)for(const angle of angles){if(gone.has(channel))continue;const w={channel,head,angle};let r;
      try{r=await way(w);}catch(e){const s=short(e);if(/is not found|doesn't exist|is not supported|ENOENT/i.test(s)){gone.add(channel);said.push(channel+': not on this computer');log(said[said.length-1]);}else{said.push(exports.tell(w)+': '+s);log(said[said.length-1]);}continue;}
      const v=worth(r.how);said.push(`${exports.tell(w)}: ${r.how.renderer||'no WebGL2'}, ${r.how.units.MAX_TEXTURE_IMAGE_UNITS||0} textures`);log(said[said.length-1]);
      if(v>=good){keep(r.how);return r;}if((v>1||soft)&&(!best||v>best.v))best={v,w};await Promise.race([r.browser.close().catch(()=>{}),wait(10000)]);}
  if(!best)throw Error((nv?'this computer has an NVIDIA card, but no browser draws with it':'no browser here draws with a graphics card')+'. What was tried:\n  '+said.join('\n  ')+'\n'+(WIN?'What helps most: Windows Settings, System, Display, Graphics: add Google Chrome, Options, "High performance"; the newest driver of the card; then try again. ':'')+'ALLOW_SOFTWARE=1 draws without a card, some hundred times slower.');
  const r=await way(best.w);keep(r.how);return r;}
exports.launch=async({W=1920,H=804,log=()=>{},probe:ask=false}={})=>{const E=process.env;
  if(WIN||process.platform==='darwin'||E.FILM_ANGLE||E.FILM_BROWSER||E.FILM_HEAD){const r=await search(log);let pid=0;try{pid=r.browser._connection.toImpl(r.browser).options.browserProcess.process.pid||0;}catch(e){}r.pid=pid||exports.born(r.mark);return r;}
  const mesa=['/usr/lib/x86_64-linux-gnu/','/usr/lib64/'].some(d=>fs.existsSync(d+'libEGL_mesa.so.0'))&&!E.NO_MESA;if(!mesa)log('slow renderer: apt-get install -y libegl1 libgles2 libegl-mesa0 libgl1-mesa-dri makes this five times faster');
  const env=Object.assign({},E,mesa?{LIBGL_ALWAYS_SOFTWARE:'1',GALLIUM_DRIVER:'llvmpipe',EGL_PLATFORM:'surfaceless'}:{}),me=mark();
  const b=await exports.playwright().launch({env,args:[...FLAGS(me),...(mesa?['--use-gl=angle','--use-angle=gl-egl']:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']),...MORE]}),how={channel:'chromium',head:'hidden',angle:mesa?'gl-egl':'swiftshader',renderer:'',units:{},version:b.version()};
  if(ask){const q=await probe(b);Object.assign(how,{renderer:q.renderer,units:q.units});}return {browser:b,how,mark:me,pid:exports.born(me)};};
