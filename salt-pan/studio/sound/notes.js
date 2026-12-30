// THE NOTES: what the sound is made from. Plays a saved drive of a film back and writes down the truck (240 times a second), what its wheels throw (60) and where the lens is (every picture).
//   node sound/notes.js <film> <out folder> [--fps 24]      ->  <out folder>/sound/notes.json       (first: node make.js <film> <out folder> drive)
//   One drive only, and its shots in the order of the drive (a sound cannot jump). About two minutes, nearly all of it the set opening
const {open}=require('../film'),fs=require('fs'),path=require('path'),R=path.join(__dirname,'..'),A=process.argv.slice(2),i=A.indexOf('--fps'),fps=i<0?24:+A.splice(i,2)[1],[film,out]=A;
if(!out){console.log(fs.readFileSync(__filename,'utf8').split('\n').filter(l=>l.startsWith('//')).join('\n'));process.exit(1);}
(async()=>{const file=fs.existsSync(film)?film:path.join(R,'films',film+'.js'),say=s=>console.log(new Date().toISOString().slice(11,19)+' '+s),g=await open({W:480,H:200,models:false,log:say});
  try{for(const f of [path.join(R,'stage.js'),file,path.join(__dirname,'ear.js')])await g.ev(fs.readFileSync(f,'utf8')+'\n;1');
    const L=JSON.parse(await g.ev('JSON.stringify(F.list())')),t=[...new Set(L.shots.map(s=>s.take))];if(t.length!==1)throw Error('a sound is made for one drive; this film has '+t.join(', '));
    const r=await g.loadTake(path.join(out,'takes',t[0]+'.take'),{slack:.005});say(`${t[0]}: ${r.seconds.toFixed(1)} s, the same as in the film${r.off?' to '+(r.beside*1000).toFixed(2)+' mm':''}`);
    const N=JSON.parse(await g.ev('(async()=>JSON.stringify({fps:'+fps+',truck:await EAR.truck(),cam:await EAR.camera('+fps+')}))()',600000)),d=path.join(out,'sound');fs.mkdirSync(d,{recursive:true});fs.writeFileSync(path.join(d,'notes.json'),JSON.stringify(N));
    say(`${N.truck.n} steps of ${N.truck.cols.length} numbers, ${N.cam.reduce((a,c)=>a+c.pics.length-1,0)} pictures -> ${path.join(d,'notes.json')}`);}finally{await g.close();}})().catch(e=>{console.error('FAIL '+(e.stack||e));process.exit(1);});
