"""THE CHECK. Run before any version goes out:  python3 check.py
Drives the finished page in a phone-sized browser and stops with FAIL if something the owner relies on has changed.
It cannot judge feel, sound or real frame rate: those need his phone."""
import sys,json,re,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from shot import *
HERE=os.path.dirname(os.path.abspath(__file__)); PAGE=os.environ.get('PAGE',os.path.dirname(HERE)+'/build/test.html'); bad=[]; n=0
def ok(name,good,info=''):
    global n; n+=1; print(('ok    ' if good else 'FAIL  ')+name+('' if good and not info else '  '+str(info)[:300]),flush=True)
    if not good: bad.append(name)
Q="()=>{const t=__dyb.GAME.car,g=t.build.rig||{};return {hp:Math.round(t.pt.e.peak.hp),R:+t.wheels[0].R.toFixed(3),kind:__ev('mlSuvKind(GAME.car)'),pick:__ev('MLSV.pick'),paint:g.paint,engine:g.engine,gar:__ev('RIGS.suv&&RIGS.suv.engine'),lvl:__dyb.APP.level,other:__ev('MLR.other?mlSuvKind(MLR.other):0')}}"
async def page(b,vp,init=None,keep=None):
    c=keep or await b.new_context(viewport={'width':vp[0],'height':vp[1]},device_scale_factor=1,is_mobile=True,has_touch=True)
    if init: await c.add_init_script(init)
    pg=await c.new_page(); pg.errs=[]; pg.on('pageerror',lambda e:pg.errs.append(str(e)[:200])); await pg.goto('file://'+PAGE,wait_until='commit'); await ready(pg); return c,pg
async def ready(pg):
    for i in range(90):
        await asyncio.sleep(1)
        try:
            if await pg.evaluate("()=>!!window.__game&&!!__game.BOOT.photos&&__ml.MLS.prep>=2"): return
        except Exception: pass
    raise SystemExit('FAIL  the page did not start')
async def go(pg,car):
    await pg.evaluate("k=>{const b=document.querySelector('#mlPick [data-k='+k+']');if(!b.classList.contains('on'))b.click();document.getElementById('mlGo').click()}",car); await asyncio.sleep(5)
async def level(pg,name):
    await pg.evaluate("n=>{__ev(\"MENU.tab='drive';openMenu(false)\");[...document.querySelectorAll('#mLevel button')].find(b=>b.textContent.trim()===n).click();__ev('closeMenu()')}",name); await asyncio.sleep(2)
async def tap(pg,sel):
    r=await pg.evaluate("s=>{const e=document.querySelector(s).getBoundingClientRect();return [e.x+e.width/2,e.y+e.height/2]}",sel); await pg.touchscreen.tap(*r); await asyncio.sleep(2.5)
def words():
    s=open(PAGE,encoding='utf8').read(); i=s.index('function mlrSeat(){'); f=re.sub(r'/\*.*?\*/','',s[i:i+2600],flags=re.S)
    ok("the sky-yank stays: getting in the other SUV doesn't take the pull test's line off",'MLR.winch)mlrUnhook()' in f and 'MLR.pull)mlrUnhook' not in f and "it's a bug that's staying" in s.replace('\n     ',' ').replace('     bug','bug'))
    ok("his words are still in the code",all(w in s for w in ('WET SOIL IS DARK, NOT SHINY','A RUT DUG DOWN TO THE WATER FILLS','every button has to earn its place','GETTING STUCK IS THE GAME')))
    ok("a lake jump lands in the lake (his son)","const MLV_IN={'THE LAGOON':1" in s or "const MLV_IN={'THE LAKE':1};" in s)
PART=[a[7:] for a in sys.argv if a.startswith('--part=')]   # --part=1 .. 4: one part alone (they can run at the same time); none: all of them
async def main():
  if '--write' not in sys.argv and (not PART or '1' in PART): words()
  async with async_playwright() as p:
    b=await p.chromium.launch(args=ARGS,env=ENV,**EXE)
    if '--write' in sys.argv:
        c,pg=await page(b,(862,380)); await go(pg,'crawler'); json.dump(json.loads(await pg.evaluate(open(HERE+'/protected.js').read())),open(HERE+'/protected.json','w'),indent=1); print('protected.json written'); await b.close(); return
    for q in ('1','2','3','4'):
      if not PART or q in PART: await globals()['part'+q](b)
    await b.close()
  print(f'\n{n-len(bad)} of {n} passed'+('' if not bad else '.  FAILED: '+', '.join(bad))); sys.exit(1 if bad else 0)
async def part1(b):
    # ---------- the phone held upright
    c,pg=await page(b,(412,785)); await go(pg,'stock'); s=await pg.evaluate(Q); ok('starts in the Stock SUV picked on the title',s['kind']=='stock' and s['hp']==294,s)
    for k in range(3):
        await tap(pg,'#menuBtn'); o=await pg.evaluate("()=>!document.getElementById('bay').hidden"); await tap(pg,'#sasDrive'); d=await pg.evaluate("()=>document.getElementById('bay').hidden&&__dyb.GAME.state==='drive'"); ok(f'BAY upright, tap {k+1}: it opens and stays, DRIVE leaves it',o and d,(o,d))
    await pg.evaluate("()=>addEventListener('pointerup',()=>{const t=performance.now();while(performance.now()-t<1500);})")   # a busy phone: a second and a half late
    for k in range(2):
        await tap(pg,'#menuBtn'); await asyncio.sleep(1.5); o=await pg.evaluate("()=>!document.getElementById('bay').hidden"); await tap(pg,'#sasDrive'); await asyncio.sleep(1.5); d=await pg.evaluate("()=>document.getElementById('bay').hidden&&__dyb.GAME.state==='drive'"); ok(f'BAY upright on a phone that is running slow, tap {k+1}',o and d,(o,d))
    await pg.evaluate("()=>location.reload()"); await asyncio.sleep(3); await ready(pg); await go(pg,'stock')
    # ---------- your truck stays yours
    for l in ('Sim','Realistic','Middle','Kids','Realistic'):
        await level(pg,l); s=await pg.evaluate(Q); ok('Stock stays Stock on '+l,s['kind']=='stock' and s['hp']==294 and s['pick']=='stock',s)
    s=await pg.evaluate(Q); ok('the garage works on the SUV you are in',s['gar']=='v46',s)
    await pg.evaluate("()=>__ev(\"setPart('paint',4)\")"); await asyncio.sleep(2); s=await pg.evaluate(Q); ok('paint on the Stock leaves it the Stock',s['kind']=='stock' and s['paint']==4 and s['hp']==294,s)
    await level(pg,'Sim'); await level(pg,'Realistic'); s=await pg.evaluate(Q); ok('... and the paint survives Sim and back',s['paint']==4,s)
    await pg.evaluate("()=>__ev(\"mlSuvSet('crawler')\")"); await asyncio.sleep(2); s=await pg.evaluate(Q); ok('the Rock & Mud is untouched by it',s['kind']=='crawler' and s['hp']==2175 and s['paint']!=4,s)
    await pg.evaluate("()=>__ev(\"setPart('paint',2)\")"); await asyncio.sleep(1.5); await pg.evaluate("()=>__ev(\"mlSuvSet('stock')\")"); await asyncio.sleep(2); s=await pg.evaluate(Q); ok('back in the Stock: its own paint',s['kind']=='stock' and s['paint']==4,s)
    await pg.evaluate("()=>__ev('GAME.car.v.fill(0);mlmSize()')"); await asyncio.sleep(2); s=await pg.evaluate(Q); ok('33 inch tyres go on over the paint',s['R']>.41 and s['paint']==4,s)
    await pg.evaluate("()=>__ev(\"GAME.car.v.fill(0);mlmTune('sc')\")"); await asyncio.sleep(2); s=await pg.evaluate(Q); ok('a tune goes on over both',s['hp']>330 and s['paint']==4 and s['R']>.41,s); hp=s['hp']
    await pg.evaluate("()=>location.reload()"); await asyncio.sleep(3); await ready(pg); await go(pg,'stock'); s=await pg.evaluate(Q); ok('closed and opened again: tyres, tune and paint are still on',s['hp']==hp and s['paint']==4 and s['R']>.41 and s['kind']=='stock',s)
    await pg.evaluate("()=>{__ev(\"MENU.tab='drive';openMenu(false)\")}"); await asyncio.sleep(1); L=await pg.evaluate("()=>[...document.querySelectorAll('#mPresets button')].map(b=>b.textContent.trim())"); ok('Drive > Build offers only the two SUVs',not any(re.search('sleeper|race',x,re.I) for x in L),L)
    await pg.evaluate("()=>[...document.querySelectorAll('#mPresets button')].find(b=>/rock/i.test(b.textContent)).click()"); await asyncio.sleep(2); s=await pg.evaluate(Q); ok('Build > Rock & Mud: that SUV as you left it',s['kind']=='crawler' and s['paint']==2 and s['pick']=='crawler',s)
    await pg.evaluate("()=>[...document.querySelectorAll('#mPresets button')].find(b=>/rock/i.test(b.textContent)).click()"); await asyncio.sleep(2); s=await pg.evaluate(Q); ok('... and pressed again: as it came',s['kind']=='crawler' and s['paint']!=2 and s['hp']==2175,s)
    ok('no page errors, upright',not pg.errs,pg.errs); await c.close()
async def part2(b):
    # ---------- the map, held sideways
    c,pg=await page(b,(862,380)); await go(pg,'crawler')
    J=json.loads(await pg.evaluate("""()=>__ev(`(()=>{const A=WG.mlA,o={y:0,n:[0,1,0],surf:''},w=(x,z)=>{WG.mlZone(x-A.x,z-A.z,MLVZ);return +(MLVZ.wl-MLVZ.h).toFixed(2)};const L=mlmDo().map(E=>{if(E.rescue)return {name:E.name};mlmGo(E);const t=GAME.car,r={name:E.name,at:[Math.round(t.p[0]-A.x),Math.round(t.p[2]-A.z)],off:Math.round(Math.hypot(t.p[0]-A.x-E.u,t.p[2]-A.z-E.v)),wet:w(t.p[0],t.p[2]),place:placeName(t.p[0],t.p[2])};MLM.run=null;MLM.guide=null;return r;});
      const P=mlvPlaces(),lk=P.find(p=>p.name==='THE LAGOON'),g=mlvGuideTo(lk);mlvJump(lk);const t=GAME.car,lj={at:[Math.round(t.p[0]-A.x),Math.round(t.p[2]-A.z)],depth:w(t.p[0],t.p[2])};
      const pl=[];for(const [u,v] of [[0,-760],[0,760],[-760,0],[760,0],[760,400],[-760,-400],[0,5],[-900,2500],[178,1793],[-2000,3]])pl.push(placeName(A.x+u,A.z+v));
      return JSON.stringify({L,guide:[Math.round(g.x-A.x),Math.round(g.z-A.z),w(g.x,g.z)],lj,pl});})()`)"""))
    gone=['DOWNTOWN','THE LEAP','HILL CLIMB','THE TRACK','THE RIVER','THE LAKE','CREEK GAP','RIVER JUMP','LAKE JUMP','BIG AIR','THE CLIMB','THE SUMMIT','THE SALT FLATS']; names=[e['name'] for e in J['L']]
    ok('Things to Do: none of the places that are gone',not set(gone)&set(names),names)
    for e in J['L']:
        if 'at' in e: ok('Things to Do: '+e['name'],e['off']<130 and (e['wet']<.5) and max(map(abs,e['at']))<2600,e)
    ok("JUMP to the lagoon lands in its middle (his son's ask)",J['lj']['depth']>1.2,J['lj']); g=J['guide']; ok('the guide arrow leads to the Lagoon\'s own shore',((g[0]-440)**2+(g[1]+265)**2)**.5<330 and g[2]<.4,g)
    ok('nowhere on the map is called after the bank, the River, the highway, the Pass or the plane',not any(x in('The bank','Outside') or re.search('River|Highway|Pass|Leap|Heron|road',x) for x in J['pl']),J['pl'])
    T=await pg.evaluate("()=>__ev(\"[typeof rcChartMarks==='function'?rcChartMarks:0,typeof rcMapMarks==='function'?rcMapMarks:0,...Object.keys(RCMAP).map(k=>typeof RCMAP[k]==='function'?RCMAP[k]:0)].map(String).join()\")"); ok('no Downtown, High Country or Leap on the county map',not re.search('DOWNTOWN|HIGH COUNTRY|THE LEAP',T))
    # ---------- no plane, no paved road (10)
    r=json.loads(await pg.evaluate('()=>__ev(`JSON.stringify({plane:typeof RT2_DATA,names:mlvPlaces().map(p=>p.name).join()})`)')); ok('the bush plane is not in the game',r['plane']=='undefined' and 'HERON' not in r['names'],r['names'])
    await pg.evaluate("()=>__ev(\"mlmGo(mlmDo().find(e=>e.name==='THE SANDBAR RUN'))\")"); await asyncio.sleep(2); await pg.evaluate("()=>__dyb.setTestInput({steer:0,thr:.7,brk:0,hb:0})")
    for i in range(40):
        await asyncio.sleep(1); k=await pg.evaluate("()=>__ev('!!(MLM.run&&MLM.guide&&MLM.guide.clock>0)')")
        if k: break
    ok("the Sandbar Run's clock starts as you drive off",k); await pg.evaluate("()=>__dyb.setTestInput(null)")
    ok('no page errors, on the map',not pg.errs,pg.errs); await c.close()
async def part3(b):
    c,pg=await page(b,(862,380)); await go(pg,'crawler')
    # ---------- Sim has the new truck; the rollover help switch (10)
    r=await pg.evaluate("()=>{const v=__ev(\"(()=>{const v=new Vehicle(buildChassis(GAME.car.bi,simOpts()),specOf(GAME.car.bi),RANCH.world);v.setAssists('sim');v.place([...GAME.car.p],0);for(let i=0;i<240;i++)v.step(1/120,{steer:0,thr:0,brk:0,hb:1});return v;})()\");return [!!v._h7,!!v.sim,v.wheels.filter(w=>w.xs>0).length>=3]}"); ok('Sim drives on the new truck physics',all(r),r)
    await pg.evaluate("()=>{__ev(\"MENU.tab='settings';openMenu(false)\");[...document.querySelectorAll('#sHand button')].find(b=>b.textContent==='Off').click()}"); r=await pg.evaluate("()=>[__ev('HCHAND.on'),localStorage.getItem('saltpan:hand')]"); ok('Rollover help turns off, and is remembered',r==[False,'0'],r)
    await pg.evaluate("()=>{[...document.querySelectorAll('#sHand button')].find(b=>b.textContent==='On').click();__ev('closeMenu()')}"); ok('... and on again',await pg.evaluate("()=>__ev('HCHAND.on')"))
    # ---------- lighter work for the phone and the laptop (11)
    ok('the two old truck models are out of the file','window.LR_TRUCK=' not in open(PAGE,encoding='utf8').read() and 'window.ML_SUVB=' not in open(PAGE,encoding='utf8').read())
    r=await pg.evaluate("()=>[__ev('GAME.car.bi>=0&&!!hcLow(GAME.car.bi)'),__ev('!!MLR.other&&!!hcLow(MLR.other.bi)')]"); 
    for i in range(40):
        if all(r): break
        await asyncio.sleep(1); r=await pg.evaluate("()=>[__ev('GAME.car.bi>=0&&!!hcLow(GAME.car.bi)'),__ev('!!MLR.other&&!!hcLow(MLR.other.bi)')]")
    ok('both SUVs have their detailed models, the parked one too',all(r),r)
    r=await pg.evaluate("()=>__ev('[SHEET.on,SHEET.ready,!!SHEET.P&&SHEET.P.ready!==false,WORLD.far.size]')"); ok('one sheet draws ground and water, and no far land is made any more',r[0] and r[1] and r[3]==0,r)
    r=json.loads(await pg.evaluate("""()=>__ev(`(()=>{const S=[RESO.hz,RESO.scale,HCSELF.step,APP.fps,GAME.hold,RESO.enabled];GAME.hold=false;RESO.enabled=true;RESO.hz=60;Object.assign(HCBEAT,{x:0,t:0,up:0,lock:0,w:0,met:false});const o=[];const run=(f,sc,st,g,n)=>{APP.fps=f;RESO.scale=sc;HCSELF.step=st;RESO.gpuSm=g;for(let i=0;i<n*10;i++){APP.t+=.1;hcBeat(.1);}o.push(Math.round(RESO.hz/fpsDivisor()));};run(60,.6,0,11,10);run(44,RESO.min,3,22,10);run(30,.68,3,8,40);[RESO.hz,RESO.scale,HCSELF.step,APP.fps,GAME.hold,RESO.enabled]=S;return JSON.stringify(o);})()`)""")); ok("a 60 Hz phone starts on an even 30, stays there while it can't hold 60, and goes up when it can",r==[30,30,60],r)
    r=await pg.evaluate("()=>{const e=document.getElementById('sSpeed');return [!!e,typeof __ev('hcSpeedTest'),document.querySelectorAll('#hcst').length]}"); ok('Settings has the speed test',r==[True,'function',0],r)
    # ---------- saves
    r=await pg.evaluate("()=>__ev(\"DEV_T.all=1.5;devSave();TUNE['suv|a|b']={x:1};saveTune();const q=[localStorage.getItem('saltpan:rt-grip'),localStorage.getItem('saltpan:rt-tune')];DEV_T.all=2;devSave();delete TUNE['suv|a|b'];saveTune();q\")"); r=[str(x) for x in r]; ok('traction and engine tunes have their own places to be saved','1.5' in r[0] and 'suv|a|b' in r[1] and '1.5' not in r[1],r)
    ok('no page errors, sideways',not pg.errs,pg.errs); await c.close()
    c,pg=await page(b,(862,380),init="Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}})"); await go(pg,'crawler'); m=[0,0,'']
    for i in range(40):   # (it is said six seconds in; a busy computer takes longer over them)
        await asyncio.sleep(.5); m=await pg.evaluate("()=>[__ev(\"typeof HCFM==='undefined'?null:HCFM.ok\"),__dyb.GAME.state,__dyb.GAME.msgs.map(m=>m.t).join('|')]")
        if 'NOT SAVING' in m[2]: break
    ok('saving blocked: it still drives, and says so',m[0] is False and m[1]=='drive' and 'NOT SAVING' in m[2],m); await c.close()
async def part4(b):
    # ---------- the endless flats (SALT PAN)
    c,pg=await page(b,(862,380)); await go(pg,'crawler'); r=json.loads(await pg.evaluate(open(HERE+'/flats.js').read()))
    for k,v in r.items(): ok('the flats: '+k,v[0],v[1])
    ok('no page errors, on the flats',not pg.errs,pg.errs); await c.close()
    # ---------- the don't-touch list
    c,pg=await page(b,(862,380)); await go(pg,'crawler'); P=json.load(open(HERE+'/protected.json')) if os.path.exists(HERE+'/protected.json') else None
    N=json.loads(await pg.evaluate(open(HERE+'/protected.js').read())); 
    if P:
        for k in P: ok('protected: '+k,P[k]==N.get(k),'' if P[k]==N.get(k) else ('was',P[k],'is',N.get(k)))
    await c.close()
if __name__=="__main__": asyncio.run(main())
