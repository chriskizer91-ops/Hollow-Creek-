#ifdef TRUCK
/* ================= SALT PAN: THE TRUCK'S FINISH =================
   (from the film: lantern-engine, drive/parts/lens.js) paint with flakes under a clear coat that mirrors the sky and the bright line of the horizon, lamps
   with a bowl and a bulb in them, red lamps with prisms, black plastic with a skin, rubber that shines when it is wet. Only trucks are painted with it: the
   ground's part of the shader is left out */
uniform mat4 uM;uniform vec4 uFloor,uCoatGl;uniform vec3 uCoatGc;uniform vec2 uFin;   /* the floor under the truck; the blue in the fresh mud, wheel by wheel; its light; body, lamps */
vec3 lnN0=vec3(0.);float lnK=1.;
/* how strongly a lamp shines along a line that leaves it c=cos(angle) from straight ahead */
float beamK(float c){c=max(c,0.);return .05+.45*pow(c,5.)+4.*pow(c,36.)+30.*pow(c,420.);}
/* which lamp of the front is this dot part of: middle (z,y), half its size, 0 round with a mirror bowl, 1 a pod of nine small ones */
vec4 lampAt(vec3 p){float z=abs(p.z);if(p.y>2.1)return vec4(z<.33?.17:.5,2.22,.044,1.);if(p.x>2.5)return vec4(.6,.942,.040,1.);if(p.x>2.2)return vec4(z<.64?.565:.715,1.185,.050,0.);return vec4(.853,1.487,.047,0.);}
/* what a shiny place sees in direction R: the sky above, below it the floor where the line really meets it, darker under the truck itself */
vec3 lnEnv(vec3 R,vec3 P,float rough){vec3 d=R;float oc=1.;if(R.y<-.015){float t=min((P.y-uFloor.w)/-R.y,90.);vec3 h=P+R*t;d=normalize(h-uFloor.xyz+vec3(0.,1e-3,0.));oc=carOcc(vec3(h.x,uFloor.w+.04,h.z));}
  vec3 b=textureLod(uProbe,d,rough*uProbeLod).rgb*mix(.18,1.,oc);float k=smoothstep(-.01,.03,R.y)*(1.-smoothstep(.16,.36,rough));if(k>0.)b=mix(b,skyDome(R,rough*7.+max(rough-.12,0.)*9.),k);return b;}
/* metal flakes: always about a dot and a half wide on the screen, finer ones melting together as they get far */
void lnPaint(vec3 pc,inout vec3 alb,inout vec3 N,vec3 V,inout float mt){float o=max(log2(max(gFP,1e-6)*1.3/.0007),0.);vec3 c=floor(vL/(.0007*exp2(floor(o)))),n=vec3(h13(c),h13(c+17.1),h13(c+31.7))-.5;
  float NoV=max(dot(N,V),0.),y=lum(pc),e=pow(1.-NoV,1.6);lnN0=N;N=normalize(N+n*.11*pow(.60,o)*uDetail);mt=mix(.55,.28,sat(y*1.3));
  alb=pc*mix(vec3(1.02,1.,.965),vec3(.90,.985,1.06),e*sat(y*1.6));alb*=1.-.35*e*(1.-sat(y*1.4));}
void lnParts(int m,vec3 V,bool tyre,inout vec3 N,inout vec3 Ng,inout vec3 alb,inout vec3 emc,inout float spec,inout float shin,inout float metal,inout float clear,inout float clearR){
  mat3 Mr=mat3(uM);float on=uLamps,z=abs(vL.z);
  if(tyre){if(m==76||m==77||m==6){alb=vec3(.021,.0205,.020)*(.85+.3*vn3(vL*55.));spec=.12+.25*uFin.x;shin=4.;}}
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
        E=on*(tube*2.1+halo*.30)+br*(tube*3.+mix(1.2,exp(-dt*dt*14.)*7.,fd)+exp(-dt*2.2)*1.1+.5);base=.05*on+.3*br;}
      else{float g=(p.x-v2.x*.012)/.0165,dt=abs(fract(g)-.5);E=(on*(red?.9:1.)+br*3.)*(mix(.5,exp(-dt*dt*34.)*1.5,fd)+.28);base=.04*on;}
      emc=lc*(E*mix(.72,1.35,hx)+base*hx)*(m==98?.12:1.);alb=deep*(.6+.9*hx);metal=0.;spec=.6;shin=60.;clear=1.;clearR=.02;}}
  else{
    if(vL.x>2.26&&vL.x<2.36&&vL.y>1.1&&length(vec2(min(abs(z-.565),abs(z-.715)),vL.y-1.185))<.021)emc=vec3(1.,.86,.62)*on*uFin.y*(3.+9.*sat((transpose(Mr)*V).x));   /* the bulb itself */
    /* black plastic and black metal have a skin that shines a little: light from the bright water and the horizon shows their shape */
    if(m==13||m==14||m==27||m==72||m==78||m==87||m==88||m==94||m==95||m==100||m==102||m==103||m==104){float g=vn3(vL*160.),d=1.-smoothstep(.02,.12,lum(alb)),b=uFin.x*(1.-metal);alb=mix(alb,max(alb,vec3(.052,.051,.052)*(.8+.4*g)),b*d);spec=mix(spec,max(spec,1.7),b);shin=mix(shin,max(shin,9.),b);lnK=1.+1.1*b;}
    /* the steel bars and plates are powder coated: satin, a soft sheen */
    if(m==103){clear*=mix(1.,.40,uFin.x);clearR=mix(clearR,max(clearR,.42),uFin.x);}
    alb=max(alb,vec3(.018,.0182,.019));}}
/* light from all round: what the mirror box round the truck sees in that direction, blurred to nothing but colour */
vec3 lnAmb(Surf s){vec3 a=textureLod(uProbe,normalize(s.N+vec3(0.,.45,0.)),uProbeLod-.6).rgb;return mix(ambient(s),a*s.diff*s.ao*1.8*(1.+.8*uFin.x)*mix(1.9,1.,sat(lum(s.diff)*4.)),.85);}
#endif
