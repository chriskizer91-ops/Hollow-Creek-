/* ================= SALT PAN: THE TRUCK =================
   A painting program of its own for everything with an engine (src/truck.glsl). glow: how much of the mud on each corner and each tyre is fresh from the blue
   mud; it goes out as the ruts do. Nothing here is read by the driving */
const TRUCKS=(()=>{
const S={on:true,P:null,body:.8,lamp:1,glow:new Float32Array(4),tread:new Float32Array(4),at:-1,x:0,z:0,zero:new Float32Array(4)};
/* made together with the land's programs, and again when they are */
S.programs=(src,h)=>{const l=lv(),d=Object.assign({MLSOIL:1,TRUCK:1},l?{LAP:l.lap}:{},h);S.P=R.G.program('truck',src.VS,src.FS,d);if(!l)return;
  /* the windows' program is the truck's own text up to its last part, and then theirs (its third picture, the movement, is left as it is: nothing in the fourth number) */
  const old=S.PG,f=src.FS,i=f.indexOf('void main(){\n  /* (a degenerate normal');S.PG=R.G.program('truck glass',src.VS,f.slice(0,i).replace('layout(location=2) out vec2 oVel;','layout(location=2) out vec4 oVel;')+GLASS,d);if(old)landDrop([old]);};
S.drop=()=>{if(S.P)landDrop([S.P]);S.P=null;};
S.prog=()=>S.on&&S.P||P_LAND;
S.step=t=>{const now=GAME.time;let dt=now-S.at;S.at=now;const px=t.p[0],pz=t.p[2],far=Math.hypot(px-S.x,pz-S.z)>25;S.x=px;S.z=pz;if(S.t!==t||dt<0||dt>2||far){S.t=t;S.glow.fill(0);S.tread.fill(0);return;}if(dt<=0)return;dt=Math.min(dt,.1);
  const a=Math.exp(-dt/3.2),b=Math.exp(-dt/1.6);for(const w of t.wheels){const i=mlCoatIndex(w),g=w.contact?Math.min(1,w.mlGlow||0):0,v=Math.min(1,(Math.abs(w.vl)||0)/9+Math.abs((w.w||0)*w.R-(w.vl||0))/12);
    S.glow[i]=S.glow[i]*a+(1-S.glow[i])*(1-Math.exp(-dt*1.5*g*v));S.tread[i]=S.tread[i]*b+(1-S.tread[i])*(1-Math.exp(-dt*7.*g*Math.min(1,v*3)));}};
/* (the floor the paint mirrors is the real one under the truck) */const FLOOR={y:0,n:[0,1,0],surf:''};
S.use=(P,U)=>{if(P!==S.P&&P!==S.PG)return;const G=R.G,t=GAME.car,wl=mlWL(t.p[0],t.p[2]);t.world.groundAt(t.p[0],t.p[2],FLOOR);let y=FLOOR.y;if(wl>-90)y=Math.max(y,MLS.h0+wl);S.step(t);
  G.uni(P,'uFloor',[t.p[0]-RO[0],t.p[1]+1.1-RO[1],t.p[2]-RO[2],y-RO[1]]);G.uni(P,'uFin',[S.body,S.lamp,SHEET.mirroring?1:0]);const k=SHEET.glow*.16;G.uni(P,'uCoatGc',[.045*k,.55*k,1.*k]);if(lv())back(P,t,y,wl);};
/* the film's truck: a cool white with near-black plastic and black rims, as long as no other paint was picked (nor other wheels). On every level: it is one truck */
/* every picture is taken a hair beside the last, and the pass that lays them over each other must know to which side. The game told it the wrong side: the hairs added up to steps along every
   edge, and on a phone, whose picture is smaller than its screen, to a blur as well. It hears the right one now, on every level (the projection adds j/w to z, and z is minus w: the picture
   moves by minus j) */
const JN=[0,0];S.jit=j=>{JN[0]=-j[0];JN[1]=-j[1];return JN;};
const COAT={paint:'#dfe5e6',clad:'#0c0d0f',rim:'#17181a'};let cb=null,cw=null,cc=null;S.coat=b=>{const g=b&&b.rig;if(!g||g.kit!=='crawler'||g.paint!==-1)return b;if(cb!==b||cw!==g.wheels){cb=b;cw=g.wheels;cc=Object.assign(Object.create(b),{paint:COAT.paint,clad:COAT.clad},cw==='kit'?{rim:COAT.rim}:{});}return cc;};
S.bind=(t,u)=>{if(u.uCoatGl)gl.uniform4fv(u.uCoatGl,t===S.t?S.glow:S.zero);};
S.bindTread=(t,w,u)=>{if(u.uCoatGl){const g=t===S.t?S.tread[mlCoatIndex(w)]:0;gl.uniform4f(u.uCoatGl,g,g,g,g);}};
/* ---------- ONLY ON A LAPTOP: Medium, High, Ultra. Mobile and Low have no LV here, and nothing below runs for them ----------
   lap: how much the painting program may do (truck.glsl); man: how fine the driver's net is (metres); spr: how far a lamp's glare may reach (part of the picture's height) */
const LV={medium:{lap:1,man:1.35,spr:.40},high:{lap:2,man:1,spr:.50},ultra:{lap:3,man:.8,spr:.55}},lv=()=>LV[GFX.level]||null;
S.PG=null;S.PL=null;S.seen=[];S.up=[];S.glare=1;S.see=true;
/* THE GLASS: the windows and the lamps' front glasses, laid over what is behind them. First the sides that face away, then the ones that face us */
const GLASS=`uniform float uSide;
vec3 tilt(float h,vec3 N){vec3 a=dFdx(vP),b=dFdy(vP),ra=cross(b,N),rb=cross(N,a);float d=dot(a,ra);return (dFdx(h)*ra+dFdy(h)*rb)*sign(d)/max(abs(d),1e-9);}
void main(){int m=int(vMat+.5);vec3 N=normalize(vN),V=normalize(uCam-vP);bool fr=dot(N,V)>0.;if(fr!=(uSide>0.))discard;if(!fr)N=-N;mat3 Mr=mat3(uM);vec3 Vl=normalize(transpose(Mr)*V),nl=transpose(Mr)*N*uSide;gFP=max(length(dFdx(vP)),length(dFdy(vP)));
  float al=0.,z=abs(vL.z);vec3 E=vec3(0.),c;vec4 mu=vec4(0.);Surf s;s.P=vP;s.V=V;s.N=N;s.Nc=N;s.diff=vec3(0.);s.F0=vec3(.045);s.rough=.03;s.ao=1.;s.clear=0.;s.clearR=.03;s.spec=1.;s.trans=0.;
  float NoV=max(dot(N,V),1e-3),F=min(1.,(.045+.955*pow(1.-NoV,5.))*1.75),drop=0.;vec3 N0=N,wash=textureLod(uProbe,N,uProbeLod-.6).rgb;
  vec4 co=mix(mix(uPatRL,uPatRR,smoothstep(-.83,.83,vL.z)),mix(uPatFL,uPatFR,smoothstep(-.83,.83,vL.z)),smoothstep(-1.3,.71,vL.x));float k=sat(co.x),wet=max(co.y,.92*max(uWet,uRain));vec3 soil=mix(mix(vec3(.225,.178,.135),vec3(.242,.091,.035),max(0.,co.z)),vec3(.083,.062,.044),max(0.,-co.z));soil=mix(soil,vec3(.50,.45,.36),co.w);
  if(m==2||m==3){
    /* car glass: grey-green, darker in the back; a breath of dried spray on it that catches the light, wiped in two arcs in front */
    bool front=vL.x>.1&&abs(nl.y)>.3;float T=vL.x>.1?.66:.27,wipe=0.;T=pow(T,.8/max(NoV,.35));if(front){vec2 q=vec2(vL.z,(vL.x-.98)*-1.25);for(int i=0;i<2;i++){float r=length(q-vec2(i==0?-.52:.10,.0));wipe=max(wipe,smoothstep(.60,.585,r)*smoothstep(.12,.14,r));}}
    vec2 q=vec2(vL.x+vL.z,vL.y);float dust=(.35+.4*vn(q*5.)+.25*vn(q*41.))*(1.-.85*wipe)*(.012+.10*k*(1.-smoothstep(1.35,2.0,vL.y)*.6));
    s.diff=vec3(.62,.61,.60);s.trans=.8;s.rough=.05;E+=(lnDirect(s,gl_FragCoord.xy,length(uCam-vP))+wash*s.diff)*dust;al=mix(1.-T*(1.-dust),1.,F);
    if(k>.02){mu=lnMud(vL,front?vec3(1.,0.,0.):nl,gFP,k);float g1=pmN(q*3.3),g2=pmN(q*vec2(90.,31.));mu.y=max(mu.y,k*(.22+.75*g1*g1)*(.7+.6*g2)*(front?1.1:mix(1.,.45,smoothstep(1.45,1.95,vL.y))));
      if(front){/* two arcs wiped clean, with the mud the blades pushed aside lying in a line at their ends */float rim=0.;for(int i=0;i<2;i++){float r=length(vec2(vL.z,(vL.x-.98)*-1.25)-vec2(i==0?-.52:.10,0.));rim=max(rim,exp(-pow((r-.612)/.012,2.)));}
        mu.x=max(mu.x,rim*step(wipe,.5)*k*(.4+g1));mu.x*=1.-.97*wipe;mu.y*=1.-.86*wipe;mu.y+=.05*k*wipe*(.4+g2);}
      mu.y*=.62;}
    s.diff=vec3(0.);
    /* drops: each one a small lens that shows the world behind it bent */
    {float h=uSide>0.?lnDrops(vL,front?vec3(0.,0.,1.):nl,gFP,wet*(1.-.85*wipe)):0.;vec3 g=tilt(h,N);drop=smoothstep(.0,.0004,h);N=normalize(N-g*.75*inversesqrt(1.+.6*dot(g,g))*drop);}}
  else{
    al=.10;if(m==108&&uSide>0.){vec4 q=lampAt(vL);float sz=vL.z<0.?-1.:1.;vec2 p=(vec2(z,vL.y)-q.xy)/q.z,v2=vec2(Vl.z*sz,Vl.y);vec3 lc=q.w>.5?vec3(1.,.955,.88):vec3(1.,.90,.72);float on=uLamps*25.*uFin.y;
      if(q.w<.5){/* round: upright ribs with a plain window in the middle, each rib bending the view a little */
        float r=length(p),rb=fract(p.x*4.5+.5)-.5,cr=abs(rb),bnd=1.-smoothstep(.010,.030,gFP/q.z*4.5);vec2 t=vec2(rb*.55*bnd,(fract(p.y*1.5)-.5)*.10);if(r<.30)t*=.15;vec3 w=normalize(Vl+vec3(0.,t.y,t.x*sz));
        float b=beamK(w.x)*.5+beamK(Vl.x)*.5;E+=lc*on*b*(.55+.45*cos(rb*6.28)*bnd)*smoothstep(1.02,.90,r)*(.55+.6*exp(-r*r*2.6));N=normalize(N+Mr*vec3(0.,0.,rb*.35*bnd*sz));al=.14+.10*cr*bnd;}
      else{/* a pod: nine cups behind a flat glass */float pt=vL.y>2.?.024:.020;vec2 u=vec2(z,vL.y)-q.xy,qq=u+v2/max(Vl.x,.3)*.004,id=clamp(floor(qq/pt+.5),-1.,1.),l=(qq-id*pt)/(pt*.5),off=v2/max(Vl.x,.25)*.55;float r=length(l),cup=smoothstep(1.04,.92,r),b=beamK(Vl.x);
        E+=lc*on*(cup*(b*(.35+.65*(1.-min(r*r,1.)*.7))+.16*exp(-dot(l+off,l+off)*3.2)+.03)+(1.-cup)*b*.05);}}
    al=mix(al,1.,F);if(k>.02&&uSide>0.){mu=lnMud(vL,nl,gFP,k);mu.xy*=vec2(.55,.45);E*=(1.-.9*mu.x)*(1.-.5*mu.y);}}
  s.N=N;s.Nc=N;s.F0=vec3(.045);vec3 R=reflect(-V,N);c=E+lnEnv(R,vP,.012)*F;if(drop>0.){vec3 d=normalize(-V*.8-(N-N0)*1.6);c+=lnEnv(d,vP,.05)*drop*.42;al=mix(al,.75,drop);}if(uSide>0.)c+=lnDirect(s,gl_FragCoord.xy,length(uCam-vP));
  if(mu.x+mu.y>.003){float a=sat(max(mu.x,mu.y));s.diff=soil*(.72+.55*mu.w)*mix(1.1,.40,wet)*(uSide>0.?1.:.16);s.trans=.25*(1.-mu.x);s.F0=vec3(.03);s.rough=.35;s.N=N0;vec3 d=lnDirect(s,gl_FragCoord.xy,length(uCam-vP))+textureLod(uProbe,normalize(N0+vec3(0.,.45,0.)),uProbeLod-.6).rgb*s.diff*1.3+lnEnv(R,vP,.3)*F*wet*.6;c=mix(c,d,a);al=mix(al,1.,a);}
  if(any(equal(floatBitsToUint(c)&uvec3(0x7f800000u),uvec3(0x7f800000u))))c=vec3(0.);oCol=vec4(min(c,vec3(6e4)),al);oNrm=vec4(0.);float mv=smoothstep(.45,.75,al);oVel=vec4((vCur.xy/vCur.w-vPrev.xy/vPrev.w)*.5*mv,0.,mv);}`;
/* THE GLARE: light from a lamp that strays inside the lens. It hangs on how straight the lamp looks at us and how much of it is not hidden, never on a drawn star. The second half of the list
   is a thin sideways line on the brightest, as a squeezed film lens draws it */
const GN=26,GLV=`uniform vec4 uL[${GN*2}];uniform mat4 uVPnj;uniform highp sampler2D uDepth;uniform sampler2D uExpo;uniform float uNear,uFar,uK,uFoc,uSpr;uniform vec2 uOut;uniform int uNl;out vec2 vQ;flat out vec4 vE;flat out vec3 vR;
float linz(float d){float z=d*2.-1.;return 2.*uNear*uFar/(uFar+uNear-z*(uFar-uNear));}
void main(){int i=gl_InstanceID%uNl;bool line=gl_InstanceID>=uNl;vec4 A=uL[i*2],B=uL[i*2+1];vec4 c=uVPnj*vec4(A.xyz,1.);gl_Position=vec4(2.,2.,2.,1.);vQ=vec2(0.);vE=vec4(0.);vR=vec3(1.);if(c.w<.15)return;vec2 s=c.xy/c.w*.5+.5;float rp=A.w*uFoc/c.w;
  float v=0.;for(int j=0;j<13;j++){float a=float(j)*2.39996,q=sqrt(float(j)/13.)*.85;vec2 p=s+vec2(cos(a),sin(a))*q*max(rp,.7)/uOut;if(p.x>0.&&p.y>0.&&p.x<1.&&p.y<1.)v+=smoothstep(c.w-.30,c.w-.12,linz(textureLod(uDepth,p,0.).r));}v/=13.;if(v<=0.)return;
  float ex=texelFetch(uExpo,ivec2(0),0).r;vec3 P=B.rgb*uK*v*3.14159*rp*rp;float m=max(P.r,max(P.g,P.b)),R=min(sqrt(m*ex/.012),uOut.y*uSpr);if(R<3.)return;R+=rp;vec2 q=vec2(gl_VertexID==1||gl_VertexID==2||gl_VertexID==4?1.:-1.,gl_VertexID==2||gl_VertexID==4||gl_VertexID==5?1.:-1.);
  if(line){float l=min(B.r,B.g)*ex,on=smoothstep(3.,16.,l)*smoothstep(1.,3.,rp);if(on<=0.)return;vec2 h=vec2(min(R*2.6,uOut.x*.34),max(2.5,uOut.y*.0055));vQ=q*h;vR=vec3(h.x,h.y,1.);vE=vec4(vec3(.35,.85,1.)*m/(rp*rp+30.)*on*.75,rp);gl_Position=vec4((s+vQ/uOut)*2.-1.,0.,1.);return;}
  vR=vec3(R,R,0.);vE=vec4(P,rp*.8);vQ=q*R;gl_Position=vec4((s+vQ/uOut)*2.-1.,0.,1.);}`,
GLF=`in vec2 vQ;flat in vec4 vE;flat in vec3 vR;out vec4 o;float h1(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}float n1(float x,float m){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h1(mod(i,m)),h1(mod(i+1.,m)),f);}
void main(){if(vR.z>.5){float x=abs(vQ.x)/vR.x,y=vQ.y/(vR.y*.45);o=vec4(vE.rgb*exp(-y*y)*exp(-x*3.4)*(1.-x),0.);return;}
  float r=length(vQ),u=r/vR.x;if(u>=1.)discard;float w=(1.-u*u);w*=w;float a=atan(vQ.y,vQ.x)*.15915494+.5,ray=n1(a*46.,46.)*n1(a*121.+5.,121.);ray=ray*ray*2.*smoothstep(0.,.10,u)*(1.-u);o=vec4(vE.rgb*w/(r*r+vE.a*vE.a+6.)*(.94+.55*ray),0.);}`;
/* WORKED OUT BESIDE THE GAME, in a worker of its own, while it loads and runs, and taken over in small pieces: so the drive never waits for it.
   open: how open every corner of a truck stands to the sky, for the lighter model and the finest alike, so nobody sees one take over from the other
   low: the trucks' surfaces come with their slopes rounded to 1 part in 127: enough to be lit, but a mirror shows it as patches. Every slope is moved, within the rounding, to agree with its neighbours
   panes: a window is one gently curved sheet: the sheet that fits its corners best gives the slopes
   man: somebody at the wheel. A cap, dark glasses, a cloth over nose and mouth against the salt, a hooded jacket, both hands on the wheel; one smooth skin over simple bodies (a net laid where their distance is 0) */
const WORK=()=>{
const panes=(N,P,M,nv)=>{const G={};for(let i=0;i<nv;i++){const m=Math.round(M(i));if(m!==2&&m!==3)continue;const x=N[i*3],z=N[i*3+2],p=P(i),k=Math.abs(z)>.6?(p[2]>0?'l':'r'):Math.abs(x)>.25&&Math.abs(p[2])<.95?(p[0]>0?'f':'b'):0;if(k)(G[k]=G[k]||[]).push([i,p]);}
  for(const k in G){const L=G[k],side=k==='l'||k==='r',uv=p=>side?[p[0],p[1]-1.7]:[p[1]-1.7,p[2]],h=p=>side?p[2]:p[0],A=Array.from({length:6},()=>Array(7).fill(0));
    for(const [,p] of L){const [u,v]=uv(p),b=[1,u,v,u*u,u*v,v*v],y=h(p);for(let i=0;i<6;i++){for(let j=0;j<6;j++)A[i][j]+=b[i]*b[j];A[i][6]+=b[i]*y;}}
    for(let i=0;i<6;i++){A[i][i]+=1e-6;let m=i;for(let j=i+1;j<6;j++)if(Math.abs(A[j][i])>Math.abs(A[m][i]))m=j;[A[i],A[m]]=[A[m],A[i]];for(let j=0;j<6;j++)if(j!==i){const f=A[j][i]/A[i][i];for(let c=i;c<7;c++)A[j][c]-=f*A[i][c];}}const C=A.map((r,i)=>r[6]/r[i]);
    for(const [i,p] of L){const [u,v]=uv(p),du=C[1]+2*C[3]*u+C[4]*v,dv=C[2]+C[4]*u+2*C[5]*v,n=side?[-du,-dv,1]:[1,-du,-dv],l=Math.hypot(...n),g=(n[0]*N[i*3]+n[1]*N[i*3+1]+n[2]*N[i*3+2])/l;if(Math.abs(g)<.9)continue;for(let a=0;a<3;a++)N[i*3+a]=n[a]/l*Math.sign(g);}}};
const low=q=>{const nv=q.nv,vb=new Uint8Array(q.vb),d=new DataView(q.vb),I=new Uint32Array(q.ib),id=new Uint32Array(nv),map=new Map(),q0=[];
  for(let i=0;i<nv;i++){const o=i*12,k=d.getUint32(o,true)*65536+d.getUint16(o+4,true)+'.'+((vb[o+6]<<16)+(vb[o+7]<<8)+vb[o+8]);let m=map.get(k);if(m===undefined){m=map.size;map.set(k,m);q0.push(d.getInt8(o+6)/127,d.getInt8(o+7)/127,d.getInt8(o+8)/127);}id[i]=m;}
  const n=map.size,c=Float32Array.from(q0),a=new Float32Array(q0),s=new Float32Array(n*3),w=new Float32Array(n),h=.62/127;map.clear();
  for(let it=0;it<24;it++){s.fill(0);w.fill(0);for(let t=0;t<I.length;t+=3)for(let e=0;e<3;e++){const u=id[I[t+e]]*3,v=id[I[t+(e+1)%3]]*3;if(u===v||c[u]*c[v]+c[u+1]*c[v+1]+c[u+2]*c[v+2]<.985)continue;for(let k=0;k<3;k++){s[u+k]+=a[v+k];s[v+k]+=a[u+k];}w[u/3]++;w[v/3]++;}
    for(let i=0;i<n;i++)if(w[i]){const o=i*3,f=.75/w[i];for(let k=0;k<3;k++)a[o+k]=Math.min(c[o+k]+h,Math.max(c[o+k]-h,a[o+k]*.25+s[o+k]*f));}}
  const N=new Float32Array(nv*3);for(let i=0;i<nv;i++){const o=id[i]*3,l=Math.hypot(a[o],a[o+1],a[o+2])||1;for(let k=0;k<3;k++)N[i*3+k]=a[o+k]/l;}
  if(q.nm==='bodyG')panes(N,i=>[0,1,2].map(a=>q.mn[a]+(q.mx[a]-q.mn[a])*d.getUint16(i*12+a*2,true)/65535),i=>vb[i*12+9],nv);return N;};
/* how open every corner stands: the truck is drawn, as heights only, from many sides, near and far face at once, and each corner asks how many of those sides see it.
   O: the bodies that stand in the way {P,I,at:[[x,y,z],...]}; T: who asks {P,N,M}; back comes one number for each corner, 0 shut in, 1 open.
   (the number that came with the light model was worked out for the back of some sheets: arches, tank flap, wheel faces were pitch black, and the finest model had none) */
const open=(O,T,nd,cell)=>{
  /* corners that are one and the same ask once */
  for(const t of T){const n=t.P.length/3,H=1<<Math.ceil(Math.log2(n*1.5+16)),h=new Int32Array(H).fill(-1),id=t.id=new Uint32Array(n),q=[],F=2048;let m=0;const u=t.u=new Uint32Array(n);
    for(let i=0;i<n;i++){const o=i*3,a=Math.round(t.P[o]*F),b=Math.round(t.P[o+1]*F),c=Math.round(t.P[o+2]*F),d=Math.round(t.N[o]*24)+30,e=Math.round(t.N[o+1]*24)+30,f=Math.round(t.N[o+2]*24)+30,k=t.M[i];let j=(Math.imul(a,73856093)^Math.imul(b,19349663)^Math.imul(c,83492791)^Math.imul(d*4096+e*64+f,2654435761)^Math.imul(k,40503))>>>0&H-1;
      for(;;){const v=h[j];if(v<0){h[j]=m;u[m]=i;id[i]=m++;break;}const w=u[v],p=w*3;if(t.M[w]===k&&Math.round(t.P[p]*F)===a&&Math.round(t.P[p+1]*F)===b&&Math.round(t.P[p+2]*F)===c&&Math.round(t.N[p]*24)+30===d&&Math.round(t.N[p+1]*24)+30===e&&Math.round(t.N[p+2]*24)+30===f){id[i]=v;break;}j=j+1&H-1;}}
    t.m=m;t.A=new Float32Array(m*2);t.W=new Float32Array(m*2);t.p=new Float32Array(m*3);t.n=new Float32Array(m*3);for(let i=0;i<m;i++)for(let k=0;k<3;k++){t.p[i*3+k]=t.P[u[i]*3+k];t.n[i*3+k]=t.N[u[i]*3+k];}}
  const B=[];for(const o of O)for(const at of o.at||[[0,0,0]]){const p=Float32Array.from(o.P);for(let i=0;i<p.length;i++)p[i]+=at[i%3];B.push({p,I:o.I});}
  for(let q=0;q<nd;q++){const y=1-(q+.5)/nd,r=Math.sqrt(1-y*y),a=q*2.39996323,d=[r*Math.cos(a),y,r*Math.sin(a)],l=Math.hypot(d[0],d[2])||1,U=[d[2]/l,0,-d[0]/l],V=[d[1]*U[2]-d[2]*U[1],d[2]*U[0]-d[0]*U[2],d[0]*U[1]-d[1]*U[0]];
    let u0=1e9,u1=-1e9,v0=1e9,v1=-1e9;for(const b of B){const p=b.p,n=p.length/3,s=b.s=new Float32Array(p.length);for(let i=0,o=0;i<n;i++,o+=3){const x=p[o],y=p[o+1],z=p[o+2],u=(x*U[0]+z*U[2])/cell,v=(x*V[0]+y*V[1]+z*V[2])/cell;s[o]=u;s[o+1]=v;s[o+2]=x*d[0]+y*d[1]+z*d[2];if(u<u0)u0=u;if(u>u1)u1=u;if(v<v0)v0=v;if(v>v1)v1=v;}}
    u0=Math.floor(u0)-2;v0=Math.floor(v0)-2;const w=Math.ceil(u1-u0)+3,h=Math.ceil(v1-v0)+3,near=new Float32Array(w*h).fill(-1e9),far=new Float32Array(w*h).fill(1e9);
    for(const {s,I} of B)for(let t=0;t<I.length;t+=3){const a=I[t]*3,b=I[t+1]*3,c=I[t+2]*3,ax=s[a]-u0,ay=s[a+1]-v0,bx=s[b]-u0,by=s[b+1]-v0,cx=s[c]-u0,cy=s[c+1]-v0,D=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay);if(D<1e-7&&D>-1e-7)continue;
      const x0=Math.ceil(Math.min(ax,bx,cx)-.5),x1=Math.floor(Math.max(ax,bx,cx)-.5),y0=Math.ceil(Math.min(ay,by,cy)-.5),y1=Math.floor(Math.max(ay,by,cy)-.5);if(x0>x1||y0>y1)continue;
      const az=s[a+2],gx=(s[b+2]-az)/D,gy=(s[c+2]-az)/D,f1x=(cy-ay)/D,f1y=-(cx-ax)/D,f2x=-(by-ay)/D,f2y=(bx-ax)/D;
      for(let j=y0;j<=y1;j++)for(let i=x0,k=j*w+x0;i<=x1;i++,k++){const X=i+.5-ax,Y=j+.5-ay,p=X*f1x+Y*f1y,q=X*f2x+Y*f2y;if(p<0||q<0||p+q>1)continue;const z=az+(p*gx+q*gy)*D;if(z>near[k])near[k]=z;if(z<far[k])far[k]=z;}}
    for(const t of T){const {p,n,A,W,m}=t;for(let i=0,o=0;i<m;i++,o+=3){const c=n[o]*d[0]+n[o+1]*d[1]+n[o+2]*d[2],e=c<0?-c:c;if(e<.18)continue;
      const z=p[o]*d[0]+p[o+1]*d[1]+p[o+2]*d[2],b=.005+.006*Math.sqrt(1-Math.min(1,c*c))/e;
      /* both faces of the sheet: +n looks one way along this line, -n the other */
      for(let k=0;k<2;k++){const s=k?-1:1,x=p[o]+n[o]*s*.007,y=p[o+1]+n[o+1]*s*.007,g=p[o+2]+n[o+2]*s*.007,u=(x*U[0]+g*U[2])/cell-u0,v=(x*V[0]+y*V[1]+g*V[2])/cell-v0,j=u<0||v<0||u>=w||v>=h?-1:(v|0)*w+(u|0),zz=x*d[0]+y*d[1]+g*d[2],up=c*s>0,see=j<0||(up?near[j]<=zz+b:far[j]>=zz-b);W[i*2+k]+=e;if(see)A[i*2+k]+=e;}}}}
  /* which face of a sheet is the outer one: every joined piece of one material votes, its own slopes first */
  return T.map(t=>{const {m,p,A,W,M,u}=t,up=new Int32Array(m).map((_,i)=>i),find=i=>{while(up[i]!==i)i=up[i]=up[up[i]];return i;},K=new Map();
    for(let i=0;i<m;i++){const o=i*3,k=((Math.round(p[o]*400)+2048)*4096+Math.round(p[o+1]*400)+2048)*4096+Math.round(p[o+2]*400)+2048+M[u[i]]*68719476736,j=K.get(k);if(j===undefined)K.set(k,i);else up[find(i)]=find(j);}
    if(t.I)for(let q=0;q<t.I.length;q+=3){const a=find(t.id[t.I[q]]);up[find(t.id[t.I[q+1]])]=a;up[find(t.id[t.I[q+2]])]=a;}else for(let q=0;q<t.id.length;q+=3){const a=find(t.id[q]);up[find(t.id[q+1])]=a;up[find(t.id[q+2])]=a;}
    /* (and a smooth patch that looks into the dark on its one side and out into the open on its other goes by the open one) */
    for(let i=0;i<m;i++)for(let k=0;k<2;k++)A[i*2+k]/=W[i*2+k]||1;const n=t.id.length,tri=t.I||t.id.map((_,i)=>i),q2=new Int32Array(m).map((_,i)=>i),fi=i=>{while(q2[i]!==i)i=q2[i]=q2[q2[i]];return i;};for(let q=0;q<tri.length;q+=3){const a=fi(t.id[tri[q]]);q2[fi(t.id[tri[q+1]])]=a;q2[fi(t.id[tri[q+2]])]=a;}
    const s=new Float32Array(m*2),z=new Float32Array(m*2),c=new Float32Array(m);for(let i=0;i<m;i++){const r=find(i),f=fi(i);c[f]++;for(let k=0;k<2;k++){s[r*2+k]+=A[i*2+k];z[f*2+k]+=A[i*2+k];}}
    let flip=0,v=new Float32Array(m);for(let i=0;i<m;i++){const r=find(i),f=fi(i);let k=s[r*2]<.8*s[r*2+1]?1:0;if(z[f*2+k]<.3*z[f*2+1-k]&&z[f*2+1-k]>.45*c[f])k=1-k;flip+=k;v[i]=A[i*2+k];}
    /* evened out along the edges, where the surface goes on smoothly */
    for(let it=0;it<5;it++){const a=v.slice(),w=new Float32Array(m).fill(1);for(let q=0;q<tri.length;q+=3)for(let e=0;e<3;e++){const i=t.id[tri[q+e]],j=t.id[tri[q+(e+1)%3]];if(i===j||t.n[i*3]*t.n[j*3]+t.n[i*3+1]*t.n[j*3+1]+t.n[i*3+2]*t.n[j*3+2]<.97)continue;const d=Math.hypot(p[i*3]-p[j*3],p[i*3+1]-p[j*3+1],p[i*3+2]-p[j*3+2]),g=.5/(1+d*d*2500);a[i]+=v[j]*g;a[j]+=v[i]*g;w[i]+=g;w[j]+=g;}for(let i=0;i<m;i++)v[i]=a[i]/w[i];}
    const o=new Float32Array(t.id.length);for(let i=0;i<o.length;i++)o[i]=v[t.id[i]];t.flip=flip/m;return o;});};
const man=fine=>{const len=Math.hypot,min=Math.min,max=Math.max,cap=(p,a,b,r0,r1)=>{const x=b[0]-a[0],y=b[1]-a[1],z=b[2]-a[2],u=p[0]-a[0],v=p[1]-a[1],w=p[2]-a[2],h=max(0,min(1,(u*x+v*y+w*z)/(x*x+y*y+z*z)));return len(u-x*h,v-y*h,w-z*h)-(r0+(r1-r0)*h);},
  ell=(p,c,r)=>{const x=(p[0]-c[0])/r[0],y=(p[1]-c[1])/r[1],z=(p[2]-c[2])/r[2],l=len(x,y,z),g=len(x/r[0],y/r[1],z/r[2]);return g>1e-6?l*(l-1)/g:-min(...r);},sm=(a,b,k)=>{const h=max(k-Math.abs(a-b),0)/k;return min(a,b)-h*h*k*.25;},Q=p=>[p[0],p[1],Math.abs(p[2])];
  const F=[p=>{let s=ell(p,[-.128,1.722,0],[.096,.118,.076]);s=sm(s,ell(p,[-.092,1.662,0],[.066,.058,.054]),.04);s=sm(s,ell(p,[-.030,1.708,0],[.020,.026,.014]),.02);s=sm(s,ell(Q(p),[-.135,1.708,.079],[.024,.034,.010]),.012);return sm(s,cap(p,[-.165,1.64,0],[-.20,1.52,0],.054,.06),.03);},
    p=>min(max(ell(p,[-.142,1.752,0],[.112,.106,.092]),1.748-p[1]),max(ell(p,[-.045,1.752,0],[.118,.013,.074]),-.075-p[0])),
    p=>{const q=Q(p);let j=cap([p[0],p[1],p[2]*.60],[-.205,1.40,0],[-.19,1.03,0],.108,.112);j=sm(j,cap(q,[-.205,1.475,.03],[-.205,1.445,.165],.062,.064),.05);j=sm(j,ell(p,[-.225,1.535,0],[.088,.050,.092]),.05);j=sm(j,cap(q,[-.20,1.44,.185],[-.02,1.235,.245],.062,.050),.045);j=sm(j,cap(q,[-.02,1.235,.245],[.255,1.335,.175],.050,.036),.035);return j+.0035*Math.sin(p[1]*61+Math.sin(p[0]*37)*1.6)*Math.sin(q[2]*43+p[0]*29);},
    p=>{const q=Q(p);return sm(ell(q,[.335,1.375,.155],[.046,.050,.034]),cap(q,[.33,1.375,.155],[.24,1.33,.175],.028,.030),.03);},
    p=>{let f=ell(p,[-.094,1.664,0],[.080,.070,.064]);f=sm(f,ell(p,[-.030,1.700,0],[.026,.024,.018]),.03);return sm(f,cap(p,[-.155,1.65,0],[-.205,1.53,0],.066,.078),.05)+.0022*Math.sin(p[1]*150+p[0]*40+Math.abs(p[2])*30);},
    p=>{const q=Q(p);return min(ell(q,[-.048,1.727,.033],[.020,.019,.027]),ell(p,[-.034,1.732,0],[.008,.005,.02]),cap(q,[-.06,1.732,.062],[-.13,1.728,.079],.0045,.004));}];
  const pos=[],nrm=[],col=[],mat=[],idx=[];
  /* every piece has its own net, fine where it is small, so the edges between cloth, skin and glass stay clean */
  const net=(w,o,size,h,C,M)=>{h*=fine;const D=F[w],n=size.map(v=>Math.ceil(v/h)),V=new Float32Array((n[0]+1)*(n[1]+1)*(n[2]+1)),at=(i,j,k)=>i+(n[0]+1)*(j+(n[1]+1)*k),pt=(i,j,k)=>[o[0]+i*h,o[1]+j*h,o[2]+k*h];
    for(let k=0;k<=n[2];k++)for(let j=0;j<=n[1];j++)for(let i=0;i<=n[0];i++)V[at(i,j,k)]=D(pt(i,j,k));const id=new Int32Array(V.length).fill(-1);
    for(let k=0;k<n[2];k++)for(let j=0;j<n[1];j++)for(let i=0;i<n[0];i++){let m=0;const c=[0,0,0];for(let e=0;e<12;e++){const a=e>>2,b=(a+1)%3,d=(a+2)%3,u=[0,0,0],v=[0,0,0];u[b]=v[b]=e&1;u[d]=v[d]=e>>1&1;v[a]=1;const f=V[at(i+u[0],j+u[1],k+u[2])],g=V[at(i+v[0],j+v[1],k+v[2])];if(f<0===g<0)continue;const t=f/(f-g);m++;for(let q=0;q<3;q++)c[q]+=u[q]+(v[q]-u[q])*t;}if(!m)continue;
      const p=pt(i+c[0]/m,j+c[1]/m,k+c[2]/m),E=h*.3,a=[0,1,2].map(d=>{const u=p.slice(),v=p.slice();u[d]+=E;v[d]-=E;return D(u)-D(v);}),l=len(...a)||1;id[at(i,j,k)]=pos.length/3;pos.push(p[0],p[1],p[2]-.42);nrm.push(a[0]/l,a[1]/l,a[2]/l);col.push(...C,0);mat.push(M);}
    for(let k=1;k<n[2];k++)for(let j=1;j<n[1];j++)for(let i=1;i<n[0];i++)for(let a=0;a<3;a++){const s=[i,j,k],t=s.slice();t[a]++;const f=V[at(...s)],g=V[at(...t)];if(f<0===g<0)continue;const b=(a+1)%3,d=(a+2)%3,c=(x,y)=>{const u=s.slice();u[b]-=x;u[d]-=y;return id[at(...u)];},R=[c(1,1),c(0,1),c(0,0),c(1,0)];if(R.includes(-1))continue;idx.push(R[0],R[1],R[2],R[0],R[2],R[3]);}};
  net(0,[-.25,1.5,-.12],[.27,.38,.24],.0085,[.20,.105,.065],73);net(1,[-.28,1.72,-.12],[.38,.16,.24],.0075,[.010,.011,.012],75);net(2,[-.36,.98,-.34],[.68,.66,.68],.014,[.040,.046,.050],75);net(3,[.18,1.27,-.24],[.24,.18,.48],.0095,[.20,.105,.065],73);net(4,[-.31,1.44,-.12],[.34,.34,.24],.0085,[.022,.105,.112],75);net(5,[-.16,1.69,-.10],[.16,.08,.20],.0042,[.004,.004,.005],72);
  return {pos:new Float32Array(pos),nrm:new Float32Array(nrm),col:new Float32Array(col),mat:new Float32Array(mat),idx:new Uint32Array(idx)};};
/* the light model as it came (place, slope, material), the finest beside it; once both the light one and where its wheels sit are there, how open each corner stands is sent out for all that wait */
const LO={},FI={},keep=q=>{const n=q.nv,P=new Float32Array(n*3),N=new Float32Array(n*3),M=new Int32Array(n),d=new DataView(q.vb);for(let i=0,o=0;i<n;i++,o+=12){for(let a=0;a<3;a++){P[i*3+a]=q.mn[a]+(q.mx[a]-q.mn[a])*d.getUint16(o+a*2,true)/65535;N[i*3+a]=d.getInt8(o+6+a)/127;}M[i]=d.getUint8(o+9);}
  if(q.x0!==null)P[0]=q.x0;(LO[q.key]=LO[q.key]||{})[q.nm]={P,N,M,I:new Uint32Array(q.ib.slice(0)),to:q.o};};
const stand=key=>{const L=LO[key];if(!L||!L.at||!L.body||!L.wheel)return;const ask=(O,T,nd,cell)=>{T=T.filter(t=>t&&t.to!==undefined);if(!T.length)return;open(O,T,nd,cell).forEach((o,i)=>{const t=T[i],N=new Float32Array(o.length);for(let k=0;k<o.length;k++)N[k]=t.M[k]-.4*(1-o[k]);postMessage({t:'N',n:t.to,N},[N.buffer]);t.to=undefined;});},
    F=L.want&&FI[key]||{},B=[L.body,L.hood,L.engine].filter(Boolean).concat({P:L.wheel.P,I:L.wheel.I,at:L.at}),W=[L.wheel,L.brake].filter(Boolean);ask(B,[L.body,L.hood],44,.0105);ask(W,W,44,.004);ask(W,[F.wheel,F.wheelR,F.brake,F.brakeR],44,.004);ask(B,[F.body,F.hood,F.liner],44,.0105);if(L.want)delete FI[key];};
onmessage=e=>{const q=e.data;try{if(q.t==='man'){const m=man(q.fine);postMessage({t:'man',m},[m.pos.buffer,m.nrm.buffer,m.col.buffer,m.mat.buffer,m.idx.buffer]);}
  else if(q.t==='low'){keep(q);if(q.nm!=='brake'){const N=low(q);postMessage({t:'N',n:q.n,N},[N.buffer]);}}
  else if(q.t==='fine'){(FI[q.key]=FI[q.key]||{})[q.nm]={P:q.pos,N:q.nrm,M:q.mat,to:q.n};}
  else if(q.t==='open'){const L=LO[q.key]=LO[q.key]||{};if(q.fine)L.want=1;else L.at=q.at;stand(q.key);}
  else if(q.t==='panes'){const N=q.nrm;panes(N,i=>[q.pos[i*3],q.pos[i*3+1],q.pos[i*3+2]],i=>q.mat[i],N.length/3);postMessage({t:'N',n:q.n,N},[N.buffer]);}}catch(x){postMessage({t:'bad',x:String(x)});}};};
let wk=null,asked=0,manM=null;const wait=[];
const work=()=>{if(wk!==null)return wk;try{wk=new Worker(URL.createObjectURL(new Blob(['('+WORK+')()'],{type:'text/javascript'})));wk.onerror=e=>{console.warn('truck worker',e.message);try{e.preventDefault();}catch(_){}wk=false;};
  wk.onmessage=e=>{const q=e.data;if(q.t==='man')manM=makeMesh(q.m);else if(q.t==='N'){const w=wait[q.n];wait[q.n]=null;if(w)S.up.push({m:w.m,b:w.b,N:q.N,at:0});}else{S.bad=true;console.warn('truck worker',q.x);}};
  wk.postMessage({t:'man',fine:lv().man});}catch(e){console.warn('truck worker',e);wk=false;}return wk;};
/* a piece of the lighter model as it was unpacked. (The very first corner of its body and of its wheel was packed in the wrong place: a grey plank across the front wheel, a splinter from the hub to the
   rim. Here they go back where the finest model has them) */
const FIX={body:[-1.43,2.46],wheel:[.011,.2199]},ask=(m,b)=>wait.push({m,b})-1;
S.learn=(m,nm,q,vb,ib,o)=>{if(!lv()||m.oom||!work())return;const f=FIX[nm],x=q.mn[0]+(q.mx[0]-q.mn[0])*(vb[0]+vb[1]*256)/65535,x0=f&&Math.abs(x-f[0])<.002?f[1]:null;if(x0!==null){gl.bindBuffer(gl.ARRAY_BUFFER,m.bufs[0]);gl.bufferSubData(gl.ARRAY_BUFFER,0,new Float32Array([x0]));gl.bindBuffer(gl.ARRAY_BUFFER,null);}
  const b=ib.slice().buffer,a=vb.slice().buffer;wk.postMessage({t:'low',key:o.key,x0,n:nm==='brake'?-1:ask(m,1),o:nm==='bodyG'?undefined:ask(m,3),nm,nv:q.nv,mn:q.mn,mx:q.mx,vb:a,ib:b},[a,b]);};
/* the finest: its windows' slopes, and how open the rest of it stands */
S.learnFine=(m,d,nm,key)=>{if(!lv()||!m||m.oom||d.idx||!/^(bodyG?|hood|liner|(wheel|brake)R?)$/.test(nm)||!work())return;const p=d.pos.slice(),n=d.nrm.slice(),t=d.mat.slice(),g=nm==='bodyG';wk.postMessage({t:g?'panes':'fine',key,nm,n:ask(m,g?1:3),pos:p,nrm:n,mat:t},[p.buffer,n.buffer,t.buffer]);};
/* all its pieces are there: now where the wheels sit (they close the arches) */
S.learnt=(o,fine)=>{if(!lv()||!wk)return;const I=o.info,x=I.fx,y=I.R-.025,r=(I.Rr||I.R)-.025,a=I.tw,b=I.twR||a;wk.postMessage({t:'open',key:o.key,fine,at:[[x,y,-a],[x,y,a],[x-I.wb,r,-b],[x-I.wb,r,b]]});};
/* (the finest is not shown before that is known of it) */
S.ready=o=>!lv()||!wk||S.bad||!!o.body.open;
/* a quarter of a megabyte in one picture, no more */
const take=()=>{const q=S.up[0],b=q&&q.m.bufs&&q.m.bufs[q.b];if(!q)return;if(b&&gl.isBuffer(b)){const n=Math.min(65536,q.N.length-q.at);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferSubData(gl.ARRAY_BUFFER,q.at*4,q.N,q.at,n);gl.bindBuffer(gl.ARRAY_BUFFER,null);q.at+=n;}else q.at=q.N.length;if(q.at>=q.N.length){if(q.b===3)q.m.open=true;else q.m.even=true;S.up.shift();}};
/* what is moulded into the wall of the tyres (upper half), and the number plate (lower half) */
let ty=null,tyOk=false;const F1='"Saira Condensed",Impact,sans-serif',letters=()=>{const have=!document.fonts||document.fonts.check('900 112px "Saira Condensed"');if(ty&&(tyOk||!have))return ty;tyOk=have;
  const c=document.createElement('canvas');c.width=4096;c.height=256;const g=c.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,4096,256);g.fillStyle='#fff';g.textBaseline='middle';
  /* (the band is drawn 1.84 times as wide as high) */const w=1.84;g.scale(w,1);g.font='900 112px '+F1;g.fillText('NOIZY STUDIO',60/w,68,1330/w);g.font='800 70px '+F1;g.fillText('MUD  TERRAIN',1560/w,68,800/w);g.font='600 40px '+F1;g.fillText('LT315/75R16   127/124Q   M+S',2560/w,40,900/w);g.fillText('TUBELESS   LOAD RANGE E',2560/w,94,900/w);g.setTransform(1,0,0,1,0,0);
  g.fillRect(3560,24,8,80);for(let i=0;i<7;i++)g.fillRect(3620+i*44,34+(i%2)*10,26,60-(i%2)*20);
  g.font='800 124px '+F1;g.textAlign='center';try{g.letterSpacing='34px';}catch(e){}g.fillText('NOIZY',82+328+17,196,600);
  if(!ty)ty=R.G.texture(4096,256,'rgba8',{mips:true,wrap:'repeat',aniso:8});gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,ty.t);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,c);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.generateMipmap(gl.TEXTURE_2D);return ty;};
/* light that falls on the ground comes back: the pool in front of the headlights, the red one behind the brake lamps (less over water, which sends it on). And is it water that lies there, for the mirror in the paint */
const BoP=new Float32Array(8),BoC=new Float32Array(6),Lf=new Float32Array(4);
const back=(P,t,y,wl)=>{const G=R.G,M=t.M,on=APP.lights?1:0,br=t.brkIn>.05?1:0,w=wl>-90&&MLS.h0+wl>FLOOR.y+.004?1:0;S.wt=S.wt===undefined?w:S.wt+(w-S.wt)*.06;const k=mix(1,.35,S.wt),hk=1.5*LOOK.hl*CLOCK.hl*on*k*2.2,rk=k*(br?(SKY.lightsOn?.6:.25):.25*on);
  const put=(i,x,r)=>{BoP[i*4]=t.p[0]-RO[0]+M[0]*x;BoP[i*4+1]=y-RO[1]+.05;BoP[i*4+2]=t.p[2]-RO[2]+M[6]*x;BoP[i*4+3]=r;};put(0,4.6,5);put(1,-3.4,1.6);BoC[0]=hk;BoC[1]=hk*.96;BoC[2]=hk*.86;BoC[3]=rk;BoC[4]=rk*.030;BoC[5]=rk*.015;
  const e=(CLOCK.now||{e:-20}).e;Lf[0]=S.wt;Lf[1]=1-.45*sst(18,60,e);Lf[2]=sst(9,26,e);G.uni(P,'uBoP',BoP);G.uni(P,'uBoC',BoC);G.uni(P,'uLf',Lf);G.tex(P,{uTyT:letters(),uExpo:R.expo[R.expoI]});};
const mix=(a,b,k)=>a+(b-a)*k;
/* which model: on Ultra the finest as soon as the truck fills a third of the picture, and its shadow close by from the better one */
S.close=px=>GFX.level==='ultra'&&Math.max(4.9*px/R.iw,2.35*px/R.ih)>1/3;
S.cast=lo=>GFX.level==='ultra'&&lo.body?lo:null;
/* called while the truck is painted: are its windows laid over it later? Then who sits behind them */
S.clear=(t,Q,M,pm)=>{if(!lv()||!S.on||!S.see||!S.PG||!S.P||SHEET.mirroring||CUR.P!==S.P||t===GAME.car&&cockOn())return false;S.seen.push({t,Q,M:M.slice(),L:(pm&&pm.body||M).slice()});return true;};
S.man=(t,M)=>{if(!manM||t!==GAME.car||mlIsStock(t))return null;const c=R.U.uCam;return Math.hypot(M[12]-c[0],M[13]-c[1],M[14]-c[2])<45?manM:null;};
const drawGlass=(rr,U,texs)=>{const G=rr.G,P=G.use(S.PG);G.set(P,U);G.tex(P,texs);landUniforms(P);const was=CUR,u=(CUR=litOf(P)).u;S.use(P,U);gl.enable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.ONE,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE);
  gl.uniform1f(u.uMudLocal,1);gl.uniform1f(u.uMudOff,0);gl.uniform1f(u.uPrevOn,1);gl.uniform1f(u.uHC,1);G.uni(P,'uLamps',APP.lights?1:0);
  for(const q of S.seen){gl.uniformMatrix4fv(u.uM,false,q.M);gl.uniformMatrix4fv(u.uPrevM,false,q.L);mlCoatBind(q.t,u);for(const s of [-1,1]){gl.uniform1f(u.uSide,s);/* (nearest first in the depth: what flies behind the truck is not painted over its windows) */gl.depthMask(s>0);for(const m of [q.Q.bodyG,q.Q.hoodG])if(m)drawMesh(m);}}
  gl.depthMask(false);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.uniform1f(u.uHC,0);gl.uniform1f(u.uMudLocal,0);gl.bindVertexArray(null);CUR=was;};
/* where the lamps are on the truck: x, y, z (both sides), size, colour */
const LAMP=[[2.365,1.185,.565,.048,1,.9,.72],[2.365,1.185,.715,.048,1,.9,.72],[1.08,1.487,.853,.045,1,.9,.72],[-.115,2.22,.17,.044,1,.955,.88],[-.115,2.22,.5,.044,1,.955,.88],[2.605,.942,.6,.04,1,.955,.88]],beam=c=>{c=Math.max(c,0);return .05+.45*c**5+4*c**36+30*c**420;},uL=new Float32Array(GN*8);
const lamps=()=>{const o=[],e=R.U.uCam,on=APP.lights?S.lamp:0;for(const t of [GAME.car,MLR.other]){const M=t&&t.drawPrev&&t.drawPrev.body;if(!M||t===GAME.car&&cockOn())continue;const at=(x,y,z,f)=>{const P=[0,1,2].map(k=>M[k]*x+M[4+k]*y+M[8+k]*z+M[12+k]),v=[e[0]-P[0],e[1]-P[1],e[2]-P[2]],d=Math.hypot(...v);f(P,d,(v[0]*M[0]+v[1]*M[1]+v[2]*M[2])/d);};
    if(on>0&&!mlIsStock(t))for(const q of LAMP)for(const z of [-1,1])at(q[0],q[1],q[2]*z,(P,d,c)=>{const I=25*beam(c)*on*(q[1]===2.22||q[0]>2.5?.8:1);if(I>2.2)o.push([I/d/d,...P,q[3],I*q[4],I*q[5],I*q[6]]);});
    const br=t.brkIn>.05?5.5:on*2.;if(br>0)for(const z of [-.777,.777])at(-2.375,1.333,z,(P,d,c)=>{if(c<-.1){const I=br*c*c*(APP.lights?1:.7);o.push([I/d/d,...P,.07,I,I*.05,I*.025]);}});}
  return o.sort((a,b)=>b[0]-a[0]).slice(0,GN);};
const it={prepare(){S.seen.length=0;if(S.up.length)take();},
  glass(rr,U,texs){if(S.seen.length&&S.PG&&!showActive())drawGlass(rr,U,texs);},
  particles(rr,U){if(!S.PL||showActive()||!(S.glare>0)||!GAME.car||!CAM.last)return;const L=lamps();if(!L.length)return;const G=rr.G,P=S.PL;uL.fill(0);L.forEach((q,k)=>uL.set(q.slice(1),k*8));G.use(P);
    G.set(P,{uL,uVPnj:U.uVPnj,uNear:rr.near,uFar:rr.far,uOut:[rr.W,rr.H],uK:S.glare*.0035,uFoc:rr.H*.5*U.uProj[5],uSpr:lv().spr,uNl:L.length});G.tex(P,{uDepth:rr.dT,uExpo:rr.expo[rr.expoI]});
    gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.disable(gl.CULL_FACE);gl.disable(gl.DEPTH_TEST);gl.depthMask(false);gl.bindVertexArray(G.empty);gl.drawArraysInstanced(gl.TRIANGLES,0,6,L.length*2);GLC.n++;gl.bindVertexArray(null);gl.depthMask(true);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);}};
S.init=()=>{if(!lv())return;R.extra.push(it);S.PL=R.G.program('truck glare',GLV,GLF);S.PL.own=true;work();};
return S;})();
