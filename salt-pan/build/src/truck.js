/* ================= SALT PAN: THE TRUCK =================
   A painting program of its own for everything with an engine (src/truck.glsl). glow: how much of the mud on each corner and each tyre is fresh from the blue
   mud; it goes out as the ruts do. Nothing here is read by the driving */
const TRUCKS=(()=>{
const S={on:true,P:null,body:.8,lamp:1,glow:new Float32Array(4),tread:new Float32Array(4),at:-1,x:0,z:0,zero:new Float32Array(4)};
/* made together with the land's programs, and again when they are */
S.programs=(src,h)=>{S.P=R.G.program('truck',src.VS,src.FS,Object.assign({MLSOIL:1,TRUCK:1},h));};
S.drop=()=>{if(S.P)landDrop([S.P]);S.P=null;};
S.prog=()=>S.on&&S.P||P_LAND;
S.step=t=>{const now=GAME.time;let dt=now-S.at;S.at=now;const px=t.p[0],pz=t.p[2],far=Math.hypot(px-S.x,pz-S.z)>25;S.x=px;S.z=pz;if(S.t!==t||dt<0||dt>2||far){S.t=t;S.glow.fill(0);S.tread.fill(0);return;}if(dt<=0)return;dt=Math.min(dt,.1);
  const a=Math.exp(-dt/3.2),b=Math.exp(-dt/1.6);for(const w of t.wheels){const i=mlCoatIndex(w),g=w.contact?Math.min(1,w.mlGlow||0):0,v=Math.min(1,(Math.abs(w.vl)||0)/9+Math.abs((w.w||0)*w.R-(w.vl||0))/12);
    S.glow[i]=S.glow[i]*a+(1-S.glow[i])*(1-Math.exp(-dt*1.5*g*v));S.tread[i]=S.tread[i]*b+(1-S.tread[i])*(1-Math.exp(-dt*7.*g*Math.min(1,v*3)));}};
/* (the floor the paint mirrors is the real one under the truck) */const FLOOR={y:0,n:[0,1,0],surf:''};
S.use=(P,U)=>{if(P!==S.P)return;const G=R.G,t=GAME.car,wl=mlWL(t.p[0],t.p[2]);t.world.groundAt(t.p[0],t.p[2],FLOOR);let y=FLOOR.y;if(wl>-90)y=Math.max(y,MLS.h0+wl);S.step(t);
  G.uni(P,'uFloor',[t.p[0]-RO[0],t.p[1]+1.1-RO[1],t.p[2]-RO[2],y-RO[1]]);G.uni(P,'uFin',[S.body,S.lamp]);const k=SHEET.glow*.16;G.uni(P,'uCoatGc',[.045*k,.55*k,1.*k]);};
S.bind=(t,u)=>{if(u.uCoatGl)gl.uniform4fv(u.uCoatGl,t===S.t?S.glow:S.zero);};
S.bindTread=(t,w,u)=>{if(u.uCoatGl){const g=t===S.t?S.tread[mlCoatIndex(w)]:0;gl.uniform4f(u.uCoatGl,g,g,g,g);}};
return S;})();
