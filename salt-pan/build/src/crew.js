/* THE CAMERA CREW of the studio (Ultra). Every camera is a place round the truck: how far, from which side (deg: 0 ahead of it, 90 its right, 180 behind), how high (deg over the horizon),
   with a lens of so many millimetres (35 mm film, as on any camera) that looks at a spot on the truck [ahead, up, right in metres].
     ride   goes along, turning with the way the truck goes; k: how closely it follows
     world  goes along, but keeps its side of the world
     bolt   screwed to the body
     stand  stands in the pan beside the way of the take and turns after the truck; at: where on the way, 0 to 1
     drive  the game's own camera
   Everything goes by the time it is given, so a take filmed twice comes out the same. */
const CREW=(()=>{
const VIEWS=[
 {id:'drive', name:'As driven',    kind:'drive'},
 {id:'side',  name:'Beside',       kind:'ride', d:7.6,az:78, el:3.5, mm:34,k:5, aim:[.2,.05,0],hand:.03},
 {id:'wheel', name:'At the wheel', kind:'ride', d:3.3,az:128,el:5,   mm:24,k:12,aim:[.9,-.35,.55],hand:.012},
 {id:'nose',  name:'Ahead',        kind:'ride', d:10, az:17, el:2,   mm:52,k:4, aim:[0,.1,0],hand:.03},
 {id:'tail',  name:'In the spray', kind:'ride', d:8.4,az:168,el:3,   mm:32,k:4, aim:[.4,.15,0],hand:.04},
 {id:'bonnet',name:'On the truck', kind:'bolt', d:2.6,az:158,el:24,  mm:22,k:9, aim:[1.5,.35,0],hand:0},
 {id:'stand', name:'Standing',     kind:'stand',d:6,  az:90, el:4,   mm:40,k:9, aim:[0,.1,0],hand:.015,at:.5},
 {id:'drone', name:'Drone',        kind:'ride', d:24, az:208,el:22,  mm:32,k:1.6,aim:[1,0,0],hand:.05},
 {id:'above', name:'Straight down',kind:'world',d:26, az:90, el:86,  mm:35,k:3, aim:[0,0,0],hand:.03},
 {id:'round', name:'Round it',     kind:'world',d:8.6,az:40, el:5,   mm:35,k:6, aim:[0,.1,0],hand:.02,turn:13}];
const BASE=VIEWS.map(v=>({...v})),D=Math.PI/180,S={v:VIEWS[1],q:null,t:0,path:null};
const wave=(t,n)=>Math.sin(t*1.31+n*2.1)*.5+Math.sin(t*2.17+n*4.7)*.3+Math.sin(t*3.73+n*1.3)*.2;
/* the lowest a lens may go: over the sand, and dry over the water */
const floor=(x,z)=>{let y=RANCH.W.heightAt(x,z)+.2;const w=mlWL(x,z);if(w>-90)y=Math.max(y,MLS.h0+w+.16);return y;};
const fov=(mm,asp)=>2*Math.atan(18/mm/Math.max(1,asp));
/* where the truck goes, smoothed: a frame that doesn't shake with the springs, and doesn't swing round when it slides or rolls back */
function ride(t,dt,k){const v=Math.hypot(t.v[0],t.v[2]),nose=Math.atan2(t.M[6],t.M[0]);let go=v>2?Math.atan2(t.v[2],t.v[0]):nose;if(Math.cos(go-nose)<0)go=nose;let q=S.q;if(!q)q=S.q={a:go,y:t.p[1],l:t.p.slice()};
  const e=1-Math.exp(-dt*k);q.a+=Math.atan2(Math.sin(go-q.a),Math.cos(go-q.a))*e;q.y+=(t.p[1]-q.y)*(1-Math.exp(-dt*k*1.3));return q;}
function view(dt){const V=S.v,t=GAME.car,asp=PIC.w/PIC.h;if(V.kind==='drive')return null;S.t+=dt;const k=1-Math.exp(-dt*V.k),h=V.hand||0,T=S.t,el=V.el*D,f=fov(V.mm,asp);let az=V.az*D+(V.turn||0)*D*S.t,eye,at,up=[0,1,0];
  const M=t.M,B=v=>[0,1,2].map(i=>t.p[i]+M[i*3]*v[0]+M[i*3+1]*v[1]+M[i*3+2]*v[2]);
  if(V.kind==='bolt'){at=B(V.aim);eye=B([V.aim[0]+Math.cos(az)*Math.cos(el)*V.d,V.aim[1]+Math.sin(el)*V.d,V.aim[2]+Math.sin(az)*Math.cos(el)*V.d]);up=[M[1],M[4],M[7]];}
  else{const q=ride(t,dt,V.k),a=V.kind==='ride'?q.a:0,c=Math.cos(a),s=Math.sin(a),A=V.aim;at=[t.p[0]+c*A[0]-s*A[2],q.y+A[1],t.p[2]+s*A[0]+c*A[2]];
    if(V.kind==='stand'){const P=S.path&&S.path(V.at),b=P?P.a:0,x=P?P.x:t.p[0],z=P?P.z:t.p[2];eye=[x+Math.cos(b+az)*V.d,0,z+Math.sin(b+az)*V.d];eye[1]=floor(eye[0],eye[2])+Math.tan(el)*V.d;for(let i=0;i<3;i++)q.l[i]+=(at[i]-q.l[i])*k;at=q.l.slice();}
    else eye=[at[0]+Math.cos(a+az)*Math.cos(el)*V.d,at[1]+Math.sin(el)*V.d,at[2]+Math.sin(a+az)*Math.cos(el)*V.d];}
  if(h){eye=eye.map((v,i)=>v+wave(T,i)*h);at=at.map((v,i)=>v+wave(T*.8,i+4)*h);}
  const lo=floor(eye[0],eye[2]);if(eye[1]<lo)eye[1]=lo;
  let fwd=norm2(sub2(at,eye));if(Math.abs(fwd[1])>.985){const c=Math.cos(az);up=[-Math.cos(az),0,-Math.sin(az)];if(!Number.isFinite(c))up=[1,0,0];}
  return {eye,fwd,up,fov:f};}
/* another camera, or a fresh start of this one: it may not glide over from where it was */
const cut=()=>{S.q=null;S.t=0;if(typeof viewCut==='function')viewCut();};
const pick=id=>{S.v=VIEWS.find(v=>v.id===id)||VIEWS[1];cut();return S.v;};
/* the hand on the picture: dx, dy in parts of the window */
function drag(dx,dy){const V=S.v;if(V.kind==='drive')return;V.az=(V.az+dx*170*(V.kind==='stand'?-1:1)+720)%360;V.el=clamp(V.el+dy*90,-8,V.kind==='bolt'?80:88);}
const near=f=>{const V=S.v;V.d=clamp(V.d*f,V.kind==='bolt'?1.2:2.2,90);},lens=mm=>{S.v.mm=clamp(mm,12,300);};
const back=()=>{const i=VIEWS.indexOf(S.v);Object.assign(VIEWS[i],BASE[i]);cut();};
return {VIEWS,S,view,cut,pick,drag,near,lens,back,fov,floor};
})();
