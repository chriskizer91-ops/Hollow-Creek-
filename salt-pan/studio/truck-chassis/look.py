"""QUICK LOOKS with the film's sky mirrored in the skin (look.c, about a second each): for judging shapes and shading while working.
   look('name', pieces, eye, look, fov, mode='' clay zebra normal back, wet=True: everything as shiny as if wet, paint=(name of a number for each corner): that number as brightness)"""
import ctypes
from kit import *
_L=None;PT=ctypes.POINTER(ctypes.c_float);fp=lambda a:a.ctypes.data_as(PT);cf=lambda a:np.ascontiguousarray(a,np.float32)
def _lib():
    global _L
    if _L is None:
        so=WORK+'/look.so'
        if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(HERE+'/look.c'):assert os.system(f'gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC {HERE}/look.c -o {so} -lm')==0
        os.environ.setdefault('OMP_NUM_THREADS','3');_L=ctypes.CDLL(so)
    return _L
_sk={}
def sky(name,turn):
    if name not in _sk:_sk[name]=sky_image(name)
    img,S,k=_sk[name];img=np.roll(img,int(round(turn/(2*np.pi)*img.shape[1])),1);lv=[cf(img)];a=img
    for i in range(6):
        a=(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4;b=a
        for _ in range(2+i):b=(np.roll(b,1,1)+2*b+np.roll(b,-1,1))/4;c=np.concatenate([b[:1],b,b[-1:]]);b=(c[:-2]+2*c[1:-1]+c[2:])/4
        a=b;lv.append(cf(b))
    sun=np.zeros(6,np.float32)
    if max(S['sunCol'])>.02 and S['sunEl']>0:e=S['sunEl'];sun[:3]=[math.cos(turn)*math.cos(e),math.sin(turn)*math.cos(e),math.sin(e)];sun[3:]=np.array(S['sunCol'])*k
    else:sun[:3]=[0,0,1]
    n=24;i=np.arange(n)+.5;z=1-i/n*.97;ph=i*2.399963;r=np.sqrt(1-z*z);d=np.stack([r*np.cos(ph),r*np.sin(ph),z],1);E=lv[3];h,w=E.shape[:2];u=((np.arctan2(d[:,1],d[:,0])/(2*np.pi)+.5)*w).astype(int)%w;v=np.clip(((np.arcsin(z)/np.pi+.5)*h).astype(int),0,h-1);return lv,sun,cf(np.concatenate([d,E[v,u]*2/n],1))
def look(name,pieces,eye,at=(0,0,0),fov=35,W=1200,H=760,sky_='day4',turn=0.,mode='',expo=1.,ss=2,SM=2048,wet=False,paint=None,folder=None):
    t0=time.time();P=[];N=[];I=[];T=[];k=0;ms=sorted({p.mat for p in pieces});ix={m:i for i,m in enumerate(ms)};bt=np.zeros((max(len(ms),64),8),np.float32)
    for m,i in ix.items():
        q=MATS.get(m);bt[i]=[*q['color'],q['metal'],.12 if wet else q['rough'],q['coat'],0,0] if q else [.45,.42,.38,0,.4,0,0,0]
    for p in pieces:
        P.append(cf(G2B(p.V)));N.append(cf(G2B(p.N)));I.append((p.I+k).astype(np.uint32));k+=len(p.V)
        T.append(np.clip(np.asarray(paint(p),float)[p.I].mean(1)*63.99,0,63).astype(np.int32) if paint else np.full(len(p.I),ix[p.mat],np.int32))
    if paint:bt=np.zeros((64,8),np.float32);bt[:,0]=bt[:,1]=bt[:,2]=(np.arange(64)/63.)**1.6;bt[:,4]=.95
    P,N=np.concatenate(P),np.concatenate(N);I=np.ascontiguousarray(np.concatenate(I));T=np.ascontiguousarray(np.concatenate(T));e=np.array(eye,float);b=e-np.array(at,float);b/=np.linalg.norm(b);up=(0,1,0) if abs(b[1])<.98 else (0,0,-1);fo=W*ss/2/math.tan(math.radians(fov)/2);r=np.cross(up,b);r/=np.linalg.norm(r);u=np.cross(b,r)
    cam=cf(np.concatenate([G2B(e),G2B(r),G2B(u),G2B(b),[fo]]));lv,sun,dirs=sky(sky_,turn);out=np.zeros((H*ss,W*ss,3),np.float32);md={'':0,'clay':1,'zebra':2,'normal':3,'back':4}[mode]
    rad=float(min(np.linalg.norm(np.ptp(P,0))/2,max(.05,np.linalg.norm(e-np.array(at))*math.tan(math.radians(fov)/2)*1.4)));ea=(PT*7)(*[fp(a) for a in lv]);ew=(ctypes.c_int*7)(*[a.shape[1] for a in lv]);eh=(ctypes.c_int*7)(*[a.shape[0] for a in lv])
    _lib().shot(fp(P),fp(N),I.ctypes.data_as(ctypes.POINTER(ctypes.c_uint32)),T.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)),len(P),len(T),fp(bt),fp(cam),W*ss,H*ss,ea,ew,eh,fp(sun),fp(dirs),len(dirs),SM,fp(cf(G2B(np.array(at,float)))),ctypes.c_float(rad),md,fp(out))
    a=out.reshape(H,ss,W,ss,3)
    if md in(0,1):a=1-np.exp(-a*1.6*expo)
    a=np.clip(a,0,1)
    if md in(0,1):a=np.where(a<.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055)
    from PIL import Image;f=f'{folder or WORK}/{name}.jpg';Image.fromarray((a.mean((1,3))*255+.5).astype(np.uint8)).save(f,quality=92);print(f'look {name}: {len(I):,} triangles, {time.time()-t0:.1f} s');return f
