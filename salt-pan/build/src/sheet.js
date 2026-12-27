/* ================= SALT PAN: THE GROUND AND THE WATER, ONE SHEET =================
   Dry sand, salt, mud and sea are one surface with a depth over it (under zero: dry). It follows you to the horizon in squares that double in size with
   the distance; the wheels' ruts, the wet, the tyres' print come from the soil the physics drives on (MLS), untouched.
   Once a frame, before the picture: the ripples (a small square of real waves), what the wheels do to the water (uWake), and everything that stands on
   the water drawn once more upside down (uMir). Then the sheet itself, after the truck and the palms, so that no dot is painted twice */
const SHEET=(()=>{
let GL='@@SHEET_GLSL@@';
const cut=(a,b)=>{const i=GL.indexOf('//@'+a+'\n')+a.length+4,j=b?GL.indexOf('//@'+b+'\n'):GL.length;return GL.slice(i,j);};
const S={on:true,ready:false,mirroring:false,mir:0,tris:0,squares:0,P:null,PP:null,gate:0,glow:0,off:{mirror:false,wake:false}};
const LV={mobile:{K:72,fin:9,mir:.27,wake:.60,mat:1024,an:2},low:{K:84,fin:9,mir:.30,wake:.66,mat:1024,an:4},medium:{K:110,fin:10,mir:.40,wake:.75,mat:1024,an:8},high:{K:140,fin:10,mir:.5,wake:1,mat:1024,an:8}};
const lv=()=>LV[GFX.level]||LV.high;
const ROOT=16384,CELLS=16;                                /* the biggest square, and how many cells across each square has */
/* ---------- pictures made once ---------- */
const FSV='out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.-1.,1.,1.);}';
const TILE=`float hh(vec2 p,float n,float k){p=mod(p,n);vec3 q=fract(vec3(p.xyx)*.1031+k*.137);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 h2(vec2 p,float n,float k){return vec2(hh(p,n,k),hh(p+vec2(37.,91.),n,k+3.7));}
float tn(vec2 v,float n,float k){vec2 p=v*n,i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(hh(i,n,k),hh(i+vec2(1,0),n,k),u.x),mix(hh(i+vec2(0,1),n,k),hh(i+vec2(1,1),n,k),u.x),u.y);}
/* pans of very different sizes: a cell's weight pushes its walls out. x distance to the wall, y how lopsided the wall is, z the cell's number */
vec3 pans(vec2 v,float n,float k,float wt){vec2 p=v*n,i0=floor(p),f=fract(p),mr=vec2(0.),mg=vec2(0.);float md=9.,mw=0.;
  for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){vec2 g=vec2(i,j),o=.12+.76*h2(i0+g,n,k),r=g+o-f;float w=wt*hh(i0+g+vec2(11.,5.),n,k+9.),d=dot(r,r)-w;if(d<md){md=d;mr=r;mg=g;mw=w;}}
  float ed=9.,s=0.;for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){vec2 g=mg+vec2(i,j),o=.12+.76*h2(i0+g,n,k),r=g+o-f,q=r-mr;float l=dot(q,q);if(l<1e-5)continue;float w=wt*hh(i0+g+vec2(11.,5.),n,k+9.),e=((dot(r,r)-w)-(dot(mr,mr)-mw))/(2.*sqrt(l));if(e<ed){ed=e;s=hh(i0+mg+i0+g,n,k+21.)-.5;}}
  return vec3(ed,s,hh(i0+mg,n,k+5.));}
`;
const NOISE4='in vec2 vT;out vec4 o;'+TILE+'float f4(float n,float k){return tn(vT,n,k)*.50+tn(vT,n*2.,k+1.)*.26+tn(vT,n*5.,k+2.)*.15+tn(vT,n*11.,k+3.)*.09;}void main(){o=vec4(f4(4.,1.),f4(6.,11.),f4(5.,21.),f4(7.,31.));o=clamp((o-.5)*1.5+.5,0.,1.);}';
/* four grounds: how high (0 to 1), how light, each square of it repeating without a seam. 0 salt crust 16 m, 1 mud 12.8 m, 2 sand 8 m, 3 a square metre of grains */
const MATH_='in vec2 vT;out vec4 o;uniform int uL;'+TILE+`
vec2 crust(vec2 v){const float L=16.;vec2 m=v*L;
  vec2 w=(vec2(tn(v,8.,1.),tn(v,8.,2.))-.5)*.5+(vec2(tn(v,32.,3.),tn(v,32.,4.))-.5)*.13+(vec2(tn(v,128.,5.),tn(v,128.,6.))-.5)*.030;
  vec3 a=pans((m+w)/L,8.,1.,.42),b=pans((m+w*1.6)/L,24.,2.,.30);
  float ea=a.x*2.,eb=b.x/1.5,n1=tn(v,16.,7.),n2=tn(v,64.,8.),n3=tn(v,192.,9.),n4=tn(v,512.,10.),lu=mix(tn(v,70.,31.),n3,.45);
  float wd=mix(.035,.110,n1*n1)*(.55+n2)*(.80+.4*lu),al=smoothstep(.12,.62,tn(v,12.,13.)*.6+n1*.4),t=clamp(ea/wd,0.,1.),pr=(1.-t)*(1.-t)*(1.+2.*t),cr=.46+.46*lu+.40*(n4-.5);
  float hr=mix(.10,.86,al*(.45+.55*n2))*pr*cr,cb=smoothstep(.62,.80,n4*.6+n3*.4+.18*(1.-smoothstep(0.,.16,ea)))*(1.-smoothstep(.05,.22,ea))*.15;
  float wb=mix(.014,.034,n2),tb=clamp(eb/wb,0.,1.),pb=(1.-tb)*(1.-tb)*(1.+2.*tb)*smoothstep(.42,.80,tn(v,8.,14.)*.7+n2*.3+.22*(a.z-.5));
  float h=.10+hr+cb+pb*(.10+.12*n3)+(n2-.5)*.035+(n3-.5)*.030+(n4-.5)*.022+.05*(tn(v,4.,12.)-.5)-.030*smoothstep(0.,.5,ea);
  float mud=smoothstep(.50,.86,tn(v,8.,15.)*.55+tn(v,48.,16.)*.28+.17*a.z)*smoothstep(.05,.4,ea);
  return vec2(h,.60+.12*(a.z-.5)+.10*(n2-.5)+.10*(n3-.5)+.24*pr*(.6+.8*n4)+.03*pb-.10*smoothstep(1.2,2.2,ea/wd)*(1.-smoothstep(2.2,5.,ea/wd))*al-.14*mud);}
/* mud the tide left: soft swells, small runnels, worms' casts, here and there a crack and a shell */
vec2 mud(vec2 v){float a=tn(v,14.,1.),b=tn(v,40.,2.),c=tn(v,110.,3.),d=tn(v,300.,4.),e=tn(v,620.,5.);vec2 w=(vec2(b,tn(v,40.,7.))-.5)*.012;
  float run=1.-smoothstep(0.,.16,abs(tn(v+w,22.,8.)-.5)),cast_=0.;{vec3 q=pans(v,150.,6.,.3);cast_=step(.80,q.z)*smoothstep(.06,.34,q.x);}
  vec3 k=pans(v+w*.6,34.,9.,.35);float crk=(1.-smoothstep(.0,.050,k.x))*smoothstep(.52,.70,tn(v,9.,10.));
  float h=.5+.34*(a-.5)+.26*(b-.5)+.15*(c-.5)+.08*(d-.5)-.12*run*a+.16*cast_*(.6+.6*d)-.22*crk;return vec2(h,.60+.16*(b-.5)+.16*(c-.5)+.20*(d-.5)+.12*(e-.5)-.10*run-.34*crk+.10*cast_);}
/* sand the wind or the last water combed: ripples a hand apart that split and join, smooth between */
vec2 sand(vec2 v){float w1=tn(v,5.,1.),w2=tn(v,17.,2.),w3=tn(v,60.,3.),ph=6.2831853*(56.*v.x+5.*v.y+3.4*w1+1.15*w2+.16*w3),s=sin(ph+.55*sin(ph)),st=smoothstep(.30,.72,tn(v,6.,4.)*.65+w2*.35);
  float f=tn(v,170.,5.),g=tn(v,500.,6.);float h=.5+.40*(-s*.5)*st+.22*(w2-.5)+.12*(w3-.5)+.09*(f-.5)+.05*(g-.5);return vec2(h,.60+.05*(-s)*st+.10*(w3-.5)+.12*(f-.5)+.14*(g-.5));}
vec2 grain(vec2 v){float a=tn(v,18.,1.),b=tn(v,52.,2.),c=tn(v,140.,3.),d=tn(v,330.,4.);vec3 p=pans(v,64.,5.,.45),q=pans(v,26.,6.,.4);float peb=step(.86,p.z)*smoothstep(.03,.30,p.x),big=step(.965,q.z)*smoothstep(.05,.34,q.x);
  return vec2(clamp(.40*(a*.3+b*.35+c*.35)+.18*d+.30*peb+.42*big,0.,1.),.5+.30*(d-.5)+.22*(c-.5)+.10*(b-.5)+(hh(floor(v*64.),64.,9.)-.35)*.30*peb+(big>0.?.16:0.));}
void main(){vec2 r=uL==0?crust(vT):uL==1?mud(vT):uL==2?sand(vT):grain(vT);o=vec4(clamp(r,0.,1.),0.,1.);}`;
const MATS_='in vec2 vT;out vec4 o;uniform sampler2D uA;uniform vec2 uK;void main(){ivec2 s=textureSize(uA,0),p=ivec2(gl_FragCoord.xy);\n#define H(x,y) texelFetch(uA,(p+ivec2(x,y)+s)%s,0).r\n  vec2 g=vec2(H(1,0)-H(-1,0),H(0,1)-H(0,-1))*uK.x;o=vec4(texelFetch(uA,p,0).rg,clamp(g/uK.y+.5,0.,1.));}';
/* wind ripples: 16 waves that fit the square, each running at its own true speed. Slope, how curved (the light threads on the floor), the slope squared:
   far off, where a dot covers many waves, that last one says how rough the water is there */
const RW=16,RN=128,RIPF='in vec2 vT;out vec4 o;uniform vec4 uW['+RW+'];void main(){vec2 s=vec2(0.);float c=0.;for(int i=0;i<'+RW+';i++){vec4 w=uW[i];float a=6.2831853*dot(w.xy,vT)+w.w,k=w.z;s-=w.xy*(sin(a)*k);c-=dot(w.xy,w.xy)*cos(a)*k*.2;}o=vec4(s,c,dot(s,s));}';
const waves=new Float32Array(RW*4),W0=[];
{let q=91;const rnd=()=>{q=q+0x6D2B79F5|0;let t=Math.imul(q^q>>>15,1|q);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};let sum=0;
  for(let i=0;i<RW;i++){const u=(i+rnd())/RW,n=3*Math.pow(8,u),a=-.98+(rnd()+rnd()+rnd()-1.5)*1.5,x=Math.round(n*Math.cos(a))||1,y=Math.round(n*Math.sin(a)),m=Math.hypot(x,y),k=6.2831853*m/2,om=Math.sqrt((9.81*k+7.3e-5*k*k*k)*Math.tanh(k*.03)),s=Math.pow(m/3,-.9)/m;W0.push([x,y,s,rnd()*6.2831853,om]);sum+=s*s*m*m/2;}
  const g=1/Math.sqrt(sum);for(const w of W0)w[2]*=g;}
/* what the water sheet round the truck does (the game's own solved ripples, MLRP), seen from the lens: slope, churned */
const WKV='layout(location=0) in vec3 aP;layout(location=2) in vec4 aC;uniform mat4 uVP;uniform vec3 uAt;out vec4 vC;void main(){vC=aC;gl_Position=uVP*vec4(aP+uAt,1.);}';
const WKF='in vec4 vC;out vec4 o;void main(){o=vec4(vC.rgb,0.);}';
let G,noise,mat,ripT,ripF,pR,vao,ib,vbI,blank,pW,wkT,wkF,wkW=0,mT,mD,mF,mW=0,U2={},levelMade='';
function full(P,fb){gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.depthMask(false);G.bind(fb);G.use(P);G.fullscreen();gl.depthMask(true);}
function bake(){const q=lv();
  noise=G.texture(256,256,'rgba8',{mips:true,wrap:'repeat'});let fb=G.target([noise]);const pN=G.program('sheet noise',FSV,NOISE4);full(pN,fb);gl.bindTexture(gl.TEXTURE_2D,noise.t);gl.generateMipmap(gl.TEXTURE_2D);G.delTarget(fb);
  const n=q.mat,A=G.texture(n,n,'rgba16f',{wrap:'repeat',filter:'nearest'}),fa=G.target([A]),pH=G.program('sheet grounds',FSV,MATH_),pS=G.program('sheet slopes',FSV,MATS_);mat=G.texture(n,n,'rgba8',{layers:4,mips:true,wrap:'repeat',aniso:q.an});
  [[16,.042,2.2],[12.8,.040,2],[8,.016,1.1],[1,.005,2]].forEach((m,i)=>{G.use(pH);G.uni(pH,'uL',i);full(pH,fa);const f=G.target([{tex:mat,layer:i}]);G.use(pS);G.uni(pS,'uK',[m[1]*n/m[0]/2,m[2]]);G.tex(pS,{uA:A});full(pS,f);G.delTarget(f);});
  gl.bindTexture(gl.TEXTURE_2D_ARRAY,mat.t);gl.generateMipmap(gl.TEXTURE_2D_ARRAY);G.delTarget(fa);G.del(A);
  ripT=G.texture(RN,RN,'rgba16f',{mips:true,wrap:'repeat',aniso:q.an});ripF=G.target([ripT]);
  for(const P of [pN,pH,pS]){const i=G.programs.indexOf(P);if(i>=0)G.programs.splice(i,1);gl.deleteProgram(P.p);gl.deleteShader(P.vs);gl.deleteShader(P.fs);}}
function init(){G=R.G;
  /* one square of 16 x 16 cells, drawn as often as squares are in sight */
  const v=[],I=[],n=CELLS+1;for(let j=0;j<n;j++)for(let i=0;i<n;i++)v.push(i,j);for(let j=0;j<CELLS;j++)for(let i=0;i<CELLS;i++){const a=j*n+i,b=a+1,c=a+n,d=c+1;if((i+j)&1)I.push(a,c,b,b,c,d);else I.push(a,c,d,a,d,b);}
  vao=gl.createVertexArray();gl.bindVertexArray(vao);const vb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
  vbI=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vbI);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,4,gl.FLOAT,false,0,0);gl.vertexAttribDivisor(1,1);
  ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(I),gl.STATIC_DRAW);S.n=I.length;gl.bindVertexArray(null);
  blank=G.texture(1,1,'rgba16f',{filter:'nearest'});bake();pR=G.program('sheet ripples',FSV,RIPF);pW=G.program('sheet wake',WKV,WKF);programs();TRAIL.init(FSV,TILE,full);S.ready=true;}
function programs(){const H=rutShaders(),sk=H.SKY_FS,stars=sk.slice(sk.indexOf('uniform vec3 uSunDisc'),sk.indexOf('vec3 skyPicture(')),d=landDefs();delete d.LEAN_D;delete d.LEAN_N;
  const GROUND=cut('GROUND_','FS'),old=[S.P,S.PP],V=cut('VS','GROUND_').replace('//@GROUND\n',GROUND),FS=cut('FS').replace('//@GROUND\n',GROUND);
  S.P=G.program('sheet',V,H.HEAD+stars+FS,d);S.PP=G.program('sheetProbe',V,H.HEAD+stars+FS,Object.assign({PROBE:1},d));
  for(const P of old)if(P){const i=G.programs.indexOf(P);if(i>=0)G.programs.splice(i,1);gl.deleteProgram(P.p);}levelMade=GFX.level;}
/* ---------- which squares ---------- */
let L=new Float32Array(4*1024),NQ=0;const CH=[0,0,0,0];
/* a place's distance as the vertex shader counts it: to the lens, or to the truck and a bit */
function near(x,z,s,e,t,o){const dx=e[0]<x?x-e[0]:e[0]>x+s?e[0]-x-s:0,dz=e[2]<z?z-e[2]:e[2]>z+s?e[2]-z-s:0,tx=t[0]<x?x-t[0]:t[0]>x+s?t[0]-x-s:0,tz=t[1]<z?z-t[1]:t[1]>z+s?t[1]-z-s:0;return Math.min(Math.hypot(dx,e[1],dz),Math.hypot(tx,tz)+o);}
const mn=[0,0,0],mx=[0,0,0];
function pick(F,e,t,o,K,fin,reach,ho){NQ=0;const A=WG.mlA||{x:0,z:0},ax=A.x,az=A.z;
  const go=(x,z,s,d)=>{const m=near(x,z,s,e,t,o);if(m>reach)return;
    const isl=Math.abs(x+s/2-ax)<s/2+900&&Math.abs(z+s/2-az)<s/2+900;mn[0]=x;mn[2]=z;mx[0]=x+s;mx[2]=z+s;mn[1]=ho-1.5;mx[1]=ho+(isl?16:1.2);if(F&&!boxVisible(F,mn,mx))return;
    const c=s/CELLS;if(d<fin&&m<c*.5*K){const h=s/2,l=e[0]<x+h?0:1,r=e[2]<z+h?0:1;go(x+l*h,z+r*h,h,d+1);go(x+(1-l)*h,z+r*h,h,d+1);go(x+l*h,z+(1-r)*h,h,d+1);go(x+(1-l)*h,z+(1-r)*h,h,d+1);return;}
    if(NQ*4+4>L.length){const B=new Float32Array(L.length*2);B.set(L);L=B;}
    const q=NQ++*4;L[q]=x-RO[0];L[q+1]=z-RO[2];L[q+2]=s;L[q+3]=d;};
  const bx=Math.floor(e[0]/ROOT-.5),bz=Math.floor(e[2]/ROOT-.5);for(let j=0;j<2;j++)for(let i=0;i<2;i++)go((bx+i)*ROOT,(bz+j)*ROOT,ROOT,0);return NQ;}
/* ---------- the numbers every pass needs ---------- */
const V4=()=>new Float32Array(4),uPl=V4(),uPw=V4(),uPq=V4(),uPi=V4(),uPt=V4(),uWa=V4(),uMi=V4(),uGw=V4(),uPf=V4(),uPc=new Float32Array(2),uPo=new Float32Array(2);
function numbers(){const on=MLS.ready?1:0,cs=MLS.T*MLS.C,wx=MLS.x0+(MLS.wc[0]+.5)*cs,wz=MLS.z0+(MLS.wc[1]+.5)*cs,half=(MLS.NW/MLS.T/2-1)*cs,c=GAME.car,q=CLOCK.now||{e:-20};
  uPl.set([MLS.x0-RO[0],MLS.z0-RO[2],1/MLS.WS,on]);const ok=on&&Number.isFinite(wx);uPw.set([ok?wx-RO[0]:0,ok?wz-RO[2]:0,1/(MLS.NW*MLS.C),ok?Math.min(half,hcValid):-1]);uPq.set([1/MLS.NW,MLS.C,(on?MLS.h0:WG.mlA?WG.mlLevel():0)-RO[1],on?mlNow():0]);
  uPf[0]=FLATS.off[0];uPf[1]=FLATS.off[1];{const I=FLATS.islAt;if(I)uPi.set([I[0]-RO[0],I[1]-RO[2],I[2],1]);}
  uPo[0]=RO[0];uPo[1]=RO[2];uPt[0]=c.p[0]-RO[0];uPt[1]=c.p[2]-RO[2];
  /* the water by the hour: how much of a mirror (less at noon, or the turquoise is gone; far more from above at night, so that you drive among the stars) */
  const day=sst(-3,14,q.e),night=1-sst(-12,-3,q.e),env=R.U.uRain||0;uWa.set([.8+1.6*env,.03+.97*day,sst(6,24,q.e),1-.45*sst(18,60,q.e)]);uMi[2]=(1-.45*sst(18,60,q.e))*(1+9*night);uMi[3]=1-.86*night;
  /* how bright the blue is: none under the sun, and the less the darker the night, because the eye opens (as in the film) */
  S.gate=1-sst(-10,-4,q.e);{const l=c=>.2126*c[0]+.7152*c[1]+.0722*c[2],m=(l(SKY.skyHor)+l(SKY.ambUp))*.5;if(TRAIL.force)S.gate=1;S.glow=TRAIL.off.glow?0:S.gate*TRAIL.k*Math.max(.12,Math.min(6,2.8*Math.pow(Math.max(m,0)/.23,.68)));}
  uGw.set([.05,.55,1,S.glow]);}
function uniforms(P,U,texs,K){G.use(P);G.set(P,U);G.tex(P,texs);uPc[0]=K;for(const [k,v] of [['uPl',uPl],['uPw',uPw],['uPq',uPq],['uPi',uPi],['uPf',uPf],['uPt',uPt],['uWa',uWa],['uMi',uMi],['uGw',uGw],['uPc',uPc],['uPo',uPo]])G.uni(P,k,v);
  G.tex(P,{uNoi:noise,uRip:ripT,uWake:wkT||blank,uMir:mT||blank,uMat:mat,uIsl:FLATS.islT||blank});}
function draw(){gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,vbI);gl.bufferData(gl.ARRAY_BUFFER,L.subarray(0,NQ*4),gl.STREAM_DRAW);gl.drawElementsInstanced(gl.TRIANGLES,S.n,gl.UNSIGNED_SHORT,0,NQ);gl.bindVertexArray(null);GLC.n++;}
/* ---------- the mirror picture ----------
   The camera's own matrix times "flip about the water", so a thing's reflection falls on the very dot where flat water would show it. The near plane is
   laid along the water: what is under it is not mirrored */
const mul=(a,b)=>{const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++){let s=0;for(let k=0;k<4;k++)s+=a[k*4+r]*b[c*4+k];o[c*4+r]=s;}return o;},xf=(m,x,y,z)=>[0,1,2,3].map(r=>m[r]*x+m[4+r]*y+m[8+r]*z+m[12+r]);
function mirror(R,U){S.mir=0;const c=CAM.last,t=GAME.car;if(S.off.mirror||!c||!t||showActive())return;const q=lv(),w=Math.max(64,Math.round(R.W*q.mir)),h=Math.max(32,Math.round(R.H*q.mir));
  if(mW!==w*10000+h){mW=w*10000+h;G.del(mT);G.del(mD);G.delTarget(mF);mT=G.texture(w,h,'rgba16f');mD=G.texture(w,h,'depth24',{filter:'nearest'});mF=G.target([mT],mD);}
  let lev=0;if(MLS.ready){const l=mlWL(t.p[0],t.p[2]);if(l>-90)lev=l;}lev+=uPq[2];S.lev=lev;const cam=U.uCam;if(cam[1]<=lev+.02)return;
  const Y=new Float32Array([1,0,0,0,0,-1,0,0,0,0,1,0,0,2*lev,0,1]),VP=mul(U.uVP,Y),inv=mul(Y,U.uInvVP),cm=[cam[0],2*lev-cam[1],cam[2]];
  /* above the horizon there is no water: nothing to draw there */
  let top=-1;for(const x of [-1,1]){const a=xf(U.uInvVP,x,-1,1),b=xf(U.uInvVP,x,1,1),ya=a[1]/a[3]-cam[1],yb=b[1]/b[3]-cam[1];if(ya<0)top=Math.max(top,yb<0?1:ya/(ya-yb)*2-1);}if(top<=-1)return;const sh=Math.min(h,Math.ceil((top*.5+.5)*h)+4);
  let al=1e9;for(const x of [-1,1])for(const y of [-1,1]){const p=xf(inv,x,y,1),X=[p[0]/p[3],p[1]/p[3],p[2]/p[3]],wq=xf(VP,...X)[3],d=X[1]-lev;if(d>0)al=Math.min(al,2*wq/d);}if(al>1e8)al=8;
  const cutM=Float32Array.from(VP);for(let i=0;i<4;i++)cutM[i*4+2]=al*[0,1,0,-lev][i]-VP[i*4+3];
  Object.assign(U2,U,{uVP:cutM,uVPnj:mul(U.uVPnj,Y),uPrevVP:mul(U.uPrevVP,Y),uCam:cm,uInvVP:inv,uView:mul(U.uView,Y),uRes:[w,h]});
  G.bind(mF);gl.enable(gl.SCISSOR_TEST);gl.scissor(0,0,w,sh);gl.clearColor(0,0,0,59000);gl.clearDepth(1);gl.depthMask(true);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.frontFace(gl.CW);
  const texs=R.texSet(),TK=[t].concat(MLR.other&&MLR.other!==t?[MLR.other]:[]),kept=TK.map(k=>k.drawPrev),e0=c.eye;S.mirroring=true;
  try{TK.forEach(k=>{k.drawPrev=k.mirPrev||(k.mirPrev={});});CARHOOK.opaque(R,U2,texs);const n0=APP.carTris;LAND.mirror(R,U2,texs,q);APP.carTris=n0;const Ps=G.use(R.P.sky);G.set(Ps,U2);mlVista(R,Ps);G.fullscreen();S.mir=1;}
  finally{S.mirroring=false;TK.forEach((k,i)=>{k.drawPrev=kept[i];});gl.frontFace(gl.CCW);gl.disable(gl.SCISSOR_TEST);}}
/* ---------- the picture of the touched water ---------- */
function wake(R,U){const w=Math.max(64,Math.round((R.iw||R.W)*lv().wake)),h=Math.max(32,Math.round((R.ih||R.H)*lv().wake));if(wkW!==w*10000+h){wkW=w*10000+h;G.del(wkT);G.delTarget(wkF);wkT=G.texture(w,h,'rgba16f',{mips:true});wkF=G.target([wkT]);S.wkClean=false;}
  const q=MLRP,c=GAME.car;HCstream.active=!!(q.on&&q.mesh&&q.quiet<1.5&&q.peak>.003&&!c.rt);const tr=MLS.ready&&!c.rt&&!S.off.wake&&(MLS.clock-TRAIL.waving<7||S.glow>0&&MLS.clock-TRAIL.glowing<TRAIL.LEN);if(!HCstream.active&&!tr&&S.wkClean)return;
  G.bind(wkF);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);S.wkClean=!HCstream.active&&!tr;const mip=()=>{gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,wkT.t);gl.generateMipmap(gl.TEXTURE_2D);};if(S.wkClean)mip();if(tr&&!HCstream.active){TRAIL.paint(U,w,h,S.glow);mip();}if(!HCstream.active)return;
  if(q.dirty&&q.u0<=q.u1){const a=q.u0*q.n,m=(q.u1-q.u0+1)*q.n;gl.bindBuffer(gl.ARRAY_BUFFER,q.mesh.bufs[2]);gl.bufferSubData(gl.ARRAY_BUFFER,a*16,q.col,a*4,m*4);q.u0=1;q.u1=0;}q.dirty=false;
  gl.disable(gl.DEPTH_TEST);gl.depthMask(false);gl.disable(gl.CULL_FACE);gl.disable(gl.BLEND);G.use(pW);G.uni(pW,'uVP',U.uVP);G.uni(pW,'uAt',[q.ox-RO[0],MLS.h0+q.lv-RO[1],q.oz-RO[2]]);drawMesh(q.mesh);gl.bindVertexArray(null);gl.depthMask(true);gl.enable(gl.DEPTH_TEST);if(tr)TRAIL.paint(U,w,h,S.glow);mip();}
const it={
  /* (the numbers come first: the small surroundings the truck mirrors are drawn before the picture's own ground) */
  prepare(){if(!S.on||!S.ready||showActive()||!GAME.car)return;if(levelMade!==GFX.level)programs();numbers();},
  before(R,s){if(!S.on||!S.ready||showActive()||!GAME.car)return;const U=R.U;
    for(let i=0;i<RW;i++){const w=W0[i];waves[i*4]=w[0];waves[i*4+1]=w[1];waves[i*4+2]=w[2];waves[i*4+3]=(w[3]-w[4]*APP.t)%6.2831853;}G.use(pR);G.uni(pR,'uW',waves);full(pR,ripF);gl.bindTexture(gl.TEXTURE_2D,ripT.t);gl.generateMipmap(gl.TEXTURE_2D);
    mirror(R,U);wake(R,U);uMi[0]=S.mir;uMi[1]=S.lev||0;gl.enable(gl.DEPTH_TEST);},
  opaque(R,U,texs){if(!S.on||!S.ready||showActive()||!GAME.car||!CAM.last)return;const q=lv(),c=CAM.last,t=GAME.car,ho=uPq[2]+RO[1],o=Math.hypot(c.eye[0]-t.p[0],c.eye[1]-t.p[1],c.eye[2]-t.p[2])*.55;
    uPt[2]=o;S.squares=pick(frustum(toWorld(U.uVP)),[c.eye[0],c.eye[1]-ho,c.eye[2]],[t.p[0],t.p[2]],o,q.K,q.fin,12000,ho);S.tris=NQ*S.n/3;
    uniforms(S.P,U,texs,q.K);gl.enable(gl.CULL_FACE);gl.cullFace(gl.BACK);draw();gl.disable(gl.CULL_FACE);APP.sheetTris=S.tris;},
  probe(R,U,texs){if(!S.on||!S.ready||!GAME.car)return;const e=U.uCam,t=GAME.car,ho=uPq[2]+RO[1],o0=uPt[2];uPt[2]=1e5;pick(frustum(toWorld(U.uVP)),[e[0]+RO[0],e[1]+RO[1]-ho,e[2]+RO[2]],[t.p[0],t.p[2]],1e5,34,6,900,ho);
    uniforms(S.PP,U,texs,34);gl.disable(gl.CULL_FACE);draw();uPt[2]=o0;}};
return Object.assign(S,it,{init,programs,/* (for the tools: the shader's text changed while the game runs) */ retext(t){GL=t;programs();G.finish(S.P);G.finish(S.PP);},lv,pick,pics:()=>({noise,mat,ripT,wkT,mT})});})();
