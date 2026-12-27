"""Step 9, part 2. Road flares for the night (src/flares.js): where they stand, how they burn, their smoke, sparks and light; and two lines in the ground's shader,
so that a flare lights the sand and the bed of the shallow water round it."""
import os
HERE=os.path.dirname(os.path.abspath(__file__))
src=lambda n:open(HERE+'/src/'+n,encoding='utf8').read().rstrip('\n')
def apply(r,S):
    r("/* the renderer once, at the boot: its world",src('flares.js')+"\n/* the renderer once, at the boot: its world")
    r("  const sp=R.shadowPass.bind(R);","  FLARES.init();\n  const sp=R.shadowPass.bind(R);")
    r("yardLights(L,t.p,14);","yardLights(L,t.p,14);FLARES.lamps(L,t);")
    r("S.mir=1;SPRAY.mirror(","S.mir=1;FLARES.mirror(R,U2,cutM,w,h);SPRAY.mirror(")
    # the ground under them. (The sheet dims every red lamp, because of the truck's own tail lamps; the flares are lamps uFl.x to uFl.y of the list, and are added here in full)
    r("/* how much of the sky water gives back; a little helped when looking down at it */","""uniform ivec2 uFl;                                              /* which of the lamps are flares: from, to */
vec3 flareLight(vec3 P,vec3 N,vec3 alb){vec3 c=vec3(0.);for(int i=uFl.x;i<uFl.y;i++){vec4 A=uDyn[i*3];vec3 L=A.xyz-P;float d2=dot(L,L),q=1.-d2/(A.w*A.w);if(q<=0.)continue;c+=uDyn[i*3+1].rgb*max(dot(N,L),0.)*inversesqrt(d2)/(d2+.5)*q*q;}return c*alb;}
/* how much of the sky water gives back; a little helped when looking down at it */""")
    r("  col=col*mix(1.,occ,.5)+skyFill(","  if(uFl.y>uFl.x)col+=flareLight(s.P,Nc,mix(alb*vec3(.62,.60,.56)*mix(vec3(1.),thru,.3),alb,cover))*mix(.20,.165,cover)*(1.-.8*F*(1.-cover));\n  col=col*mix(1.,occ,.5)+skyFill(")
