# the magazine tests: phys.py old|new [STOCK]
from shot import *
import os
T=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/build/test.html'
F=dict(new=T,old=os.environ.get('OLD',T)) # OLD=another version's test.html, to compare
JS="""async()=>{const D=__dyb,G=D.GAME,A=D.WG.mlA;window.__cam=null;const out={};const t=()=>G.car;const go=(steer,thr,brk,hb)=>{D.setTestInput({steer,thr,brk,hb:hb||0});const c=t(),v0=[...c.v];D.step(1/60);return [(c.v[0]-v0[0])*60,(c.v[1]-v0[1])*60,(c.v[2]-v0[2])*60];};
 const put=async(u,v,yaw,mph)=>{G.hold=false;D.setTestInput({steer:0,thr:0,brk:1,hb:1});D.placeCar(A.x+u,A.z+v,yaw);await new Promise(r=>setTimeout(r,1800));G.hold=true;const c=t();for(let i=0;i<60;i++)go(0,0,1,1);if(mph){const V=mph/2.237;c.v[0]=Math.cos(yaw)*V;c.v[2]=-Math.sin(yaw)*V;for(const w of c.wheels)w.w=V/w.R;let g=1;const e=c.pt.e;while(g<e.nG&&V/c.wheels[0].R*e.gears[g-1]*e.fd*9.55>e.redline*.7)g++;c.pt.gear=g;}};
 const roll=c=>Math.asin(Math.max(-1,Math.min(1,c.M[5])))*57.3,pit=c=>Math.asin(Math.max(-1,Math.min(1,c.M[3])))*57.3,mph=c=>c.speed*2.237;
 const S={salt:[300,-1700,1.571],grass:[-420,-120,.35],dirt:[0,0,0]};
 for(const n of ['salt','grass']){const [u,v,y]=S[n],o={};
  await put(u,v,y,0);let c=t(),T=0,p0=[...c.p],t30=0,t60=0,q=0;while(T<25&&mph(c)<100){go(0,1,0);T+=1/60;if(!t30&&mph(c)>30)t30=T;if(!t60&&mph(c)>60)t60=T;if(t60&&n==='grass')break;}o.surf=c.wheels[0].surf;o.z30=+t30.toFixed(1);o.z60=+t60.toFixed(1);
  await put(u,v,y,60);for(let i=0;i<20;i++)go(0,.25,0);c=t();let s=mph(c),x=[...c.p],mp=0;T=0;while(mph(c)>1&&T<15){go(0,0,1);mp=Math.max(mp,-pit(c));T+=1/60;}o.brakeFt=Math.round(Math.hypot(c.p[0]-x[0],c.p[2]-x[2])*3.281*(60/s)**2);o.diveDeg=+mp.toFixed(1);
  /* skid pad: 40 mph, steering wound on slowly */
  await put(u,v,y,42);let mg=0,mr=0,ml=9;for(let i=0;i<480;i++){c=t();const a=go(Math.min(1,i/300),mph(c)<40?.7:.1,0),R=[c.M[2],c.M[5],c.M[8]],g=Math.abs(a[0]*R[0]+a[2]*R[2])/9.81;if(i>40){c._lat=(c._lat||0)*.93+g*.07;if(c._lat>mg){mg=c._lat;mr=Math.abs(roll(c));}}ml=Math.min(ml,c.M[4]);}o.latG=+mg.toFixed(2);o.rollAt=+mr.toFixed(1);o.minUp=+ml.toFixed(2);c._lat=0;
  /* step steer at 40 */
  await put(u,v,y,40);for(let i=0;i<20;i++)go(0,.25,0);c=t();const yr=[];for(let i=0;i<120;i++){go(.35,.25,0);yr.push(Math.abs(c.w[1]));}const pk=Math.max(...yr.slice(0,90)),ss=yr.slice(80,120).reduce((a,b)=>a+b)/40;o.yawRise90ms=Math.round(yr.findIndex(q=>q>.9*ss)*16.7);o.over=+(pk/ss).toFixed(2);
  out[n]=o;}
 /* drop from a metre */
 {await put(300,-1700,1.571,0);const c=t();c.p[1]+=1;const h0=c.p[1]-1,H=[];let lo=9,b=0,air=0,mxA=0;for(let i=0;i<240;i++){const a=go(0,0,0);H.push(c.p[1]-h0);lo=Math.min(lo,c.p[1]-h0);if(i>25&&!c.wheels.some(w=>w.contact))air++;mxA=Math.max(mxA,a[1]);}
  const pks=[];for(let i=1;i<239;i++)if(H[i]>H[i-1]&&H[i]>=H[i+1]&&H[i]>.012)pks.push(+H[i].toFixed(2));let st=240;while(st>0&&Math.abs(H[st-1])<.01)st--;out.drop={squash:+lo.toFixed(2),rebounds:pks.join(),airFrames:air,settle:+(st/60).toFixed(1),peakG:+(mxA/9.81).toFixed(1)};}
 /* in the air: gas, then brake */
 for(const k of ['gas','brake']){await put(300,-1700,1.571,45);const c=t();c.p[1]+=6;c.v[1]=5;const p1=pit(c);for(let i=0;i<60;i++)go(0,k==='gas'?1:0,k==='brake'?1:0);out['air_'+k]=+(pit(c)-p1).toFixed(1);}
 /* washboard: 6 cm ripples 1.4 m apart, felt through the ground function */
 {await put(300,-1700,1.571,40);const c=t(),W=c.world,og=W.groundAt;W.groundAt=(x,z,o,...r)=>{const q=og(x,z,o,...r);if(o&&typeof o==="object")o.y+=.03*Math.sin(z*6.283/1.4);return q;};let s=0,n=0,cn=0,mx=0;for(let i=0;i<180;i++){const a=go(0,.5,0);if(i>30){s+=a[1]*a[1];n++;cn+=c.wheels.filter(w=>w.contact).length/4;mx=Math.max(mx,Math.abs(a[1]));}}W.groundAt=og;out.washboard={bodyG:+(Math.sqrt(s/n)/9.81).toFixed(2),onGround:+(cn/n).toFixed(2)};}
 return out}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS)
    c,pg=await boot(b,f=F[sys.argv[1]],q='mobile',vp=(300,200),car=sys.argv[2] if len(sys.argv)>2 else None)
    r=await pg.evaluate(JS)
    for k in r: print(' '.join(sys.argv[1:]),k,r[k])
    await b.close()
asyncio.run(main())
