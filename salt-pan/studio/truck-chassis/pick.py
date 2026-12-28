"""WHAT IS THIS? python3 pick.py <shot> x y [x y ...]: which part, material and place lies under a dot of a picture (x, y as shares 0..1 from the left and from the top)"""
import sys
from kit import *
import pictures as Q
from mathutils.bvhtree import BVHTree
def pick(name,D_):
    q=Q.SHOTS[name];l=Q.Lens(q);tx=math.tan(math.radians(q['fov']/2));ty=tx*q['H']/q['W'];best=[(9e9,'')]*len(D_);dirs=[nrm(l.f+l.r*(2*a-1)*tx+l.u*(1-2*b)*ty) for a,b in D_];h=[]
    for k in 'FR':c,R=q['pose'].ax[k];m=c[1]-Q.plan.Y0;d=Q.plan.HZ*R[1,2];h+=[m+d,m-d]
    def run(tag,P,I,m,mats):
        ok=Q.crossing(l,P,I)[0];J=I[ok];mm=m[ok]
        if not len(J):return
        f,r=np.unique(J.ravel(),return_inverse=True);J=r.reshape(-1,3);T=None;V=P[f]
        for i,d in enumerate(dirs):
            v0,v1,v2=V[J[:,0]],V[J[:,1]],V[J[:,2]];e1,e2=v1-v0,v2-v0;pv=np.cross(d,e2);det=(e1*pv).sum(1);inv=1/np.where(np.abs(det)<1e-18,1e-18,det);tv=l.e-v0;u=(tv*pv).sum(1)*inv;qv=np.cross(tv,e1);w=(qv@d)*inv;t=(e2*qv).sum(1)*inv;g=np.flatnonzero((u>=0)&(w>=0)&(u+w<=1)&(t>.01))
            if len(g):
                k=g[t[g].argmin()]
                if t[k]<best[i][0]:best[i]=(t[k],f"{tag} {mats[mm[k]]['name']} at {np.round(l.e+d*t[k],3)}")
    H,o=Q.opened('truck-axles');J=H['info'];H2,o2=Q.opened('truck-wheel');HM={**{k:H for k in o},**{k:H2 for k in o2}};o.update(o2)
    for nm,s,f in Q.settest.place_by_info(J,h,q['pose'].steer):
        if nm not in q['skip']:P,N,U,ao,ed,va,I,m=o[nm];run(nm,f(P.astype(float),U),I,m,HM[nm]['mats'])
    for n in('truck-frame','truck-under')+(('../../truck-body/out/truck-body',) if q['body'] else ()):
        H,o=Q.opened(n)
        for k,(P,N,U,ao,ed,va,I,m) in o.items():
            if 'steer' not in k:run(n.split('/')[-1]+':'+k,P.astype(float),I,m,H['mats'])
    for (a,b),(t,w) in zip(D_,best):print(f'{a:.3f} {b:.3f}: {w}  ({t:.2f} m)')
if __name__=='__main__':v=[float(x) for x in sys.argv[2:]];pick(sys.argv[1],list(zip(v[::2],v[1::2])))
