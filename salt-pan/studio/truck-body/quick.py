"""quick pictures without Blender's renderer: about a second each. q(name, eye, look, fov) or q(name, ortho=('right',(0,1.2,0),5.6))"""
import ctypes,os,numpy as np,sys,math,subprocess
D=os.path.dirname(os.path.abspath(__file__))+'/';sys.path.insert(0,D+'..');os.environ.setdefault('OUT',D+'out')
import shop
from shop import *
so=OUT+'/quick.so'
if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(D+'quick.c'):subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-o',so,D+'quick.c','-lm'])
os.environ.setdefault('OMP_NUM_THREADS','3');L=ctypes.CDLL(so);f32=lambda a:np.ascontiguousarray(a,np.float32);PT=ctypes.POINTER(ctypes.c_float);fp=lambda a:a.ctypes.data_as(PT)
_sky={}
def sky(name,turn):
    if name not in _sky:_sky[name]=sky_image(name)
    img,S,k=_sky[name];img=np.roll(img,int(round(turn/(2*np.pi)*img.shape[1])),1)
    if img.shape[1]!=2048:img=img
    lv=[f32(img)];a=img
    for i in range(6):
        a=(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4
        b=a
        for _ in range(2+i):
            b=(np.roll(b,1,1)+2*b+np.roll(b,-1,1))/4;c=np.concatenate([b[:1],b,b[-1:]]);b=(c[:-2]+2*c[1:-1]+c[2:])/4
        a=b;lv.append(f32(b))
    sun=np.zeros(6,np.float32)
    if max(S['sunCol'])>.02 and S['sunEl']>0:
        e=S['sunEl'];sun[:3]=[math.cos(turn)*math.cos(e),math.sin(turn)*math.cos(e),math.sin(e)];sun[3:]=np.array(S['sunCol'])*k
    else:sun[:3]=[0,0,1]
    n=24;i=np.arange(n)+.5;z=1-i/n*.97;ph=i*2.399963;r=np.sqrt(1-z*z);d=np.stack([r*np.cos(ph),r*np.sin(ph),z],1);E=lv[3];h,w=E.shape[:2]
    u=((np.arctan2(d[:,1],d[:,0])/(2*np.pi)+.5)*w).astype(int)%w;v=np.clip(((np.arcsin(z)/np.pi+.5)*h).astype(int),0,h-1);c=E[v,u]*2/n
    return lv,sun,f32(np.concatenate([d,c],1))
KN={}
def grab(objs):
    names=sorted({m.name for o in objs for m in o.data.materials if m}|{'none'});ix={n:i for i,n in enumerate(names)};ix[None]=ix['none']
    P,N,U,A,E,M,Vv,I=shop._part(objs,ix);mt=np.zeros((len(names),8),np.float32)
    for n,i in ix.items():
        m=MATS.get(n)
        if m:
            tr=1 if (m['trans'] and m['kind'] in('glass','lens')) else 0
            mt[i]=[*m['color'],m['metal'],m['rough'],m['coat'],tr,(max(m['emit'])*.6 if m['emit'] else 0)]
        else:mt[i]=[.45,.42,.38,0,.4,0,0,0]
    return dict(P=f32(G2B(P)),N=f32(G2B(N)),I=np.ascontiguousarray(I,np.uint32),T=np.ascontiguousarray(M[I.reshape(-1,3)[:,0]],np.int32),mat=mt,C=None)
def gref(parts=('body','bodyG','hood')):
    Ps=[];Ns=[];Is=[];Ts=[];o=0;cols=[];
    for p in parts:
        z=np.load(f'{HERE}/ref/{p}.npz');M=np.round(z['M']).astype(int);c=(z['C'][:,:3]/255.)**2.2;ck=np.round(c*20).astype(int)
        for i,v in REFCOL.items():
            if v!='as':c[M==i]=v
        Ps.append(z['P']);Ns.append(z['N'].astype(np.float32));Is.append(z['I']+o);o+=len(z['P']);cols.append(c)
    c=np.concatenate(cols);I=np.concatenate(Is).astype(np.uint32);k=np.round(c*24).astype(int);u,inv=np.unique(k,axis=0,return_inverse=True);inv=inv.ravel();mt=np.zeros((len(u),8),np.float32);mt[:,:3]=u/24.;mt[:,4]=.35
    return dict(P=f32(G2B(np.concatenate(Ps))),N=f32(G2B(np.concatenate(Ns)/127.)),I=np.ascontiguousarray(I),T=np.ascontiguousarray(inv[I[:,0]],np.int32),mat=mt)
def shift(g,dx=0,dy=0,dz=0):
    h=dict(g);h['P']=f32(g['P']+np.array([dx,-dz,dy]));return h
def join(*gs):
    P=[];N=[];I=[];T=[];m=[];a=b=0
    for g in gs:P.append(g['P']);N.append(g['N']);I.append(g['I'].reshape(-1)+a);T.append(g['T']+b);m.append(g['mat']);a+=len(g['P']);b+=len(g['mat'])
    return dict(P=f32(np.concatenate(P)),N=f32(np.concatenate(N)),I=np.concatenate(I).astype(np.uint32),T=np.concatenate(T).astype(np.int32),mat=f32(np.concatenate(m)))
def q(name,g,eye=None,look=(0,.8,0),fov=35,ortho=None,W=960,H=432,sky_='day4',turn=0.,mode='',expo=1.,ss=2,SM=1024,rad=None,ctr=None,save=True):
    """mode '' film light, 'clay', 'zebra' (stripes that show every dent), 'normal', 'back' (back sides in pink)"""
    if isinstance(g,(list,tuple)):g=grab(g)
    if ortho:
        ax,c,w=ortho;Dv=dict(right=(0,0,1),left=(0,0,-1),front=(1,0,0),back=(-1,0,0),top=(0,1,0),under=(0,-1,0))[ax];e=np.array(c,float)+np.array(Dv)*12;up=(0,1,0) if ax not in('top','under') else (0,0,-1);b=np.array(Dv,float);fo=-W*ss/w
    else:e=np.array(eye,float);b=e-np.array(look,float);b/=np.linalg.norm(b);up=(0,1,0);fo=W*ss/2/math.tan(math.radians(fov)/2)
    r=np.cross(up,b);r/=np.linalg.norm(r);u=np.cross(b,r);cam=f32(np.concatenate([G2B(e),G2B(r),G2B(u),G2B(b),[fo]]))
    lv,sun,dirs=sky(sky_,turn);W2,H2=W*ss,H*ss;out=np.zeros((H2,W2,3),np.float32);md={'':0,'clay':1,'zebra':2,'normal':3,'back':4}[mode]
    ctr=(0,1.2,0) if ctr is None else ctr;rad=3.3 if rad is None else rad
    ea=(PT*7)(*[fp(a) for a in lv]);ew=(ctypes.c_int*7)(*[a.shape[1] for a in lv]);eh=(ctypes.c_int*7)(*[a.shape[0] for a in lv]);ip=ctypes.POINTER(ctypes.c_uint32);jp=ctypes.POINTER(ctypes.c_int32)
    L.shot(fp(g['P']),fp(g['N']),g['I'].ctypes.data_as(ip),g['T'].ctypes.data_as(jp),len(g['P']),len(g['T']),fp(g['mat']),fp(cam),W2,H2,ea,ew,eh,fp(sun),fp(dirs),len(dirs),SM,fp(f32(G2B(ctr))),ctypes.c_float(rad),md,fp(out))
    a=out.reshape(H,ss,W,ss,3)
    if md in(0,1):a=1-np.exp(-a*1.6*expo);
    a=np.clip(a,0,1)
    if md in(0,1):a=np.where(a<.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055)
    a=(a.mean((1,3))*255+.5).astype(np.uint8)
    if save:
        from PIL import Image;Image.fromarray(a).save(f'{OUT}/{name}.jpg',quality=92)
    return a
