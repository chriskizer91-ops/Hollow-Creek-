"""THE WHOLE CHASSIS PUT TOGETHER at any height, roll and steering angle: for the proof pictures, for the test that nothing passes through anything else, and as the
   plain rule book for the film set: place(pose) lists every part with the matrix that puts it where it belongs."""
from kit import *
import plan,axles,links,frame,rim,tyre
I3=np.eye(3)
def info():return json.load(open(WORK+'/links.json'))
def along(a,b,z):
    """a link's own frame: x from a to b, z as near to the hint as it can (the axis of its bolts)"""
    x=nrm(b-a);z=np.asarray(z,float);z=nrm(z-x*(z@x));return np.stack([x,np.cross(z,x),z],1)
def stretch(L0,L,e0,e1):
    """only the plain middle of a link gives: its ends keep their shape"""
    def f(V):x=V[:,0];m=x.copy();q=x>L0-e1;m[q]=L-(L0-x[q]);k=(x>=e0)&~q;m[k]=e0+(x[k]-e0)/(L0-e1-e0)*(L-e1-e0);W=V.copy();W[:,0]=m;return W
    return f
def spring(L0,L):
    """the coil at another length, its wire kept round: uv.y is the height over the wire's middle"""
    def f(p):q=p.copy();h=p.uv[:,1].astype(float);q.V[:,1]=(p.V[:,1]-h)*(L/L0)+h;return q
    return f
def place_all(P,wheels=True,only=None):
    """-> list of (name, side, function that puts the pieces in place)"""
    J=info();o=[];put=lambda A,t:(lambda p:p.mul(A,t));spin=np.diag([-1.,1,-1])
    def link(n,a,b,z,s=1):
        L0=J[n]['length'];e0,e1=J[n]['rigid'];L=float(np.linalg.norm(b-a));A=along(a,b,z);g=stretch(L0,L,e0,e1)
        push=links.hosepush(n[4:],L0,L) if n[:4]=='hose' else None
        def f(p):
            q=p.copy()
            if push:dy,dz=push(p.V[:,0]/L0);q.V=p.V.copy();q.V[:,1]+=dy;q.V[:,2]+=dz;q.V=g(q.V);q.N=flatN(q.V,q.I)
            else:q.V=g(p.V)
            return q.mul(A,a)
        o.append((n,s,f))
    for k,x in(('F',plan.XF),('R',plan.XR)):
        c,R=P.ax[k];o.append(('axle'+k,0,put(R,c)));T=lambda p,k=k:P.axle(k,p);Z=np.array([0,0,1.])+R@np.array([0,0,1.])          # bolts of the joints: half way between the body's and the axle's, so both ends share the twist
        for s in(1,-1):
            w,W=P.wheel(k,s);cal={('F',1):'caliper',('F',-1):'caliperFL',('R',1):'caliperRR',('R',-1):'caliperRL'}[k,s];o.append((cal,s,put(W,w)))
            if wheels:
                for n in('disc','rim','tyre'):o.append((n,s,put(W if s>0 else W@spin,w)))
            low=plan.LOWF if k=='F' else plan.LOWR;m=lambda p,s=s:p*np.array([1,1,s]);link('linkLow',m(low['b']),T(m(low['a'])),Z,s)
            up=(plan.UPF if k=='F' else plan.UPR)[0 if s>0 else 1];link('linkUp',up['b'],T(up['a']),Z,s)
            for q,l,u in((plan.COILF if k=='F' else plan.COILR,'coilLow'+k,'coilUp'+k),(plan.SHOCKF if k=='F' else plan.SHOCKR,'shockLow'+k,'shockUp'+k)):
                b,a=m(q['b']),T(m(q['a']));d=nrm(b-a);z=Z;x=nrm(np.cross(d,z));A=np.stack([x,d,np.cross(x,d)],1);A=A if s>0 else A@spin;o.append((l,s,put(A,a)));o.append((u,s,put(A,b)))
                if l[0]=='c':L0=J['spring'+k]['length'];g=spring(L0,float(np.linalg.norm(b-a))-plan.SEAT0-plan.SEAT1);t=b-d*plan.SEAT1;o.append(('spring'+k,s,lambda p,g=g,A=A,t=t:g(p).mul(A,t)))
    c,R=P.ax['F'];link('linkTrack',plan.TRACK['b'],P.axle('F',plan.TRACK['a']),(1,0,0));K=P.wheel('F',1)[1]
    link('linkTie',P.knuckle(1,plan.TIE),P.knuckle(-1,plan.TIE),np.cross(P.knuckle(-1,plan.TIE)-P.knuckle(1,plan.TIE),(0,1,0)))
    f,e,D=P.pitman();up=(0,1,0);link('linkDrag',e,D,np.cross(D-e,up));q=plan.PIT;o.append(('pitman',0,put(Ry(f),q['c']+[0,plan.PIT_UP,0])));d=nrm(D-e);yy=nrm(np.array([0,1.,0])-d*d[1]);g=D+(e-D)*plan.DAMP['t']+yy*plan.DAMP['lift'];link('linkDamper',plan.DAMP['b'],g,(0,1,0))
    ZZ=lambda k:np.array([0,0,1.])+P.ax[k][1]@np.array([0,0,1.]);link('shaftF',plan.CASEF,P.axle('F',plan.PINF),ZZ('F'));link('shaftR',plan.CASER,P.axle('R',plan.PINR),ZZ('R'))
    for s in(1,-1):b=plan.HOSEF['b']*[1,1,s];a=P.knuckle(s,plan.HOSEF['a']);link('hoseF' if s>0 else 'hoseFL',b,a,np.cross(a-b,up),s)
    b=plan.HOSER['b'];a=P.axle('R',plan.HOSER['a']);link('hoseR',b,a,np.cross(a-b,up))
    for n in('frame_steel','frame_drive','engine','frame_pipes','frame_shells'):o.append((n,0,lambda p:p))
    return o if only is None else [q for q in o if only(q[0],q[1])]
_c={};LIGHT=True                                              # pictures and tests here use thinned wheels
def parts(n):
    if n not in _c:_c[n]=load(n+('_light' if LIGHT and n in('tyre','rim') else ''))
    return _c[n]
def scene(P,skip=(),wheels=True,only=None):return [f(p) for n,s,f in place_all(P,wheels,only) if n not in skip for p in parts(n)]
POSES=dict(dl7=plan.Pose(-.18,-.18,-.18,-.18,.10),d15=plan.Pose(-.15,-.15,-.15,-.15,.10),d13=plan.Pose(-.13,-.13,-.13,-.13,.15),d12=plan.Pose(-.12,-.12,-.12,-.12,.22),dl3=plan.Pose(-.18,-.18,-.18,-.18,.13),dl4=plan.Pose(-.18,-.18,-.18,-.18,.4),dl5=plan.Pose(-.18,-.18,-.18,-.18,-.45),dl6=plan.Pose(-.18,-.18,-.18,-.18,-.35),d1L=plan.Pose(-.11,-.11,-.11,-.11,.6),rest=plan.Pose(),droop=plan.Pose(-.18,-.18,-.18,-.18),bump=plan.Pose(.14,.14,.14,.14),twist=plan.Pose(.14,-.18,-.18,.14),twist2=plan.Pose(-.18,.14,.14,-.18),lockL=plan.Pose(0,0,0,0,.6),lockR=plan.Pose(0,0,0,0,-.6),one=plan.Pose(.14,0,.14,0),two=plan.Pose(0,.14,0,.14),bumpL=plan.Pose(.14,.14,.14,.14,.6),bumpR=plan.Pose(.14,.14,.14,.14,-.6),droopL=plan.Pose(-.18,-.18,-.18,-.18,.6),droopR=plan.Pose(-.18,-.18,-.18,-.18,-.6))
def mats():new();tyre.materials();rim.materials();links.materials();axles.materials();frame.materials()
# ---------------------------------------------------------------- does anything pass through anything else?
JOINED={frozenset(q) for q in [('axleF','caliper'),('axleF','caliperFL'),('axleR','caliperRR'),('axleR','caliperRL')]+[(c,w) for c in('caliper','caliperFL','caliperRR','caliperRL') for w in('disc',)]+[('disc','rim'),('rim','tyre'),('disc','axleF'),('disc','axleR'),('rim','axleF'),('rim','axleR')]+[('coilLow'+k,'coilUp'+k) for k in 'FR']+[('shockLow'+k,'shockUp'+k) for k in 'FR']+[('spring'+k,'coil'+l+k) for k in 'FR' for l in('Low','Up')]}
def joints(P):
    """where parts are meant to meet"""
    o=[];T=P.axle
    for k,L,U,C,S in(('F',plan.LOWF,plan.UPF,plan.COILF,plan.SHOCKF),('R',plan.LOWR,plan.UPR,plan.COILR,plan.SHOCKR)):
        for u in U:o+=[u['b'],T(k,u['a'])]
        for q in(L,C,S):
            for s in(1,-1):m=np.array([1,1,s]);o+=[q['b']*m,T(k,q['a']*m)]
    for s in(1,-1):o+=[P.knuckle(s,plan.TIE),P.knuckle(s,plan.TIE)+[0,.03,0],P.knuckle(s,plan.HOSEF['a']),plan.HOSEF['b']*[1,1,s]]
    f,e,D=P.pitman();g=D+(e-D)*plan.DAMP['t'];o+=[plan.TRACK['b'],T('F',plan.TRACK['a']),D,D-[0,.03,0],e,e+[0,.03,0],plan.PIT['c']+[0,.05,0],plan.PIT['c']+[0,.09,0],g+[0,plan.DAMP['lift'],0],g+[0,.02,0],plan.DAMP['b'],plan.CASEF,plan.CASER,T('F',plan.PINF),T('R',plan.PINR),plan.HOSER['b'],T('R',plan.HOSER['a'])];return np.array(o)
def test(names,among=None):
    """for every pose the pairs of parts whose skins cut each other away from where they are joined: how many triangles, where, how deep about"""
    from mathutils.bvhtree import BVHTree
    for nm in names:
        T=[];J=joints(POSES[nm])
        for n,s,f in place_all(POSES[nm]):
            q=[f(p) for p in parts(n)];V=np.concatenate([p.V for p in q]).astype(f32);o=np.r_[0,np.cumsum([len(p.V) for p in q])];F=np.concatenate([(p.I+k).astype(np.int32) for p,k in zip(q,o)]);nms=np.concatenate([np.full(p.nt,i,np.int16) for i,p in enumerate(q)]);T.append((n,s,V,F,[p.name for p in q],nms,V.min(0),V.max(0)))
        out=[]
        def near(t,lo,hi):                                             # only the triangles where the two could meet
            V,F=t[2],t[3];k=np.ones(len(F),bool)
            for x in range(3):q=V[:,x][F];k&=(q.max(1)>=lo[x])&(q.min(1)<=hi[x])
            return np.flatnonzero(k)
        def tree(t,k):u,q=np.unique(t[3][k].ravel(),return_inverse=True);return BVHTree.FromPolygons(t[2][u].tolist(),q.reshape(-1,3).tolist())
        for i in range(len(T)):
            for j in range(i+1,len(T)):
                a,b=T[i],T[j]
                if among and a[0] not in among and b[0] not in among:continue
                if frozenset((a[0],b[0])) in JOINED and a[1]*b[1]>=0 or (a[0][:5]=='frame' and (b[0][:5]=='frame' or b[0]=='engine')) or (b[0][:5]=='frame' and a[0]=='engine'):continue
                if (a[6]>b[7]).any() or (b[6]>a[7]).any():continue
                lo,hi=np.maximum(a[6],b[6])-1e-4,np.minimum(a[7],b[7])+1e-4;ka,kb=near(a,lo,hi),near(b,lo,hi)
                if not len(ka) or not len(kb):continue
                h=tree(a,ka).overlap(tree(b,kb))
                if not h:continue
                k=np.array(h);k=np.stack([ka[k[:,0]],kb[k[:,1]]],1);c=a[2][a[3][k[:,0]]].mean(1);d=np.linalg.norm(c[:,None]-J[None],axis=2).min(1);far=d>(.062 if 'shaft' in a[0]+b[0] else .034);far&=~((np.array(a[4])[a[5][k[:,0]]]=='pad')&(np.array(b[4])[b[5][k[:,1]]]=='stop'))
                if not far.any():continue
                k=k[far];c=c[far];lo,hi=c.min(0),c.max(0);w=sorted({a[4][x] for x in np.unique(a[5][k[:,0]])}),sorted({b[4][x] for x in np.unique(b[5][k[:,1]])});sd=lambda q:{1:' right',-1:' left',0:''}[q]
                out.append(f'  {a[0]}{sd(a[1])} x {b[0]}{sd(b[1])}: {len(k)} at x {lo[0]:.3f}..{hi[0]:.3f} y {lo[1]:.3f}..{hi[1]:.3f} z {lo[2]:.3f}..{hi[2]:.3f}  {w[0][:4]} | {w[1][:4]}')
        print(f'--- {nm}: {len(out)} places');[print(x) for x in out];sys.stdout.flush()
def body(poses=('rest','bump','twist','twist2','lockL','lockR','bumpL','bumpR'),deep=.0005):
    """the same against the body its maker has left in ../truck-body: at rest every fixed part, in the poses all that moves. Meant to touch: rubber mounts, bumper arms and their plates"""
    import pictures
    from mathutils.bvhtree import BVHTree
    K=[(k,n,p.V.astype(float),p.I) for k,n,m,p in pictures.body_kits(('shell','nose','trim','tail','glass','rack','cabin'))]
    if not K:print('--- body: not there');return
    lo=[q[2].min(0) for q in K];hi=[q[2].max(0) for q in K];seen=set()
    for nm in poses:
        out=[]
        for n,s,f in place_all(POSES[nm]):
            fixed=n[:5]=='frame' or n=='engine'
            if fixed!=(nm=='rest') and not(nm=='rest'):continue
            q=[f(p) for p in parts(n)]
            for p in tidy(q,n):
                V=p.V.astype(float);a,b=V.min(0),V.max(0);T=V[p.I];t0,t1=T.min(1),T.max(1)
                for i,(k,m,W,J) in enumerate(K):
                    if (a>hi[i]).any() or (b<lo[i]).any():continue
                    u,v=np.maximum(a,lo[i]),np.minimum(b,hi[i]);x=np.flatnonzero((t1>=u).all(1)&(t0<=v).all(1))
                    if not len(x):continue
                    R=W[J];y=np.flatnonzero((R.max(1)>=u).all(1)&(R.min(1)<=v).all(1))
                    if not len(y):continue
                    tr=lambda V,F:(lambda g,h:BVHTree.FromPolygons(V[g].tolist(),h.reshape(-1,3).tolist()))(*np.unique(F.ravel(),return_inverse=True));h=tr(V,p.I[x]).overlap(tr(W,J[y]))
                    if h:c=T[x[np.array(h)[:,0]]].mean(1);out.append(f'  {n}{ {1:" right",-1:" left",0:""}[s]} {p.name or "-"} ({p.mat}) x {k}.{m}: {len(h)} at x {c[:,0].min():.3f}..{c[:,0].max():.3f} y {c[:,1].min():.3f}..{c[:,1].max():.3f} z {c[:,2].min():.3f}..{c[:,2].max():.3f}')
        print(f'--- body, {nm}: {len(out)} places');[print(x) for x in out];sys.stdout.flush()
VIEWS=dict(front=((3.2,.75,1.9),(1.45,.62,.1),36,1500,900,.7),frontlow=((2.9,.22,.9),(1.5,.60,.0),46,1500,900,.7),rear=((-3.1,.55,1.7),(-1.3,.62,.1),36,1500,900,2.4),side=((.1,.55,4.6),(.08,.62,0),52,1800,700,1.3),below=((.05,-3.4,.0),(.05,.6,0),66,1900,900,-1.2),wellF=((1.75,.62,1.75),(1.50,.62,.45),40,1400,1000,1.2),wellR=((-1.05,.62,1.75),(-1.36,.62,.45),40,1400,1000,1.2),steerF=((2.55,.62,.10),(1.70,.58,-.10),50,1500,900,.3),pinR=((-.25,.22,.55),(-1.2,.55,.05),55,1500,900,2.2),mid=((.9,.08,.55),(-.3,.70,.0),70,1500,900,-1.4))
if __name__=='__main__':
    mats();a=sys.argv[1:]
    if a[0]=='body':body(a[1:] or ('rest','bump','twist','twist2','lockL','lockR','bumpL','bumpR'))
    elif a[0]=='test':test([x for x in a[1:] if x in POSES] or list(POSES),[x for x in a[1:] if x not in POSES])               # test [poses] [only the pairs with these parts]
    else:
        w='nowheels' not in a;c='c' in a
        for ps in [x for x in a if x in POSES]:
            S=scene(POSES[ps],('tyre','rim','disc') if not w else (),w)
            for v in [x for x in a if x in VIEWS]:e,l,f,W,H,t=VIEWS[v];quick(f'pr-{ps}-{v}',S,e,l,f,W=W,H=H,turn=t,clay=c,up=(0,1,0) if v!='below' else (0,0,-1) if False else (0,0,1))
