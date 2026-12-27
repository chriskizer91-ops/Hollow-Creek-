/* ================= SALT PAN: ROAD FLARES =================
   At night the way out is marked by fire: burning road flares on stakes in the shallow water and on the sand, in loose pairs, each pair in sight of the next.
   They follow the film's (lantern-engine, drive/parts/shore.js): a blinding point with a finger of flame in front of it, smoke that takes its colour, burning slag.
   As with the spray nothing is moved from picture to picture: every puff and every spark has a number, and the number says when it left the flame and where it is now.
   They burn from dusk to dawn, lit one after the other. The truck does not feel them: one that is run over falls, hisses out, and stands and burns again later,
   when nobody is near enough to see it get up. Nothing here is read by the driving, and nothing here throws the game's dice.
   Drawn: the stakes (one draw, and one in the mirror), the flames (the same), smoke and sparks of the near ones (one). The nearest few are true lamps */
const FLARES=(()=>{
/* where they stand: metres from the island's middle (east, south), and how tall the stake is */
const AT=[
  /* the beach camp, round the parked trucks and down to the water */
  [-19,657,1],[-7,688,.8],[27,668,1.1],[41,693,.85],
  /* out to THE BLUE MUD: from the camp's beach straight over the flats, a pair or a single one every 130 metres */
  [-5,716,.9],[17,722,1.05],[47,802,1],[52,926,.95],[73,934,.75],[86,1062,1.05],[121,1190,.8],[143,1198,1],[173,1326,.95],[196,1450,1.05],[218,1461,.8],
  /* its edge, where the glowing mud begins */
  [228,1566,1],[247,1574,.75],[282,1571,1.05],
  /* the start of the sandbar track, on the sand and at the water's edge */
  [-590,41,1.05],[-603,56,.85],[-690,-103,.8],[-712,-93,1],
  /* and along it, standing in the shallows on either hand */
  [-733,-206,1],[-738,-214,.8],[-725,-331,1.05],[-731,-438,.9],[-695,-498,1],[-692,-549,.8],[-617,-613,1],[-582,-636,.85],[-452,-676,1.05]];
const N=AT.length,STEP=20,PI2=Math.PI*2;
/* smoke puffs and sparks of one flare, lamps, how far off the smoke is painted; mir: from here to there the flame's likeness in the water goes over
   from the small mirror picture, which is too coarse for it further off, to a streak of its own */
const LV={mobile:{puffs:26,sparks:26,lamps:3,far:75,mir:[18,42]},low:{puffs:28,sparks:32,lamps:3,far:85,mir:[20,46]},medium:{puffs:36,sparks:48,lamps:4,far:100,mir:[28,60]},high:{puffs:44,sparks:72,lamps:5,far:120,mir:[34,75]}};
const lv=()=>LV[GFX.level]||LV.high;
const COL=[1,.085,.13],LIFE=6.2,SLAG=1.15,LAMP=15,REACH=15,TIP=[.116,.777],SEEN=1500;
const S={on:true,ready:false,list:[],lit:0,n:0,near:0,sticks:0,draws:0,force:null};
/* dice of their own */
const h1=(n,k)=>{let h=Math.imul(n^Math.imul(k+1,0x9E3779B1),0x85EBCA6B);h^=h>>>13;h=Math.imul(h,0xC2B2AE35);h^=h>>>16;return (h>>>0)/4294967296;};
const n1=(x,k)=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return h1(i,k)*(1-u)+h1(i+1,k)*u;};
/* ---------- the programs ---------- */
const HEAD=`#define sat(x) clamp(x,0.,1.)
uniform mat4 uM,uProj;uniform vec3 uCam,uSunDir,uSunCol,uAmbUp,uAmbDn,uSkyHor,uSkyZen;uniform float uNear,uFar;uniform vec3 uCo;
`;
/* the stake and the stick: turned about its own middle, then laid over; colours are worked out at the corners, they are only a few dots wide */
const STV=HEAD+`layout(location=0) in vec4 aPos;layout(location=1) in vec4 aNrm;layout(location=2) in vec3 aCol;layout(location=5) in vec4 iA;layout(location=6) in vec4 iB;layout(location=7) in vec4 iC;
uniform mat4 uVPnj,uPrevVP;uniform vec4 uHL[5];uniform float uThick;
#ifndef SHADE
out vec3 vC;out vec3 vN;out vec4 vCur,vPrev;
#endif
/* iA: the foot, the turn. iB: the way it leans (x, z), how far, how tall. iC: how bright it burns, how thin it has become with the distance, its middle's way to the last picture */
vec3 lay(vec3 p){float c=cos(iA.w),s=sin(iA.w);p=vec3(c*p.x+s*p.z,p.y,-s*p.x+c*p.z);vec3 k=vec3(iB.y,0.,-iB.x);float a=cos(iB.z),b=sin(iB.z);return p*a+cross(k,p)*b+k*dot(k,p)*(1.-a);}
void main(){vec3 p=aPos.xyz;p.xz*=iC.y;p.y=aNrm.w<.5?p.y*(p.y>0.?iB.w:1.):p.y+.62*(iB.w-1.);
#ifdef SHADE
  gl_Position=uM*vec4(lay(p+aNrm.xyz*uThick*iC.y)+iA.xyz,1.);
#else
  vec3 q=lay(p),n=lay(aNrm.xyz),w=q+iA.xyz;
  vec3 tip=lay(vec3(${TIP[0]},${TIP[1]}+.62*(iB.w-1.),0.))+iA.xyz,L=tip-w;float d2=dot(L,L);
  vec3 c=aCol*(mix(uAmbDn,mix(uAmbUp,uSkyHor*.36+uSkyZen*.64,.55),n.y*.5+.5)+uSunCol*max(dot(n,uSunDir),0.)*.318);
  if(uHL[0].w>0.){vec3 h=(uHL[0].xyz+uHL[1].xyz)*.5-w;float e=dot(h,h),r=inversesqrt(e);c+=aCol*uHL[4].rgb*max(dot(n,h*r),0.)*.08*smoothstep(.86,.985,dot(-h*r,uHL[2].xyz))/(e+1.);}
  /* its own fire on it, and the burnt end that glows */
  c+=aCol*uCo*iC.x*4.*(.25+.75*max(dot(n,L)*inversesqrt(d2+1e-5),0.))/(d2+.05)*.318;c+=uCo*aPos.w*iC.x*9.;
  vC=c;vN=n;gl_Position=uM*vec4(w,1.);vCur=uVPnj*vec4(w,1.);vPrev=uPrevVP*vec4(w,1.);
#endif
}`;
const STF=`in vec3 vC;in vec3 vN;in vec4 vCur,vPrev;layout(location=0) out vec4 oCol;layout(location=1) out vec4 oNrm;layout(location=2) out vec2 oVel;
vec2 oct(vec3 n){n/=abs(n.x)+abs(n.y)+abs(n.z);vec2 s=vec2(n.x>=0.?1.:-1.,n.y>=0.?1.:-1.);return n.z>=0.?n.xy:(1.-abs(n.yx))*s;}
void main(){oCol=vec4(vC,clamp(vCur.w,0.,59000.));oNrm=vec4(oct(normalize(vN)),.8,0.);oVel=(vCur.xy/vCur.w-vPrev.xy/vPrev.w)*.5;}`;
/* everything that shines or drifts: small upright pictures. vK 0 the flame, 1 a puff of smoke, 2 a spark, 3 a far flame's streak on the water */
const FIV=HEAD+`layout(location=0) in vec4 iA;layout(location=1) in vec4 iB;layout(location=2) in vec4 iC;layout(location=3) in vec4 iD;layout(location=4) in vec4 iE;
/* iA: the burning end, how bright. iB: the way it points, its own number. iC: where its smoke begins, the water. iD: seconds since it was lit, since it went out (-1: it burns), smoke, sparks. iE: how much of it the water shows: as a streak, in the mirror picture */
uniform vec3 uRt,uUp;uniform vec2 uPix;uniform vec4 uT;uniform ivec2 uN,uNo;uniform vec3 uRate;uniform float uPx;uniform vec3 uIn;
out vec2 vQ;out vec4 vC,vD;out vec3 vR,vA;flat out float vK;
float H(int n,int k){uint h=uint(n)*1597334677u^uint(k+int(iB.w*8191.)*31)*3812015801u;h=(h^(h>>15))*2246822519u;h^=h>>13;return float(h&0xffffffu)/16777215.;}
void off(){gl_Position=vec4(2.,2.,2.,1.);vQ=vec2(0.);vC=vD=vec4(0.);vR=vA=vec3(0.);vK=0.;}
void main(){int id=gl_VertexID/6+uN.x,v=gl_VertexID%6;vec2 q=vec2(v==1||v==2||v==4?1.:-1.,v==2||v==4||v==5?1.:-1.);vec3 ax=iB.xyz;
  if(id==-2){/* its streak on the water: about the place where still water would show it, drawn out up and down by the ripples */
    float k=iA.w*iE.x,hc=uCam.y-iC.w,ht=iA.y-iC.w;if(k<.002||hc<.05||ht<.05){off();return;}vec3 p=vec3(iA.x,iC.w-ht,iA.z);float d=length(uCam-p),px=uPx*d,g=(10.+1700./(d+50.))*uPix.y/721.,wd=1.+27./d*uPix.y/721.;vec4 c=uM*vec4(p,1.);if(c.w<1.){off();return;}
    c.xy+=q*vec2(wd*3.,g)*2./uPix*c.w;gl_Position=c;vQ=vec2(q.x*3.,q.y);vC=vec4(uCo*k*pow(.018/(.018+px*.9),.8)/(1.+d*.0028)*(1.-smoothstep(${(SEEN*.7).toFixed(1)},${SEEN}.,d)),iB.w);vD=vec4(d,0.,px,c.w*hc/(hc+ht)*.72);vR=vA=vec3(0.);vK=3.;return;}
  if(id<0){/* the flame, seen from any side; far off never smaller than a dot or two */
    float k=iA.w*(uIn.x>.5?iE.y:1.);if(k<.002){off();return;}vec3 E=uCam-iA.xyz;float d=length(E),px=uPx*d,R=max(2.,px*14.);vec3 V=E/d,r=normalize(vec3(V.z,0.,-V.x)+vec3(1e-4,0.,0.)),u=cross(V,r);
    gl_Position=uM*vec4(iA.xyz+(r*q.x+u*q.y)*R,1.);vQ=q*R;vC=vec4(uCo*k/(1.+d*.0028)*(1.-smoothstep(${(SEEN*.7).toFixed(1)},${SEEN}.,d)),iB.w);vD=vec4(dot(ax,r),dot(ax,u),px,gl_Position.w);vR=vec3(0.);vA=vec3(0.);vK=0.;return;}
  if(id<uN.y){/* smoke: numbered puffs, the oldest first. It shoots off the end, rises, and leans over with the wind */
    float a=(float(uN.y-1-id)+uT.y)/uRate.x;int n=uNo.x-(uN.y-1-id);if(iD.z<.01||a>${LIFE}||a>=iD.x||iD.y>=0.&&a<=iD.y){off();return;}
    float w=a/${LIFE},b=uT.x-a,s=iB.w*40.,V=.28+1.5*uT.w,go=a-(1.-exp(-1.7*a))/1.7*.8,rise=.62*(1.-exp(-1.5*a))/1.5+.17*a,jet=(1.-exp(-5.*a))/5.*1.15,cu=smoothstep(0.,1.1,a)*(.07+.15*a);
    vec3 p=iC.xyz+ax*(.05+jet)+vec3(.83*V*go,rise,.56*V*go)+cu*vec3(sin(b*2.1+s)+.5*sin(b*5.3+a*1.3+s*1.7),.45*sin(b*2.7+a*.7+s*2.3),cos(b*1.7+s*3.1)+.5*sin(b*4.7-a*1.1+s));
    float sz=(.060+.205*pow(a,.86)*(.8+.45*H(n,2)))*uT.z,d=length(uCam-p);vec2 e=q*sz;
    float al=.66*iD.z*min(a*9.,1.)*pow(1.-w,1.2)/(1.+pow(sz/.60,1.6))*(.70+.55*H(n,3))*smoothstep(sz*.4,sz*1.3+.2,d);if(al<.004){off();return;}
    gl_Position=uM*vec4(p+uRt*e.x+uUp*e.y,1.);vec3 L=iA.xyz+ax*.05-p,V3=(uCam-p)/max(d,1e-3);vR=vec3(dot(L,uRt)-e.x,dot(L,uUp)-e.y,dot(L,V3));float t=H(n,4)*6.28+(H(n,5)-.5)*.5*a;
    vQ=q;vC=vec4(uCo*max(iA.w,0.),al);vD=vec4(cos(t),sin(t),sz,gl_Position.w);vA=vec3(H(n,6)*7.3,H(n,7)*3.1+a*.02,p.y+e.y-iC.w);vK=1.;return;}
  /* sparks: some spray off the end, some drop as burning slag */
  int j=id-uN.y,n=uNo.y-j;float a=(float(j)+uRate.z)/uRate.y;bool drip=H(n,10)<.42;float life=drip?${SLAG}:.22+.5*H(n,11);
  if(iD.w<.01||a>life||a>=iD.x||iD.y>=0.&&a<=iD.y||H(n,18)>iD.w){off();return;}
  float an=H(n,12)*6.2832,up=H(n,13),v0=drip?.10+.4*up:.6+3.1*up*up,sq=drip?.9:.75,kd=drip?.5:2.2,E=exp(-kd*a),F=(1.-E)/kd;vec3 v3=vec3(ax.x*.8+cos(an)*sq,(drip?.25:ax.y*.9+.5*(H(n,14)-.4))+(drip?.05/v0:0.),ax.z*.8+sin(an)*sq)*v0;v3.xz+=vec2(.83,.56)*.3;
  vec3 p=iA.xyz+ax*.01+v3*F;p.y+=9.81/kd*(F-a);vec3 ve=v3*E;ve.y-=9.81*F;if(p.y<iC.w){off();return;}
  vec4 c=uM*vec4(p,1.),c2=uM*vec4(p+ve*.011,1.);if(c.w<.3||c2.w<.3){off();return;}
  vec2 A=c.xy/c.w*uPix*.5,D=c2.xy/c2.w*uPix*.5-A;float l=min(length(D),uPix.x*.06);vec2 t=l>.01?normalize(D):vec2(0.,1.),nn=vec2(-t.y,t.x);float w=(drip?.0030+.0024*H(n,15):.0014+.0014*H(n,15))/(uPx*c.w),R=max(w,.70);
  float h=drip?exp(-a*1.7):pow(1.-a/life,1.2);vec3 hue=drip?mix(uCo,vec3(1.,.42,.12),.40):mix(uCo,vec3(1.,.62,.30),.55*(1.-a/life));
  vC=vec4(hue*(drip?50.:70.)*h*iA.w*min(1.,w/R)*pow(2.*R/(2.*R+l),.6)*vec3(1.,.4+.6*h,.3+.7*h),0.);vec2 C=A+nn*q.x*(R+.7)+t*(q.y*(l*.5+R+.7)+l*.5);
  gl_Position=vec4(C/(uPix*.5)*c.w,c.z,c.w);vQ=q;vD=vec4(0.,0.,0.,c.w);vR=vec3(0.);vA=vec3(0.);vK=2.;}`;
const FIF=HEAD+`in vec2 vQ;in vec4 vC,vD;in vec3 vR,vA;flat in float vK;out vec4 o;uniform sampler2D uNoi;uniform highp sampler2D uDepth;uniform vec4 uT;uniform vec3 uIn;
float linz(float d){float z=d*2.-1.;return 2.*uNear*uFar/(uFar+uNear-z*(uFar-uNear));}
float soft(float vz,float r){return uIn.x>.5?1.:sat((linz(textureLod(uDepth,gl_FragCoord.xy/uIn.yz,0.).r)-vz)/r);}
void main(){
  if(vK<.5){/* a blinding point, a finger of flame in front of it that never stands still, a breath of light round both */
    float px=vD.z,r=length(vQ),m=uIn.x,w=.018+px*mix(.9,.55,m),pale=dot(vC.rgb,vec3(1.)),core=exp(-r*r/(w*w))*pow(.018/w,.8),
      halo=(.0140/(r*r+.0120)+.115/(r*r+.32))*pow(max(1.-r/max(mix(2.,.55,m),px*mix(8.,4.,m)),0.),2.5)+(1.-m)*1.1/(r*r/(px*px)+6.)*pow(max(1.-r/(px*14.),0.),2.);
    vec3 c=vC.rgb*halo*.80+mix(vC.rgb,vec3(pale),.36)*core*300.;
    if(r<.36){float L=max(length(vD.xy),.05);vec2 e=vD.xy/L;float al=dot(vQ,e),ac=dot(vQ,vec2(-e.y,e.x)),n=textureLod(uNoi,vec2(ac*3.+vC.w,al*2.6-uT.x*2.9),0.).r-.5,n2=textureLod(uNoi,vec2(ac*7.+vC.w*3.,al*6.-uT.x*5.7),0.).g-.5,
      len=.200*L+.016,t=clamp(al/len,0.,1.),wd=mix(.020,.036,smoothstep(0.,.35,t))*(1.-.75*t*t)+px*.6,d=length(vec2(ac+(n*.045+n2*.022)*t,al-t*len)),jet=exp(-d*d/(wd*wd))*(1.-.80*t);c+=vC.rgb*jet*34.+mix(vC.rgb,vec3(pale),.36)*jet*jet*10.;}
    /* (in the mirror's small picture only what is brighter than the sky there, or its coarse stars would show in a ring) */c=max(m>.5?c*.5-.05:c-.0004,0.);if(c.r<=0.)discard;
    c*=soft(vD.w-.12,.12+vD.w*.004);o=vec4(c,vD.w);return;}
  if(vK>2.5){/* the streak breaks up into slices that slip over each other */
    float y=vQ.y,s=textureLod(uNoi,vec2(vC.w*7.+uT.x*.21,y*.33+uT.x*.13),0.).g-.5,n=textureLod(uNoi,vec2(vC.w*3.+uT.x*.37,y*1.1-uT.x*.09),0.).r,x=vQ.x/(.75+.5*(1.-y))+s*3.*abs(y),a=exp(-x*x)*exp(-y*y*4.)*(1.-y*y)*mix(.8,smoothstep(.36,.60,n)*1.4,smoothstep(.0,.25,abs(y)));
    o=vec4(mix(vC.rgb,vec3(dot(vC.rgb,vec3(1.))),.14)*a*18.*sat((linz(textureLod(uDepth,gl_FragCoord.xy/uIn.yz,0.).r)-vD.w)/(vD.w*.1)),0.);return;}
  if(vK>1.5){float x=1.-vQ.x*vQ.x,y=1.-vQ.y*vQ.y;o=vec4(vC.rgb*x*x*y*soft(vD.w-.05,.08),0.);return;}
  /* smoke: lit from the fire it came from, bright where it is close to it, its lumps shaded away from the light */
  float r2=dot(vQ,vQ);if(r2>1.)discard;float sz=vD.z;mat2 M=mat2(vD.x,vD.y,-vD.y,vD.x);vec2 b=M*vQ*mix(.10,.17,sat(sz))+vA.xy;float n=textureLod(uNoi,b,0.).b*.62+textureLod(uNoi,b*2.7+.3,0.).a*.38,m=textureLod(uNoi,b+M*normalize(vR.xy+1e-4)*.045,0.).b;
  float body=1.-r2,al=vC.a*smoothstep(.34,.84,n+.44*body-.10)*body*soft(vD.w,sz*.55+.03)*smoothstep(-.02,.12,vA.z);if(al<.0025)discard;
  float sh=clamp(1.+(n-m)*4.5,.25,2.),d2=dot(vR,vR),D=sqrt(d2);vec3 c=vC.rgb*(exp(-D*.60)/(d2+.050)+.22/(1.+d2*.22))*mix(1.,sh,smoothstep(.03,.25,D))*.40+mix(uAmbUp,uSkyHor,.5)*(.20+.24*sh);
  c*=1./(1.+max(c.r,max(c.g,c.b))/3.5);o=vec4(c*al,al);}`;
/* ---------- made once ---------- */
let G,PS,PF,PD,vaoS,vaoF,nS=0,bS,bF;
const dS=new Float32Array(N*12),dF=new Float32Array(N*STEP),uT=new Float32Array(4),uNn=new Int32Array(2),uNo=new Int32Array(2),uRate=new Float32Array(3),uIn=new Float32Array(3),uPix=new Float32Array(2),order=new Uint8Array(N),dist=new Float32Array(N);
function shape(){const V=[],I=[];let n=0;
  /* rings of k corners round the line from a in the direction d: [how far along, how thick, colour, how much it glows] */
  const tube=(a,d,k,R,part)=>{const x=[d[1],-d[0],0];R.forEach(([t,r,c,g],i)=>{for(let j=0;j<k;j++){const e=j/k*PI2,nx=x[0]*Math.cos(e),ny=x[1]*Math.cos(e),nz=Math.sin(e);V.push(a[0]+d[0]*t+nx*r,a[1]+d[1]*t+ny*r,a[2]+nz*r,g||0,nx,ny,nz,part,c[0],c[1],c[2]);
      if(i){const p=n+(i-1)*k+j,q=n+(i-1)*k+(j+1)%k;I.push(p,q,p+k,p+k,q,q+k);}}});n+=R.length*k;};
  const WOOD=[.42,.34,.25],PALE=[.60,.50,.38],RED=[.62,.035,.040],WIRE=[.10,.095,.09],BURNT=[.05,.04,.035];
  tube([0,0,0],[0,1,0],5,[[-.25,.021,WOOD],[.02,.023,WOOD],[.60,.021,PALE],[.645,.014,PALE],[.65,0,PALE]],0);
  /* the stick, bound to the head of the stake at a slant */
  const s=.2955,c=.9553,a=[.030,.50,0],d=[s,c,0];
  tube(a,d,6,[[0,0,RED],[0,.0145,RED],[.232,.0145,RED],[.234,.0145,BURNT],[.262,.015,BURNT],[.284,.010,BURNT,1],[.292,0,BURNT,1]],1);
  tube([.016,.545,0],[0,1,0],6,[[0,.034,WIRE],[.010,.034,WIRE]],1);tube([.020,.597,0],[0,1,0],6,[[0,.037,WIRE],[.010,.037,WIRE]],1);
  return {V:new Float32Array(V),I:new Uint16Array(I)};}
function init(){G=R.G;const m=shape();nS=m.I.length;
  vaoS=gl.createVertexArray();gl.bindVertexArray(vaoS);const vb=gl.createBuffer(),ib=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,m.V,gl.STATIC_DRAW);
  [[0,4,0],[1,4,16],[2,3,32]].forEach(([i,n,o])=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,44,o);});gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,m.I,gl.STATIC_DRAW);
  const each=(b,data,at,k,st)=>{gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,data.byteLength,gl.DYNAMIC_DRAW);for(let j=0;j<k;j++){gl.enableVertexAttribArray(at+j);gl.vertexAttribPointer(at+j,4,gl.FLOAT,false,st,j*16);gl.vertexAttribDivisor(at+j,1);}};
  bS=gl.createBuffer();each(bS,dS,5,3,48);vaoF=gl.createVertexArray();gl.bindVertexArray(vaoF);bF=gl.createBuffer();each(bF,dF,0,5,80);gl.bindVertexArray(null);
  PS=G.program('flare stakes',STV,STF);PF=G.program('flare fire',FIV,FIF);PD=G.program('flare stakes, their shadows',STV,'out vec4 o;void main(){o=vec4(0.);}',{SHADE:1});PS.own=PF.own=PD.own=true;
  const L0=WG.mlLevel();S.list=AT.map(([u,v,tall],i)=>{const y=WG.mlBaseH(u,v)+L0,a=h1(i,1)*PI2;
    return {x:WG.mlA.x+u,z:WG.mlA.z+v,y,lev:Math.max(y,L0),tall,yaw:h1(i,2)*PI2,la:.03+.11*h1(i,3),lx:Math.cos(a),lz:Math.sin(a),seed:h1(i,4),dusk:.4-3.6*h1(i,5),wet:0,shown:0,down:-1,lit:-1e3,k:0,b:0,tip:[0,0,0],top:[0,0,0],dir:[0,1,0]};});
  R.U.uFl=new Int32Array(2);R.extra.splice(R.extra.indexOf(SHEET),0,it);S.ready=true;}
/* ---------- once a picture ---------- */
/* the way a stake's own point (x along the slant, y up) lies in the world when it is turned by yaw and leans by a towards (lx, lz) */
function lay(f,a,lx,lz,x,y,o){const c=Math.cos(f.yaw)*x,s=-Math.sin(f.yaw)*x,kx=lz,kz=-lx,C=Math.cos(a),D=Math.sin(a),q=(kx*c+kz*s)*(1-C);o[0]=c*C-kz*y*D+kx*q;o[1]=y*C+(kz*c-kx*s)*D;o[2]=s*C+kx*y*D+kz*q;return o;}
let last=-1,turn=0;
/* does this truck stand on it? (it only looks where the truck is) */
function under(t,f){const M=t.M,dx=f.x-t.p[0],dz=f.z-t.p[2];if(dx*dx+dz*dz>12)return false;const D=carD(t),a=dx*M[0]+dz*M[6],b=dx*M[2]+dz*M[8];return Math.abs(a+t.cg[0])<D.L/2+.08&&Math.abs(b)<t.c.body.W/2+.03&&t.p[1]-t.cg[1]-f.lev<.55*f.tall;}
function update(cut){const now=GAME.time,t=GAME.car,o=MLR.other,q=CLOCK.now||{e:-20},c=CAM.last,e=c.eye;if(now<last)for(const f of S.list){f.down=-1;f.lit=now-100;}last=now;S.lit=0;
  for(let i=0;i<N;i++){const f=S.list[i];let a=f.la,lx=f.lx,lz=f.lz,burn=1;
    if(f.down<0){const w=under(t,f)?t:o&&o!==t&&under(o,f)?o:null;if(w){f.down=now;const s=Math.hypot(w.v[0],w.v[2]);if(s>.5){f.fx=w.v[0]/s;f.fz=w.v[2]/s;}else{f.fx=lx;f.fz=lz;}}}
    if(f.down>=0){const s=now-f.down,k=Math.min(1,s/.32);a=f.la+(1.53-f.la)*k*k;const m=sst(0,.25,s),x=lx+(f.fx-lx)*m,z=lz+(f.fz-lz)*m,l=Math.hypot(x,z)||1;lx=x/l;lz=z/l;burn=1-sst(.20,.42,s);
      if(s>50&&Math.hypot(t.p[0]-f.x,t.p[2]-f.z)>130&&Math.hypot(e[0]-f.x,e[2]-f.z)>130){f.down=-1;f.lit=now;}}
    burn*=S.force!==null?S.force:sst(f.dusk,f.dusk-1.3,q.e);
    /* it catches in a second and a half; after a jump of the view it simply burns */
    if(f.down<0){if(cut)f.lit=now-99;else if(f.k<.02&&burn>=.02&&now-f.lit>9)f.lit=now;burn*=sst(0,1.6,now-f.lit);}
    f.k=burn;f.b=burn*(1+.22*(n1(now*3.1,i+40)-.5)+.26*(n1(now*7.3,i+80)-.5)+.16*(n1(now*15.7,i+120)-.5));f.a=a;f.ax=lx;f.az=lz;if(burn>.01)S.lit++;
    lay(f,a,lx,lz,TIP[0],TIP[1]+.62*(f.tall-1),f.tip);lay(f,a,lx,lz,.2955,.9553,f.dir);lay(f,f.la,f.lx,f.lz,TIP[0],TIP[1]+.62*(f.tall-1),f.top);f.d=Math.hypot(f.x-e[0],f.y+.7-e[1],f.z-e[2]);}
  /* is there water where the lens would see its likeness, or a sandbar in between? Two of them are looked up in each picture (all, after a jump), the answer comes softly */
  for(let j=cut?N:2;j--;){const f=S.list[turn=(turn+1)%N],q=.75/Math.max(.8,e[1]-f.lev+.75);f.wet=f.y<f.lev-.012&&WG.mlBaseH(f.x+(e[0]-f.x)*q-WG.mlA.x,f.z+(e[2]-f.z)*q-WG.mlA.z)<-.005?1:0;}
  /* the farthest first */
  for(let i=0;i<N;i++){let j=i;const d=S.list[i].d;while(j&&S.list[order[j-1]].d<d){order[j]=order[j-1];j--;}order[j]=i;}
  const L=lv();let n=0,m=0,g=0;
  for(let i=0;i<N;i++){const f=S.list[order[i]];if(f.d>SEEN||f.k<.002&&!(f.down>=0&&now-f.down<5))continue;const k=n++*STEP;if(f.d<L.far)g++;
    dF[k]=f.x+f.tip[0]-RO[0];dF[k+1]=f.y+f.tip[1]-RO[1];dF[k+2]=f.z+f.tip[2]-RO[2];dF[k+3]=f.b;dF[k+4]=f.dir[0];dF[k+5]=f.dir[1];dF[k+6]=f.dir[2];dF[k+7]=f.seed;
    dF[k+8]=f.x+f.top[0]-RO[0];dF[k+9]=f.y+f.top[1]-RO[1];dF[k+10]=f.z+f.top[2]-RO[2];dF[k+11]=f.lev-RO[1];dF[k+12]=now-f.lit;dF[k+13]=f.down>=0&&now-f.down>.30?now-f.down-.30:-1;dF[k+14]=(f.down>=0?1:f.k)*sst(L.far,L.far*.6,f.d);dF[k+15]=f.k*sst(L.far*.55,L.far*.25,f.d);const w=sst(L.mir[0],L.mir[1],f.d);f.shown=cut?f.wet:f.shown+(f.wet-f.shown)*.12;dF[k+16]=w*f.shown;dF[k+17]=1-w;}
  for(let i=0;i<N;i++){const f=S.list[i];if(f.d>95)continue;const k=m++*12;dS[k]=f.x-RO[0];dS[k+1]=f.y-RO[1];dS[k+2]=f.z-RO[2];dS[k+3]=f.yaw;dS[k+4]=f.ax;dS[k+5]=f.az;dS[k+6]=f.a;dS[k+7]=f.tall;dS[k+8]=f.b;dS[k+9]=sst(95,60,f.d)*(1+.6*sst(8,40,f.d));}
  S.n=n;S.near=g;S.sticks=m;gl.bindBuffer(gl.ARRAY_BUFFER,bF);if(n)gl.bufferSubData(gl.ARRAY_BUFFER,0,dF,0,n*STEP);gl.bindBuffer(gl.ARRAY_BUFFER,bS);if(m)gl.bufferSubData(gl.ARRAY_BUFFER,0,dS,0,m*12);
  const r=L.puffs/LIFE,p=L.sparks/SLAG,sn=now*r,pn=now*p;uRate[0]=r;uRate[1]=p;uRate[2]=pn-Math.floor(pn);uT[0]=now%(PI2*100);uT[1]=sn-Math.floor(sn);uT[2]=Math.pow(44/L.puffs,.30);uT[3]=palmWind(APP.t);uNn[1]=L.puffs;uNo[0]=Math.floor(sn);uNo[1]=Math.floor(pn);}
const LAMPS=[0,1,2,3,4].map(()=>({pos:[0,0,0],r:REACH,col:[0,0,0],type:0}));
/* the nearest ones are true lamps, for the truck, the palms, the spray and the ground. Where that ends is as far off as the next one in line: so none goes on or off, each only fades */
function lamps(L,t){const u=R.U.uFl;if(!u)return;u[0]=u[1]=L.dyn.length;if(!S.on||!S.lit||showActive())return;const most=Math.min(lv().lamps,16-L.dyn.length);
  let n=0;for(let i=0;i<N;i++){const f=S.list[i];if(f.k<.01)continue;const d=Math.hypot(f.x-t.p[0],f.z-t.p[2]);if(d>90)continue;let j=n++;while(j&&dist[j-1]>d){dist[j]=dist[j-1];order[j]=order[j-1];j--;}dist[j]=d;order[j]=i;}
  const far=n>most?Math.min(80,dist[most]):80;
  for(let i=0;i<Math.min(n,most);i++){const f=S.list[order[i]],k=f.b*(1-sst(far*.62,far*.97,dist[i]))*LAMP;if(k<.01)continue;const w=f.seed*90+GAME.time;
    const q=LAMPS[i];q.pos[0]=f.x+f.tip[0]+.03*(n1(w*6.1,8)-.5)-RO[0];q.pos[1]=f.y+f.tip[1]+.06-RO[1];q.pos[2]=f.z+f.tip[2]+.03*(n1(w*7.7,9)-.5)-RO[2];
    q.col[0]=COL[0]*k;q.col[1]=COL[1]*k;q.col[2]=COL[2]*k;L.dyn.push(q);}
  u[1]=L.dyn.length;}
/* ---------- the painters ---------- */
function sticks(U,M){if(!S.sticks)return;G.use(PS);G.set(PS,U);G.uni(PS,'uM',M);G.uni(PS,'uCo',COL);gl.bindVertexArray(vaoS);gl.drawElementsInstanced(gl.TRIANGLES,nS,gl.UNSIGNED_SHORT,0,S.sticks);gl.bindVertexArray(null);GLC.n++;S.draws++;}
function fire(U,M,w,h,mir){const all=mir?1:2;G.use(PF);G.set(PF,U);G.uni(PF,'uM',M);G.uni(PF,'uCo',COL);G.uni(PF,'uRt',R.camBasis.r);G.uni(PF,'uUp',R.camBasis.up);uPix[0]=uIn[1]=w;uPix[1]=uIn[2]=h;uIn[0]=mir?1:0;G.uni(PF,'uPix',uPix);G.uni(PF,'uIn',uIn);G.uni(PF,'uT',uT);G.uni(PF,'uRate',uRate);G.uni(PF,'uPx',2/(Math.abs(U.uProj[5])*h));
  G.tex(PF,{uNoi:SHEET.pics().noise,uDepth:R.dT});uNn[0]=-all;G.uni(PF,'uN',uNn);G.uni(PF,'uNo',uNo);gl.bindVertexArray(vaoF);gl.drawArraysInstanced(gl.TRIANGLES,0,6*all,S.n);GLC.n++;S.draws++;}
const awake=()=>S.on&&S.ready&&!showActive()&&CAM.last&&GAME.car&&!DEVW.off.fx;
const it={
  prepare(R,s){S.draws=0;S.n=S.sticks=S.near=0;if(awake())update(s.cut);},
  /* (only in the nearest of the sun's maps, and there no thinner than its dots) */
  shadow(R,Pd,VP,kind,k){if(kind!=='sun'||k||!S.sticks||LAND.skip0||!awake())return;G.use(PD);G.uni(PD,'uM',VP);G.uni(PD,'uThick',Math.max(0,.75*2/(Math.hypot(VP[0],VP[4],VP[8])*(R.Q.csm||1024))-.012));
    gl.disable(gl.CULL_FACE);gl.bindVertexArray(vaoS);gl.drawElementsInstanced(gl.TRIANGLES,nS,gl.UNSIGNED_SHORT,0,S.sticks);gl.bindVertexArray(null);GLC.n++;S.draws++;G.use(Pd);},
  opaque(R,U){if(awake())sticks(U,U.uVP);},
  particles(R,U){if(!awake()||!S.n)return;gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.ONE,gl.ONE,gl.ZERO,gl.ONE);gl.disable(gl.CULL_FACE);gl.disable(gl.DEPTH_TEST);gl.disable(gl.SCISSOR_TEST);gl.depthMask(false);fire(U,U.uVPnj,R.W,R.H,false);
    if(S.near){/* (the near ones are the last in the list) */const L=lv(),n=S.near;gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);uNn[0]=0;G.uni(PF,'uN',uNn);point((S.n-n)*STEP*4);gl.drawArraysInstanced(gl.TRIANGLES,0,(L.puffs+L.sparks)*6,n);point(0);GLC.n++;S.draws++;}
    gl.bindVertexArray(null);gl.depthMask(true);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);}};
const point=o=>{gl.bindBuffer(gl.ARRAY_BUFFER,bF);for(let j=0;j<5;j++)gl.vertexAttribPointer(j,4,gl.FLOAT,false,80,o+j*16);};
/* upside down in the water: stakes and flames. The sheet asks that picture's fourth number how far off a thing is, so the flame writes its distance there */
function mirror(R,U,M,w,h){if(!awake())return;gl.enable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);sticks(U,M);if(!S.n)return;gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.ONE,gl.ONE,gl.ONE,gl.ZERO);gl.depthMask(false);fire(U,M,w,h,true);gl.bindVertexArray(null);gl.depthMask(true);gl.disable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);}
return Object.assign(S,{init,lamps,mirror,COL});})();
