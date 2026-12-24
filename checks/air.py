from shot import *
JS="""async([u,v,yaw,sec,thr])=>{const D=__dyb,G=D.GAME,A=D.WG.mlA;G.hold=false;D.setTestInput({steer:0,thr:0,brk:1,hb:1});D.placeCar(A.x+u,A.z+v,yaw);await new Promise(r=>setTimeout(r,3500));G.hold=true;D.setTestInput({steer:0,thr,brk:0,hb:0});
 const o=[];let air=0,st=null,mx=0;for(let i=0;i<sec*60;i++){D.step(1/60);const t=G.car,c=t.wheels.some(w=>w.contact),g=t.world.heightAt?t.world.heightAt(t.p[0],t.p[2]):__dyb.RANCH?0:0;if(!c){if(!air)st=[i/60,t.p[0]-A.x,t.speed*2.237];air+=1/60;}else{if(air>.25)o.push(`t${st[0].toFixed(1)} u${st[1].toFixed(0)} ${st[2].toFixed(0)}mph air ${air.toFixed(2)}s ${(t.p[0]-A.x-st[1]).toFixed(0)}m up${t.M[5]?t.M[4].toFixed(2):''}`);air=0;}}
 const t=G.car;return {air:o,end:[(t.p[0]-A.x)|0,(t.p[2]-A.z)|0],mph:(t.speed*2.237)|0,up:t.M[4].toFixed(2)}}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); c,pg=await boot(b,q='mobile',vp=(300,200))
    for a in ([430,470,0,10,.55],[430,470,0,10,1],[430,560,0,10,.7],[430,240,0,10,.7],[430,640,0,10,.7],[780,480,3.1416,10,.7],[0,950,-1.571,10,1],[-90,0,3.1416,12,1]):
      print(a,await pg.evaluate(JS,a),flush=True)
    await b.close()
asyncio.run(main())
