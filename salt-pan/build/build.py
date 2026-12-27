"""Builds SALT PAN out of the finished Hollow Creek 11 page.   python3 build.py [last step]
base/ holds a copy of that page and is never edited. Every s<number>_<name>.py beside this file is one change set, applied in number order:
   def apply(r,S):   r(old,new,n=1) replaces text that must stand in the page exactly n times, or the build stops and says so; S() is the page as it is now
   def raw(s):       takes the page, gives it back changed
With no steps the page comes out the same, byte for byte (python3 build.py 0 checks that).
Writes Salt-Pan.html (the game) and test.html (the same game with doors for the checks), both left out of git; --release copies the game to ../game/Salt-Pan-1.html.
--studio builds the film set instead: ../studio/out/set.html, the game with the steps of ../studio/steps laid over it (see ../studio/STUDIO.md)."""
import sys,importlib,os,re
HERE=os.path.dirname(os.path.abspath(__file__)); BASE=HERE+'/base/Redline-County-Hollow-Creek-11.html'
sys.path.insert(0,HERE); sys.dont_write_bytecode=True
args=[a for a in sys.argv[1:] if not a.startswith('--')]; LAST=float(args[0]) if args else 1e9; TAG='' if len(args)<2 else args[1]
s=b0=open(BASE,encoding='utf8',newline='').read(); N=0; WHO=''
def S(): return s
def r(a,b,n=1):
    global s,N
    c=s.count(a)
    if c!=n or c==0: print(f'{WHO}: MISMATCH {c} != {n} : {a[:200]!r}'); sys.exit(1)
    s=s.replace(a,b); N+=1
num=lambda f:float(re.match(r's(\d+(?:_\d+(?=_))?)',f).group(1).replace('_','.'))
steps=sorted((f[:-3] for f in os.listdir(HERE) if re.match(r's\d+(_\d+)?_[a-z].*\.py$',f)),key=num)
STUDIO='--studio' in sys.argv; SET=os.path.join(HERE,'..','studio')
if STUDIO:   # the film set (Ultra): the same game with the steps of ../studio/steps laid over it (t<number>_<name>.py)
    sys.path.insert(0,SET+'/steps'); steps+=['t'+f[1:-3] for f in sorted(os.listdir(SET+'/steps'),key=lambda f:[int(q) if q.isdigit() else q for q in re.split(r'(\d+)',f)]) if re.match(r't\d+_[a-z].*\.py$',f)]
_num=num; num=lambda f:1e6 if f[0]=='t' else _num(f)
for m in steps:
    if num(m)>LAST: break
    WHO=m; mod=importlib.import_module(m)
    if hasattr(mod,'apply'): mod.apply(r,S)
    if hasattr(mod,'raw'): s=mod.raw(s)
if LAST==0: assert s==b0; print('no steps: the same page, byte for byte')
OUT=f'{SET}/out' if STUDIO else HERE; os.makedirs(OUT,exist_ok=True)
if not STUDIO: open(f'{OUT}/Salt-Pan{TAG}.html','w',encoding='utf8',newline='').write(s)
t=s; WHO='the doors for the checks'
def d(a,b):
    global t
    if t.count(a)!=1: print(WHO,': MISMATCH',t.count(a),a[:120]); sys.exit(1)
    t=t.replace(a,b)
d("  let cw=mlCamDry(HCphoto.open?hcView():camUpdate(dt));","  let cw=mlCamDry(HCphoto.open?hcView():camUpdate(dt));if(window.__cam){const q=window.__cam;cw=Object.assign({},cw,{eye:q.eye.slice(),fwd:q.fwd.slice(),up:q.up||[0,1,0]},q.fov?{fov:q.fov}:{});}")
d("  /* the traffic (60_traffic) for the tools */","  window.__ev=s=>eval(s);window.__N={HCS,R,GFX,BUDGET,HCSELF,TREES,LAND,CSM,PRB,WORLD,SKY,ENV,GFXW,RCTW,DYB,s2For,RESO,DISP,DEVW,LOOK,camUpdate,render,step,RaceLine,Driver,racePoly,raceGround,HCL,HCF,S2:()=>DYB.S2,CAM,TLIST};\n  /* the traffic (60_traffic) for the tools */")
open(f'{OUT}/'+(f'set{TAG}.html' if STUDIO else f'test{TAG}.html'),'w',encoding='utf8',newline='').write(t)
if '--release' in sys.argv and not STUDIO: open(HERE+'/../game/Salt-Pan-1.html','w',encoding='utf8',newline='').write(s)
print('built',N,'changes in',len([m for m in steps if num(m)<=LAST]),'steps,',round(len(s.encode())/1e6,2),'MB')
