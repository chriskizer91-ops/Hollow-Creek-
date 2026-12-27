/* =====================================================================================
   SALT PAN: THE CLOCK. One hour, 0 to 24, and everything about the light follows from it: which two of the film's skies are mixed, where the sun and the moon stand,
   the one lamp that throws shadows, the air, how far the eye opens. The numbers beside each sky (SKYINFO) are those the film was lit with, in the game's own units.
   CLOCK.set(h) goes to an hour (a promise: the skies for it are loaded first), CLOCK.next() to the next stop, CLOCK.pace minutes a day (0: it stands still)
   ===================================================================================== */
const CLOCK=(()=>{
const PI=Math.PI,RAD=PI/180,cl=(v,a=0,b=1)=>v<a?a:v>b?b:v,mix=(a,b,t)=>a+(b-a)*t,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x);},I=SKYINFO,TILT=.978;
/* the sun's height at an hour, in degrees, and the hour of a height in the morning and in the evening */
const elAt=h=>Math.asin(TILT*Math.sin(PI*(h-6)/12))/RAD,hAM=e=>6+Math.asin(cl(Math.sin(e*RAD)/TILT,-1,1))*12/PI,hPM=e=>24-hAM(e);
const dirAt=(yaw,el)=>[Math.cos(el)*Math.cos(yaw),Math.sin(el),-Math.cos(el)*Math.sin(yaw)];                    /* yaw 0 east, + toward north */
/* the day is long and its beautiful part is short, so the clock goes slowly through it: minutes for each stretch, of a day of 20 */
const DUSK=hPM(-16),DAWN=hAM(-16),PACE=[[DUSK,24+DAWN,8],[24+DAWN,24+hAM(12),3],[24+hAM(12),24+hPM(12),6],[24+hPM(12),24+DUSK,3]],up=h=>h<DUSK?h+24:h;
const minAt=h=>{h=up(h);let m=0;for(const [a,b,t] of PACE){if(h<b)return m+t*(h-a)/(b-a);m+=t;}return m;},hourAt=m=>{m=(m%20+20)%20;for(const [a,b,t] of PACE){if(m<t)return (a+(b-a)*m/t)%24;m-=t;}return DUSK;};
const N=m=>DUSK+m*(24+DAWN-DUSK)/8;
/* the skies in their order, from noon to noon: hour, name, how the picture is turned (0: its middle looks west, .5: east), the sun's height where that is the measure.
   At night the last glow is in the west, then the moon crosses the north, then the glow is in the east; they change over slowly, and no picture ever turns */
const MYAW=[42*RAD,138*RAD],MTURN=.5+(PI/2-I.moon.lampAt*-1)/(2*PI),NOON=.43;
const KEYS=[[12+NOON,'day78plain',0,78],[hPM(35),'day35plain',0,35],[hPM(12),'day12plain',0,12],[hPM(4),'day4',0,4],[hPM(1.7),'dusk',0,1.7],[hPM(-1.35),'ember',0,-1.35],[hPM(-7.6),'blue',0,-7.6],[DUSK,'stars',0,-16],
  [N(2),'stars',0],[N(2.9),'moon',MTURN],[N(4.75),'moon',MTURN],[N(5.65),'stars',.5],
  [24+DAWN,'stars',.5,-16],[24+hAM(-10),'day-10',.5,-10],[24+hAM(-7),'day-7',.5,-7],[24+hAM(-4.5),'day-4.5',.5,-4.5],[24+hAM(-2),'day-2',.5,-2],[24+hAM(.7),'day0.7',.5,.7],[24+hAM(4),'day4',.5,4],[24+hAM(12),'day12plain',.5,12],[24+hAM(35),'day35plain',.5,35],[36-NOON,'day78plain',.5,78],[36+NOON,'day78plain',0]];
const STOPS=[['night',hourAt(6),'Night'],['violet',hAM(-6),'First violet'],['sunrise',hAM(.7),'Sunrise'],['noon',12,'High noon'],['golden',hPM(6),'Golden hour'],['sunset',hPM(-1),'Sunset']];
const V=['sunCol','ambUp','ambDn','skyZen','skyHor','fogCol','fogAmb'],F=['night','key','fogDen','cloud'];
/* how far the eye opens over what the camera's own exposure does, and the colour of all that is not bright: by the sun's height, morning and evening (the films' table) */
const EVA=[[-13,1],[-5,1.5],[-.5,2.1],[3.5,2.1],[9,1.45],[24,1.45],[40,1.25]],EVP=[[-7.6,1],[-4.5,1.3],[-2,1.6],[1.7,1.6],[4.5,1.75],[9,1.75],[14,1.45],[24,1.45],[40,1.25]];
const tab=(T,x)=>{if(x<=T[0][0])return T[0][1];for(let i=1;i<T.length;i++)if(x<T[i][0])return mix(T[i-1][1],T[i][1],(x-T[i-1][0])/(T[i][0]-T[i-1][0]));return T[T.length-1][1];};
const seg=h=>{const H=h<KEYS[0][0]?h+24:h;let i=0;while(i<KEYS.length-2&&H>=KEYS[i+1][0])i++;return [i,H];};
/* everything there is to know about the light at an hour */
function calc(h){
  const [i,H]=seg(h),[ha,a,ta,ea]=KEYS[i],[hb,b,tb,eb]=KEYS[i+1],A=I[a],B=I[b],e=elAt(h),am=h<12,u=ea!==undefined&&eb!==undefined?cl((e-ea)/(eb-ea)):cl((H-ha)/(hb-ha));
  /* between two skies the light goes over as an eye counts it, by halves */
  const l=Math.exp(mix(Math.log(A.level),Math.log(B.level),u)),w=Math.abs(A.level-B.level)<1e-6?ss(0,1,u):(A.level-l)/(A.level-B.level),o={h,e,am,a,b,ta,tb,w,level:mix(A.level,B.level,w),v:{}};
  for(const k of V)o.v[k]=A[k].map((v,j)=>mix(v,B[k][j],w));for(const k of F)o.v[k]=mix(A[k]||0,B[k]||0,w);
  const ex=J=>J.expoRange||[.02,60];o.v.expoRange=[0,1].map(j=>Math.exp(mix(Math.log(ex(A)[j]),Math.log(ex(B)[j]),w)));
  /* the sun: its disc where it stands; the lamp goes with it down to 4 degrees and then becomes the broad glow over that place, which stays above the edge of the world */
  const s=PI*(h-6)/12,sun=[Math.cos(s),TILT*Math.sin(s),.208*Math.sin(s)],turn=mix(ta,tb,w),yaw=e<-14?(turn<.25?PI:0):Math.atan2(-sun[2],sun[0]);
  const pd=A.disc[0],qd=B.disc[0],fd=pd?qd?1-w:1:0,gd=qd?pd?w:1:0;o.sun=sun;o.disc=A.disc.map((v,j)=>v*fd+B.disc[j]*gd);o.discDir=sun;o.discSize=.0075;o.moon=0;
  o.lamp=e>=4?sun:dirAt(yaw,mix(A.sunEl,B.sunEl,w));o.soft=e>=4?.003:Math.exp(mix(Math.log(A.soft),Math.log(B.soft),w));o.shK=ss(3,5,e);
  /* the moon: a low road across the north. Where it is the stronger lamp the shadows are its own */
  const mw=(a==='moon'?1-w:0)+(b==='moon'?w:0);o.mw=mw;if(mw>0){const q=cl((H-N(1.95))/(N(5.7)-N(1.95))),el=(-1.2+33*Math.sin(PI*q))*RAD,my=mix(MYAW[0],MYAW[1],q),md=dirAt(my,el),k=mw*ss(-.5,9,el/RAD),mc=I.moon.sunCol.map(v=>v*k),
      rest=I.stars.sunCol.map(v=>v*(1-mw)),P=mc[0]+mc[1]+mc[2],Q=rest[0]+rest[1]+rest[2],f=Math.min(1,Math.abs(P-Q)/(P+Q+1e-9)*1.6);o.mel=el/RAD;
    o.disc=I.moon.disc.map(v=>v*ss(0,.5,mw));o.discDir=md;o.discSize=I.moon.sunSize||.0135;o.moon=1;o.moonDir=md;
    if(P>Q){o.lamp=md;o.soft=.003;o.shK=ss(1.5,7,el/RAD);o.v.sunCol=mc.map(v=>v*f);}else{o.lamp=dirAt(turn<.25?PI:0,I.stars.sunEl);o.soft=.45;o.shK=0;o.v.sunCol=rest.map(v=>v*f);}}
  /* the stars come out one by one, the great ones first, and go the same way */
  const g=cl(((am||h>22?-8:-7)-e)/8);o.stars=mix(1.5,.95,mw)*ss(0,.04,g);o.starMin=g>=1?0:Math.max(2.6*Math.pow(.0012,Math.pow(g,.85))-.0031,0)*(1-ss(.97,1,g));
  /* the glow round a high sun is not in its pictures: it is drawn where the sun stands */
  const plain=(a.endsWith('plain')?1-w:0)+(b.endsWith('plain')?w:0);o.glow=plain?plain*Math.exp(tab([[12,Math.log(1.1)],[35,Math.log(.23)],[78,Math.log(.14)]],e)):0;
  const plum=am?ss(-8,-4.5,e)*(1-ss(4,9,e)):ss(-5,-1.5,e)*(1-ss(2,4.5,e)),gold=am?0:ss(2,4.5,e)*(1-ss(9,14,e)),warm=am?ss(-2,.7,e)*(1-ss(6,12,e)):gold;
  o.shade=[1.02,.80,1.55].map((v,j)=>1+(v-1)*plum+([1.04,.90,1.18][j]-1)*gold);o.ev=tab(am?EVA:EVP,e);
  const n=ss(.45,.75,o.v.night);o.v.grade=[mix(1.097,1.06,n)*(1+.15*warm),1];o.v.bloom=mix(.078,.071,n);o.v.fogFall=mix(.025,.03,n);
  o.hl=mix(.45,.045,ss(-1,11,-e));o.land=e>8?[.050,.072,.046]:[.055,.060,.052];
  return o;}

/* ---------- the pictures: two or three of them on the chip, mixed into one "sky now" that everything reads ---------- */
const T={},W=2048,HH=512,STRIPS=8;let P=null,noise=0,land=null,one=null,tex=[],fb=[],front=0,job=null,baked=null,since=9;
const bytes=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new Blob([u],{type:'image/webp'});};
const pic=async(src,fmt='rgba8')=>{const m=await createImageBitmap(bytes(src),{colorSpaceConversion:'none',premultiplyAlpha:'none'}),G=R.G,t=G.texture(m.width,m.height,fmt),a=gl.getParameter(gl.ACTIVE_TEXTURE);gl.activeTexture(gl.TEXTURE0);const was=gl.getParameter(gl.TEXTURE_BINDING_2D);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.bindTexture(gl.TEXTURE_2D,t.t);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,fmt==='r8'?gl.RED:gl.RGBA,gl.UNSIGNED_BYTE,m);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.bindTexture(gl.TEXTURE_2D,was);gl.activeTexture(a);m.close&&m.close();return t;};
const want=n=>T[n]||(T[n]={at:0,p:(async()=>{const t=await pic(SKYPIC[n]),g=SKYPIC['gap-'+n]?await pic(SKYPIC['gap-'+n],'r8'):null;Object.assign(T[n],{t,g,ok:true});})().catch(e=>{console.error('sky '+n,e);delete T[n];})});
const has=n=>!!(T[n]&&T[n].ok),pair=h=>{const i=seg(h)[0];return [KEYS[i][1],KEYS[i+1][1]];};
/* the two of this hour and the one that comes next; the rest gives its room back */
const keep=h=>{const i=seg(h)[0],next=KEYS[i+2]||KEYS[1],L=[KEYS[i][1],KEYS[i+1][1],next[1]];for(const n of L)want(n);if(C.jump!=null)return;if(job)L.push(job.q.a,job.q.b);for(const n in T)if(T[n].ok&&!L.includes(n)){R.G.del(T[n].t);if(T[n].g)R.G.del(T[n].g);delete T[n];}};
const FS=`in vec2 vT;out vec4 o;uniform sampler2D uA;uniform sampler2D uB;uniform sampler2D uGA;uniform sampler2D uGB;uniform sampler2D uLand;uniform vec3 uAL;uniform vec3 uAH;uniform vec3 uBL;uniform vec3 uBH;uniform vec4 uK;
uniform vec3 uGC;uniform vec3 uGD;uniform vec3 uMC;uniform vec3 uMD;uniform vec3 uOwn;
float h12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 rd(sampler2D s,vec2 q,float t,vec3 lo,vec3 hi,vec3 n){return exp2(lo+clamp(texture(s,vec2(q.x-.5+t,q.y)).rgb+n,0.,1.)*(hi-lo));}
vec3 both(vec2 q,vec3 n){return mix(rd(uA,q,uK.y,uAL,uAH,n),rd(uB,q,uK.z,uBL,uBH,n),uK.x);}
void main(){vec2 p=gl_FragCoord.xy;vec3 n=(vec3(h12(p),h12(p+71.3),h12(p+139.7))-.5)/255.;vec3 c=both(vT,n);float a=mix(texture(uGA,vec2(vT.x-.5+uK.y,vT.y)).r,texture(uGB,vec2(vT.x-.5+uK.z,vT.y)).r,uK.x);
  float az=(vT.x-.5)*6.2831853,el=vT.y*vT.y*1.5707963;vec3 d=vec3(cos(el)*cos(az),sin(el),cos(el)*sin(az));
  if(uGC.r>0.){float A=degrees(acos(clamp(dot(d,uGD),-1.,1.)));c+=uGC*(.92*exp(-A/5.5)+.10*exp(-A/16.));}
  if(uMC.b>0.){float A=degrees(acos(clamp(dot(d,uMD),-1.,1.)));c+=uMC*(.055*exp(-A/1.6)+.018*exp(-A/6.)+.006*exp(-A/18.));}
  /* the far land stands still while the skies change: a volcano and low islands, half lost in the air */
  float lv=vT.y*uK.w;if(lv<.995){vec3 L=texture(uLand,vec2(vT.x,lv)).rgb;if(L.r>0.){/* (the air in front of it has the colour of the low sky, taken wide, or every cloud would leave a stripe on the mountain) */vec3 edge=vec3(0.);for(int i=-6;i<=6;i++)edge+=both(vec2(vT.x+float(i)*.0085,.075+.012*float(i&1)),vec3(0.));edge*=.80/13.;vec3 g=uOwn*L.b*L.g+edge*(1.-L.g);c=mix(c,g,L.r);a*=1.-L.r;}}
  o=vec4(c,a);}`;
/* the programs start compiling with all the others, behind the loading line */
function init(){const G=R.G,VS='out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.-1.,1.,1.);}';P=G.program('sky now',VS,FS);one=G.texture(1,1,'r8',{data:new Uint8Array([255])});
  tex=[0,1].map(()=>{const t=G.texture(W,HH,'rgba16f',{mips:true});gl.bindTexture(gl.TEXTURE_2D,t.t);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);return t;});fb=tex.map(t=>G.target([t]));
  Object.assign(R.U,{uSkyOn:0,uSkyGain:1,uSkyTurn:.5,uSunSoft:.003,uSunDisc:[0,0,0],uDiscDir:[0,1,0],uSkyFlash:[0,0,0],uStarMin:0,uMoon:0,uShK:1});
  pic(SKYPIC.land).then(t=>{land=t;gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,t.t);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);C.redo=true;}).catch(e=>console.error('land',e));keep(C.h);}
function strip(q,from,to){const G=R.G,A=I[q.a],B=I[q.b],k=1-front;G.use(P);G.bind(fb[k]);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.depthMask(false);
  G.set(P,{uAL:A.lo,uAH:A.hi,uBL:B.lo,uBH:B.hi,uK:[q.w,q.ta,q.tb,land?HH/120:99],uGC:[.82,1,1.22].map((v,j)=>v*q.glow*q.v.sunCol[j]),uGD:q.sun,uMC:q.moon?I.moon.sunCol.map(v=>v*q.mw*ss(-3,3,q.mel)):[0,0,0],uMD:q.moonDir||[0,1,0],uOwn:q.land.map((v,j)=>v*q.v.ambUp[j])});
  G.tex(P,{uA:T[q.a].t,uB:T[q.b].t,uGA:T[q.a].g||one,uGB:T[q.b].g||one,uLand:land||one});gl.enable(gl.SCISSOR_TEST);gl.scissor(from,0,to-from,HH);G.fullscreen();gl.disable(gl.SCISSOR_TEST);gl.depthMask(true);}
function hang(q){const t=tex[1-front];gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,t.t);gl.generateMipmap(gl.TEXTURE_2D);front=1-front;R.seenRanges.uSkyTex=t;R.texs=null;baked=q;R.G.bind(null,[0,0,R.canvas.width,R.canvas.height]);}

/* ---------- running ---------- */
let L0=null,lit=null,done=[];
/* the numbers into the game's own light */
const put=(q,cut)=>{const S=SKY;Object.assign(S,q.v);S.stars=q.stars;S.sunSize=q.discSize;S.draw=0;S.beam=mix(9,2.2,q.v.night);C.ev=q.ev;C.hl=q.hl;
  /* the lamp goes in small steps: a shadow that creeps along by less than a dot crawls */
  const d=q.lamp;if(cut||!L0||d[0]*L0[0]+d[1]*L0[1]+d[2]*L0[2]<Math.cos(.13*RAD)||!C.pace)L0=d;S.sun=L0;};
const C={h:STOPS[0][1],pace:20,jump:null,now:null,redo:false,STOPS,KEYS,calc,elAt,hourAt,minAt,hAM,hPM,init,T,
  /* go to an hour: its skies first, then the cut */
  set(h,quiet){h=((h%24)+24)%24;C.jump=h;for(const n of pair(h))want(n);if(!quiet)C.told=0;return new Promise(r=>done.push(r));},
  /* the next stop after now */
  next(){const m=minAt(C.jump??C.h),L=STOPS.map(s=>[(minAt(s[1])-m+20)%20,s]).filter(s=>s[0]>.12).sort((a,b)=>a[0]-b[0]);const s=L[0][1];C.set(s[1]);return s;},
  /* which stop's part of the day it is (for the buttons) */
  part(){const m=minAt(C.h);let b=null,bd=99;for(const s of STOPS){const d=(m-minAt(s[1])+20.05)%20;if(d<bd){bd=d;b=s[0];}}return b;},
  tick(dt){if(!R||!P)return;let cut=false;
    if(C.jump!=null){if(!pair(C.jump).every(has)){if(!C.now)return;}else{C.h=C.jump;C.jump=null;cut=true;}}
    else if(!pair(C.h).every(has)){keep(C.h);return;}
    else if(dt>0&&C.pace>0){const n=hourAt(minAt(C.h)+dt/60*20/C.pace);if(pair(n).every(has))C.h=n;}
    keep(C.h);const q=C.now=calc(C.h);if(C.redo){C.redo=false;job=null;baked=null;}
    /* the picture: whole at a cut, else a strip a frame, two or three times a second while the light changes */
    since+=dt;if(cut||!baked){job=null;strip(q,0,W);hang(q);since=0;}
    else if(job){const i=job.i++;strip(job.q,W/STRIPS*i,W/STRIPS*(i+1));if(job.i===STRIPS){hang(job.q);job=null;}else R.G.bind(null,[0,0,R.canvas.width,R.canvas.height]);}
    else if(Math.abs(baked.h-q.h)>1e-6&&since>.4){since=0;job={q,i:0};}
    put(q,cut);const U=R.U;
    R.skyOn=true;U.uSkyGain=q.level/baked.level;U.uSkyTurn=.5;U.uSunSoft=q.soft;U.uSunDisc=q.disc;U.uDiscDir=q.discDir;U.uStarMin=q.starMin;U.uMoon=q.moon;U.uShK=q.shK;U.uShade=q.shade;
    /* the headlights come on by themselves when the sun is down (a press of the button holds until the next time) */
    const on=q.e<(lit?2.6:2);if(on!==lit){lit=on;APP.lights=on;SKY.lightsOn=on?1:0;syncTouch();}
    if(cut){viewCut();const w=done;done=[];for(const f of w)f(C.h);}
    face(q);},
  start(){if(APP.hour>=0&&APP.hour<24)C.h=APP.hour;if([0,20,40].includes(APP.pace))C.pace=APP.pace;SKY.lightsOn=1;put(calc(C.h),true);},
  want(h){keep(h);},
  save(){APP.hour=+C.h.toFixed(4);APP.pace=C.pace;}};
/* the small sun or moon in the corner of the screen */
let F0='';const face=q=>{const b=$('spTime');if(!b)return;const k=q.e>10?'day':q.e>-3?'low':q.moon?'moon':'night';if(k===F0)return;F0=k;
  b.firstElementChild.innerHTML=k==='day'?'<circle cx="12" cy="12" r="4.6" fill="currentColor" stroke="none"/><path d="M12 2.2v2.6M12 19.2v2.6M2.2 12h2.6M19.2 12h2.6M5.1 5.1l1.8 1.8M17.1 17.1l1.8 1.8M5.1 18.9l1.8-1.8M17.1 6.9l1.8-1.8"/>':k==='low'?'<path d="M7 16a5 5 0 0 1 10 0Z" fill="currentColor" stroke="none"/><path d="M2 19.4h20M12 5.4v2.8M4.4 9.4l1.9 1.6M19.6 9.4l-1.9 1.6"/>':'<path d="M19.4 14.6A8.2 8.2 0 0 1 9.4 4.6a8.2 8.2 0 1 0 10 10Z" fill="currentColor" stroke="none"/>'+(k==='night'?'<path d="M17 3.4v3.4M15.3 5.1h3.4"/>':'');};
return C;})();
