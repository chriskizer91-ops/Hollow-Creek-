/* loaded into the game by set.js: SHOT.go({...}) puts truck, camera and hour where they are wanted and draws until the picture has settled
   u,v,yaw: the truck (metres from the land's middle; heading 0 east, a quarter turn north); eye:[forward,right,up],look:[...] beside it, no eye: the chase camera; fov; n: pictures drawn; hour
   drive:{thr,steer,brk,s} drives for s seconds first; ui:1 keeps the buttons */
window.SHOT={ui(on){let s=document.getElementById('shotcss');if(!s){s=document.createElement('style');s.id='shotcss';document.head.appendChild(s);}s.textContent=on?'':'body>*:not(canvas#gl):not(#stage){visibility:hidden!important}';},
 async go(V={}){const D=__dyb,A=D.WG.mlA,G=D.GAME,W=G.car.world,o={y:0,n:[0,1,0],surf:''},gy=(x,z)=>{W.groundAt(x,z,o);return o.y;};window.__cam=null;SHOT.ui(V.ui);
  G.hold=true;if(V.hour!==undefined&&CLOCK){const p=CLOCK.set(V.hour,true);for(let i=0;i<200&&CLOCK.jump!=null;i++){CLOCK.tick(0);await new Promise(r=>setTimeout(r,30));}}
  if(V.u!==undefined){D.placeCar(A.x+V.u,A.z+V.v,V.yaw||0);}
  const tick=async(n,inp)=>{D.setTestInput(Object.assign({steer:0,thr:0,brk:inp?0:1,hb:inp?0:1},inp||{}));for(let i=0;i<n;i++){D.APP.t+=1/60;D.step(1/60);if(!inp||i%20===19||V.all)D.render(inp?(V.all?1/60:.1):1/60);if(i%3===2)await new Promise(r=>setTimeout(r,8));}};
  if(V.drive)await tick(Math.round((V.drive.s||3)*60),{thr:V.drive.thr??1,steer:V.drive.steer||0,brk:V.drive.brk||0});
  const set=()=>{if(!V.eye){window.__cam=null;return;}const t=G.car,y=V.abs!==undefined?V.abs:t.yaw!==undefined?t.yaw:(V.yaw||0),f=V.yawcam??(()=>{const q=t.q;const fx=1-2*(q[1]*q[1]+q[2]*q[2]),fz=2*(q[0]*q[2]-q[3]*q[1]);return Math.atan2(-fz,fx);})(),c=Math.cos(f),s=-Math.sin(f);
   const P=q=>{const x=t.p[0]+c*q[0]-s*q[1],z=t.p[2]+s*q[0]+c*q[1];return [x,(V.rel?t.p[1]:Math.max(gy(x,z),V.water?D.WG.mlLevel():-1e9))+q[2],z];},e=P(V.eye),l=P(V.look||[0,0,1]),d=[l[0]-e[0],l[1]-e[1],l[2]-e[2]],L=Math.hypot(...d);window.__cam={eye:e,fwd:d.map(v=>v/L),fov:V.fov};};
  set();try{viewCut();}catch(e){}
  if(V.drive){const n=V.n||14;for(let i=0;i<n;i++){D.setTestInput({steer:V.drive.steer||0,thr:V.drive.thr??1,brk:0,hb:0});D.APP.t+=1/60;D.step(1/60);set();D.render(1/60);if(i%3===2)await new Promise(r=>setTimeout(r,8));}}
  else{for(let i=0;i<(V.n||16);i++){set();D.setTestInput({steer:0,thr:0,brk:1,hb:1});D.APP.t+=1/60;D.step(1/60);D.render(1/60);if(i%3===2)await new Promise(r=>setTimeout(r,20));}}
  const N=__N;return {res:N.R.iw+'x'+N.R.ih,tris:Math.round(D.APP.tris/1000)+'k',at:[Math.round(G.car.p[0]-A.x),Math.round(G.car.p[2]-A.z)],mph:Math.round(Math.hypot(...G.car.v)*2.237),level:N.GFX.level};}};
