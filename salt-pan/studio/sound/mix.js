// THE DESK. Works every sound out, lets the two capsules at the lens hear it, and writes the whole and its parts.
//   node sound/mix.js <out folder> [--only engine,water,ground,body]  [--raw]        reads <out folder>/sound/notes.json
//     -> sound/mix.wav  and  engine.wav water.wav ground.wav details.wav   (48 kHz, 24 bit, stereo; the four added up are the mix, to the last bit but rounding)
//     -> sound/desk.json   the hand on the fader, the levels of each part, what happens when (for see.py and check.py)
//   --only   just these modules, for working on one sound (written to sound/try-<module>/ and on its own fader: --raw leaves the fader out, 0 dBFS = 114 dB SPL)
const K=require('./kit'),fs=require('fs'),path=require('path'),{Worker,isMainThread,parentPort,workerData}=require('worker_threads'),{SR}=K;
const STEMS=['engine','water','ground','details'],MODS=['engine','ground','water','body'];
/* a module on its own thread: worked out and heard there, comes back as stereo parts in pascal at the capsules */
function work(notes,mod){const N=K.notes(notes),t0=Date.now(),nT=Math.round(N.dur*SR),out={};const m=require('./'+mod)(K,N,{}),L=[];
  const pair=s=>out[s]||(out[s]=[new Float32Array(nT),new Float32Array(nT)]);
  for(const s of m.sources||[]){if(!STEMS.includes(s.stem))throw Error(mod+': '+s.name+' belongs to no part');if(s.buf.length!==N.len)throw Error(mod+': '+s.name+' is not N.len long');for(let i=0;i<s.buf.length;i++)if(!Number.isFinite(s.buf[i]))throw Error(mod+': '+s.name+' is not a number at '+N.t(i).toFixed(3));
    const one=[new Float32Array(nT),new Float32Array(nT)];K.hear(N,s,one);const p=pair(s.stem);let e=0,k=0;for(let q=0;q<2;q++)for(let i=0;i<nT;i++)p[q][i]+=one[q][i];
    const w=SR/10|0;let best=0,at=0;for(let i=0;i+w<nT;i+=w){const r=(K.rms(one[0],i,i+w)+K.rms(one[1],i,i+w))/2;if(r>best){best=r;at=i/SR;}}L.push({name:s.name,stem:s.stem,source:+K.toSpl(K.peak(s.buf)).toFixed(1),loudest:+K.toSpl(best).toFixed(1),at:+at.toFixed(1)});}
  const by={};for(const g of m.grains||[]){const s=g.stem;if(!STEMS.includes(s))throw Error(mod+': a grain belongs to no part');(by[s]||(by[s]=[])).push(g);}
  for(const s in by){by[s].sort((a,b)=>a.t-b.t);const n=K.hearGrains(N,by[s],pair(s));L.push({name:mod+' grains',stem:s,n:by[s].length,heard:n});}
  return {out,L,s:(Date.now()-t0)/1000,marks:m.marks||{}};}
if(!isMainThread){const r=work(workerData.notes,workerData.mod);parentPort.postMessage(r);}
else(async()=>{
const A=process.argv.slice(2),i=A.indexOf('--only'),only=i<0?null:A.splice(i,2)[1].split(','),ri=A.indexOf('--raw'),raw=ri>=0&&!!A.splice(ri,1),dir=A[0];if(!dir){console.log(fs.readFileSync(__filename,'utf8').split('\n').filter(l=>l.startsWith('//')).join('\n'));process.exit(1);}
const notes=path.join(dir,'sound','notes.json'),mods=(only||MODS).filter(m=>fs.existsSync(path.join(__dirname,m+'.js'))),N=K.notes(notes),nT=Math.round(N.dur*SR),P=Object.fromEntries(STEMS.map(s=>[s,[new Float32Array(nT),new Float32Array(nT)]])),marks={},list=[];
const R=await Promise.all(mods.map(mod=>new Promise((ok,no)=>{const w=new Worker(__filename,{workerData:{notes,mod},resourceLimits:{maxOldGenerationSizeMb:3000}});w.on('message',ok);w.on('error',no);})));
R.forEach((r,q)=>{console.log(`${mods[q]}: ${r.s.toFixed(1)} s`);for(const l of r.L)console.log('   '+(l.n!==undefined?`${l.name} -> ${l.stem}: ${l.n} of them`:`${l.name.padEnd(26)} ${l.stem.padEnd(8)} peak ${l.source} dB at 1 m; at the lens ${l.loudest} dB at ${l.at} s`));list.push(...r.L);Object.assign(marks,{[mods[q]]:r.marks});for(const s in r.out)for(let c=0;c<2;c++)for(let i=0;i<nT;i++)P[s][c][i]+=r.out[s][c][i];});
/* The one liberty: a mixer's small preference, dB. A 10 litre engine three metres away covers more of the salt and the water than one wants in a film about sound */
const LEAN={engine:-2,water:1,ground:1.5,details:0};if(!raw)for(const s of STEMS)for(let c=0;c<2;c++){const k=K.dB(LEAN[s]);for(let i=0;i<nT;i++)P[s][c][i]*=k;}
/* under 22 Hz nothing plays it and it only eats room: the same gentle cut for all parts */
for(const s of STEMS)for(let c=0;c<2;c++){K.bq('hp',22,.7071).run(P[s][c]);}
const M=[0,1].map(c=>{const o=new Float32Array(nT);for(const s of STEMS)for(let i=0;i<nT;i++)o[i]+=P[s][c][i];return o;});
/* ---------- the hand on the fader ----------
   Out there it goes from 35 to over 100 dB. No telephone and no room holds that. A hand rides one fader for everything: it knows what comes, moves within a third of a second and never faster, so a bang keeps its
   shape; every dB out there is about half a dB here (HAND). It looks less far ahead than back (ahead), or it would pull down the starter before the engine has caught. Loudness as people hear it (K weighting) */
const HAND={ratio:.50,pivot:92,sig:.30,ahead:.24,floor:34},gain=new Float32Array(nT),hop=480,nh=Math.ceil(nT/hop)+1,lev=new Float64Array(nh);
{const X=M.map(x=>{const y=Float32Array.from(x);K.bq('hs',1500,.7071,SR,4).run(y);return K.bq('hp',38,.5).run(y);}),e=new Float64Array(nh);for(let h=0;h<nh;h++){let s=0,q=0;for(let i=Math.max(0,(h-10)*hop);i<Math.min(nT,(h+10)*hop);i++){s+=X[0][i]**2+X[1][i]**2;q++;}e[h]=10*Math.log10(s/Math.max(1,q)/2/4e-10+1e-3);}
  const w=Math.ceil(HAND.sig*3*SR/hop),g=[];for(let j=-w;j<=w;j++)g.push(Math.exp(-.5*(j*hop/SR/(j>0?HAND.ahead:HAND.sig))**2));for(let h=0;h<nh;h++){let s=0,q=0;for(let j=-w;j<=w;j++){const k=K.clamp(h+j,0,nh-1);s+=g[j+w]*Math.max(HAND.floor,e[k]);q+=g[j+w];}lev[h]=s/q;}
  for(let i=0;i<nT;i++){const x=i/hop,h=Math.floor(x),f=x-h,l=lev[h]+(lev[Math.min(nh-1,h+1)]-lev[h])*f;gain[i]=raw?1:K.dB(-(l-HAND.pivot)*(1-HAND.ratio));}}
/* true peaks (four times as fine), and the last safety: a limiter that looks 3 ms ahead, the same for all parts. It should hardly ever move */
const tp=X=>{const n=X.length,o=new Float32Array(n),h=[];for(let p=1;p<4;p++){const q=[];for(let k=-8;k<8;k++){const x=k+1-p/4;q.push((x===0?1:Math.sin(Math.PI*x)/(Math.PI*x))*(.5+.5*Math.cos(Math.PI*x/8.5)));}h.push(q);}for(let i=0;i<n;i++){let m=Math.abs(X[i]);for(const q of h){let s=0;for(let k=0;k<16;k++){const j=i+k-7;if(j>=0&&j<n)s+=q[k]*X[j];}s=Math.abs(s);if(s>m)m=s;}o[i]=m;}return o;};
let G=raw?1/K.spl(114):0;const Y=M.map(x=>{const o=new Float32Array(nT);for(let i=0;i<nT;i++)o[i]=x[i]*gain[i];return o;}),pk=Y.map(tp),env=new Float32Array(nT);for(let i=0;i<nT;i++)env[i]=Math.max(pk[0][i],pk[1][i]);
if(!raw){const s=Float32Array.from(env).sort();G=K.dB(-1.5)/Math.min(s[nT-1],s[Math.floor(nT*.99995)]*K.dB(1.5));}
const lim=new Float32Array(nT).fill(1);let worst=1;if(!raw){const c=K.dB(-1.4),a=Math.round(.003*SR),need=new Float32Array(nT);for(let i=0;i<nT;i++)need[i]=Math.min(1,c/(env[i]*G+1e-12));
  const mn=new Float32Array(nT).fill(1);for(let i=0;i<nT;i++)if(need[i]<1)for(let j=Math.max(0,i-a);j<=Math.min(nT-1,i+a);j++)if(need[i]<mn[j])mn[j]=need[i];let y=1;const rel=K.pole(.08);for(let i=0;i<nT;i++){y=mn[i]<y?mn[i]:y+(1-y)*rel;lim[i]=y;}
  const z=new Float32Array(nT);let s=0;for(let i=0;i<nT+a;i++){s+=i<nT?lim[i]:1;if(i>a*2)s-=lim[i-2*a-1]??1;if(i>=a)z[i-a]=i>2*a?s/(2*a+1):lim[i-a];}for(let i=0;i<nT;i++){lim[i]=Math.min(1,z[i]);if(lim[i]<worst)worst=lim[i];}}
const fin=x=>{const o=new Float32Array(nT);for(let i=0;i<nT;i++)o[i]=x[i]*gain[i]*G*lim[i];/* (the first and last 8 ms) */const f=Math.round(.008*SR);for(let i=0;i<f;i++){o[i]*=i/f;o[nT-1-i]*=i/f;}return o;};
const d=path.join(dir,'sound',only||raw?'try-'+(only||['all']).join('-'):'');fs.mkdirSync(d,{recursive:true});const out={};for(const s of STEMS){out[s]=P[s].map(fin);if(!only||K.peak(out[s][0]))K.writeWav(path.join(d,s+'.wav'),out[s]);}const mix=[0,1].map(c=>{const o=new Float32Array(nT);for(const s of STEMS)for(let i=0;i<nT;i++)o[i]+=out[s][c][i];return o;});K.writeWav(path.join(d,'mix.wav'),mix);
const st=20;fs.writeFileSync(path.join(d,'desk.json'),JSON.stringify({dur:N.dur,fps:N.D.fps,events:N.events,marks,list,hand:HAND,lifted:20*Math.log10(G),limiter:+(20*Math.log10(worst)).toFixed(2),level:[...lev].map(v=>+v.toFixed(1)),fader:Array.from({length:Math.floor(nT/SR*st)},(_,i)=>+(20*Math.log10(gain[Math.floor(i*SR/st)]*G)).toFixed(2)),cuts:N.cams.map(c=>c.a)}));
console.log(`the whole: peak ${(20*Math.log10(Math.max(...mix.map(x=>K.peak(tp(x)))))).toFixed(2)} dB true peak, limiter ${raw?'off':(20*Math.log10(worst)).toFixed(2)+' dB at the most'} -> ${path.join(d,'mix.wav')}`);
})().catch(e=>{console.error('FAIL '+(e.stack||e));process.exit(1);});
