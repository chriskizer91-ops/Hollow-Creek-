"""The skies of the film set, four times as fine as the game's (src/skies.js; sky/make_film_skies.py makes them), and how the painters read them."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/../src/'
def apply(r,S):
    # before the clock is asked for anything, and after the set (its list of what is to be loaded)
    r("\nconst BOOT={};\ntry{rutInit();","\n"+open(SRC+'skies.js',encoding='utf8').read().rstrip('\n')+"\nconst BOOT={};\ntry{rutInit();")
    # the clock: where its pictures come from, and where they are mixed
    r("p:(async()=>{const t=await pic(SKYPIC[n]),","p:(async()=>{if(FINE.on){const q=await FINE.pic(n);if(T[n])Object.assign(T[n],q,{ok:true});return;}const t=await pic(SKYPIC[n]),")
    r("if(T[n].ok&&!L.includes(n)){R.G.del(T[n].t);if(T[n].g)R.G.del(T[n].g);delete T[n];}","if(T[n].ok&&!L.includes(n)){FINE.drop(T[n]);delete T[n];}")
    #   (an hour that stands still needs no third sky)
    r("next=KEYS[i+2]||KEYS[1],L=[KEYS[i][1],KEYS[i+1][1],next[1]];for(const n of L)want(n);","next=KEYS[i+2]||KEYS[1],L=[KEYS[i][1],KEYS[i+1][1]];if(!FINE.on||SLATE.hour===null)L.push(next[1]);for(const n of L)want(n);")
    r("function strip(q,from,to){const G=R.G,A=I[q.a],B=I[q.b],k=1-front;","""const glows=q=>({uGC:[.82,1,1.22].map((v,j)=>v*q.glow*q.v.sunCol[j]),uGD:q.sun,uMC:q.moon?I.moon.sunCol.map(v=>v*q.mw*ss(-3,3,q.mel)):[0,0,0],uMD:q.moonDir||[0,1,0],uOwn:q.land.map((v,j)=>v*q.v.ambUp[j])});
function strip(q,from,to){if(FINE.on){if(to===W)FINE.mix(q,T[q.a],T[q.b],glows(q));return;}const G=R.G,A=I[q.a],B=I[q.b],k=1-front;""")
    r("function hang(q){const t=tex[1-front];","function hang(q){if(FINE.on){baked=q;return;}const t=tex[1-front];")
    r("    since+=dt;if(cut||!baked){job=null;strip(q,0,W);hang(q);since=0;}","    since+=dt;if(FINE.on&&SET.on){const h=FINE.hour(C.h);if(cut||!baked||baked.h!==h){const p=h===C.h?q:calc(h);if(![p.a,p.b].every(has)){for(const n of [p.a,p.b])want(n);if(!baked)return;}else{job=null;strip(p,0,W);hang(p);}}}else if(cut||!baked){job=null;strip(q,0,W);hang(q);since=0;}")
    #   (the lamp waits in the game until it has gone far enough for a step of the shadows: where it stands would hang on what was filmed before. In the set it goes with the sky's own steps)
    r("const d=q.lamp;if(cut||!L0||","const d=SET.on&&FINE.on?baked.lamp:q.lamp;if(SET.on||cut||!L0||")
    r("  want(h){keep(h);},","  want(h){keep(h);},\n  /* are the skies of this hour in, and the next one if the hour runs? and: all of them anew, from the other place */\n  ready(){if(FINE.on&&FINE.err){const e=FINE.err;FINE.err=null;throw e;}if(C.jump!=null){for(const n of pair(C.jump))want(n);return false;}keep(C.h);return Object.values(T).every(q=>q.ok)&&pair(C.h).every(has);},\n  async fresh(){for(;Object.values(T).some(q=>!q.ok);)await new Promise(f=>setTimeout(f,20));for(const n in T){FINE.drop(T[n]);delete T[n];}job=null;baked=null;const L=pair(C.jump??C.h);for(const n of L)want(n);FINE.err=null;for(;!L.every(has);){if(FINE.err)throw FINE.err;await new Promise(f=>setTimeout(f,20));}C.redo=true;C.tick(0);},")
    #   (and a film never goes on under the wrong sky without a word)
    r("S.sky=async()=>{for(let i=0;i<400&&CLOCK.jump!=null;i++){CLOCK.tick(0);await wait(25);}return CLOCK.h;};","S.sky=async()=>{for(let i=0;i<2400&&!CLOCK.ready();i++){CLOCK.tick(0);await wait(25);}if(!CLOCK.ready())throw Error('the sky of this hour did not come in');return CLOCK.h;};")
    # the painters. A fixed level among the smaller copies means the same softness as in the game's picture; where the level is worked out from the size of a dot it finds the finer ones by itself
    FINER="/* (the set's sky is finer: so many levels more for the same softness) */\nfloat skyFine(){return max(log2(float(textureSize(uSkyTex,0).x)/2048.),0.);}\n"
    r("vec3 skyDome(vec3 d,float lod){return skyLit(skyDome4(d,lod));}",FINER+"vec3 skyDome(vec3 d,float lod){return skyLit(skyDome4(d,lod+skyFine()));}",2)
    r("vec4 c=textureLod(uSkyTex,q,lod);return c.rgb*uSkyGain","vec4 c=textureLod(uSkyTex,q,lod+max(log2(float(textureSize(uSkyTex,0).x)/2048.),0.));return c.rgb*uSkyGain")
    r("vec4 q=skyDome4(d,3.);vec3 c=skyLit(q);","vec4 q=skyDome4(d,3.+skyFine());vec3 c=skyLit(q);")
    #   (the set's true light, step t4, works the level out itself and asks by the other name)
    a="skyDome(d.xyz,log2(float(textureSize(uSkyTex,0).x)*.045))"
    if a in S(): r(a,"skyLit(skyDome4(d.xyz,log2(float(textureSize(uSkyTex,0).x)*.045)))")
    # the moon's face, drawn again for a long lens
    r("vec3 moonFace(vec2 p){p=vec2(p.x*.80-p.y*.60,p.x*.60+p.y*.80);",open(SRC+'moon.glsl',encoding='utf8').read()+"vec3 moonFace(vec2 p){p=vec2(p.x*.80-p.y*.60,p.x*.60+p.y*.80);if(skyFine()>1.)return moonFilm(p);",2)
    # the sky itself, looked at: a dot of the film is smaller than one of the picture, so it is drawn with a cubic curve (Catmull and Rom), or straight lines between the dots would show as little diamonds
    r("vec3 skyPicture(vec3 d){","""vec4 skySharp(vec3 d,float lod){if(lod>.01||textureSize(uSkyTex,0).x<4096)return skyDome4(d,lod);float e=asin(clamp(d.y,-1.,1.))*.63661977;vec2 z=vec2(textureSize(uSkyTex,0)),p=vec2(atan(d.z,d.x)*.1591549431+uSkyTurn,sqrt(max(e,0.)))*z-.5,i=floor(p),f=p-i;
  vec2 w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(1.5*f-2.5),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),g=w1+w2,a=(i-.5)/z,b=(i+.5+w2/g)/z,c=(i+2.5)/z;
  vec4 m=textureLod(uSkyTex,b,0.),s=m*g.x*g.y+textureLod(uSkyTex,vec2(b.x,a.y),0.)*g.x*w0.y+textureLod(uSkyTex,vec2(a.x,b.y),0.)*w0.x*g.y+textureLod(uSkyTex,vec2(c.x,b.y),0.)*w3.x*g.y+textureLod(uSkyTex,vec2(b.x,c.y),0.)*g.x*w3.y;
  return clamp(s/(g.x*g.y+g.x*(w0.y+w3.y)+g.y*(w0.x+w3.x)),m*.5,m*2.+1e-6);}
vec3 skyPicture(vec3 d){""")
    r("float px=2./(uProj[1][1]*uRes.y);vec4 q=skyDome4(d,max(0.,log2(px*float(textureSize(uSkyTex,0).x)*.1591549431)));","float px=2./(uProj[1][1]*uRes.y);vec4 q=skySharp(d,max(0.,log2(px*float(textureSize(uSkyTex,0).x)*.1591549431)));")
