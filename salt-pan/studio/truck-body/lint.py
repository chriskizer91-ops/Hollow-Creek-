import sys
from geo import *
for n in sys.argv[1:]:
    for p,nm,m,g in kit(n):
        if g.F.max()>=len(g.V):print("BROKEN",nm);continue
        e=g.V[g.F].astype(float);c=np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]);a=np.linalg.norm(c,axis=1);d=(un(c)[:,None]*g.N[g.F].astype(float)).sum(2).min(1);b=(d<.1)&(a>1e-9);l=np.linalg.norm(e-np.roll(e,1,1),axis=2).max(1)
        if b.sum()>0 or (a<1e-12).mean()>.02:print(f'{p}/{nm} {m}: {len(g.F)} tris, {b.sum()} turned wrongly (area {a[b].sum()*5e3:.1f} cm2, e.g. {e[b][0].mean(0).round(3) if b.any() else ""}), {(a<1e-12).sum()} empty, box {g.V.min(0).round(2)} {g.V.max(0).round(2)}')
