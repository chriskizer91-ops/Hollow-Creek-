/* SALT PAN: THE STAGE. make.js lays this into the open set, and then the film's own file (films/<name>.js). It gives a film its words:
     F.take(id,{u,v,yaw,hour,hands,settle})     a drive. u,v metres from the island's middle (east, south), yaw 0 east, a quarter turn north. The truck is really driven: hands gives the pedals
                                                 (F.deep(u,v): metres of water there; F.ground(u,v): the height of the ground)
     F.shot(id,a,b,{take,key|at,cam,...})       from second a to second b of the film. at: the second of the take it starts with; or key:[film second, take second]: these two fall together
                                                (so a landing falls on a drum). speed (1; .25 slow motion), hour, soft (0..20), sub (so many times as many sub pictures as the others), shutter (.5),
                                                bright (1.2: a fifth brighter than the eye finds right), eye (a number: held there), each(s,T) before every picture: what it does goes by s and T only
     F.show={name,title,credit,fade,...}        what finish.py writes on it
     A shot is the same whoever draws which part of it. So everything in it goes by its time, nothing by a counter, by Math.random or by what an earlier picture left behind
     (a camera of your own that keeps something: only from T, dt and the truck it is given; it is asked once for each picture from the beginning of the shot on, drawn or not).
   hands: a list [{s,thr,brk,steer,hb}], F.follow(points,...) or a function of your own (seconds, truck) => {thr,brk,steer,hb} or null at the end */
const F=window.F=(()=>{
const F={takes:{},shots:[],eyes:{},show:{},song:null},cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{const t=cl((x-a)/(b-a));return t*t*(3-2*t);},wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)),mix=(a,b,t)=>Array.isArray(a)?a.map((v,i)=>v+(b[i]-v)*t):a+(b-a)*t;
Object.assign(F,{cl,ss,wrap,mix,A:WG.mlA,yaw:t=>Math.atan2(-t.M[6],t.M[0]),fast:t=>Math.hypot(t.v[0],t.v[2]),zone:(u,v)=>{const Z={};WG.mlZone(WG.mlA.x+u,WG.mlA.z+v,Z);return Z;},ground:(u,v)=>F.zone(u,v).h+WG.mlA.h0,deep:(u,v)=>{const Z=F.zone(u,v);return Math.max(0,Z.wl-Z.h);}});
/* (a driver and a camera are functions, and all of a kind read the same: what they were made of is written on them, so that make.js sees when it changes) */
const note=(f,...a)=>{f.note=JSON.stringify(a,(k,v)=>typeof v==='function'?String(v)+(v.note||''):v);return f;};F.words=q=>JSON.stringify(q,(k,v)=>typeof v==='function'?String(v)+(v.note||''):v);
F.take=(id,o)=>{F.takes[id]=Object.assign({yaw:0,hour:5.2},o);};
F.shot=(id,a,b,o)=>{const q=Object.assign({id,a,b,speed:1,shutter:.5,soft:0,cam:'side',hour:null},o);if(!F.takes[q.take])throw Error('shot '+id+': no take '+q.take);if(q.key)q.at=q.key[1]-(q.key[0]-a)*q.speed;q.at=q.at||0;F.shots.push(q);return q;};
/* A driver. points: [u,v] or [u,v,metres a second]; he looks ahead along them and steers there with the truck's own wheels, as fast as asked (v), slower if the bend is sharp.
   mark: {number of a point: what the hands do from there on, for so many seconds}: {3:{s:.8,hb:1,steer:-1}}. He is done at the last point or after max seconds */
F.follow=(P,{v=14,look=.55,max=60,mark={},end=1}={})=>{let i=0,free=null;return note((s,t)=>{if(!s){i=0;free=null;}/* (a drive may be driven again) */if(s>max)return null;const u=t.p[0]-F.A.x,w=t.p[2]-F.A.z,V=F.fast(t);
  /* the point he looks at: on the line, so far ahead */
  while(i<P.length-1){const a=P[i],b=P[i+1],L=Math.hypot(b[0]-a[0],b[1]-a[1])||1,f=((u-a[0])*(b[0]-a[0])+(w-a[1])*(b[1]-a[1]))/(L*L);if(f<1)break;i++;if(mark[i])free=Object.assign({},mark[i],{to:s+mark[i].s});}
  if(i>=P.length-1)return end?null:{brk:1};
  const a=P[i],b=P[i+1],L=Math.hypot(b[0]-a[0],b[1]-a[1])||1;let f=cl(((u-a[0])*(b[0]-a[0])+(w-a[1])*(b[1]-a[1]))/(L*L)),go=cl(V*look,4.5,18),j=i,at=f*L+go;
  while(j<P.length-2){const l=Math.hypot(P[j+1][0]-P[j][0],P[j+1][1]-P[j][1]);if(at<=l)break;at-=l;j++;}
  const c=P[j],d=P[j+1],l=Math.hypot(d[0]-c[0],d[1]-c[1])||1,k=at/l,x=c[0]+(d[0]-c[0])*k,z=c[1]+(d[1]-c[1])*k,e=wrap(Math.atan2(-(z-w),x-u)-F.yaw(t)),want=(b[2]||v)*(1-.45*ss(.25,1.1,Math.abs(e)));
  const h={steer:cl(-e*2.2,-1,1),thr:cl((want-V)*.45+.25),brk:cl((V-want-2)*.25)};if(free&&s<free.to)Object.assign(h,free);delete h.s;delete h.to;return h;},P,v,look,max,mark,end);};
/* A camera that goes from one view to another while the shot lasts: F.glide({kind:'ride',d:9,...},{d:5,az:60}) */
F.glide=(a,b,e=ss)=>{const q=Object.assign({kind:'ride',d:8,az:80,el:4,mm:35,k:5,aim:[.2,.05,0],hand:.02},a),r={};for(const k in q)if(typeof q[k]==='number'||Array.isArray(q[k]))r[k]=b[k]===undefined?q[k]:b[k];
  return note(()=>{const S=F.now,f=S?e(0,1,F.s/(S.b-S.a)):0,o={};for(const k in q)o[k]=r[k]===undefined?q[k]:mix(q[k],r[k],f);return o;},a,b,e);};
/* A camera on the ground of the island: eye [u,v,metres over ground or water], turning after the truck, or looking at [u,v,height] */
F.stand=(e,{mm=50,aim=[0,.2,0],look=null,ease=6,hand=.006}={})=>{let q=null,n=null;return note((T,dt,t)=>{if(n!==F.run){n=F.run;q=null;}const x=F.A.x+e[0],z=F.A.z+e[1],y=Math.max(RANCH.W.heightAt(x,z)+.1,CREW.floor(x,z)-.12)+e[2],eye=[x,y,z],M=t.M;
  const g=look?[F.A.x+look[0],F.ground(look[0],look[1])+look[2],F.A.z+look[1]]:[0,1,2].map(i=>t.p[i]+M[i*3]*aim[0]+M[i*3+1]*aim[1]+M[i*3+2]*aim[2]),k=1-Math.exp(-dt*ease);if(!q)q=g.slice();else for(let i=0;i<3;i++)q[i]+=(g[i]-q[i])*k;
  const w=i=>hand*(Math.sin(F.s*1.31+i*2.1)*.5+Math.sin(F.s*2.17+i*4.7)*.3+Math.sin(F.s*3.73+i*1.3)*.2);return {eye:eye.map((v,i)=>v+w(i)),at:q.map((v,i)=>v+w(i+4)*2),mm:typeof mm==='function'?mm(F.s):mm};},e,mm,aim,look,ease,hand);};
/* ---------- what make.js asks ---------- */
F.s=0;F.now=null;F.run=0;/* (counts the beginnings: what a camera keeps is forgotten at each) */
F.list=()=>({takes:Object.keys(F.takes),shots:F.shots.map(({id,a,b,take,at,speed,sub,eye})=>({id,a,b,take,at,speed,sub,eye})),show:F.show,song:F.song});
/* drives it, and says what happened: from it the shots find their landings and splashes */
F.drive=async id=>{const o=F.takes[id],R={air:[],splash:[],top:0,way:[]};let up=0,dep=0,n=0;const h=typeof o.hands==='function'?o.hands:null;let L=null;if(!h){let e=0,q=0;L=s=>{while(q<o.hands.length&&s>=e+o.hands[q].s-1e-9)e+=o.hands[q++].s;return q<o.hands.length?o.hands[q]:null;};}
  const r=await SET.drive(Object.assign({},o,{hands:(s,t)=>{const V=F.fast(t),on=t.wheels.filter(w=>w.contact!==undefined?w.contact:w.N>0).length;R.top=Math.max(R.top,V);if(!on)up++;else{if(up>=8)R.air.push([+(s-up/60).toFixed(2),+s.toFixed(2)]);up=0;}
    const d=F.deep(t.p[0]-F.A.x,t.p[2]-F.A.z);if(d>.12&&dep<=.12&&V>4)R.splash.push([+s.toFixed(2),+V.toFixed(1)]);dep=d;if(n++%30===0)R.way.push([+s.toFixed(2),Math.round(t.p[0]-F.A.x),Math.round(t.p[2]-F.A.z),+V.toFixed(1),+d.toFixed(2)]);return (h||L)(s,t);}}));
  return Object.assign(r,{top:+R.top.toFixed(1),air:R.air,splash:R.splash,way:R.way});};
const shot=id=>{const q=F.shots.find(s=>s.id===id);if(!q)throw Error('no shot '+id);return q;},far=q=>Error('shot '+q.id+' is longer than its drive ('+TAKES.n/60+' s)');
const how=(q,sub,fps)=>({fps,sub:q.sub?Math.max(1,Math.round(q.sub*sub)):sub,soft:q.soft,shutter:q.shutter,speed:q.speed}),tell=(q,j,fps)=>{SET.s=F.s=Math.max(0,j)/fps;if(q.each)q.each(F.s,SET.T);};
/* to the picture before the first, with two seconds of the drive before it in which the camera finds its place. Nothing is drawn */
const start=async(q,fps)=>{F.now=q;F.run++;SET.s=F.s=0;SET.hour=q.hour;SET.cam=q.cam;SET.curve=null;if(!SET.on)await SET.open();const T0=q.at-q.speed/fps,hz=TAKES.hz,i=Math.max(0,Math.floor(T0*hz+1e-6)),lead=Math.min(i,2*hz);await SET.jump((i-lead)/hz);SET.runup(lead);SET.T=T0;};
/* how bright the shot is, worked out once for all who draw it: the eye looks twice a second (each look costs as much as a sub picture of a small film), and make.js keeps what it saw. The curve goes softly through that, more than half a second to each side:
   it knows what comes, so it neither lags behind nor pumps, and it is the same curve wherever a worker begins */
F.light=async(id,fps=30)=>{const q=shot(id),N=Math.max(1,Math.round((q.b-q.a)*fps)),k=Math.max(1,Math.round(fps/2)),s=[],e=[];await start(q,fps);
  for(let j=-1;j<N;j++){tell(q,j,fps);if(!SET.skip(1,how(q,1,fps)))throw far(q);if(j>=0&&j%k===0||j===N-1){s.push(+F.s.toFixed(4));e.push(+SET.look().toPrecision(6));await new Promise(r=>setTimeout(r,0));}}return F.eyes[id]={s,e};};
const curve=(q,L)=>s=>{if(q.eye)return +q.eye;const n=L.s.length,W=.6;let a=0,w=0;for(let i=-4;i<n+4;i++){const j=cl(i,0,n-1),x=i<0?i*.5:i>=n?L.s[n-1]+(i-n+1)*.5:L.s[i],g=Math.exp(-.5*((x-s)/W)**2);a+=g*Math.log(L.e[j]);w+=g;}return Math.exp(a/w)*(q.bright||1);};
/* ready to draw picture n of the shot (from 0). The one before it is drawn in part: what goes from one picture into the next is there then. If nobody has worked the light out the eye looks once and stays with that */
F.begin=async(id,n=0,fps=30,sub=24)=>{const q=shot(id);await start(q,fps);let L=F.eyes[id];for(let j=-1;j<n-1;j++){tell(q,j,fps);if(!SET.skip(1,how(q,sub,fps)))throw far(q);}
  tell(q,n-1,fps);if(!L&&!q.eye)L={s:[0],e:[SET.look()]};SET.curve=curve(q,L);await SET.land();if(!SET.warm(how(q,sub,fps)))throw far(q);F.n=n;return SET.T;};
F.picture=(sub,fps=30)=>{const q=F.now;tell(q,F.n++,fps);if(!SET.picture(how(q,sub,fps)))throw far(q);return SET.T;};
return F;})();
