"""THE FILM SET'S SIDE OF IT: opens the finished files and puts every part in its place with nothing but their info, then measures how far each point lies from where proof.py had it.
   python3 settest.py      A plain example of how the set can do it (place_by_info). Prints the largest difference of each part in millimetres"""
import sys
from kit import *
import proof,plan
def far(X,Q):
    """from each point to the nearest place on the surface of the pieces Q"""
    from mathutils.bvhtree import BVHTree
    d=np.full(len(X),9.)
    for p in Q:
        a,b=p.V.min(0),p.V.max(0);g=np.linalg.norm(np.maximum(np.maximum(a-X,X-b),0),axis=1);k=np.flatnonzero(g<np.minimum(d,.05))
        if not len(k):continue
        T=BVHTree.FromPolygons(p.V.tolist(),p.I.tolist())
        for i in k:
            h=T.find_nearest(X[i].tolist(),float(d[i])+1e-6)
            if h[3] is not None:d[i]=min(d[i],h[3])
    return d
def opened(name):
    H,B=shop.read(name);o={}
    for p,q in H['parts'].items():
        a=np.frombuffer(B,np.uint8,q['nv']*shop.STRIDE,q['v']).reshape(-1,shop.STRIDE);P=np.frombuffer(a[:,:6].tobytes(),'<u2').reshape(-1,3)/65535*(np.array(q['mx'])-q['mn'])+q['mn'];uv=np.frombuffer(a[:,12:16].tobytes(),'<f2').reshape(-1,2).astype(float);o[p]=(P,uv)
    return H['info'],o
def frame_of(x,z):
    """columns x, y, z of a link's own frame"""
    x=nrm(x);z=nrm(z-x*(z@x));return np.stack([x,np.cross(z,x),z],1)
def place_by_info(J,lift,steer):
    """lift: how far each wheel stands over its place at rest (front right, front left, rear right, rear left); steer in radians, + to the left -> list of (part, side, function of (points, uv))"""
    W=J['wheels'];y0=W['centreF'][1];hz=W['centreF'][2];o=[];ax={}
    for k,x,a,b in(('axleF',W['centreF'][0],lift[0],lift[1]),('axleR',W['centreR'][0],lift[2],lift[3])):ax[k]=(np.array([x,y0+(a+b)/2,0]),Rx(-math.asin((a-b)/(2*hz))))
    turnL=np.diag([-1.,1,-1])                                                    # half a turn about the upright axis
    wheel={}
    for k in('axleF','axleR'):
        c,R=ax[k];o.append((k,0,lambda P,u,c=c,R=R:P@R.T+c))
        for n,s in(('right',1),('left',-1)):
            o0=c+R@np.array([0,0,hz*s]);A=R@(Ry(steer) if k=='axleF' else np.eye(3));wheel[k,n]=(o0,A);B=A if s>0 else A@turnL
            for p in('tyre','rim','disc'):o.append((p,s,lambda P,u,B=B,o0=o0:P@B.T+o0))
            cal={('axleF',1):'caliper',('axleF',-1):'caliperFL',('axleR',1):'caliperRR',('axleR',-1):'caliperRL'}[k,s];o.append((cal,s,lambda P,u,A=A,o0=o0:P@A.T+o0))
    side=lambda q:-1 if q.get('side')=='left' else 1 if q.get('side') else 0
    def link(q,a,b,z):
        L0=q['length'];e0,e1=q['rigid'];d=b-a;L=np.linalg.norm(d);A=frame_of(d,z)
        g=None
        if 'arc' in q:t=np.array(q['bow']);w=np.interp(L,t[:,0],t[:,1])-q['bowAtRest'];g=(-w*math.cos(q['turn']),w*math.sin(q['turn']))          # a hose keeps its length
        def f(P,u):
            m=P[:,0]*L0;m=np.where(m<e0,m,np.where(m>L0-e1,L-(L0-m),e0+(m-e0)*(L-e1-e0)/(L0-e1-e0)));V=np.c_[m,P[:,1:]]
            if g:k=np.sin(PI*np.clip(P[:,0],0,1))**1.5;V[:,1]+=g[0]*k;V[:,2]+=g[1]*k
            return V@A.T+a
        o.append((q['part'],side(q),f))
    up=np.array([0,1.,0]);kn=lambda n,p:wheel['axleF',n][0]+wheel['axleF',n][1]@np.array(p)
    # the pitman arm: closed form
    q=J['pitman'];ax0=np.array(q['axis']);c0=ax0-[0,q['ballBelow'],0];drag=[l for l in J['links'] if l['part']=='linkDrag'][0];dam=[l for l in J['links'] if l['part']=='linkDamper'][0];D=kn('right',drag['second']['at']);d=D-c0;r=q['radius'];K=(d@d+r*r-q['dragLength']**2)/(2*r);t=math.acos(np.clip(K/math.hypot(d[0],d[2]),-1,1));f=min((math.atan2(d[2],-d[0])+s*t for s in(1,-1)),key=lambda f:abs((f-q['rest']+PI)%TAU-PI));e=c0+r*np.array([-math.cos(f),0,math.sin(f)]);A=Ry(f);o.append(('pitman',0,lambda P,u,A=A:P@A.T+ax0))
    link(drag,e,D,np.cross(D-e,up));x=nrm(D-e);g=D+(e-D)*dam['second']['share']+nrm(up-x*x[1])*dam['second']['lift'];link(dam,np.array(dam['first']['at']),g,up)
    for q in J['links']:
        if 'of' not in q:
            if q['part']=='linkTie':a,b=kn('right',q['first']['at']),kn('left',q['second']['at']);link(q,a,b,np.cross(b-a,up))
            continue
        a=np.array(q['body']);b=kn(q['side'],q['on']) if q['of']=='knuckle' else ax[q['of']][0]+ax[q['of']][1]@np.array(q['on']);z=np.cross(b-a,up) if 'up' in q else np.array(q['z'])+ax[q['of']][1]@np.array(q['z']);link(q,a,b,z)
    for q in J['springs']:
        c,R=ax[q['axle']];b=np.array(q['body']);a=c+R@np.array(q['on']);y=nrm(b-a);x=nrm(np.cross(y,np.array([0,0,1.])+R@np.array([0,0,1.])));A=np.stack([x,y,np.cross(x,y)],1);s=side(q);A=A if s>0 else A@turnL
        o.append((q['low'],s,lambda P,u,A=A,a=a:P@A.T+a));o.append((q['up'],s,lambda P,u,A=A,b=b:P@A.T+b))
        if 'spring' in q:
            L0=q['springLength'];L=np.linalg.norm(b-a)-q['seatLow']-q['seatUp'];top=b-y*q['seatUp'];o.append((q['spring'],s,lambda P,u,A=A,top=top,L0=L0,L=L:np.c_[P[:,0],(P[:,1]*L0-u[:,1])*(L/L0)+u[:,1],P[:,2]]@A.T+top))
    return o
if __name__=='__main__':
    J,G=opened('truck-axles');G.update(opened('truck-wheel')[1]);rg=np.random.default_rng(1);proof.LIGHT=False;worst=0
    for nm in sys.argv[1:] or('rest','bump','twist2','lockL'):
        q=proof.POSES[nm];h=[]
        for k in 'FR':c,R=q.ax[k];m=c[1]-plan.Y0;d=plan.HZ*R[1,2];h+=[m+d,m-d]                     # right, left
        mine=place_by_info(J,h,q.steer);
        if True:
            seen={};places={}
            for n,s,f in mine:
                # links that are two on an axle are told apart by where they stand
                P,u=G[n];i=rg.permutation(len(P))[:24];X=f(P[i],u[i]);best=1e9
                for m,t,g in places.setdefault(n,[z for z in proof.place_all(q,True,lambda a,b:a==n)]):
                    d=far(X,[g(p) for p in proof.parts(n)]).max()
                    best=min(best,d)
                seen[n]=max(seen.get(n,0),best*1e3)
            print(f'{nm:7s} largest difference {max(seen.values()):.2f} mm  ('+', '.join(f'{k} {v:.2f}' for k,v in sorted(seen.items(),key=lambda x:-x[1])[:4])+')');sys.stdout.flush();worst=max(worst,max(seen.values()))
    print('the info puts everything where it belongs' if worst<1 else 'SOMETHING IS OFF')
