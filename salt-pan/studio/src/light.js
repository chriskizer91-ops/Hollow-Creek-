/* ================= SALT PAN: TRUE LIGHT ON THE FILM SET (Ultra) =================
   Only while the set is open (SET.open), and the more sub pictures, the truer. In the shaders: light.glsl.
     the sun     every sub picture is lit from another point of its disc, with a close shadow map of its own round the truck, down to a wire on the rack. SET.sun=1: its true
                 size; 4: a thin haze before it. The moon likewise, and the broad glow that stands in for the sun when it is down throws true, very soft shadows
     the sky     comes from 64 directions, each as bright as the sky is there at that hour, and is held up by the truck and the plants (no painted shade any more)
     the ground  throws back what falls on it, sun, sky, lamps and the blue in the mud, except where the truck's own shadow lies: 32 directions from below
     the lamps   each of the two headlamps a round face, not a point, with shadows of its own
     the eye     SET.eye=null: goes along as in the game, and SET.at(T) arrives with the eye it would have had, had one filmed on from before. SET.eye=number holds it
                 (LIGHT.eye() tells what it is now). LIGHT.peek: how often the picture is halved for the looks on the way there, 0 to 2
   Models of the set's own have to say what they hold up: a hook in R.extra may have, beside shadow(), sky(R,VP,what): draw the depth of it with the matrix VP into the small picture
   that is bound; what 'truck': all that belongs to the truck, what 'land': plants and what stands about. 96 small pictures are drawn for each picture: a light model is enough. But where
   the lens is close to something 96 more are drawn, only round what it sees and in dots of a millimetre or two (LIGHT.n.fine: how wide, 0 none): then sky() is given a fourth argument, the size
   of such a dot in metres, and should show what is as large as a few of them.
   LIGHT.glint: a glint finer than a dot is shared out over the dots round it, up to so many times white; 0: left as it is.
   (For the game's own truck, which is thinned for that, LIGHT.whole=true puts all of it into the fine ones: every nut its own shade, but ten seconds more for each picture.
   LIGHT.truck=false leaves the game's own truck out of them, LIGHT.plants=false its plants.)
   A shader made with rutShaders().HEAD has: flAmb(P,N) sky and ground on a white face, flSky, flGround, flFloor(P,D,cone,far) the ground seen from P, flSee(P,N,R,rough) is the truck in its
   own way, flMirror(P,N,R,rough,b) what a line of the mirror meets of the truck or else b, and sunShadow() is the close map. Light may be below 0 in one sub picture: it must not be cut off there. */
const LIGHT=(()=>{
const S={on:true,film:false,truck:true,plants:true,near:4096,tileA:512,tileB:512,fine:true,whole:false,floor:1024,reach:30,ask:0,blue:3,peek:1,lower:0,wait:true,glint:4,gain:[1.6,.35],n:{},T:null};
const UP=64,DN=32,N=UP+DN,PI=Math.PI,RT=3.05;/* (half the size of a ball round the truck) */
const DIR=new Float32Array(N*4),LUM=new Float32Array(UP*3);
/* the directions: spread so that any 4, 8 or 16 of them in a row already go evenly round the whole sky; closer together high up, where they count for more. w: how much of the sky each stands
   for, so that all of them together light a level white face with exactly the sky */
{const rev=i=>{let r=0,f=.5;for(;i;i>>=1,f*=.5)r+=f*(i&1);return r;},sob=i=>{let r=0;for(let v=0x80000000;i;i>>=1,v=(v^v>>>1)>>>0)if(i&1)r=(r^v)>>>0;return r/4294967296;};
  for(const [o,n,sg] of [[0,UP,1],[UP,DN,-1]]){let sum=0;const a=.32;for(let i=0;i<n;i++){const u=rev(i)+.5/n,f=(sob(i)+.5/n+(sg<0?.27:0))*2*PI,y=-a+Math.sqrt(a*a+2*u*(a+.5)),c=Math.sqrt(1-y*y),w=2/n*(a+.5)/(a+y);DIR.set([c*Math.cos(f),y*sg,c*Math.sin(f),w],(o+i)*4);sum+=y*w;}for(let i=0;i<n;i++)DIR[(o+i)*4+3]/=sum;}}
const norm=v=>{const l=Math.hypot(v[0],v[1],v[2])||1;return [v[0]/l,v[1]/l,v[2]/l];},dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
/* a matrix that looks along -D at the ball round C with the half size H, from h1 before it to h0 behind it; the same two sides as in light.glsl */
function look(D,C,H,h1,h0,o){const l=Math.hypot(D[0],D[2]),r=l>1e-5?[D[2]/l,0,-D[0]/l]:[1,0,0],u=cross(D,r),k=2/(h1+h0),q=(h1-h0)/2;for(let i=0;i<3;i++){o[i*4]=r[i]/H;o[i*4+1]=u[i]/H;o[i*4+2]=-D[i]*k;o[i*4+3]=0;}
  o[12]=-dot(C,r)/H;o[13]=-dot(C,u)/H;o[14]=(dot(C,D)+q)*k;o[15]=1;return o;}
const CUBE=[[[1,0,0],[0,-1,0]],[[-1,0,0],[0,-1,0]],[[0,1,0],[0,0,1]],[[0,-1,0],[0,0,-1]],[[0,0,1],[0,-1,0]],[[0,0,-1],[0,-1,0]]];
const mat=()=>new Float32Array(16),VP=mat(),Mn=mat(),Mw=mat(),Mg=mat(),M0=mat(),Mi=mat();
const uFL=new Float32Array(4),uFLt=new Float32Array(4),uFLa=new Float32Array(4),uFLb=new Float32Array(4),uFLc=new Float32Array(4),uFLg=new Float32Array(4),uFLm=new Float32Array(4);
const GL4=[1,16,0,0];
/* ---------- the canvases, made when the set opens and given back when it closes ---------- */
const T={};let P=null,small=null;
const VS='out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.-1.,1.,1.);}';
/* depth pictures of 16 bits: a tenth of a millimetre for the truck, a millimetre for the palms */
function deep(w,h){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT16,w,h);for(const k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.NEAREST);for(const k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);return {t,target:gl.TEXTURE_2D,w,h,levels:1};}
/* (every sampler of a program wants something of its kind, on the set or off it) */
function nothing(){const G=R.G,pp=R.probePass;
  /* (the box of mirrors is drawn once for a picture: with all its light at once) */R.probePass=function(q){if(S.quick&&this.probeFilled>0)return;const U=this.U,a=U.uFL;if(S.film)U.uFL=GL4;try{return pp.call(this,q);}finally{U.uFL=a;}};
  /* (small as they are, they are of the kind the real ones are: a power of two or none, with smaller steps or without. Or the card makes every painter of the world a second time when the set opens) */
  small={uFLN:G.texture(1,1,'depth32f',{compare:true}),uFLA:deep(1,3),uFLB:deep(1,1),uFLG:G.texture(2,2,'rgba16f',{mips:true}),uFLE:G.texture(1,1,'rgba16f',{cube:true}),uFLI:G.texture(1,1,'r16ui',{filter:'nearest'})};}
function make(){if(T.near)return;const G=R.G;T.near=G.texture(S.near,S.near,'depth32f',{compare:true});T.fnear=G.target(null,T.near);/* (the right half: the fine ones) */T.A=deep(S.tileA*16,S.tileA*12);T.fA=G.target(null,T.A);T.B=deep(S.tileB*8,S.tileB*8);T.fB=G.target(null,T.B);
  T.D=G.texture(8,8,'rgba32f',{filter:'nearest'});T.fD=G.target([T.D]);T.G=G.texture(S.floor,S.floor,'rgba16f',{mips:true});T.fG=G.target([T.G]);T.W=G.texture(S.floor,S.floor,'rgba16f',{mips:true});T.fW=G.target([T.W]);T.L=G.texture(UP,1,'rgba32f',{filter:'nearest'});T.fL=G.target([T.L]);T.E=G.texture(16,16,'rgba16f',{cube:true});T.fE=[0,1,2,3,4,5].map(f=>G.target([{tex:T.E,face:f}]));
  /* which direction is nearest to any other: a map of all of them on an unfolded octahedron */
  const n=64,I=new Uint16Array(n*n);for(let j=0;j<n;j++)for(let i=0;i<n;i++){let x=(i+.5)/n*2-1,z=(j+.5)/n*2-1,y=1-Math.abs(x)-Math.abs(z);if(y<0)[x,z]=[(1-Math.abs(z))*(x>=0?1:-1),(1-Math.abs(x))*(z>=0?1:-1)];const d=norm([x,y,z]);let b=-9,k=0;for(let q=y<0?UP:0;q<(y<0?N:UP);q++){const e=d[0]*DIR[q*4]+d[1]*DIR[q*4+1]+d[2]*DIR[q*4+2];if(e>b){b=e;k=q;}}I[j*n+i]=k;}
  T.I=G.texture(n,n,'r16ui',{filter:'nearest'});gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);G.upload(T.I,I);
  if(!P){const H='#define FLPX gl_FragCoord.xy\n'+rutShaders().HEAD,p=(k,f)=>{const q=G.program('light '+k,VS,H+f,{NOTOWN:1});q.own=true;return q;};
    P={sky:p('sky','in vec2 vT;out vec4 o;void main(){vec4 d=uFLd[int(gl_FragCoord.x)];o=vec4(max(skyDome(d.xyz,log2(float(textureSize(uSkyTex,0).x)*.045)),0.),1.);}'),
      /* (how far away what the lens looks at is: the middle of the picture before, in 64 dots) */far:p('far','in vec2 vT;out vec4 o;uniform highp sampler2D uZ;uniform vec2 uNF;void main(){float d=textureLod(uZ,.5+(vT-.5)*vec2(.62,.7),0.).r;o=vec4(d>=1.||d<=0.?0.:(uNF.y+uNF.x-(d*2.-1.)*(uNF.y-uNF.x))/(2.*uNF.x*uNF.y),0.,0.,1.);}'),
      open:p('open','in vec2 vT;out vec4 o;uniform mat3 uF;void main(){vec3 n=normalize(uF*vec3(vT*2.-1.,1.)),c=vec3(0.);for(int k=0;k<64;k++)c+=uFLl[k]*(max(dot(n,uFLd[k].xyz),0.)*uFLd[k].w);o=vec4(c,1.);}')};}}
function free(){for(const k in T){const q=T[k];if(Array.isArray(q))q.forEach(R.G.delTarget);else if(q.fb)R.G.delTarget(q);else R.G.del(q);delete T[k];}}
/* what every program of the world is given beside the game's own textures */
let set0=null;
function hang(){const t=T.near?{uFLN:T.near,uFLA:T.A,uFLB:T.B,uFLG:T.G,uFLE:T.E,uFLI:T.I}:small;R.texs=null;if(!set0){set0=R.texSet;R.texSet=function(){const q=set0.call(this);return q.uFLN===S.T.uFLN?q:Object.assign(q,S.T);};}S.T=t;}
/* ---------- before a sub picture's light is looked at: called by the renderer where the lens has its own hook (steps/t4_light.py) ---------- */
/* (a step that visits all n, about two thirds of the round each time) */const odd=n=>{const g=(a,b)=>b?g(b,a%b):a;let m=Math.max(1,Math.round(n*.382));while(g(m,n)>1)m++;return m;};
/* two numbers 0 to 1, as OPTIC.pair gives them. But every other of the n pictures alone fills the square evenly too (or every third: GROUND.S.turns): a dot of the ground is only worked out in those
   (KEEP in ground.glsl). mixed: the numbers from 0 to m-1 shaken up */
const mixed=(m,k)=>{const a=Array.from({length:m},(_,i)=>i);let q=(k+1)*7919%2147483647;for(let i=m-1;i>0;i--){q=q*48271%2147483647;const j=q%(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;};
const halves=(q,k)=>{const L=q.half=q.half||{};if(!L[k]){const n=q.n,t=GROUND.S.turns,a=L[k]=[];for(let j=0,o=0;j<t;j++){const m=Math.ceil((n-j)/t),x=mixed(m,k+50*j);for(let i=0;i<m;i++)a[j+i*t]=o+x[i];o+=m;}}return L[k];},at2=j=>[(.5+j*.7548776662466927)%1,(.5+j*.5698402909980532)%1],pair=(q,k)=>at2(halves(q,k)[q.i]);
let was=null,sun=null,grain=0,seen=0;const NO2=[0,0],uFLx=[0,0];const P0=[.6,.53,.42];
function begin(r,s){const U=r.U,E=s.env,q=r.sub,yes=S.on&&SET.on&&!showActive()&&!!GAME.car;if(!small)nothing();
  if(yes!==S.film||!S.T){S.film=yes;if(yes){make();was=TRAIL.up;TRAIL.up=0;/* (the lamps that stand in for the blue mud's light are off: it shines by itself) */}else{if(was!==null)TRAIL.up=was;was=null;free();}S.again();hang();}
  if(SET.on){gone+=s.dt||0;if(SET.eye!==null)E.expoRange=[+SET.eye,+SET.eye];}
  uFL.fill(0);U.uFL=uFL;U.uFLk=q&&q.n>3?q.open:0;U.uFLm=uFLm;U.uFLs=+yes;U.uFLx=NO2;if(!yes)return;
  /* (what is white for the eye as it was a picture ago) */if(!q||!q.i)seen=S.eye();const wh=1/(.6*Math.max(seen,1e-5));uFLx[0]=wh;uFLx[1]=wh*S.glint;if(S.glint>1.5)U.uFLx=uFLx;
  const n=q?q.n:1,i=q?q.i:0;/* (each of the 64 directions equally often, and at least twice, in a picture: 16 sub pictures ask 8 each, 24 a third of 16, 32 ask 4, 64 ask 2, 128 one) */let m=Math.min(16,Math.max(128,64*Math.ceil(n/64))/n);if(S.ask)m=S.ask;uFL[0]=1;uFL[1]=n<4?S.quick?8:16:m;uFL[2]=i;if(!i)grain=APP.t*7.31%1*.4;uFL[3]=n<4?1:grain;/* (1: a picture nearly by itself. Below a half: the number its grain is thrown with, the same for all of a picture's) */S.n.ask=m;
  U.uFLi=((i*odd(n))%n+.5)/n;s.occ=[];U.uFLd=DIR;U.uFLl=LUM;U.uFLp=S.paint||P0;
  /* the disc, as long as it stands over the edge of the world (k: 1); then the game's lamp is no longer the sun but the glow over it, as broad as that. (The moon has a disc, the stars are a glow) */
  const d=E.sunDir,C=CLOCK.now||{e:90},k=C.moon?+(C.soft<.004):Math.max(0,Math.min(1,(C.e+.3)/1.1)),small_=.00465*(SET.sun||1),rad=k<1?Math.exp(Math.log(Math.max(C.soft||0,.16))*(1-k)+Math.log(small_)*k):small_;
  /* (the first of a broad glow comes from its middle: the ground's light on the truck is drawn with that one.) How far from the middle, to the side and up; all of them together stand evenly round it,
     also when they are few, or a picture of eight would be a fifth darker than the next */
  const l=Math.hypot(d[0],d[2])||1,t=[-d[2]/l,0,d[0]/l],u=cross(d,t),up=Math.max(d[1]-.015,0),off=p=>{const o=rad*Math.sqrt(p[0]),w=p[1]*2*PI;return [Math.cos(w)*o,Math.sin(w)*Math.min(o,up)];};let g=[0,0];
  if(q&&!(rad>.02&&!i)){g=off(pair(q,0));if(rad>.02){const L=halves(q,0),m=[0,0];for(let k=1;k<n;k++){const p=off(at2(L[k]));m[0]+=p[0]/(n-1);m[1]+=p[1]/(n-1);}g=[g[0]-m[0],g[1]-m[1]];}}
  const v=d.map((x,j)=>x+t[j]*g[0]+u[j]*g[1]);
  /* (a glow lies along the horizon: broad and flat. Whatever way it is moved to the side, it stands as high as before: so what is level gets as much of it) */
  const y=Math.max(v[1],.012),h2=Math.hypot(v[0],v[2])||1,c=Math.sqrt(1-Math.min(y*y,1));E.sunDir=sun=[v[0]/h2*c,y,v[2]/h2*c];
  /* what is further off than the close map reaches is as much in shadow as in the game, which knows none in the glow; but for the sun itself it is all of it */U.uShK=Math.max(C.shK??1,k);
  /* (what shines mirrors the glow as wide as it is: all the places it is lit from do that together, each has only its own share of the width) */U.uSunSoft=Math.max(.003,n>1?rad*1.5/Math.sqrt(Math.min(n,36)):rad);
  turns=i&&rad<.02?i:0;
  /* the headlamps: turn about one of the two with the strength of both, from a place on its face */
  const h=s.headlights;if(h&&h.on>0&&n>1){const [x,y]=pair(q,3),g=.052*Math.sqrt(x),c=y*2*PI,p=(Math.ceil(i/GROUND.S.turns)&1?h.posR:h.posL).map((z,j)=>z+(h.right[j]*Math.cos(c)+(h.up?h.up[j]:j===1?1:0)*Math.sin(c))*g);h.posL=p;h.posR=p.slice();}}
/* of the two far maps of the game's own only one is drawn again in a sub picture (steps/t4_light.py): k 1 or 2, does it rest? */let turns=0;S.rest=k=>S.film&&k>0&&turns>0&&(turns+k)%2===1;
/* (what is drawn into the water's mirror knows that it is by a last number below -1) */
const uFLu=new Float32Array(4);S.mirrored=q=>{uFLu.set(q);if(q[0]>.5&&q[3]<.5)uFLu[3]-=1.5;return uFLu;};
/* ---------- after the game's own shadow maps ---------- */
const carM=()=>carMatrix(GAME.car);
/* (near: this small picture is one of the fine ones, and how wide its dots are) */
function caster(r,what,V,near){if(what==='truck'){const lod=HCLODOFF.on;HCLODOFF.on=lod||!!near&&S.whole;try{if(S.truck)CARHOOK.shadow(r,r.P.depth,V,'sky',0);}finally{HCLODOFF.on=lod;}}else if(S.plants)LAND.shadow(r,r.P.depth,V,'sky',1);for(const h of r.extra)if(h.sky)h.sky(r,V,what,near);}
function tiles(r,f,sz,C,H,n,what,near){const q=r.Q.csm,F=[0,0,0],x0=near?8*sz:0;r.G.bind(f);gl.enable(gl.SCISSOR_TEST);gl.scissor(x0,0,8*sz,sz*(n>>3));gl.clear(gl.DEPTH_BUFFER_BIT);gl.disable(gl.SCISSOR_TEST);r.Q.csm=sz;try{for(let k=0;k<n;k++){for(let j=0;j<3;j++)F[j]=DIR[k*4+j];look(F,C,H,near?H+.25:H,near?H+.25:H,VP);gl.viewport(x0+(k&7)*sz,(k>>3)*sz,sz,sz);for(const w of near?['truck','land']:[what])caster(r,w,VP,near);}}finally{r.Q.csm=q;}}
const mid=()=>{const t=GAME.car,M=t.M,h=(carD(t).Hr||1.9)*.5+.12-t.cg[1],x=-t.cg[0];return [0,1,2].map(i=>t.p[i]-RO[i]+M[i*3]*x+M[i*3+1]*h);};
let Cb=null;
/* the fine ones: when the lens is close to something. How far away that is comes from the depth of the picture before (all of its middle, what is near counting most: so it glides) */
let fineT=null,shown='';
function fine(r,s){const U=r.U,G=r.G,e=s.cam.pos,f=s.cam.fwd,c=uFLa;uFLc.fill(0);U.uFLc=uFLc;U.uFLf=0;S.n.fine=0;if(!r.dT||S.quick||!S.fine)return;
  gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.disable(gl.BLEND);gl.depthMask(false);G.use(P.far);G.bind(T.fD);G.set(P.far,{uNF:[r.near,r.far]});G.tex(P.far,{uZ:r.dT});G.fullscreen();const px=new Float32Array(256);gl.readPixels(0,0,8,8,gl.RGBA,gl.FLOAT,px);gl.depthMask(true);gl.enable(gl.DEPTH_TEST);
  let w=0;for(let i=0;i<256;i+=4)w+=px[i]/64;/* (in steps of a fiftieth: the same picture again finds the same) */const z=Math.exp(Math.round(-50*Math.log(Math.max(w,1e-3)))/50),H=1.2*z*Math.tan(s.cam.fov/2)*Math.hypot(1,r.asp)+.06;S.n.z=z;S.n.see=2*z*Math.tan(s.cam.fov/2)/r.H;if(!(H<1.6))return;
  const C=e.map((v,i)=>v+f[i]*(z+H*.2)),k=key+[...C.map((v,i)=>v+RO[i]),H].map(v=>Math.round(v*3e3));uFLc.set([...C,H]);U.uFLf=Math.hypot(...C.map((v,i)=>v-c[i]))<RT*1.3?1:2;S.n.fine=H;fineT=C.map((v,i)=>v+RO[i]);if(k===shown)return;shown=k;
  tiles(r,T.fA,S.tileA,C,H,N,'',2*H/S.tileA);}
function world(r,s){const U=r.U,G=r.G,c=mid(),sz=S.tileA;M0.set(carM());tiles(r,T.fA,sz,c,RT,N,'truck');uFLa.set([...c,RT]);
  /* the plants: only if there are some in reach */
  const t=GAME.car.p,near=!S.plants||(PALMS.list||[]).some(q=>Math.hypot(q.x-t[0],q.z-t[2])<S.reach+7);Cb=near?[t[0],t[1]+7,t[2]]:null;
  if(Cb)tiles(r,T.fB,S.tileB,Cb.map((v,i)=>v-RO[i]),S.reach,UP,'land');
  /* how bright the sky is in every direction, and what a face turned any way gets of it */
  gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.disable(gl.BLEND);gl.depthMask(false);G.use(P.sky);G.bind(T.fL);G.set(P.sky,U);G.tex(P.sky,r.texSet());G.fullscreen();const px=new Float32Array(UP*4);gl.readPixels(0,0,UP,1,gl.RGBA,gl.FLOAT,px);
  const up=[0,0,0];for(let k=0;k<UP;k++)for(let j=0;j<3;j++){const v=px[k*4+j];LUM[k*3+j]=v;up[j]+=v*DIR[k*4+1]*DIR[k*4+3];}S.n.sky=up;
  uFLm.set([1,S.gain[0],S.gain[1],S.blue]);G.use(P.open);G.set(P.open,U);CUBE.forEach((q,f)=>{const [z,y]=q,x=cross(z,y);G.bind(T.fE[f]);G.uni(P.open,'uF',[...x,...y,...z]);G.fullscreen();});gl.depthMask(true);gl.enable(gl.DEPTH_TEST);}
/* where the truck was when its small pictures were drawn, seen from where it is now */
function move(r){const t=GAME.car,M=carM(),A=Mi,o=Mw;/* M0 * inverse(M): both only turn and shift */for(let i=0;i<3;i++)for(let j=0;j<3;j++)A[j*4+i]=M[i*4+j];for(let i=0;i<3;i++)A[12+i]=-(M[i*4]*M[12]+M[i*4+1]*M[13]+M[i*4+2]*M[14]);
  for(let c=0;c<4;c++)for(let i=0;i<4;i++){let v=0;for(let k=0;k<3;k++)v+=M0[k*4+i]*A[c*4+k];if(c===3)v+=M0[12+i];o[c*4+i]=v;}o[3]=o[7]=o[11]=0;o[15]=1;
  const U=r.U;U.uFLw=Mw;/* on the truck: forward, up from the ground it stands on at rest, to the right */A[12]+=t.cg[0];A[13]+=t.cg[1];U.uFLq=A;if(U.uFLf>1.5)for(let i=0;i<3;i++)uFLc[i]=fineT[i]-RO[i];U.uFLa=uFLa;U.uFLb=uFLb;if(Cb)uFLb.set([Cb[0]-RO[0],Cb[1]-RO[1],Cb[2]-RO[2],S.reach]);else uFLb.fill(0);
  uFLg.set([Cg[0]-RO[0],Cg[2]-RO[2],1/(2*S.half),Cg[1]-RO[1]]);U.uFLg=uFLg;}
/* the middle of the picture of the ground: where the truck was when it was taken */
const Cg=[0,0,0];
function below(){const t=GAME.car,w=mlWL(t.p[0],t.p[2]);t.world.groundAt(t.p[0],t.p[2],FLOOR);let y=FLOOR.y;if(w>-90)y=Math.max(y,MLS.h0+w);Cg[0]=t.p[0];Cg[1]=y;Cg[2]=t.p[2];}
S.half=10;const FLOOR={y:0,n:[0,1,0],surf:''};
/* the close map: round the truck, or when the lens is right at it, round what it sees */
/* (is that the whole of it? then no other map needs the truck but as something coarse) */
S.covers=r=>{const c=mid(),e=r.U.uCam,d=Math.max(.25,Math.hypot(...c.map((v,i)=>v-e[i]))-2.1);return (d+1.1)*Math.tan(r.fov/2)*Math.max(1,r.asp)*1.15+.35>=RT*.6;};S.closing=false;
function close(r,s){const U=r.U,c=mid(),e=s.cam.pos,f=s.cam.fwd,d=Math.max(.25,Math.hypot(...c.map((v,i)=>v-e[i]))-2.1),w=(d+1.1)*Math.tan(s.cam.fov/2)*Math.max(1,r.asp)*1.15+.35;let C=c,H=RT;if(!S.covers(r)){H=w;C=e.map((v,i)=>v+f[i]*(d+.45));}
  look(sun,C,H,260,60,Mn);const tx=2*H/S.near;uFLt.set([tx,.95/S.near,(.0004+tx*.5)/320,tx*2.1+.0004]);U.uFLn=Mn;U.uFLt=uFLt;S.n.dot=tx;
  gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LESS);gl.depthMask(true);gl.disable(gl.CULL_FACE);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.1,1);r.G.bind(T.fnear);gl.clear(gl.DEPTH_BUFFER_BIT);const q=r.Q.csm;r.Q.csm=S.near;
  /* (where the lens is so near that a dot of the picture is under three millimetres: the whole truck and not its thinner stand-in, every lug and every nut has its shadow) */const lod=HCLODOFF.on;HCLODOFF.on=lod||S.n.see<.003;
  S.closing=true;try{r.G.use(r.P.depth);for(const h of r.extra)h.shadow&&h.shadow(r,r.P.depth,Mn,'sun',0);}finally{S.closing=false;HCLODOFF.on=lod;r.Q.csm=q;gl.disable(gl.POLYGON_OFFSET_FILL);}}
/* the ground round the truck from above, with all the light on it: what it throws up at the truck, and what the paint mirrors of it */
const UG={};
function floor(r,s){const U=r.U,H=S.half,x=uFLg[0],z=uFLg[1],n=S.floor;Mg.fill(0);Mg[0]=1/H;Mg[9]=1/H;Mg[6]=-1/60;Mg[12]=-x/H;Mg[13]=-z/H;Mg[14]=(uFLg[3])/60;Mg[15]=1;
  Object.assign(UG,U,{uVP:Mg,uVPnj:Mg,uPrevVP:Mg,uCam:[x,uFLg[3]+1.2,z],uRes:[n,n],uFL:GL4,uFLo:1});
  r.G.bind(T.fW);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);if(SHEET.glow>0&&MLS.ready)TRAIL.paint(UG,n,n,SHEET.glow);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,T.W.t);gl.generateMipmap(gl.TEXTURE_2D);
  r.G.bind(T.fG);gl.clear(gl.COLOR_BUFFER_BIT);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);SHEET.floor(UG,Object.assign({},r.texSet(),{uFLG:small.uFLG}),T.W);UG.uFLo=0;
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,T.G.t);gl.generateMipmap(gl.TEXTURE_2D);gl.enable(gl.DEPTH_TEST);}
/* the same moment drawn again (a still, or the pictures the eye settles in) needs its small pictures only once; and on the way to a moment, when only the eye looks, those of a few metres back
   will do: they go along with the truck */
let key='',far='';S.again=()=>{key=far=shown='';};
/* (the card is waited for here and not at the end of each of the several pictures: so it paints the one before while the drops of this one are being worked out, OPTIC asks LIGHT.wait) */const DOT=new Float32Array(4);
function after(r,s){if(!S.film)return;if(S.wait&&r.sub&&r.sub.i){r.G.bind(T.fD);gl.readPixels(0,0,1,1,gl.RGBA,gl.FLOAT,DOT);}const t=GAME.car;let new_=false;if(!(r.sub&&r.sub.i)){const L=[Math.round(CLOCK.h*50),!!(s.headlights&&s.headlights.on>0),SET.sun,S.gain,Math.round(t.p[0]/8),Math.round(t.p[2]/8)].join(),k=[t.p.map(v=>Math.round(v*2000)),Array.from(t.M,v=>Math.round(v*4000)),CLOCK.h,s.env.sunCol].join()+L;
    new_=S.quick?L!==far:k!==key;if(new_){key=k;far=L;}}
  gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LESS);gl.depthMask(true);gl.disable(gl.CULL_FACE);if(new_){world(r,s);below();}if(!(r.sub&&r.sub.i))fine(r,s);move(r);close(r,s);if(new_)floor(r,s);S.n.made=(S.n.made||0)+new_;}
/* ---------- the eye ---------- */
S.eye=()=>{const o=new Float32Array(4),G=R.G;const f=R.expoFB[R.expoI];G.bind(f);gl.readPixels(0,0,1,1,gl.RGBA,gl.FLOAT,o);G.bind(null);return o[0];};
/* a picture made of many shows the eye only the last of them: it is told how long it was since it last looked */
let gone=0;S.since=dt=>{const q=gone;gone=0;return SET.on?q:dt;};
S.held=()=>SET.on&&(SET.eye!==null||S.snap);
return Object.assign(S,{begin,after,DIR,LUM});
})();
//@SET
/* it is about a second behind the light. So a moment is come to from three seconds before, with a look every two fifths, then every fifth, then (the last half) every tenth of a second, in the middle of it. And it looks through the
   lens the film is made with: the game's own smoothing over time takes the sparkle out of a picture, and what sparkles counts (up to a quarter) */
SET.sun=1;SET.eye=null;SET.light=LIGHT;/* (SET.at is for stills by hand. A film goes to its shots by SET.jump and has its light written down: stage.js) */
SET.load.push(async()=>{
  /* the card is never asked for what it was told: every such question waits until all that is under way is drawn, and the page stands still so long */
  {const box=[0,0,gl.drawingBufferWidth,gl.drawingBufferHeight],vp=box.slice(),q=gl.getParameter.bind(gl),s=gl.scissor.bind(gl),v=gl.viewport.bind(gl);let ks=false,kv=false;gl.scissor=(a,b,c,d)=>{box[0]=a;box[1]=b;box[2]=c;box[3]=d;ks=true;s(a,b,c,d);};gl.viewport=(a,b,c,d)=>{vp[0]=a;vp[1]=b;vp[2]=c;vp[3]=d;kv=true;v(a,b,c,d);};
   gl.getParameter=k=>k===gl.SCISSOR_BOX&&ks?Int32Array.from(box):k===gl.VIEWPORT&&kv?Int32Array.from(vp):q(k);}
  const look=(dt,quick,n=1)=>{R.prevVP=null;LIGHT.quick=quick;let i=0;try{OPTIC.shoot(n,()=>render(i++?1e-4:dt));}finally{LIGHT.quick=false;}};
  /* (after a cut the first picture has no water to mirror in yet: the eye opens at the third) */
  SET.settle=(n=3)=>{OPTIC.set(0);LIGHT.snap=!!SET.fresh;try{for(let i=0;i<Math.min(n,3);i++){SET.dt=0;look(1e-4,i>0);}}finally{LIGHT.snap=false;}SET.fresh=false;};
  /* (to see how bright it is a smaller picture will do: at full size these looks alone would take minutes. The eye looks at 64 patches of 16 dots; here at the same ones, of 8 or 4: LIGHT.lower. It stays small until
     something is really filmed: then two looks at full size, that all is there which goes by the picture before) */
  let low=0;const less=()=>{const k=PIC.h>300?LIGHT.peek:0;if(!low&&k){low=LIGHT.lower=k;R.resize(PIC.w>>k,PIC.h>>k,1);}},full=()=>{if(!low)return;low=LIGHT.lower=0;R.resize(PIC.w,PIC.h,1);R.prevVP=null;SET.settle(2);};
  for(const k of ['picture','still']){const f=SET[k];SET[k]=o=>{full();return f(o);};}{const f=SET.close;SET.close=()=>{low=LIGHT.lower=0;return f();};}
  /* how long until the next look, by the time that is left */
  const next=s=>s>1.2?.4:s>.5?.2:.1;let since=0;
  SET.at=async T=>{const hz=TAKES.hz,i=Math.max(0,Math.min(TAKES.n,Math.round(T*hz))),lead=Math.min(i,Math.round(hz*3.2));await TAKES.seek(i-lead);if(SLATE.hour!==null&&Math.abs(CLOCK.h-SLATE.hour)>1e-6)CLOCK.set(SLATE.hour,true);await SET.sky();SET.cut();SET.T=(i-lead)/hz;
    less();SET.settle();since=0;
    for(let k=0;k<lead;){const left=(lead-k)/hz,n=Math.min(lead-k,Math.max(1,Math.round(hz*next(left))));for(let j=0;j<n;j++,k++){TAKES.step();SET.dt=1/hz;SET.T+=SET.dt;since+=SET.dt;if(j===n>>1){look(since,true);since=0;}else SET.view();}}
    SET.T=i/hz;return SET.T;};});
