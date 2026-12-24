# film.py out quality WxH tod shots...   a shot: name
import sys,os
from shot import *
# start u,v,yaw, thr, steer(after), when: ('air',s) seconds in the air | ('land',s) after landing | ('t',s) ; camera in the truck's heading frame: eye [ahead,side,up], look [ahead,side,up], fov
A=dict(
 jump=(430,470,0,1,0,('air',.55),[9,-7,-1.1],[0,0,.2],50),
 jumpback=(430,470,0,1,0,('air',.5),[15,2.6,-.6],[0,0,.4],42),
 land=(430,470,0,1,0,('land',.16),[7,-8,.7],[-1,0,.6],50),
 slide=(560,640,1.2,1,.5,('t',5.2),[7,-8,.9],[-1,0,.5],52),
 mirror=(-272,-262,2.95,1,0,('t',5.6),[9,-7.5,.75],[-1,0,.7],50),
 mirrorside=(-272,-262,2.95,1,0,('t',5.6),[1.5,-11,1.0],[-.6,0,.7],44),
 mirrorturn=(-272,-262,2.95,.9,.35,('t',6.4),[8,-9,1.1],[-1,0,.6],52),
 skip=(140,-102,.42,1,0,('t',6.75),[8,-7,.9],[-1,0,.5],50),
 skipown=(140,-102,.42,1,0,('t',7.15),[1,-9,.8],[-1,0,.5],50),
 wake=(250,-150,.42,.42,0,('t',7.0),[9.5,-6,1.6],[-.6,0,.4],48),
 wakehi=(250,-150,.42,.42,0,('t',7.5),[-9,-6,5.5],[1,0,-.2],52),
 grass=(-150,-60,3.0,.9,0,('t',4.6),[9,-6.5,.7],[0,0,.7],48),
 grasswide=(-150,-60,3.0,.9,0,('t',4.6),[16,-15,2.6],[0,0,.8],40),
 gumbo=(-262,640,3.1416,1,.15,('t',4.2),[7,-6,.9],[-.5,0,.6],50),
 soup=(-500,618,3.1416,1,0,('t',3.4),[8,-6,.9],[-.5,0,.6],50),
 bog=(-20,-215,.2,1,0,('t',3.4),[7,-6,.9],[-.5,0,.6],50),
 ruts=(110,400,0,1,0,('t',3.4),[7,-6,.9],[-.5,0,.6],50),
 salt=(0,-900,1.571,1,0,('t',6),[12,-5,.6],[0,0,.7],38),
 saltlow=(300,-1000,1.571,1,0,('t',5),[7,-5.5,1.1],[0,0,.5],50),
 brine=(0,0,0,0,0,('t',1),[7,-5.5,1.1],[0,0,.5],50),
 dune=(-60,930,-1.571,1,0,('t',8),[-13,-5,2.2],[4,0,1.6],58),
)
JS="""async([S,NF])=>{const [u,v,yaw,thr,steer,when,eye,look,fov]=S,D=__dyb,N=__N,G=D.GAME,A=D.WG.mlA;window.__cam=null;G.hold=false;D.setTestInput({steer:0,thr:0,brk:1,hb:1});D.placeCar(A.x+u,A.z+v,yaw);await new Promise(r=>setTimeout(r,7000));G.hold=true;
 let air=0,big=0,after=-1,T=0;const t=G.car,done=()=>when[0]==='t'?T>=when[1]:when[0]==='air'?air>=when[1]:after>=when[1];
 while(!done()&&T<16){D.setTestInput({steer:T>3?steer:0,thr,brk:0,hb:0});D.APP.t+=1/60;D.step(1/60);N.camUpdate(1/60);T+=1/60;const c=t.wheels.some(w=>w.contact);if(!c){air+=1/60;big=Math.max(big,air);}else{if(big>.5&&after<0)after=0;air=0;}if(after>=0)after+=1/60;}
 const M=t.M,o={y:0,n:[0,1,0],surf:''},V=t.v,L=Math.hypot(V[0],V[2])||1,c=V[0]/L,s=V[2]/L,Q=q=>{const x=t.p[0]+c*q[0]-s*q[1],z=t.p[2]+s*q[0]+c*q[1];t.world.groundAt(x,z,o);return [x,Math.max(t.p[1]-.8+q[2],o.y+.35),z]};
 const e=Q(eye),l=[0,1,2].map(i=>0);const p0=t.p.slice();const lk=[t.p[0]+c*look[0]-s*look[1],t.p[1]-.8+look[2],t.p[2]+s*look[0]+c*look[1]],f=[lk[0]-e[0],lk[1]-e[1],lk[2]-e[2]],q=Math.hypot(...f);window.__cam=window.__own?null:{eye:e,fwd:f.map(a=>a/q),fov:fov*Math.PI/180};
 const st={mph:(t.speed*2.237).toFixed(0),surf:t.wheels[0].surf,wd:(t.wheels[0].mlWdE||0).toFixed(2),at:[(t.p[0]-A.x)|0,(t.p[2]-A.z)|0],T:T.toFixed(1),up:M[4].toFixed(2),fx:N.HCS.n};
 for(let i=0;i<NF;i++){D.render(1/240);if(i%4===3)await new Promise(r=>setTimeout(r,20));}
 st.tris=Math.round(D.APP.tris/1000);return st}"""
async def main():
  out,q,sz,tod=sys.argv[1:5];names=sys.argv[5].split(',');car=sys.argv[6] if len(sys.argv)>6 else None;vp=tuple(int(x) for x in sz.split('x'));mob=q=='phone'
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS)
    c,pg=await boot(b,q='' if mob else q,vp=vp,mob=mob,dsf=2.625 if mob else 1,car=car)
    await pg.evaluate("(m)=>{const R=__N.RESO,g=__N.R;R.enabled=false;R.scale=m?R.max:1;const cv=document.querySelector('canvas');g.resize(cv.width,cv.height,R.scale);__N.GFXW.said=true}",mob)
    await pg.evaluate("(t)=>{if(t!=='-'){__dyb.APP.tod=t;__dyb.applyTod(t)}}",tod); await pg.evaluate(HUDOFF); await asyncio.sleep(6 if mob else 16)
    for _ in range(60):
      if await pg.evaluate("()=>{const l=__ml.land();return !!(l.soil&&l.at)||!!l.no}"): break
      await asyncio.sleep(2)
    print('soil',await pg.evaluate("()=>JSON.stringify(__ml.land())"))
    if os.environ.get('OWN'): await pg.evaluate('()=>{window.__own=1}')
    for n in names:
      try: print(n,await pg.evaluate(JS,[list(A[n]),int(os.environ.get('NF','14'))]),flush=True); await pg.screenshot(path=f'{out}_{n}.jpg',type='jpeg',quality=92)
      except Exception as e: print(n,str(e)[:200])
    await b.close()
if __name__=='__main__': asyncio.run(main())
