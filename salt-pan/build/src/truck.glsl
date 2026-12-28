#ifdef TRUCK
/* ================= SALT PAN: THE TRUCK'S FINISH =================
   (from the film: lantern-engine, drive/parts/lens.js) paint with flakes under a clear coat that mirrors the sky and the bright line of the horizon, lamps
   with a bowl and a bulb in them, red lamps with prisms, black plastic with a skin, rubber that shines when it is wet. Only trucks are painted with it: the
   ground's part of the shader is left out.
   LAP (1 medium, 2 high, 3 ultra; not there at all on Mobile and Low, whose truck stays word for word what it was): what a laptop has room for. The wall of
   the tyres with its letters, the film's mud and drops of water close up, the sky's own detail in the paint with the palms and islands standing in front of
   it, light that comes back from the ground. The windows are not painted here then, but laid over the rest afterwards (src/truck.js, GLASS) */
uniform mat4 uM;uniform vec4 uFloor,uCoatGl;uniform vec3 uCoatGc;uniform vec3 uFin;   /* the floor under the truck; the blue in the fresh mud, wheel by wheel; its light; body, lamps, is this the truck in the water's picture */
vec3 lnN0=vec3(0.);float lnK=1.;
#ifndef LAP
#define TR_BAR .40
#else
#define TR_BAR .16
float lnDk=0.;
float lnW=0.;   /* how far the surface turns within one dot: a fold mirrors a wider piece of the world, not one lucky ray of it */
uniform sampler2D uTyT;uniform vec4 uBoP[2],uLf;uniform vec3 uBoC[2];   /* what is moulded into the tyres; two pools of lamplight on the ground: middle and size, colour; is it water that lies there, how much of a mirror, how much it is day */
uniform sampler2D uExpo;   /* how wide the picture's eye stands open: no lamp is painted brighter than that eye can take, or its edges turn to steps */
/* the lights that fall on the truck. Two of them are its own and stand wrong: the headlamps would light the winch right in front of them as if it were the road, and the brake lamps
   would shine through the whole tail and the seats. So: nothing within arm's reach of a headlamp, and red beside each brake lamp that is gone towards the middle of the tailgate */
vec3 lnDirect(Surf s,vec2 px,float vd){vec3 c=vec3(0.);if(dot(uSunCol,uSunCol)>1e-6){float sh=sunShadow(s.P,s.N,vd,px);gSunSh=sh;if(sh>0.)c+=brdfL(s,uSunDir,uSunCol*sh,uSunSoft);}
  c+=clusterLights(s);if(uHL[0].w>0.){vec3 a=s.P-uHL[0].xyz,b=s.P-uHL[1].xyz;float k=smoothstep(.5,6.,min(dot(a,a),dot(b,b)));if(k>0.)c+=headlights(s)*k;}
  for(int i=0;i<uNDyn;i++){vec4 A=uDyn[i*3],B=uDyn[i*3+1],C=uDyn[i*3+2];float k=1.;vec3 o=A.xyz-uFloor.xyz;if(int(B.w+.5)==1&&B.g<.05*B.r&&dot(o,o)<12.){vec3 q=vL;if(uMudOff<.01&&abs(q.z)<.76&&q.x>-2.12&&q.y>.78&&q.y<1.90)continue;vec3 e=s.P-A.xyz;k=.42*mix(.12,1.,exp(-dot(e,e)*4.5));}
    c+=evalRec(s,A,B,C,vec4(C.w+.12,.03,0,0))*k;}
  return c;}
#endif
/* how strongly a lamp shines along a line that leaves it c=cos(angle) from straight ahead */
float beamK(float c){c=max(c,0.);return .05+.45*pow(c,5.)+4.*pow(c,36.)+30.*pow(c,420.);}
/* which lamp of the front is this dot part of: middle (z,y), half its size, 0 round with a mirror bowl, 1 a pod of nine small ones */
vec4 lampAt(vec3 p){float z=abs(p.z);if(p.y>2.1)return vec4(z<.33?.17:.5,2.22,.044,1.);if(p.x>2.5)return vec4(.6,.942,.040,1.);if(p.x>2.2)return vec4(z<.64?.565:.715,1.185,.050,0.);return vec4(.853,1.487,.047,0.);}
/* what a shiny place sees in direction R: the sky above, below it the floor where the line really meets it, darker under the truck itself */
vec3 lnEnv(vec3 R,vec3 P,float rough){vec3 d=R;float oc=1.;if(R.y<-.015){float t=min((P.y-uFloor.w)/-R.y,90.);vec3 h=P+R*t;d=normalize(h-uFloor.xyz+vec3(0.,1e-3,0.));oc=carOcc(vec3(h.x,uFloor.w+.04,h.z));}
#ifdef LAP
  /* the six small pictures say (in their fourth number) where something stands in front of the sky: palms, islands, dunes stay, and behind them comes the sky itself, sharp.
     Under the horizon the water holds that same sky the other way up: what the small pictures are too coarse for is added */
  vec4 q=textureLod(uProbe,d,rough*uProbeLod);vec3 c=q.rgb*mix(.18,1.,oc);float sk=1.-smoothstep(.16,.36,rough);if(sk<=0.)return c;
  if(R.y>-.006)return mix(c,skyDome(R,rough*7.+max(rough-.12,0.)*9.),smoothstep(-.006,.003+max(rough-.12,0.)*1.6,R.y)*sk*(1.-smoothstep(.03,.6,q.a)));
  if(uLf.x>.01&&rough<.10){vec3 M=vec3(d.x,-d.y,d.z),S=skyDome(M,rough*7.);float p=1.+d.y,q2=p*p;c+=(S-skyDome(M,2.6))*(.04+.96*q2*q2*mix(p,1.,.35))*uLf.x*uLf.y*mix(.18,1.,oc)*smoothstep(-.006,-.02,R.y);c=max(c,vec3(0.));
    /* by day the water far off is pale, and its ripples carry pieces of the sky: no line across the doors as if they had two colours */
    if(uLf.z>0.){vec2 w=P.xz+R.xz*min((P.y-uFloor.w)/max(-R.y,.006),90.)+uOrg.xz;float n=vn(w*vec2(.55,.9)+uTime*.35)*.6+vn(w*vec2(1.7,2.3)-uTime*.5)*.4;c=mix(c,max(S,c),uLf.z*uLf.x*mix(.18,1.,oc)*exp(d.y*5.)*mix(.55,smoothstep(.30,.62,n),smoothstep(0.,-.10,d.y)));}}
  return c;}
#else
  vec3 b=textureLod(uProbe,d,rough*uProbeLod).rgb*mix(.18,1.,oc);float k=smoothstep(-.01,.03,R.y)*(1.-smoothstep(.16,.36,rough));if(k>0.)b=mix(b,skyDome(R,rough*7.+max(rough-.12,0.)*9.),k);return b;}
#endif
/* metal flakes: always about a dot and a half wide on the screen, finer ones melting together as they get far */
void lnPaint(vec3 pc,inout vec3 alb,inout vec3 N,vec3 V,inout float mt){float o=max(log2(max(gFP,1e-6)*1.3/.0007),0.);vec3 c=floor(vL/(.0007*exp2(floor(o)))),n=vec3(h13(c),h13(c+17.1),h13(c+31.7))-.5;
#ifdef LAP
  c=floor(vL/(.0007*exp2(floor(o)+1.)));n=mix(n,vec3(h13(c),h13(c+17.1),h13(c+31.7))-.5,fract(o));
#endif
  float NoV=max(dot(N,V),0.),y=lum(pc),e=pow(1.-NoV,1.6);lnN0=N;N=normalize(N+n*.11*pow(.60,o)*uDetail);mt=mix(.55,.28,sat(y*1.3));
#ifdef LAP
  mt*=1.-.45*uLf.z*sat(y*1.3);   /* (by day a white truck is white, not a mirror) */
#endif
  alb=pc*mix(vec3(1.02,1.,.965),vec3(.90,.985,1.06),e*sat(y*1.6));alb*=1.-.35*e*(1.-sat(y*1.4));}
#ifdef LAP
/* ---------- MUD, close up. A ragged coat from the sills up, a crust round the arches, fans of splatter that fly back and up from each wheel and sag as they go,
   a veil between, runs that the water drew. p: the truck's own place (x ahead, y up, z right; the wheels at x 1.53 and -1.36, y .49), nl: which way it faces,
   fp: metres to a dot, k how much. x how thick (0 to 1), y the veil (0 to 1), z how high it stands (metres), w a number for its colour. How much there is on
   each corner is still the game's own count */
float pmH(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float pmN(vec2 p){vec2 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(pmH(i),pmH(i+vec2(1,0)),u.x),mix(pmH(i+vec2(0,1)),pmH(i+vec2(1,1)),u.x),u.y);}
/* the same with slopes at the corners instead of heights: no grid to be seen in a shine */
float pmG(vec2 p){vec2 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);vec4 a=6.2831853*vec4(pmH(i),pmH(i+vec2(1,0)),pmH(i+vec2(0,1)),pmH(i+vec2(1,1))),c=cos(a),s=sin(a);
  return .5+.75*mix(mix(c.x*f.x+s.x*f.y,c.y*(f.x-1.)+s.y*f.y,u.x),mix(c.z*f.x+s.z*(f.y-1.),c.w*(f.x-1.)+s.w*(f.y-1.),u.x),u.y);}
/* clots: p in cells of one clot at most, n how many of the cells have one, st how long drawn along x, e a ragged edge. x covered, y height in cells */
vec2 pmC(vec2 p,float n,float st,float sm,float e){if(n<.004)return vec2(0.);if(sm<.35){p+=vec2(pmN(p*1.5+3.),pmN(p*1.5+31.))*.40-.20;e+=(pmN(p*4.3)-.5)*1.1+(pmN(p*9.1+5.)-.5)*.6;}   /* no two alike, none round */
  vec2 c=floor(p),f=p-c,o=vec2(0.);sm=max(sm,.02);
  for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 g=vec2(i,j),id=c+g;float u=pmH(id);if(u>n)continue;float v=pmH(id+19.7),w=pmH(id+7.1),z=pmH(id+41.3);
    vec2 d=g+.2+.6*vec2(v,w)-f;d.x*=d.x>0.?1./st:1.6/st;float R=(.05+.40*z*z*z*z)*smoothstep(0.,.30,n-u+.03),l=length(d)+e*R,a=1.-smoothstep(R-sm,R+sm,l);o=max(o,vec2(a,a*R*sqrt(max(0.,1.-l*l/(R*R+1e-5)))));}
  return o;}
vec4 lnMud(vec3 p,vec3 nl,float fp,float k){vec3 a=abs(nl);float fine=1.-smoothstep(.006,.02,fp);vec2 q=a.z>.6?p.xy+vec2(p.z>0.?0.:31.,0.):a.x>.6?p.zy+vec2(p.x>0.?57.:77.,3.):p.xz+vec2(0.,113.);
  float n1=pmN(q*2.1),n2=pmN(q*6.7+9.),n3=pmG(q*(a.y>.6?vec2(24.):vec2(27.,17.))+n2*1.5),n4=fine>0.?pmG(q*79.+n1*4.):.5,y=p.y;vec2 cf=p.xy-vec2(1.53,.49),cr=p.xy-vec2(-1.36,.49);float ar=min(length(cf),length(cr)),A=smoothstep(1.02,.62,ar);
  float fh=smoothstep(.0045,.0012,fp),th=0.,veil=0.,h=0.,rag=(n3-.5)*.9+(n4-.5)*.5,lmp=.12+1.1*smoothstep(.38,.74,pmN(q*3.7+61.));vec2 c;   /* lmp: smooth here, lumpy there */
  if(a.z>.6||a.y<=.6&&a.x<=.6){
    /* the flank. The fan of a wheel: r along it, b across it; what flies far has fallen a little */
    float L=.27+.32*k+.50*k*k,W=0.,S=0.,cl=0.,ch=0.;
    for(int i=0;i<2;i++){vec2 v=i==0?cf:cr;float r=length(v),b=atan(v.y,-v.x)+.16*max(r-.5,0.)*max(r-.5,0.),w=exp(-max(r-.55,0.)/(.16+.80*k))*smoothstep(-.42,-.02,b)*(1.-smoothstep(.55+.5*k,1.25+.75*k,b))*smoothstep(.40,.60,r);if(w<.02)continue;
      float lr=log(max(r,.1)),s=pmN(vec2(lr*2.6,b*21.))*.6+pmN(vec2(lr*6.,b*53.)+7.)*.4;W=max(W,w);S=max(S,s*w);
      float e=(n3-.5)*.9;c=pmC(vec2(lr*6.5,b*11.)+float(i)*37.,w*(.06+.60*k),1.6,fp/r*11.,e);cl=max(cl,c.x);ch=max(ch,c.y*r*.09);c=pmC(vec2(lr*17.,b*30.)+float(i)*17.,w*(.20+1.15*k),1.9,fp/r*30.,e);cl=max(cl,c.x);ch=max(ch,c.y*r*.033);
#if LAP>1
      if(fine>0.){c=pmC(vec2(lr*44.,b*74.),w*(.4+1.4*k),1.5,fp/r*74.,0.);cl=max(cl,c.x*fine);ch=max(ch,c.y*r*.013);}
#endif
    }
    float f=(L-y)*2.7+A*(.55+.9*k)*smoothstep(1.15,.9,y)+(n1-.5)*1.05+(n2-.5)*.75+rag*.30+(S-.25*W)*1.7*k;th=smoothstep(.02,.34,f)*sat(k*4.);
    veil=smoothstep(-1.7,.25,f)*(.35+.65*n2)*.8+1.35*S+.5*W*W;
    /* loose splatter over all of it, less the higher up */
    float up=smoothstep(.45+1.35*k,.35+.35*k,y);c=pmC(q*vec2(13.,15.),up*(.10+.34*k),1.25,fp*14.,(n3-.5)*.8);cl=max(cl,c.x);ch=max(ch,c.y*.07);if(fine>0.){c=pmC(q*57.,up*(.18+.8*k),1.,fp*57.,0.);cl=max(cl,c.x*fine);ch=max(ch,c.y*.017);}
    h=max(ch*.33*fh,smoothstep(.0,1.1,f)*(.004+.008*n2+.0062*n3*lmp+.0018*n4*fh*lmp));th=max(th,cl);
    /* what the water drew down through it: thin runs, clean in the middle, thicker at the rims */
    float ru=pmN(vec2(q.x*118.+n2*1.6,y*2.3+n1*3.)),rv=smoothstep(.70,.80,ru)*smoothstep(.35,.6,pmN(q*vec2(9.,3.)+41.));veil*=1.-.42*rv;veil+=.30*smoothstep(.52,.66,ru)*(1.-smoothstep(.68,.76,ru))*veil;}
  else if(a.x>.6){bool bk=nl.x<0.;
    /* behind the truck the air whirls and paints the whole tail; the nose only drives through what others throw */
    float L=bk?.34+.50*k+.62*k*k:.32+.40*k+.12*k*k,f=(L-y)*(bk?1.9:2.6)+(n1-.5)*1.1+(n2-.5)*.8+rag*.35;th=smoothstep(.05,.42,f)*sat(k*4.);veil=smoothstep(bk?-1.7:-1.2,.3,f)*(.35+.65*n2)*(bk?1.:.8);
    float up=smoothstep((bk?.8:.55)+1.5*k,.5+.3*k,y);c=pmC(q*11.,up*(.10+.42*k),1.2,fp*11.,(n3-.5)*.9);float cl=c.x,ch=c.y*.09;c=pmC(q*33.,up*(.12+.6*k),1.1,fp*33.,(n4-.5)*.5);cl=max(cl,c.x);ch=max(ch,c.y*.03);h=max(ch*.33*fh,smoothstep(.0,1.1,f)*(.004+.008*n2+.006*n3*lmp));th=max(th,cl);
    float ru=pmN(vec2(q.x*61.+n2*1.6,y*2.+n1*3.)),rv=smoothstep(.68,.78,ru)*smoothstep(.35,.6,pmN(q*vec2(8.,3.)+41.));veil*=1.-.65*rv;veil+=.30*smoothstep(.52,.66,ru)*(1.-smoothstep(.68,.76,ru))*veil;th*=1.-.45*rv*smoothstep(.9,1.2,y);}
  else{/* what looks up catches what comes down: thick on steps and bumpers, specks on the bonnet, the roof, the rack */
    float f=(.62+.62*k-y)*2.4+(n1-.5)*1.2+(n2-.5)*.9+rag*.4;if(nl.y<0.)f=(.55+.7*k-y)*2.4+(n1-.5)*.8+(n2-.5)*.6;th=smoothstep(.0,.35,f)*sat(k*4.);veil=smoothstep(-1.6,.3,f)*(.3+.7*n2)*.9;
    float up=mix(1.,.45,smoothstep(1.2,2.0,y))*(1.-.35*smoothstep(.9,-.6,p.x)*step(1.2,y));c=pmC(q*12.,up*(.03+.30*k*k+.08*k),1.3,fp*12.,(n3-.5)*.9);float cl=c.x,ch=c.y*.08;c=pmC(q*38.,up*(.05+.62*k),1.2,fp*38.,0.);cl=max(cl,c.x);ch=max(ch,c.y*.026);h=max(ch*.33*fh,smoothstep(.0,1.1,f)*(.004+.007*n2+.005*n3*lmp));th=max(th,cl);veil=max(veil,.35*k*n2*up);}
  veil=sat(veil);if(fine>0.){float g=pmN(q*210.)*.6+pmN(q*410.)*.4;if(fp<.0008)g=mix(g,pmN(q*930.),.45);veil=mix(veil,veil*.55+.75*smoothstep(1.-veil,1.25-veil,g+.22),fine*smoothstep(.0030,.0010,fp));}return vec4(th,sat(veil)*sat(k*2.2),h,n1*.45+n2*.35+n3*.2);}
/* tyres full of mud: the grooves shut, the wall smeared from the edge inward */
vec4 lnMudTyre(vec3 nl,float k){float r=length(vL.xy),s=sign(vL.z)*9.;vec2 pt=vL.xy+vL.z*vec2(.6,.8);float n1=pmN(pt*6.5+s),n2=pmN(pt*25.+s),n3=pmG(pt*30.+s+n2),fl=smoothstep(.75,.45,abs(nl.z));
  float gv=smoothstep(.0,.012,.437+.030*k+.012*(n2-.5)+.006*(n3-.5)-r),wall=smoothstep(.0,.30,k*1.25+(r-.45)*mix(9.,3.2,k)+(n1-.5)*.8+(n2-.5)*.6+(n3-.5)*.25),th=sat(mix(wall,max(gv,.55*wall*n2*k),fl*step(.40,r)))*sat(k*4.);
  vec2 c=pmC(pt*18.+s,.15+.6*k,1.,gFP*18.,(n3-.5)*.8);th=max(th,c.x*sat(k*3.)*(1.-fl));return vec4(th,0.,th*(.003+.005*n2+.002*n3)+c.y*.012,n1*.45+n2*.3+n3*.25);}
/* water on the paint and on the glass: beads, and on upright sheets here and there one that has run and left its track. w how wet; a height in metres */
float lnDrops(vec3 p,vec3 nl,float fp,float w){float f=1.-smoothstep(.0014,.0050,fp);if(f<=0.||w<.03)return 0.;vec3 a=abs(nl);vec2 q=a.z>.6?p.xy+vec2(p.z>0.?0.:31.,0.):a.x>.6?p.zy+vec2(p.x>0.?57.:77.,3.):p.xz+vec2(0.,113.);
  vec2 c=pmC(q*vec2(71.,60.)+3.,w*.42,1.,fp*64.,(pmN(q*170.)-.5)*.35);float h=c.y*.0075;c=pmC(q*149.+11.,w*.75,1.,fp*149.,0.);h=max(h,c.y*.0036);
  if(a.y<.6){float x=q.x*23.+.30*sin(q.y*11.+q.x*4.)+.14*sin(q.y*37.+q.x*9.),i=floor(x),d=(fract(x)-.5)/23.,u=pmH(vec2(i,3.));if(u<w*.7){float y=q.y-floor(q.y/.61+u*9.)*.61+u*5.49,e=mod(q.y+u*7.,.61),l=.10+.36*pmH(vec2(i,17.)),wd=.0011+.0012*u,t=1.-smoothstep(l*.7,l,e);
    float tr=max(0.,1.-d*d/(wd*wd))*t*step(.004,e)*(.35+.65*pmN(vec2(i*3.,e*90.)));vec2 b=vec2(d,(e-.004)*.8);float hd=max(0.,1.-dot(b,b)/(.0034*.0034));h=max(h,max(tr*.0008,sqrt(hd)*.0021));}}
  return h*f;}
/* ---------- the wall of a tyre, as a height: rings, letters, two milled bands */
#define TY_LET(a,v,ds) textureGrad(uTyT,vec2((a)*.31830989,.5+.5*clamp(v,.01,.99)),vec2((ds)/1.09,0.),vec2(0.,(ds)/.124)).r
float tyreH(float r,float a){float h=smoothstep(.004,.0,abs(r-.268))*.6+smoothstep(.003,.0,abs(r-.281))*.4+smoothstep(.003,0.,abs(r-.392))*.5;
  h+=smoothstep(.0,.004,r-.396)*smoothstep(.004,0.,r-.408)*(.5+.5*sin(a*220.))*.7+smoothstep(.0,.003,r-.292)*smoothstep(.003,0.,r-.300)*(.5+.5*sin(a*300.))*.35;
  float v=(r-.313)/.062;return v>0.&&v<1.?h+TY_LET(a,v,gFP)*1.1:h;}
void lnTyre(mat3 Mr,inout vec3 N,inout vec3 Ng,inout vec3 alb,inout float spec,inout float shin){float r=length(vL.xy),fade=1.-smoothstep(.0025,.012,gFP);vec3 Nl=transpose(Mr)*Ng;float sw=smoothstep(.55,.8,abs(Nl.z))*step(r,.43);
  alb=vec3(.026,.0255,.025)*(.85+.3*vn3(vL*55.));spec=.12+.42*uFin.x;shin=4.;if(sw*fade<.01)return;
  float s=-sign(determinant(Mr))*sign(vL.z),a=atan(vL.y,vL.x)*s,e=max(.0012,gFP*.5),h=tyreH(r,a),hr=tyreH(r+e,a),ha=tyreH(r,a+e/r);vec3 er=vec3(vL.xy/r,0.),et=vec3(-er.y,er.x,0.)*s;
  N=normalize(N-Mr*(er*(hr-h)+et*(ha-h))/e*.0021*sw*fade);alb*=1.+.35*sat(h)*sw*fade;shin=mix(4.,9.,sat(h)*sw);
  /* white once, worn since */
  float v=(r-.313)/.062;if(v>0.&&v<1.)alb=mix(alb,vec3(.40,.39,.37)*(.6+.5*vn3(vL*90.)),TY_LET(a,v,gFP)*sw*fade*mix(.07,.50,smoothstep(.22,.62,vn3(vL*vec3(31.,31.,7.))*.65+vn3(vL*140.)*.35)));}
#endif
void lnParts(int m,vec3 V,bool tyre,inout vec3 N,inout vec3 Ng,inout vec3 alb,inout vec3 emc,inout float spec,inout float shin,inout float metal,inout float clear,inout float clearR){
  mat3 Mr=mat3(uM);float on=uLamps,z=abs(vL.z);
#ifdef LAP
  lnW=min(.5,.45*length(fwidth(Ng)));if(lnW<.02)lnW=0.;
  if(tyre){if(m==76||m==77||m==6)lnTyre(Mr,N,Ng,alb,spec,shin);
    /* black rims, but not black holes: satin, with a little light on the spokes */
    else if(m==12||m==72){alb=m==12?uRim*.55+vec3(.022):max(alb,vec3(.026,.0262,.027));spec=.8;shin=9.;metal=m==12?.6:.2;clear=.35;clearR=.30;}}
#else
  if(tyre){if(m==76||m==77||m==6){alb=vec3(.021,.0205,.020)*(.85+.3*vn3(vL*55.));spec=.12+.25*uFin.x;shin=4.;}}
#endif
  else if(m==81||m==96||m==108||m==83||m==98||m==82||m==7||m==10){
    vec3 Vl=normalize(transpose(Mr)*V);
    if(m==81&&vL.x>1.&&(vL.x>2.2&&vL.y>1.1||vL.x<1.2)){
      /* a mirror bowl cut in facets, with the bulb seen in it */
      vec4 q=lampAt(vL);vec2 p=(vec2(z,vL.y)-q.xy)/q.z;float x0=vL.x>2.?2.268:1.032,xx=(vL.x-x0)/q.z,an=atan(p.y,p.x),r=length(p);float ca=(floor(an*2.8647890)+.5)/2.8647890,cr=(min(floor(r*3.),2.)+.5)/3.;vec2 c=vec2(cos(ca),sin(ca))*cr,w=mix(p,c*1.02,.62);
      float sz=vL.z<0.?-1.:1.;vec3 nb=normalize(vec3(.62,-w.y,-w.x*sz)),B=vec3(.62,0.,0.),rf=reflect(-Vl,nb),tb=normalize(B-vec3(xx,p.y,p.x*sz));float g=max(dot(rf,tb),0.);r=min(r,.999);
      emc=vec3(1.,.90,.72)*on*uFin.y*(.10*pow(g,3.)+2.2*pow(g,26.)+14.*pow(g,300.)+.35*beamK(Vl.x)+3.*smoothstep(.20,.05,length(vec2(xx-.45,r))));N=normalize(Mr*nb);alb=vec3(.86);metal=1.;spec=1.;shin=900.;clear=0.;}
    else if(m==96){emc=vec3(1.,.95,.86)*on*uFin.y*(1.4+1.6*beamK(Vl.x));alb=vec3(.7,.62,.25);metal=0.;}
    else if(m==108){
      /* the lamps' front glasses. Round: upright ribs with a plain window in the middle. A pod: nine cups */
      vec4 k=lampAt(vL);float sz=vL.z<0.?-1.:1.;vec2 p=(vec2(z,vL.y)-k.xy)/k.z,v2=vec2(Vl.z*sz,Vl.y);vec3 lc=k.w>.5?vec3(1.,.955,.88):vec3(1.,.90,.72);float fd=1.-smoothstep(.002,.007,gFP);
      if(k.w<.5){float r=length(p),rb=fract(p.x*4.5+.5)-.5;vec2 t=vec2(rb*.55*fd,0.);if(r<.30)t*=.15;vec3 w=normalize(Vl+vec3(0.,t.y,t.x*sz));emc=lc*(beamK(w.x)*.5+beamK(Vl.x)*.5)*(.55+.45*cos(rb*6.28)*fd)*smoothstep(1.02,.90,r)*(.55+.6*exp(-r*r*2.6));N=normalize(N+Mr*vec3(0.,0.,rb*.35*fd*sz));alb=vec3(.10);}
      else{float pt=vL.y>2.?.024:.020;vec2 q=vec2(z,vL.y)-k.xy,qq=q+v2/max(Vl.x,.3)*.004,id=clamp(floor(qq/pt+.5),-1.,1.),l=(qq-id*pt)/(pt*.5);float r=length(l),cup=mix(.7,smoothstep(1.04,.92,r),fd);vec2 o=v2/max(Vl.x,.25)*.55;emc=lc*cup*(beamK(Vl.x)*(.35+.65*(1.-min(r*r,1.)*.7))+.16*exp(-dot(l+o,l+o)*3.2)+.03);alb=vec3(.10*(1.-cup)+.03);}
      emc*=on*uFin.y*3.;}
    else if(m!=81){
      /* red and amber lamps: a clear skin, a honeycomb of prisms under it, and lights at the back that move against it as you pass */
      bool red=m==83||m==98||m==7;vec3 Nl=transpose(Mr)*Ng;bool back=abs(Nl.x)>.55;vec2 p=back?vec2(z,vL.y):vL.xy,v2=back?vec2(Vl.z*sign(vL.z),Vl.y)/max(abs(Vl.x),.3):Vl.xy/max(abs(Vl.z),.3);
      vec2 d1=p-v2*.007,d2=p-v2*.022;float fd=1.-smoothstep(.0012,.005,gFP);
      vec2 hq=d1*vec2(1.,1.1547)/.0062,hc=vec2(hq.x+hq.y*.5,hq.y),hf=abs(fract(hc)-.5);float hx=mix(.5,1.-smoothstep(.0,.5,max(hf.x,hf.y)),fd);
      float br=red?uBrake:0.,E=0.,base=0.;vec3 lc=red?vec3(1.,.026,.010):vec3(1.,.36,.03),deep=red?vec3(.16,.003,.002):vec3(.30,.085,.006);
      if(red&&vL.x<-2.1&&vL.y>1.1&&vL.y<1.5){vec2 c=back?vec2(.777,1.333):vec2(-2.27,1.333),hs=back?vec2(.080,.052):vec2(.065,.052),q=abs(d2-c)-hs;float sd=length(max(q,0.))+min(max(q.x,q.y),0.),wd=max(.0055,gFP*.8);
        float tube=exp(-pow(abs(sd+.010)/wd,2.))*.0055/wd*1.3,halo=exp(-abs(sd+.010)/.018);vec2 g=(d2-c)/.0235,gi=clamp(floor(g+.5),vec2(-2.,-1.),vec2(2.,1.));float dt=length(g-gi);
        E=on*(tube*2.1+halo*.30)+br*(tube*3.+mix(1.2,exp(-dt*dt*14.)*7.,fd)+exp(-dt*2.2)*1.1+.5);base=.05*on+.3*br;
#ifdef LAP
        E=on*(tube*2.1+halo*.30)+br*(tube*3.4+mix(.42,exp(-dt*dt*16.)*3.4,fd)+exp(-dt*2.4)*.28+.05);base=.05*on+.08*br;
#endif
        }
      else{float g=(p.x-v2.x*.012)/.0165,dt=abs(fract(g)-.5);E=(on*(red?.9:1.)+br*3.)*(mix(.5,exp(-dt*dt*34.)*1.5,fd)+.28);base=.04*on;}
#ifdef LAP
      lc=red?vec3(1.,.016,.007):lc;
#endif
      emc=lc*(E*mix(.72,1.35,hx)+base*hx)*(m==98?.12:1.);
#ifdef LAP
      if(!red&&vL.x<-2.)emc*=.22;   /* (the tail's amber strip is an indicator: it only catches light) */
#endif
      alb=deep*(.6+.9*hx);metal=0.;spec=.6;shin=60.;clear=1.;clearR=.02;}}
  else{
    if(vL.x>2.26&&vL.x<2.36&&vL.y>1.1&&length(vec2(min(abs(z-.565),abs(z-.715)),vL.y-1.185))<.021)emc=vec3(1.,.86,.62)*on*uFin.y*(3.+9.*sat((transpose(Mr)*V).x));   /* the bulb itself */
    /* black plastic and black metal have a skin that shines a little: light from the bright water and the horizon shows their shape */
    if(m==13||m==14||m==27||m==72||m==78||m==87||m==88||m==94||m==95||m==100||m==102||m==103||m==104){float g=vn3(vL*160.),d=1.-smoothstep(.02,.12,lum(alb)),b=uFin.x*(1.-metal);alb=mix(alb,max(alb,vec3(.052,.051,.052)*(.8+.4*g)),b*d);spec=mix(spec,max(spec,1.7),b);shin=mix(shin,max(shin,9.),b);lnK=1.+1.1*b;}
#ifdef LAP
    if(m==13||m==95||m==94){alb*=mix(1.,.62,uFin.x);lnK=.85;shin=min(shin,7.);}else if(m==103){lnK=.9;shin=min(shin,7.);}   /* arches, sills, flaps, bars: near black, only their edges shine a little */
    /* the painted sheet seen from the cabin is trim, not paint */
    if(m==1&&z<.93&&vL.y>.75){vec3 l=transpose(Mr)*Ng;if(z>.6&&l.z*sign(vL.z)<-.3&&vL.x<1.05||vL.y>1.80&&l.y<-.5||vL.x<-1.95&&l.x>.3){alb=vec3(.016,.0165,.018);metal=0.;clear=0.;spec=.1;shin=4.;lnN0=N=Ng;}}
#endif
    /* the steel bars and plates are powder coated: satin, a soft sheen */
    if(m==103){clear*=mix(1.,TR_BAR,uFin.x);clearR=mix(clearR,max(clearR,.42),uFin.x);
#ifdef LAP
      clearR=max(clearR,.55);
#endif
      }
#ifdef LAP
    /* a fine grain in the powder; and a coat of varnish is never quite flat */
    if(m==103&&gFP<.004)N=normalize(N+(vec3(vn3(vL*420.),vn3(vL*420.+9.),vn3(vL*420.+21.))-.5)*.10*(1.-smoothstep(.0008,.004,gFP))*uFin.x);
    if(m==1&&gFP<.01)Ng=normalize(Ng+(vec3(vn3(vL*150.),vn3(vL*150.+9.),vn3(vL*150.+21.))-.5)*.0065*(1.-smoothstep(.003,.01,gFP)));
    /* the grille: its mesh is finer than a dot from a few metres off, and what lies behind it mirrored the sky through every hole: now it is dark in there, and the mesh melts into that */
    if(vL.x>2.285&&vL.x<2.347&&z<.41&&vL.y>1.035&&vL.y<1.22){if(m==72){alb=vec3(.0045);spec=.03;shin=2.;clear=0.;}else if(m==92){float f=smoothstep(.0012,.0040,gFP);clear*=1.-f;spec=mix(spec,.10,f);shin=mix(shin,4.,f);alb=mix(alb,vec3(.007),f);metal*=1.-f;if(f>.02)Ng=lnN0=N=normalize(mix(N,Mr*vec3(.98,.2,0.),f*.95));}lnDk=1.;}
    /* the rope on the winch: turn by turn close by, one smooth drum from further off */
    if(m==27&&vL.x>2.49&&z<.152&&vL.y>.845&&vL.y<.98){float f=smoothstep(.0025,.0065,gFP);Ng=N=normalize(mix(N,Mr*normalize(vec3(vL.x-2.570,vL.y-.912,0.)),f));alb=mix(alb,vec3(.016),f);clear*=1.-f;}
    /* the badge front and back: a matt black oval with his name in bone, no varnish to mirror a blue sky, so it can never pass for a maker's mark. From far off the letters melt into it */
    {vec2 bf=vec2(vL.z/.0765,(vL.y-1.150)/.0315),br=vec2(vL.z/.0680,(vL.y-1.3475)/.0285);bool fb=vL.x>2.335&&vL.x<2.38&&dot(bf,bf)<1.,rb=vL.x<-2.335&&vL.x>-2.40&&dot(br,br)<1.;if((fb||rb)&&m!=103){alb=vec3(.010,.010,.011);spec=.03;shin=3.;metal=0.;emc=vec3(0.);clear=0.;lnDk=1.;lnN0=N=Ng=normalize(Mr*vec3(fb?1.:-1.,.12,0.));
      float e=dot(fb?bf:br,fb?bf:br),f=1.-smoothstep(.0014,.0038,gFP);alb=mix(alb,vec3(.10,.095,.085),smoothstep(.78,.84,e)*(1.-smoothstep(.93,.98,e))*f);
      vec2 b=fb?vec2(.104,.030):vec2(.090,.026),p=vec2(.5+(fb?-vL.z:vL.z)/b.x,.5+(vL.y-(fb?1.150:1.3475))/b.y);if(p.x>0.&&p.x<1.&&p.y>0.&&p.y<1.)alb=mix(alb,vec3(.42,.39,.33),mix(.03,smoothstep(.3,.7,textureGrad(uTyT,vec2(.02+p.x*.16,.5*clamp(p.y,.01,.99)),vec2(gFP*.16/b.x,0.),vec2(0.,gFP*.5/b.y)).r),f));}}
    /* the number plate says whose truck it is, in dark letters */
    if((m==22||m==0)&&vL.x<-2.3&&vL.y>1.11&&vL.y<1.205&&z<.17){alb=vec3(.60,.59,.55);spec=.35;shin=60.;metal=0.;emc=vec3(0.);vec2 p=vec2(.5+vL.z/.236,(vL.y-1.127)/.060);
      if(p.x>0.&&p.x<1.&&p.y>0.&&p.y<1.)alb=mix(alb,vec3(.020,.022,.030),smoothstep(.3,.7,textureGrad(uTyT,vec2(.02+p.x*.16,.5*clamp(p.y,.01,.99)),vec2(gFP*.68,0.),vec2(0.,gFP*8.3)).r));}
#endif
#ifdef LAP
    if(lnDk<.5)
#endif
    alb=max(alb,vec3(.018,.0182,.019));}}
/* light from all round: what the mirror box round the truck sees in that direction, blurred to nothing but colour */
#ifdef LAP
/* what still glows in fresh mud: not a coat of paint but wet dark lumps with the light in them, only in the freshest places, a bright heart in a deep blue rim, and a thin line where a lump hangs over.
   th how thick it lies, h how high it stands (m), dn how much it leans down, gl how fresh (0 to 1) */
vec3 lnGlow(vec3 p,float th,float dn,float gl,float fp){float a=pmN(p.xy*6.1+p.z*3.7+4.)*.62+pmN(p.xy*17.+p.z*9.)*.38,b=pmN(p.xy*51.+p.z*23.),f=smoothstep(.53,.82,a+.12*(b-.5))*smoothstep(.40,.90,th),c=f*f*(.45+.9*b);
  float e=smoothstep(.12,.70,dn)*smoothstep(.42,.60,a)*smoothstep(.3,.8,th)*(1.-smoothstep(.004,.012,fp))*.35;return (uCoatGc*vec3(.35,.30,.80)*(f*.55+e)+uCoatGc*vec3(1.2,1.1,1.)*c*.75)*gl;}
vec3 lnBack(vec3 N,vec3 P){vec3 c=vec3(0.);for(int i=0;i<2;i++){vec3 L=uBoP[i].xyz-P;float d2=dot(L,L);c+=uBoC[i]*max(dot(N,L)*inversesqrt(d2)*.8+.2,0.)/(d2+uBoP[i].w);}return c;}
#endif
vec3 lnAmb(Surf s){vec3 a=textureLod(uProbe,normalize(s.N+vec3(0.,.45,0.)),uProbeLod-.6).rgb;
#ifdef LAP
  a+=lnBack(s.N,s.P);
#endif
  return mix(ambient(s),a*s.diff*s.ao*1.8*(1.+.8*uFin.x)*mix(1.9,1.,sat(lum(s.diff)*4.)),.85);}
#endif
