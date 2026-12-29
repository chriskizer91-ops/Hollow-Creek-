//@SUN
/* ---- the film set's true light (studio/src/light.js). uFL: is it on, how many directions of the sky a dot asks in one sub picture, which ones, is this a picture on its own ---- */
uniform vec4 uFL;uniform float uFLi;/* a number that goes through 0 to 1 in even steps in a picture's sub pictures, in a mixed order, and the same in every picture */
uniform float uFLk;/* how much of the way since the sub picture before belongs to this one; 0: a picture that does not ask */
/* so many times as many directions are asked as elsewhere. One sub picture's light is only a share of the truth and may be below nothing; all of them together are right, if they fall on one another. On what runs past the
   lens they do not, each lies somewhere else in the picture: a door gap was a row of blue lines (the sky's own pink, less than nothing of it). So what runs is asked for the whole sky at once: film.glsl sets this by its speed */
float flMore=1.;
/* the close shadow map of this sub picture's point of the sun's disc: laid tightly round the truck (or what the lens is close to), and everything that stands between it and the sun is in it */
uniform mat4 uFLn;uniform vec4 uFLt;/* a dot of it in metres, how wide it is smoothed, how much nearer to the sun a place is taken */uniform highp sampler2DShadow uFLN;
float flSun(vec3 P,vec3 N,float rot){vec4 q=uFLn*vec4(P+N*uFLt.w,1.);vec3 p=q.xyz*.5+.5;if(any(lessThan(p.xy,vec2(.002)))||any(greaterThan(p.xy,vec2(.998))))return -1.;
  /* (a place far behind the map's end lies in the shadow of what is in it) */p.z=min(p.z,.99999)-uFLt.z;
  float c=cos(rot)*uFLt.y,s=sin(rot)*uFLt.y;return .25*(texture(uFLN,vec3(p.xy+vec2(c,s),p.z))+texture(uFLN,vec3(p.xy+vec2(-s,c),p.z))+texture(uFLN,vec3(p.xy-vec2(c,s),p.z))+texture(uFLN,vec3(p.xy+vec2(s,-c),p.z)));}
//@SKY
/* ---- light from the whole sky, and what the ground throws back. Once for a picture the truck is drawn as it is seen from 64 directions of the sky and 32 from below, small depth pictures
   side by side in one (uFLA), and what stands round it from the 64 (uFLB). A dot asks some of them in every sub picture, and in all of them together every one equally often: so nothing is
   left to chance and nothing flickers. What it asks: is something in the way towards there, somewhere in the cone this direction stands for ---- */
uniform vec4 uFLa,uFLb,uFLc,uFLg,uFLm;uniform mat4 uFLw,uFLq;uniform float uFLf;/* are there fine small pictures: 1 they go along with the truck, 2 they stand still, 0 there are none */uniform vec4 uFLd[96];uniform vec3 uFLl[64];/* uFLw: where a place of the truck was when they were drawn; uFLq: where it is on the truck itself */
uniform highp sampler2D uFLA,uFLB;uniform sampler2D uFLG;uniform samplerCube uFLE;
#ifndef FLPX
#define FLPX vec2(7.)
#endif
/* the way along D from P to the next thing over it, 0: nothing. j: that much to the side (metres). C: the middle of what is drawn and half its size, grid: how many small pictures side by side and one above the other */
float flHit(highp sampler2D T,vec4 C,vec2 grid,int k,vec3 D,vec3 q,vec3 j){vec3 r=normalize(vec3(D.z,0.,-D.x)),u=cross(D,r),a=q+j;vec2 p=vec2(dot(a,r),dot(a,u))/C.w;if(max(abs(p.x),abs(p.y))>.99)return 0.;
  float z=textureLod(T,(p*.5+.5+vec2(k&7,k>>3))/grid,0.).r;return z>=1.?0.:(.5-dot(q,D)/(2.*C.w)-z)*2.*C.w;}
/* is the way free: 1. e: the piece of the cone, as a slope to the side. Asked at a finger's, a hand's and a step's breadth and at a man's height, each time as far to the side as the cone is wide
   there, and whether what is found there reaches as high as the way has come (so nothing finds itself, not even in the flattest light) */
float flFree(highp sampler2D T,vec4 C,vec2 grid,int k,vec3 D,vec3 q,vec3 e,float s){float d=flHit(T,C,grid,k,D,q,e*.018*s);if(d>.015*s&&d<.07*s)return 0.;d=flHit(T,C,grid,k,D,q,e*.07*s);if(d>.062*s&&d<.27*s)return 0.;
  d=flHit(T,C,grid,k,D,q,e*.28*s);if(d>.26*s&&d<1.02*s)return 0.;d=flHit(T,C,grid,k,D,q,e*1.05*s);return d>s?0.:1.;}
/* when the lens is close to something: the same out of a third set (in uFLA beside the first), drawn only round what it sees, with dots of one or two millimetres. For what the big ones are too coarse for: the shade
   in the first few centimetres, round a bolt, in a seam, where a stone lies on the sand. */
float flFine(int k,vec3 D,vec3 P,vec3 N,vec3 e){float t=uFLc.w*.0052;vec4 C=vec4(0.,0.,0.,uFLc.w);vec3 q=P-uFLc.xyz+N*t*1.7,r=normalize(vec3(D.z,0.,-D.x)),u=cross(D,r);float qd=dot(q,D),h=uFLc.w+.25;if(abs(qd)>h-.02)return 1.;
  vec2 p0=vec2(dot(q,r),dot(q,u)),pe=vec2(dot(e,r),dot(e,u));for(int i=0;i<2;i++){vec2 p=(p0+pe*t*1.2)/uFLc.w;if(max(abs(p.x),abs(p.y))>.985)return 1.;
    float z=textureLod(uFLA,(p*.5+.5+vec2(8+(k&7),k>>3))/vec2(16.,12.),0.).r;if(z<1.){float d=(.5-qd/(2.*h)-z)*2.*h;if(d>t&&d<t*4.7)return 0.;}t*=4.2;}
  return 1.;}
vec3 flSide(vec3 D,vec2 h){float r=sqrt(h.x)*.19,a=h.y*6.2831853;vec3 x=normalize(vec3(D.z,0.,-D.x)),y=cross(D,x);return (x*cos(a)+y*sin(a))*r;}
/* four numbers for a dot in this sub picture: each goes evenly through 0 to 1 in all of them together. Where it begins is thrown for every dot by itself and anew for every picture, so that what is
   left over is a fine grain and no weave. (Which of the directions a sub picture asks is the same for all its dots, as every one of them gets its turn in the picture anyway: then neighbours read
   neighbouring places, and that is five times as fast as when each jumps about in a hundred megabytes. Only a picture by itself throws that too: h.w) */
float flH(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec4 flDice(){vec2 p=floor(FLPX)+floor(uFL.w*1999.);return vec4(fract(ign(FLPX,uFrame)+flH(p)),fract(ign(FLPX+vec2(37.,17.),uFrame+3)+flH(p+vec2(131.,71.))),fract(ign(FLPX+vec2(11.,71.),uFrame+11)+flH(p+vec2(311.,17.))),flH(p+vec2(53.,419.)));}
/* light that gets in although something is in the way: thrown back by the truck itself, coming through leaves */
const vec3 FL_TRUCK=vec3(.075,.072,.068),FL_LEAF=vec3(.19,.22,.11);
/* the sky's light on a place at P turned to N, as a white face there would send it on. open: the same with nothing in the way. d: how many directions */
/* (m need not be a whole number: 24 sub pictures ask 5 and a third each, now 5, now 6) */
ivec2 flSet(float m,int all,float w){if(uFL.w>.5){int k=int(m);return ivec2(int(w*float(all)/m)*k,k);}int b=int(uFL.z*m+.004);return ivec2(b,int((uFL.z+1.)*m+.004)-b);}
vec3 flSkyN(vec3 P,vec3 N,out vec3 open,float m){open=texture(uFLE,N).rgb;vec3 qa=(uFLw*vec4(P,1.)).xyz-uFLa.xyz,qb=P-uFLb.xyz;float la=dot(qa,qa),lb=dot(qb,qb),ka=1.-smoothstep(10.,17.,la/(uFLa.w*uFLa.w)),kb=uFLb.w>0.?1.-smoothstep(.64,1.,lb/(uFLb.w*uFLb.w)):0.;
  bool fine=uFLf>.5;vec3 pc=vec3(0.);if(fine){pc=uFLf>1.5?P:(uFLw*vec4(P,1.)).xyz;vec3 q=pc-uFLc.xyz;fine=dot(q,q)<uFLc.w*uFLc.w*2.;}
  if(ka<=0.&&kb<=0.&&!fine)return open;vec4 h=flDice();ivec2 b=flSet(m,64,h.w);vec3 lost=vec3(0.);
  for(int j=0;j<b.y;j++){int k=(b.x+j)&63;vec4 D=uFLd[k];float c=dot(N,D.xyz)*D.w;if(c<=0.)continue;vec2 g=fract(h.xy+vec2(.7548777,.5698403)*float(j));vec3 e=flSide(D.xyz,g),l=vec3(1.);
    if(ka>0.&&flFree(uFLA,uFLa,vec2(16.,12.),k,D.xyz,qa+N*.022,e,1.)<.5)l=mix(vec3(1.),FL_TRUCK,ka);
    else if(fine&&flFine(k,D.xyz,pc,N,e)<.5)l=uFLf>1.5?FL_LEAF:FL_TRUCK;
    else if(kb>0.&&flFree(uFLB,uFLb,vec2(8.),k,D.xyz,qb+N*.07,e,4.)<.5)l=mix(vec3(1.),FL_LEAF,kb);
    lost+=uFLl[k]*(1.-l)*c;}
  /* (one sub picture alone may come out below nothing: only all of them together are the light. So nobody may cut it off on its way there) */
  vec3 r=open-lost*(64./m);return uFL.w>.5?max(r,open*.03):r;}
vec3 flSky(vec3 P,vec3 N,out vec3 open){return flSkyN(P,N,open,min(uFL.y*flMore,64.));}
/* the ground's light as it is seen from P in the direction D (downwards), taken over a cone: from the picture of the ground round the truck (uFLG), with the truck's own shadow on it */
vec3 flFloor(vec3 P,vec3 D,float cone,vec3 far){float t=max(P.y-uFLg.w,.01)/max(-D.y,.015);vec2 u=(P.xz+D.xz*t-uFLg.xy)*uFLg.z+.5;float e=max(abs(u.x-.5),abs(u.y-.5));if(e>.5)return far;
  return mix(textureLod(uFLG,u,log2(max(cone*t*uFLg.z*float(textureSize(uFLG,0).x),1.))).rgb,far,smoothstep(.40,.5,e));}
/* what comes from below on a place turned to N. (Every direction is asked twice as often as one of the sky: a lit patch before the headlamps or a blue rut is a small, strong lamp) */
vec3 flGround(vec3 P,vec3 N){float f=.5-.5*N.y;if(f<.012)return vec3(0.);vec3 g0=textureLod(uFLG,vec2(.5),20.).rgb,s=g0*f,qa=(uFLw*vec4(P,1.)).xyz-uFLa.xyz;if(dot(qa,qa)>uFLa.w*uFLa.w*1.6)return s;bool fine=uFLf>.5&&uFLf<1.5;vec3 pc=qa+uFLa.xyz;if(fine){vec3 q=pc-uFLc.xyz;fine=dot(q,q)<uFLc.w*uFLc.w*2.;}
  vec4 h=flDice();float m=min(max(uFL.y,1.)*flMore,32.);ivec2 b=flSet(m,32,h.w);vec3 a=vec3(0.);
  for(int j=0;j<b.y;j++){int k=64+((b.x+j)&31);vec4 D=uFLd[k];float c=dot(N,D.xyz)*D.w;if(c<=0.)continue;vec2 g=fract(h.zx+vec2(.7548777,.5698403)*float(j));vec3 e=flSide(D.xyz,g)*1.35,G=flFloor(P,D.xyz,.5,g0);/* (taken as broad as the cone is, straight along its middle: beside a small bright spot, a rut that glows, a torch, a throw to the side meets it or misses it, and that is grain) */
    if(flFree(uFLA,uFLa,vec2(16.,12.),k,D.xyz,qa+N*.022,e,.8)<.5||fine&&flFine(k,D.xyz,pc,N,e)<.5)G*=FL_TRUCK*1.4;a+=(G-g0)*c;}
  s+=a*(32./m);return uFL.w>.5?max(s,vec3(0.)):s;}
/* 0 near by, 1 where nobody has asked what is in the way: there the painted shade stays */
float flFar(vec3 P){if(uFL.x<.5)return 1.;vec3 q=P-uFLb.xyz;return uFLb.w>0.?smoothstep(.64,1.,dot(q,q)/(uFLb.w*uFLb.w)):1.;}
/* both */
vec3 flAmb(vec3 P,vec3 N){vec3 o;return flSky(P,N,o)*uFLm.x+flGround(P,N);}
/* how much of the sky's light is left on the ground */
vec3 flOpenN(vec3 P,vec3 N,float m){if(uFL.x<.5)return vec3(1.);vec3 o,s=flSkyN(P,N,o,m);return s/max(o,vec3(1e-7));}
vec3 flOpen(vec3 P,vec3 N){return flOpenN(P,N,uFL.y);}
/* is the truck itself in the way of a mirrored line R that leaves P (N: the face it leaves), and how far away: 0 free. The small picture whose own line is nearest to that one is gone through along
   the line itself, in steps that grow; a thing counts as so thick as the next step is wide, and a hand more. (Moved about by a dot of the small pictures, or their steps would show) */
uniform highp usampler2D uFLI;
/* (a coat of lacquer over a rough ground asks twice for nearly the same line: whoever sets flShine to how rough the coat is gets the first answer again) */
float flShine=9.;vec4 flHad=vec4(0.,0.,0.,-1.);
float flWay(vec3 P,vec3 N,inout vec3 R,float rough){if(flShine<8.){rough=min(rough,flShine);if(flHad.w>=0.&&dot(flHad.xyz,R)>.996)return flHad.w;flHad=vec4(R,0.);}vec3 o3=vec3(0.);if(uFL.w<.5){vec4 h=flDice();o3=vec3(h.z,fract(h.x+h.z*3.),h.y)*2.-1.;float a=h.x*6.2831853,y=h.y*2.-1.;R=normalize(R+vec3(cos(a)*sqrt(1.-y*y),y,sin(a)*sqrt(1.-y*y))*(.008+rough*rough*.8));}
  vec3 q=(uFLw*vec4(P,1.)).xyz-uFLa.xyz+N*.022+o3*.012;if(dot(q,q)>uFLa.w*uFLa.w*1.4)return 0.;vec3 a=R/(abs(R.x)+abs(R.y)+abs(R.z));vec2 o=a.xz;if(a.y<0.)o=(1.-abs(o.yx))*vec2(o.x>=0.?1.:-1.,o.y>=0.?1.:-1.);
  int k=int(texelFetch(uFLI,ivec2(clamp((o*.5+.5)*64.,0.,63.)),0).r);vec3 D=uFLd[k].xyz,e=R/max(dot(R,D),.3)-D;
  float s=.04;for(int i=0;i<9;i++){float d=flHit(uFLA,uFLa,vec2(16.,12.),k,D,q,e*s);if(d>s*.92+.004&&d<s*1.5+.05){flHad.w=d;return d;}s*=1.5;}return 0.;}
/* a lamp at A (a tail lamp, a torch in the sand): 0 where the truck stands between it and P. The way there is walked in ten steps through the small picture that looks along it; what is passed from one
   step to the next is in the way. It ends a hand before the lamp, or the lamp's own housing would be */
float flLamp(vec3 P,vec3 N,vec3 A){if(uFL.x<.5)return 1.;vec3 q=(uFLw*vec4(P,1.)).xyz-uFLa.xyz+N*.022,R=(uFLw*vec4(A,1.)).xyz-uFLa.xyz-q;float far=length(R);R/=far;float b=dot(q,R),c=dot(q,q)-uFLa.w*uFLa.w,h=b*b-c;if(h<=0.)return 1.;
  h=sqrt(h);float t0=max(-b-h,0.),t1=min(h-b,far-.17);if(t1<=t0+.02)return 1.;vec3 a=R/(abs(R.x)+abs(R.y)+abs(R.z));vec2 o=a.xz;if(a.y<0.)o=(1.-abs(o.yx))*vec2(o.x>=0.?1.:-1.,o.y>=0.?1.:-1.);
  int k=int(texelFetch(uFLI,ivec2(clamp((o*.5+.5)*64.,0.,63.)),0).r);vec3 D=uFLd[k].xyz;float s=(t1-t0)*.1,u=fract(ign(FLPX,uFrame)+uFLi);
  for(int i=-1;i<10;i++){float t=i<0?0.:(float(i)+u)*s,e=i<0?u*s:min(s,t1-t0-t);float d=flHit(uFLA,uFLa,vec2(16.,12.),k,D,q+R*(t0+t),vec3(0.));if(d>.004&&d<e)return 0.;}return 1.;}
vec3 flShade(Surf s,vec3 A,vec3 c){return uFL.x>.5&&c.x+c.y+c.z>1e-7?c*flLamp(s.P,s.N,A):c;}
vec3 flDyn(Surf s){vec3 c=vec3(0);for(int i=0;i<uNDyn;i++){vec4 A=uDyn[i*3],B=uDyn[i*3+1],C=uDyn[i*3+2];c+=flShade(s,A.xyz,evalRec(s,A,B,C,vec4(C.w+.12,.03,0,0)));}return c;}
#define dynLights flDyn
float flSee(vec3 P,vec3 N,vec3 R,float rough){return flWay(P,N,R,rough)>0.?0.:1.;}
/* what is seen there: a piece of the truck, turned toward us, with the light of the sky and the ground on it (what is round it keeps half of that away), and of the sun where the close map lets it through.
   What it is made of goes by where it sits on the truck: black below the sills and on the roof, dark panes, cream paint between */
uniform vec3 uFLp;
vec3 flSelf(vec3 Q,vec3 R){vec3 l=(uFLq*vec4(Q,1.)).xyz,n=-R,c=mix(vec3(.026),uFLp,smoothstep(.70,.80,l.y)*(1.-smoothstep(.90,.96,abs(l.z))));c=mix(c,vec3(.022,.024,.026),smoothstep(1.30,1.36,l.y));c=mix(c,vec3(.055,.050,.045),smoothstep(1.86,1.94,l.y));
  vec3 L=mix(textureLod(uFLE,normalize(n+vec3(0.,.25,0.)),0.).rgb,textureLod(uFLG,vec2(.5),20.).rgb,.5-.5*n.y)*.5;float s=dot(n,uSunDir);if(s>0.){float h=flSun(Q-R*.03,n,0.);L+=uSunCol*(s*max(h,0.)*.3183);}return c*L;}
/* the whole mirrored line: what it meets of the truck, or else b */
vec3 flMirror(vec3 P,vec3 N,vec3 R,float rough,vec3 b){float d=flWay(P,N,R,rough);return d>0.?flSelf(P+R*d,R):b;}
