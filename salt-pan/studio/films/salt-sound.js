/* SALT AND SOUND: twenty seconds in which the sound is the star. No music, no voices.
   One drive, three shots, so that nothing is cut together that did not happen in one go: the truck stands at the edge of the water, starts, crosses a bar of dry salt crust, hits a hand of water,
   comes by close, rolls to a stop in it and is switched off. All its sound is worked out from this drive: sound/README.md */
const air=(mist,veil)=>()=>{THROW.mist=mist;THROW.veil=veil;};
/* the way: a straight line over the bar. at(s,d): s metres from where it stands, d metres to its right */
const U0=-84,V0=1476,A0=75*Math.PI/180,at=(s,d=0)=>[U0+Math.cos(A0)*s+Math.sin(A0)*d,V0-Math.sin(A0)*s+Math.cos(A0)*d];
const T0=2;   /* the film begins at this second of the drive */
/* the driver. The key at KEY, away at GO, the key again at OFF (seconds of the film). In between as fast as the line says (metres from the start: metres a second). He changes up himself at UP turns a
   minute, in low range; and stays in the gear when he brakes, for the stop at STOP[1] */
const KEY=3,GO=4.95,OFF=15.9,UP=3200,line=[[0,3.2],[4,5.4],[12,9.6],[22,11.2],[35,10.8],[43,9],[49,9],[62.2,12]],STOP=[62.2,73];
const want=s=>{for(let i=1;i<line.length;i++)if(s<line[i][0]){const a=line[i-1],b=line[i];return a[1]+(b[1]-a[1])*(s-a[0])/(b[0]-a[0]);}return line[line.length-1][1];};
const drive=(()=>{let thr=0,brk=0,last=0;const f=(T,car)=>{if(T<1e-9)thr=brk=last=0;const t=T-T0,u=car.p[0]-F.A.x-U0,v=car.p[2]-F.A.z-V0,s=u*Math.cos(A0)-v*Math.sin(A0),d=u*Math.sin(A0)+v*Math.cos(A0),V=F.fast(car),h={steer:0,thr:0,brk:0,hb:0};
  if(t>21)return null;h.ign=Math.abs(t-KEY)<1/120||Math.abs(t-OFF)<1/120;
  if(t<GO){h.hb=1;return h;}
  h.steer=F.cl(-(F.wrap(A0-F.yaw(car))+Math.atan2(d,9))*2.2,-1,1);
  let a=0,b=0;if(s<STOP[0]){const x=want(s)-V;a=x<-1.2?0:F.cl(.14+x*.13+(s>47?.16:0),0,s<1.6?.24:.5);}else{const left=Math.max(.3,STOP[1]-s);b=F.cl(V*V/2/left/6.2,0,.95);if(V<1.6)b=.42;}
  thr+=F.cl(a-thr,-5/60,(s<1.6?.6:1.6)/60);brk+=F.cl(b-brk,-3/60,4/60);h.thr=thr;h.brk=s<STOP[0]?0:brk;
  if(car.pt.rpm>UP&&car.pt.gear<3&&T-last>.4){h.up=true;last=T;}
  if(V<.2&&s>STOP[0])h.hb=1;return h;};f.note=JSON.stringify([line,STOP,KEY,GO,OFF,UP,U0,V0,T0]);return f;})();
F.take('bar',{u:at(0)[0],v:at(0)[1],yaw:A0,hour:6.1,hands:drive,before:()=>{const t=GAME.car,p=t.pt;p.st='off';p.we=p.rpm=p.rpmOut=0;p.locked=false;p.engage=0;p.auto=false;if(!t.low)mlLow(t);}});
/* stands low over the water and looks after the truck; when it has stopped the lens goes in on it, slowly */
const near=(()=>{const A=[61.5,3.1,.42],B=[72.6,2.4,.62];let q=null,n=null;const f=(T,dt,t)=>{if(n!==F.run){n=F.run;q=null;}const k=(x=>1-(1-x)**2.2*(1+1.2*x))(F.cl((F.s-2.6)/7.2)),p=A.map((v,i)=>v+(B[i]-v)*k),[u,v]=at(p[0],p[1]),x=F.A.x+u,z=F.A.z+v,eye=[x,Math.max(RANCH.W.heightAt(x,z)+.1,CREW.floor(x,z)-.12)+p[2],z],M=t.M,
  aim=[-.2-.6*k,.05-.32*k,.3*k],g=[0,1,2].map(i=>t.p[i]+M[i*3]*aim[0]+M[i*3+1]*aim[1]+M[i*3+2]*aim[2]),e=1-Math.exp(-dt*9);if(!q)q=g.slice();else for(let i=0;i<3;i++)q[i]+=(g[i]-q[i])*e;
  const w=i=>.004*(Math.sin(F.s*1.31+i*2.1)*.5+Math.sin(F.s*2.17+i*4.7)*.3+Math.sin(F.s*3.73+i*1.3)*.2);return {eye:eye.map((v,i)=>v+w(i)),at:q.map((v,i)=>v+w(i+4)*2),mm:30};};f.note=String([A0,at]);return f;})();
F.shot('wait',0,6.3,{take:'bar',at:T0,each:air(.6,.6),cam:F.stand([...at(-6.3,3.9),.40],{mm:30,aim:[.3,.0,0],ease:3,hand:.004})});
F.shot('crust',6.3,9.7,{take:'bar',at:T0+6.3,shutter:.35,soft:2,each:air(.35,.4),cam:F.glide({d:3.3,az:114,el:1.5,mm:28,k:12,aim:[-.9,-.55,.7],hand:.01},{d:3.1,az:102,el:1})});
F.shot('water',9.7,20,{take:'bar',at:T0+9.7,shutter:.4,each:air(.6,.7),cam:near});
F.show={title:null,credit:{text:'NOIZY STUDIO PRODUCTIONS',a:17.8,b:19.9,y:.93,dim:.2},fade:[19.55,20]};
