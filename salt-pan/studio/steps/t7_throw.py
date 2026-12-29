"""Spray, dust and thrown mud on the film set (src/throw.js, src/throw.glsl). Asks SET.on and SET.film.spray first: false shows the game's own."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/../src/'
src=lambda n:open(SRC+n,encoding='utf8').read().rstrip('\n')
def apply(r,S):
    r("const BOOT={};\ntry{rutInit();",src('throw.js').replace('@@THROW_GLSL@@',src('throw.glsl'))+"\nconst BOOT={};\ntry{rutInit();")
    # every step of a take is written down as the spray sees it (and once more while an older one is played through from its beginning)
    r("function mark(i){const t=GAME.car,v=GAME.voice;","function mark(i){THROW.note(i);const t=GAME.car,v=GAME.voice;")
    r("go(q,uploads);S.at=i+1;if(CAM.cut)recam();","go(q,uploads);S.at=i+1;THROW.note(S.at);if(CAM.cut)recam();")
    # in the game's own place
    r("function particles(R,U){S.n=0;if(!awake())return;","function particles(R,U){S.n=0;if(THROW.mine()){THROW.particles(R,U);return;}if(!awake())return;")
    r("function mirror(R,U2,M,w,h){if(!awake())return;","function mirror(R,U2,M,w,h){if(THROW.mine()){THROW.mirror(R,U2,M,w,h);return;}if(!awake())return;")
    # its dust, its puffs and its clods likewise
    r("if(DEVW.off.fx||showActive())return;\n    let n=0,ns=0;","if(DEVW.off.fx||showActive()||THROW.mine())return;\n    let n=0,ns=0;")
    r("if(SET.on)return MODELS.clods();","if(THROW.mine())return THROW.lumps();if(SET.on)return MODELS.clods();")
    # the lumps are earth (57: a stuff of their own, src/throw.js gives it to them, and in the fourth number of the colour how wet they are). Crumbly in itself, dark where it is dented, with the dull shine of a
    # film of water if it is wet. What throws back so little head on (under two hundredths) has pores: it has no bright rim either
    r("  Surf s;s.P=vP;s.V=V;s.N=N;s.Nc=Ng;s.ao=ao;s.spec=mlSpec*","""#if !defined(TRUCK)&&!defined(PROBE)
  if(m==57){float wt=clamp(vC.a,0.,1.),sz=1.-smoothstep(.0008,.004,gFP),a=vn3(vL*170.+3.),b=vn3(vL*520.+9.),h=(a*.0016+b*.0006)*sz;em=0.;
    vec3 ra=cross(dPy,N),rb=cross(N,dPx),g=(dFdx(h)*ra+dFdy(h)*rb)*sign(dot(dPx,ra))/max(abs(dot(dPx,ra)),1e-9);N=normalize(N-g*inversesqrt(1.+dot(g,g)));
    alb*=mix(1.,.62+.50*a+.30*b,sz);ao*=mix(.80,.55+.45*a,sz)*(.72+.28*(N.y*.5+.5));spec=mix(.03,.17,wt);shin=mix(3.,7.,wt);}
#endif
  Surf s;s.P=vP;s.V=V;s.N=N;s.Nc=Ng;s.ao=ao;s.spec=mlSpec*""")
    r("vec3 ew=envBRDF(s.F0,NoV,s.rough);float so=","vec3 ew=envBRDF(s.F0,NoV,s.rough);if(m==57)ew*=.55*clamp(50.*s.F0.g,0.,1.);float so=")
    # rings where the drops come down: into the picture of the touched water
    r("function paint(U,w,h,gate){if(!S.ready||!S.on)return false;","function paint(U,w,h,gate){THROW.rings(U);if(!S.ready||!S.on)return false;")
