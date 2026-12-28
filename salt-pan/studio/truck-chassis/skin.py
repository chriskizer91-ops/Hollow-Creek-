"""THE LAST TOUCH ON THE SKIN before it goes into the film set's files: how worn an edge lies at every corner, how open it lies, one number of its own for every loose piece.
   A row of corners is put 1.5 mm inside every edge of a flat face, so that wear stays at the edge; no side stays longer than FAR, so that shade lies soft on big plates."""
import ctypes,hashlib
from kit import *
FAR=.014;INSET=.0015
_o=_s=None
c_=lambda a:np.ascontiguousarray(a).ctypes.data_as(ctypes.c_void_p)
def _build(src,flags=''):
    so=f'{WORK}/{src[:-2]}.so'
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(f'{HERE}/{src}'):assert os.system(f'gcc -O3 -march=native -ffast-math -shared -fPIC {flags} {HERE}/{src} -o {so}.{os.getpid()} && mv {so}.{os.getpid()} {so}')==0
    return ctypes.CDLL(so)
def lib():
    global _o,_s
    if _o is None:_o=_build('open.c','-fopenmp');_s=_build('skin.c')
    return _o,_s
def openness(P,N,V,I,nd=192,R=1600,bias=.0004):
    """for every corner (P, N): 1 free under the sky, 0 shut in. V, I: all that stands in the way. The same question is not worked out twice"""
    t=time.time();P,N,V=[np.ascontiguousarray(a,f32) for a in(P,N,V)];I=np.ascontiguousarray(I,np.uint32);h=hashlib.sha1(repr((nd,R,bias,3)).encode());[h.update(q.tobytes()) for q in(P,N,V,I)];f=f'{WORK}/open-{h.hexdigest()[:16]}.npy'
    if os.path.exists(f) and not os.environ.get('FRESH'):print(f'  open: {len(P):,} corners, the same as last time');return np.load(f)
    j=np.arange(nd)+.5;y=1-2*j/nd;ph=j*2.399963;r=np.sqrt(1-y*y);D=np.ascontiguousarray(np.stack([r*np.cos(ph),y,r*np.sin(ph)],1),f32);out=np.zeros(len(P),f32);lib()[0].openness(c_(P),c_(N),len(P),c_(V),len(V),c_(I),len(I),c_(D),nd,R,ctypes.c_float(bias),THREADS,out.ctypes.data_as(ctypes.c_void_p));print(f'  open: {len(P):,} corners among {len(I):,} triangles, mean {out.mean():.2f}, {time.time()-t:.0f} s');np.save(f,out);sys.stdout.flush();return out
def weld(V,N,U,I):
    """corners that agree in place, direction and uv become one"""
    k=np.c_[np.round(V*2e6),np.round(N*400),np.round(U*2e5)].astype(np.int64);h=np.zeros(len(k),np.uint64)
    for j in range(k.shape[1]):h=(h^k[:,j].astype(np.uint64))*np.uint64(0x9E3779B97F4A7C15);h^=h>>np.uint64(29)
    _,i,inv=np.unique(h,return_index=True,return_inverse=True);I=inv.ravel()[I];I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])];return V[i],N[i],U[i],I
def sides(I):
    E=np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1);k=E[:,0]*(int(I.max())+1)+E[:,1];_,f,inv=np.unique(k,return_index=True,return_inverse=True);return E[f],inv.reshape(3,-1).T
def worn(V,N,E):
    """how sharp an outward edge a corner sits on: 0 for anything rounder than 16 mm, 1 from 4 mm down. also the same along every side"""
    d=V[E[:,1]]-V[E[:,0]];l=(d*d).sum(1);q=((N[E[:,1]]-N[E[:,0]])*d).sum(1)/np.maximum(l,1e-12);q=np.where(l>1e-10,q,0);e=np.zeros(len(V));np.maximum.at(e,E[:,0],q);np.maximum.at(e,E[:,1],q);f=lambda k:np.clip((k*.004-.25)/.75,0,1);return f(e),f(q),np.sqrt(l)
def cutsides(X,I,S,c,t):
    """the sides S[c] are cut at the share t of their length, neighbours alike; X: arrays that go along (place, direction, ...)"""
    E,inv=S;n=len(X[0]);nid=np.full(len(E),-1);nid[c]=n+np.arange(c.sum());a,b=E[c].T;w=t[c][:,None];X=[np.r_[x,x[a]*(1-w)+x[b]*w] for x in X];m=nid[inv];k=(m>=0).sum(1);O=[I[k==0]]
    for r in range(3):
        a,b,cc=I[:,r],I[:,(r+1)%3],I[:,(r+2)%3];x,y,z=m[:,r],m[:,(r+1)%3],m[:,(r+2)%3]
        q=(x>=0)&(y<0)&(z<0);O+=[np.stack([a[q],x[q],cc[q]],1),np.stack([x[q],b[q],cc[q]],1)]
        q=(x>=0)&(y>=0)&(z<0);A,B,C,x_,y_=a[q],b[q],cc[q],x[q],y[q];O.append(np.stack([x_,B,y_],1));V=X[0]
        u=np.linalg.norm(V[A]-V[y_],axis=1)<=np.linalg.norm(V[x_]-V[C],axis=1);O+=[np.where(u[:,None],np.stack([A,x_,y_],1),np.stack([A,x_,C],1)),np.where(u[:,None],np.stack([A,y_,C],1),np.stack([x_,y_,C],1))]
    q=k==3;a,b,cc=I[q].T;x,y,z=m[q].T;O+=[np.stack(t_,1) for t_ in((a,x,z),(x,b,y),(z,y,cc),(x,y,z))];return X,np.concatenate(O)
def cutby(p,w,mat,fine=None):
    """a Piece cut in two along the line w=0 (w: a function of the place): where w>0 it becomes another material. For rust that has eaten through, heat colours, bare spots"""
    V,N,U,I=weld(p.V,p.N,p.uv.astype(float),p.I);X=[V,N,U]
    if fine:
        for r in range(9):
            S=sides(I);E=S[0];l=np.linalg.norm(X[0][E[:,1]]-X[0][E[:,0]],axis=1);c=l>fine
            if not c.any():break
            X,I=cutsides(X,I,S,c,np.full(len(E),.5));X[1]=nrm(X[1])
    f=w(X[0]);f=np.where(np.abs(f)<1e-7,1e-7,f);S=sides(I);a,b=S[0].T;c=(f[a]>0)!=(f[b]>0);n=len(f);X,I=cutsides(X,I,S,c,f[a]/np.where(c,f[a]-f[b],1));f=np.r_[f,np.zeros(c.sum())];hi=f[I].sum(1)>0;out=[]
    for m,q in((p.mat,~hi),(mat,hi)):
        if q.any():v,z=np.unique(I[q].ravel(),return_inverse=True);out.append(Piece(X[0][v],z.reshape(-1,3),nrm(X[1][v]),m,X[2][v],p.name))
    return out
def dress(p,far=FAR,inset=True):
    """a Piece made ready: welded, a row of corners inside every edge, no side longer than far. gives V, N, U, I, edge"""
    keep=(MATS[p.mat].get('bump') or {}).get('type') in('brushed','weave','fibre') or p.name in('spring','coil')
    V,N,U,I=weld(p.V,p.N,p.uv.astype(float) if keep else np.zeros((len(p.V),2)),p.I)
    if not len(I):return V,N,U,I,np.zeros(len(V))
    k,q=np.unique(I.ravel(),return_inverse=True);V,N,U,I=V[k],N[k],U[k],q.reshape(-1,3)          # only what is used
    flat=p.mat[:5]=='rotor';inset=inset and not flat                       # the scores of a brake disc are no edges
    for r in range(3 if inset else 0):
        S=sides(I);E,inv=S;e,q,l=worn(V,N,E);a,b=E.T;hi=np.maximum(e[a],e[b])
        # the corner across a side in both its triangles: beside a rounding its direction differs, there the side runs along the edge itself
        third=I[:,[2,0,1]];w=np.ones(len(E));o=(N[third]*N[E[inv][:,:,0]]).sum(2);np.minimum.at(w,inv.ravel(),o.ravel())
        c=(l>INSET*2.1)&(q<.1)&(hi>.2)&(w>.972)
        if not c.any():break
        t=np.where(e[a]>=e[b],INSET/np.maximum(l,1e-9),1-INSET/np.maximum(l,1e-9));(V,N,U),I=cutsides([V,N,U],I,S,c,t);N=nrm(N)
    for r in range(12):
        S=sides(I);E,inv=S;l=np.linalg.norm(V[E[:,1]]-V[E[:,0]],axis=1);c=l>far
        if not c.any():break
        # only the longest side of a triangle, so that no slivers come
        L=l[inv];m=np.zeros(len(E),bool);m[inv[np.arange(len(I)),L.argmax(1)]]=True;c&=m;(V,N,U),I=cutsides([V,N,U],I,S,c,np.full(len(E),.5));N=nrm(N)
    e=worn(V,N,sides(I)[0])[0]*(0. if flat else 1.)
    if MATS[p.mat]['kind']=='paint':                                                                          # the set chips paint from .75 up: an edge is bare here and there, never all round like a drawn line
        n=1.1*noise(V,.050,61)+.6*noise(V,.016,62)+.25*noise(V,.0055,63);t=np.clip(n/1.2+.32,0,1);e=np.minimum(e,.85)*(.60+.50*t*t*(3-2*t))
    return V,N,U,I,e
def loose(V,I):
    """a number for every corner: which loose piece it belongs to; and one in 0..1 for the piece, from where it sits"""
    k=np.round(V*1e5).astype(np.int64);h=k[:,0]*73856093^k[:,1]*19349663^k[:,2]*83492791;_,i,inv=np.unique(h,return_index=True,return_inverse=True);J=np.ascontiguousarray(inv.ravel()[I],np.int32);p=np.zeros(len(i),np.int32);lib()[1].loose(len(i),c_(J),ctypes.c_int64(len(J)),p.ctypes.data_as(ctypes.c_void_p));q=p[inv.ravel()]
    u,g=np.unique(q,return_inverse=True);g=g.ravel();lo=np.full((len(u),3),1e9);hi=-lo;np.minimum.at(lo,g,V);np.maximum.at(hi,g,V);c=np.round((lo+hi)*2e3).astype(np.int64);v=(hash3(c[:,0],c[:,1],c[:,2],7)+1)/2;return v[g],len(u)
class _M:
    def __init__(s,n):s.name=n
class _D:
    def __init__(s,m):s.materials=[_M(m)]
class Ready:
    """what shop.pack() takes for an object: one material's worth of a part, finished"""
    def __init__(s,mat,V,N,U,I,e):s.data=_D(mat);s.V,s.N,s.U,s.I,s.e=V,N,U,I,e;s.v,s.n=loose(V,I);s.ao=None
    def stretched(s,axis,L):
        k={'x':0,'y':1}[axis];s.V=s.V.copy();s.V[:,k]/=L;s.N=s.N.copy();s.N[:,k]*=L;s.N=nrm(s.N);return s
def ready(ps,far=FAR,inset=True):
    d={}
    for p in ps:d.setdefault((p.mat,p.name in('spring','coil')),[]).append(p)
    return [Ready(m,*dress(join(v,'spring' if s else 'x'),far,inset)) for (m,s),v in d.items()]
def bake(groups,others=(),R=1600,nd=192,again=True,close=False):
    """openness for all of groups (lists of Ready) at once, others (Pieces) standing in the way too; where it changes fast along a side the side is cut once more"""
    al=[r for g in groups for r in g]
    def ask(P,N):
        V=[r.V for r in al]+[p.V for p in others];I=[r.I for r in al]+[p.I for p in others];o=np.r_[0,np.cumsum([len(v) for v in V])];return openness(P,N,np.concatenate(V),np.concatenate([i+k for i,k in zip(I,o)]),nd,R)
    a=np.split(ask(np.concatenate([r.V for r in al]),np.concatenate([r.N for r in al])),np.cumsum([len(r.V) for r in al])[:-1])
    for r,x in zip(al,a):r.ao=x
    if again:
        P,N,todo=[],[],[]
        for r in al:
            S=sides(r.I);E=S[0];l=np.linalg.norm(r.V[E[:,1]]-r.V[E[:,0]],axis=1);c=(np.abs(r.ao[E[:,0]]-r.ao[E[:,1]])>.13)&(l>.0045);todo.append((S,c));P.append((r.V[E[c,0]]+r.V[E[c,1]])/2);N.append(nrm(r.N[E[c,0]]+r.N[E[c,1]]))
        a=np.split(ask(np.concatenate(P),np.concatenate(N)),np.cumsum([len(p) for p in P])[:-1])
        for r,(S,c),x in zip(al,todo,a):
            if not c.any():continue
            n=len(r.V);(r.V,r.N,r.U,e,v,ao),r.I=cutsides([r.V,r.N,r.U,r.e[:,None],r.v[:,None],r.ao[:,None]],r.I,S,c,np.full(len(S[0]),.5));r.N=nrm(r.N);r.e,r.v,r.ao=e[:,0],v[:,0],ao[:,0].astype(f32);r.ao[n:]=x
    return groups
def _part(objs,index):
    """for shop.pack(): the flat arrays, neighbours close together, directions in steps of a thirtieth of a degree"""
    P,N,U,A,E,M,W,I=[],[],[],[],[],[],[],[];o=0
    for r in objs:
        i=np.ascontiguousarray(r.I,np.int32);q=np.zeros(len(i),np.int64);lib()[1].order(len(r.V),c_(i),ctypes.c_int64(len(i)),q.ctypes.data_as(ctypes.c_void_p));i=r.I[q];k,f,inv=np.unique(i.ravel(),return_index=True,return_inverse=True);s=np.argsort(f);rank=np.empty(len(k),np.int64);rank[s]=np.arange(len(k));v=k[s]
        n=r.N[v];l=np.abs(n).sum(1,keepdims=True)+1e-12;n=n/l;b=n[:,1]<0;sg=lambda a:np.where(a>=0,1.,-1.);x=np.where(b,(1-np.abs(n[:,2]))*sg(n[:,0]),n[:,0]);z=np.where(b,(1-np.abs(n[:,0]))*sg(n[:,2]),n[:,2]);x,z=np.round(x*2047)/2047,np.round(z*2047)/2047
        y=1-np.abs(x)-np.abs(z);t=np.maximum(-y,0);n=nrm(np.stack([x-t*sg(x),y,z-t*sg(z)],1))
        P.append(r.V[v]);N.append(n);U.append(r.U[v]);A.append(np.round(r.ao[v]*96)/96);E.append(np.round(r.e[v]*31)/31);W.append(r.v[v]);M.append(np.full(len(v),index[r.data.materials[0].name],np.int32));I.append(rank[inv.ravel()]+o);o+=len(v)
    return np.concatenate(P).astype(f32),np.concatenate(N),np.concatenate(U).astype(f32),np.concatenate(A),np.concatenate(E),np.concatenate(M),np.concatenate(W),np.concatenate(I).astype(np.int64)
shop._part=_part
