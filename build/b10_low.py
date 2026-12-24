import base64,json,re
# the detailed SUV, thinned here from the full Studio 2 model, for the phone (and for the laptop's first seconds)
D='trk/'
JS=r'''
/* HOLLOW CREEK: THE REAL TRUCK ON THE PHONE. Both Studio 2 SUVs (780,000 and 770,000 triangles), made ahead of time: what can never be
   seen from outside or through the glass is left out, the rest thinned to about 218,000 with the outside kept within about 2 mm, and how
   much daylight reaches each point (from 240 directions) kept with it. Unpacked with meshoptimizer's decoder (MIT, Arseny Kapoulkine) */
const HC_MO=(()=>{const module={exports:{}},exports=module.exports;
@@DEC@@
return module.exports.MeshoptDecoder||module.exports;})();
const HC_LOWD={crawler:[@@J0@@,"@@B0@@"],stock:[@@J1@@,"@@B1@@"]},HCLOW={};
async function hcLowMake(k){const [J,b64]=HC_LOWD[k];await HC_MO.ready;const z=await(await fetch('data:application/octet-stream;base64,'+b64)).blob(),B=new Uint8Array(await new Response(z.stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());
  const I=J.info,S={key:k,info:I,tris:0,low:true};
  for(const nm in J.p){const q=J.p[nm],vb=new Uint8Array(q.nv*12),ib=new Uint8Array(q.ni*4);HC_MO.decodeVertexBuffer(vb,q.nv,12,B.subarray(q.v[0],q.v[0]+q.v[1]));HC_MO.decodeIndexBuffer(ib,q.ni,4,B.subarray(q.x[0],q.x[0]+q.x[1]));
    const d=new DataView(vb.buffer),n=q.nv,pos=new Float32Array(n*3),nrm=new Float32Array(n*3),col=new Float32Array(n*4),mat=new Float32Array(n);
    for(let i=0;i<n;i++){const o=i*12;for(let a=0;a<3;a++){pos[i*3+a]=q.mn[a]+(q.mx[a]-q.mn[a])*d.getUint16(o+a*2,true)/65535;nrm[i*3+a]=d.getInt8(o+6+a)/127;}const c=q.pal[vb[o+10]];col[i*4]=c[0];col[i*4+1]=c[1];col[i*4+2]=c[2];col[i*4+3]=c[3];mat[i]=vb[o+9]-.4*(1-vb[o+11]/255);}
    S[nm]=makeMesh({pos,nrm,col,mat,idx:new Uint32Array(ib.buffer)});S.tris+=q.ni/3*(nm==='wheel'||nm==='brake'?4:1);await new Promise(r=>setTimeout(r,0));}
  S.wheelR=S.wheel;S.brakeR=S.brake;Object.assign(S,{pivot:I.pivot,trans:I.trans,tips:I.tips,hinge:I.hinge,hoodOpen:I.hoodOpen,fx:I.fx,wb:I.wb,pitch:I.pitch,R:I.R,Rr:I.Rr,tw:I.tw,twR:I.twR});
  for(const o in HCLOW)if(o!==k&&touchy&&HCLOW[o].S){const Q=HCLOW[o].S;for(const nm of ['body','bodyG','hood','wheel','brake'])if(Q[nm])freeMesh(Q[nm]);delete HCLOW[o];}
  HCLOW[k].S=S;}
function hcLow(i){const k=s2Key(i);if(!k||!HC_LOWD[k]||typeof DecompressionStream==='undefined')return null;const q=HCLOW[k];if(q)return q.S||null;HCLOW[k]={S:null};hcLowMake(k).catch(e=>{console.warn('truck',e);});return null;}
/* (a tyre a size up on the same rim, as the physics has it) */
const hcWS=(M,k)=>{if(Math.abs(k-1)>.004)for(let i=0;i<8;i++)M[i]*=k;return M;};
'''
def apply(r,S):
    dec=open(D+'node_modules/meshoptimizer/meshopt_decoder.cjs').read()
    j=JS.replace('@@DEC@@',dec)
    for i,k in enumerate(('crawler','stock')):
        J=json.load(open(D+k+'.lowj')); j=j.replace(f'@@J{i}@@',json.dumps(J,separators=(',',':'))).replace(f'@@B{i}@@',base64.b64encode(open(D+k+'.low','rb').read()).decode())
    r("function drawS2World(t,v,dirt,depth,S){",j+"function drawS2World(t,v,dirt,depth,S){")
    r("if(t===GAME.car&&!far&&rcS2Drive()){const S2=s2For(t.bi);if(S2)","if(t===GAME.car&&!far){const S2=(rcS2Drive()?s2For(t.bi):null)||hcLow(t.bi);if(S2)")
    r("    /* what turns */\n    if(pm&&p)SAS_PREV.set(wheelMat(p.M0,x,y,z,p.st,s,w.ang-dA));\n    gl.uniformMatrix4fv(u.uM,false,wheelMat(M0,x,y,z,st,s,w.ang));","    /* what turns */const kw=w.R/(w.front?S.R:S.Rr||S.R);\n    if(pm&&p)SAS_PREV.set(hcWS(wheelMat(p.M0,x,y,z,p.st,s,w.ang-dA),kw));\n    gl.uniformMatrix4fv(u.uM,false,hcWS(wheelMat(M0,x,y,z,st,s,w.ang),kw));")
    # its own soft shade
    r("  float occ=carOcc(vP);s.ao*=occ;float hcShade=0.;\n","  float occ=carOcc(vP);s.ao*=occ;float hcShade=0.;\n  if(uHC>.5){float ca=1.-sat((float(m)-vMat)*2.5);ca=pow(ca,.75);s.ao*=mix(.10,1.,ca);s.diff*=mix(.5,1.,sat(ca*1.6));s.clear*=mix(.15,1.,smoothstep(.05,.5,ca));}\n")
