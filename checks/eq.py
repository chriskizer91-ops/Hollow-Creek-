import sys; from shot import *
JS="""async()=>{const D=__dyb,N=__N,G=D.GAME,A=D.WG.mlA,E=__ev;window.__cam=null;const out={};
 const place=async(u,v,y)=>{G.hold=false;D.setTestInput({steer:0,thr:0,brk:0,hb:1});D.placeCar(A.x+u,A.z+v,y);await new Promise(r=>setTimeout(r,7000));G.hold=true;};
 const drive=async(n,thr)=>{for(let i=0;i<n;i++){D.setTestInput({steer:.25*Math.sin(i/25),thr,brk:0,hb:0});D.APP.t+=1/45;D.step(1/45);D.render(1/45);if(i%4===3)await new Promise(r=>setTimeout(r,0));}};
 const M=E('MLS');
 for(const [nm,u,v,y] of [['grass',-150,-60,3],['mud',-262,640,3.14],['rut',70,440,1.571]]){await place(u,v,y);await drive(150,.8);
  /* blocks: as the page would make them */
  let bad=0,nb=0;const Z={};for(const [key,B] of M.blocks){const bi=key%M.NB,bj=(key/M.NB)|0;nb++;for(let k=0;k<4096;k+=7){const i=k&63,j=k>>6;D.WG.mlZone(M.x0+(bi*64+i+.5)*M.BC-A.x,M.z0+(bj*64+j+.5)*M.BC-A.z,Z);if(Math.fround(Z.h)!==B.h[k]||Math.fround(Z.wl)!==B.wl[k]||Math.fround(Math.min(4,Z.trail))!==B.td[k])bad++;}}
  /* everything waiting sent, then the graphics card's copy against the soil's own numbers */
  E('mlUploadCap=1e9');E('mlUpload()');E('mlUploadCap=4');const gl=N.R.gl,fb=gl.createFramebuffer(),NW=M.NW,X={};
  for(const w of ['w0','w1']){gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,M[w],0);const a=new Float32Array(NW*NW*4);gl.readPixels(0,0,NW,NW,gl.RGBA,gl.FLOAT,a);X[w]=a;}gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.deleteFramebuffer(fb);
  let er=0,eh=0,ec=0,ew=0,n=0,cells=0;const S=E('hcSlots'),mb=E('mlBase');for(let s=0;s<S.length;s++){const q=S[s];if(q<0)continue;const ti=q%M.NT,tj=(q/M.NT)|0,t=M.tiles[q],sx=(ti*64)%NW,sz=(tj*64)%NW;n++;
   for(let k=0;k<4096;k+=(t?1:37)){const i=k&63,j=k>>6,o=((sz+j)*NW+sx+i)*4;eh=Math.max(eh,Math.abs(X.w1[o]-mb(M.x0+(ti*64+i+.5)*M.C,M.z0+(tj*64+j+.5)*M.C)));const r=t?t.r[k]:0;er=Math.max(er,Math.abs(X.w0[o]-r));if(t){cells++;ec=Math.max(ec,Math.abs(X.w0[o+1]-t.ch[k]/255));if(!(t.ft&&M.clock-t.ft[k]<3)&&t.wt[k]>-9000)ew=Math.max(ew,Math.abs(X.w0[o+3]-t.wt[k]));}}}
  out[nm]={blocks:nb,blockDiffs:bad,byWorker:M.bmade,squares:n,trackedCells:cells,rutErr_mm:+(er*1000).toFixed(3),groundErr_mm:+(eh*1000).toFixed(2),churnErr:+ec.toFixed(3),wetErr:+ew.toFixed(3),glerr:gl.getError()};}
 return out}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS)
    c,pg=await boot(b,q='mobile',vp=(300,140),mob=True)
    for k,v in (await pg.evaluate(JS)).items(): print(k,v)
    print(await pg.evaluate("()=>({s2:[...__N.S2().keys()],low:__ev('Object.keys(HCLOW).map(k=>[k,!!HCLOW[k].S,HCLOW[k].S&&HCLOW[k].S.sh&&HCLOW[k].S.sh.tris,HCLOW[k].S&&HCLOW[k].S.far&&HCLOW[k].S.far.tris])')})"))
    await b.close()
asyncio.run(main())
