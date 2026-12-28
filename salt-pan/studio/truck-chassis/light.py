"""THINNED WHEELS for the proof pictures and the test: a tenth of the tyre, a quarter of the rim (never packed)"""
from kit import *
import tyre,rim
new();tyre.materials();rim.materials()
for n,r in(('tyre',.10),('rim',.25)):
    o=[]
    for p in tidy(load(n),n):
        q=np.round(p.V*2e5).astype(np.int64);_,i,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);V=p.V[i];I=inv.ravel()[p.I];I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]
        A,T=thin(V,I,r) if len(I)>3000 else (V,I);o.append(Piece(A,T,None,p.mat,None,p.name))
    d=join([q.copy(mat='tyre') for q in o]) if 0 else None;save(n+'_light',[join([q for q in o if q.mat==m],n) for m in sorted({q.mat for q in o})])
