"""Step 9, part 8. What an independent reading of steps 1 to 8 found, mended. (The faults inside trail.js, sheet.js, truck.js and spray.js are mended there.)
First what was drawn or worked out and never seen, then what still spoke of the old game."""
def apply(r,S):
    # ---------- work nobody saw
    # the pass for mirrors in the picture itself: the pan has its own mirror, only the bay's floor still uses this one
    r("      const Pr = G.use(this.P.ssr);","      const po = this.po, mirrors = showActive() || !SHEET.on || !!DEVW.ssr;\n      if (mirrors) {\n      const Pr = G.use(this.P.ssr);")
    r("      const po = this.po;\n      G.tex(Pr, po.ssrTex);\n      G.fullscreen();\n","      G.tex(Pr, po.ssrTex);\n      G.fullscreen();\n      }\n")
    # (the small copy of the picture is still wanted by the drops on the bonnet's lens: they show the last picture bent)
    r("      const Pd = G.use(this.P.down4);","      const keep = mirrors || WETLENS.on();\n      if (keep) {\n      const Pd = G.use(this.P.down4);")
    r("      gl.generateMipmap(gl.TEXTURE_2D);\n      this.hasPrev = true;","      gl.generateMipmap(gl.TEXTURE_2D);\n      }\n      this.hasPrev = keep;")
    # the truck in the water's mirror: on the phone the model its shadow has (40,000 triangles, not 123,000), for a picture 432 dots wide
    r("const sh={tris:0},far={tris:0},dec=","const sh={tris:0},far={tris:0},mir={tris:0},dec=")
    r("if(J[n].s){sh[n]=hcAlt(S[n],dec(J[n].s),false);sh.tris+=J[n].s[2]/3*m;}","if(J[n].s){const I=dec(J[n].s);sh[n]=hcAlt(S[n],I,false);mir[n]=hcAlt(S[n],I,true);sh.tris+=J[n].s[2]/3*m;mir.tris+=J[n].s[2]/3*m;}")
    r("far.tris+=J[n].f[2]/3*m;if(","far.tris+=J[n].f[2]/3*m;if(!mir[n]){mir[n]=far[n];mir.tris+=J[n].f[2]/3*m;}if(")
    r("for(const q of [sh,far])Object.assign(","for(const q of [sh,far,mir])Object.assign(")
    r("S.sh=sh;S.far=far;}","S.sh=sh;S.far=far;S.mir=mir;}")
    r("if(SHEET.mirroring)return lo.far||lo;","if(SHEET.mirroring)return GFX.level==='mobile'&&lo.mir||lo.far||lo;")
    # clods of size nothing fly on for the soil's sake, but need no drawing, and only the height of the ground under them
    r("let n=0;for(const p of FX){if(p.kind!=='mud')continue;","let n=0;for(const p of FX){if(p.kind!=='mud'||!(p.s>0))continue;")
    r("function mlGround(x,z,o){","""/* the height alone, for the drops and the clods: the same sum as mlGround's, without the slope and the soils */
function mlHeight(x,z){if(MLS.off)return NaN;const N=MLS.N,C=MLS.C,fx=(x-MLS.x0)/C-.5,fz=(z-MLS.z0)/C-.5;if(fx<ML_IN||fz<ML_IN||fx>N-1-ML_IN||fz>N-1-ML_IN)return NaN;
  const i=fx|0,j=fz|0,ax=fx-i,az=fz-j,a=mlRut(i,j),b=mlRut(i+1,j),c=mlRut(i,j+1),d=mlRut(i+1,j+1),x2=a-b-c+d;return MLS.h0+(a+(b-a)*ax+(c-a)*az+x2*ax*az+mlBase(x,z));}
function mlGround(x,z,o){""")
    r("heightAt:(x,z)=>groundInto(x,z,WHQ).y,","heightAt:(x,z)=>{if(MLS.ready&&!WG.rcHard(x,z)){const y=mlHeight(x,z);if(y===y)return y;}return groundInto(x,z,WHQ).y;},")
    # ground squares that come in while driving: the nearest first, a little in every picture, and never together with the big move of the soil
    r("let mlUploadCap=4;","let mlUploadCap=touchy?2:4;")
    r("nw=MLS.nw;let up=0;const t0=performance.now();\n","nw=MLS.nw;let up=0;const t0=performance.now();\n  if(touchy&&MLS.up.size>6){const d=q=>Math.max(Math.abs(q%MLS.NT-ci),Math.abs(((q/MLS.NT)|0)-cj)),L=[...MLS.up].sort((a,b)=>d(a)-d(b));MLS.up.clear();for(const q of L)MLS.up.add(q);}\n")
    r("if(t===GAME.car)FLATS.tick(t);mlWindow();if(!(RC.core=WG.rcTd(t.p[0],t.p[2])<290))mlUpload();","const fm=FLATS.moves;if(t===GAME.car)FLATS.tick(t);mlWindow();if(!(RC.core=WG.rcTd(t.p[0],t.p[2])<290)&&FLATS.moves===fm)mlUpload();")
    r("c.g[q.lod]={m:meshOf(r.ground),w:meshOf(r.water)};","c.g[q.lod]=SHEET.on?{m:null,w:null}:{m:meshOf(r.ground),w:meshOf(r.water)};")
    # the ripples round the truck: on the phone 60 steps a second, and moved along every two metres instead of every half
    r("const ML_RPDT=1/90;","let ML_RPDT=1/90;")
    r("R.n=n;R.dx=dx;","ML_RPDT=GFX.level==='mobile'?1/60:1/90;R.n=n;R.dx=dx;")
    r("s=2*dx,","s=(GFX.level==='mobile'?8:2)*dx,")
    # pictures of another size: let go of the old ones at once
    r("      for (const t of [this.hist, this.mbT, this.pyr, this.ldr].flat().filter(Boolean)) G.del(t);","      for (const f of [this.histFB, this.mbFB, this.pyrFB, this.ldrFB].flat().filter(Boolean)) G.delTarget(f);\n      for (const L of this.bl || []) { G.delTarget(L.fb); G.del(L.t); }\n      for (const t of [this.hist, this.mbT, this.pyr, this.ldr].flat().filter(Boolean)) G.del(t);")
    r("      for (const t of [this.cT, this.nT, this.vT, this.dT, this.litT, this.ssrT, this.fogT].filter(Boolean)) G.del(t);","      for (const f of [this.mainFB, this.glassFB, this.litFB, this.ssrFB, this.fogFB].filter(Boolean)) G.delTarget(f);\n      for (const t of [this.cT, this.nT, this.vT, this.dT, this.litT, this.ssrT, this.fogT].filter(Boolean)) G.del(t);")
    # the speed card: two numbers that mean the same thing
    r("O.pw=p[Math.floor(p.length*.02)]||0;","O.pw=p[Math.floor(p.length*.02)]||0;O.pm=p[p.length>>1]||0;")
    r("row('Of that the processor, at most',f1(O.pw||0)+' ms')","row('Processor while driving, usual / at most',f1(O.pm||0)+' / '+f1(O.pw||0)+' ms')")
    r("opacity:.72;font-size:12px\">processor ${f1(O.js||0)} ms","opacity:.72;font-size:12px\">processor, drawing only, ${f1(O.js||0)} ms")
    # ---------- what the player reads
    # long messages in lines (cut once for each message)
    r("""    const al=Math.round(255*clamp(Math.min(m.a*6,(m.k-m.a)*3),0,1)),big=i===GAME.msgs.length-1&&tw5(m.t,1)<W*.8;
    otxt5(m.t,W/2,y,big?GR.steel:GR.steel.map(c=>((c&0xffffff)|(al<<24))>>>0),1,'c');y+=10;}""","""    if(m.w!==W||m.s!==m.t){m.w=W;m.s=m.t;m.L=[];let a='';for(const q of String(m.t).split(' ')){const b=a?a+' '+q:q;if(a&&tw5(b,1)>W*(tch?.62:.8)){m.L.push(a);a=q;}else a=b;}m.L.push(a);}
    const al=Math.round(255*clamp(Math.min(m.a*6,(m.k-m.a)*3),0,1)),big=i===GAME.msgs.length-1&&m.L.length<2,col=big?GR.steel:GR.steel.map(c=>((c&0xffffff)|(al<<24))>>>0);
    for(const s of m.L){otxt5(s,W/2,y,col,1,'c');y+=10;}}""")
    # the way home, once you are a kilometre out
    r("const g=rcRunning()&&CHAL.run&&CHAL.run.next;if(g)dot(g.x,g.z,'#5ce6ff',true);","const g=rcRunning()&&CHAL.run&&CHAL.run.next;if(g)dot(g.x,g.z,'#5ce6ff',true);\n    {const hd=Math.hypot(p[0]-HOME[0],p[2]-HOME[1]);if(hd>1000&&!t.rt&&!MLM.guide){dot(HOME[0],HOME[1],'#ff7ac0',true);hcText(c,(hd/1609.34).toFixed(1)+' MI',0,58,'#ff9ed2',15,true);}}")
    r("  c.save();c.translate(px,py);c.rotate(Math.atan2(t.M[0],-t.M[6]));","  c.save();c.translate(clamp(px,x0+5,x0+size-5),clamp(py,y0+14,y0+size-14));c.rotate(Math.atan2(t.M[0],-t.M[6]));")
    r("for(const [who,P] of PEOPLE_LIST){const o=jOffer(who)","if(HC_OLDMARKS)for(const [who,P] of PEOPLE_LIST){const o=jOffer(who)")
    r("await paint('Making the county');","await paint('Making the island');")
    r("if(V.whole)rcChartLand(c,x0,y0,size,A,V);","if(V.whole||RCMAP.img)rcChartLand(c,x0,y0,size,A,V);")
    r("c.fillStyle='#1f1a41';c.fillRect(x0,y0,size,size);","c.fillStyle='#3f8f97';c.fillRect(x0,y0,size,size);")
    r("<section><h2>Display</h2>","<section hidden><h2>Display</h2>")
    r("d=Q.get('display')||store.get('rt-display','');","d=Q.get('display')||'';")
    # Sim stays dry: the painted skies have no rain in them
    r("<div><h3>Weather</h3><div class=\"seg\" id=\"mSimWx\"","<div hidden><h3>Weather</h3><div class=\"seg\" id=\"mSimWx\"")
    r("if(SIM_WX.some(a=>a[0]===s.wx))SIMSET.wx=s.wx;","")
    r("kerbs and rut walls that catch a sliding tyre","rut walls that catch a sliding tyre")
    r("your choice of tyre pressure, weather and roof cargo below. Slide a tall truck sideways off the road and it will roll.","your choice of tyre pressure and roof cargo below. Slide a tall truck sideways and it can roll.")
    r("Vague and draggy on tarmac, and hard turns","Vague and draggy on firm ground, and hard turns")
    # keys: the time of day in the list, the cruise control for roads that are gone out of it
    r("    if(inp.cruise)toggleCruise();\n","")
    r("KEYS.rake=['Backspace'];","KEYS.rake=['Backspace'];KEYS.time=['Comma'];")
    r("['ign','ENGINE ON, OFF'],['cruise','CRUISE'],","['ign','ENGINE ON, OFF'],['time','TIME OF DAY'],")
    r("if(e.code==='Comma'&&!e.repeat","if(mlkIs('time',e)&&!e.repeat")
    r("' IS BOGGED ON THE FIELD TRACK. GO AND PULL IT OUT'","' IS BOGGED ON THE CAMP TRACK. GO AND PULL IT OUT'")
    r("${(Math.hypot(t.p[0],t.p[2])/1609.34).toFixed(2)} MI FROM THE GARAGE","${(Math.hypot(t.p[0]-HOME[0],t.p[2]-HOME[1])/1609.34).toFixed(2)} MI FROM THE BEACH CAMP")
    s=S();i=s.index("    (()=>{const C=carCounts();return `CARS ${C.all}: TRAFFIC");j=s.index("\n",i)+1;r(s[i:j],"")
    r("'BOGGED. ROCK IT, WINCH TO A TREE, OR GET THE OTHER SUV (MAP)'","'BOGGED. ROCK IT, WINCH OUT, OR GET THE OTHER SUV (MAP)'")
    r("rock it out, winch to a tree, strap it out with the other SUV","rock it out, winch it out, strap it out with the other SUV")
    r("<b>From the camera</b> is how Dirt Sleeper HD did it.","<b>From the camera</b> hears it from where you are looking.")
