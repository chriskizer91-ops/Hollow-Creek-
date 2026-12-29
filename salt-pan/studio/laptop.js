// SALT PAN, the film studio on a laptop with a graphics card. Type it in the folder the zip was unpacked into (the one with salt-pan and example in it):
//   node salt-pan/studio/laptop.js check                    is everything there that a film needs, and which graphics card draws? Says what to do where something is missing
//   node salt-pan/studio/laptop.js test                     draws one picture of each of the five shots of FIRST LIGHT with this computer's graphics card, times it, and lays it beside the same picture drawn without one
//                                                           (out/gpu-test/result.txt and result.jpg, written anew after every shot: it may be stopped at any time)
//   node salt-pan/studio/laptop.js film                     which commands make a film
// options of test:  --shots sun,gone   only these (sun violet gone still blue)   --sub 16   pictures in one picture (only with 16 the two are drawn alike)
//   --software   lets check and test go on without a graphics card (the same as ALLOW_SOFTWARE=1 in the environment): ten minutes a shot
const fs=require('fs'),path=require('path'),os=require('os'),cp=require('child_process'),M=require('./machine');
const ROOT=path.resolve(__dirname,'..','..'),A=process.argv.slice(2),opt=(k,d)=>{const i=A.indexOf('--'+k);return i<0?d:A.splice(i,2)[1];};
const ONLY=opt('shots','').split(',').filter(Boolean),SUB=+opt('sub',16),LIKE=process.env.FILM_EXAMPLE||path.join(ROOT,'example'),OUT=path.resolve(opt('out',path.join(ROOT,'out','gpu-test')));
{const i=A.indexOf('--software');if(i>=0){A.splice(i,1);process.env.ALLOW_SOFTWARE='1';}}
const step=A[0]||'help',print=s=>console.log(s),leave=k=>process.stdout.write('',()=>process.exit(k)),SOFT_OK=process.env.ALLOW_SOFTWARE==='1',say=s=>print(new Date().toTimeString().slice(0,8)+'  '+s),rel=f=>{const r=path.relative(process.cwd(),f);return (r.startsWith('..')?f:r).split(path.sep).join('/');},cmd=s=>'node '+rel(__filename)+' '+s;
const long=s=>s<90?Math.round(s)+' seconds':s<5400?Math.round(s/60)+' minutes':(s/3600).toFixed(s<36000?1:0)+' hours',GB=b=>(b/1073741824).toFixed(0)+' GB';
const run=(a,o={})=>{const py=M.python();return cp.execFileSync(py[0],[...py.slice(1),...a],Object.assign({env:M.pyenv,encoding:'utf8',windowsHide:true},o));};

/* ---------- is everything there? ---------- */
let bad=0;const line=(k,s,...todo)=>{print((k+'          ').slice(0,10)+s);for(const t of todo)print('          '+t);if(k==='MISSING')bad++;};
function python(){const py=M.python(true),get='winget install -e --id Python.Python.3.12';
  if(!py){line('MISSING','Python 3 is not installed',...(M.windows?['Type this:  '+get,'then close this window, open a new one and type the check again']:['Type this:  apt-get install -y python3 python3-pip ffmpeg']));return false;}
  const call=py.map(x=>/ /.test(x)?'"'+x+'"':x).join(' ');let q;
  try{q=JSON.parse(run(['-'],{input:`import sys,json,shutil,importlib.util as u
o=dict(v='.'.join(map(str,sys.version_info[:3])),no=[p for m,p in (('numpy','numpy'),('PIL','pillow')) if u.find_spec(m) is None],ff=shutil.which('ffmpeg') or '')
if not o['ff']:
    try:
        import imageio_ffmpeg;o['ff']=imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:pass
print(json.dumps(o))`}));}catch(e){line('MISSING','Python does not work: '+String(e.message||e).slice(0,200),'Type this:  '+get);return false;}
  const no=[...q.no,...(q.ff?[]:['imageio-ffmpeg'])];if(no.length)line('MISSING',`Python ${q.v} is there, but not all it needs: ${no.join(', ')}`,'Type this:  '+call+' -m pip install numpy pillow imageio-ffmpeg');else line('OK',`Python ${q.v} with numpy and pillow; ffmpeg: ${q.ff}`);
  return !q.no.length;}
function models(can){const D=path.join(__dirname,'models'),kept=fs.readdirSync(D).filter(f=>f.endsWith('.spm.xz')).map(f=>f.slice(0,-3)),miss=()=>kept.filter(n=>!fs.existsSync(path.join(D,n+'.gz')));let m=miss();
  if(!kept.length&&!fs.readdirSync(D).some(f=>f.endsWith('.spm.gz')))return line('MISSING','the models of the film are not in '+rel(D),'Unpack the zip again, all of it');
  if(m.length&&can){print('          the models of the film are being unpacked, once (a minute or two) ...');try{run([path.join(__dirname,'tight.py'),'unpack',...m.map(n=>n.slice(0,-4))],{stdio:'inherit'});}catch(e){}m=miss();}
  if(m.length)line('MISSING',m.length+' models are not unpacked'+(can?'':' (that needs Python with numpy)'),'Type this:  '+(M.python()||['python']).join(' ')+' '+rel(path.join(__dirname,'tight.py'))+' unpack');else line('OK',kept.length+' models of the film are unpacked');}
function set(can){const f=process.env.SET_PAGE||path.join(__dirname,'out','set.html');if(!fs.existsSync(f)&&can)try{print('          the film set is being put together ...');require('./film').build();}catch(e){print('          '+String(e.stderr||e.message||e).slice(0,400));}
  if(fs.existsSync(f))line('OK','the film set is there ('+rel(f)+', '+(fs.statSync(f).size/1e6).toFixed(1)+' MB)');else line('MISSING','the film set is not put together yet','Type this:  '+(M.python()||['python']).join(' ')+' '+rel(path.resolve(__dirname,'../build/build.py'))+' --studio');}
/* which card draws, and in which way. The browser is opened for it and closed again */
async function card(tell){const c=M.card();if(tell&&c)line('OK',`${c.name}, driver ${c.driver}, ${(c.total/1024).toFixed(0)} GB of its own memory, ${(c.used/1024).toFixed(1)} of them in use now`);
  if(tell)print('          the browser is being tried ...');let r;try{r=await M.launch({probe:true,log:s=>{if(tell)print('          '+s);}});}catch(e){const s=String(e.message||e);line('MISSING','no graphics card draws for the film',...s.split('\n'));return null;}
  await Promise.race([r.browser.close().catch(()=>{}),new Promise(f=>setTimeout(f,10000))]);const h=r.how,soft=M.soft(h.renderer);
  if(soft)line(SOFT_OK?'NOTE':'MISSING','WebGL is drawn by the processor, not by a graphics card: '+h.renderer,...(SOFT_OK?[]:['A picture then takes minutes. Add  --software  if you want it all the same']));
  else if(tell||!M.enough(h)){line(M.nvidia(h.renderer)?'OK':'NOTE','WebGL is drawn by '+h.renderer,'('+M.tell(h)+', version '+h.version+(M.windows?'; kept in '+rel(path.join(__dirname,'machine.json')):'')+')');
    if(!M.nvidia(h.renderer))print('          That is not an NVIDIA card. If this computer has one: Windows Settings, System, Display, Graphics: add Google Chrome, Options, High performance; delete '+rel(path.join(__dirname,'machine.json'))+' and check again');}
  const n=h.units.MAX_TEXTURE_IMAGE_UNITS||0;if(n<M.need)line('MISSING',`this way of drawing gives a shader ${n} textures, the film needs ${M.need}`,...(M.windows?['Bring the driver of the card up to date (NVIDIA app, or nvidia.com), delete '+rel(path.join(__dirname,'machine.json'))+' and check again']:[]));else if(tell)line('OK',n+' textures for a shader (the film needs '+M.need+')');
  return !soft||SOFT_OK?h:null;}
async function check(){print('SALT PAN film studio: is everything there?   ('+os.type()+' '+os.release()+', '+os.arch()+')\n');
  const v=+process.versions.node.split('.')[0];if(v>=20)line('OK','Node.js '+process.versions.node);else line('MISSING','Node.js '+process.versions.node+' is too old, 20 or newer is needed','Type this:  winget install -e --id OpenJS.NodeJS.LTS','then close this window and open a new one');
  try{M.playwright();line('OK','Playwright, which leads the browser');}catch(e){line('MISSING',String(e.message||e));}
  const can=python();
  try{const s=fs.statfsSync(ROOT),free=s.bavail*s.bsize,t=GB(free)+' free on the disk';if(free<4e9)line('MISSING',t+', and a film needs more','Make room: 20 GB for a song film');else if(free<20e9)line('NOTE',t+'. A song film wants 20 (3 MB for each picture)');else line('OK',t);}catch(e){}
  const ram=os.totalmem();line(ram<7e9?'MISSING':ram<15e9?'NOTE':'OK',GB(ram)+' of memory, '+GB(os.freemem())+' free'+(ram<7e9?': too little for the film\'s models':ram<15e9?'. Enough for one set and nothing beside it':''));
  models(can);set(can);
  if(/OneDrive/i.test(ROOT))line('NOTE','this folder is copied into the cloud by OneDrive, and a film is thousands of large files. Better move the whole folder, to C:\\film for instance');
  if(M.windows&&M.power('@(Get-CimInstance Win32_Battery|Where-Object{$_.BatteryStatus -eq 1}).Count')==='1')line('NOTE','the laptop runs on its battery. Plug it in: without the charger the graphics card is held back');
  try{await card(true);}catch(e){line('MISSING','the browser could not be tried: '+String(e.message||e).slice(0,300));}
  const ex=Object.values(SHOTS).filter(s=>fs.existsSync(like(s.i))).length;if(ex<5)line('NOTE',`${ex} of the 5 pictures to compare with are in ${rel(LIKE)}: the test can draw, but not compare the others`);
  print('\n'+(bad?bad+(bad>1?' things are':' thing is')+' missing. Do what stands under it, then type again:  '+cmd('check'):'Everything is there. Next:  '+cmd('test')));leave(bad?1:0);/* (not only the number: a browser that did not go away would hold it for ever) */}

/* ---------- the test ---------- */
/* the pictures of FIRST LIGHT that were drawn on a computer without a graphics card (4 processor cores), and the seconds each took there with two workers side by side */
const SHOTS={sun:{i:277,s:135,is:'the truck from the side, against the sun'},violet:{i:185,s:156,is:'a wheel very near'},gone:{i:356,s:80,is:'the truck drives off into the light'},still:{i:40,s:45,is:'still water before sunrise, the truck small'},blue:{i:105,s:180,is:'the blue mud under the lens'}};
const like=i=>path.join(LIKE,'pictures',String(i).padStart(5,'0')+'.png'),SONG=3620,FPS=24,W=1920,H=804;
/* Two pictures laid beside each other: both a quarter of the size, then how far their dots are apart, of 255: all over, and in the worst patch of 24 x 24 (that is where something would be missing).
   What counts as the same was measured, all over / in the worst patch. Right drawings of one moment: drawn twice 0.02 / 0.95 at most; by another graphics way (Vulkan in the Chrome for Windows) 0.1 / 0.4 and by
   another renderer altogether (SwiftShader) 0.4 / 0.8, both small and without the models; and with 24 or 32 pictures in one in place of 16, which is a far bigger step than another card's way of rounding, 0.15 / 0.8 (still) and 0.9 / 5.6 (sun).
   Wrong ones: a 24th of a second later 1.15 / 22 (still), 4.4 / 10.6 (gone), 4.9 / 15.7 (blue), 7.4 / 50 (violet); without the film's models 5.5 / 43. So the line is drawn between. (No NVIDIA card was there to measure) */
const LIMIT={mean:1,patch:7};
const SHEET=`import sys,json,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
J=json.loads(sys.stdin.read());R=[];w=960;pad=54
def face(n,s):
    f=os.path.join(J['fonts'],'InterDisplay-'+n+'.otf');return ImageFont.truetype(f,s) if os.path.exists(f) else ImageFont.load_default()
A,B=face('Medium',22),face('SemiBold',30)
def small(p):return np.asarray(p.resize((p.width//4,p.height//4),Image.BOX),np.float32)
rows=[]
for q in J['rows']:
    n=Image.open(q['new']).convert('RGB');o=Image.open(q['old']).convert('RGB') if os.path.exists(q['old']) else None;r={}
    if o and o.size!=n.size:o=o.resize(n.size,Image.LANCZOS)
    if o:
        a,b=small(o),small(n);d=np.abs(a-b).mean(2);h=(d.shape[0]//24)*24;c=(d.shape[1]//24)*24;t=d[:h,:c].reshape(h//24,24,c//24,24).mean((1,3));k=np.unravel_index(t.argmax(),t.shape)
        r=dict(mean=float(d.mean()),patch=float(t.max()),at=[int(k[1]*96+48),int(k[0]*96+48)],light=float(b.mean()/max(a.mean(),1e-3)))
    R.append(r);rows.append((q,o,n))
if rows:
    h=rows[0][2].height*w//rows[0][2].width;S=Image.new('RGB',(2*w+12,70+len(rows)*(h+pad)),(14,14,18));D=ImageDraw.Draw(S);D.text((14,18),J['left'],font=B,fill=(235,235,240));D.text((w+26,18),J['right'],font=B,fill=(235,235,240))
    for i,(q,o,n) in enumerate(rows):
        y=70+i*(h+pad);S.paste(n.resize((w,h),Image.LANCZOS),(w+12,y))
        if o:S.paste(o.resize((w,h),Image.LANCZOS),(0,y))
        else:D.text((40,y+40),'(no picture to compare with)',font=A,fill=(150,150,160))
        D.text((14,y+h+10),q['t0'],font=A,fill=(200,200,210));D.text((w+26,y+h+10),q['t1'],font=A,fill=(200,200,210))
    S.save(J['out']+'.new.jpg',quality=90)
print(json.dumps(R))`;
const R={rows:[],notes:[]};
/* (the seconds from before are those of 16 pictures in one, with the models: beside anything else they say nothing) */
const ALIKE=SUB===16&&!process.env.NO_MODELS;
/* in words, for the text and the sheet */
const verdict=r=>!r.like?'nothing to compare with':r.loose?(Math.abs(r.like.light-1)<.25?r.loose+', so only roughly: as bright as it should be. Look at it':r.loose+', but much '+(r.like.light>1?'brighter':'darker')+' than it should be. Look at it'):r.like.mean<=LIMIT.mean&&r.like.patch<=LIMIT.patch?'the same picture':'looks different, look at it';
const secs=s=>s.toFixed(s<10?1:0)+' s',cell=(s,n)=>(String(s)+' '.repeat(n)).slice(0,n);
function report(end){const T=path.join(OUT,'result.txt'),P=path.join(OUT,'result.jpg'),L=[];
  if(R.rows.length)try{const o=JSON.parse(run(['-c','import sys;exec(sys.argv[1])',SHEET],{input:JSON.stringify({fonts:path.join(__dirname,'fonts'),out:P,left:'Drawn before, without a graphics card',right:'Drawn on this computer'+(M.soft(R.how.renderer)?', without a graphics card':''),
      rows:R.rows.map(r=>({old:like(r.i),new:r.file,t0:`${r.id}: ${secs(r.s0)} for this picture`,t1:`${r.id}: ${secs(r.s)} for this picture${ALIKE&&r.s<r.s0?', '+(r.s0/r.s).toFixed(r.s0/r.s<10?1:0)+' times as fast':''}`}))})}));o.forEach((q,i)=>{R.rows[i].like=q.mean===undefined?null:q;});M.rename(P+'.new.jpg',P);}catch(e){R.notes.push('the sheet of pictures could not be made: '+String(e.stderr||e.message||e).trim().split('\n').pop().slice(0,200));}
  const t=R.rows.map(r=>r.s),lo=Math.min(...t),hi=Math.max(...t);
  L.push('SALT PAN film studio: test of the graphics card','',cell('When',14)+(d=>`${d.getDate()} ${'January February March April May June July August September October November December'.split(' ')[d.getMonth()]} ${d.getFullYear()}, ${d.toTimeString().slice(0,5)}`)(new Date()),cell('Drawn by',14)+R.how.renderer,cell('In',14)+M.tell(R.how)+', version '+(R.how.version||'?')+', '+(R.how.units.MAX_TEXTURE_IMAGE_UNITS||'?')+' textures for a shader',cell('Computer',14)+`${os.type()} ${os.release()}, ${(os.cpus()[0]||{model:'?'}).model.trim()} (${os.cpus().length} threads), ${GB(os.totalmem())} of memory`);
  if(R.card)L.push(cell('Card',14)+`${R.card.name}, driver ${R.card.driver}, ${(R.card.total/1024).toFixed(0)} GB`);if(R.open)L.push(cell('Opening',14)+'the film set took '+long(R.open)+' to open');
  L.push('',`Moments out of the film FIRST LIGHT, one of each shot, 1920 x 804, every picture made of ${SUB}${process.env.NO_MODELS?', WITHOUT the film\'s models':''}. "Before" is a computer with four processor cores and no graphics card.`+(ALIKE?'':' It drew 16 pictures in one with the models, so the two times cannot be compared here.'),'');
  if(R.rows.length)L.push(cell('Shot',8)+cell('Picture',9)+cell('Before',9)+cell('Here',9)+cell('Faster',11)+'Beside the picture drawn before');
  for(const r of R.rows)L.push(cell(r.id,8)+cell(r.i,9)+cell(secs(r.s0),9)+cell(secs(r.s),9)+cell(!ALIKE?'-':r.s<r.s0?(r.s0/r.s).toFixed(r.s0/r.s<10?1:0)+' times':'no',11)+verdict(r)+(r.like?` (${r.like.mean.toFixed(2)} of 255 apart, ${r.like.patch.toFixed(1)} in the worst patch${r.like.patch>LIMIT.patch?', round '+r.like.at.join(' / '):''})`:''));
  if(R.rows.length){const same=R.rows.filter(r=>verdict(r)==='the same picture').length,all=R.rows.filter(r=>r.like&&!r.loose).length;L.push('',all?(same===all?`VERDICT: ${all>1?'all '+all+' are the same pictures':'the same picture'}.`:`VERDICT: ${all-same} of ${all} ${all-same>1?'look':'looks'} different. Look at ${rel(P)}.`)+(all<R.rows.length?` ${R.rows.length-all} more could not be compared dot by dot: look at ${all-same?'it':rel(P)}.`:''):'VERDICT: nothing could be compared dot by dot. Look at '+rel(P)+'.',
      `(Up to ${LIMIT.mean} apart and ${LIMIT.patch} in the worst patch is called the same: two right drawings of one moment were found to differ by less, and a picture a 24th of a second later, or one without the film's models, by more. A small thing that is missing can hide below that: look at the sheet too.)`,'',
      `A film for a song of 150 seconds is ${SONG} pictures. At this speed: ${lo===hi||long(lo*SONG)===long(hi*SONG)?long(lo*SONG):long(lo*SONG)+' if all of it were like "'+R.rows.find(r=>r.s===lo).id+'", '+long(hi*SONG)+' if all were like "'+R.rows.find(r=>r.s===hi).id+'"'}.`);
    const w=R.rows.map(r=>r.load).filter(Boolean);if(w.length){const used=Math.max(...w.map(q=>q.used)),busy=Math.round(w.reduce((a,q)=>a+q.busy,0)/w.length),need=used-R.idle;L.push(`While it drew the card was ${busy} percent busy and ${(used/1024).toFixed(1)} of its ${(w[0].total/1024).toFixed(1)} GB were in use (${(R.idle/1024).toFixed(1)} before).`,
        busy>75?'More than one worker would not be faster.':used+need<w[0].total*.93&&os.totalmem()>15e9?'There is room for a second worker (--workers 2), and the card has time for it: worth a try.':'The card had time left, but there is no room in its memory for a second worker.');}}
  if(R.notes.length)L.push('',...[...new Set(R.notes)].map(s=>'Note: '+s));if(!end)L.push('','(The test is still going on, or was stopped here.)');
  fs.writeFileSync(T,L.join('\n')+'\n');fs.writeFileSync(path.join(OUT,'result.json'),JSON.stringify(R,null,1));return L.join('\n');}
async function test(){const ids=ONLY.length?ONLY:Object.keys(SHOTS);for(const id of ids)if(!SHOTS[id]){print('there is no shot '+id+', only '+Object.keys(SHOTS).join(', '));return leave(1);}
  fs.mkdirSync(path.join(OUT,'pictures'),{recursive:true});fs.mkdirSync(path.join(OUT,'takes'),{recursive:true});
  print('SALT PAN film studio: the test of the graphics card\n');const can=python();models(can);set(can);if(!can||bad){print('\nFirst:  '+cmd('check'));return leave(1);}
  const h=await card(false);if(!h||bad){print('\nThe test stops here: without the graphics card one picture takes minutes. More:  '+cmd('check'));return leave(1);}
  say('drawing with '+h.renderer);M.awake();R.how=h;R.card=M.card();R.idle=R.card?R.card.used:0;
  const {open}=require('./film'),code=fs.readFileSync(path.join(__dirname,'stage.js'),'utf8')+';1',film=fs.readFileSync(path.join(__dirname,'films','first-light.js'),'utf8')+'\n;1',q=JSON.stringify,hour=3600000;let g=null,has='',L=null;
  const set_=async()=>{const t=Date.now();say('the film set opens. With the models that takes some minutes ...');const k=setInterval(()=>say('... still opening, '+long((Date.now()-t)/1000)+' so far'),60000);
    try{g=await open({W,H,log:s=>{say('(the set says: '+s.replace(/\s+/g,' ').slice(0,300)+')');R.notes.push('the set said: '+s.split('\n')[0].slice(0,200));}});}finally{clearInterval(k);}
    if(g.how.renderer&&M.soft(g.how.renderer)&&!M.soft(h.renderer))throw Error('the set is drawn by the processor ('+g.how.renderer+') although the card was there a moment ago');Object.assign(R.how,g.how);
    await g.ev(code);await g.ev(film);L=JSON.parse(await g.ev('JSON.stringify(F.list())'));const m=JSON.parse(await g.ev('JSON.stringify(typeof MODELS==="undefined"?[]:[...MODELS.S.missing,...MODELS.S.err])'));if(m.length)R.notes.push('models that did not come in: '+m.join(', ').slice(0,300));R.open=(Date.now()-t)/1000;has='';say('open after '+long(R.open));};
  const one=async id=>{const S=SHOTS[id],s=L.shots.find(s=>s.id===id),a=Math.ceil(s.a*FPS-1e-6),take=s.take;let t=Date.now(),loose=process.env.NO_MODELS?'without the film\'s models':'';
    if(has!==take){if(await g.ev('SET.on'))await g.ev('SET.close();1');has='';const f=path.join(OUT,'takes',take+'.take'),from=path.join(LIKE,'takes',take+'.take');let ok=false;
      if(fs.existsSync(from))try{fs.copyFileSync(from,f);if(fs.existsSync(from+'.json'))fs.copyFileSync(from+'.json',f+'.json');const r=await g.loadTake(f,{slack:1e9});ok=true;R.beside=Object.assign(R.beside||{},{[take]:r.beside});if(r.off)R.notes.push(`the drive "${take}" was driven again out of its file; in this browser the truck comes out up to ${r.beside<1?(r.beside*1000).toPrecision(2)+' mm':r.beside.toFixed(1)+' m'} beside the way it went before`);}catch(e){if(/LOST/.test(e))throw e;R.notes.push(`the drive "${take}" does not come out the same on this computer (${String(e.message||e).split('\n')[0].slice(0,160)}). It was driven anew, so the pictures of its shots show another moment`);}
      else R.notes.push(`the drive "${take}" is not in ${rel(LIKE)}; it was driven anew`);
      if(!ok){say(`the drive "${take}" is driven anew`);await g.ev(`F.drive(${q(take)}).then(()=>1)`,hour);R.anew=[...(R.anew||[]),take];}has=take;}
    if((R.anew||[]).includes(take)||(R.beside||{})[take]>.005)loose='not the very same moment';const lf=path.join(LIKE,'takes',id+'.light.json');if(fs.existsSync(lf)&&!(R.anew||[]).includes(take)){const l=JSON.parse(fs.readFileSync(lf,'utf8'));await g.ev(`F.eyes[${q(id)}]=${q({s:l.s,e:l.e})};1`);}else await g.ev(`F.light(${q(id)},${FPS}).then(()=>1)`,hour);
    /* as make.js does it: to its place, then picture after picture. The first one is not counted (the card gets its shaders and textures with it), then three; the one to compare with is the first of these */
    const from=S.i-1;await g.ev(`F.begin(${q(id)},${from-a},${FPS},${SUB}).then(()=>1)`,hour);await g.well();say(`${id}: ready after ${long((Date.now()-t)/1000)}`);let first=0;const T=[],w=M.watch();
    try{for(let i=from;i<from+4;i++){t=Date.now();await g.ev(`F.picture(${SUB},${FPS});1`,hour);await g.well();const f=path.join(OUT,'pictures',String(i).padStart(5,'0')+'.png');await g.save(f);const s=(Date.now()-t)/1000;if(i>from)T.push(s);else first=s;say(`${id}: picture ${i-from+1} of 4, ${secs(s)}`);if(i===from&&s>60)say('(that is slow. Three more, or stop it with Ctrl+C)');}}finally{var load=w.stop();}
    const r={id,i:S.i,s0:S.s,s:T.slice().sort((a,b)=>a-b)[T.length>>1],first,all:T,loose,load,file:path.join(OUT,'pictures',String(S.i).padStart(5,'0')+'.png')};R.rows=R.rows.filter(x=>x.id!==id).concat(r);report(false);say(`${id}: ${secs(r.s)} a picture here${ALIKE?', '+secs(r.s0)+' before':''}; ${verdict(r)}`);};
  try{for(const id of ids)for(let n=0;;n++)try{if(!g)await set_();await one(id);break;}catch(e){const s=String(e.message||e).split('\n')[0].slice(0,300);say(id+' did not work: '+s);R.notes.push(`${id} did not work${n?' a second time':''}: ${s}`);if(g)await g.close();g=null;if(!/LOST/.test(s)||n)break;}}
  finally{if(g)await g.close();}
  print('\n'+report(true)+'\n\nIt stands in '+rel(path.join(OUT,'result.txt'))+', the pictures side by side in '+rel(path.join(OUT,'result.jpg')));leave(R.rows.length===ids.length?0:1);}

/* ---------- how a film is made ---------- */
function film(){const py=(M.python()||['python']).join(' '),d='salt-pan/studio/',m='node '+d+'make.js first-light out/first-light ';print(`A film out of the film set, typed in the folder ${ROOT}. This makes the example FIRST LIGHT; for another film write its file into ${d}films/ and put its name in place of first-light.

  ${m}drive                 the truck drives, and every drive is kept
  ${m}look                  three rough pictures of every shot: out/first-light/look.jpg
  ${m}film --sub 16         all the pictures. Ctrl+C stops it, the same command carries on
  ${m}strip                 what is there so far, as a sheet of small pictures
  ${py} ${d}finish.py out/first-light song.mp3 --phone       title, sound, the film and a small copy for the phone

Everything else (writing a film for a song, what makes a good shot, how long it takes) stands in the guide in ${d}`);}

({check,test,film}[step]||(()=>{print(fs.readFileSync(__filename,'utf8').split('\n').filter(l=>l.startsWith('//')).map(l=>l.slice(3)).join('\n'));}))()?.catch?.(e=>{print('\nIt did not work: '+String(e.message||e).slice(0,1500));leave(1);});
