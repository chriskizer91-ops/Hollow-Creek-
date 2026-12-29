"""The film's own models (studio/models): the truck, the palms, the reeds and what lies on the shore. src/models.js draws them, src/film.glsl is their finish.
Everything here asks SET.on first: with the set closed the game is as it was."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/../src/'
src=lambda n:open(SRC+n,encoding='utf8').read().rstrip('\n')
def apply(r,S):
    r("const BOOT={};\ntry{rutInit();",src('models.js').replace('@@FILM_GLSL@@',src('film.glsl'))+"\nconst BOOT={};\ntry{rutInit();")
    # where a film model stands, the game's own is left out: the truck (picture, shadows, mirror) ...
    r("function drawWorldCar(t,v,dirt,far,depth){\n","function drawWorldCar(t,v,dirt,far,depth){\n  if(MODELS.mine(t))return 0;\n")
    # ... the palms (both ways the game lays them; but not in the small pictures round the truck, which show the game's), the reeds, the torches' stakes
    r("for(let i=0;i<T.length;i++){const t=T[i],d=Math.hypot(t.x-e[0],t.cy-e[1],t.z-e[2]);if(d>maxD||","for(let i=0;i<T.length;i++){const t=T[i],d=Math.hypot(t.x-e[0],t.cy-e[1],t.z-e[2]);if(d>maxD||SET.on&&P!==this.PP&&MODELS.palm(i)||",2)
    r("for(let i=b.from;i<b.to;i++){const p=L[i],d=Math.hypot(p[0]-ex,p[2]-ez);\n","for(let i=b.from;i<b.to;i++){if(SET.on&&MODELS.reed(i))continue;const p=L[i],d=Math.hypot(p[0]-ex,p[2]-ez);\n")
    r("const f=S.list[i];if(f.d>95)continue;const k=m++*12;","const f=S.list[i];if(f.d>95||SET.on&&MODELS.torch(f))continue;const k=m++*12;")
    # upside down in the water
    r("LAND.mirror(R,U2,texs,q);APP.carTris=n0;","LAND.mirror(R,U2,texs,q);APP.carTris=n0;if(SET.on)MODELS.mirror(R,U2,texs);")
    # the ground's light on the truck, if the other half (light.glsl, flGround) is there: every direction is asked for the ground it points at, not for one thrown about it. Beside a bright spot
    # (a torch at night) a throw meets it or misses it and the paint stays full of grain; the picture of the ground is taken as broad as the direction's cone anyway
    a="G=flFloor(P,normalize(D.xyz+e*.5),.5,g0);"
    if S().count(a)==1: r(a,"G=flFloor(P,D.xyz,.5,g0);")
    r("if(!TAKES.has)throw Error('no take');const F=HCphoto;","if(!TAKES.has)throw Error('no take');await MODELS.want();const F=HCphoto;")
    # how near the picture begins: a lens in the cabin sees the hands before it, one on the sand the sand
    r("function sasNear(){\n","function sasNear(){\n  if(SET.on)return MODELS.front();\n")
    # the reeds a truck has pushed over belong to the take: they are bent step by step with the driving, kept in its copies, and not by the pictures that happen to be drawn
    r("if(dt>0)this.bend(dt);","if(dt>0&&!TAKES.on&&!TAKES.film)this.bend(dt);")
    r("if(typeof FLARES!=='undefined')FLARES.fell();}finally{TEST_IN=was;","if(typeof FLARES!=='undefined')FLARES.fell();if(REEDS.list)REEDS.bend(H1);}finally{TEST_IN=was;")
    r("if(typeof FLARES!=='undefined')L.push([FLARES,k=>k==='list']);","if(typeof FLARES!=='undefined')L.push([FLARES,k=>k==='list']);if(REEDS.list)L.push([REEDS.st,null],[REEDS.belts,null]);")
    # the clods in the air: rounded lumps, and none in the cabin or right before the lens
    r("function fxDraw(){\n","function fxDraw(){\n  if(SET.on)return MODELS.clods();\n")
