"""finds closed bodies that are turned inside out:   python3 inout.py kit kit ..."""
import sys
from geo import *
def comps(F,n):
    l=np.arange(n)
    while True:
        m=l[F].min(1);k=l.copy()
        for i in range(3):np.minimum.at(k,F[:,i],m)
        k=k[k]
        if (k==l).all():return l
        l=k
for kn in sys.argv[1:]:
    for p,nm,m,g in kit(kn):
        q=np.round(g.V*2e6).astype(np.int64);u,i=np.unique(q,axis=0,return_inverse=True);F=i.ravel()[g.F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];V=u/2e6;l=comps(F,len(V));c=l[F[:,0]]
        e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);k=e[:,0]*len(V)+e[:,1];a,j,n=np.unique(k,return_inverse=True,return_counts=True);op=np.bincount(np.tile(c,3),n[j.ravel()]==1,len(V))
        T=V[F]-V[F].mean((0,1));v=np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2]))/6;w=np.bincount(c,v,len(V));nt=np.bincount(c,minlength=len(V));ar=np.bincount(c,np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2,len(V))
        bad=(nt>0)&(op<=.02*nt)&(w<-1e-12);
        if bad.any():print(f'{kn} {p}/{nm} {m}: {bad.sum()} closed bodies inside out of {(nt>0).sum()}, {ar[bad].sum()*1e4:.1f} cm2')
