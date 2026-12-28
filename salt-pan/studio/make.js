// SALT PAN: makes a film out of drives and shots.   (what a film file looks like: films/first-light.js; the words it uses: stage.js)
//   node make.js <film> <out folder> drive                      drives every drive once, keeps it, says what happened in it (landings, splashes, speed, the way)
//   node make.js <film> <out folder> look  [--shots a,b]        three rough pictures of every shot on one sheet (look.jpg): always do this first
//   node make.js <film> <out folder> film  [--shots a,b]        all the pictures; carries on where it was stopped, also in the middle of a shot
//   then: python3 finish.py <out folder> [song.mp3] [--phone]   title, sound, film.mp4
// options: --size 1920x864  --sub 32 (pictures in one picture)  --workers 1 (each needs 1.5 GB at 1920, 3.5 GB at 3840)  --fps 30  --song song.json (from lantern.py listen)
// A drive is driven again when the film file asks for another one (u,v,yaw,hour,hands) or the set was built anew; its pictures are then thrown away as well.
const {open}=require('./film'),fs=require('fs'),path=require('path'),cp=require('child_process'),crypto=require('crypto');
const A=process.argv.slice(2),opt=(k,d)=>{const i=A.indexOf('--'+k);return i<0?d:A.splice(i,2)[1];};
const what=['drive','look','film'],size=opt('size',''),sub=+opt('sub',0),workers=+opt('workers',1),fps=+opt('fps',30),only=opt('shots',''),song=opt('song',''),[film,out,job='film']=A;
if(!out||!what.includes(job)){console.log(fs.readFileSync(__filename,'utf8').split('\n').filter(l=>l.startsWith('//')).join('\n'));process.exit(1);}
const file=fs.existsSync(film)?film:path.join(__dirname,'films',film+'.js'),code=fs.readFileSync(file,'utf8'),stage=fs.readFileSync(path.join(__dirname,'stage.js'),'utf8'),page=path.join(__dirname,'out/set.html');
const [W,H]=(size||(job==='film'?'1920x864':'960x432')).split('x').map(Number),SUB=sub||(job==='film'?32:4),pics=path.join(out,'pictures'),name=i=>path.join(pics,String(i).padStart(5,'0')+'.png'),say=s=>console.log(new Date().toISOString().slice(11,19)+' '+s);
fs.mkdirSync(pics,{recursive:true});fs.mkdirSync(path.join(out,'takes'),{recursive:true});
const md=s=>crypto.createHash('md5').update(s).digest('hex').slice(0,12);
if(!fs.existsSync(page))say(require('./film').build());const built=md(fs.readFileSync(page));
async function stagehand(n){const g=await open({W:job==='drive'?480:W,H:job==='drive'?216:H,log:s=>say((n?'worker '+n+': ':'')+s)});await g.ev(stage+';1');if(song){const h=JSON.parse(fs.readFileSync(song)).hits||{};await g.ev('F.song='+JSON.stringify(h)+';1');}await g.ev(code+'\n;1');g.has=null;return g;}
const ask=async(g,s)=>JSON.parse(await g.ev('JSON.stringify('+s+')')),askLater=async(g,s)=>JSON.parse(await g.ev('('+s+').then(r=>JSON.stringify(r))'));
const takeFile=id=>path.join(out,'takes',id+'.take');
/* what a drive depends on: the set, and the words of this drive in the film's own file (functions as they are written) */
const sign=(g,id)=>g.ev(`JSON.stringify(F.takes[${JSON.stringify(id)}],(k,v)=>typeof v==='function'?String(v)+(v.note||''):v)`).then(s=>md(built+s));
async function drives(g,L){const need=[...new Set(L.shots.filter(s=>!only||only.split(',').includes(s.id)).map(s=>s.take))].filter(id=>L.takes.includes(id)),all=job==='drive'?L.takes:need;let fresh=[];
  for(const id of all){const key=await sign(g,id),f=takeFile(id),j=f+'.json',old=fs.existsSync(f)&&fs.existsSync(j)?JSON.parse(fs.readFileSync(j)):null;
    if(old&&old.key===key){if(job==='drive')say(id+' '+JSON.stringify(old.what));continue;}const t=Date.now(),r=await askLater(g,`F.drive(${JSON.stringify(id)})`);await g.saveTake(f);g.has=id;fs.writeFileSync(j,JSON.stringify({key,what:r}));fresh.push(id);
    say(`${id}: ${r.seconds.toFixed(1)} s driven in ${((Date.now()-t)/1000).toFixed(0)} s, top ${(r.top*3.6).toFixed(0)} km/h, in the air ${JSON.stringify(r.air)}, into water ${JSON.stringify(r.splash)}${r.why?', stopped: '+r.why:''}`);if(job==='drive')say('  way [s,u,v,m/s,water]: '+JSON.stringify(r.way));}
  for(const s of L.shots)if(fresh.includes(s.take))for(let i=Math.ceil(s.a*fps-1e-6);i<Math.ceil(s.b*fps-1e-6);i++)if(fs.existsSync(name(i)))fs.unlinkSync(name(i));}
const fetch_=async(g,id)=>{if(g.has===id)return;if(await g.ev('SET.on'))await g.ev('SET.close();1');await g.loadTake(takeFile(id));g.has=id;};
const span=s=>[Math.ceil(s.a*fps-1e-6),Math.ceil(s.b*fps-1e-6)],wanted=L=>L.shots.filter(s=>!only||only.split(',').includes(s.id));
(async()=>{const g=await stagehand(0),L=await ask(g,'F.list()');say(`${L.takes.length} drives, ${L.shots.length} shots, ${W}x${H}, ${SUB} pictures in one`);await drives(g,L);
  if(job==='drive'){await g.close();return;}
  if(job==='look'){const S=wanted(L),dir=path.join(out,'look');fs.mkdirSync(dir,{recursive:true});for(const s of S.slice().sort((a,b)=>a.take<b.take?-1:a.take>b.take?1:0)){await fetch_(g,s.take);const [a,b]=span(s),n=b-a,t=Date.now();
      for(const [k,i] of [[0,0],[1,n>>1],[2,Math.max(0,n-2)]]){await g.ev(`F.begin(${JSON.stringify(s.id)},${i},${fps},2).then(()=>{F.picture(${SUB},${fps});return 1;})`);await g.save(path.join(dir,`${s.id}-${k}.png`));}say(`${s.id} seen in ${((Date.now()-t)/1000).toFixed(0)} s`);}
    await g.close();cp.execFileSync('python3',['-c',`import sys,json
from PIL import Image,ImageDraw
d,ids=sys.argv[1],json.loads(sys.argv[2]);w=640;S=[]
for i,a,b in ids:
    P=[Image.open(f'{d}/look/{i}-{k}.png').convert('RGB') for k in range(3)];h=P[0].height*w//P[0].width;r=Image.new('RGB',(3*w+8,h+4));[r.paste(p.resize((w,h),Image.LANCZOS),(k*(w+4),0)) for k,p in enumerate(P)];ImageDraw.Draw(r).text((8,6),f'{i}  {a:.2f} to {b:.2f}',fill=(255,255,255));S.append(r)
o=Image.new('RGB',(S[0].width,sum(r.height for r in S)));y=0
for r in S:o.paste(r,(0,y));y+=r.height
o.save(f'{d}/look.jpg',quality=90)`,out,JSON.stringify(S.map(s=>[s.id,s.a,s.b]))]);say('look at '+path.join(out,'look.jpg'));return;}
  /* the film: shots cut into pieces of 60 pictures at most, those still missing are shared out; a worker stays with a drive as long as it can */
  const S=L.shots.slice().sort((a,b)=>a.a-b.a);for(let i=1;i<S.length;i++)if(Math.abs(S[i].a-S[i-1].b)>1e-6)say(`note: ${S[i-1].id} ends at ${S[i-1].b}, ${S[i].id} begins at ${S[i].a}`);
  fs.writeFileSync(path.join(out,'show.json'),JSON.stringify(Object.assign({name:path.basename(file,'.js'),fps,end:Math.max(...S.map(s=>s.b)),shots:S.map(s=>[s.id,s.a,s.b])},L.show)));
  const todo=[];let total=0,done=0;for(const s of wanted(L)){const [a,b]=span(s);let i=a;while(i<b){while(i<b&&fs.existsSync(name(i)))i++;if(i>=b)break;let j=i;while(j<b&&j-i<60&&!fs.existsSync(name(j)))j++;todo.push({s,a,i,j});total+=j-i;i=j;}}
  say(`${total} pictures to draw`);const t0=Date.now();
  const work=async(g,n)=>{let fails=0,at=null;while(todo.length){let k=todo.findIndex(p=>at&&p.s===at.s&&p.i===at.j);if(k<0)k=todo.findIndex(p=>g&&p.s.take===g.has);if(k<0)k=0;const p=todo.splice(k,1)[0];
      try{if(!g)g=await stagehand(n);await fetch_(g,p.s.take);if(!(at&&at.s===p.s&&at.j===p.i))await g.ev(`F.begin(${JSON.stringify(p.s.id)},${p.i-p.a},${fps}).then(()=>1)`);
        for(;p.i<p.j;p.i++){await g.ev(`F.picture(${SUB},${fps});1`);await g.save(name(p.i)+'.new');fs.renameSync(name(p.i)+'.new',name(p.i));done++;}
        at={s:p.s,j:p.j};const k=(Date.now()-t0)/1000/done;say(`${p.s.id} to picture ${p.j}; ${done}/${total}, ${k.toFixed(1)} s a picture, about ${Math.round((total-done)*k/60)} min left`);}
      catch(e){at=null;say(`worker ${n} stumbled in ${p.s.id}: ${String(e).slice(0,400)}`);if(p.i<p.j)todo.push(p);try{await g.close();}catch(_){}g=null;if(++fails>3)throw e;}}
    if(g)await g.close();};
  const all=[work(g,0)];for(let i=1;i<Math.min(workers,todo.length+1);i++)all.push(work(null,i));await Promise.all(all);say('all drawn');})().catch(e=>{console.error('FAIL',e);process.exit(1);});
