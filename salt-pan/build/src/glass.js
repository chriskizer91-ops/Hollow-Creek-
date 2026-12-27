/* ================= SALT PAN: WATER ON THE BONNET CAMERA =================
   (from the film: lantern-engine, drive/parts/glass.js) The front wheels throw water at the glass of the lens. Drops strike, sit, gather and run; at speed the
   wind drives them up and out to the sides; within a few seconds they are dry. A landing in water, or deep water taken fast, lays a skin of water over the
   whole glass for half a second: the picture swims, tears open and is clear again. Out of a mud hole the drops are brown and leave a few specks; over the blue
   mud at night a few of them glow.
   How it is painted: all drops together are one small picture of heights (drops that touch flow into one another, as water does). From its slopes follows how
   each place bends the view, taken from the last picture; and that is laid over the finished one, only where the glass is wet.
   Only the bonnet camera has it. In every other camera, in the photo mode and in the garage it stands still and costs nothing. Nothing of it is read by the
   driving, and it has its own dice. Places on the glass: picture heights, from the left edge and from the bottom;
   zo makes everything smaller on a phone held upright. */
const WETLENS=(()=>{
const MAX=170,N=13,X=0,Y=1,RR=2,VX=3,VY=4,AGE=5,LIFE=6,TINT=7,SEED=8,KIND=9,RAN=10,TX=11,TY=12;   /* TINT: over 0 brown, under 0 it glows. KIND: 0 sits, 1 runs, 2 a bead left behind, 3 a speck */
const D=new Float32Array(MAX*N),V=new Float32Array(MAX*9),TILE=new Float32Array(128),SA=new Float32Array(4),SB=new Float32Array(4),PX=[0,0],MUD=[0,0,0],GLOW=[0,0,0],SILT=[.33,.23,.165],NC=192;   /* (SILT: the pan's own mud, where the spray has no colour for it) */
const S={k:1,ready:false,off:false,n:0,awake:false};
let n=0,seed=77,now=-1,asp=2,zo=1,seen=-1,slow=0,cool=0,owed=0,under=false,yaw=0,px=0,pz=0,H=null,ht=-9,P=null,vao,buf,none,fld=null,fldF=null,see=null,seeF=null;
const rnd=()=>{seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;},gs=()=>(rnd()+rnd()+rnd()-1.5)/1.5;
/* ---------- what strikes the glass ---------- */
function add(kind,x,y,r,life,tint){if(n>=MAX){if(kind===2)return;n=MAX-1;}const o=n++*N;
  /* the way ahead dries first: smaller drops there, and sooner gone */
  const mid=(1-sst(.16,.34,Math.abs(x/asp-.5)))*sst(.20,.36,y)*(1-sst(.80,.95,y));if(kind!==3){r*=1-.30*mid;life*=1-.45*mid;}if(kind!==2)r*=zo;
  D[o]=x;D[o+1]=y;D[o+RR]=r;D[o+VX]=D[o+VY]=D[o+AGE]=D[o+RAN]=D[o+TX]=0;D[o+TY]=1;D[o+LIFE]=life;D[o+TINT]=tint;D[o+SEED]=rnd()*6.2832;D[o+KIND]=kind;}
const tint=(mud,glow)=>{const q=rnd();return mud>.12?mud*(.16+.80*q*q):glow>.02&&q<.16?-Math.min(1,glow)*(.35+.65*rnd()):0;};
/* a splash: k .3 a slap of drops, 1 a good one, 1.5 all there is. Most of it lies in a few broad tongues that point away from where it struck */
const TG=new Float32Array(8);
function splash(k,x,y,mud,glow,skin){k=Math.min(1.5,k);x*=asp;if(ht>.30||SA[3]<.3){ht=0;SA[0]=x;SA[1]=y;SA[3]=k*(skin??1);SB[0]=rnd()*19;SB[1]=mud;SB[2]=.18+.15*Math.min(1,k);SB[3]=1/zo;}
  const a0=rnd()*6.28;for(let i=0;i<4;i++){TG[i*2]=a0+i*1.7+gs()*.6;TG[i*2+1]=.35+.5*rnd();}
  const put=(kind,r,life,m)=>{let X0,Y0;if(rnd()<.45){X0=(.03+.94*rnd())*asp;Y0=.04+.94*rnd();}else{const t=(rnd()*4|0)*2,a=TG[t]+gs()*(.5+.5*rnd()),l=Math.pow(rnd(),.75)*(.30+.62*Math.sqrt(k))*m*TG[t+1]*1.7;X0=x+Math.cos(a)*l*Math.min(1.35,asp*.9);Y0=y+Math.sin(a)*l;}
    if(X0>-.05&&X0<asp+.05&&Y0>-.05&&Y0<1.08)add(kind,X0,Y0,r,life,kind===3?1:tint(mud,glow));};
  for(let i=Math.round(7*Math.pow(k,.7));i-->0;)put(1,.040+.042*Math.pow(rnd(),1.5),1.9+1.1*rnd(),.9);
  for(let i=Math.round(20*Math.pow(k,.8));i-->0;)put(0,.017+.030*rnd()*rnd()+.007*rnd(),1.1+1.4*rnd(),1);
  for(let i=Math.round(38*k);i-->0;)put(0,.0080+.0125*Math.pow(rnd(),1.8),.9+1.6*rnd(),1.25);
  if(mud>.12)specks(Math.round((3+11*k)*mud));}
function specks(q){let c=0;for(let i=0;i<n;i++)if(D[i*N+KIND]===3)c++;for(;q-->0&&c<20;c++){const b=rnd();add(3,rnd()*asp,.05+.9*rnd(),b<.12?.016+.012*rnd():b<.45?.007+.008*rnd():.0035+.004*rnd(),4.5+4*rnd(),1);}}
/* ---------- one step of its clock ---------- */
function step(dt,t){
  const v=Math.hypot(t.v[0],t.v[2]),w=H.wet,wet=(Math.min(w[0],1.9)+Math.min(w[1],1.9))*.5,mud=H.A[(NC+H.uHt[0])*4+3],gl=SHEET.glow>.02?Math.max(H.glo[0],H.glo[1])*Math.min(1,SHEET.glow*2.2):0,W=sst(7,27,v),go=Math.max(sst(2.5,14,v),.55*sst(1.5,9,Math.max(Math.abs(H.spn[0]),Math.abs(H.spn[1])))),fr=Math.hypot(t.M[0],t.M[6]);
  /* how hard it turns: water on the glass is thrown to the outside */
  let y1=Math.atan2(t.M[6],t.M[0]),dy=y1-yaw;dy-=Math.round(dy/6.2831853)*6.2831853;yaw=y1;const side=fr>.5?clamp(dy/Math.max(dt,1e-3)*v/9.8,-1,1)*-.45:0;
  cool-=dt;ht+=dt;if(ht>1.2)SA[3]=0;
  /* the everyday kind: what the front wheels throw forward and the wind brings back, most of it low and to the sides */
  owed=Math.min(6,owed+dt*S.k*(Math.min(wet,1)*go*(9+14*sst(1,1.6,wet))*(1+1.1*mud)+14*(ENV.rain||0)));
  while(owed>=1){owed--;const q=rnd(),z=rnd(),far=rnd()<.30,x=far?rnd():.5+(rnd()<.5?-1:1)*(.36+.17*gs());if(q<.15)add(1,x*asp,.12+.6*rnd(),.030+.020*z*z,1.6+rnd(),tint(mud,gl));else add(0,x*asp,far?.05+.9*rnd():.06+(.35+.5*W)*rnd(),.0080+(q<.50?.030:.010)*z*z,.7+1.4*rnd(),tint(mud,gl));}
  if(mud>.2&&wet>.2&&rnd()<dt*mud*go*2.5)specks(1);
  /* into deeper water at speed: a splash, and then not another one at once, so that there is always time to see the way */
  const jump=(wet-slow)*v;slow+=(wet-slow)*Math.min(1,dt*2);
  if(cool<=0&&v>4.5&&(jump>4||wet>1.06)){const k=jump>4?Math.min(1.15,.25+jump/13):(.22+.55*sst(5,14,v))*(.45+.55*sst(1,1.6,wet));splash(k*S.k,.5+(rnd()<.5?-1:1)*(.12+.25*rnd()),.10+.2*rnd(),mud,gl,.85);cool=jump>4?1.9:2.2+1.8*rnd();}
  /* a wheel came down in the water (SPRAY.crowns). A long jump is watched by the jump camera: back on the bonnet the glass is still wet from it */
  {let q=0,md=0,g=0,last=seen;for(const c of SPRAY.crowns)if(c.at>seen){q+=c.q;md=Math.max(md,c.md);g=Math.max(g,c.g);last=Math.max(last,c.at);}if(last>seen){seen=last;const k=.30+.62*Math.sqrt(q);splash((ht<.35?k*.4:GAME.time-last>.5?k*.7:k)*S.k,.5+.5*gs(),.12+.2*rnd(),md,SHEET.glow>.02?g:0,GAME.time-last>.5?0:1);cool=Math.max(cool,2);}}
  /* where every drop goes: down when the truck stands, up and out from the middle when it is fast; in fits and starts, larger ones first */
  for(let i=n;i-->0;){const o=i*N,age=D[o+AGE]+=dt,k=D[o+KIND];
    if(age>=D[o+LIFE]||D[o+1]>1.12||D[o+1]<-.12||D[o]<-.12||D[o]>asp+.12){if(i<--n)D.copyWithin(o,n*N,n*N+N);continue;}
    if(k>1)continue;const r=D[o+RR],sz=clamp((r/zo-.010)/.045,0,1),pace=k===1?.35+.65*sst(.25,.75,.5+.32*Math.sin(age*5.1+D[o+SEED]*3)+.24*Math.sin(age*11.7+D[o+SEED]*7)):.10+.12*W,dx=D[o]-asp*.5,d1=D[o+1]-.10,l=1/(Math.hypot(dx,d1)+.28),m=pace*(k===1?.45+.55*sz:sz)*1.15,
      ax=(dx*l*W*1.05+side)*m,ay=(d1*l*W*.95+.28*W-.62*(1-.55*W))*m,e=Math.min(1,dt*10);
    const vx=D[o+VX]+=(ax-D[o+VX])*e,vy=D[o+VY]+=(ay-D[o+VY])*e;D[o]+=vx*dt+.010*Math.sin(D[o+RAN]*21+D[o+SEED])*Math.abs(vy)*dt*9;D[o+1]+=vy*dt;
    /* its thin end points back where it came from */
    const tx=D[o+TX]-vx*dt*22,ty=D[o+TY]-vy*dt*22+dt*.4,q=1/Math.max(Math.hypot(tx,ty),1e-3);D[o+TX]=tx*q;D[o+TY]=ty*q;
    const sp=Math.hypot(vx,vy);D[o+RAN]+=sp*dt;
    if(k===1&&sp>.03){const a=D[o+RAN],b=a-sp*dt,g=r*.60;if(Math.floor(a/g)>Math.floor(b/g)){add(2,D[o]-vx*dt,D[o+1]-vy*dt,r*(rnd()<.34?.42:.27)*(.8+.4*rnd()),.28+1.0*rnd()*rnd(),D[o+TINT]);D[o+RR]=r*(r>.022*zo?.985:1);}}}}
const reset=()=>{n=0;SA[3]=0;ht=9;slow=2;cool=.4;owed=0;under=false;seen=GAME.time-1.7;};
/* is this the bonnet camera, and is there any call for it */
const on=()=>S.ready&&!S.off&&!reduce&&!DEVW.off.fx&&GAME.state==='drive'&&!HCphoto.open&&!APP.orbit&&!CAM.rear&&!JUMP.on&&camMode()==='Hood'&&!!GAME.car&&!GAME.car.rt&&!showActive();
/* ---------- the painting ---------- */
const VS='out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.-1.,1.,1.);}';
/* one drop: a round heap, heavy in front and thin behind when it runs. Red how much water, green that times how high it stands, blue specks, alpha its colour */
const HV=`layout(location=0) in vec4 aA;layout(location=1) in vec4 aB;layout(location=2) in float aS;uniform float uAsp;out vec2 vQ;flat out vec4 vA;flat out vec4 vB;
void main(){vec2 q=vec2((gl_VertexID&1)==1?1.95:-1.95,(gl_VertexID&2)==2?1.95:-1.95),u=normalize(aB.xy+vec2(0.,1e-4));float l=length(aB.xy);vQ=q;vA=vec4(aA.w,aB.zw,aS);vB=vec4(l,0.,0.,0.);vec2 p=aA.xy+(vec2(u.y,-u.x)*q.x+u*q.y*(1.+.45*l))*aA.z;gl_Position=vec4(p.x/uAsp*2.-1.,p.y*2.-1.,0.,1.);}`;
const HF=`in vec2 vQ;flat in vec4 vA;flat in vec4 vB;out vec4 o;
void main(){float r=length(vQ);vec2 d=vQ/max(r,1e-3);float c2=d.x*d.x-d.y*d.y,s2=2.*d.x*d.y,c3=d.x*(4.*d.x*d.x-3.),s3=d.y*(3.-4.*d.y*d.y),s=vA.w;
  r/=1.+.13*(s2*cos(s)+c2*sin(s))+.09*(s3*cos(s*2.7)+c3*sin(s*2.7));r*=1.+.30*vB.x*max(vQ.y,0.);float k=max(0.,1.-r*r/2.89);k*=k*vA.x;if(k<=0.)discard;o=vA.y<0.?vec4(0.,0.,k,0.):vec4(k,k*vA.y,0.,k*vA.z);}`;
const NZ=`float hh(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float no(vec2 p){vec2 i=floor(p),f=fract(p),u=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1.,0.)),u.x),mix(hh(i+vec2(0.,1.)),hh(i+vec2(1.,1.)),u.x),u.y);}
`;
/* the skin of water of a splash's first half second: it spreads from where it struck, tears, slides off and is gone. uA: where, how long ago, how much; uB: its own number, mud, how long it lasts, how fine it is */
const SF=`in vec2 vT;out vec4 o;uniform float uAsp;uniform vec4 uA,uB;uniform vec2 uW;${NZ}
void main(){vec2 p=vec2(vT.x*uAsp,vT.y),q=p-uA.xy;float t=uA.z,k=uA.w,sd=uB.x,d=length(q),R=(.22+.95*sqrt(k))*(1.-exp(-(t+.012)/.028));vec2 fl=(p-uW*t*(.55+.6*no(vec2(p.x*3.+sd,sd))))*uB.w;   /* the lower layers stick, the upper ones slide */
  vec2 e=q/max(d,1e-3);float ray=no(e*3.1+vec2(sd,d*2.6-t*5.)),n=no(mat2(.71,.71,-.71,.71)*(fl*vec2(4.8,2.8))+sd)*.55+no(mat2(.64,-.77,.77,.64)*(fl*vec2(10.,5.))+sd*2.)*.30+no(mat2(.8,.6,-.6,.8)*(fl*vec2(23.,12.)))*.15;n=mix(n,ray,.45*exp(-t*7.)*smoothstep(.06,.34,d));
  float L=1.65*exp(-pow(t/uB.z,1.5))-.74-.35*smoothstep(.5,2.4,t/uB.z)-.25*t,m=clamp((n-.5)*2.6+L,0.,1.35)*(1.-smoothstep(R*.62,R,d+(ray-.5)*.34));o=vec4(m,m*(.035+.03*n),0.,m*uB.y);}`;
/* what is seen through it */
const EF=`in vec2 vT;out vec4 o;uniform sampler2D uFld;uniform sampler2D uPyr;uniform vec2 uPx;uniform float uAsp,uD;uniform vec2 uFn;uniform vec3 uMudC,uGl;${NZ}
const float C0=.36;
float hgt(vec2 uv){vec4 f=texture(uFld,uv);float a=clamp((f.r-C0)/(1.-C0),0.,1.6);return f.g/max(f.r,1e-4)*sqrt(a*(1.+.25*a));}
void main(){vec4 f=texture(uFld,vT);if(max(f.r,f.b)<.02){o=vec4(0.);return;}
  /* no edge is a circle drawn with a compass */
  vec2 p=vT*vec2(uAsp,1.);vec2 uv=vT+vec2(no(p*uFn.x)-.5,no(p*uFn.x+31.)-.5)*uFn.y*vec2(1./uAsp,1.);f=texture(uFld,uv);
  float cov=smoothstep(C0-.02,C0+.14,f.r),spec=f.b>.01?smoothstep(.30,.85,f.b+(no(p*46.)-.5)*.30):0.;if(cov+spec<.002){o=vec4(0.);return;}
  vec2 g=vec2(hgt(uv+vec2(uPx.x,0.))-hgt(uv-vec2(uPx.x,0.)),hgt(uv+vec2(0.,uPx.y))-hgt(uv-vec2(0.,uPx.y)))/(2.*uPx.y);float gl=length(g);g/=1.+.55*gl;gl=length(g);
  /* a drop is a small strong lens: it squeezes a wide view into itself, upside down */
  vec2 b=vT+g*uD*vec2(1./uAsp,1.);b=clamp(b,-.35,1.35);b=mix(b,1.-abs(1.-abs(b)),step(1.,abs(b*2.-1.)));vec2 z=vec2(textureSize(uPyr,0)),dx=dFdx(b)*z,dy=dFdy(b)*z;float lod=clamp(.5*log2(max(max(dot(dx,dx),dot(dy,dy)),1.)),1.,6.);
  vec3 c=textureLod(uPyr,b,lod).rgb,am=textureLod(uPyr,mix(vT,vec2(.5,.55),.4),7.).rgb;c=min(c,am*14.+.02);
  /* the steep rim throws its light elsewhere; just inside it a thin line of the bright sky */
  float rim=smoothstep(.35,1.05,gl);c*=1.-.60*rim;c+=am*(.30*smoothstep(.25,.6,gl)*(1.-smoothstep(.7,1.1,gl))+.07);
  float a=f.a/max(f.r,1e-4),br=max(a,0.)*(.35+.9*min(f.r,1.4));c=c*exp(-br*vec3(1.1,1.75,2.6))+am*uMudC*br*.9;
  c+=uGl*max(-a,0.)*(.22+.78*smoothstep(.15,.75,gl)*(1.-.5*rim));
  /* a speck is dark against the light, a little lit where it is thin */
  o=vec4(mix(c*cov,am*uMudC*(.55+.5*(1.-spec)),.94*spec),1.-(1.-cov)*(1.-.94*spec));}`;
/* laid over the picture, square by square, only where there is something on the glass; and a little out of focus, for the glass is close to the lens */
const LV=`uniform vec4 uTile[32];out vec2 vT;void main(){int i=gl_InstanceID;vec2 q=vec2(float(gl_VertexID&1),float((gl_VertexID>>1)&1));vT=(vec2(float(i&15),float(i>>4))+q)*vec2(.0625,.125);gl_Position=uTile[i>>2][i&3]>.5?vec4(vT*2.-1.,0.,1.):vec4(2.,2.,2.,1.);}`;
const LF='in vec2 vT;out vec4 o;uniform sampler2D uSee;uniform vec2 uPx;void main(){o=(texture(uSee,vT+uPx)+texture(uSee,vT-uPx)+texture(uSee,vT+vec2(uPx.x,-uPx.y))+texture(uSee,vT+vec2(-uPx.x,uPx.y)))*.25;}';
function init(){const G=R.G,own=(k,v,f)=>{const p=G.program('lens water '+k,v,f);p.own=true;return p;};P={drop:own('drops',HV,HF),skin:own('skin',VS,SF),see:own('seen through',VS,EF),lay:own('lay',LV,LF)};
  none=gl.createVertexArray();vao=gl.createVertexArray();buf=gl.createBuffer();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,V,gl.DYNAMIC_DRAW);[[4,0],[4,16],[1,32]].forEach(([c,at],i)=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,c,gl.FLOAT,false,36,at);gl.vertexAttribDivisor(i,1);});gl.bindVertexArray(null);
  H=SPRAY.data();R.extra.push(S);S.ready=true;}
const mark=(x,y,r)=>{const a=Math.max(0,Math.floor((x-r)/asp*16)),b=Math.min(15,Math.floor((x+r)/asp*16)),c=Math.max(0,Math.floor((y-r)*8)),d=Math.min(7,Math.floor((y+r)*8));for(let j=c;j<=d;j++)for(let i=a;i<=b;i++)TILE[j*16+i]=1;};
/* before the picture: move the drops, and paint what is seen through them (with the last picture, which still lies there) */
function before(R){S.awake=false;if(!on()){now=-1;return;}
  const G=R.G,t=GAME.car,time=GAME.time;let dt=time-now;asp=R.W/R.H;zo=clamp(Math.sqrt(asp*.5),.5,1);if(now<0||dt<0||dt>1.2||Math.hypot(t.p[0]-px,t.p[2]-pz)>12+dt*80){reset();yaw=Math.atan2(t.M[6],t.M[0]);dt=0;}now=time;px=t.p[0];pz=t.p[2];
  /* the lens itself under water: nothing sits on it; coming up, it streams off */
  if(MLS.eyeUnder>0){n=0;SA[3]=0;ht=9;under=true;return;}if(under){under=false;splash(1.3,.5,.75,Math.min(1,HCdive.tea*.4),0);cool=2;}
  for(let q=Math.min(8,Math.ceil(dt/.034)),i=0;i<q;i++)step(dt/q,t);S.n=n;const skin=SA[3]>0&&ht<SB[2]*2.8;if(!n&&!skin||!R.pyr||!R.hasPrev)return;
  const h=Math.min(R.H>>1,Math.round(Math.sqrt((GFX.level==='mobile'?140e3:GFX.level==='low'?165e3:GFX.level==='medium'?230e3:350e3)/asp))),w=Math.round(h*asp);if(!fld||fld.w!==w||fld.h!==h){for(const x of [fld,see])if(x)G.del(x);for(const x of [fldF,seeF])if(x)G.delTarget(x);fld=G.texture(w,h,'rgba16f');fldF=G.target([fld]);see=G.texture(w,h,'rgba16f');seeF=G.target([see]);}
  /* the drops as numbers for the chip: each comes in a little flattened, sits, and thins until it is gone */
  TILE.fill(skin?1:0);for(let i=0;i<n;i++){const o=i*N,e=i*9,a=D[o+AGE],u=a/D[o+LIFE],k=D[o+KIND],r=D[o+RR]*(1+.35*Math.exp(-a*16)),g=k===3?1.05*Math.min(1,a*30)*(1-sst(.6,1,u)):Math.min(1,.3+a*22)*(1-.66*sst(.45,1,u)),sp=Math.min(1,Math.hypot(D[o+VX],D[o+VY])*5);
    V[e]=D[o];V[e+1]=D[o+1];V[e+2]=r;V[e+3]=g;V[e+4]=D[o+TX]*sp;V[e+5]=D[o+TY]*sp;V[e+6]=k===3?-1:.66*D[o+RR]/(1+D[o+RR]/.15);V[e+7]=D[o+TINT]*(D[o+TINT]<0?Math.exp(-a*1.5):Math.exp(-a*.35));V[e+8]=D[o+SEED];mark(D[o],D[o+1],r*2.2+.02);}
  gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.depthMask(false);G.bind(fldF);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);
  if(skin){SA[2]=ht;const p=P.skin,v=t.speed||0;G.use(p);G.uni(p,'uAsp',asp);G.uni(p,'uA',SA);G.uni(p,'uB',SB);PX[0]=0;PX[1]=-.9+1.5*sst(7,27,v);G.uni(p,'uW',PX);G.fullscreen();GLC.n++;}
  if(n){const p=P.drop;G.use(p);G.uni(p,'uAsp',asp);gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,V,gl.DYNAMIC_DRAW);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,n);gl.bindVertexArray(null);GLC.n++;}
  gl.disable(gl.BLEND);{const p=P.see,m=H.uMudC;G.fresh(seeF);G.use(p);PX[0]=1/w;PX[1]=1/h;G.uni(p,'uPx',PX);PX[0]=11/zo;PX[1]=.018*zo;G.uni(p,'uFn',PX);G.uni(p,'uAsp',asp);G.uni(p,'uD',.34*zo);for(let i=0;i<3;i++)MUD[i]=(m[0]>0&&m[0]<.9?m[i]:SILT[i])*.75;GLOW[0]=.010*SHEET.glow;GLOW[1]=.17*SHEET.glow;GLOW[2]=.54*SHEET.glow;G.uni(p,'uMudC',MUD);G.uni(p,'uGl',GLOW);G.tex(p,{uFld:fld,uPyr:R.pyr});G.fullscreen();GLC.n++;}
  gl.depthMask(true);S.awake=true;}
function particles(R){if(!S.awake)return;S.awake=false;const G=R.G,p=P.lay;G.bind(R.mbFB);gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);G.use(p);PX[0]=.62/fld.w;PX[1]=.62/fld.h;G.uni(p,'uPx',PX);G.uni(p,'uTile',TILE);G.tex(p,{uSee:see});gl.bindVertexArray(none);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,128);gl.bindVertexArray(null);GLC.n++;}
return Object.assign(S,{init,before,particles,on,splash,reset,list:()=>({n,D,SA,ht,cool,slow,seen:seeF})});})();
