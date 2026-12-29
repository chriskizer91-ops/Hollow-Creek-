"""Step 9, part 6. TAKES: a drive is written down and comes back exactly, step for step (src/takes.js). The studio (crew.js, slate.js, reel.js) films it.
Everything here is asked only while a take is on or being played."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/../src/'
def apply(r,S):
    r("/* ---------- one frame of driving ---------- */\n",open(SRC+'takes.js',encoding='utf8').read().rstrip('\n')+"\n/* ---------- one frame of driving ---------- */\n")
    # with a take on the game goes by whole steps, and the picture shows the truck between two of them
    r("step(dt);GAME.voice.flame=Math.max(0,GAME.voice.flame-dt*9);render(dt);","TAKES.on?TAKES.drive(dt):step(dt);GAME.voice.flame=Math.max(0,GAME.voice.flame-dt*9);render(dt);if(TAKES.on)TAKES.between(null);")
    # the land that goes along: what its worker brings waits for a step, and what is laid is noted (src/endless.js)
    r("else if(q.n!==F.n)return;else if(q.what==='strip')F.got=r;","else if(TAKES.late(r)||q.n!==F.n)return;else if(q.what==='strip')F.got=r;")
    r("function step(dx,dz,r){const M=MLS.NM,M2=M*M,s=strip(dx,dz),o=dx*D+dz*D*M;rekey(dx,dz);roll();","function step(dx,dz,r){rekey(dx,dz);slide(dx,dz,r);}\nfunction slide(dx,dz,r){const M=MLS.NM,M2=M*M,s=strip(dx,dz),o=dx*D+dz*D*M;roll();")
    r("function lay(r,i0,j0,n,m){const M=MLS.NM,M2=M*M;","function lay(r,i0,j0,n,m){if(TAKES.on)TAKES.laid(r,i0,j0,n,m);const M=MLS.NM,M2=M*M;")
    r("function whole(s0,s1){const M=MLS.NM;","function whole(s0,s1){if(TAKES.on)TAKES.whole(s0,s1);const M=MLS.NM;")
    r("return Object.assign(F,{tick,go,keep,worker:()=>w});})();","return Object.assign(F,{tick,go,keep,worker:()=>w,slide,lay,whole,band});})();")
    # the numbers that the tracks and the spray keep to themselves
    r("let vao,vb,pW,pG,pT,tear,line,rox=0,roz=0,d0=1e9,d1=-1;","let vao,vb,pW,pG,pT,tear,line,rox=0,roz=0,d0=1e9,d1=-1;S.keep=q=>{if(q){[rox,roz]=q;d0=0;d1=NN*NR-1;}return [rox,roz];};")
    DRY="const wet=[0,0,0,0],spn=[0,0,0,0],glo=[0,0,0,0],dry=[0,0,0,0],drop_=[0,0,0,0],gnd=[0,0,0,0],dcol=[.86,.77,.62];"
    r(DRY,DRY+"\nS.keep=q=>{if(q)[head,valid,T,last,yaw,met,lev,px,pz,mud,mudC]=q;return {n:[head,valid,T,last,yaw,met,lev,px,pz,mud,mudC],a:[A,X,wh,air,vy,wet,spn,glo,dry,drop_,gnd,dcol]};};")
    # between two steps the spray flies on with the truck (left out if the line has changed: then it stands still while the shutter is open)
    if S().count("C=U.uCam;now=last;")==1: r("C=U.uCam;now=last;","C=U.uCam;now=last+TAKES.lag;")
    else: print("s9_6_takes: the spray's clock was not found; it will stand still between two steps")
    # the torches (src/flares.js, if the page has them) fall by the picture. With a take on or being played they fall by the step, so that the same ones lie in the film and after it
    if S().count("const FLARES=")==1:
        r("function update(cut){const now=GAME.time,t=GAME.car,o=MLR.other,q=CLOCK.now","function fell(f){const now=GAME.time,t=GAME.car,o=MLR.other,w=under(t,f)?t:o&&o!==t&&under(o,f)?o:null;if(w){f.down=now;const s=Math.hypot(w.v[0],w.v[2]);if(s>.5){f.fx=w.v[0]/s;f.fz=w.v[2]/s;}else{f.fx=f.lx;f.fz=f.lz;}}}\nS.fell=()=>{for(const f of S.list)if(f.down<0)fell(f);};\nfunction update(cut){const now=GAME.time,t=GAME.car,q=CLOCK.now")
        r("if(now<last)for(const f of S.list){f.down=-1;f.lit=now-100;}","if(now<last&&!TAKES.film)for(const f of S.list){f.down=-1;f.lit=now-100;}")
        # and what the lens sees of them goes by the place of the lens alone while a take is played: in the game two of them are asked for in each picture whether there is water for their likeness,
        # and the answer comes slowly. (Two workers who come to the same picture by different ways would see different likenesses.) Nor do they take their time to catch fire
        r("for(let j=cut?N:2;j--;){const f=S.list[turn=(turn+1)%N],","if(TAKES.film)for(const f of S.list){const q=.75/Math.max(.8,e[1]-f.lev+.75);f.shown=f.wet=f.y<f.lev-.012?sst(.007,-.017,WG.mlBaseH(f.x+(e[0]-f.x)*q-WG.mlA.x,f.z+(e[2]-f.z)*q-WG.mlA.z)):0;}else for(let j=cut?N:2;j--;){const f=S.list[turn=(turn+1)%N],")
        r("f.shown=cut?f.wet:","f.shown=cut||TAKES.film?f.wet:")
        r("if(f.down<0){if(cut)f.lit=now-99;","if(f.down<0){if(cut||TAKES.film)f.lit=now-99;")
        r("if(f.down<0){const w=under(t,f)?t:o&&o!==t&&under(o,f)?o:null;if(w){f.down=now;const s=Math.hypot(w.v[0],w.v[2]);if(s>.5){f.fx=w.v[0]/s;f.fz=w.v[2]/s;}else{f.fx=lx;f.fz=lz;}}}\n","if(f.down<0&&!TAKES.on&&!TAKES.film)fell(f);\n")
