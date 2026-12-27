/* the endless flats, for check.py part 4: drive out of the square of soil and back; the ground you feel must be the ground that is drawn, the ruts must stay, and winch, RESET and the tow must work 5 km out */
async()=>{const J=await __ev(`(async()=>{const D=__dyb,t=GAME.car,R={},o={y:0,n:[0,1,0],surf:''},Z={};const held=GAME.hold;GAME.hold=true;
const yaw=()=>{const q=t.q,fx=1-2*(q[1]*q[1]+q[2]*q[2]),fz=2*(q[0]*q[2]-q[3]*q[1]);return Math.atan2(-fz,fx);},rut=(x,z)=>mlRut(Math.floor((x-MLS.x0)/MLS.C),Math.floor((z-MLS.z0)/MLS.C)),mark=[];let off=0,slow=0,moved=0,was='';
const go=async(X,Q,sec,rec)=>{for(let i=0;i<sec*60;i++){const p=t.p;let e=Math.atan2(-(Q-p[2]),X-p[0])-yaw();e=Math.atan2(Math.sin(e),Math.cos(e));D.setTestInput({steer:clamp(-e*2.2,-1,1),thr:Math.abs(e)>.6?.5:1,brk:0,hb:0});D.APP.t+=1/60;const a=performance.now();D.step(1/60);const k=FLATS.sx+','+FLATS.sz;if(k!==was){if(was)slow=Math.max(slow,performance.now()-a);was=k;moved++;}
 if(rec&&i%10===9)for(let k=-8;k<=8;k++){const y=yaw(),x=p[0]-3*Math.cos(y)+k*.12*Math.sin(y),z=p[2]+3*Math.sin(y)+k*.12*Math.cos(y),r=rut(x,z);if(Math.abs(r)>.004)mark.push([x,z,r]);}
 if(i%6===0){t.world.groundAt(p[0]+4,p[2]+3,o);WG.mlZone(p[0]+4,p[2]+3,Z);off=Math.max(off,Math.abs(o.y-Z.h-WG.mlA.h0));}
 if(i%4===3)await new Promise(r=>setTimeout(r,2));if(Math.hypot(X-p[0],Q-p[2])<25)break;}};
placeCar(900,300,0);await go(1500,300,30,true);await go(1560,420,12);await go(940,340,40);let kept=0;for(const m of mark)if(Math.abs(rut(m[0],m[1])-m[2])<.004)kept++;
R['the square of soil goes along']=[moved>4,moved+' steps'];R['the ground beside the truck is where it is drawn']=[off<.06,Math.round(off*1000)+' mm'];R['the ruts are still there after a trip']=[mark.length>40&&kept/mark.length>.85,kept+' of '+mark.length];
const run=async(s,inp)=>{for(let i=0;i<s*60;i++){D.setTestInput(Object.assign({steer:0,thr:0,brk:0,hb:0},inp||{}));D.APP.t+=1/60;D.step(1/60);if(i%8===7)await new Promise(r=>setTimeout(r,2));}},deep=()=>{WG.mlZone(t.p[0],t.p[2],Z);return Z.wl-Z.h;};
let c=[0,0],bd=0;for(let k=0;k<40000;k++){const u=3000+(k*7919%4001),v=-4000+(k*104729%4003);WG.spFlats(u,v,Z);if(-Z.h>bd){bd=-Z.h;c=[u,v];}}
placeCar(c[0],c[1],0);await run(3);MLR.stuck=true;MLR.stuckT=3;MLR.freeT=0;await run(.6);const b=MLR.can;mlrHookUp();const d0=MLR.winch?MLR.winch.d:0;await run(6);R['winch, 5 km out']=[b==='WINCH'&&d0>6&&MLR.winch&&MLR.winch.d<d0-1.5,b+' '+d0.toFixed(1)+' m, then '+(MLR.winch?MLR.winch.d.toFixed(1):'off')];
placeCar(c[0],c[1],0);await run(.5);t.mlDrowned=1;await run(.1);resetCar();await run(.5);R['RESET, 5 km out']=[deep()<.3,'from '+bd.toFixed(1)+' m deep to '+deep().toFixed(2)];
mlrHome();await run(.5);R['the tow home']=[Math.hypot(t.p[0]-HOME[0],t.p[2]-HOME[1])<30,[Math.round(t.p[0]),Math.round(t.p[2])]];
WG.spFlats(200000,-150000,Z);R['still flats, 250 km out']=[isFinite(Z.h)&&Z.h<.3&&Z.h>-2.4,+Z.h.toFixed(3)];GAME.hold=held;D.setTestInput(null);return JSON.stringify(R);})()`);return J;}
