"""same.py <page> <page>: the same hands on the wheel, step for step, on two versions: do both trucks end in exactly the same place?
(the truck's own physics on firm made-up ground, so nothing else can differ: every level, 40 seconds of steering, gas, brake, bumps and a drop)"""
from shot import *; import check as C
JS="""()=>{const E=__ev,out={};for(const lv of ['real','middle','kids'])for(const k of ['crawler','stock']){
  const surf=['grass','strip','dirt','sand','mud','rock'],H=(x,z)=>.25*Math.sin(x*.09)+.18*Math.sin(z*.13+1)+.04*Math.sin(x*1.9)+(x>120&&x<135?1.4:0);
  const c=E("(k=>{const i=rigBuild('suv',presetRig(k)),c=buildChassis(i,null),v=new Vehicle(c,specOf(i),null);v.build=BUILDS[i];return v;})")(k);
  const nrm=(x,z,n)=>{const a=(H(x+.1,z)-H(x-.1,z))/.2,b=(H(x,z+.1)-H(x,z-.1))/.2,l=Math.hypot(a,1,b);n[0]=-a/l;n[1]=1/l;n[2]=-b/l;};
  c.world={grip:null,colliders:{near:()=>[]},contact(hp,dn,fw,R,maxT,hit){const y=H(hp[0],hp[2]);const t=(hp[1]-y)/Math.max(.2,-dn[1]);if(t>maxT)return false;if(hit.t=t,t<0)hit.t=0;hit.p[0]=hp[0]+dn[0]*t;hit.p[1]=y;hit.p[2]=hp[2]+dn[2]*t;nrm(hit.p[0],hit.p[2],hit.n);hit.surf=surf[Math.abs(Math.floor(hp[0]/40))%6];hit.off=0;hit.lp=0;return true;},
    ground(x,z,o){o.y=H(x,z);nrm(x,z,o.n);o.surf='grass';return o;},groundAt(x,z,o){return this.ground(x,z,o);},heightAt:H};
  c._collide=()=>{};c.setAssists(lv);c.place([0,H(0,0)+.1,0],0);c.pt.st='run';c.pt.running=true;let s=0,R0=0,gr=0;
  for(let i=0;i<120*40;i++){const t=i/120;c.step(1/120,{steer:.8*Math.sin(t*.9)*Math.sin(t*.31),thr:t%9<6?1:0,brk:t%9>7?1:0,hb:t%13>12?1:0,nos:false});if(c.M[4]<.2||c.p[1]<H(c.p[0],c.p[2])+.15){R0++;c.place([c.p[0],H(c.p[0],c.p[2])+.1,c.p[2]],0);c.pt.st='run';c.pt.running=true;}gr+=c.wheels.filter(w=>w.contact).length/4;if(i%60===0)s=s*31%1e9+Math.abs(c.p[0]*7.1+c.p[2]*3.3);}
  out[lv+' '+k]=[...c.p,...c.v,...c.q,s,R0,gr].map(v=>v.toString());}
  return JSON.stringify(out);}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); R=[]
    for f in sys.argv[1:3]:
        C.PAGE=f; c,pg=await C.page(b,(300,200)); R.append(json.loads(await pg.evaluate(JS))); await c.close()
    n=0
    for k in R[0]: e=R[0][k]==R[1][k]; n+=e; print('same to the last digit' if e else 'DIFFERENT',k,R[0][k][:3],'set upright',R[0][k][-2],'times, wheels on the ground',round(float(R[0][k][-1])/48),'% of the time','' if e else R[1][k][:3])
    await b.close(); sys.exit(0 if n==len(R[0]) else 1)
asyncio.run(main())
