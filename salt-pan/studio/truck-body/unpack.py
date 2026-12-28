"""opens the packed file again and draws what is really in it: python3 unpack.py   -> out/pk.jpg (the shade 'ao' and the directions, from outside and from inside), and out/k_pk.npz for look.py"""
import sys,os,numpy as np
os.environ.setdefault('OUT',os.path.dirname(os.path.abspath(__file__))+'/out');sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import shop
from PIL import Image
from geo import Kit,Mesh
H,B=shop.read('truck-body');K=Kit('pk');P={}
for p,q in H['parts'].items():
    a=np.frombuffer(B,np.dtype([('p','<u2',3),('m','u1'),('v','u1'),('n','<i2',2),('uv','<f2',2),('ao','u1'),('e','u1'),('x','<u2')]),q['nv'],q['v']);F=np.frombuffer(B,'<u4',q['nt']*3,q['i']).reshape(-1,3).astype(np.int64)
    V=a['p']/65535*(np.array(q['mx'])-q['mn'])+q['mn'];o=a['n']/32767.;y=1-np.abs(o).sum(1);N=np.stack([o[:,0],y,o[:,1]],1);b=y<0;s=lambda t:np.where(t>=0,1,-1);N[b,0],N[b,2]=((1-np.abs(o[:,1]))*s(o[:,0]))[b],((1-np.abs(o[:,0]))*s(o[:,1]))[b];N/=np.linalg.norm(N,axis=1,keepdims=True)
    g=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);l=np.linalg.norm(g,axis=1);k=l>1e-9;d=((g/np.maximum(l,1e-12)[:,None])*N[F[:,0]]).sum(1)
    print(f"{p:9s} shade {a['ao'].min()/255:.2f} .. {a['ao'].max()/255:.2f}, middle {np.median(a['ao'])/255:.2f};  metal/paint edge {a['e'].min()/255:.2f} .. {a['e'].max()/255:.2f};  small differences {a['v'].min()} .. {a['v'].max()};  triangles against their own direction {(d[k]<0).mean():.3%}")
    P[p]=(V,F,N,a['ao']/255.,a['m'])
    for m in np.unique(a['m']):
        t=F[a['m'][F[:,0]]==m];u,i=np.unique(t,return_inverse=True);K.add(p,f'{p}{m}',H['mats'][m]['name'],Mesh(V[u],i.reshape(-1,3),N[u],a['uv'][u].astype(np.float32)))
def draw(ps,ax,sg,lo,hi,W,cut=None):
    """seen straight from one side; cut: only what lies beyond"""
    h=[i for i in(0,1,2) if i!=ax];h=[h[0],h[1]] if ax!=0 else [2,1];Z=np.full((int(W*(hi[1]-lo[1])/(hi[0]-lo[0])),W),-9.);C=np.zeros(Z.shape+(2,))
    for p in ps:
        V,F,N,A,_=P[p]
        T=[(V[F].mean(1),A[F].mean(1),N[F].mean(1))]+[(V[F]@np.array(0) if 0 else (V[F]*np.array(w)[None,:,None]).sum(1),(A[F]*w).sum(1),(N[F]*np.array(w)[None,:,None]).sum(1)) for w in((.8,.1,.1),(.1,.8,.1),(.1,.1,.8),(.45,.45,.1),(.1,.45,.45),(.45,.1,.45))]
        for v,c,n in T:
            d=v[:,ax]*sg;k=(d<cut) if cut is not None else np.ones(len(d),bool);x=((v[:,h[0]]-lo[0])/(hi[0]-lo[0])*W).astype(int);y=((hi[1]-v[:,h[1]])/(hi[1]-lo[1])*Z.shape[0]).astype(int);k&=(x>=0)&(x<W)&(y>=0)&(y<Z.shape[0]);x,y,d,c,n=x[k],y[k],d[k],c[k],n[k];o=np.argsort(d);x,y,d,c,n=x[o],y[o],d[o],c[o],n[o];f=d>Z[y,x];Z[y[f],x[f]]=d[f];C[y[f],x[f],0]=c[f];C[y[f],x[f],1]=np.abs(n[f][:,ax])
    return C
if __name__=='__main__':
    a=draw(['body','hood'],2,1,(-2.75,.3),(2.75,2.6),1100);b=draw(['body','cabin','steer'],2,1,(-2.75,.3),(2.75,2.6),1100,cut=.15);c=draw(['body','cabin','steer','driver'],2,-1,(-2.75,.3),(2.75,2.6),1100,cut=.38)
    Image.fromarray((np.concatenate([a[...,0],b[...,0],c[...,0]],0)*255).astype(np.uint8)).save('out/pk.jpg',quality=92);K.save()
    V,F,N,A,M=P['driver'];k=(V[:,1]>1.70)&(N[:,0]>.5)&(V[:,0]>-.12);print('face, looking forward: shade',np.percentile(A[k],[10,50,90]).round(2));k=(np.abs(V[:,1]-1.45)<.1)&(N[:,0]>.5);print('chest',np.percentile(A[k],[10,50,90]).round(2))
