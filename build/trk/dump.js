const fs=require('fs');global.window=global;global.self=global;
const X=new Function(fs.readFileSync('/tmp/S2KIT_SRC.js','utf8')+'\n;\n'+fs.readFileSync('/tmp/S2MAKE_SRC.js','utf8')+'\nreturn {K:window.KIT,make:s2Make};')();
for(const k of ['crawler','stock']){const r=X.make(X.K,k).msg;const o={info:r.info,p:{}};
 for(const n in r.pieces){const p=r.pieces[n],nv=p.mat.length;const map=new Map(),keep=[],idx=new Uint32Array(nv);const pal=new Map(),pl=[];const f=new Float32Array(1);
  const pi=new Uint32Array(nv);for(let i=0;i<nv;i++){const c=[0,1,2,3].map(q=>Math.round(p.col[i*4+q]*512)/512).join();let j=pal.get(c);if(j===undefined){j=pl.length;pal.set(c,j);pl.push(c.split(',').map(Number));}pi[i]=j;}
  for(let i=0;i<nv;i++){const a=i*3,key=Math.round(p.pos[a]*2e4)+','+Math.round(p.pos[a+1]*2e4)+','+Math.round(p.pos[a+2]*2e4)+','+Math.round(p.nrm[a]*40)+','+Math.round(p.nrm[a+1]*40)+','+Math.round(p.nrm[a+2]*40)+','+p.mat[i]+','+pi[i];let j=map.get(key);if(j===undefined){j=keep.length;map.set(key,j);keep.push(i);}idx[i]=j;}
  const m=keep.length,pos=new Float32Array(m*3),nrm=new Float32Array(m*3),mat=new Float32Array(m),pidx=new Uint32Array(m);keep.forEach((i,j)=>{for(let q=0;q<3;q++){pos[j*3+q]=p.pos[i*3+q];nrm[j*3+q]=p.nrm[i*3+q];}mat[j]=p.mat[i];pidx[j]=pi[i];});
  for(const [e,a] of [['pos',pos],['nrm',nrm],['mat',mat],['pi',pidx],['idx',idx]])fs.writeFileSync(`${k}_${n}.${e}`,Buffer.from(a.buffer));o.p[n]={nv:m,nt:nv/3,pal:pl};
  console.log(k,n,'tris',nv/3,'verts',m,'colours',pl.length,'mats',new Set(p.mat).size);}
 fs.writeFileSync(k+'.json',JSON.stringify(o));}
