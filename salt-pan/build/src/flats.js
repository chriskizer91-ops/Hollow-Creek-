/* =====================================================================================
   SALT PAN: THE FLATS. All the land there is outside the island, for ever in every direction: one shallow sheet of sea
   at level 0 over a bed made only out of the place. Three value noises and a few sines a point, so that a picture on
   the graphics card can work the same bed out by itself (hs is whole numbers only: it comes out the same there).
   o.h the bed over the sea's level (under 0: that deep), then what it is made of: o.crust salt crust, o.silt pan mud,
   o.glow the mud that glows, and firm sand for the rest: the four add up to 1.
     n1 (1,250 m) is only there for the line where it is one half: long, winding, never ending: the channels.
        d is how far off that line a spot is, in metres: the noise's distance from a half over how steeply it changes.
     n2 (420 x 150 m, lying aslant) are the dry bars, long and all one way, as wind and tide leave them.
     n3 (520 m) is the country: crust (low), firm sand, pans (over .60), wheel deep (over .80).
   ===================================================================================== */
/* the field of glowing mud, a kilometre off the camp's beach: u, v, half as long, half as wide */
const SP_GLOW={u:260,v:1790,a:360,b:250};
/* a dry, dead level bar of crust, 1,200 m long and 130 m wide: not on any map. The test drives are measured on it */
const SP_TEST={u:300,v0:-2760,v1:-1560,hw:60};
function spFlats(u,v,o){
  /* the lines bend: the place is pushed about by slow waves first */
  const a=u+74*Math.sin(v/190+1.3)+27*Math.sin((u+v)/83),b=v+74*Math.sin(u/230+.4)+27*Math.sin((u-v)/97);
  /* n1 and how steeply it changes (vn, with its slope) */
  const x=a/1250+.31,z=b/1250-.17,ix=Math.floor(x),iz=Math.floor(z),fx=x-ix,fz=z-iz,ux=fx*fx*(3-2*fx),uz=fz*fz*(3-2*fz),
    q0=hs(ix,iz,961),q1=hs(ix+1,iz,961)-q0,q2=hs(ix,iz+1,961)-q0,q3=hs(ix+1,iz+1,961)-q0-q1-q2,
    gx=6*fx*(1-fx)*(q1+q3*uz),gz=6*fz*(1-fz)*(q2+q3*ux),d=1250*Math.abs(q0+q1*ux+q2*uz+q3*ux*uz-.5)/(.12+Math.sqrt(gx*gx+gz*gz)),
    n2=vn((a*.8+b*.6)/420+7.3,(b*.8-a*.6)/150-2.1,962),n3=vn((a*.84-b*.54)/520-3.4,(a*.54+b*.84)/520+5.2,963);
  /* the channels: none within a kilometre of the island (it has its own); here and there one shoals and can be crossed */
  const r=Math.sqrt(u*u+v*v),gu=(u-SP_GLOW.u)/SP_GLOW.a,gv=(v-SP_GLOW.v)/SP_GLOW.b,field=sst(1.12,.86,Math.sqrt(gu*gu+gv*gv)+.5*(n3-.5)+.3*(n2-.5)),open=1-field,
    ch=sst(1000,1350,r)*open*sst(.10,.36,.5+.5*Math.sin((u-.6*v)/410+2*n3)),w=15+10*n2,D=.44+.52*sst(.40,.85,n2);
  let clear=(1-ch*sst(w+95,w+40,d))*open;
  /* the holes: one in six square kilometres, never in a bar. A shelf again, then 1.7 m: only a snorkel gets through */
  const cx=Math.floor(u/1500),cz=Math.floor(v/1500),k=hs(cx,cz,964);let hole=0,drop=0;
  if(k<.36&&r>1500){const hx=u-(cx+.32+.36*hs(cx,cz,965))*1500,hz=v-(cz+.32+.36*hs(cx,cz,966))*1500,R=15+22*k,e=Math.sqrt(hx*hx+hz*hz);
    if(e<R+90){hole=sst(R+38,R+16,e)*open;drop=sst(R+3,R*.35,e)*open;clear*=sst(R+40,R+90,e);}}
  /* the country: a finger deep; the pans 8 to 11 cm; wheel deep; the bars dry, up to 8 cm over the water */
  const deep=sst(.80,.92,n3)*open,shelf=ch*sst(w+44,w+18,d),bar=sst(.63,.76,n2)*sst(.66,.56,n3)*clear;
  let h=-.047-.010*n2-.045*sst(.58,.70,n3)*open-.29*deep;h+=(.072-h)*bar;
  /* (the swells: a centimetre in sixty metres. The eye sees them in the water's edge, the truck does not feel them) */
  h+=.006*Math.sin(u/9.5+v/23+2*n3)+.005*Math.sin(v/11-u/31);
  /* each channel: first a shelf, wheel deep, twenty metres wide; then the drop, .8 to 1.35 m in the middle */
  h-=.33*shelf+D*ch*sst(w+5,w*.4,d)+.36*hole+1.24*drop;
  /* what the bed is: crust where it dries out and over the low country, mud where it is deep, glowing mud along the
     channels' shelves for stretches and all over its field; firm sand is the rest */
  const mud=Math.max(deep,shelf,hole),glow=Math.max(field,shelf*sst(.35,.6,.5+.5*Math.sin((u+.7*v)/260)));
  let crust=Math.max(bar,sst(.50,.40,n3))*(1-mud)*(1-glow);
  /* the test strip */
  {const T=SP_TEST,eu=Math.max(0,Math.abs(u-T.u)-T.hw),ev=Math.max(0,T.v0-v,v-T.v1),e=Math.sqrt(eu*eu+ev*ev);if(e<200){const t=sst(40+150*n2,8,e);h+=(.10-h)*t;crust+=(1-crust)*t;o.silt=mud*(1-glow)*(1-t);o.glow=glow*(1-t);}else{o.silt=mud*(1-glow);o.glow=glow;}}
  o.h=h;o.crust=crust;return o;}
