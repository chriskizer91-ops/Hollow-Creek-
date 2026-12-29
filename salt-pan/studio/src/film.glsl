/* ================= SALT PAN: THE FILM'S MODELS, THEIR FINISH =================
   Only for the film set. One shape program and one paint program for everything in studio/models (the truck is painted dot by dot after its shape is laid down, see GEO). All light comes through the land's own functions, called in one place
   (LIGHT, below): directAll or its parts, ambient, uProbe and skyDome. Relief that is not in the shape is worked out here in metres, never a repeated picture.
   Material numbers (uMat, one row each, 8 wide):  0 colour, kind   1 metal, rough, spec, coat   2 coatRough, flake, trans, thin   3 emit, lamp   4 relief: kind, size, depth, dust
   5 picture's layer or -1, relief picture's depth (m) or 0, own name (ID_..), 1: hands, they go with the wheel, or the blade of a leaf, it shivers   */
//@VS
layout(location=0) in vec3 aPos;layout(location=1) in vec2 aMV;layout(location=2) in vec2 aOct;layout(location=3) in vec2 aUV;layout(location=4) in vec2 aAE;
uniform mat4 uVP,uM;uniform vec3 uBo,uBs;uniform int uHow;uniform vec4 uA,uB,uC,uD,uW;uniform ivec4 uRow;
uniform highp sampler2D uMat,uPie;
#ifdef NUMBER
layout(location=5) in float aPc;uniform int uFirst;flat out int vId;   /* which piece of its part a corner belongs to: only its number is written */
#endif
#ifndef DEPTH
/* (few numbers go along with a corner: with millions of triangles they are what costs. The rest is worked out dot by dot) */
out vec3 vP;out vec3 vN;out vec3 vL;out vec2 vUV;out vec2 vAE;flat out vec2 vI;
#endif
vec3 oct(vec2 o){float y=1.-abs(o.x)-abs(o.y);if(y<0.)o=(1.-abs(o.yx))*vec2(o.x>=0.?1.:-1.,o.y>=0.?1.:-1.);return normalize(vec3(o.x,y,o.y));}
vec3 spin(vec3 p,vec3 k,float a){float c=cos(a),s=sin(a);return p*c+cross(k,p)*s+k*dot(k,p)*(1.-c);}
/* a trunk's middle line, as in src/palms.js: q = H, lean, S, q */
vec2 stemx(float h,vec4 q){float g=max(1.-h,0.);return vec2(q.y*(1.-pow(g+1e-5,q.w))*(.55+.45*h)+q.z*sin(h*5.34)*h*(1.-h)*1.6,h*q.x);}
vec3 form(vec3 p,inout vec3 n,vec4 A,vec4 B,vec4 W){
  if(uHow==0)return p;
  if(uHow==1){/* from eye to eye: the ends keep their shape, the middle gives */float m=p.x*A.z;p.x=m<A.x?m:m>A.z-A.y?A.w-(A.z-m):mix(A.x,A.w-A.y,(m-A.x)/(A.z-A.y-A.x));return p;}
  if(uHow==2){/* a coil: its middle line is pressed, the wire stays round */p.y=(p.y*A.x-aUV.y)*(A.y/A.x)+aUV.y;return p;}
  if(uHow==4){/* the driver's hands go with the wheel, the arms after them */
    if(texelFetch(uMat,ivec2(5,uRow.x+int(aMV.x+.5)),0).w<.5)return p;vec3 r=p-A.xyz;float b=dot(r,B.xyz),d=length(r-B.xyz*b),w=(1.-smoothstep(.215,.44,length(vec2(d,max(b,0.)*1.1))))*smoothstep(-.13,-.07,b);if(w<=0.)return p;
    n=spin(n,B.xyz,A.w*w);return A.xyz+spin(r,B.xyz,A.w*w);}
  ivec2 c=ivec2(int(aMV.y+.5),uRow.y);vec4 q=texelFetch(uPie,c,0);float t=W.y,w=W.x,by=aMV.y;
  if(uHow==5){/* a palm. A its foot in the world and the turn, B the game's own H, lean, S, q; uC crown's size against the model's, number, tilt, model's top; uD the model's H, lean, S, q */
    vec4 g=texelFetch(uPie,c+ivec2(0,1),0);float ca=cos(A.w),sa=sin(A.w),h=1.;bool cr=q.w>.5;vec3 o=p;
    if(!cr){h=clamp(p.y/uD.x,0.,1.);vec2 m=stemx(h,B),y=stemx(h,uD);p.x+=m.x-y.x;p.y+=m.y-y.y;}
    else{vec2 m=stemx(1.,B),y=stemx(1.,uD);vec3 r=vec3(p.x-y.x,p.y-y.y,p.z);
      if(q.w<1.5){/* a leaf nods about its foot, more toward its tip; its leaflets shiver */
        float di=fract(sin(by*12.9898+uC.y*78.233)*43758.547),T=min(length(p-q.xyz)/max(g.y,.3),1.15),k=T*(1.4-.4*T),x=t*(1.+.5*di)+by*3.3+uC.y*40.,f=.6*sin(x)+.4*sin(x*2.17+1.3);
        vec2 a=vec2(cos(g.x),sin(g.x)),wl=vec2(.83*ca-.56*sa,.83*sa+.56*ca);r.y+=k*(.21*f*(.4+w)-.22*w*dot(a,wl));r.xz+=k*(vec2(-a.y,a.x)*.17*f*(.4+w)+wl*w*.36);
        float e=aUV.y*aUV.y*texelFetch(uMat,ivec2(5,uRow.x+int(aMV.x+.5)),0).w;r+=n*e*(.010+.020*w)*sin(t*(5.3+2.*di)+by*7.+floor(aUV.x*8.)*2.4)*step(.3,T+e);}
      else if(q.w<3.5){vec3 z=p-q.xyz;float a=.025*(.3+w)*sin(t*1.7+by);r+=vec3(-z.y*a,z.x*a,-z.y*a*.6*sin(t*1.3+by*2.));}
      r.y+=uC.z*r.x;p=vec3(m.x,m.y,0.)+r*uC.x;}
    p.xz=vec2(ca*p.x+sa*p.z,-sa*p.x+ca*p.z);n.xz=vec2(ca*n.x+sa*n.z,-sa*n.x+ca*n.z);p.xz+=vec2(.83,.56)*(.16*w+.055*sin(t*.83+uC.y*30.)*(.5+w))*pow(h,1.8)*B.x*.09;return p+A.xyz;}
  if(uHow==6){/* a clump of reeds: every stem bends as an arc from its own foot. A foot and turn, B how far a truck has bent it (x,z), size */
    float ca=cos(A.w),sa=sin(A.w),h=max(q.w,.2);vec3 z=p-q.xyz;float s=clamp(z.y/h,0.,1.4),x=dot(A.xz+p.xz,vec2(.83,.56)),di=fract(by*.6180),f=x*.42-t*1.55+uC.y*1.7;
    vec2 g=vec2(.83,.56)*w*(.10+.13*sin(f)+.05*sin(f*2.3+1.))+vec2(sin(t*(2.1+di*1.6)+di*40.),cos(t*(1.7+di)+di*23.))*.030*(.4+w);
    vec2 b=g*1.7+B.xy;float l=length(b);p.xz=vec2(ca*p.x+sa*p.z,-sa*p.x+ca*p.z);n.xz=vec2(ca*n.x+sa*n.z,-sa*n.x+ca*n.z);
    if(l>1e-4&&z.y>0.){float L=z.y,a=l*s;vec2 d=b/l;float X=a<.01?a*.5*L:(1.-cos(a))/a*L,Y=a<.01?L:sin(a)/a*L;p.xz+=d*X;p.y+=Y-L;}
    p+=n*aUV.y*aUV.y*texelFetch(uMat,ivec2(5,uRow.x+int(aMV.x+.5)),0).w*.004*(.4+w)*sin(t*6.+by*5.+floor(aUV.x*8.));return p*B.z+A.xyz;}
  if(uHow==7){/* mangrove: every spray turns stiffly about its own foot */
    float ca=cos(A.w),sa=sin(A.w);if(q.w>.5){vec3 z=p-q.xyz;vec3 a=vec3(sin(t*1.9+by*1.7),.5*sin(t*1.3+by),sin(t*2.3+by*2.9))*.035*(.35+w);p+=cross(a,z)+vec3(.02,0.,.012)*w*length(z);}
    p.xz=vec2(ca*p.x+sa*p.z,-sa*p.x+ca*p.z);n.xz=vec2(ca*n.x+sa*n.z,-sa*n.x+ca*n.z);return p*B.z+A.xyz;}
  return p;}
/* the tyre on the ground: A the plane it stands on, B its middle and how far it gives, uC the axle outward and its radius. What would be under the ground is pressed up to it, the wall bulges there */
vec3 press(vec3 w,inout vec3 n,vec4 A,vec4 B){
  vec3 r=w-B.xyz;float z=dot(r,uC.xyz),D=dot(A.xyz,B.xyz)+A.w;vec3 q=r-uC.xyz*z;float R=length(q),c=-dot(q,A.xyz)/max(R,.01);if(c<.2||B.w<=0.)return w;
  float x=uC.w-D/c,p=.5*(x+sqrt(x*x+3e-6))*c,k=smoothstep(.215,.445,R);w+=A.xyz*p*k;
  float th=acos(min(c,1.)),b=min(B.w,.045)*.95*exp(-th*th/.20)*smoothstep(.225,.30,R)*smoothstep(.465,.37,R);w+=uC.xyz*sign(z)*b;return w;}
void main(){
  vec3 p=uBo+aPos*uBs,n=oct(aOct);vec4 w=uM*vec4(form(p,n,uA,uB,uW),1.);
#ifdef DEPTH
  if(uHow==3)w.xyz=press(w.xyz,n,uA,uB);gl_Position=uVP*w;
#ifdef NUMBER
  vId=uFirst+int(aPc+.5);
#endif
#else
  n=mat3(uM)*n;if(uHow==3)w.xyz=press(w.xyz,n,uA,uB);
  vP=w.xyz;vN=n;vL=p;vUV=aUV;vAE=aAE;vI=vec2(float(uRow.x)+aMV.x,aMV.y/255.);gl_Position=uVP*w;
#endif
}
//@GEO
/* ---------- the truck is painted in two steps ----------
   Its pieces have more triangles than the picture has dots, and a dot would be painted for each of them. So first only what is where is written down (place, the piece's own place, the way it faces,
   uv, material), and then every dot is painted once */
uniform int uItem;in vec3 vP;in vec3 vN;in vec3 vL;in vec2 vUV;in vec2 vAE;flat in vec2 vI;
layout(location=0) out vec4 g0;layout(location=1) out vec4 g1;layout(location=2) out vec4 g2;
void main(){vec3 n=normalize(vN),u=dFdx(n),v=dFdy(n);/* (and how much it turns within the dot: the rounding of a door's edge is thinner than one, and the sun would flash from it now here, now there) */
  float t=floor(sqrt(min(.25*(dot(u,u)+dot(v,v)),.25))*252.+.5);if(!gl_FrontFacing)n=-n;n/=abs(n.x)+abs(n.y)+abs(n.z);vec2 o=n.xz;if(n.y<0.)o=(1.-abs(o.yx))*vec2(o.x>=0.?1.:-1.,o.y>=0.?1.:-1.);
#ifdef LEAVES
  /* (of plants there may be thousands: their number needs the room. With the normal goes how wide a dot is on their picture) */
  t=0.;u=vec3(dFdx(vUV),0.);v=vec3(dFdy(vUV),0.);o.x+=4.*clamp(floor(4.*log2(max(max(dot(u,u),dot(v,v)),1e-14))+192.5),1.,255.);
#endif
  g0=vec4(vP,t*65536.+float(uItem)*512.+floor(vI.x+.5)+1.);vec3 a=floor(clamp(vec3(vAE,vI.y),0.,1.)*255.+.5);g1=vec4(vL,a.x+a.y*256.+a.z*65536.);g2=vec4(o,vUV);}
//@FS
uniform highp sampler2D uMat;uniform highp sampler2DArray uPic;uniform samplerCube uProbe;uniform float uProbeLod;uniform mat4 uTrk,uPrevT;   /* (uVPnj and uPrevVP are among the land's own) */
uniform vec4 uPatFL,uPatFR,uPatRL,uPatRR,uPatTread,uCoatGl;uniform vec3 uCoatGc;   /* the game's own mud: weight, wet, clay less peat, sand; the blue in it, wheel by wheel */
/* uFloor the truck's middle and the ground under it; uFloorPx a dot's width a metre away; uSalt dust, drops, wiped, how much nearer the wheels it hangs (below 0: it is in the cabin) */
uniform vec4 uFloor,uAmbM;uniform float uLampK[8],uGlowK,uDrawFar,uFloorPx;uniform vec3 uDice;
#ifdef DEFER
/* what the first step has written; uIt: a row for each piece: its turn (w: how it moved, what it is, which wheel or -1), its matrix of the moment before (rows) */
uniform highp sampler2D uG0,uG1,uG2,uIt;uniform vec4 uSalt0;uniform int uWheel;vec3 vP,vN,vL;vec2 vUV,vAE,vI;int uGrp,uMove;vec4 uSalt;mat3 uMr;vec4 itP[3];
#define PREV(l) vec4(dot(itP[0],l),dot(itP[1],l),dot(itP[2],l),1.)
#ifdef PICS
#define LAMPK(i) itP[0].x
#else
#define LAMPK(i) uLampK[i]
#endif
vec3 octD(vec2 o){float y=1.-abs(o.x)-abs(o.y);if(y<0.)o=(1.-abs(o.yx))*vec2(o.x>=0.?1.:-1.,o.y>=0.?1.:-1.);return normalize(vec3(o.x,y,o.y));}
#else
uniform mat4 uM,uPrevM;uniform int uGrp,uMove;uniform vec4 uSalt;in vec3 vP;in vec3 vN;in vec3 vL;in vec2 vUV;in vec2 vAE;flat in vec2 vI;
#define uMr mat3(uM)
#define PREV(l) (uPrevM*(l))
#define LAMPK(i) uLampK[i]
#endif
vec3 gX,gY,gNx,gNy;vec2 gUx,gUy;float gTurn=0.,gWide=-24.;vec2 gE=vec2(1.);   /* what changes from dot to dot (place, the way it faces, uv); gE 0: the neighbour beside it, above it belongs to something else */
vec3 vT;   /* vT: the same place in the truck */
layout(location=0) out vec4 oCol;layout(location=1) out vec4 oNrm;layout(location=2) out vec2 oVel;
#define sat(x) clamp(x,0.,1.)
#define GR_TRUCK 1
#define GR_TYRE 2
#define GR_PLANT 3
/* ---------- noise ---------- */
float pmH(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float pmN(vec2 p){vec2 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(pmH(i),pmH(i+vec2(1,0)),u.x),mix(pmH(i+vec2(0,1)),pmH(i+vec2(1,1)),u.x),u.y);}
float pmG(vec2 p){vec2 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);vec4 a=6.2831853*vec4(pmH(i),pmH(i+vec2(1,0)),pmH(i+vec2(0,1)),pmH(i+vec2(1,1))),c=cos(a),s=sin(a);
  return .5+.75*mix(mix(c.x*f.x+s.x*f.y,c.y*(f.x-1.)+s.y*f.y,u.x),mix(c.z*f.x+s.z*(f.y-1.),c.w*(f.x-1.)+s.w*(f.y-1.),u.x),u.y);}
float n3(vec3 p){vec3 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z);}
/* nearest and second nearest of points shaken about a grid */
vec2 cells(vec2 p){vec2 i=floor(p),f=p-i;vec2 d=vec2(9.);for(int b=-1;b<=1;b++)for(int a=-1;a<=1;a++){vec2 g=vec2(a,b),o=g+.15+.7*vec2(pmH(i+g),pmH(i+g+37.7))-f;float l=dot(o,o);if(l<d.x)d=vec2(l,d.x);else if(l<d.y)d.y=l;}return sqrt(d);}
/* ---------- small relief: a height 0..1 over a sheet, q in sizes ---------- */
float relief(int k,vec2 q){
  if(k==1)return pmN(q*1.3)*.6+pmN(q*2.9+7.)*.4;                                       /* grain */
  if(k==2){vec2 c=cells(q*.9+.35*vec2(pmN(q*.7),pmN(q*.7+9.)));return smoothstep(.02,.45,c.y-c.x)*(.80+.2*pmN(q*3.));}   /* a skin: little cushions with creases between */
  if(k==3)return pmG(q*.8)*.65+pmN(q*2.3+3.)*.35;                                      /* cast */
  if(k==4)return pmN(q*vec2(.10,2.6))*.6+pmN(q*vec2(.21,6.1)+5.)*.4;                    /* brushed along */
  if(k==5){vec2 g=q*.5,i=floor(g),f=fract(g)-.5;float o=mod(i.x+i.y,2.);vec2 a=o<.5?f:f.yx;float th=sqrt(max(0.,1.-a.y*a.y*4.))*(.55+.45*cos(a.x*3.14159));return th*(.86+.14*pmN(vec2(a.y*9.+i.x*3.,a.x*2.+i.y*5.)));}   /* woven: over and under */
  if(k==6)return pmG(q*.75)*.7+pmG(q*1.7+11.)*.3;                                      /* orange peel */
  return pmN(q*vec2(.12,1.9))*.6+pmN(q*vec2(.3,4.7)+3.)*.4;}                            /* fibre */
/* ---------- MUD: how thick, a veil, how high, a number for its colour. p the truck's own place, l how it faces, f metres to a dot, k how much (from src/truck.glsl of the laptop version) ---------- */
vec2 pmC(vec2 p,float n,float st,float sm,float e){if(n<.004)return vec2(0.);if(sm<.35){p+=vec2(pmN(p*1.5+3.),pmN(p*1.5+31.))*.40-.20;e+=(pmN(p*4.3)-.5)*1.1+(pmN(p*9.1+5.)-.5)*.6;}
  vec2 c=floor(p),f=p-c,o=vec2(0.);sm=max(sm,.02);
  for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 g=vec2(i,j),id=c+g;float u=pmH(id);if(u>n)continue;float v=pmH(id+19.7),w=pmH(id+7.1),z=pmH(id+41.3);
    vec2 d=g+.2+.6*vec2(v,w)-f;d.x*=d.x>0.?1./st:1.6/st;float R=(.05+.40*z*z*z*z)*smoothstep(0.,.30,n-u+.03),l=length(d)+e*R,a=1.-smoothstep(R-sm,R+sm,l);o=max(o,vec2(a,a*R*sqrt(max(0.,1.-l*l/(R*R+1e-5)))));}
  return o;}
/* (a little is only dust, a lot covers) */
float mudK(float k){return smoothstep(.04,.45,k);}
vec2 sheet(vec3 p,vec3 a){return a.z>.6?p.xy+vec2(p.z>0.?0.:31.,0.):a.x>.6?p.zy+vec2(p.x>0.?57.:77.,3.):p.xz+vec2(0.,113.);}
/* water that has run down through the dirt: x how clean it has washed, y the rim it pushed aside. Every run its own way: it wanders, leans back with the drive, thins out upward and ends in a drop */
vec2 runs(vec2 q,float fp){vec2 o=vec2(0.);for(int i=0;i<2;i++){float f=i==0?21.:43.,x=(q.x-.11*q.y+.020*(pmN(vec2(q.x*5.+float(i)*9.,q.y*6.5))-.5)+.007*(pmN(q*vec2(17.,31.))-.5))*f,c=floor(x),u=pmH(vec2(c,3.+float(i))),v=pmH(vec2(c,17.+float(i)));if(u>.40)continue;
    float y=q.y+v*3.1,l=.06+.42*v*v,e=mod(y,.62),n=pmN(vec2(c*7.3,y*38.)),w=(i==0?.0052:.0028)*(.45+.9*n)*mix(1.,.35,sat(e/l)),d=abs((x-c-.5)/f+(u-.2)*.4/f),b=length(vec2(d,(e-.007)*.7)),t=smoothstep(l,l*.55,e)*step(.007,e),a=max(w,fp*.7);
    float k=max((1.-smoothstep(a*.55,a*1.15,d))*t,1.-smoothstep(w*.7,w*1.35,b));o.x=max(o.x,k*(.55+.45*n)*min(1.,w/a));o.y=max(o.y,(1.-smoothstep(a*1.1,a*2.1,d))*t);}return vec2(o.x,o.y*(1.-o.x));}
/* (a rim turns: how high it stands over the sills is the same all round it, or its lower half would be muddy and go up with it) */float mudY=-9.;
vec4 lnMud(vec3 p,vec3 nl,float fp,float k){vec3 a=abs(nl);float fine=1.-smoothstep(.006,.02,fp);vec2 q=sheet(p,a);
  float n1=pmN(q*2.1),n2=pmN(q*6.7+9.),n3_=pmG(q*(a.y>.6?vec2(24.):vec2(27.,17.))+n2*1.5),n4=fine>0.?pmG(q*79.+n1*4.):.5,y=mudY>-8.?mudY:p.y;vec2 cf=p.xy-vec2(1.53,.49),cr=p.xy-vec2(-1.36,.49);float ar=min(length(cf),length(cr)),A=smoothstep(1.02,.62,ar);
  float fh=smoothstep(.0045,.0012,fp),th=0.,veil=0.,h=0.,rag=(n3_-.5)*.9+(n4-.5)*.5,lmp=.12+1.1*smoothstep(.38,.74,pmN(q*3.7+61.));vec2 c;
  if(a.z>.6||a.y<=.6&&a.x<=.6){
    float L=.27+.32*k+.50*k*k,W=0.,S=0.,cl=0.,ch=0.;
    for(int i=0;i<2;i++){vec2 v=i==0?cf:cr;float r=length(v),b=atan(v.y,-v.x)+.16*max(r-.5,0.)*max(r-.5,0.),w=exp(-max(r-.55,0.)/(.16+.80*k))*smoothstep(-.42,-.02,b)*(1.-smoothstep(.55+.5*k,1.25+.75*k,b))*smoothstep(.40,.60,r);if(w<.02)continue;
      float lr=log(max(r,.1)),s=pmN(vec2(lr*2.6,b*21.))*.6+pmN(vec2(lr*6.,b*53.)+7.)*.4;W=max(W,w);S=max(S,s*w);
      float e=(n3_-.5)*.9;c=pmC(vec2(lr*6.5,b*11.)+float(i)*37.,w*(.06+.60*k),1.6,fp/r*11.,e);cl=max(cl,c.x);ch=max(ch,c.y*r*.09);c=pmC(vec2(lr*17.,b*30.)+float(i)*17.,w*(.20+1.15*k),1.9,fp/r*30.,e);cl=max(cl,c.x);ch=max(ch,c.y*r*.033);
      if(fine>0.){c=pmC(vec2(lr*44.,b*74.),w*(.4+1.4*k),1.5,fp/r*74.,0.);cl=max(cl,c.x*fine);ch=max(ch,c.y*r*.013);}}
    float f=(L-y)*2.7+A*(.55+.9*k)*smoothstep(1.15,.9,y)+(n1-.5)*1.05+(n2-.5)*.75+rag*.30+(S-.25*W)*1.7*k;th=smoothstep(.02,.34,f)*mudK(k);veil=smoothstep(-1.7,.25,f)*(.35+.65*n2)*.8+1.35*S+.5*W*W;
    float up=smoothstep(.45+1.35*k,.35+.35*k,y);c=pmC(q*vec2(13.,15.),up*(.10+.34*k),1.25,fp*14.,(n3_-.5)*.8);cl=max(cl,c.x);ch=max(ch,c.y*.07);if(fine>0.){c=pmC(q*57.,up*(.18+.8*k),1.,fp*57.,0.);cl=max(cl,c.x*fine);ch=max(ch,c.y*.017);}
    h=max(ch*.33*fh,smoothstep(.0,1.1,f)*(.004+.008*n2+.0062*n3_*lmp+.0018*n4*fh*lmp));th=max(th,cl);
    vec2 rv=runs(q,fp);veil*=1.-.60*rv.x+.28*rv.y;}
  else if(a.x>.6){bool bk=nl.x<0.;
    float L=bk?.34+.50*k+.62*k*k:.32+.40*k+.12*k*k,f=(L-y)*(bk?1.9:2.6)+(n1-.5)*1.1+(n2-.5)*.8+rag*.35;th=smoothstep(.05,.42,f)*mudK(k);veil=smoothstep(bk?-1.7:-1.2,.3,f)*(.35+.65*n2)*(bk?1.:.8);
    float up=smoothstep((bk?.8:.55)+1.5*k,.5+.3*k,y);c=pmC(q*11.,up*(.10+.42*k),1.2,fp*11.,(n3_-.5)*.9);float cl=c.x,ch=c.y*.09;c=pmC(q*33.,up*(.12+.6*k),1.1,fp*33.,(n4-.5)*.5);cl=max(cl,c.x);ch=max(ch,c.y*.03);h=max(ch*.33*fh,smoothstep(.0,1.1,f)*(.004+.008*n2+.006*n3_*lmp));th=max(th,cl);
    vec2 rv=runs(vec2(q.x+.11*q.y,q.y),fp);veil*=1.-.65*rv.x+.28*rv.y;th*=1.-.45*rv.x*smoothstep(.9,1.2,y);}
  else{float f=(.62+.62*k-y)*2.4+(n1-.5)*1.2+(n2-.5)*.9+rag*.4;if(nl.y<0.)f=(.55+.7*k-y)*2.4+(n1-.5)*.8+(n2-.5)*.6;th=smoothstep(.0,.35,f)*mudK(k);veil=smoothstep(-1.6,.3,f)*(.3+.7*n2)*.9;
    float up=mix(1.,.45,smoothstep(1.2,2.0,y))*(1.-.35*smoothstep(.9,-.6,p.x)*step(1.2,y));c=pmC(q*12.,up*(.03+.30*k*k+.08*k),1.3,fp*12.,(n3_-.5)*.9);float cl=c.x,ch=c.y*.08;c=pmC(q*38.,up*(.05+.62*k),1.2,fp*38.,0.);cl=max(cl,c.x);ch=max(ch,c.y*.026);h=max(ch*.33*fh,smoothstep(.0,1.1,f)*(.004+.007*n2+.005*n3_*lmp));th=max(th,cl);veil=max(veil,.35*k*n2*up);}
  veil=sat(veil);if(fine>0.){vec2 qw=q+.0026*vec2(pmN(q*240.+5.),pmN(q*240.+15.));float g=pmG(qw*160.)*.55+pmG(qw*370.+7.)*.45;if(fp<.0008)g=mix(g,pmG(qw*900.),.35);veil=mix(veil,veil*.62+.60*smoothstep(1.-veil,1.42-veil,g+.24),fine*smoothstep(.0030,.0010,fp));}return vec4(th,sat(veil)*smoothstep(0.,.6,k),h,n1*.45+n2*.35+n3_*.2);}
vec4 lnMudTyre(vec3 p,vec3 nl,float fp,float k){float r=length(p.xy),s=sign(p.z)*9.;vec2 pt=p.xy+p.z*vec2(.6,.8);float n1=pmN(pt*6.5+s),n2=pmN(pt*25.+s),n3_=pmG(pt*30.+s+n2),fl=smoothstep(.75,.45,abs(nl.z));
  float gv=smoothstep(.0,.012,.444+.030*k+.012*(n2-.5)+.006*(n3_-.5)-r),wall=smoothstep(.0,.30,k*1.25+(r-.45)*mix(9.,3.2,k)+(n1-.5)*.8+(n2-.5)*.6+(n3_-.5)*.25),th=sat(mix(wall,max(gv,.55*wall*n2*k),fl*step(.40,r)))*mudK(k);
  vec2 c=pmC(pt*18.+s,.15+.6*k,1.,fp*18.,(n3_-.5)*.8);th=max(th,c.x*sat(k*3.)*(1.-fl));return vec4(th,sat(.7*n1*n1+.25*n2-.05)*smoothstep(0.,.6,k),th*(.003+.005*n2+.002*n3_)+c.y*.012,n1*.45+n2*.3+n3_*.25);}
/* water on the paint and on the glass: beads, and on upright sheets here and there one that has run and left its track */
float lnDrops(vec3 p,vec3 nl,float fp,float w){float f=1.-smoothstep(.0010,.0032,fp);if(f<=0.||w<.03)return 0.;vec3 a=abs(nl);vec2 q=sheet(p,a);
  vec2 c=pmC(q*vec2(71.,60.)+3.,w*.42,1.,fp*64.,(pmN(q*170.)-.5)*.35);float h=c.y*.0075;c=pmC(q*149.+11.,w*.75,1.,fp*149.,0.);h=max(h,c.y*.0036);
  if(a.y<.6){float x=q.x*23.+.30*sin(q.y*11.+q.x*4.)+.14*sin(q.y*37.+q.x*9.),i=floor(x),d=(fract(x)-.5)/23.,u=pmH(vec2(i,3.));if(u<w*.7){float y=q.y-floor(q.y/.61+u*9.)*.61+u*5.49,e=mod(q.y+u*7.,.61),l=.10+.36*pmH(vec2(i,17.)),wd=.0011+.0012*u,t=1.-smoothstep(l*.7,l,e);
    float tr=max(0.,1.-d*d/(wd*wd))*t*step(.004,e)*(.35+.65*pmN(vec2(i*3.,e*90.)));vec2 b=vec2(d,(e-.004)*.8);float hd=max(0.,1.-dot(b,b)/(.0034*.0034));h=max(h,max(tr*.0008,sqrt(hd)*.0021));}}
  return h*f;}
/* a height in metres, given at the dots, bends the way the surface looks */
vec3 bent(vec3 N,float h,float lim){if(gE.x+gE.y<.5)return N;vec3 a=gE.x>.5?dFdx(vP):gX,b=gE.y>.5?dFdy(vP):gY,r1=cross(b,N),r2=cross(N,a);float d=dot(a,r1);vec3 g=(dFdx(h)*gE.x*r1+dFdy(h)*gE.y*r2)*sign(d)/max(abs(d),1e-12);return normalize(N-g*inversesqrt(1.+dot(g,g)/(lim*lim)));}
/* what mud is made of when the lens is at it: lumps, crumbs, grains (metres). It is measured three times beside each other, so that nothing shows of the dots' own grid */
float crumb(vec2 q,float fp){float a=1.-smoothstep(.004,.013,fp),b=1.-smoothstep(.0014,.0048,fp),c=1.-smoothstep(.0005,.0017,fp),h=0.;if(a>0.)h+=a*.0030*pmG(q*61.+3.*pmN(q*23.));if(b>0.)h+=b*.0011*pmG(q*173.+11.);if(c>0.)h+=c*(.00042*pmN(q*610.)+.00016*pmN(q*1370.));return h;}
vec3 crumbs(vec3 p,vec3 a,mat3 W,vec3 N,float fp,float k,out float h){vec2 q=sheet(p,a);vec3 T=a.z>.6?W[0]:a.x>.6?W[2]:W[0],B=a.z>.6?W[1]:a.x>.6?W[1]:W[2];float e=max(.0005,fp*.8);h=crumb(q,fp);vec3 g=T*(crumb(q+vec2(e,0.),fp)-h)+B*(crumb(q+vec2(0.,e),fp)-h);g/=e;return normalize(N-k*(g-N*dot(g,N)));}
/* ================= LIGHT: everything that comes from the land's own light is called here and nowhere else ================= */
/* light from all round, by the way a place faces: the land's ambient(), mixed with what the pictures round the truck see that way (uAmbM.x), times uAmbM.y */
#ifdef TRUELIGHT
#define TL (uFL.x>.5)
#else
#define TL false
#endif
vec3 fmAmb(Surf s){
#ifdef TRUELIGHT
  if(TL){vec3 a=flAmb(s.P,s.N)*s.diff*mix(.45,1.,s.ao);return uGrp==GR_PLANT?a:a*uFLm.y*mix(1.+uFLm.z,1.,sat(lum(s.diff)*4.));}
#endif
  vec3 a=ambient(s);if(uAmbM.x>0.)a=mix(a,textureLod(uProbe,normalize(s.N+vec3(0.,.25,0.)),uProbeLod-.5).rgb*s.diff*s.ao,uAmbM.x);return a*uAmbM.y;}
/* sun, lamps, headlights. off: how far toward the sun the shadow is looked up (thin leaves must not lie in their own) */
float fmMost=14.;
vec3 fmSun(Surf s,float dist,float off,out float sh){sh=0.;vec3 c=vec3(0.);if(dot(uSunCol,uSunCol)>1e-6){vec3 n=s.N;if(TL){/* (its true face, and no step toward the sun but for leaves: that map is fine enough) */vec3 g=cross(gX,gY);float l=dot(g,g);if(l>1e-20)n=g*inversesqrt(l)*(dot(g,uSunDir)<0.?-1.:1.);off*=uGrp==GR_PLANT?.35:0.;}if(uGrp==GR_PLANT)off+=uSalt.w;/* (what lies on the sand stands that much nearer to the sun in the maps: see plantDraw) */
  sh=sunShadow(s.P+uSunDir*off,n,dist,gl_FragCoord.xy);if(sh>0.){c=brdfL(s,uSunDir,uSunCol*sh,uSunSoft);/* (one glint in one sub picture must not outshine all the others together) */c*=min(1.,fmMost*lum(uSunCol)*sh/max(lum(c),1e-9));}}return c;}
vec3 fmLamps(Surf s){/* (the truck stands behind its own headlamps: only the winch and the bar reach into their light, from the side) */float k=uGrp==GR_TRUCK||uGrp==GR_TYRE?.10*smoothstep(2.42,2.62,vT.x):1.;return k>0.?dynLights(s)+headlights(s)*k:dynLights(s);}
#if defined(DEFER) && defined(TRUESELF) && !defined(PICS)
/* A line that leaves the rim of an edge runs past it into what lies behind: the gap between two doors, the shade over a sill. The small pictures (flWay) know the truck from outside only: a line that enters it at the
   edge comes out of it again on the far side, into the bright sky, and as a rim is nearly a whole mirror every fold of the body was a string of light dots. But what lies right behind an edge is in the picture itself:
   four steps along the line, and where something of the truck stands just before it, seen from the lens, it has gone in there (what stands much further before it, a bar of the rack, only hides it; and a sheet that falls away from the line, a bonnet seen along its top, is not in its way: only what rises before it is). A gap is dark; what lies further off (the pillar behind a mirror) is seen as it is */
vec3 fmPast(vec3 P,vec3 N,vec3 R,float rough,vec3 b){if(dot(R,P-uCam)>0.){vec2 z=vec2(textureSize(uG0,0));vec4 c=uVPnj*vec4(P,1.);float t=.012;
    for(int i=0;i<4;i++){vec3 Q=P+R*t;vec4 q=uVPnj*vec4(Q,1.);if(q.w<.02)break;vec2 d=gl_FragCoord.xy+(q.xy/q.w-c.xy/c.w)*.5*z;if(any(lessThan(d,vec2(0.)))||any(greaterThanEqual(d,z)))break;
      vec4 g=texelFetch(uG0,ivec2(d),0);vec3 w=g.xyz-P;float in_=length(Q-uCam)-length(g.xyz-uCam);if(g.w>.5&&in_>.003+t*.05&&in_<.03+t*1.3&&dot(w,N)>.001+.2*length(w))return flSelf(g.xyz,R)*mix(.3,1.,smoothstep(.01,.25,t));t*=3.2;}}
  return flMirror(P,N,R,rough,b);}
#elif defined(TRUESELF)
#define fmPast flMirror
#endif
/* what a shiny place sees in direction R: the sky itself where nothing stands before it, else the six small pictures; below, the floor where the line really meets it */
vec3 fmNg=vec3(0.,1.,0.);
vec3 fmEnv(vec3 R,vec3 P,float rough){
#ifdef TRUELIGHT
  if(TL){vec3 b;if(R.y<-.012){float t=min((P.y-uFLg.w)/-R.y,400.);b=flFloor(P,R,rough*rough*2.+.004,textureLod(uProbe,normalize(P+R*t-uFloor.xyz+vec3(0.,1e-3,0.)),rough*uProbeLod).rgb);}else b=textureLod(uProbe,R,rough*uProbeLod).rgb;
    return uGrp==GR_PLANT?b:
#ifdef TRUESELF
      fmPast(P,fmNg,R,rough,b);}
#else
      flSee(P,fmNg,R,rough)>.5?b:mix(textureLod(uFLE,fmNg,0.).rgb,textureLod(uFLG,vec2(.5),20.).rgb,.5-.5*fmNg.y)*.10;}
#endif
#endif
  vec3 d=R;float oc=1.;if(R.y<-.015&&uGrp!=GR_PLANT){float t=min((P.y-uFloor.w)/-R.y,90.);vec3 h=P+R*t;d=normalize(h-uFloor.xyz+vec3(0.,1e-3,0.));oc=carOcc(vec3(h.x,uFloor.w+.04,h.z));}
  float lo=rough*uProbeLod;vec3 b=textureLod(uProbe,d,lo).rgb*mix(.18,1.,oc);float k=smoothstep(-.01,.03,R.y)*(1.-smoothstep(.16,.36,rough));
  if(k>0.){vec3 f=skyDome(R,rough*7.+max(rough-.12,0.)*9.),g=skyDome(R,4.+rough*4.);float o=lum(textureLod(uProbe,d,max(lo,1.)).rgb)/max(lum(g),1e-6);k*=smoothstep(.35,.62,o);b=mix(b,f,k);}return b;}
/* a line that leaves a tyre low over the rubber runs into the next lug: how much gets out between them. (The small pictures the truck is asked for its own mirror image are too coarse for a groove, and
   without this every lug's rim that is seen edge on throws the whole sky at the lens: sparks all over a wet tread) */
float outOf(vec3 R){vec3 r=R*uMr;float l=max(length(vL.xy),1e-3),up=dot(r.xy,vL.xy/l),sd=r.z*sign(vL.z),a=up>.01?max(.474-l,0.)/up:9.,b=sd>.01?max(.158-abs(vL.z),0.)/sd:9.;return exp(-min(a,b)*length(r-vec3(vL.xy/l*up,0.))/.030);}
vec3 fmBRDF(vec3 F0,float NoV,float r){const vec4 c0=vec4(-1,-.0275,-.572,.022),c1=vec4(1,.0425,1.04,-.04);vec4 rr=r*c0+c1;float a=min(rr.x*rr.x,exp2(-9.28*NoV))*rr.x+rr.y;vec2 AB=vec2(-1.04,1.04)*a+rr.zw;return F0*AB.x+AB.y;}
/* the tail and the lower panes stand in the truck's own dust */
float bkv(vec3 n,vec3 p){return smoothstep(.4,.9,-n.x)+.5*smoothstep(1.9,1.4,p.y);}
/* ================= the finish ================= */
void main(){
#ifdef DEFER
  {ivec2 q=ivec2(gl_FragCoord.xy),e=textureSize(uG0,0)-1;vec4 a=texelFetch(uG0,q,0);if(a.w<.5)discard;
#ifndef PICS
    gTurn=floor(a.w/65536.)/252.;gTurn*=gTurn;a.w=mod(a.w,65536.);
#endif
    int k=int(a.w-.5),it=k/512;vec4 i0=texelFetch(uIt,ivec2(0,it),0),i1=texelFetch(uIt,ivec2(1,it),0),i2=texelFetch(uIt,ivec2(2,it),0);if(int(i2.w)!=uWheel)discard;
    vP=a.xyz;vec4 b=texelFetch(uG1,q,0),c=texelFetch(uG2,q,0);vL=b.xyz;{float w=floor(c.x*.25+.5);gWide=(w-192.)*.125;c.x-=4.*w;}vN=octD(c.xy);vUV=c.zw;vAE=vec2(mod(b.w,256.),mod(floor(b.w/256.),256.))/255.;vI=vec2(float(k-it*512),floor(b.w/65536.)/255.);
    uMr=mat3(i0.xyz,i1.xyz,i2.xyz);uMove=int(i0.w);int g=int(i1.w);uGrp=g==5?GR_PLANT:g>2?1:g;uSalt=g==1?vec4(uSalt0.xyz,0.):g==4?vec4(uSalt0.xyz,-1.):vec4(uSalt0.x*(g==3?.8:1.),uSalt0.yz,g==3?.20:0.);for(int j=0;j<3;j++)itP[j]=texelFetch(uIt,ivec2(3+j,it),0);if(g==5)uSalt.w=itP[0].y;
    /* of the two neighbours on each side the one that belongs to the same sheet: the nearer one of the same piece */
    for(int j=0;j<2;j++){ivec2 d=j==0?ivec2(1,0):ivec2(0,1),m=q-d,n=q+d;vec4 l=j==0&&q.x==0||j==1&&q.y==0?vec4(0.):texelFetch(uG0,m,0),r=j==0&&q.x==e.x||j==1&&q.y==e.y?vec4(0.):texelFetch(uG0,n,0);
#ifndef PICS
      l.w=mod(l.w,65536.);r.w=mod(r.w,65536.);
#endif
      bool L=l.w>.5&&int(l.w-.5)/512==it,R=r.w>.5&&int(r.w-.5)/512==it;
      vec3 x=r.xyz-a.xyz,y=a.xyz-l.xyz;if(L&&R){if(dot(x,x)<=dot(y,y))L=false;else R=false;}vec3 D;vec3 dn=vec3(0.);vec2 du=vec2(0.);if(R){vec4 z=texelFetch(uG2,n,0);D=x;dn=octD(vec2(z.x-4.*floor(z.x*.25+.5),z.y))-vN;du=z.zw-vUV;}else if(L){vec4 z=texelFetch(uG2,m,0);D=y;dn=vN-octD(vec2(z.x-4.*floor(z.x*.25+.5),z.y));du=vUV-z.zw;}
      else{vec3 w=normalize(uCam-vP);D=normalize(cross(j==0?vec3(0.,1.,.01):cross(w,vec3(0.,1.,.01)),w))*length(uCam-vP)*uFloorPx;}
      if(j==0){gX=D;gNx=dn;gUx=du;}else{gY=D;gNy=dn;gUy=du;}}
    vec3 x=dFdx(vP),y=dFdy(vP);gE=vec2(abs(dFdx(float(it)))<.5&&dot(x,x)<9.*dot(gX,gX)+1e-9?1.:0.,abs(dFdy(float(it)))<.5&&dot(y,y)<9.*dot(gY,gY)+1e-9?1.:0.);}
#else
  gX=dFdx(vP);gY=dFdy(vP);gUx=dFdx(vUV);gUy=dFdy(vUV);
#endif
  vT=(uTrk*vec4(vP,1.)).xyz;int row=int(vI.x+.5);vec4 m0=texelFetch(uMat,ivec2(0,row),0),m1=texelFetch(uMat,ivec2(1,row),0),m2=texelFetch(uMat,ivec2(2,row),0),m3=texelFetch(uMat,ivec2(3,row),0),m4=texelFetch(uMat,ivec2(4,row),0),m5=texelFetch(uMat,ivec2(5,row),0);
  int kind=int(m0.w+.5),id=int(m5.z+.5);float vary=vI.y,dist=length(uCam-vP);vec3 V=(uCam-vP)/max(dist,1e-3),N=normalize(vN);
#ifdef DEFER
  bool back=false;
#else
  bool back=!gl_FrontFacing;if(back)N=-N;
#endif
  /* where it was a moment before: rigid pieces by their own way, what stretches in the truck with the truck, plants with the lens */
  vec4 cu=uVPnj*vec4(vP,1.),pr=uPrevVP*(uMove==0?PREV(vec4(vL,1.)):uMove==1?uPrevT*vec4(vT,1.):vec4(vP,1.));vec2 way=(cu.xy/cu.w-pr.xy/pr.w)*.5;
#ifdef TRUELIGHT
  if(uFLk>0.&&uFL.w<.5&&uGrp!=GR_PLANT)flMore=exp2(clamp(ceil(log2(max(length(way*uRes)*uFLk*64./uFL.y,1.))),0.,4.));
#endif
  vec3 Ng=N;mat3 Mr=uMr;
  vec3 dx=gX,dy=gY;float fp=max(length(dx),length(dy)),fq=.5*(length(dx)+length(dy));   /* metres to a dot */
  vec3 nT=mat3(uTrk)*N,nL=N*Mr,nO=back?-nT:nT,nD=nO+uDice;   /* nO: the side the sheet itself faces, whichever is seen. how it faces in the truck, in its own part. nD: what is laid on from three sides (mud, dust, drops) goes over from one to the next in some of the sub pictures sooner, in some later: no seam */
  Surf s;s.P=vP;s.V=V;s.ao=vAE.x;s.trans=0.;s.clear=m1.w;s.clearR=m2.x;s.spec=m1.z*2.;s.rough=m1.y;float metal=m1.x,edge=vAE.y,thin=m2.w;vec3 alb=m0.rgb,emc=vec3(0.);
#ifdef PICS
#ifdef DEFER
#define PIC(o) textureLod(uPic,vec3(vUV+(o),ly),gWide+log2(float(textureSize(uPic,0).x)))
#else
#define PIC(o) textureGrad(uPic,vec3(vUV+(o),ly),ua,ub)
#endif
  if(m5.x>=0.){vec2 ua=gUx,ub=gUy;float ly=mod(m5.x,64.);vec4 t=PIC(vec2(0.));alb=t.rgb;
    if(m5.y>0.&&fp<.02){float h=t.a,ha=PIC(ua).a,hb=PIC(ub).a;vec3 r1=cross(dy,N),r2=cross(N,dx);float d=dot(dx,r1);vec3 g=((ha-h)*r1+(hb-h)*r2)*sign(d)/max(abs(d),1e-12)*m5.y;N=normalize(N-g*inversesqrt(1.+.35*dot(g,g)));}}
#endif
  /* ---------- small relief ---------- */
  int rk=int(m4.x+.5);if(rk>0&&fp<m4.y*1.5){float k=1.-smoothstep(.35,1.5,fp/m4.y),e=max(.12,fp/m4.y*.5),z=m4.y;vec3 T,B;vec2 q;
    if(rk==5||rk==4||rk==7){/* follows the way the sheet is laid */vec2 ua=gUx,ub=gUy;vec3 r1=cross(dy,N),r2=cross(N,dx);T=r1*ua.x+r2*ub.x;B=r1*ua.y+r2*ub.y;float j=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));T*=j;B*=j;q=vUV/z;if(dot(ua,ua)+dot(ub,ub)<1e-14)k=0.;}
    else{vec3 a=abs(nL);if(a.z>=a.x&&a.z>=a.y){q=vL.xy;T=Mr[0];B=Mr[1];}else if(a.x>=a.y){q=vL.zy;T=Mr[2];B=Mr[1];}else{q=vL.xz;T=Mr[0];B=Mr[2];}q/=z;}
    if(k>0.){float h=relief(rk,q),hx=relief(rk,q+vec2(e,0.)),hy=relief(rk,q+vec2(0.,e)),d=m4.z/z*k;vec3 g=(T*(hx-h)+B*(hy-h))/e*d;if(kind==0&&s.clear>.6){/* under the varnish it is flat; the varnish itself is never quite */Ng=normalize(Ng-g);}else{N=normalize(N-g);if(rk==5||rk==2)s.ao*=mix(1.,.62+.38*h,k*.8);if(rk==5)alb*=mix(1.,.78+.44*h,k);}}}
  if(kind!=0&&kind!=1&&kind!=12)alb*=.93+.14*vary;
  /* ---------- kind by kind ---------- */
  float k0=0.,covM=0.;vec3 thru=vec3(0.),sheen=vec3(0.);
  if(kind==0){/* (what is told corner by corner reaches too far over a door's large faces) */s.ao=smoothstep(-.15,.62,s.ao);/* paint: flakes under a clear coat, scuffed where hands and branches touch it, chipped at the edges */
    if(m2.y>0.){float o=max(log2(max(fp,1e-6)*1.3/.0006),0.);vec3 c=floor(vL/(.0006*exp2(floor(o)))),n=vec3(h13(c),h13(c+17.1),h13(c+31.7))-.5;c=floor(vL/(.0006*exp2(floor(o)+1.)));n=mix(n,vec3(h13(c),h13(c+17.1),h13(c+31.7))-.5,fract(o));N=normalize(N+n*.9*m2.y*pow(.40,o));/* (from afar they are one even colour) */
      float g=sat(1.-dot(N,V));metal=.10+.6*m2.y;alb*=mix(vec3(1.02,1.,.97),vec3(.90,.96,1.02),pow(g,1.6));}
    if(edge>.05){float w=n3(vL*90.)*.6+n3(vL*310.)*.4,c=smoothstep(.62,.70,edge*(.55+.6*w)*smoothstep(1.6,.4,vT.y));alb=mix(alb,vec3(.20,.17,.14),c*.8);s.clear*=1.-c;s.rough=mix(s.rough,.7,c);k0=c;}
    if(s.clear>.5){float g=pmN(sheet(vL,abs(nL))*vec2(3.,11.));s.clearR=max(s.clearR,.02+.05*smoothstep(.45,.9,g));}}
  else if(kind==3){/* rubber: dull; grey where the road wore it */
    if(uGrp==GR_TYRE){float r=length(vL.xy),g=n3(vL*vec3(70.,70.,30.));if(id==3){/* the letters were white once */float w=smoothstep(.30,.62,n3(vL*vec3(38.,38.,9.))*.6+n3(vL*170.)*.4);alb=mix(vec3(.040,.038,.036),vec3(.52,.50,.45)*(.65+.35*g),w*.80);}
      else alb=mix(alb,vec3(.060,.057,.053),smoothstep(.452,.470,r)*(.35+.4*g))*(.86+.28*g);}
    sheen=vec3(.004);s.spec*=.6;}
  else if(kind==5){/* a lamp's own light */}
  else if(kind==7){/* cloth: a soft edge of light from its hairs */sheen=alb*.35+.012;s.spec*=.35;}
  else if(kind==8){s.rough=mix(s.rough,.36,edge*.6);}
  else if(kind==9){/* skin: light goes in and comes out redder, the pores shine */float a=n3(vL*vec3(38.)),b=n3(vL*240.),c=n3(vL*950.);alb*=mix(vec3(1.10,.88,.84),vec3(.95,1.02,1.02),a);alb*=.93+.14*b;s.rough=mix(.40,.58,b);if(fp<.0012)N=normalize(N+(vec3(n3(vL*1900.),n3(vL*1900.+9.),n3(vL*1900.+21.))-.5)*.22*(1.-smoothstep(.0003,.0012,fp)));thin=max(thin,.22);}
  else if(kind==12){/* a leaf */if(m5.x<0.)alb*=.80+.40*vary;}
  if(kind==12||kind==13||thin>0.){thru=alb*mix(vec3(1.05,.85,.5),vec3(1.70,1.42,.60),smoothstep(.0,.03,alb.g-alb.r+.01))*thin*1.7;if(kind==9)thru=alb*vec3(1.1,.35,.22)*thin;}
  if(id==5){/* hair lies in strands */float g=pmN(vec2(atan(vL.z,vL.x)*260.,vL.y*30.));alb*=.6+.8*g;N=normalize(N+Mr*vec3(g-.5,0.,.5-g)*.7);s.rough=.42;}
  /* ---------- light of its own ---------- */
  if(m3.x+m3.y+m3.z>0.){float k=LAMPK(int(m3.w+.5));emc=m3.rgb*k;if(kind==2)emc*=.12+2.6*pow(sat(dot(reflect(-V,N),V)*.5+.5),6.);}
  /* ---------- what has flown on it: mud, dust, water ---------- */
  vec3 col=vec3(0.);float wetK=0.,mudT=0.;
  if(uGrp==GR_TRUCK||uGrp==GR_TYRE){
    float sd=smoothstep(-.35,.35,vT.z),fr=smoothstep(-1.1,1.1,vT.x);vec4 pat=mix(mix(uPatRL,uPatRR,sd),mix(uPatFL,uPatFR,sd),fr);float gl=mix(mix(uCoatGl.z,uCoatGl.w,sd),mix(uCoatGl.x,uCoatGl.y,sd),fr);if(uGrp==GR_TYRE){pat=mix(pat,uPatTread,.6);gl=max(uCoatGl.x,gl);}
    /* what turns with a wheel, tyre, rim and disc, carries its mud round with it: there every pattern goes by the place on the piece itself (each of the four a third of a turn further, so that they are not alike) */
    bool ty=uGrp==GR_TYRE,rides=ty;
#ifdef DEFER
    rides=uWheel>=0;
#endif
    vec3 vM=vT,nM=nD,nS=nO;mat3 Mm=transpose(mat3(uTrk));if(rides){vM=vL;nS=back?-nL:nL;nM=ty?nL:nS+uDice;Mm=Mr;
#ifdef DEFER
      if(!ty){float a=2.1*float(uWheel);mat2 o=mat2(cos(a),sin(a),-sin(a),cos(a));vM.xy=o*vM.xy;nM.xy=o*nM.xy;Mm=mat3(o[0][0]*Mr[0]+o[1][0]*Mr[1],o[0][1]*Mr[0]+o[1][1]*Mr[1],Mr[2]);}
#endif
    }
    bool cabin=uSalt.w<0.,inside=m4.w<=.001||cabin;float load=max(pat.x,.6*gl),open=smoothstep(.02,.45,vAE.x);vec4 mu=vec4(0.);
    if(!inside&&load>.015){if(ty)mu=lnMudTyre(vL,nL,fp,load);else if(rides){mudY=.27;mu=lnMud(vM+vec3(1.53,.49,0.),nM,fp,load);mudY=-9.;}else{vec3 p=vT;/* what hangs under the body gets it from the wheels, from all sides */p.y-=uSalt.w;mu=lnMud(p,nD,fp,load);}
      mu.xy*=mix(.25,1.,open)*sat(m4.w*1.6);mu.z*=mix(.4,1.,open);}
    float wet=cabin?0.:pat.y;wetK=wet;
    /* salt and dust: a breath over all of it, more on what lies flat, in the lee behind the wheels and along the sills, and in every corner that nobody wipes */
    float du=0.;if(!inside){vec2 q=sheet(vM,abs(nM));float n1=pmN(q*3.1),n2=pmN(q*vec2(17.,9.)+3.),n3_=fp<.004?pmN(q*330.):.5,up=rides?.35:smoothstep(.35,.98,nT.y),lee=max(exp(-pow((vT.x-.72)/.34,2.)),exp(-pow((vT.x+2.05)/.36,2.)))*smoothstep(1.25,.45,vT.y),bk=smoothstep(.5,.9,-nT.x)*smoothstep(1.9,.7,vT.y);
      du=uSalt.x*m4.w*(.10+.55*up*(.45+.55*n1)+.75*lee*(.4+.6*n2)+.5*bk+.35*(1.-smoothstep(.25,.8,vAE.x))*(rides?.6:step(-.2,nT.y))+.30*(rides?.5:smoothstep(.75,.25,vT.y)))*(.55+.9*smoothstep(.3,.75,n1*.5+n2*.5))*(.8+.4*n3_)*(1.-.85*wet);
      if(uGrp==GR_TYRE){/* in the grooves and round the shoulder; the wall keeps a breath of it, in clouds, wiped off where it flexes */float r=length(vL.xy),n=pmN(vL.xy*9.+7.),g=.5+.5*n3_;
        du=uSalt.x*(.05+.24*n*n*g+.55*smoothstep(.470,.448,r)*smoothstep(.405,.43,r)*(.25+.75*n)+.9*(1.-smoothstep(.2,.75,vAE.x))+.30*smoothstep(.462,.470,r)*n1)*(1.-.9*wet);}
      du=sat(du);}
    else if(cabin&&m4.w>.001&&kind!=9&&id!=5&&m5.w<.5&&kind!=7){vec2 q=vT.xz;du=uSalt.x*m4.w*smoothstep(.45,.98,nT.y)*(.16+.24*pmN(q*5.3))*(fp<.004?.75+.5*pmN(q*330.):1.);}
    /* the clay's own colours: dark and warm when wet, pale when dry; sand and salt make it lighter */
    float th=sat(mu.x),ve=sat(mu.y)*(1.-th);vec3 soil=mix(vec3(.105,.078,.055),vec3(.055,.043,.034),sat(-pat.z));soil=mix(soil,vec3(.30,.245,.18),sat(pat.w)*.75);soil*=.78+.5*mu.w;float wetL=sat(wet*1.15-.35*wet*(1.-mu.w*2.)*step(wet,.95));
    if(th>.01){/* it dries in plates */
      float h=mu.z;if(wet<.45&&fp<.006){/* (never the same all over: here wide cracks, there only hair lines, elsewhere the crust has held) */
        vec2 q=sheet(vM,abs(nM));float a=pmN(q*7.+21.),b=pmN(q*15.+50.),dr=(1.-smoothstep(.15,.45,wet))*(1.-smoothstep(.002,.006,fp));vec2 w=1.9*vec2(pmN(q*11.+3.),pmN(q*11.+9.))+.34*vec2(pmN(q*150.),pmN(q*150.+7.)),c=cells(q*31.+w);
        float d=c.y-c.x,wd=.012+.13*b*b*smoothstep(.3,.9,th),cr=(1.-smoothstep(wd*.25,wd,d))*smoothstep(.34,.52,a+.25*(th-.8)),e2=0.;if(fp<.0025){c=cells(q*83.+w*1.7+5.);e2=(1.-smoothstep(.0,.05,c.y-c.x))*smoothstep(.45,.62,pmN(q*10.+77.))*.5*(1.-smoothstep(.0010,.0025,fp));}
        cr=max(cr,e2)*dr*smoothstep(.35,.9,th);h+=(.0010*smoothstep(wd*2.6,wd,d)*smoothstep(.4,.6,a)*dr-cr*.0022)*smoothstep(.3,.8,th);soil*=(1.-.46*cr)*(1.+.16*smoothstep(wd*3.,wd,d)*dr*(1.-cr));}
      N=mix(N,bent(Ng,h*smoothstep(.0,.35,th),1.),smoothstep(.02,.3,th));
      if(fp<.013){float hc;N=crumbs(vM,abs(nM),Mm,N,fp,smoothstep(.05,.6,th)*mix(1.,.55,wetL),hc);float t1=1.-smoothstep(.004,.013,fp);soil*=mix(1.,.62+.25*hc/.0010*.33,t1);wetL=sat(wetL+(pmN(sheet(vM,abs(nM))*19.+5.)-.5)*.9*wet*(1.-wet*.4));}
      Ng=normalize(mix(Ng,N,th));s.ao*=1.-.25*th*(1.-smoothstep(.0,.006,h));}
    /* pale where it has dried, dark where it is wet: the thin rims first */soil=mix(soil*1.85+.02,soil*.60,smoothstep(.12,.85,wetL-.25*(1.-th)));
    alb=mix(alb,mix(vec3(.56,.53,.48),vec3(.44,.36,.26),sat(pat.w*3.)),du*.80*(1.-th));alb=mix(alb,soil,th+ve*.88);covM=th+ve*.88;float cov=max(covM,du*.75);
#ifdef GLASS
    /* (a pane, a lens under mud: here the mud alone is lit, and laid over the glass at the end, as thick as on the door beside it) */if(covM>.003){alb=soil;metal=0.;s.clear=0.;cov=1.;}
#endif
   
    metal*=1.-cov;s.rough=mix(s.rough,mix(.88,.47,smoothstep(.3,.9,wetL)),cov);s.spec=mix(s.spec,mix(.30,.70,wet),cov);s.clear*=1.-.96*cov;s.clear=max(s.clear,.19*th*smoothstep(.45,.95,wetL));s.clearR=mix(s.clearR,.21,th);thru*=1.-cov;sheen*=1.-cov;emc*=1.-.92*th;
    /* wet: darker what soaks, a film of water over what does not, beads on paint and glass */
    if(wet>.03){if(kind==3||kind==7||kind==8||kind==11){alb*=1.-.42*wet*(1.-cov);if(kind==3){s.clear=max(s.clear,.5*wet);s.clearR=.20;}}
      if(uGrp==GR_TRUCK&&(kind==0||kind==2||kind==1)){float h=lnDrops(vM,nM,fp,sat(wet*uSalt.y)*(1.-cov));if(h>0.){Ng=bent(Ng,h,1.4);s.clear=max(s.clear,.9*smoothstep(0.,.0002,h));s.clearR=.02;}}}
    /* fresh blue mud glows */
    if(gl>.003){float n=pmN(sheet(vM,abs(nM))*31.);emc+=uCoatGc/(5.*uGlowK)*gl*(th*(.45+.9*n)+ve*.35);}
    mudT=th;
  }
  else if(uGrp==GR_PLANT&&m4.w>0.&&uSalt.x>0.){/* dust and salt on what lies flat */float up=smoothstep(.2,.95,N.y);alb=mix(alb,vec3(.42,.38,.32),m4.w*uSalt.x*.38*up*(.5+.5*n3(vL*23.)));
    /* the foot of everything here has stood in the water: dark, then a rim of salt */}
  /* ---------- light it ---------- */
  /* (at the very rim a rounded edge may look away from the eye: there it is taken as seen edge on) */
  {float e=.06-dot(N,V);if(e>0.)N=normalize(N+V*e);e=.03-dot(Ng,V);if(e>0.)Ng=normalize(Ng+V*e);}
  s.N=N;s.Nc=Ng;s.F0=mix(vec3(.04*min(s.spec,2.)),alb,metal);s.diff=alb*(1.-metal);s.spec=1.;
  {vec3 a=gE.x>.5?dFdx(N):gNx,b=gE.y>.5?dFdy(N):gNy;float v=max(.25*(dot(a,a)+dot(b,b)),gTurn),r=s.rough*s.rough;s.rough=sqrt(sqrt(sat(r*r+min(2.*v,.25))));a=dFdx(Ng)*gE.x;b=dFdy(Ng)*gE.y;v=max(.25*(dot(a,a)+dot(b,b)),gTurn);r=s.clearR*s.clearR;s.clearR=sqrt(sqrt(sat(r*r+min(2.*v,.12))));}
  /* tread, bolts, stitches finer than a dot throw glints that no number of sub pictures would settle: there the shine is as dull as the whole of them looks */
  if(kind!=0&&kind!=2&&kind!=4&&kind!=6&&uGrp!=GR_PLANT){float d=uGrp==GR_TYRE?smoothstep(.0008,.007,fp):.7*smoothstep(.0015,.010,fp);s.rough=max(s.rough,.62*d);s.clearR=max(s.clearR,.50*d);fmMost=1.2;}
  fmNg=Ng;if((uGrp==GR_TRUCK||uGrp==GR_TYRE)&&!TL){float oc=carOcc(vP);s.ao*=mix(1.,oc,.35);}
  float sh,off=thin>0.&&uGrp==GR_PLANT?.05+dist*.003:.004+dist*.0006;col+=fmSun(s,dist,off,sh)+fmAmb(s)+fmLamps(s);
  if(thru.x+thru.y>0.){/* light from the other side */Surf b=s;b.N=-s.N;b.diff=thru*.55;b.spec=0.;b.clear=0.;col+=fmAmb(b);if(sh>0.){float g=sat(dot(-V,uSunDir));col+=uSunCol*sh*mix(.35,1.,vAE.x)*thru*(sat(-dot(s.N,uSunDir))*.34+(uGrp==GR_PLANT?.20:.05)*pow(g,5.));}col+=dynLights(b)+headlights(b);}
  float NoV=max(dot(N,V),1e-3);if(sheen.x>0.){float f=pow(1.-NoV,3.);col+=sheen*f*(textureLod(uProbe,N,uProbeLod-1.).rgb+uSunCol*sh*sat(dot(N,uSunDir)+.3)*.25)*s.ao;}
  float so=sat(pow(NoV+s.ao,exp2(-16.*s.rough-1.))-1.+s.ao);{vec3 R=reflect(-V,N);col+=fmEnv(R,vP,s.rough)*fmBRDF(s.F0,NoV,s.rough)*so*(uGrp==GR_TYRE?outOf(R):1.);}
  if(s.clear>0.){/* (a coat that is not smooth never becomes a whole mirror, not even at the rim) */float nc=max(dot(Ng,V),1e-3),F=(.04+(max(1.-s.clearR,.04)-.04)*pow(1.-nc,5.))*s.clear,sc=sat(pow(nc+s.ao,exp2(-16.*s.clearR-1.))-1.+s.ao);vec3 R=reflect(-V,Ng);col=col*(1.-F)+fmEnv(R,vP,s.clearR)*F*mix(.25,1.,sc)*(uGrp==GR_TYRE?outOf(R):1.);}
  /* the instruments shine on the wheel, the hands, the face */
  if(uGrp==GR_TRUCK&&uLampK[1]>0.&&abs(vT.z)<.85&&vT.y>.5&&vT.y<1.95&&vT.x>-1.1&&vT.x<.85){vec3 d=vec3(.50,1.34,-.38)-vT,L=(transpose(mat3(uTrk))*d);float r2=dot(d,d);col+=s.diff*mix(.5,1.,s.ao)*sat(dot(N,normalize(L))*.6+.4)*vec3(1.,.72,.46)*uLampK[1]*uGlowK*.055/(r2+.05)*smoothstep(.62,.45,vT.x);}
  col+=emc*5.*uGlowK;
#ifdef GLASS
  /* ================= GLASS and LENSES: over what is behind them (drawn after it), first the faces that look away, then those that look at us =================
     what comes back off each face, the dust on the outer one, and how much of what is behind still gets through */
  {vec3 G=normalize(vN)*(back?-1.:1.),dust=vec3(.54,.50,.45);float nc=max(dot(G,V),1e-3),F=.04+.96*pow(1.-nc,5.);vec3 R=reflect(-V,G);fmNg=G;vec3 e=fmEnv(R,vP,.0);bool lens=kind==4;vec3 tint=m0.rgb;float T=lum(tint)*m2.z;
    /* the sun in it */Surf g=s;g.diff=vec3(0.);g.F0=vec3(.04);g.N=G;g.Nc=G;g.clear=0.;g.rough=.03;g.spec=1.;float q;vec3 gli=fmSun(g,dist,.02,q)+fmLamps(g);
    vec3 c=(e*F+gli)*mix(.45,1.,vAE.x);float a=1.-sqrt(T)*(1.-F);
    if(lens){/* the little prisms in it: a honeycomb in red and amber, upright ribs in the clear ones */
      bool rd=tint.r>.4&&tint.g<.1,am=tint.r>.6&&tint.g<.6&&!rd;vec3 lc=rd?vec3(1.,.026,.010):am?vec3(1.,.36,.03):vec3(1.,.93,.80);float on=rd?uLampK[2]*.26+uLampK[3]*.95:am?uLampK[4]*.55:0.,fd=1.-smoothstep(.0012,.005,fp);
      if(rd||am){vec3 x=abs(nL);vec2 p=x.x>.55?vL.zy:x.z>.55?vL.xy:vL.xz;vec2 hq=p*vec2(1.,1.1547)/.0062,hc=vec2(hq.x+hq.y*.5,hq.y),hf=abs(fract(hc)-.5);float hx=mix(.5,1.-smoothstep(.0,.5,max(hf.x,hf.y)),fd*.8);
        vec3 deep=rd?vec3(.20,.004,.003):vec3(.70,.185,.010);Surf d=s;d.diff=deep*(.5+.9*hx);d.F0=vec3(0.);d.clear=0.;d.N=normalize(G+Mr*vec3(hf.x-.25,hf.y-.25,0.)*.8*fd);c+=(fmSun(d,dist,.01,q)+fmAmb(d))*(back?.3:.8)+lc*on*(.35+.9*hx)*5.*uGlowK*(back?.3:1.);a=max(a,back?.35:.62);}
      else{float rb=fract(vL.z/.0085)-.5;c+=e*.05*(1.-abs(rb)*2.)*fd;c+=lc*uLampK[1]*pow(sat((V*uMr).x),24.)*1.5*5.*uGlowK;}}
    /* dust and mud lie on the outer face. From within they are seen through the pane, against the light: the dust glows when the sun is behind it, the mud is dark */
    if(uGrp==GR_TRUCK&&uSalt.w>=0.&&m4.w>0.&&dot(nO,vT-vec3(-.7,1.2,0.))>0.){vec2 p=sheet(vT,abs(nD));float n1=pmN(p*4.1),n2=pmN(p*vec2(43.,17.)),up=smoothstep(.2,.9,nO.y),du=uSalt.x*(.12+.30*up+.30*smoothstep(.45,.8,n1)+.25*bkv(nO,vT))*(.6+.6*n2),wi=0.;
      /* the wipers have cleaned two bows out of it */
      if(!lens&&nO.x>.35&&vT.y>1.35&&uSalt.z>0.){for(int i=0;i<2;i++){vec2 c0=vec2(i==0?-.06:-.66,1.395),d=vec2(vT.z,vT.y)-c0;float r=length(d),b=atan(d.y,d.x);wi=max(wi,smoothstep(.12,.15,r)*smoothstep(.565,.555,r)*smoothstep(-.02,.03,b)*smoothstep(2.75,2.70,b)*(.90+.10*sin(r*260.)*pmN(vec2(r*90.,1.))));}du=mix(du+.10*uSalt.x*smoothstep(.0,.2,wi)*(1.-wi),.012,wi*uSalt.z);}
      du=sat(du)*(1.-.8*wetK);float md=sat(covM)*(1.-.93*wi*uSalt.z);
      Surf d=s;d.diff=dust;d.F0=vec3(0.);d.clear=0.;d.rough=.9;d.N=G;d.Nc=G;d.ao=1.;vec3 dc=(fmSun(d,dist,.01,q)+fmAmb(d))*(back?.55:1.)+fmLamps(d);float w=sat(dot(-V,uSunDir));
      if(back){Surf o=d;o.N=-G;dc+=fmAmb(o)*.30+uSunCol*q*dust*(.10*sat(-dot(G,uSunDir))+.22*pow(w,6.));}else dc+=uSunCol*q*dust*.30*pow(w,6.);
      c=mix(c,dc,du*.85);a=mix(a,1.,du*.85);
      if(wetK>.03){float h=lnDrops(vT,nD,fp,sat(wetK*uSalt.y));if(h>0.){vec3 n=bent(G,h,1.4);float k=smoothstep(0.,.0002,h)*(1.-md);c=mix(c,fmEnv(refract(-V,n,.75),vP,.05)*.26+fmEnv(reflect(-V,n),vP,.02)*.10,k*.65);a=mix(a,.62,k*.65);}}
      c=mix(c,back?col*.6:col,md);a=mix(a,1.,md);}
    if(any(equal(floatBitsToUint(c)&uvec3(0x7f800000u),uvec3(0x7f800000u))))c=vec3(0.);
    oCol=vec4(min(c,vec3(6e4)),sat(a));oNrm=vec4(0.);oVel=vec2(0.);return;}
#endif
  /* the land's own haze */
  if(dist>160.){float far=dist-160.,A=1.-exp(-uFogDen*exp(-max(vP.y,0.)*uFogFall)*far);A=max(A,smoothstep(uDrawFar*.72,uDrawFar*.98,dist));col=mix(col,fogFar(-V,dist),A);}
  if(any(equal(floatBitsToUint(col)&uvec3(0x7f800000u),uvec3(0x7f800000u))))col=vec3(0.);
  oCol=vec4(min(col,vec3(6e4)),clamp(cu.w,0.,59000.));oNrm=vec4(octEnc(N),s.rough,0.);oVel=way;
}
