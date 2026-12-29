/* ================= SALT PAN: THE LENS OF THE STUDIO (Ultra) =================
   The film's lens (lantern-engine, drive/parts/lens.js, sections 1 and 2) in the game. Two things:
     OPTIC.set(soft)       0 off .. 20 a very soft background, focused on the truck. Runs with every picture while the studio is open; at 0 there is nothing of it left.
     OPTIC.light           null, or light(s,i,n): called in every one of the n before the renderer looks at the light. s.env.sunDir=[x,y,z] (a new one, of length 1) turns the sun for this one:
                           its light, its shadows and its glints, not the disc in the sky. OPTIC.pair(k) has two numbers for it.
     OPTIC.shoot(n,pose)   one finished picture made of n. pose(x) is called n times, x going through the time the shutter is open (0 to 1); it puts the world where it was
                           then and calls render once. Only the last of them comes to the screen, with all the light in it.
                           shoot(n,pose,at,only): at: the moment (seconds) all its dice are thrown with, the same for the same picture whatever was drawn before it; only: just these of the n, and nothing comes to the screen
   How soft: in dots of a picture 1920 wide. As with a real lens the background is softer when the truck is near and the lens is long.
   Everything in the picture is sorted three ways first, what is sharp, what is behind and what is in front, and only then smeared, each for itself: so nothing of the sharp
   truck runs out into the soft background, or the other way round. What the water mirrors is as far away as the way there and back (sheet.glsl says how far that is). */
const OPTIC=(()=>{
const S={wide:.8,light:null,soft:0,f:0,far:0,near:0,sub:null},T={},P={};
const DOT=new Float32Array(4);let whole=false,on=false,cur=null,made=false,kept=null,jit=null,size='',light=null;
/* ---------- the painting programs ---------- */
const VS='out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.-1.,1.,1.);}';
const LUM='float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}\n#define sat(x) clamp(x,0.,1.)\n';
/* (one broken number in one of the several pictures would stay in the sum for good, and the glow would carry it all over the picture. Told by its bits: a card may take it that there are none) */
const SOUND='vec3 sound(vec3 c){return any(greaterThan(floatBitsToUint(c)&uvec3(0x7fffffffu),uvec3(0x7f800000u)))?vec3(0.):c;}\n';
const SAME=SOUND+'in vec2 vT;out vec4 o;uniform sampler2D uCur;void main(){o=vec4(sound(texture(uCur,vT).rgb),1.);}';
/* Light is added up twice. As light, for the glow and the eye. And for the picture itself: up to a third of white as light too (M), and what is brighter than that as it will look (L; a white that is ten times too bright is only white), or one dot in ten of a
   dazzling edge would be as white as ten in ten, and every bright edge a staircase. (It was twice white once. Before a morning sky a dot that saw it in 4 of 16 looked as bright as the sky, and every outline of the truck was half as wide as it should be, in steps.)
   But a lamp that runs through the picture leaves its light on the film, not its looks: what moves is added as light up to 12 times white.
   (So a light that comes from a little elsewhere in each of the several pictures adds up to exactly the soft light it stands for) */
const LOOK2='uniform sampler2D uExpo;float gain(){return .6*max(texture(uExpo,vec2(.5)).r,1e-5);}vec3 toLook(vec3 c,float g){c*=g;return c/(1.+max(max(c.r,c.g),c.b));}vec3 toLight(vec3 c,float g){return c/(g*max(1.-max(max(c.r,c.g),c.b),5e-4));}\nvec3 cap(vec3 c,float g,float to){return c*min(1.,to/(g*max(max(max(c.r,c.g),c.b),1e-9)));}\n/* s: how much of it stands still */vec3 much(vec3 c,float g,float s){return cap(c,g,12.)*(1.-s)+cap(c,g,.3)*s;}vec3 rest(vec3 c,float g,float s){return toLook((c-cap(c,g,.3))*s,g);}\n';
const ADD=SOUND+LOOK2+'in vec2 vT;layout(location=0) out vec4 oS;layout(location=1) out vec4 oL;layout(location=2) out vec4 oM;uniform sampler2D uSrc;uniform float uW;void main(){vec4 q=texture(uSrc,vT);vec3 c=min(sound(q.rgb),vec3(3e4));float g=gain();oS=vec4(c,1.)*uW;oL=vec4(rest(c,g,1.-q.a),1.)*uW;oM=vec4(much(c,g,1.-q.a),1.)*uW;}';
const SUM=LOOK2+'in vec2 vT;layout(location=0) out vec4 o;layout(location=1) out vec4 oV;uniform sampler2D uS,uL,uM;void main(){o=vec4(texture(uS,vT).rgb,1.);oV=vec4(toLight(texture(uL,vT).rgb,gain())+texture(uM,vT).rgb,1.);}';
/* how wide a circle a dot is smeared into (its width in dots, + behind the sharp plane, - in front of it), and by that into which of the three heaps its light goes */
const SORT=SOUND+LUM+LOOK2+`in vec2 vT;layout(location=0) out vec4 oS;layout(location=1) out vec4 oF;layout(location=2) out vec4 oN;layout(location=3) out vec4 oC;layout(location=4) out vec4 oL;layout(location=5) out vec4 oM;
uniform sampler2D uSrc,uBits,uNrm,uCol;uniform highp sampler2D uDepth;uniform float uNear,uFar,uW,uEdge;uniform vec4 uLens;uniform float uDeep;uniform vec3 uFw,uRt,uUp,uA,uD;uniform float uLen;
/* (a little depth behind the nearest part of the truck stays sharp) */
float coc(float iz){float q=1.-uDeep*iz;if(q>0.)return q*uLens.y;q=1.-uLens.x*iz;return q<0.?max(q*uLens.z,-uLens.w):0.;}
float back=1.;/* how much of it counts as behind. (Water near the lens that mirrors what is far goes from the one to the other little by little: a line between them would be a tear in the picture) */
float at(ivec2 p,ivec2 s){p=clamp(p,ivec2(0),s-1);float d=texelFetch(uDepth,p,0).r,a=coc(d>=1.?0.:(uFar+uNear-(d*2.-1.)*(uFar-uNear))/(2.*uNear*uFar));
  /* the water: how much of a mirror it is here, and how far away what it shows is */
  float w=-texelFetch(uNrm,p,0).w;if(w>0.){float b=coc(1./max(texelFetch(uCol,p,0).a,.1)),k=smoothstep(.03,.40,w),m=mix(abs(a),abs(b),k);back=a<0.?b<0.?0.:smoothstep(.10,.60,k):1.;return back<.5?-m:m;}back=a<0.?0.:1.;return a;}
float put(vec3 c,float w,float a){float t=smoothstep(.45,1.9,abs(a)*.5);vec4 q=vec4(c,w);oS+=q*(1.-t);if(a>=0.){oF+=q*t;oC.x+=w*t*a;}else{oN+=q*t;oC.y-=w*t*a;}return 1.-t;}
void main(){ivec2 s=textureSize(uDepth,0),p=ivec2(vT*vec2(s));float a=at(p,s),bk=back;
  /* (a single picture has its edges smoothed already: the dots along an edge hold some of both sides and stay with the sharp one) */
  if(uEdge>.5&&a>0.)for(int i=0;i<4;i++){float b=at(p+ivec2((i&1)*2-1,(i>>1)*2-1),s);if(b>=0.)a=min(a,b);}
  oS=oF=oN=oC=oL=oM=vec4(0.);vec4 b=texture(uBits,vT);b=vec4(min(sound(b.rgb),vec3(3e4)),sound(b.aaa).r);vec4 c4=texture(uSrc,vT);vec3 c=min(sound(c4.rgb),vec3(3e4))*(1.-b.a);float k1=put(c*bk,(1.-b.a)*bk,abs(a)),k2=0.,g=gain();put(c*(1.-bk),(1.-b.a)*(1.-bk),-abs(a));
  /* the spray has no depth of its own. It hangs along the way the truck has come: as far away as the place on that way that this dot looks closest past */
  if(b.a+lum(b.rgb)>0.){vec2 q=vT*2.-1.;vec3 d=normalize(uFw+uRt*q.x+uUp*q.y);float k=dot(d,uD),e=dot(uD,-uA),f=dot(d,-uA),x=clamp((e-k*f)/max(1.-k*k,1e-3),0.,uLen);k2=put(b.rgb,b.a,coc(1./max(dot(uA+uD*x,uFw),.6)));}
  /* how the sharp part will look, sparks and spray always as what moves */
  {float w=(1.-b.a)*k1+b.a*k2;w=w>.05?w:1.;vec3 q=c/max(1.-b.a,1e-3);float a1=(1.-b.a)*k1;oL=vec4(rest(q,g,(1.-c4.a)*a1/w)*w,1.);oM=vec4(much(q,g,1.-c4.a)*a1+cap(b.rgb,g,12.)*k2,1.);vec3 l=toLook(c+b.rgb,g);oC.z=max(max(l.r,l.g),l.b);}
  oS*=uW;oF*=uW;oN*=uW;oC*=uW;oL*=uW;oM*=uW;}`;
/* all the light of the picture in half its size, the spray with it: its smaller copies say how bright it is round a place */
const ALL='in vec2 vT;out vec4 o;uniform sampler2D uS,uF,uN;void main(){ivec2 s=textureSize(uS,0),b=ivec2(gl_FragCoord.xy)*2;vec3 c=vec3(0.);for(int i=0;i<4;i++){ivec2 p=min(b+ivec2(i&1,i>>1),s-1);c+=texelFetch(uS,p,0).rgb+texelFetch(uF,p,0).rgb+texelFetch(uN,p,0).rgb;}o=vec4(min(c*.25,vec3(200.)),1.);}';
/* half the size. What is far brighter than all round it (stars, lamps) is taken out, to be drawn as discs. oZ: all that is not in front */
const HALF=LUM+`in vec2 vT;layout(location=0) out vec4 oF;layout(location=1) out vec4 oN;layout(location=2) out vec4 oC;layout(location=3) out vec4 oE;layout(location=4) out vec4 oZ;
uniform sampler2D uS,uF,uN,uC,uAll,uExpo;uniform float uHi,uCount;vec3 E=vec3(0.);float ce=0.,we=0.,lim=0.,low=0.;
/* (thin spray is as bright as what one sees of it: all: the whole dot. Or a cloud of it would be drawn as a hundred discs) */
void pick(inout vec4 q,float r,float k,float all){vec3 h=q.rgb/q.a;float l=min(max(max(h.r,h.g),h.b),all);if(l<=lim)return;float d=mix(min(1.,low/l),1.,k);q.rgb*=d;l*=d;if(abs(r)<=1.||l<=lim)return;vec3 e=q.rgb*(1.-lim/l);float w=lum(e)+1e-9;E+=e;ce+=r*w;we+=w;q.rgb-=e;}
void main(){vec3 m=textureLod(uAll,vT,4.).rgb;float g=max(texture(uExpo,vec2(.5)).r,1e-5),h=max(max(m.r,m.g),m.b),around=h*.6*g/(1.+h*.6*g);lim=max(uHi/g,5.*lum(m));low=2.*h;vec4 F=vec4(0.),N=vec4(0.),Z=vec4(0.);vec2 C=vec2(0.);ivec2 s=textureSize(uS,0),b=ivec2(gl_FragCoord.xy)*2;
  for(int i=0;i<4;i++){ivec2 p=min(b+ivec2(i&1,i>>1),s-1);vec4 f=texelFetch(uF,p,0),n=texelFetch(uN,p,0),t=texelFetch(uS,p,0);vec3 c=texelFetch(uC,p,0).rgb;C+=c.rg;
    /* (a splinter of a lamp that only one or two of the several pictures happened to hit is no point of light: it would be a disc in one picture of a film and gone in the next. It gets the light of what is round it.
       How it is known: seen in all of them a dot looks on the average as its average light would look, seen in one or two of them far darker) */
    vec3 u=t.rgb+f.rgb+n.rgb;float all=max(max(u.r,u.g),u.b),e=all*.6*g,full=e/(1.+e)-around,k=1.;if(uCount>3.&&full>0.)k=max(smoothstep(1.+.08*min(uCount,24.),1.6+.16*min(uCount,24.),(c.z-around)*uCount),smoothstep(.45,.75,(c.z-around+.02)/(full+.02)));
    if(f.a>1e-3)pick(f,c.x/f.a*.25,k,all);if(n.a>1e-3)pick(n,-c.y/n.a*.25,k,all);
    F+=f;N+=n;Z+=t+f;}
  oF=F*.25;oN=N*.25;oZ=Z*.25;oC=vec4(F.a>4e-3?C.x/F.a*.25:0.,N.a>4e-3?C.y/N.a*.25:0.,0.,1.);oE=vec4(E*.25,we>0.?ce/we:0.);}`;
/* the widest circle in front, for a neighbourhood: how far to look for something that spreads over us */
const TILE='in vec2 vT;out vec4 o;uniform sampler2D uC;uniform vec2 uPx;void main(){float m=0.;for(int j=0;j<4;j++)for(int i=0;i<4;i++)m=max(m,texture(uC,vT+uPx*(vec2(i,j)*2.-3.)).g);o=vec4(m);}';
const WIDE='in vec2 vT;out vec4 o;uniform sampler2D uC;uniform vec2 uPx;uniform float uR;void main(){float m=0.;int n=int(uR);for(int j=-n;j<=n;j++)for(int i=-n;i<=n;i++){float q=texture(uC,vT+uPx*vec2(i,j)).r,d=length(vec2(max(abs(i)-1,0),max(abs(j)-1,0)))*8.;if(q>d)m=max(m,q);}o=vec4(m);}';
const RINGS=[[8,.36],[14,.68],[20,.95]],PT=[];RINGS.forEach(([n,r],k)=>{for(let i=0;i<n;i++){const a=(i+.5*(k&1))/n*Math.PI*2;PT.push(`vec2(${(Math.cos(a)*r).toFixed(4)},${(Math.sin(a)*r).toFixed(4)})`);}});
const RING=`const vec2 PT[${PT.length}]=vec2[](${PT.join(',')});\n`;
/* what lies behind: everything whose own circle reaches us */
const BACK=LUM+RING+`in vec2 vT;out vec4 o;uniform sampler2D uF,uC;uniform vec2 uPx;
void main(){float R=max(texture(uC,vT).r,0.),R1=max(R,3.),lod=max(0.,log2(R1*.27));vec4 a=textureLod(uF,vT,0.)*.6;
  for(int i=0;i<${PT.length};i++){vec2 q=PT[i]*R1;float r=length(q);vec2 uv=vT+q*uPx;float c=texture(uC,uv).r,w=sat(c-r+1.2)*(1.+.25*step(.9,r/R1));if(w>0.)a+=textureLod(uF,uv,lod)*w;}
  o=a.a>1e-3?vec4(a.rgb/a.a,1.):vec4(0.);}`;
const FRONT=LUM+RING+`in vec2 vT;out vec4 o;uniform sampler2D uF,uC,uT;uniform vec2 uPx;
/* (from where SORT begins to put things in front, and none of their light lost: or thin spray has a dark seam where it leaves the sharp place) */
void main(){float R=texture(uT,vT).r,R1=max(R,1.);if(R<.2){o=vec4(0.);return;}vec4 a=textureLod(uF,vT,0.);float w0=max(R1*R1/pow(max(texture(uC,vT).g,1.),2.),1.);a*=min(w0,4.);float n=1.,lod=max(0.,log2(R*.27));
  for(int i=0;i<${PT.length};i++){vec2 q=PT[i]*R;float r=length(q);vec2 uv=vT+q*uPx;float c=texture(uC,uv).g,w=sat(c-r+1.);n+=1.;if(w>0.)a+=textureLod(uF,uv,lod)*w*min(R1*R1/max(c*c,1.),6.);}
  float al=sat(a.a/n*1.15);o=a.a>1e-3?vec4(a.rgb/a.a*al,al):vec4(0.);}`;
/* the bright points: gathered by squares of 4 x 4 small dots, with where in the square their light is, so that they glide; then each drawn as a disc with a brighter rim,
   a little cut off towards the edges of the picture as the tube of a lens does */
const SPOT=LUM+`layout(location=0) out vec4 oE;layout(location=1) out vec4 oP;uniform sampler2D uE;
void main(){ivec2 b=ivec2(gl_FragCoord.xy)*4;vec3 s=vec3(0.);vec2 p=vec2(0.);float w=0.,c=0.;for(int j=0;j<4;j++)for(int i=0;i<4;i++){vec4 e=texelFetch(uE,b+ivec2(i,j),0);float l=lum(e.rgb);s+=e.rgb;p+=(vec2(b)+vec2(i,j)+.5)*l;c+=e.a*l;w+=l;}oE=vec4(s,w>0.?c/w:0.);oP=vec4(w>0.?p/w:vec2(0.),0.,1.);}`;
const DISCV=`uniform highp sampler2D uSE,uSP;uniform vec2 uPx;uniform float uSide;out vec2 vQ;flat out vec4 vE;flat out vec3 vS;
void main(){ivec2 z=textureSize(uSE,0),t=ivec2(gl_InstanceID%z.x,gl_InstanceID/z.x);vec4 e=texelFetch(uSE,t,0);vec2 q=vec2(gl_VertexID==1||gl_VertexID==2||gl_VertexID==4?1.:-1.,gl_VertexID==2||gl_VertexID==4||gl_VertexID==5?1.:-1.);
  float R=max(abs(e.a),1.5);bool on=dot(e.rgb,vec3(1.))>0.&&e.a*uSide>0.;if(!on){gl_Position=vec4(2.,2.,2.,1.);vQ=vec2(0.);vE=vec4(0.);vS=vec3(1.,0.,0.);return;}
  vec2 p=texelFetch(uSP,t,0).xy;vQ=q*(R+1.);vS=vec3(R,(p*uPx-.5)*2.);vE=vec4(e.rgb/(3.14159*R*R),e.a);gl_Position=vec4((p+vQ)*uPx*2.-1.,0.,1.);}`;
const DISC=LUM+`in vec2 vQ;flat in vec4 vE;flat in vec3 vS;out vec4 o;uniform sampler2D uC;uniform vec2 uPx;
void main(){float r=length(vQ),R=vS.x,m=sat(R-r+.5)*sat((R*1.02-length(vQ+vS.yz*.35*R))*.6+.5);if(m<=0.)discard;
  if(vE.a>0.)m*=smoothstep(.12,.55,texture(uC,gl_FragCoord.xy*uPx).r/R);m*=(1.+.55*smoothstep(.62,.97,r/max(R,1.)))/1.23;o=vec4(vE.rgb*m,0.);}`;
/* the three together again: the sharp over what is behind, what is in front over both. Where something in front has thinned out, what is round it stands in for what it hides */
const LAY=LUM+LOOK2+`in vec2 vT;layout(location=0) out vec4 o;layout(location=1) out vec4 oV;uniform sampler2D uS,uF,uN,uB,uA,uZ,uC,uL,uM;uniform float uTwo;
void main(){vec4 s=texture(uS,vT),b=texture(uB,vT),f=texture(uA,vT);float wf=texture(uF,vT).a,wn=texture(uN,vT).a;vec3 h=b.rgb/max(b.a,1e-3),c=s.rgb+h*wf,v=vec3(0.);float g=gain();if(uTwo>.5){float w=s.a>.05?s.a:1.;v=toLook(toLight(texture(uL,vT).rgb/w,g)+texture(uM,vT).rgb/w,g)*w+toLook(h,g)*wf;}
  if(wn>.002){float l=log2(max(texture(uC,vT).g*2.,1.));vec4 a=textureLod(uZ,vT,l),e=textureLod(uZ,vT,l+2.5);a+=e*(1.-min(a.a,1.));e=textureLod(uZ,vT,l+5.);a+=e*(1.-min(a.a,1.));a.rgb/=max(a.a,1e-3);wn*=sat(a.a*50.);c+=a.rgb*wn;v+=toLook(a.rgb,g)*wn;}
  o=vec4(max(c*(1.-f.a)+f.rgb,0.),1.);oV=vec4(max(toLight(v,g)*(1.-f.a)+f.rgb,0.),1.);}`;
/* the short way between one of the several pictures and the next. The game's own blur keeps a moving thing inside its outline, so a lamp going past would be a row of lamps: here it also
   runs over what it passes in front of. First the fastest thing in every square and its neighbours, then every dot looks along its own way, and along that one for something nearer that
   came past. Something that stands still in the picture (the truck, when the camera rides along) never smears into the land behind it */
const FAST='in vec2 vT;out vec4 o;uniform sampler2D uVel;uniform vec2 uRes;uniform float uK,uN;void main(){vec2 b=(gl_FragCoord.xy-.5)*uN,v=vec2(0.);float m=-1.;for(int j=0;j<6;j++)for(int i=0;i<6;i++){vec2 q=texture(uVel,(b+(vec2(i,j)+.5)*uN/6.)/uRes).xy*uK,d=q*uRes;float l=dot(d,d);if(l>m){m=l;v=q;}}o=vec4(v,0.,1.);}';
const FAST2='in vec2 vT;out vec4 o;uniform sampler2D uV;uniform vec2 uRes;void main(){ivec2 p=ivec2(gl_FragCoord.xy),s=textureSize(uV,0)-1;vec2 v=vec2(0.);float m=-1.;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){vec2 q=texelFetch(uV,clamp(p+ivec2(i,j),ivec2(0),s),0).xy,d=q*uRes;float l=dot(d,d);if(l>m){m=l;v=q;}}o=vec4(v,0.,1.);}';
const BETWEEN=`in vec2 vT;out vec4 o;uniform sampler2D uSrc,uVel,uV;uniform highp sampler2D uDepth;uniform vec2 uRes;uniform float uNear,uFar,uK,uN,uAll,uTurn;
float linz(vec2 q){float d=texture(uDepth,q).r;return 2.*uNear*uFar/(uFar+uNear-(d*2.-1.)*(uFar-uNear));}
vec2 lim(vec2 v){float l=length(v*uRes),m=uRes.x*.035;return l>m?v*m/l:v;}
void main(){vec3 c=texture(uSrc,vT).rgb;vec2 V=lim(texelFetch(uV,ivec2(gl_FragCoord.xy/uN),0).xy),v=lim(texture(uVel,vT).xy*uK);
  /* (how far it moves while the shutter is open, in dots: goes along with the light) */
  float L=length(V*uRes),l=length(v*uRes),m=smoothstep(1.,4.,l*uAll),M=smoothstep(1.,4.,L*uAll);if(L<.5){o=vec4(c,m);return;}
  float z=linz(vT);int N=int(clamp(ceil(L*1.3),3.,18.));float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+uTurn)-.5;vec4 s=vec4(0.);
  for(int i=0;i<18;i++){if(i>=N)break;float t=(float(i)+.5+j)/float(N)-.5;
    vec2 q=vT+v*t;vec3 a=texture(uSrc,q).rgb;if(l>.5&&linz(q)<z-.25)a=mix(a,c,clamp(length((lim(texture(uVel,q).xy*uK)-v)*uRes)/(l*.5),0.,1.));
    q=vT+V*t;float n=clamp((z-linz(q))*8.,0.,1.);if(n>0.){n*=clamp(1.6-length((lim(texture(uVel,q).xy*uK)-V)*uRes)/(L*.5),0.,1.);a=mix(a,texture(uSrc,q).rgb,n);}s+=vec4(a,mix(m,M,n));}
  o=s/float(N);}`;
/* (made when the studio opens; the driver works on them in the background, so the slider finds them ready) */
function programs(){if(made)return;made=true;whole=!!gl.getExtension('EXT_float_blend');const G=R.G,p=(k,f,v)=>{const q=G.program('optic '+k,v||VS,f);q.own=true;P[k]=q;};p('same',SAME);p('add',ADD);p('sum',SUM);p('sort',SORT);p('all',ALL);p('half',HALF);p('tile',TILE);p('wide',WIDE);p('back',BACK);p('front',FRONT);p('spot',SPOT);p('disc',DISC,DISCV);p('lay',LAY);p('fast',FAST);p('fast2',FAST2);p('between',BETWEEN);
  /* the game's last pass once more, without the sharpening that a picture drawn small and rebuilt needs: here every edge is whole already, and it would make stairs of them again */
  const F=R.P.final,t=F.srcF.replace('(4.*c-a-b-d-e)*.36','(4.*c-a-b-d-e)*0.');P.final=F;if(t!==F.srcF){P.final=G.program('optic final',F.srcV,t,F.defs);P.final.own=F.own;}}
/* ---------- the canvases: made when first needed, given back when the size changes or the lens is off ---------- */
/* (what is added up out of many pictures is added in whole floats: in half ones 256 of them lose a twelfth of the light) */
const heap=(...k)=>{for(const q of k)need(q,R.W,R.H,deep()?'rgba32f':'rgba16f',{filter:'nearest'});},deep=()=>whole&&S.sub&&S.sub.n>1;
const need=(k,w,h,f,o)=>T[k]||(T[k]=R.G.texture(w,h,f||'rgba16f',o)),fb=(k,...t)=>T[k]||(T[k]=R.G.target(t.map(n=>T[n])));
function free(){for(const k in T){if(T[k].fb)R.G.delTarget(T[k]);else R.G.del(T[k]);delete T[k];}size='';light=null;}
function fit(){const z=R.W+'x'+R.H+(deep()?' whole':'');if(size!==z||light!==R.mbT){free();size=z;light=R.mbT;}}
const run=(p,to,u,t)=>{const G=R.G;G.use(p);G.bind(to);if(u)G.set(p,u);if(t)G.tex(p,t);G.fullscreen();};
const wipe=to=>{R.G.bind(to);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);};
/* (the game's own blur has only copied the light: sub.shutter is 0) */
function between(r,s){const W=r.W,H=r.H,uK=cur.cut?0:s.open,/* (after a cut the truck has not come from anywhere) */uRes=[W,H],uN=8*Math.max(1,Math.round(Math.max(W,H)/1920)),w=Math.ceil(W/uN),h=Math.ceil(H/uN),uVel=r.po.mbTex.uVel;fit();gl.disable(gl.BLEND);gl.disable(gl.DEPTH_TEST);gl.depthMask(false);gl.disable(gl.CULL_FACE);need('v1',w,h,'rg16f',{filter:'nearest'});need('v2',w,h,'rg16f',{filter:'nearest'});
  run(P.fast,fb('fv1','v1'),{uRes,uN,uK},{uVel});run(P.fast2,fb('fv2','v2'),{uRes},{uV:T.v1});run(P.between,r.mbFB,{uRes,uN,uK,uNear:r.near,uFar:r.far,uTurn:s.turn,uAll:s.n},{uSrc:r.po.mbTex.uSrc,uVel,uDepth:r.dT,uV:T.v2});gl.enable(gl.BLEND);}
/* ---------- where the sharpness lies: on the part of the truck's body nearest to the lens ---------- */
function focus(){const t=GAME.car,M=t.M,D=carD(t),B=R.camBasis,c=R.U.uCam,f=B.f,e=[0,1,2].map(i=>c[i]+RO[i]-t.p[i]),v=[0,1,2].map(k=>e[0]*M[k]+e[1]*M[3+k]+e[2]*M[6+k]);
  /* (a box with round corners: the nearest point glides round it and never jumps) */
  const r=.4,a=D.L/2-r-.1,lo=[-a-t.cg[0],.95-t.cg[1],-.5],hi=[a-t.cg[0],(D.Hr||1.8)-.25-t.cg[1],.5],q=v.map((x,i)=>clamp(x,lo[i],hi[i])),d=q.map((x,i)=>v[i]-x),l=Math.hypot(...d)||1;for(let i=0;i<3;i++)q[i]+=d[i]/l*Math.min(r,l);
  let z=0;for(let i=0;i<3;i++)z+=(M[i*3]*q[0]+M[i*3+1]*q[1]+M[i*3+2]*q[2]-e[i])*f[i];z=.5*(z+1.3+Math.sqrt((z-1.3)*(z-1.3)+.3));
  /* the background: as dots of this picture. mm is the lens as on a camera; 34 mm at 7 m is the middle */
  const mm=18/Math.tan(R.fov/2)/Math.max(1,R.W/R.H),k=Math.max(R.W,R.H)/1920,far=S.soft*(1+S.soft*.05)*clamp(Math.pow(mm*mm/z/165,.6),.45,1.6)*k;S.f=z;S.far=far;S.near=far*.5;return [z,far,far*.5,44*k];}
/* the way the truck has come: from a little ahead of it, back as far as its spray may hang */
function wake(){const t=GAME.car,s=Math.hypot(t.v[0],t.v[2]),d=s>1.5?[t.v[0]/s,0,t.v[2]/s]:[t.M[0],t.M[3],t.M[6]],c=R.U.uCam;return {uA:[0,1,2].map(i=>t.p[i]-RO[i]-c[i]+d[i]*1.7-(i===1?.2:0)),uD:d.map(v=>-v),uLen:4+Math.min(18,s*.9)};}
/* ---------- the lens itself, between the finished light and the glow round bright things ---------- */
function lens(U){const G=R.G,s=S.sub,n=s?s.n:1,soft=S.soft>0,W=R.W,H=R.H;if(n===1&&!soft)return;fit();gl.disable(gl.DEPTH_TEST);gl.depthMask(false);gl.disable(gl.CULL_FACE);
  heap('S');if(soft)heap('F','N','C');if(n>1){heap('L','M');need('V',W,H);}const E={uExpo:R.expo[R.expoI]},to=!soft?fb('f1','S','L','M'):n>1?fb('fS5','S','F','N','C','L','M'):fb('fS','S','F','N','C');if(!s||!s.i)wipe(to);
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);
  if(soft){const B=R.camBasis,h=Math.tan(R.fov/2),w=h*W/H;run(P.sort,to,Object.assign({uNear:R.near,uFar:R.far,uW:1/n,uEdge:n===1?1:0,uLens:focus(),uDeep:S.f+Math.min(1.4,S.f*.16),uFw:B.f,uRt:B.r.map(v=>v*w),uUp:B.up.map(v=>v*h)},wake()),{uSrc:R.mbT,uBits:T.bits,uNrm:R.nT,uCol:R.cT,uDepth:R.dT,...E});}
  else run(P.add,to,{uW:1/n},{uSrc:R.mbT,...E});
  gl.disable(gl.BLEND);/* (waits until this one is painted, or hundreds would queue up) */if(s&&s.more){if(!(LIGHT.wait&&LIGHT.film))gl.readPixels(0,0,1,1,gl.RGBA,gl.FLOAT,DOT);return;}
  /* (the last pass of all reads the one, the glow and the eye the other) */const out=n>1?T.fL||(T.fL=G.target([R.mbT,T.V])):R.mbFB;if(n>1)R.po.finTex.uSrc=T.V;if(!soft){run(P.sum,out,null,{uS:T.S,uL:T.L,uM:T.M,...E});return;}
  const w=Math.max(8,W>>1),h=Math.max(8,H>>1),px=[1/w,1/h],mip={mips:true};need('hF',w,h,0,mip);need('hN',w,h,0,mip);need('hZ',w,h,0,mip);need('hC',w,h,'rg16f');need('hE',w,h,0,{filter:'nearest'});
  need('hM',w,h,0,mip);run(P.all,fb('fM','hM'),null,{uS:T.S,uF:T.F,uN:T.N});gl.bindTexture(gl.TEXTURE_2D,T.hM.t);gl.generateMipmap(gl.TEXTURE_2D);
  run(P.half,fb('fh','hF','hN','hC','hE','hZ'),{uHi:1.6,uCount:n},{uS:T.S,uF:T.F,uN:T.N,uC:T.C,uAll:T.hM,uExpo:R.expo[R.expoI]});for(const k of ['hF','hN','hZ']){gl.bindTexture(gl.TEXTURE_2D,T[k].t);gl.generateMipmap(gl.TEXTURE_2D);}
  need('B',w,h);need('A',w,h);run(P.back,fb('fB','B'),{uPx:px},{uF:T.hF,uC:T.hC});
  const tw=Math.max(1,w>>3),th=Math.max(1,h>>3);need('t1',tw,th,'r16f');need('t2',tw,th,'r16f');run(P.tile,fb('ft1','t1'),{uPx:px},{uC:T.hC});run(P.wide,fb('ft2','t2'),{uPx:[1/tw,1/th],uR:Math.min(6,Math.ceil(44*Math.max(W,H)/1920/32)+1)},{uC:T.t1});run(P.front,fb('fA','A'),{uPx:px},{uF:T.hN,uC:T.hC,uT:T.t2});
  const sw=w>>2,sh=h>>2;need('sE',sw,sh,0,{filter:'nearest'});need('sP',sw,sh,'rgba32f',{filter:'nearest'});run(P.spot,fb('fs','sE','sP'),null,{uE:T.hE});
  gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);G.use(P.disc);G.tex(P.disc,{uSE:T.sE,uSP:T.sP,uC:T.hC});for(const [k,d] of [['fB',1],['fA',-1]]){G.bind(T[k]);G.set(P.disc,{uPx:px,uSide:d});gl.bindVertexArray(G.empty);gl.drawArraysInstanced(gl.TRIANGLES,0,6,sw*sh);}gl.disable(gl.BLEND);
  run(P.lay,out,{uTwo:n>1?1:0},{uS:T.S,uF:T.F,uN:T.N,uB:T.B,uA:T.A,uZ:T.hZ,uC:T.hC,uL:T.L||T.S,uM:T.M||T.S,...E});}
/* ---------- the three places in the renderer's round where it stands: before all that glows and flies, before the spray, and after everything ---------- */
const FIRST={prepare(r,s){cur=s;if(S.sub)r.U.uFrame=S.sub.grain;if(!HCphoto.open&&!S.sub){S.soft=0;hook(false);free();}},
  particles(r,U){if(!on)return;if(S.sub&&S.sub.n>1)between(r,S.sub);/* the spray goes by the moved lens too */if(S.sub){jit=U.uVPnj;U.uVPnj=U.uVP;}}};
/* (the spray goes onto a sheet of glass of its own: it is not as far away as what is behind it) */
const PLATE={particles(r){if(!on||!(S.soft>0))return;fit();kept=r.mbFB;need('bits',r.W,r.H);r.mbFB=fb('fb','bits');wipe(r.mbFB);gl.enable(gl.BLEND);}};
const LAST={particles(r,U){if(!on)return;if(kept){r.mbFB=kept;kept=null;}if(jit){U.uVPnj=jit;jit=null;}lens(U);const s=S.sub;
    /* the eye moves on once for the whole picture */
    if(s){s.dt+=cur.dt>2e-4?cur.dt:0;/* (a tiny number means: no time has gone by. Many of them must not add up) */s.cut=s.cut||cur.cut;if(!s.more){cur.dt=Math.max(s.dt,1e-6);cur.cut=s.cut;}}}};
function hook(yes){if(on===yes)return;on=yes;R.extra=R.extra.filter(h=>h!==FIRST&&h!==PLATE&&h!==LAST);if(yes){R.extra.splice(Math.max(0,R.extra.indexOf(FXP)),0,PLATE);R.extra.unshift(FIRST);R.extra.push(LAST);}}
function set(soft){if(!R)return;programs();S.soft=Math.max(0,Math.min(20,+soft||0));hook(S.soft>0);if(!on)free();}
/* ---------- a picture out of several ----------
   Each looks through its own corner of a dot: the corners fill the dot evenly in any order and number, a little over its edges as a lens draws. The game's own smoothing over
   time is off meanwhile, and the blur of what moves only fills the time from one to the next (between) */
const tent=u=>S.wide*(u<.5?Math.sqrt(2*u)-1:1-Math.sqrt(2-2*u));
const corners=n=>{const L=[];for(let i=0;i<n;i++)L.push([tent((.5+(i+1)*.7548776662466927)%1),tent((.5+(i+1)*.5698402909980532)%1)]);for(const k of [0,1]){const m=L.reduce((a,p)=>a+p[k],0)/n;for(const p of L)p[k]-=m;}return L;};
/* the renderer's own noise (it scatters the glass, the fog and the soft shadows over the dots) is turned on by the same step every time, all the way round in n steps, in every dot: so n
   pictures leave nothing of it, however many they are. off: another start for every picture of a film */
const turns=(n,off)=>{let m=Math.max(1,Math.round(n*.618));const gcd=(a,b)=>b?gcd(b,a%b):a;while(gcd(m,n)>1)m++;return Array.from({length:n},(_,i)=>((i*m)%n+off)/n);};
/* for whatever else is to be a little different in each of the n (where on the sun's disc the light comes from, say): two numbers 0 to 1. Over the n of them they fill a square evenly,
   for every k in another order, so that no two things go together. One picture alone has the middle */
function pair(k){const s=S.sub;if(!s)return [.5,.5];const L=s.order[k]||(s.order[k]=(()=>{const a=Array.from({length:s.n},(_,i)=>i);let q=(k+1)*7919%2147483647;for(let i=s.n-1;i>0;i--){q=q*48271%2147483647;const j=q%(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;})()),j=L[s.i];return [(.5+j*.7548776662466927)%1,(.5+j*.5698402909980532)%1];}
function shoot(n,pose,at=APP.t,only=null){n=Math.max(1,Math.round(n)||1);programs();const Q=R.Q,was={on,frame:R.frameN,pe:Q.probeEvery,pp:R.probePass},C=corners(n),N=turns(n,at*37.7%1),fin=R.P.final,s={n,i:0,dt:0,cut:false,more:n>1||!!only,grain:0,copy:P.same,jit:C[0],shutter:n>1?0:.5,open:1,turn:0,order:{}};let sides=6;
  /* (all of it goes by the time of the picture and none of it by a counter: the same picture twice is the same to the last bit) */
  const f0=2*(Math.floor(at*1000+.5)%5e5)+2;R.prevVP=R.prevVP&&R.prevVP.slice();S.sub=R.sub=s;R.P.final=P.final;hook(true);
  /* the box of mirrors round the truck: all six sides with the first of the n */Q.probeEvery=1;R.probePass=function(q){for(;sides>0;sides--)was.pp.call(this,q);};R.probeFace=0;
  try{for(let i=0;i<n;i++){if(only&&!only.includes(i))continue;s.i=i;s.more=i<n-1||!!only;s.jit=C[i];s.turn=N[i];/* (the same as one whole number below 0: ign() in the shaders) */s.grain=Math.round(N[i]*1048576)%1048576*64-1073741824;/* since the last of the picture before more time has gone by than between two of this one */s.open=i?1:1/(n+1);
      /* (and all the shadows with every one) */R.frameN=f0+i;R.shadowAll=true;pose((i+.5)/n);}}
  finally{S.sub=R.sub=undefined;R.P.final=fin;R.po.finTex.uSrc=R.mbT;Q.probeEvery=was.pe;R.probePass=was.pp;R.frameN=was.frame+1;R.prevVP=R.prevVP&&R.prevVP.slice();R.resetTAA=true;hook(was.on);}}
return Object.assign(S,{set,shoot,free,pair,T});
})();
