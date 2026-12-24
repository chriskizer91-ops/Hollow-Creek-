# what a truck can hit, and what a straight fast cross-country drive really hits: haz.py old|new
from shot import *
import os
T=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/build/test.html'
F=dict(new=T,old=os.environ.get('OLD',T)) # OLD=another version's test.html, to compare
JS="""async([u,v,yaw,sec])=>{const D=__dyb,N=__N,G=D.GAME,A=D.WG.mlA;window.__cam=null;G.hold=false;D.setTestInput({steer:0,thr:0,brk:1,hb:1});D.placeCar(A.x+u,A.z+v,yaw);await new Promise(r=>setTimeout(r,4000));const t=G.car,near=t.world.colliders,seen=new Set(),rad=[],lows=[];
 for(let x=-9;x<=9;x++)for(let z=-9;z<=9;z++)for(const c of near.near(t.p[0]+x*14,t.p[2]+z*14)||[]){if(!seen.has(c)){seen.add(c);if(((c.top||99)-t.p[1])<2.2)lows.push([(c.x-A.x)|0,(c.z-A.z)|0,+(c.r||9).toFixed(2),+((c.top||99)-t.p[1]).toFixed(1)].join('/'));rad.push([+(c.r||9).toFixed(2),+((c.top||99)-t.p[1]).toFixed(1)]);}}
 const low=rad.filter(a=>a[1]<2.2).length,tall=rad.length-low;
 G.hold=true;const V=20;t.v[0]=Math.cos(yaw)*V;t.v[2]=-Math.sin(yaw)*V;for(const w of t.wheels)w.w=V/w.R;t.pt.gear=3;let flips=0,hits=0,dist=0,cool=0;let pv=t.speed,tr=[],why='';
 for(let i=0;i<sec*60;i++){D.setTestInput({steer:.12*Math.sin(i/50),thr:.8,brk:0,hb:0});const o=[...t.p];D.step(1/60);dist+=Math.hypot(t.p[0]-o[0],t.p[2]-o[2]);cool-=1/60;
  if(cool<=0){for(const c of near.near(t.p[0],t.p[2])||[])if(c.t==='c'&&Math.hypot(c.x-t.p[0],c.z-t.p[2])<c.r+1.9&&c.top>t.p[1]-.6&&pv-t.speed>.5){hits++;cool=1;break;}}
  const o2={y:0,n:[0,1,0],surf:''};t.world.groundAt(t.p[0],t.p[2],o2);tr.push([i,(t.p[0]-A.x)|0,(t.p[2]-A.z)|0,(pv*2.24)|0,'up'+t.M[4].toFixed(2),'h'+(t.p[1]-o2.y).toFixed(1),'gy'+o2.y.toFixed(1),'c'+t.wheels.filter(w=>w.contact).length,t.wheels[0].surf].join('/'));pv=t.speed;if(t.M[4]<.2){flips++;why=tr.slice(-110).filter((a,j)=>j%9===0).join(' ');break;}if(i%40===39)await new Promise(r=>setTimeout(r,60));}
 return {lowSolid:low,tallSolid:tall,hits,flips,m:dist|0,why,lows:lows.join(' ')}}"""
P=[[-300,-100,2.2,14],[-500,-200,-.6,14],[150,-300,2.9,14],[350,100,3.0,14],[-50,350,.9,14],[500,250,2.2,14],[-90,0,3.14,14],[-120,-20,2.6,14],[-226,-70,1.0,14],[200,250,-1.57,14],[-300,300,0,14],[250,150,1.57,14],[60,-65,3.14,14],[-400,100,.5,14],[372,440,0,14],[0,960,-1.571,14],[100,1150,-1.2,14],[-150,1100,-1.571,14]]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); c,pg=await boot(b,f=F[sys.argv[1]],q='mobile',vp=(300,200),car=sys.argv[2] if len(sys.argv)>2 else None); T=dict(lowSolid=0,tallSolid=0,hits=0,flips=0,m=0)
    for a in P:
      r=await pg.evaluate(JS,a); print(sys.argv[1],a,r,flush=True)
      for k in T: T[k]+=r[k]
    print(sys.argv[1],'TOTAL',T); await b.close()
asyncio.run(main())
