/* two lighter index lists over the phone truck's own points: s = for its shadow only (positions), f = for a few metres away */
import fs from 'fs';import zlib from 'zlib';import {MeshoptSimplifier as S,MeshoptEncoder as E,MeshoptDecoder as D} from 'meshoptimizer';await S.ready;await E.ready;await D.ready;
const EF=+process.argv[2]||.005,ES=+process.argv[3]||.008;
for(const k of ['crawler','stock']){const J=JSON.parse(fs.readFileSync(k+'.lowj')),B=new Uint8Array(zlib.inflateRawSync(fs.readFileSync(k+'.low')));const out={},bl=[];let off=0,T=[0,0,0];
 for(const n in J.p){const q=J.p[n],vb=new Uint8Array(q.nv*12),ib=new Uint8Array(q.ni*4);D.decodeVertexBuffer(vb,q.nv,12,B.subarray(q.v[0],q.v[0]+q.v[1]));D.decodeIndexBuffer(ib,q.ni,4,B.subarray(q.x[0],q.x[0]+q.x[1]));
  const dv=new DataView(vb.buffer),nv=q.nv,pos=new Float32Array(nv*3),at=new Float32Array(nv*4),I=new Uint32Array(ib.buffer);
  for(let i=0;i<nv;i++){for(let a=0;a<3;a++){pos[i*3+a]=q.mn[a]+(q.mx[a]-q.mn[a])*dv.getUint16(i*12+a*2,true)/65535;at[i*4+a]=dv.getInt8(i*12+6+a)/127;}at[i*4+3]=vb[i*12+11]/255;}
  const mp=new Map(),rm=new Uint32Array(nv);for(let i=0;i<nv;i++){const h=dv.getUint32(i*12,true)+'_'+dv.getUint16(i*12+4,true);let j=mp.get(h);if(j===undefined)mp.set(h,j=i);rm[i]=j;}
  const sc=S.getScale(pos,3),W=[];for(let t=0;t<I.length;t+=3){const a=rm[I[t]],b=rm[I[t+1]],c=rm[I[t+2]];if(a!==b&&b!==c&&a!==c)W.push(a,b,c);}
  const TS={body:26000,hood:900,wheel:2600,brake:300,bodyG:300}[n]*3;let [s,es]=S.simplifySloppy(new Uint32Array(W),pos,3,null,TS,.05);
  const wt=n==='wheel'?.10:.12;const [f,ef]=S.simplifyWithAttributes(I,pos,3,at,4,[wt,wt,wt,.06],null,0,EF/sc,['Prune']);
  const enc=x=>{const y=new Uint32Array(x);E.reorderMesh;const b=E.encodeIndexBuffer(new Uint8Array(y.buffer),y.length,4);const r=[off,b.length,y.length];bl.push(Buffer.from(b));off+=b.length;return r;};
  out[n]={s:n==='bodyG'?null:enc(s),f:enc(f)};const m=n==='wheel'||n==='brake'?4:1;T[0]+=I.length/3*m;T[1]+=n==='bodyG'?0:s.length/3*m;T[2]+=f.length/3*m;
  console.log(k,n,I.length/3|0,'shadow',s.length/3|0,(es*sc*1000).toFixed(1)+'mm','far',f.length/3|0,(ef*sc*1000).toFixed(1)+'mm');}
 const bin=zlib.deflateRawSync(Buffer.concat(bl),{level:9});console.log(k,'TOTAL',T.map(x=>x|0).join(' / '),'KB',bin.length>>10);fs.writeFileSync(k+'.lod',bin);fs.writeFileSync(k+'.lodj',JSON.stringify(out));}
