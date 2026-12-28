"""makes all groups a second time in out/again and compares every number with the first time"""
import os,sys,hashlib
import numpy as np
H=os.path.dirname(os.path.abspath(__file__));os.environ['OUT']=H+'/out/again';os.environ['PYTHONHASHSEED']='0';os.makedirs(H+'/out/again',exist_ok=True)
import make
make.make_kits(make.PARTS)
def h(f):
    d=np.load(f,allow_pickle=True);m=hashlib.md5()
    for k in sorted(d.files):a=d[k];m.update(k.encode());m.update(a.tobytes() if a.dtype!=object else repr(a.tolist()).encode())
    return m.hexdigest()
for p in make.PARTS:a,b=h(f'{H}/out/k_{p}.npz'),h(f'{H}/out/again/k_{p}.npz');print(p,a[:12],b[:12],'the same' if a==b else 'DIFFERENT')
