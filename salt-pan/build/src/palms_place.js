/* ---------- where the palms stand ----------
   Everything is decided from the place alone, so the picture, the shadows, the bumper and the winch all find the same
   palms, on whichever thread they ask. u and v are metres from the middle of the map (u to the east, v to the north).
   Three lists, to be changed freely:
   groves  [u, v, radius, how many]                 a loose group; one or two in it always lean out over its edge
   rows    [line, first metre, last metre, step, how far beside the track, 1 right, -1 left or 0 both]
           line: a track's name, or its own points [[u,v],[u,v]...]
   alone   [u, v]                                   a single palm, tall
   clear   [u, v, radius]                           nothing grows here (where the truck is set down and parked)
   A palm that would stand on a track, a jump, the airstrip, a pit or in deep water is moved a little, and left out if
   that does not help. */
const PALM_PLAN={
  /* the groves of the island (SP_GROVES in island.js: each on its own low mound of sand) */
  groves:SP_GROVES.map(g=>[g[0],g[1],g[2]*.75,g[4]]),
  rows:[['Palm Road',1310,1430,22,8.5,0],['Palm Road',3240,3400,22,8.5,0]],
  alone:[[690,560],[-640,680],[420,-590],[-120,-640],[610,-160],[240,-185],[-640,-20],[-694,560]],
  clear:[[0,645,15],[640,-90,8],[250,-150,12],[372,440,14],[430,470,14],[-228,598,10],[141,549,14],[-580,60,10]]};
let SP_PALMS=null;
/* may a palm stand at (u, v)? The rule for the ground itself is only here */
const SP_Z={},SP_S={};
function spPalmOk(u,v,wide,L){
  for(const c of PALM_PLAN.clear)if(Math.hypot(u-c[0],v-c[1])<c[2])return false;
  for(const p of L)if(Math.hypot(u-p.u,v-p.v)<wide)return false;
  const o=mlZone(u,v,SP_Z);
  if(o.trail<5||o.strip>.02||o.jmp>.02||o.pave>.05||o.trk>.05)return false;
  if(o.wl>ML_NONE+1&&o.wl-o.h>.12)return false;
  /* (not on a steep bank: its foot would hang in the air) */
  return Math.abs(mlBaseH(u+1.2,v)-mlBaseH(u-1.2,v))+Math.abs(mlBaseH(u,v+1.2)-mlBaseH(u,v-1.2))<1.5;}
/* all the palms of the island, made once. Each: x, y, z of its foot; bx, bz where its trunk is at the height of a
   bumper (it leans); v its shape (5 leaning out in a long bow, 6 upright and taller); H tall, lean and S how the trunk
   bends, q how early, yaw, size of the crown, dry 0..1, ph its own number */
function spPalms(){
  if(SP_PALMS)return SP_PALMS;const L=[];let n=0;
  /* put(u, v, which way it leans (or null), how tall 0..1, the least distance to its neighbour) */
  const put=(u,v,out,tall,wide)=>{n++;const r=k=>hs(n,k,977);
    for(let t=0;t<7;t++){const a=r(20+t)*Math.PI*2,d=t*1.5,pu=u+Math.cos(a)*d,pv=v+Math.sin(a)*d;if(!spPalmOk(pu,pv,wide,L))continue;
      const v5=r(1)<.6,H=9.2+4.8*Math.min(1,Math.max(0,.55*tall+.45*r(2))),lean=(v5?.17+.16*r(3):.03+.09*r(3))*H,q=v5?1.45+.5*r(4):2+.7*r(4);
      const yaw=out===null?r(5)*Math.PI*2:-out+(r(5)-.5)*1.5,x=ML_A.x+pu,z=ML_A.z+pv,y=sample(x,z,SP_S).h;
      /* (the trunk's middle line 0.8 m up: the same sum as in the picture's program) */
      const h=.8/H,off=lean*(1-Math.pow(1-h,q))*(.55+.45*h);
      L.push({u:pu,v:pv,x,y,z,bx:x+Math.cos(yaw)*off,bz:z-Math.sin(yaw)*off,s:v5?5:6,H,lean,q,S:(r(6)-.5)*(v5?.9:1.7),yaw,size:.84+.2*r(7)+.08*tall,dry:r(8),ph:r(9)});return true;}
    return false;};
  for(const g of PALM_PLAN.groves){const [gu,gv,R,m]=g,a0=hs(Math.round(gu),Math.round(gv),978)*6.283;
    for(let i=0;i<m;i++){/* spread like seeds in a sunflower, then shaken: neither a grid nor a heap; the tall ones in the middle */
      const f=Math.sqrt((i+.35)/m),a=a0+i*2.39996+(hs(i,Math.round(gu),979)-.5)*.9,d=R*f*(.8+.35*hs(i,Math.round(gv),980));
      put(gu+Math.cos(a)*d,gv+Math.sin(a)*d,f>.45?Math.atan2(Math.sin(a),Math.cos(a)):null,1-.75*f,2.6);}}
  for(const w of PALM_PLAN.rows){const T=typeof w[0]==='string'?ML_TRAILS.find(t=>t.name===w[0]):{pts:w[0]};if(!T)continue;const P=T.pts;let s=0,next=w[1],k=0;
    for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i],d=Math.hypot(b[0]-a[0],b[1]-a[1])||1e-6,e=[(b[0]-a[0])/d,(b[1]-a[1])/d];
      while(next<=s+d&&next<=w[2]){const f=next-s,sides=w[5]?[w[5]]:[1,-1];
        for(const sd of sides){const j=(hs(k++,3,981)-.5)*w[3]*.35;put(a[0]+e[0]*(f+j)-e[1]*sd*w[4],a[1]+e[1]*(f+j)+e[0]*sd*w[4],Math.atan2(e[0]*sd,-e[1]*sd),.35+.6*hs(k,4,981),3);}
        next+=w[3];}
      s+=d;}}
  for(const p of PALM_PLAN.alone)put(p[0],p[1],null,1,6);
  return SP_PALMS=L;}
/* the trees of a rectangle of the world, for whoever asks (the ground's builder: what the truck can hit; the winch; the
   places the truck is set down): add(x, z, shape, size, 1), x and z at the height of a bumper */
function mlTrees(x0,z0,x1,z1,add){for(const p of spPalms())if(p.bx>=x0&&p.bx<x1&&p.bz>=z0&&p.bz<z1)add(p.bx,p.bz,p.s,p.size,1);}
