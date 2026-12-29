"""Spray, dust and thrown mud on the film set (src/throw.js, src/throw.glsl). Asks SET.on and SET.film.spray first: false shows the game's own."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/../src/'
src=lambda n:open(SRC+n,encoding='utf8').read().rstrip('\n')
def apply(r,S):
    r("const BOOT={};\ntry{rutInit();",src('throw.js').replace('@@THROW_GLSL@@',src('throw.glsl'))+"\nconst BOOT={};\ntry{rutInit();")
    # every step of a take is written down as the spray sees it (and once more while an older one is played through from its beginning)
    r("function mark(i){const t=GAME.car,v=GAME.voice;","function mark(i){THROW.note(i);const t=GAME.car,v=GAME.voice;")
    r("go(q,uploads);S.at=i+1;if(CAM.cut)recam();","go(q,uploads);S.at=i+1;THROW.note(S.at);if(CAM.cut)recam();")
    # how long the shutter of this picture is open
    r("const from=to-dt*speed*shutter;let i=0;","const from=to-dt*speed*shutter;let i=0;S.shut=to-from;")
    r("OPTIC.set(soft);S.dt=0;let i=0;OPTIC.shoot(sub,","OPTIC.set(soft);S.dt=0;S.shut=0;let i=0;OPTIC.shoot(sub,")
    # in the game's own place
    r("function particles(R,U){S.n=0;if(!awake())return;","function particles(R,U){S.n=0;if(THROW.mine()){THROW.particles(R,U);return;}if(!awake())return;")
    r("function mirror(R,U2,M,w,h){if(!awake())return;","function mirror(R,U2,M,w,h){if(THROW.mine()){THROW.mirror(R,U2,M,w,h);return;}if(!awake())return;")
    # its dust, its puffs and its clods likewise
    r("if(DEVW.off.fx||showActive())return;\n    let n=0,ns=0;","if(DEVW.off.fx||showActive()||THROW.mine())return;\n    let n=0,ns=0;")
    r("if(SET.on)return MODELS.clods();","if(THROW.mine())return THROW.lumps();if(SET.on)return MODELS.clods();")
    # rings where the drops come down: into the picture of the touched water
    r("function paint(U,w,h,gate){if(!S.ready||!S.on)return false;","function paint(U,w,h,gate){THROW.rings(U);if(!S.ready||!S.on)return false;")
