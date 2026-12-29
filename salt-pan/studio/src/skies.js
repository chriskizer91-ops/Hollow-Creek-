/* ================= SALT PAN: THE SKIES OF THE FILM SET (Ultra) =================
   The game hangs a picture of 2048 x 512 round the world. In a film 60 degrees of it fill the screen, and its clouds are smears. The set has the same skies worked out again at 8192 x 2048
   (studio/sky/make_film_skies.py; film/<name>.sky, how such a file is made stands there) and mixes them by the hour at that size, once for a picture at most.
     await FINE.use(true or false)   the fine skies or the game's own (true from the start; SET.film.sky=false before the set is ready leaves them out: about 300 MB less)
   The CLOCK (build/src/clock.js) does what it always did and asks here for the pictures. While a take's own clock runs, the hour of the sky goes in steps of 1/1200 (three seconds of the day,
   about one picture of the film): which sky hangs there follows from the hour alone, not from what was drawn before, and the many looks of one picture share it. */
const FINE=(()=>{
const S={on:false,mixes:0},W=8192,H=2048,ROWS=480,ends=Math.sinh(3);let P=null,out=null,fb=null,land=null,turned=null,white=null;
const unpack=async(b,how)=>new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream(how))).arrayBuffer());
/* (nothing of what is bound may change under the renderer's feet) */
const bound=(t,f)=>{const a=gl.getParameter(gl.ACTIVE_TEXTURE);gl.activeTexture(gl.TEXTURE0);const was=gl.getParameter(gl.TEXTURE_BINDING_2D);gl.bindTexture(gl.TEXTURE_2D,t.t);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);f();gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.bindTexture(gl.TEXTURE_2D,was);gl.activeTexture(a);return t;};
const make=(w,h,f,o)=>{const a=gl.getParameter(gl.ACTIVE_TEXTURE);gl.activeTexture(gl.TEXTURE0);const was=gl.getParameter(gl.TEXTURE_BINDING_2D),t=R.G.texture(w,h,f,o);gl.bindTexture(gl.TEXTURE_2D,was);gl.activeTexture(a);return t;};
const picture=async(b,f='rgba8')=>{const m=await createImageBitmap(new Blob([b],{type:'image/webp'}),{colorSpaceConversion:'none',premultiplyAlpha:'none'}),t=bound(make(m.width,m.height,f),()=>gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,f==='r8'?gl.RED:gl.RGBA,gl.UNSIGNED_BYTE,m));m.close();return t;};
/* one sky onto the chip: t what is fine, b what is soft, g how much of the stars shows through */
S.pic=n=>read(n).catch(e=>{S.err=e;throw e;});
const read=async n=>{const d=new Uint8Array(await SET.file('sky/film/'+n+'.sky')),l=new DataView(d.buffer).getUint32(4,true),J=JSON.parse(new TextDecoder().decode(d.subarray(8,8+l))),at=k=>d.subarray(8+l+J[k][0],8+l+J[k][0]+J[k][1]);
  const q=await unpack(at('base'),'gzip'),m=J.bw*J.bh,v=new Uint16Array(m*4);for(let i=0;i<m;i++)for(let c=0;c<3;c++)v[i*4+c]=q[i*3+c]|q[m*3+i*3+c]<<8;
  return {b:bound(make(J.bw,J.bh,'rgba16f'),()=>gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,J.bw,J.bh,gl.RGBA,gl.HALF_FLOAT,v)),t:await picture(at('pic')),g:J.gap?await picture(at('gap'),'r8'):null,R:J.R.map(x=>x/ends)};};
S.drop=q=>{for(const k of ['t','b','g'])if(q[k])R.G.del(q[k]);};
const VS='out vec2 vT;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));vT=p;gl_Position=vec4(p*2.-1.,1.,1.);}';
/* (from build/src/clock.js, the same light in the same places. q: across and up; the soft part drawn out by four looks between its points, a cubic spline) */
const FS=`in vec2 vT;out vec4 o;uniform sampler2D uA,uB,uSA,uSB,uGA,uGB,uLand,uTurned;uniform vec3 uRA,uRB;uniform vec4 uK;uniform vec3 uGC,uGD,uMC,uMD,uOwn,uLs,uLc;uniform float uLw;
float h12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 soft(sampler2D s,vec2 q){const vec2 Z=vec2(512.,128.);vec2 p=q*Z-.5,i=floor(p),f=p-i,f2=f*f,f3=f2*f,w0=(1.-3.*f+3.*f2-f3)/6.,w1=(4.-6.*f2+3.*f3)/6.,w3=f3/6.,w2=1.-w0-w1-w3,g0=w0+w1,g1=w2+w3,a=(i-.5+w1/g0)/Z,b=(i+1.5+w3/g1)/Z;
  return (texture(s,a).rgb*g0.x+texture(s,vec2(b.x,a.y)).rgb*g1.x)*g0.y+(texture(s,vec2(a.x,b.y)).rgb*g0.x+texture(s,b).rgb*g1.x)*g1.y;}
vec3 one(sampler2D s,sampler2D b,vec3 r,vec2 q,float t,vec3 n){q.x+=t-.5;return exp2(soft(b,q)+r*sinh((texture(s,q).rgb*255.-128.+n)/127.*3.));}
void main(){vec2 p=gl_FragCoord.xy;vec3 n=vec3(h12(p),h12(p+71.3),h12(p+139.7))-.5;vec3 c=uK.x<1.?one(uA,uSA,uRA,vT,uK.y,n):vec3(0.);if(uK.x>0.)c=mix(c,one(uB,uSB,uRB,vT,uK.z,n),uK.x);
  float a=mix(texture(uGA,vec2(vT.x-.5+uK.y,vT.y)).r,texture(uGB,vec2(vT.x-.5+uK.z,vT.y)).r,uK.x);
  float az=(vT.x-.5)*6.2831853,el=vT.y*vT.y*1.5707963;vec3 d=vec3(cos(el)*cos(az),sin(el),cos(el)*sin(az));
  if(uGC.r>0.){float A=degrees(acos(clamp(dot(d,uGD),-1.,1.)));c+=uGC*(.92*exp(-A/5.5)+.10*exp(-A/16.));}
  if(uMC.b>0.){float A=degrees(acos(clamp(dot(d,uMD),-1.,1.)));c+=uMC*(.055*exp(-A/1.6)+.018*exp(-A/6.)+.006*exp(-A/18.));}
  /* the far land: its own colour under the sky and, on the slopes turned to it, under the sun or moon; and the air before it, which has that of the low sky, taken wide */
  float lv=vT.y*uK.w;if(lv<.998){vec4 L=texture(uLand,vec2(vT.x,lv));if(L.r>0.){vec3 edge=vec3(0.);for(int i=-6;i<=6;i++){vec2 q=vec2(vT.x+float(i)*.0085,.075+.012*float(i&1));edge+=mix(exp2(soft(uSA,q+vec2(uK.y-.5,0.))),exp2(soft(uSB,q+vec2(uK.z-.5,0.))),uK.x);}edge*=.80/13.;vec3 N=texture(uTurned,vec2(vT.x,lv)).rgb;N=normalize(vec3(1.-2.*N.x,N.z+.001,1.-2.*N.y));
    c=mix(c,(uOwn*L.b+uLc*max(dot(N,uLs)+uLw,0.)/(1.+uLw))*L.g+edge*(1.-L.g),L.r);a*=1.-L.r;}}
  o=vec4(c,a);}`;
S.load=async()=>{if(!P)P=R.G.program('film sky',VS,FS);if(!white)white=make(1,1,'r8',{data:new Uint8Array([255])});if(!land)[land,turned]=await Promise.all(['land','land-turned'].map(async n=>picture(await SET.file('sky/film/'+n+'.webp'))));
  if(!out){out=make(W,H,'rgba16f',{mips:true});bound(out,()=>{});fb=R.G.target([out]);}};
S.free=()=>{if(out){R.G.delTarget(fb);R.G.del(out);out=fb=null;}};
S.use=async on=>{on=!!on;if(on)await S.load();if(on!==S.on){S.on=on;await CLOCK.fresh();if(!on)S.free();}return S.on;};
/* the hour that the sky is mixed for: in steps while it runs, exactly when it is set */
S.hour=h=>SLATE.hour!==null?h:Math.round(h*1200)/1200;
/* A, B: the two skies of this hour as S.pic gave them; q: all about the light (calc in clock.js) */
S.mix=(q,A,B,glow)=>{const G=R.G,turn=t=>Math.round(t*W)/W;S.mixes++;G.use(P);G.bind(fb);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.depthMask(false);
  G.set(P,Object.assign({uRA:A.R,uRB:B.R,uK:[q.w,turn(q.ta),turn(q.tb),H/ROWS],uLs:q.lamp,uLw:Math.min(q.soft,.45),uLc:q.land.map((v,j)=>.5*v*q.v.sunCol[j])},glow));G.tex(P,{uA:A.t,uB:B.t,uSA:A.b,uSB:B.b,uGA:A.g||white,uGB:B.g||white,uLand:land,uTurned:turned});G.fullscreen();gl.depthMask(true);
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,out.t);gl.generateMipmap(gl.TEXTURE_2D);R.seenRanges.uSkyTex=out;R.texs=null;G.bind(null,[0,0,R.canvas.width,R.canvas.height]);};
SET.load.push(()=>SET.film&&SET.film.sky===false?0:S.use(true));
return S;})();
