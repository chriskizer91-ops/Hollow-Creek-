import asyncio,sys,json,time,os
from playwright.async_api import async_playwright
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
async def boot(b,f=''+os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/build/test.html',q='high',vp=(1280,720),mob=False,dsf=1,go=True,car=None):
  c=await b.new_context(viewport={'width':vp[0],'height':vp[1]},device_scale_factor=dsf,is_mobile=mob,has_touch=mob); pg=await c.new_page(); pg.set_default_timeout(400000)
  bad=[]; pg.on('pageerror',lambda e:(bad.append(1),print('ERR',str(e)[:600]))); pg.on('console',lambda m:print('CON',m.type,m.text[:400]) if m.type in('error',) and not bad.append(1) or 'worker' in m.text.lower() else None)
  t0=time.time(); await pg.goto('file://'+f+('?quality='+q if q else ''),wait_until='commit')
  for i in range(150):
    await asyncio.sleep(1)
    if bad: raise SystemExit('page failed to start')
    try:
      if await pg.evaluate("()=>!!window.__game&&!!__game.BOOT.photos&&__ml.MLS.prep>=2"): break
    except Exception: pass
  print('boot',round(time.time()-t0),'s')
  if go:
    if car: await pg.evaluate("(k)=>{const b=[...document.querySelectorAll('#mlPick button')].find(b=>b.dataset.k===k||b.dataset.s===k||new RegExp(k,'i').test(b.textContent));if(b)b.click();}",car)
    await pg.evaluate("()=>document.getElementById('mlGo').click()"); await asyncio.sleep(5)
    await pg.evaluate("()=>{__dyb.setTestInput({steer:0,thr:0,brk:1,hb:1})}")
  return c,pg
# view: dict(name,u,v,yaw, eye=[du,dv,h over ground], look=[du,dv,h]) ; without eye: the chase camera
VJS="""async([V,settle,n])=>{const D=__dyb,A=D.WG.mlA,N=__N,G=D.GAME;window.__cam=null;G.hold=false;if(V.u!==undefined)D.placeCar(A.x+V.u,A.z+V.v,V.yaw||0);
 const W=G.car.world,o={y:0,n:[0,1,0],surf:''};const gy=(x,z)=>{W.groundAt(x,z,o);return o.y};
 if(V.eye){const bx=A.x+V.u,bz=A.z+V.v,c=Math.cos(V.yaw||0),s=-Math.sin(V.yaw||0);const P=q=>{const x=bx+c*q[0]-s*q[1],z=bz+s*q[0]+c*q[1];return [x,(V.abs?D.WG.mlLevel()+q[2]:gy(x,z)+q[2]),z]};
  const e=P(V.eye),l=P(V.look||[0,0,1]);const f=[l[0]-e[0],l[1]-e[1],l[2]-e[2]],L=Math.hypot(...f);window.__cam={eye:e,fwd:f.map(v=>v/L),fov:V.fov};}
 await new Promise(r=>setTimeout(r,settle*1000));
 if(n>0){G.hold=true;for(let i=0;i<n;i++){D.APP.t+=1/60;D.step(1/60);D.render(1/60);if(i%4===3)await new Promise(r=>setTimeout(r,30));}}
 return {res:N.R.iw+'x'+N.R.ih,place:G.place,tris:Math.round(D.APP.tris/1000),s2:[...N.S2().keys()].join()}}"""
async def view(pg,V,out,settle=14):
  r=await pg.evaluate(VJS,[V,settle,11]); 
  await pg.screenshot(path=out,type='jpeg',quality=90); return r
HUDOFF="()=>{const s=document.createElement('style');s.textContent='body>*:not(canvas):not(#stage){visibility:hidden!important}';document.head.appendChild(s)}"
