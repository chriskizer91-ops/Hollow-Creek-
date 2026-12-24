"""climb.py [stock] [low]: from Things to Do > THE CLIMB, full gas, steering at the summit: does it get there, and how long"""
from shot import *; import check as C
JS="""async(low)=>{const D=__dyb,G=D.GAME,A=D.WG.mlA;window.__cam=null;const E=JSON.parse(__ev("JSON.stringify(mlmDo().find(e=>e.name==='THE CLIMB'))"));__ev("mlmGo(mlmDo().find(e=>e.name==='THE CLIMB'))");await new Promise(r=>setTimeout(r,2500));const c=G.car;G.hold=true;if(low)__ev('setLow(GAME.car,true)');
 const out={at:[Math.round(c.p[0]),Math.round(c.p[2]),Math.round(c.p[1])],place:__ev('placeName(GAME.car.p[0],GAME.car.p[2])'),face:Math.round(Math.atan2(-c.M[6],c.M[0])*57.3),log:[]};let ml=0,T=0,stuck=0,surf={};const S=[3200,8500];
 for(let i=0;i<60*900;i++){const yaw=Math.atan2(-c.M[6],c.M[0]),want=Math.atan2(-(S[1]-c.p[2]),S[0]-c.p[0]);let e=want-yaw;while(e>3.1416)e-=6.2832;while(e<-3.1416)e+=6.2832;D.setTestInput({steer:Math.max(-.6,Math.min(.6,-e*2)),thr:1,brk:0,hb:0});D.step(1/60);T+=1/60;ml=Math.max(ml,Math.acos(Math.max(-1,Math.min(1,c.M[4])))*57.3);surf[c.wheels[0].surf]=(surf[c.wheels[0].surf]||0)+1;
  if(i%1800===0){out.log.push([Math.round(T),Math.round(c.p[1]*3.281),Math.round(c.speed*2.237),Math.round(Math.hypot(S[0]-c.p[0],S[1]-c.p[2]))].join('/'));await new Promise(r=>setTimeout(r,30));}
  if(ml>100){out.over=T;break;}if(c.speed<.5){if(++stuck>900){out.stuck=T;break;}}else stuck=0;if(Math.hypot(S[0]-c.p[0],S[1]-c.p[2])<35){out.top=Math.round(T);break;}}
 out.lean=Math.round(ml);out.ft=Math.round(c.p[1]*3.281);out.surf=surf;out.msg=G.msgs.map(m=>m.t);out.rec=__ev('JSON.stringify(RCREC.d)');return JSON.stringify(out);}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS)
    c,pg=await C.page(b,(300,200)); await C.go(pg,'stock' if 'stock' in sys.argv else 'crawler'); print(await pg.evaluate(JS,'low' in sys.argv),pg.errs); await b.close()
asyncio.run(main())
