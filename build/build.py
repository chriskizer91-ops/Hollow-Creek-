import sys,importlib,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
OUT='Hollow-Creek.html'
s=open('base/Redline-County-6-The-Great-Dune-Look-9.html',encoding='utf8',newline='').read()
N=0
def S(): return s
def r(a,b,n=1):
    global s,N
    c=s.count(a)
    if c!=n or c==0: print('MISMATCH',c,'!=',n,':',a[:170]); sys.exit(1)
    s=s.replace(a,b); N+=1
def sub(fn):
    global s; s=fn(s)
sys.path.insert(0,'.')
import os
import re
for m in sorted((f[:-3] for f in os.listdir('.') if re.match(r'b\d+_.*\.py$',f)),key=lambda f:int(re.match(r'b(\d+)',f).group(1))):
    mod=importlib.import_module(m)
    if hasattr(mod,'apply'): mod.apply(r,S)
    if hasattr(mod,'raw'): sub(mod.raw)
open(OUT,'w',encoding='utf8',newline='').write(s)
t=s.replace("  let cw=mlCamDry(HCphoto.open?hcView():camUpdate(dt));","  let cw=mlCamDry(HCphoto.open?hcView():camUpdate(dt));if(window.__cam){const q=window.__cam;cw=Object.assign({},cw,{eye:q.eye.slice(),fwd:q.fwd.slice(),up:[0,1,0]},q.fov?{fov:q.fov}:{});}",1)
assert t!=s
t=t.replace("  /* the traffic (60_traffic) for the tools */","  window.__ev=s=>eval(s);window.__N={HCS,R,GFX,BUDGET,HCSELF,TREES,LAND,CSM,PRB,WORLD,SKY,ENV,GFXW,RCTW,DYB,s2For,RESO,DISP,DEVW,LOOK,camUpdate,render,step,RaceLine,Driver,racePoly,raceGround,HCL,HCF,S2:()=>DYB.S2,CAM,TLIST};\n  /* the traffic (60_traffic) for the tools */",1)
open('test.html','w',encoding='utf8',newline='').write(t)
print('built',N,'changes',round(len(s)/1e6,2),'MB','__N' in t)
