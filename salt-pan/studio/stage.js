/* SALT PAN: THE STAGE. make.js lays this into the open set, and then the film's own file (films/<name>.js). It gives a film its words:
     F.take(id,{u,v,yaw,hour,hands,settle})     a drive. u,v metres from the island's middle (east, south), yaw 0 east, a quarter turn north. The truck is really driven: hands gives the pedals
                                                 (F.deep(u,v): metres of water there; F.ground(u,v): the height of the ground)
     F.shot(id,a,b,{take,key|at,cam,...})       from second a to second b of the film. at: the second of the take it starts with; or key:[film second, take second]: these two fall together
                                                (so a landing falls on a drum). speed (1; .25 slow motion), hour, soft (0..20), sub, shutter (.5), each(s,T) before every picture
     F.show={name,title,credit,fade,...}        what finish.py writes on it
   hands: a list [{s,thr,brk,steer,hb}], F.follow(points,...) or a function of your own (seconds, truck) => {thr,brk,steer,hb} or null at the end */
const F=window.F=(()=>{
const F={takes:{},shots:[],show:{},song:null},cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{const t=cl((x-a)/(b-a));return t*t*(3-2*t);},wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)),mix=(a,b,t)=>Array.isArray(a)?a.map((v,i)=>v+(b[i]-v)*t):a+(b-a)*t;
Object.assign(F,{cl,ss,wrap,mix,A:WG.mlA,yaw:t=>Math.atan2(-t.M[6],t.M[0]),fast:t=>Math.hypot(t.v[0],t.v[2]),zone:(u,v)=>{const Z={};WG.mlZone(WG.mlA.x+u,WG.mlA.z+v,Z);return Z;},ground:(u,v)=>F.zone(u,v).h+WG.mlA.h0,deep:(u,v)=>{const Z=F.zone(u,v);return Math.max(0,Z.wl-Z.h);}});
F.take=(id,o)=>{F.takes[id]=Object.assign({yaw:0,hour:5.2},o);};
F.shot=(id,a,b,o)=>{const q=Object.assign({id,a,b,speed:1,shutter:.5,soft:0,cam:'side',hour:null},o);if(!F.takes[q.take])throw Error('shot '+id+': no take '+q.take);if(q.key)q.at=q.key[1]-(q.key[0]-a)*q.speed;q.at=q.at||0;F.shots.push(q);return q;};
/* A driver. points: [u,v] or [u,v,metres a second]; he looks ahead along them and steers there with the truck's own wheels, as fast as asked (v), slower if the bend is sharp.
   mark: {number of a point: what the hands do from there on, for so many seconds}: {3:{s:.8,hb:1,steer:-1}}. He is done at the last point or after max seconds */
F.follow=(P,{v=14,look=.55,max=60,mark={},end=1}={})=>{let i=0,free=null;return (s,t)=>{if(s>max)return null;const u=t.p[0]-F.A.x,w=t.p[2]-F.A.z,V=F.fast(t);
  /* the point he looks at: on the line, so far ahead */
  while(i<P.length-1){const a=P[i],b=P[i+1],L=Math.hypot(b[0]-a[0],b[1]-a[1])||1,f=((u-a[0])*(b[0]-a[0])+(w-a[1])*(b[1]-a[1]))/(L*L);if(f<1)break;i++;if(mark[i])free=Object.assign({},mark[i],{to:s+mark[i].s});}
  if(i>=P.length-1)return end?null:{brk:1};
  const a=P[i],b=P[i+1],L=Math.hypot(b[0]-a[0],b[1]-a[1])||1;let f=cl(((u-a[0])*(b[0]-a[0])+(w-a[1])*(b[1]-a[1]))/(L*L)),go=cl(V*look,4.5,18),j=i,at=f*L+go;
  while(j<P.length-2){const l=Math.hypot(P[j+1][0]-P[j][0],P[j+1][1]-P[j][1]);if(at<=l)break;at-=l;j++;}
  const c=P[j],d=P[j+1],l=Math.hypot(d[0]-c[0],d[1]-c[1])||1,k=at/l,x=c[0]+(d[0]-c[0])*k,z=c[1]+(d[1]-c[1])*k,e=wrap(Math.atan2(-(z-w),x-u)-F.yaw(t)),want=(b[2]||v)*(1-.45*ss(.25,1.1,Math.abs(e)));
  const h={steer:cl(-e*2.2,-1,1),thr:cl((want-V)*.45+.25),brk:cl((V-want-2)*.25)};if(free&&s<free.to)Object.assign(h,free);delete h.s;delete h.to;return h;};};
/* A camera that goes from one view to another while the shot lasts: F.glide({kind:'ride',d:9,...},{d:5,az:60}) */
F.glide=(a,b,e=ss)=>{const q=Object.assign({kind:'ride',d:8,az:80,el:4,mm:35,k:5,aim:[.2,.05,0],hand:.02},a),r={};for(const k in q)if(typeof q[k]==='number'||Array.isArray(q[k]))r[k]=b[k]===undefined?q[k]:b[k];
  return ()=>{const S=F.now,f=S?e(0,1,F.s/(S.b-S.a)):0,o={};for(const k in q)o[k]=r[k]===undefined?q[k]:mix(q[k],r[k],f);return o;};};
/* A camera on the ground of the island: eye [u,v,metres over ground or water], turning after the truck, or looking at [u,v,height] */
F.stand=(e,{mm=50,aim=[0,.2,0],look=null,ease=6,hand=.006}={})=>{let q=null,n=null;return (T,dt,t)=>{if(n!==F.now){n=F.now;q=null;}const x=F.A.x+e[0],z=F.A.z+e[1],y=Math.max(RANCH.W.heightAt(x,z)+.1,CREW.floor(x,z)-.12)+e[2],eye=[x,y,z],M=t.M;
  const g=look?[F.A.x+look[0],F.ground(look[0],look[1])+look[2],F.A.z+look[1]]:[0,1,2].map(i=>t.p[i]+M[i*3]*aim[0]+M[i*3+1]*aim[1]+M[i*3+2]*aim[2]),k=1-Math.exp(-dt*ease);if(!q)q=g.slice();else for(let i=0;i<3;i++)q[i]+=(g[i]-q[i])*k;
  const w=i=>hand*(Math.sin(F.s*1.31+i*2.1)*.5+Math.sin(F.s*2.17+i*4.7)*.3+Math.sin(F.s*3.73+i*1.3)*.2);return {eye:eye.map((v,i)=>v+w(i)),at:q.map((v,i)=>v+w(i+4)*2),mm:typeof mm==='function'?mm(F.s):mm};};};
/* ---------- what make.js asks ---------- */
F.s=0;F.now=null;
F.list=()=>({takes:Object.keys(F.takes),shots:F.shots.map(({id,a,b,take,sub})=>({id,a,b,take,sub})),show:F.show,song:F.song});
/* drives it, and says what happened: from it the shots find their landings and splashes */
F.drive=async id=>{const o=F.takes[id],R={air:[],splash:[],top:0,way:[]};let up=0,dep=0,n=0;const h=typeof o.hands==='function'?o.hands:null;let L=null;if(!h){let e=0,q=0;L=s=>{while(q<o.hands.length&&s>=e+o.hands[q].s-1e-9)e+=o.hands[q++].s;return q<o.hands.length?o.hands[q]:null;};}
  const r=await SET.drive(Object.assign({},o,{hands:(s,t)=>{const V=F.fast(t),on=t.wheels.filter(w=>w.contact!==undefined?w.contact:w.N>0).length;R.top=Math.max(R.top,V);if(!on)up++;else{if(up>=8)R.air.push([+(s-up/60).toFixed(2),+s.toFixed(2)]);up=0;}
    const d=F.deep(t.p[0]-F.A.x,t.p[2]-F.A.z);if(d>.12&&dep<=.12&&V>4)R.splash.push([+s.toFixed(2),+V.toFixed(1)]);dep=d;if(n++%30===0)R.way.push([+s.toFixed(2),Math.round(t.p[0]-F.A.x),Math.round(t.p[2]-F.A.z),+V.toFixed(1),+d.toFixed(2)]);return (h||L)(s,t);}}));
  return Object.assign(r,{top:+R.top.toFixed(1),air:R.air,splash:R.splash,way:R.way});};
F.begin=async(id,n=0,fps=30,draw=20)=>{const q=F.shots.find(s=>s.id===id);if(!q)throw Error('no shot '+id);F.now=q;F.s=0;SET.hour=q.hour;SET.cam=q.cam;if(!SET.on)await SET.open();await SET.at(q.at);if(n)for(let i=0;i<n;i++){F.s=i/fps;if(q.each)q.each(F.s,SET.T);if(!SET.skip(1,{fps,speed:q.speed,shutter:q.shutter,draw:i<n-draw?0:1}))throw Error('shot '+id+' is longer than its drive');}F.n=n;return SET.T;};
F.picture=(sub,fps=30)=>{const q=F.now;F.s=F.n++/fps;if(q.each)q.each(F.s,SET.T);if(!SET.picture({fps,sub:q.sub?Math.max(1,Math.round(q.sub*sub)):sub,soft:q.soft,shutter:q.shutter,speed:q.speed}))throw Error('shot '+q.id+' is longer than its drive ('+TAKES.n/60+' s)');return SET.T;};
return F;})();
