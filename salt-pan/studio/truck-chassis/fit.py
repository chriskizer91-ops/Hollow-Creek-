"""does the chassis fit under the new body? python3 fit.py : which pieces of the body (read from its maker's folder) cut which pieces of the frame, and of the wheels and axles at full bump and lock"""
from kit import *
import proof,plan,pictures
from mathutils.bvhtree import BVHTree
def cut(a,b):
    lo,hi=np.maximum(a[1].min(0),b[1].min(0))-1e-4,np.minimum(a[1].max(0),b[1].max(0))+1e-4
    if (lo>hi).any():return None
    s=[]
    for t in(a,b):
        k=np.ones(len(t[2]),bool)
        for x in range(3):q=t[1][:,x][t[2]];k&=(q.max(1)>=lo[x])&(q.min(1)<=hi[x])
        k=np.flatnonzero(k)
        if not len(k):return None
        u,q=np.unique(t[2][k].ravel(),return_inverse=True);s.append((k,BVHTree.FromPolygons(t[1][u].tolist(),q.reshape(-1,3).tolist())))
    h=s[0][1].overlap(s[1][1]);return a[1][a[2][s[0][0][np.array(h)[:,0]]]].mean(1) if len(h)>=8 else None
if __name__=='__main__':
    proof.mats();B=[(f'{k}/{n}',p.V.astype(f32),p.I) for k,n,m,p in pictures.body_kits() if k!='rack'];print(len(B),'pieces of the body')
    def run(tag,A):
        for a in A:
            for b in B:
                c=cut(a,b)
                if c is not None:lo,hi=c.min(0),c.max(0);print(f'{tag} {a[0]} x {b[0]}: {len(c)} at x {lo[0]:.3f}..{hi[0]:.3f} y {lo[1]:.3f}..{hi[1]:.3f} z {lo[2]:.3f}..{hi[2]:.3f}');sys.stdout.flush()
        print(f'--- {tag}: looked at');sys.stdout.flush()
    run('frame',[(f'{n}.{p.name}',p.V.astype(f32),p.I) for n in('frame_steel','frame_drive','frame_pipes','frame_shells','engine') for p in tidy(load(n),n)])
    for nm in('bump','bumpL','bumpR','twist','twist2'):run(nm,[(n,q.V.astype(f32),q.I) for n,s,f in proof.place_all(proof.POSES[nm],False,lambda n,s:n in('tyre','axleF','axleR') or n[:4] in('coil','shoc')) for q in [join([f(p) for p in proof.parts(n)],n)]])
