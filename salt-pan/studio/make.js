// SALT PAN: makes a film out of drives and shots.   (what a film file looks like: films/first-light.js; the words it uses: stage.js)
//   node make.js <film> <out folder> drive  [--again a,b]       drives every drive once, keeps it, says what happened in it (landings, splashes, speed, the way)
//   node make.js <film> <out folder> look   [--shots a,b] [--quick]   three rough pictures of every shot on one sheet (look.jpg): always do this first. --quick: small, without the film's own models, some seconds each
//   node make.js <film> <out folder> film   [--shots a,b] [--workers 2]   all the pictures; carries on where it was stopped, also in the middle of a shot
//   node make.js <film> <out folder> strip                       a sheet of what is there so far (strip.jpg), also while the film is being drawn
//   then: python3 finish.py <out folder> [song.mp3] [--phone]   title, sound, film.mp4
// options: --size 1920x804  --sub 24 (pictures in one picture)  --fps 24  --song song.json (from lantern.py listen)
//   --workers 1   each is a set of its own: 6 GB at 1920 wide, so two on a computer with 16 GB
//   --redo        draw again what an older set has drawn. Without it those pictures stay as they are, and one line says how many there are
//   --fresh 0     open a new set after so many pictures (0: never; what it is for: STUDIO.md, "A long run")
// What is kept, and when it is made anew:
//   takes/<drive>.take         a drive. Again only when its words in the film file or the game's driving have changed, or with --again. Never because the set draws differently now: the same drive never comes out the same twice
//   takes/<shot>.light.json    how bright the shot is, worked out once for all workers. Again when the drive or the shot's words have changed
//   pictures/00000.png ...     when the drive or the shot's words have changed, the old ones go to old/ (nothing is deleted) and are drawn anew. pictures.txt says which picture was drawn by which set
const {open}=require('./film'),M=require('./machine'),fs=require('fs'),path=require('path'),cp=require('child_process'),crypto=require('crypto');
const A=process.argv.slice(2),opt=(k,d)=>{const i=A.indexOf('--'+k);return i<0?d:A.splice(i,2)[1];},flag=k=>{const i=A.indexOf('--'+k);if(i<0)return false;A.splice(i,1);return true;};
const what=['drive','look','film','strip'],size=opt('size',''),sub=+opt('sub',0),workers=Math.max(1,+opt('workers',1)),fps=+opt('fps',24),only=opt('shots',''),song=opt('song',''),anew=opt('again','').split(',').filter(Boolean),fresh=+opt('fresh',0),quick=flag('quick'),redo=flag('redo'),[film,out,job='film']=A;
if(!out||!what.includes(job)){console.log(fs.readFileSync(__filename,'utf8').split('\n').filter(l=>l.startsWith('//')).join('\n'));process.exit(1);}
const pics=path.join(out,'pictures'),name=i=>path.join(pics,String(i).padStart(5,'0')+'.png'),say=s=>console.log(new Date().toISOString().slice(11,19)+' '+s),whole=(f,d)=>{fs.writeFileSync(f+'.new',d);M.rename(f+'.new',f);},J=f=>{try{return JSON.parse(fs.readFileSync(f));}catch(e){return null;}};
const python=(a,o)=>{const py=M.python();if(!py){console.error('Python is missing, or numpy and pillow for it. node laptop.js check says how to get them');process.exit(1);}return cp.execFileSync(py[0],[...py.slice(1),...a],Object.assign({env:M.pyenv},o));};
if(job==='strip'){try{python([path.join(__dirname,'finish.py'),out,'--strip'],{stdio:'inherit'});}catch(e){process.exit(1);}process.exit(0);}
const file=fs.existsSync(film)?film:path.join(__dirname,'films',film+'.js'),code=fs.readFileSync(file,'utf8'),stage=fs.readFileSync(path.join(__dirname,'stage.js'),'utf8'),page=process.env.SET_PAGE||path.join(__dirname,'out/set.html');
const [W,H]=(size||(job==='film'?'1920x804':quick?'480x200':'960x402')).split('x').map(Number),SUB=sub||(job==='film'?24:quick?6:4);
fs.mkdirSync(pics,{recursive:true});fs.mkdirSync(path.join(out,'takes'),{recursive:true});
/* one maker at a time in a folder */
const busy=path.join(out,'running'),other=J(busy);if(other&&other.pid!==process.pid){if(M.says(other.pid).includes('make.js')){console.error('another make.js ('+other.pid+') is at work in '+out);process.exit(1);}}
whole(busy,JSON.stringify({pid:process.pid,job}));process.on('exit',()=>{try{fs.unlinkSync(busy);}catch(e){}});for(const [k,n] of [['SIGINT',130],['SIGTERM',143],['SIGHUP',129],['SIGBREAK',149]])try{process.on(k,()=>{say('stopped; the same command carries on');process.exit(n);});}catch(e){}/* (its sets go with it. SIGHUP is also the window that is closed, on Windows; SIGBREAK is only there) */
const md=s=>crypto.createHash('md5').update(s).digest('hex').slice(0,12);
if(!fs.existsSync(page))say(require('./film').build());const built=md(fs.readFileSync(page));
async function stagehand(n){const g=await open({W:job==='drive'?480:W,H:job==='drive'?200:H,models:job==='film'?!process.env.NO_MODELS:job==='look'&&!quick&&!process.env.NO_MODELS,log:s=>say((n?'worker '+n+': ':'')+s)});
  try{await g.ev(stage+';1');if(song){const h=J(song).hits||{};await g.ev('F.song='+JSON.stringify(h)+';1');}await g.ev(code+'\n;1');}catch(e){await g.close();throw e;}g.has=null;g.lit={};g.n=0;return g;}
const ask=async(g,s)=>JSON.parse(await g.ev('JSON.stringify('+s+')')),askLater=async(g,s,ms)=>JSON.parse(await g.ev('('+s+').then(r=>JSON.stringify(r))',ms)),q_=JSON.stringify;
const takeFile=id=>path.join(out,'takes',id+'.take'),span=s=>[Math.ceil(s.a*fps-1e-6),Math.ceil(s.b*fps-1e-6)],chosen=s=>!only||only.split(',').includes(s.id),wanted=L=>L.shots.filter(chosen);
/* ---------- the drives ----------
   what one depends on: the game's driving, and its own words in the film's file (functions as they are written, F.follow with its points) */
let law='';const KEY={};
async function drives(g,L){law=law||await g.ev('SET.law()');const need=[...new Set(wanted(L).map(s=>s.take))],all=job==='drive'?L.takes:need;
  for(const id of L.takes)KEY[id]=md(law+await g.ev(`F.words(F.takes[${q_(id)}])`));
  for(const id of all){const f=takeFile(id),old=fs.existsSync(f)&&J(f+'.json');if(old&&old.key===KEY[id]&&!anew.includes(id)){L.what[id]=old.what;if(job==='drive')say(id+' is there: '+JSON.stringify(old.what));continue;}
    if(old&&!old.law)say(id+': driven before the film set could tell whether a drive still holds. It is driven once more');const t=Date.now(),r=await askLater(g,`F.drive(${q_(id)})`);await g.saveTake(f);g.has=id;/* (made: a drive that is driven again under the same words is another drive all the same) */whole(f+'.json',JSON.stringify({key:KEY[id],law,made:Date.now().toString(36),what:r}));L.what[id]=r;
    say(`${id}: ${r.seconds.toFixed(1)} s driven in ${((Date.now()-t)/1000).toFixed(0)} s, top ${(r.top*3.6).toFixed(0)} km/h, in the air ${JSON.stringify(r.air)}, into water ${JSON.stringify(r.splash)}${r.why?', stopped: '+r.why:''}`);if(job==='drive')say('  way [s,u,v,m/s,water]: '+JSON.stringify(r.way));}
  for(const s of wanted(L)){const w=L.what[s.take],end=s.at+(s.b-s.a)*s.speed;if(s.at<-1e-6||end>w.seconds+1e-6)throw Error(`shot ${s.id} wants ${s.at.toFixed(2)} to ${end.toFixed(2)} s of the drive ${s.take}, which is ${w.seconds.toFixed(2)} s long`);}}
const fetch_=async(g,id)=>{if(g.has===id)return;if(await g.ev('SET.on'))await g.ev('SET.close();1');g.has=null;try{/* (5 mm: less than the truck goes in a hundredth of a picture) */const r=await g.loadTake(takeFile(id),{slack:.005});if(r.off)say(`${id}: driven again in this browser the truck comes out ${r.beside<1e-5?'less than a hundredth of a millimetre':'up to '+(r.beside*1000).toFixed(2)+' mm'} beside. Nobody sees that`);}catch(e){if(!/LOST/.test(e))throw Object.assign(Error(`the drive ${id} cannot be repeated by this set (${String(e.message||e).slice(0,200)}). "drive --again ${id}" drives it anew; its pictures are then another film's`),{stop:true});throw e;}g.has=id;};
/* ---------- three pictures of every shot ---------- */
async function look(g,L){const S=wanted(L),dir=path.join(out,'look');fs.mkdirSync(dir,{recursive:true});let fell=0;for(const s of S.slice().sort((a,b)=>a.take<b.take?-1:a.take>b.take?1:a.a-b.a)){const [a,b]=span(s),n=b-a,t=Date.now();
    for(const [k,i] of [[0,0],[1,n>>1],[2,Math.max(0,n-2)]])for(;;)try{if(!g)g=await stagehand(0);await fetch_(g,s.take);await g.ev(`F.begin(${q_(s.id)},${i},${fps},${SUB}).then(()=>{F.picture(${SUB},${fps});return 1;})`,3600000);await g.well();await g.save(path.join(dir,`${s.id}-${k}.png`));break;}
      catch(e){if(!/LOST/.test(e)||++fell>2)throw e;say(`the set fell in ${s.id}: ${String(e.message||e).slice(0,300)}; a new one`);await g.close();g=null;}
    say(`${s.id} seen in ${((Date.now()-t)/1000).toFixed(0)} s`);}
  if(g)await g.close();python(['-',out,JSON.stringify(S.map(s=>[s.id,s.a,s.b]))],{input:`import sys,json
from PIL import Image,ImageDraw
d,ids=sys.argv[1],json.loads(sys.argv[2]);w=640;S=[]
for i,a,b in ids:
    P=[Image.open(f'{d}/look/{i}-{k}.png').convert('RGB') for k in range(3)];h=P[0].height*w//P[0].width;r=Image.new('RGB',(3*w+8,h+4));[r.paste(p.resize((w,h),Image.LANCZOS),(k*(w+4),0)) for k,p in enumerate(P)];ImageDraw.Draw(r).text((8,6),f'{i}  {a:.2f} to {b:.2f}',fill=(255,255,255));S.append(r)
o=Image.new('RGB',(S[0].width,sum(r.height for r in S)));y=0
for r in S:o.paste(r,(0,y));y+=r.height
o.save(f'{d}/look.jpg',quality=90)`});say('look at '+path.join(out,'look.jpg'));}
/* ---------- the pictures ---------- */
const hm=s=>s<5400?Math.max(1,Math.round(s/60))+' min':s<36000?(s/3600).toFixed(1).replace('.0','')+' h':Math.round(s/3600)+' h';
async function shoot(g0,L){const S=L.shots.slice().sort((a,b)=>a.a-b.a);for(let i=1;i<S.length;i++)if(Math.abs(S[i].a-S[i-1].b)>1e-6)say(`note: ${S[i-1].id} ends at ${S[i-1].b}, ${S[i].id} begins at ${S[i].a}`);
  whole(path.join(out,'show.json'),JSON.stringify(Object.assign({name:path.basename(file,'.js'),fps,end:Math.max(...S.map(s=>s.b)),shots:S.map(s=>[s.id,s.a,s.b])},L.show)));
  /* what is there already, and does it still belong to the film? A line for every picture: its number, the words it was drawn by, the set, how many sub pictures */
  const book=path.join(out,'pictures.txt'),made=new Map();try{for(const l of fs.readFileSync(book,'utf8').split('\n')){const [i,k,s,n]=l.split(' ');if(n)made.set(+i,{k,s,n:+n});}}catch(e){}
  const away=(L_,why)=>{if(!L_.length)return;fs.mkdirSync(path.join(out,'old'),{recursive:true});for(const i of L_)M.rename(name(i),path.join(out,'old',path.basename(name(i))));say(`${L_.length} pictures put into old/: ${why}`);};
  let older=0,fewer=0,total=0,strange=0;const P=[];/* the shots that have something to draw: {s, key, a, L: the pieces that wait} */
  for(const s of wanted(L)){const [a,b]=span(s),t=J(takeFile(s.take)+'.json'),words=await g0.ev(`(({id,b,sub,...q})=>F.words(q))(F.shots.find(s=>s.id===${q_(s.id)}))`),key=md(t.key+t.made+words+[W,H,fps]),changed=[],again=[];
    for(let i=a;i<b;i++)if(fs.existsSync(name(i))){const m=made.get(i);if(m&&m.k!==key)changed.push(i);else if(redo&&(!m||m.s!==built))again.push(i);else if(!m)strange++;else{if(m.s!==built)older++;if(m.n!==SUB)fewer++;}}
    away(changed,`${s.id} is another shot, another drive or another size now`);away(again,`${s.id}, drawn by an older set (--redo)`);
    /* its light */const lf=path.join(out,'takes',s.id+'.light.json'),lk=md(t.key+t.made+words+[s.b-s.a]),l=J(lf),p={s,key,a,lf,lk,L:[],left:0,lit:s.eye?{s:[0],e:[+s.eye]}:l&&l.key===lk&&!again.length?l:null};
    for(let i=a;i<b;){while(i<b&&fs.existsSync(name(i)))i++;if(i>=b)break;let j=i;while(j<b&&j-i<60&&!fs.existsSync(name(j)))j++;p.L.push({i,j});p.left+=j-i;i=j;}total+=p.left;if(p.left)P.push(p);}
  if(older)say(`${older} pictures were drawn by an older set and stay (--redo draws them again)`);if(fewer)say(`${fewer} pictures are made of another number of sub pictures than ${SUB} and stay`);if(strange)say(`${strange} pictures that nobody wrote down stay as they are`);
  say(`${total} pictures to draw in ${P.length} shots`);if(!total){await g0.close();return;}
  const t0=Date.now(),pace=[];const bad={};let done=0,out_=0,said=0,gone=0,stop=null;const lately=[],wake=[],stir=()=>{for(const f of wake.splice(0))f();};
  /* how long still: by the last pictures of each who draws, and only of those; and by what the lights and the beginnings have cost so far */
  const cost={light:[],begin:[]},mean=L=>L.length?L.reduce((a,b)=>a+b,0)/L.length:0;
  const left=()=>{let v=0,m=0;for(const q of pace)if(q&&q.length){const s=q.slice().sort((a,b)=>a-b)[q.length>>1];v+=1/s;m++;}return v?(total-done-out_)/v+(P.filter(p=>!p.lit).length*mean(cost.light)+P.filter(p=>p.left&&!p.begun).length*mean(cost.begin))/m:0;};
  /* what a worker does next. On with the shot it is in; then what else there is of the drive it has; then a drive nobody has; and only then does it help another, from the middle of the longest stretch,
     so that the two do not walk over the same ground and each of them begins as seldom as possible. The light of a shot comes before its pictures, and is one worker's */
  const who=[],next=(g,n,at)=>{const free=P.filter(p=>p.L.length),has=g&&g.has;if(at&&at.p.L.length){const k=at.p.L.findIndex(q=>q.i===at.i);if(k>=0)return {p:at.p,q:at.p.L.splice(k,1)[0]};}
    const taken=t=>who.some((w,i)=>i!==n&&w===t),ready=free.filter(p=>p.lit),dark=free.filter(p=>!p.lit&&!p.at),rank=p=>(p.s.take===has?0:taken(p.s.take)?4:2)+(p.at?1:0),best=L_=>L_.slice().sort((a,b)=>rank(a)-rank(b)||b.left-a.left)[0],r=best(ready),d=best(dark);
    if(d&&(!r||rank(d)<rank(r))){d.at=true;return {p:d,light:true};}if(!r)return free.length?'wait':null;
    /* (behind the middle of its longest row of pieces that lie together; a shot that nobody is in: from its beginning) */let k=0;if(r.at){let best_=0;for(let i=0;i<r.L.length;){let j=i+1;while(j<r.L.length&&r.L[j].i===r.L[j-1].j)j++;if(j-i>best_){best_=j-i;k=i+(j-i>>1);}i=j;}}r.at=true;return {p:r,q:r.L.splice(k,1)[0]};};
  const work=async(g,n)=>{let fails=0,at=null;for(;;){if(stop)break;const w=next(g,n,at);if(!w)break;if(w==='wait'){await new Promise(f=>wake.push(f));continue;}const {p,q}=w,s=p.s;who[n]=s.take;
      try{if(g&&fresh&&g.n>=fresh){say(`worker ${n}: ${g.n} pictures, a new set`);await g.close();g=null;at=null;}
        if(!g){g=await stagehand(n);}await fetch_(g,s.take);
        if(w.light){const t=Date.now(),l=await askLater(g,`F.light(${q_(s.id)},${fps})`,3600000);p.lit=Object.assign({key:p.lk},l);whole(p.lf,JSON.stringify(p.lit));cost.light.push((Date.now()-t)/1000);p.at=false;at=null;say(`${s.id}: its light worked out in ${((Date.now()-t)/1000).toFixed(0)} s, ${Math.min(...l.e).toPrecision(3)} to ${Math.max(...l.e).toPrecision(3)}`);stir();continue;}
        if(!g.lit[s.id]){await g.ev(`F.eyes[${q_(s.id)}]=${JSON.stringify({s:p.lit.s,e:p.lit.e})};1`);g.lit[s.id]=1;}
        if(!(at&&at.p===p&&at.i===q.i)){const t=Date.now();await g.ev(`F.begin(${q_(s.id)},${q.i-p.a},${fps},${SUB}).then(()=>1)`,3600000);await g.well();p.begun=1;cost.begin.push((Date.now()-t)/1000);say(`worker ${n}: ready for ${s.id} at picture ${q.i} after ${((Date.now()-t)/1000).toFixed(0)} s`);}
        while(q.i<q.j){const t=Date.now();/* (a picture may take twenty times as long as the ones before it, but an hour at least) */const m=pace[n]&&pace[n].length?Math.max(...pace[n]):0;await g.ev(`F.picture(${SUB},${fps});1`,Math.max(3600,m*20)*1000);await g.well();await g.save(name(q.i));fs.appendFileSync(book,`${q.i} ${p.key} ${built} ${SUB}\n`);q.i++;p.left--;done++;g.n++;fails=0;
          (pace[n]||(pace[n]=[])).push((Date.now()-t)/1000);if(pace[n].length>9)pace[n].shift();if(Date.now()-said>60000||done===total){said=Date.now();const v=pace[n].slice().sort((a,b)=>a-b)[pace[n].length>>1],m_=g.memory();say(`${s.id} picture ${q.i-1}; ${done} of ${total}, ${v.toFixed(v<10?1:0)} s a picture${workers>1?' for worker '+n:''}, ${done===total?'none':'about '+hm(left())} left${(q=>q.gpu+q.page?` (${((q.gpu+q.page)/1024).toFixed(1)} GB${q.of?`, ${(q.card/1024).toFixed(1)} of ${(q.of/1024).toFixed(0)} on the card`:''})`:'')(m_)}`);}}
        at={p,i:q.j};}
      /* whoever falls is replaced: what it had not drawn goes back to the others, and a new set opens. A picture at which three have fallen is left out: the night goes on with the others.
         Three times without a single picture in between for any other reason, and the worker gives up */
      catch(e){at=null;if(g&&q&&g.has===s.take&&!e.stop&&(bad[q.i]=(bad[q.i]||0)+1)>=3){say(`picture ${q.i} cannot be drawn and is left out`);q.i++;p.left--;out_++;fails=0;}const m=String(e.message||e);say(`worker ${n} fell in ${s.id}${q?' at picture '+q.i:''}: ${m.slice(0,400)}`);if(q&&q.i<q.j){p.L.push(q);p.L.sort((a,b)=>a.i-b.i);}if(w.light)p.at=false;try{if(g)await g.close();}catch(_){}g=null;who[n]=null;stir();if(e.stop){stop=e;break;}if(++fails>=3){gone++;pace[n]=null;say(`worker ${n} gives up`);if(gone>=workers||!fs.existsSync(page))stop=e;stir();return;}await new Promise(f=>setTimeout(f,5000*fails));}}
    who[n]=pace[n]=null;stir();if(g)await g.close();};
  /* (one after the other: two sets that open at the same moment ask for twice the memory of two that draw) */
  const all=[work(g0,0)];for(let i=1;i<Math.min(workers,total);i++){all.push((async()=>{while(!P.some(p=>p.lit)&&!stop&&P.some(p=>p.L.length))await new Promise(f=>wake.push(f));if(P.filter(p=>p.L.length).length)return work(null,i);})());}
  await Promise.all(all);if(stop)throw stop;if(done<total)throw Error(`${total-done} pictures are still missing; the same command tries them again`);say(`all drawn in ${hm((Date.now()-t0)/1000)}`);}
if(job==='film'){M.awake();const c=workers>1&&M.card();if(c&&c.total<1000+5000*workers)say(`note: a worker with the film's models takes about 5 GB of the card's memory, and this card has ${(c.total/1024).toFixed(0)}: ${workers} may be slower than one`);}
(async()=>{const g=await stagehand(0);try{const L=await ask(g,'F.list()');L.what={};say(`${L.takes.length} drives, ${L.shots.length} shots, ${job==='drive'?'':`${W}x${H}, ${SUB} pictures in one, ${fps} a second`}`);for(const s of L.shots)if(!L.takes.includes(s.take))throw Error('shot '+s.id+': no drive '+s.take);for(const [w,k] of [[only,L.shots.map(s=>s.id)],[anew.join(),L.takes]])for(const id of w.split(',').filter(Boolean))if(!k.includes(id))throw Error('there is no '+id+' in the film, only '+k.join(', '));
    await drives(g,L);if(job==='look')await look(g,L);else if(job==='film')await shoot(g,L);}finally{await g.close();}})().then(()=>process.stdout.write('',()=>process.exit(0)),e=>process.stderr.write('FAIL '+String(e.message||e)+'\n',()=>process.exit(1)));/* (what was said is out before the end: on Windows that takes a moment) */
