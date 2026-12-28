"""TOOLS FOR SHAPE, all in numbers: panels cut out of the surface system with folded edges, plates, tubes, turned parts, rounded boxes, bolts, welds, letters.
A Mesh is corner points V, triangles F, the exact direction of the surface N at every corner, and UV in metres. Lengths in metres, game coordinates (x forward, y up, z right)."""
import bpy,numpy as np,os,math,json
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
import surf
D=os.path.dirname(os.path.abspath(__file__))+'/';OUT=os.environ.get('OUT',D+'out');os.makedirs(OUT,exist_ok=True)
un=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-15)
A3=lambda *a:np.array(a,float)
class Mesh:
    def __init__(s,V=None,F=None,N=None,UV=None):
        s.V=np.zeros((0,3)) if V is None else np.asarray(V,float).reshape(-1,3);s.F=np.zeros((0,3),int) if F is None else np.asarray(F,int).reshape(-1,3);s.N=N if N is None else np.asarray(N,float).reshape(-1,3);s.UV=np.zeros((len(s.V),2)) if UV is None else np.asarray(UV,float).reshape(-1,2)
        if s.N is None:s.N=facing(s.V,s.F)
        s.deep=None          # faces deep in a gap (skin() knows them): Kit.add gives them a dark finish
    def copy(s):return Mesh(s.V.copy(),s.F.copy(),s.N.copy(),s.UV.copy())
    def tf(s,R=None,t=(0,0,0),k=1.):
        """turned by R (columns: where the part's own x, y, z go), scaled, moved"""
        R=np.eye(3) if R is None else np.asarray(R,float);k=np.broadcast_to(np.asarray(k,float),3);M=R*k;V=s.V@M.T+np.asarray(t,float);N=un(s.N@np.linalg.inv(M));F=s.F if np.linalg.det(M)>0 else s.F[:,::-1];return Mesh(V,F,N,s.UV)
    def mv(s,x=0,y=0,z=0):return s.tf(None,(x,y,z))
    def mir(s):m=s.tf(np.diag([1.,1,-1]));m.deep=s.deep;return m
    def flip(s):return Mesh(s.V,s.F[:,::-1],-s.N,s.UV)
    def bend(s,f):
        """every corner moved by f(V)->V (N worked out anew from small steps)"""
        h=1e-5;V=f(s.V);t=np.cross(s.N,np.where(np.abs(s.N[:,:1])<.8,A3(1,0,0),A3(0,1,0)));t=un(t);b=np.cross(s.N,t);return Mesh(V,s.F,un(np.cross(f(s.V+t*h)-f(s.V-t*h),f(s.V+b*h)-f(s.V-b*h))),s.UV)
    def uv(s,k=1.,axis=None):
        """flat uv in metres by the main direction of each corner"""
        a=np.abs(s.N).argmax(1) if axis is None else np.full(len(s.V),axis);i=np.array([[2,1],[0,2],[0,1]])[a];s.UV=np.take_along_axis(s.V,i,1)*k;return s
    def __add__(s,o):return cat([s,o])
def cat(L):
    L=[m for m in L if m is not None and len(m.F)];o=0;F=[]
    if not L:return Mesh()
    for m in L:F.append(m.F+o);o+=len(m.V)
    return Mesh(np.concatenate([m.V for m in L]),np.concatenate(F),np.concatenate([m.N for m in L]),np.concatenate([m.UV for m in L]))
def facing(V,F,angle=None):
    """direction at every corner: the faces round it, large ones count more"""
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V)
    for k in range(3):np.add.at(N,F[:,k],n)
    return un(N)
def soft(m,deg=35):
    """corners split where faces meet at more than deg, smooth elsewhere"""
    V,F=m.V,m.F;key=np.round(V*2e5).astype(np.int64);_,w=np.unique(key,axis=0,return_inverse=True);w=w.ravel()[F];fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);ar=np.linalg.norm(fn,axis=1);u=fn/(ar[:,None]+1e-20);c=w.ravel();f=np.repeat(np.arange(len(F)),3);o=np.argsort(c,kind='stable');c,f=c[o],f[o];st=np.r_[0,np.flatnonzero(np.diff(c))+1];cn=np.diff(np.r_[st,len(c)]);N=np.zeros((len(c),3));cs=math.cos(math.radians(deg))
    for n in np.unique(cn):
        s0=st[cn==n];ix=s0[:,None]+np.arange(n);ff=f[ix];U=u[ff];d=np.einsum('aik,ajk->aij',U,U)>cs;N[ix]=np.einsum('aij,ajk->aik',d*1.,U*ar[ff][...,None])
    M=np.zeros_like(N);M[o]=N;V2=V[F.ravel()];UV=m.UV[F.ravel()];N2=un(M);r=np.concatenate([np.round(V2*2e5),np.round(N2*400),np.round(UV*1e4)],1).astype(np.int64);_,fi,inv=np.unique(r,axis=0,return_index=True,return_inverse=True);return Mesh(V2[fi],inv.ravel().reshape(-1,3),N2[fi],UV[fi])
# ---------- lines on paper ----------
def rounded(pts,close=True,step=.012,deg=8.,r=.004):
    """a chain of points (x,y[,radius]) with rounded corners, points close enough together"""
    P=[np.array(p[:2],float) for p in pts];R=[p[2] if len(p)>2 else r for p in pts];n=len(P);out=[]
    for i in range(n):
        p=P[i]
        if not close and i in(0,n-1):out.append(p);continue
        a,b=P[i-1]-p,P[(i+1)%n]-p;la,lb=np.linalg.norm(a),np.linalg.norm(b);a/=la;b/=lb;c=np.clip(a@b,-1,1);th=math.acos(c);turn=math.pi-th
        if R[i]<=0 or turn<.004:out.append(p);continue
        t=min(R[i]/math.tan(th/2),.499*la,.499*lb);q=t*math.tan(th/2);m=un(a+b);ctr=p+m*(q/math.sin(th/2));s0=p+a*t-ctr;s1=p+b*t-ctr;k=max(2,int(math.ceil(math.degrees(turn)/deg)));sg=np.sign(s0[0]*s1[1]-s0[1]*s1[0])
        for j in range(k+1):f=sg*turn*j/k;out.append(ctr+np.array([s0[0]*math.cos(f)-s0[1]*math.sin(f),s0[0]*math.sin(f)+s0[1]*math.cos(f)]))
    out=np.array(out);q=[];m=len(out)
    for i in range(m if close else m-1):
        a,b=out[i],out[(i+1)%m];l=np.linalg.norm(b-a)
        if l<1e-7:continue
        k=max(1,int(math.ceil(l/step)));q+=[a+(b-a)*j/k for j in range(k)]
    if not close:q.append(out[-1])
    return np.array(q)
def circle(r,n=64,c=(0,0),a0=0):a=a0+np.arange(n)/n*2*np.pi;return np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a)],1)
def rrect(w,h,r=.004,c=(0,0),step=1,deg=8):return rounded([(c[0]-w/2,c[1]-h/2,r),(c[0]+w/2,c[1]-h/2,r),(c[0]+w/2,c[1]+h/2,r),(c[0]-w/2,c[1]+h/2,r)],step=step,deg=deg)
def slot(w,h,c=(0,0),deg=8):return rrect(w,h,h/2*.999,c,deg=deg)
def curve(pts,n=40):
    """a smooth line through points of any dimension, evenly spaced"""
    P=np.array(pts,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];L=[surf.Line(np.stack([d,P[:,k]],1)) for k in range(P.shape[1])];t=np.linspace(0,d[-1],n*8);Q=np.stack([l(t) for l in L],1);e=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];return np.stack([np.interp(np.linspace(0,e[-1],n),e,Q[:,k]) for k in range(P.shape[1])],1)
def area(P):x,y=P[:,0],P[:,1];return .5*np.sum(x*np.roll(y,-1)-np.roll(x,-1)*y)
def inside(q,P):
    x,y=q[:,0],q[:,1];r=np.zeros(len(q),bool);a=P;b=np.roll(P,-1,0)
    for i in range(0,len(q),4000):
        X,Y=x[i:i+4000,None],y[i:i+4000,None];c=(a[:,1]>Y)!=(b[:,1]>Y);t=(b[:,0]-a[:,0])*(Y-a[:,1])/np.where(b[:,1]==a[:,1],1e-30,b[:,1]-a[:,1])+a[:,0];r[i:i+4000]=(np.sum(c&(X<t),1)%2)==1
    return r
def fill(loops,pts=None):
    """triangles between closed lines (the first outside, the others holes) and the points in between; numbers run through all lines, then the points"""
    P=np.concatenate(loops+([pts] if pts is not None and len(pts) else []));E=[];o=0
    for l in loops:n=len(l);E+=[(o+i,o+(i+1)%n) for i in range(n)];o+=n
    m=P.mean(0);s=1/np.abs(P-m).max();v,e,f,ov,_,_=delaunay_2d_cdt([Vector(p) for p in ((P-m)*s).tolist()],E,[],0,1e-7);v=np.array([tuple(a) for a in v])/s+m;f=np.array([t for t in f if len(t)==3],int);c=v[f].mean(1);k=inside(c,loops[0])
    for l in loops[1:]:k&=~inside(c,l)
    f=f[k];mp=np.array([a[0] if len(a) else int(((P-v[i])**2).sum(1).argmin()) for i,a in enumerate(ov)]);f=mp[f];f=f[(f>=0).all(1)];a=P[f];sg=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]);f=f[np.abs(sg)>1e-13];sg=sg[np.abs(sg)>1e-13];f[sg<0]=f[sg<0][:,::-1];return f
def inset(P,d,side=1):
    """a closed line moved inwards by d (counter clockwise lines: side 1)"""
    t=un(np.roll(P,-1,0)-P);n=np.stack([-t[:,1],t[:,0]],1);m=n+np.roll(n,1,0);l=(m*n).sum(1,keepdims=True);return P+side*d*m/np.maximum(l,.35)
# ---------- panels out of the surface system ----------
class Chart:
    """a flat map of a stretch of skin: how a point on paper finds its place on the skin and back.
    'z' seen from the side (x,y); 'y' from above (x,z); 'x' from the front or behind (z,y); 'o' unrolled round a line along x through c=(y,z): (x, angle*R); 'q' unrolled round a line along z through c=(x,y): (z, angle*R); 'b' ball round c: (turn*R, height*R)"""
    def __init__(s,F,kind,c=None,R=1.,t=(0,3),sg=1):s.F,s.k,s.c,s.R,s.t,s.sg=F,kind,c,R,t,sg
    def lift(s,q):
        a,b=q[:,0],q[:,1];o0=np.zeros(len(q));k=s.k
        if k=='z':o,d=np.stack([a,b,o0],1),A3(0,0,1)
        elif k=='y':o,d=np.stack([a,o0,b],1),A3(0,1,0)
        elif k=='x':o,d=np.stack([o0,b,a],1),A3(s.sg,0,0)
        elif k=='o':th=b/s.R;o,d=np.stack([a,o0+s.c[0],o0+s.c[1]],1),np.stack([o0,np.sin(th),np.cos(th)],1)
        elif k=='q':th=b/s.R;o,d=np.stack([o0+s.c[0],o0+s.c[1],a],1),np.stack([np.cos(th),np.sin(th),o0],1)
        elif k=='b':u,v=a/s.R,b/s.R;o,d=np.asarray(s.c,float),np.stack([np.cos(v)*np.sin(u),np.sin(v),np.cos(v)*np.cos(u)],1)
        return surf.shoot(s.F,o,d,*s.t)
    def flat(s,p):
        x,y,z=p[:,0],p[:,1],p[:,2];k=s.k
        if k=='z':return np.stack([x,y],1)
        if k=='y':return np.stack([x,z],1)
        if k=='x':return np.stack([z,y],1)
        if k=='o':return np.stack([x,np.arctan2(y-s.c[0],z-s.c[1])*s.R],1)
        if k=='q':return np.stack([z,np.arctan2(y-s.c[1],x-s.c[0])*s.R],1)
        d=un(p-np.asarray(s.c,float));return np.stack([np.arctan2(d[:,0],d[:,2])*s.R,np.arcsin(np.clip(d[:,1],-1,1))*s.R],1)
def roll(r=.002,H=.020,n=5,dark=0):
    """the folded edge of a sheet: distance from the edge, depth, tilt of the surface. dark: from this depth on the wall is out of the painter's reach (its last ring band is marked)"""
    a=np.linspace(0,np.pi/2,n+1);L=[(r*(1-math.sin(t)),r*(1-math.cos(t)),t) for t in a]
    return Hem(L+[(0,dark,np.pi/2),(0,H,np.pi/2)]) if dark else L+[(0,H,np.pi/2)]
class Hem(list):
    """a fold whose last band is dark"""
def loop3(chart,q,F=None):
    """a closed line on the skin with its directions: point, surface direction, inward direction"""
    p=chart.lift(q) if q.shape[1]==2 else surf.onto(chart.F,q);n=surf.normal(chart.F,p);t=un(np.roll(p,-1,0)-np.roll(p,1,0));return p,n,t
def skin(chart,loops,hem=None,cell=.02,tol=3.0,least=.0020,out=0.,uvk=1.,gap=None,floor=None):
    """a sheet of skin inside loops[0] and outside the others (lines on the chart's paper or on the skin itself), with folded edges. Returns the Mesh; its first ring lies hem[0] inside the line"""
    F=chart.F;hem=hem if hem is not None else roll();hems=hem if isinstance(hem[0],list) else [hem]*len(loops);V=[];N=[];T=[];Dk=[];o=0;flat=[];first=[];rims=[]
    for li,(q,hm) in enumerate(zip(loops,hems)):
        q=np.asarray(q,float);p,n,t=loop3(chart,q);dm=max(x[0] for x in hm)
        if 0<dm<.006:
            q=_more(q,p,dm);p,n,t=loop3(chart,q)
        f=chart.flat(p);ccw=area(f)>0;b=np.cross(n,t)            # which side of the line is the sheet?
        e=chart.flat(surf.onto(F,p+b*.0015));ins=inside(e,f)[::3].mean()>.5
        if ins==(li>0):b=-b
        if gap is not None:
            g=gap[li] if isinstance(gap,(list,tuple)) else gap;g=np.broadcast_to(g(p) if callable(g) else g,len(p))
            if np.any(g):p=surf.onto(F,p+b*np.minimum(g,.7*_bend(p,b))[:,None]);n=surf.normal(F,p);t=un(np.roll(p,-1,0)-np.roll(p,1,0));b2=np.cross(n,t);b=b2*np.sign((b2*b).sum(1).mean())
        rings=[];u=np.minimum(1,.85*_bend(p,b)/max(dm,1e-9)) if 0<dm<.006 else np.ones(len(p))      # in tight corners the fold gets narrower instead of crossing itself
        for d,h,ph in hm:
            w=surf.onto(F,p+b*(d*u)[:,None],2) if d else p;nn=surf.normal(F,w) if d else n;bb=un(b-nn*(b*nn).sum(1,keepdims=True));rings.append((w-nn*h,nn*math.cos(ph)-bb*math.sin(ph)))
        m=len(p);sg=(np.cross(t,b)*n).sum(1).mean()>0
        for w,nn in rings:V.append(w);N.append(nn)
        for k in range(len(rings)-1):
            i=np.arange(m);j=(i+1)%m;a0,a1,b0,b1=o+k*m+i,o+k*m+j,o+(k+1)*m+i,o+(k+1)*m+j;q1=np.concatenate([np.stack([a0,b1,a1],1),np.stack([a0,b0,b1],1)]);(Dk if isinstance(hm,Hem) and k==len(rings)-2 else T).append(q1 if sg else q1[:,::-1])
        if floor and floor.get(li):   # a dish: the last ring is closed by a bottom
            e=chart.flat(V[-1]);f=fill([e]) if area(e)>0 else fill([e[::-1]]);ix=o+(len(rings)-1)*m+(np.arange(m) if area(e)>0 else np.arange(m)[::-1]);f=ix[f];fv=np.concatenate(V);fn=np.cross(fv[f[:,1]]-fv[f[:,0]],fv[f[:,2]]-fv[f[:,0]]);f=np.where(((fn*np.concatenate(N)[f[:,0]]).sum(1)<0)[:,None],f[:,::-1],f);T.append(f)
        rims.append(o+(len(rings)-1)*m+np.arange(m));first.append(o+np.arange(m));flat.append(chart.flat(rings[0][0]));o+=m*len(rings)
    # points in between: finer where the skin turns faster
    lo,hi=flat[0].min(0),flat[0].max(0);c0=np.stack(np.meshgrid(np.arange(lo[0]-cell,hi[0]+cell,cell),np.arange(lo[1]-cell,hi[1]+cell,cell),indexing='ij'),-1).reshape(-1,2);size=cell;B=np.concatenate(flat);pts=[]
    keep=lambda c,s:_near(c,loops=flat,s=s)
    c=c0[keep(c0+size/2,size)];ct=math.cos(math.radians(tol));cache=[]
    while len(c):
        cor=np.concatenate([c,c+[size,0],c+[size,size],c+[0,size],c+[size/2,size/2]]);p=chart.lift(cor);n=surf.normal(F,p);m=len(c);n5=n.reshape(5,m,3);dv=np.min([(n5[i]*n5[j]).sum(1) for i in range(4) for j in range(i+1,5)],0);sp=(dv<ct)&(size/2>=least);pts.append(np.concatenate([np.round(cor[:4*m]/least*8)*least/8]));cache.append((cor,p,n))
        s2=size/2;c=np.concatenate([c[sp],c[sp]+[s2,0],c[sp]+[s2,s2],c[sp]+[0,s2]]);size=s2;c=c[keep(c+size/2,size)] if len(c) else c
    allc=np.concatenate([a[:len(a)//5*4] for a,_,_ in cache]);allp=np.concatenate([a[:len(a)//5*4] for _,a,_ in cache]);alln=np.concatenate([a[:len(a)//5*4] for _,_,a in cache]);lev=np.concatenate([np.full(len(a)//5*4,i) for i,(a,_,_) in enumerate(cache)])
    k=np.round(allc/least*4).astype(np.int64);_,fi=np.unique(k[::-1],axis=0,return_index=True);fi=len(k)-1-fi;allc,allp,alln,lev=allc[fi],allp[fi],alln[fi],lev[fi];g=inside(allc,flat[0])
    for l in flat[1:]:g&=~inside(allc,l)
    g&=_dist(allc,flat)>np.minimum(cell/2.**lev*.45,.007);allc,allp,alln=allc[g],allp[g],alln[g];f=fill(flat,allc);nb=sum(map(len,flat));ix=np.concatenate(first+[o+np.arange(len(allc))]);V.append(allp);N.append(alln);f=ix[f];V=np.concatenate(V);N=np.concatenate(N)
    fn=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]);bad=(fn*N[f[:,0]]).sum(1)<0;f[bad]=f[bad][:,::-1];T.append(f)
    sm=_small_holes(np.concatenate(T+Dk),np.concatenate([np.zeros(0,int)]+rims),V,N);T+=[sm] if len(sm) else []
    uv=np.concatenate([V[:,:1]+0,V[:,1:2]],1);nt=sum(map(len,T));M=Mesh(V+N*out,np.concatenate(T+Dk),N,uv);M.deep=(np.arange(len(M.F))>=nt) if Dk else None;return M
def _small_holes(F,rim,V,N):
    """triangles for what the flat filling left open beside the folds (a millimetre at a tight corner)"""
    n=len(V);_,w=np.unique(np.round(V*2e6).astype(np.int64),axis=0,return_inverse=True);w=w.ravel();back=np.zeros(w.max()+1,int);back[w]=np.arange(n);G=w[F];on=np.zeros(n,bool);on[w[rim]]=True;E=np.concatenate([G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]);E=E[E[:,0]!=E[:,1]];E.sort(1)
    u,c=np.unique(E[:,0]*n+E[:,1],return_counts=True);u=u[c==1];E=np.stack([u//n,u%n],1);E=E[~(on[E[:,0]]&on[E[:,1]])];nx={}
    for a,b in E.tolist():nx.setdefault(a,[]).append(b);nx.setdefault(b,[]).append(a)
    out=[]
    for s in sorted(nx):
        while nx[s]:
            L=[s];a=nx[s].pop();nx[a].remove(s)
            while a!=s and nx[a] and len(L)<60:L.append(a);b=nx[a].pop();nx[b].remove(a);a=b
            if a!=s or len(L)<3:continue
            L=[back[x] for x in L];P=V[L]
            if np.linalg.norm(np.ptp(P,0))>.03:continue
            m=len(L);j=int(np.argmin([np.linalg.norm(P-p,axis=1).max() for p in P]));L=L[j:]+L[:j];t=np.array([(L[0],L[q],L[q+1]) for q in range(1,m-1)]);nn=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]);out+=(t if (nn*N[t].sum(1)).sum()>0 else t[:,::-1]).tolist()
    return np.array(out,int).reshape(-1,3)
def _more(q,p,dm):
    """extra points on the straight pieces right beside corners tighter than the fold"""
    e=np.roll(p,-1,0)-p;l=np.linalg.norm(e,axis=1);t=e/(l[:,None]+1e-12);turn=np.linalg.norm(t-np.roll(t,1,0),axis=1);r=.5*(l+np.roll(l,1))/np.maximum(turn,1e-6);c=(turn>.05)&(np.minimum(l,np.roll(l,1))<dm*1.5)&(np.minimum(l,np.roll(l,1))/np.maximum(turn,1e-6)<dm*2.2);out=[];m=len(q)
    for i in range(m):
        j=(i+1)%m;out.append(q[i])
        if l[i]>.004 and(c[i] or c[j]):
            w=[x/l[i] for x in(.0012,.0030,.0060,.0110) if x<l[i]*.45];k=(w if c[i] else [])+([1-x for x in w[::-1]] if c[j] else []);out+=[q[i]+(q[j]-q[i])*x for x in k]
    return np.array(out)
def _bend(p,b):
    """how tight a closed line bends towards b, as a radius (very large where it is straight or bends the other way)"""
    e=np.roll(p,-1,0)-p;l=np.linalg.norm(e,axis=1);e/=l[:,None]+1e-12;k=((e-np.roll(e,1,0))*b).sum(1)/(.5*(l+np.roll(l,1))+1e-9);r=np.where(k>1.,1/np.maximum(k,1.),9.);r=np.minimum(np.minimum(np.roll(r,1),np.roll(r,-1)),r);q=1/r;return 1/np.maximum((np.roll(q,1)+np.roll(q,-1)+2*q)/4,1e-3)
def _dist(c,loops):
    r=np.full(len(c),1e9)
    for l in loops:
        a=l;b=np.roll(l,-1,0);d=b-a;dd=(d*d).sum(1)+1e-20
        for i in range(0,len(c),3000):
            e=c[i:i+3000,None]-a;t=np.clip((e*d).sum(2)/dd,0,1);r[i:i+3000]=np.minimum(r[i:i+3000],np.sqrt(((e-t[...,None]*d)**2).sum(2).min(1)))
    return r
def _near(c,loops,s):
    k=inside(c,loops[0])
    for l in loops[1:]:k&=~inside(c,l)
    r=~k
    if r.any():k[r]=_dist(c[r],loops)<s*.72
    return k
# ---------- things pulled along a line ----------
def path(pts,r=0.,step=.02,deg=6.,close=False):
    """a chain of points in space, corners bent with radius r (or one radius for each point as 4th number)"""
    P=[np.array(p[:3],float) for p in pts];R=[p[3] if len(p)>3 else r for p in pts];n=len(P);out=[]
    for i in range(n):
        p=P[i]
        if (not close and i in(0,n-1)) or R[i]<=0:out.append(p);continue
        a,b=P[i-1]-p,P[(i+1)%n]-p;la,lb=np.linalg.norm(a),np.linalg.norm(b);a/=la;b/=lb;th=math.acos(np.clip(a@b,-1,1));turn=math.pi-th
        if turn<.004:out.append(p);continue
        t=min(R[i]/math.tan(th/2),.499*la,.499*lb);q=t*math.tan(th/2);m=un(a+b);c=p+m*(q/math.sin(th/2));u=un(p+a*t-c);w=p+b*t-c;v=un(w-u*(w@u));k=max(2,int(math.ceil(math.degrees(turn)/deg)))
        out+=[c+q*(u*math.cos(turn*j/k)+v*math.sin(turn*j/k)) for j in range(k+1)]
    out=np.array(out);q=[];m=len(out)
    for i in range(m if close else m-1):
        a,b=out[i],out[(i+1)%m];l=np.linalg.norm(b-a)
        if l<1e-6:continue
        k=max(1,int(math.ceil(l/step)));q+=[a+(b-a)*j/k for j in range(k)]
    if not close:q.append(out[-1])
    return np.array(q)
def frames(P,up=None,close=False):
    """along the line: forward t, side a, up b, without twist (or with b as near to up as can be)"""
    P=np.asarray(P,float);t=un(np.roll(P,-1,0)-np.roll(P,1,0)) if close else un(np.gradient(P,axis=0));n=len(P)
    if up is not None:u=np.broadcast_to(np.asarray(up,float),P.shape);a=un(np.cross(u,t));return t,a,np.cross(t,a)
    a=np.zeros((n,3));u=A3(0,1,0) if abs(t[0][1])<.9 else A3(1,0,0);a[0]=un(np.cross(u,t[0]))
    for i in range(1,n):v=a[i-1]-t[i]*(a[i-1]@t[i]);a[i]=un(v)
    if close:
        v=a[-1]-t[0]*(a[-1]@t[0]);v=un(v);an=math.atan2(np.cross(v,a[0])@t[0],v@a[0]);k=np.arange(n)/n*an;b=np.cross(t,a);a=a*np.cos(k)[:,None]+b*np.sin(k)[:,None]
    return t,a,np.cross(t,a)
def flank(Q,close=True):
    """directions of a flat line's outside, long pieces count more (so flats stay flat and rounded corners round)"""
    d=np.roll(Q,-1,0)-Q
    if not close:d[-1]=d[-2]
    l=np.linalg.norm(d,axis=1,keepdims=True)+1e-15;n=np.stack([d[:,1],-d[:,0]],1)/l;w=l**1.0;p=np.roll(n,1,0);pw=np.roll(w,1,0)
    if not close:p[0]=n[0]
    return un(n*w+p*pw)
def pull(P,Q,up=None,close=False,qclose=True,cap=True,scale=None,twist=None,fr=None,NQ=None):
    """section Q (k x 2: side, up; counter clockwise = outside out) pulled along P"""
    P=np.asarray(P,float);t,a,b=fr if fr is not None else frames(P,up,close);Q=np.asarray(Q,float);n,k=len(P),Q.shape[-2];QQ=np.broadcast_to(Q,(n,k,2)) if Q.ndim==2 else Q
    if scale is not None:s=np.asarray(scale,float);QQ=QQ*(s[:,None,None] if s.ndim==1 else s[:,None,:])
    if twist is not None:c,s=np.cos(twist)[:,None],np.sin(twist)[:,None];QQ=np.stack([QQ[...,0]*c-QQ[...,1]*s,QQ[...,0]*s+QQ[...,1]*c],-1)
    V=P[:,None]+a[:,None]*QQ[...,:1]+b[:,None]*QQ[...,1:];nq=NQ if NQ is not None else np.stack([flank(q,qclose) for q in QQ]) if Q.ndim==3 or scale is not None or twist is not None else np.broadcast_to(flank(Q,qclose),(n,k,2))
    N=a[:,None]*nq[...,:1]+b[:,None]*nq[...,1:]
    if scale is not None:   # lean with a changing size
        e=np.gradient(V,axis=0);N=un(N-t[:,None]*((e*N).sum(-1,keepdims=True)/np.maximum((e*t[:,None]).sum(-1,keepdims=True),1e-9)))
    i,j=np.meshgrid(np.arange(n if close else n-1),np.arange(k if qclose else k-1),indexing='ij');i2,j2=(i+1)%n,(j+1)%k;q=lambda x,y:(x*k+y).ravel();F=np.concatenate([np.stack([q(i,j),q(i,j2),q(i2,j2)],1),np.stack([q(i,j),q(i2,j2),q(i2,j)],1)])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q if Q.ndim==2 else Q[0],axis=0),axis=1))];UV=np.stack(np.broadcast_arrays(s[:,None],c[None]),-1).reshape(-1,2);M=[Mesh(V.reshape(-1,3),F,N.reshape(-1,3),UV)]
    if cap and not close and qclose:
        for e,g in((0,-1),(n-1,1)):
            f=fill([QQ[e]]) if area(QQ[e])>0 else fill([QQ[e][::-1]]);M.append(Mesh(V[e],f if g>0 else f[:,::-1],np.repeat(t[e][None]*g,k,0)))
    return cat(M)
def tube(P,r,seg=24,close=False,cap=True,edge=0.,scale=None):
    """a round bar or pipe; edge: its ends are rounded by so much"""
    P=np.asarray(P,float)
    if edge and not close:
        t0,t1=un(P[1]-P[0]),un(P[-1]-P[-2]);n=5;a=np.linspace(0,np.pi/2,n+1);P2=np.concatenate([[P[0]+t0*edge*(1-math.cos(x)) for x in a[:-1]] ,[P[0]+t0*edge],[q for q in P[1:-1] if (q-P[0])@t0>edge*1.05 or True],[P[-1]-t1*edge],[P[-1]-t1*edge*(1-math.cos(x)) for x in a[::-1][1:]]]) ;sc=np.r_[[(r-edge+edge*math.sin(x))/r for x in a],np.ones(len(P2)-2*(n+1)),[(r-edge+edge*math.sin(x))/r for x in a[::-1]]]
        return pull(P2,circle(r,seg),cap=cap,scale=sc)
    return pull(P,circle(r,seg),close=close,cap=cap,scale=scale)
def lathe(prof,seg=64,a0=0,a1=2*np.pi,close=False):
    """turned part: profile (radius, height along z), drawn with the outside on its right hand going up. For sharp corners give the point twice"""
    Q=np.asarray(prof,float);full=abs(a1-a0-2*np.pi)<1e-9;n=seg if full else seg+1;a=a0+(a1-a0)*np.arange(n)/seg;d=np.diff(Q,axis=0);l=np.linalg.norm(d,axis=1);nn=np.stack([d[:,1],-d[:,0]],1)/(l[:,None]+1e-15);k=len(Q);N=np.zeros((k,2))
    for i in range(k):
        for s in(i-1,i):
            if 0<=s<k-1 and l[s]>1e-9:N[i]+=nn[s]*l[s]
        if i>0 and l[i-1]<=1e-9:N[i]=nn[i] if i<k-1 else N[i]
        if i<k-1 and l[i]<=1e-9:N[i]=nn[i-1] if i>0 else N[i]
    N=un(N);c,s=np.cos(a)[:,None],np.sin(a)[:,None];V=np.stack([Q[:,0]*c,Q[:,0]*s,np.broadcast_to(Q[:,1],(n,k))],-1);M=np.stack([N[:,0]*c,N[:,0]*s,np.broadcast_to(N[:,1],(n,k))],-1);i,j=np.meshgrid(np.arange(n if full else n-1),np.flatnonzero(l>1e-9),indexing='ij');i2=(i+1)%n;q=lambda x,y:(x*k+y).ravel();F=np.concatenate([np.stack([q(i,j),q(i2,j),q(i2,j+1)],1),np.stack([q(i,j),q(i2,j+1),q(i,j+1)],1)]);h=np.r_[0,np.cumsum(l)];m=Mesh(V.reshape(-1,3),F,M.reshape(-1,3),np.stack(np.broadcast_arrays(a[:,None]*Q[:,0].max(),h[None]),-1).reshape(-1,2));e=m.V[m.F];g=np.linalg.norm(np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]),axis=1)>1e-13;m.F=m.F[g];return m
def turned(pts,seg=64,r=.0008,deg=15,**k):
    """lathe with every corner of the profile rounded by r (or a third number for each point)"""
    pts=[tuple(p) for p in pts]
    for e in(0,-1):       # an end that comes to a blunt point in the middle becomes a flat dome, without the star that a cone shows in the light
        p,q=(pts[0],pts[1]) if e==0 else (pts[-1],pts[-2]);dh=p[1]-q[1]
        if abs(p[0])<1e-9 and q[0]>.004 and 1e-5<abs(dh)<.40*q[0]:L=[(q[0]*k,q[1]+dh*(1-k*k),0) for k in(.86,.70,.52,.32,.14)]+[p];pts=L[::-1]+pts[1:] if e==0 else pts[:-1]+L
    return lathe(rounded(pts,close=False,step=9,deg=deg,r=r),seg,**k)
# ---------- plates and boxes ----------
def plate(loops,T,r=.0008,seg=3,back=True,rb=None,step=None):
    """a flat plate in the x,y plane from z=0 (front, looks to +z) to z=-T; loops[0] outside, the others holes; all edges rounded by r"""
    if not isinstance(loops,list):loops=[loops]
    r=max(r,1.5e-4);rb=r if rb is None else rb;L=[];
    for i,l in enumerate(loops):
        l=np.asarray(l,float)
        if (area(l)>0)!=(i==0):l=l[::-1]
        L.append(l)
    a=np.linspace(0,np.pi/2,seg+1) if r>0 else [np.pi/2];prof=[(r*(1-math.sin(t)),r*(1-math.cos(t)),t) for t in a]
    if back:ab=np.linspace(np.pi/2,np.pi,seg+1);prof+=[(rb*(1-math.sin(t)),T-rb*(1+math.cos(t)),t) for t in ab]
    else:prof+=[(0,T,np.pi/2)]
    V=[];N=[];F=[];o=0;f0=[];f1=[]
    for l in L:
        m=len(l);t=un(np.roll(l,-1,0)-l);n=np.stack([-t[:,1],t[:,0]],1);nb=un(n+np.roll(n,1,0))
        ln=np.linalg.norm(np.roll(l,-1,0)-l,axis=1,keepdims=True);nw=un(n*ln+np.roll(n*ln,1,0))
        for d,h,ph in prof:q=inset(l,d) if d>0 else l;V.append(np.c_[q,np.full(m,-h)]);N.append(np.c_[-nw*math.sin(ph),np.full(m,math.cos(ph))])
        for k in range(len(prof)-1):i=np.arange(m);j=(i+1)%m;a0,a1,b0,b1=o+k*m+i,o+k*m+j,o+(k+1)*m+i,o+(k+1)*m+j;F+=[np.stack([a0,b1,a1],1),np.stack([a0,b0,b1],1)]
        f0.append((o,m));f1.append((o+(len(prof)-1)*m,m));o+=m*len(prof)
    V=np.concatenate(V);N=np.concatenate(N)
    for ends,g in((f0,1),(f1,-1)):
        if g<0 and not back:continue
        ix=np.concatenate([np.arange(a,a+m) for a,m in ends]);q=[V[a:a+m,:2] for a,m in ends];g0=None
        if step:   # points inside the face, for plates that will be bent
            lo,hi=q[0].min(0),q[0].max(0);g0=np.stack(np.meshgrid(np.arange(lo[0]+step/2,hi[0],step),np.arange(lo[1]+step/2,hi[1],step),indexing='ij'),-1).reshape(-1,2);k=inside(g0,q[0])&(_dist(g0,q)>step*.35)
            for h in q[1:]:k&=~inside(g0,h)
            g0=g0[k];ix=np.r_[ix,len(V)+np.arange(len(g0))];V=np.r_[V,np.c_[g0,np.full(len(g0),V[ends[0][0],2])]];N=np.r_[N,np.tile(A3(0,0,g),(len(g0),1))]
        t=fill(q,g0);F.append(ix[t] if g>0 else ix[t][:,::-1])
    return Mesh(V,np.concatenate(F),N,V[:,:2].copy())
def box(w,h,d,r=.004,seg=4):
    """a box with rounded edges and corners, its middle at the origin (w along x, h along y, d along z)"""
    c=np.array([w,h,d])/2;r=min(r,c.min()*.999);core=c-r;a=np.tan(np.linspace(-np.pi/4,np.pi/4,2*(max(1,(seg+1)//2))+1));k=len(a)//2;g=np.r_[a[:k+1],a[k:]];sg=np.r_[-np.ones(k+1),np.ones(k+1)];n=len(g);V=[];N=[];F=[];o=0
    for ax in range(3):
        for s in(1,-1):
            u,v=np.meshgrid(g,g,indexing='ij');su,sv=np.meshgrid(sg,sg,indexing='ij');e=np.zeros((n,n,3));S=np.zeros((n,n,3));e[...,ax]=s;e[...,(ax+1)%3]=u;e[...,(ax+2)%3]=v;S[...,ax]=s;S[...,(ax+1)%3]=su;S[...,(ax+2)%3]=sv;e=un(e);V.append((S*core+e*r).reshape(-1,3));N.append(e.reshape(-1,3));i,j=np.meshgrid(np.arange(n-1),np.arange(n-1),indexing='ij');q=lambda x,y:(o+x*n+y).ravel();f=np.concatenate([np.stack([q(i,j),q(i+1,j),q(i+1,j+1)],1),np.stack([q(i,j),q(i+1,j+1),q(i,j+1)],1)]);F.append(f if s>0 else f[:,::-1]);o+=n*n
    V=np.concatenate(V);F=np.concatenate(F);e=V[F];g=np.linalg.norm(np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]),axis=1)>1e-13;return Mesh(V,F[g],np.concatenate(N)).uv()
# ---------- small parts ----------
def basis(z,x=None):
    """a turning whose z looks along z (and x as near to x as can be)"""
    z=un(np.asarray(z,float));x=A3(1,0,0) if x is None else np.asarray(x,float)
    if abs(z@un(x))>.98:x=A3(0,1,0) if abs(z[1])<.9 else A3(0,0,1)
    x=un(x-z*(x@z));return np.stack([x,np.cross(z,x),z],1)
_hx={}
def bolt(d=.008,kind='hex',washer=True,spin=0.):
    """a bolt head standing on z=0 and looking to +z; d: thread size"""
    k=(d,kind,washer)
    if k not in _hx:
        s=d*1.65;h=d*.66;m=[]
        w=0
        if washer:w=d*.17;m.append(turned([(d*.4,0),(d*1.13,0),(d*1.13,w),(d*.4,w)],28,.0003,45))
        if kind=='hex':
            c=s/2/math.cos(math.pi/6);H=circle(c,6);n=12;Q=np.concatenate([H[i]+(H[(i+1)%6]-H[i])*np.linspace(0,1,n,endpoint=False)[:,None] for i in range(6)]);R=np.linalg.norm(Q,axis=1);u=Q/R[:,None];ch=lambda f:np.minimum(1,(s/2*f)/R)[:,None]
            rings=[(Q,0*R),(Q,h-np.maximum(0,(R-s/2*.97))*.58-.0002),(u*np.minimum(R,s/2*.965)[:,None],0*R+h),(u*s/2*.55,0*R+h),(u*s/2*.5,0*R+h-.0002)]
            V=[];
            for q,z in rings:V.append(np.c_[q,np.broadcast_to(z,len(q))+w])
            V=np.concatenate(V);F=[];e=len(Q)
            for a in range(len(rings)-1):i=np.arange(e);j=(i+1)%e;F+=[np.stack([a*e+i,a*e+j,(a+1)*e+j],1),np.stack([a*e+i,(a+1)*e+j,(a+1)*e+i],1)]
            f=fill([rings[-1][0]])+(len(rings)-1)*e;m.append(soft(Mesh(V,np.concatenate(F+[f])),28))
        elif kind=='button':
            m.append(turned([(0,h*.55),(d*.32,h*.55),(d*.32,h*.98,.0002),(d*.55,h*.9,d*.3),(d*.88,h*.45,d*.3),(d*.9,0)][::-1]+[],28,.0002,24).mv(0,0,w))
        elif kind=='cap':
            m.append(turned([(d*.75,0),(d*.75,d*.95,.0006),(d*.42,d*.95,.0003),(d*.42,d*.45),(0,d*.45)],28,.0002,40).mv(0,0,w))
        elif kind=='screw':     # cross head, countersunk look
            cr=rounded([(-.09*d*2,-.42*d),(.09*d*2,-.42*d),(.09*d*2,-.09*d*2),(.42*d,-.09*d*2),(.42*d,.09*d*2),(.09*d*2,.09*d*2),(.09*d*2,.42*d),(-.09*d*2,.42*d),(-.09*d*2,.09*d*2),(-.42*d,.09*d*2),(-.42*d,-.09*d*2),(-.09*d*2,-.09*d*2)],r=.0002,step=1)
            m.append(plate([circle(d*.85,32),cr],d*.3,.0004,2,back=False).mv(0,0,d*.3+w));m.append(plate(circle(d*.6,16),.0002,0,back=False).mv(0,0,.0004+w))
        elif kind=='nut':
            m.append(bolt(d,'hex',False).mv(0,0,w));m.append(turned([(d*.48,0),(d*.48,h+d*.35,.0006),(0,h+d*.35)],20,.0003).mv(0,0,w))
        _hx[k]=cat(m)
    c,s=math.cos(spin),math.sin(spin);return _hx[k].tf([[c,-s,0],[s,c,0],[0,0,1]]) if spin else _hx[k]
def put(m,p,z,x=None):return m.tf(basis(z,x),p)
RND=np.random.RandomState(1993)
def bolts(P,z,d=.008,kind='hex',washer=True,x=None):
    """many bolts, each turned a little differently"""
    P=np.asarray(P,float).reshape(-1,3);z=np.broadcast_to(np.asarray(z,float),P.shape);return cat([put(bolt(d,kind,washer,RND.uniform(0,2*np.pi)),p,q,x) for p,q in zip(P,z)])
def weld(P,w=.006,step=.0022,up=None,seg=12):
    """a weld bead along P, round in section: laid scale on scale, each a crescent, never quite even"""
    P=path(P,0,step=step/3);n=len(P);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];st=_beats(l[-1]+step*3,step);a=np.arange(seg)/seg*2*np.pi;t,x,y=frames(P,up);c=un(P-P.mean(0));o=np.arctan2((c*y).sum(1),(c*x).sum(1));ds=np.cos(a[None]-o[:,None]);q=l[:,None]+step*.95*(ds-1)*.5+step*1.2;i=np.clip(np.searchsorted(st,q)-1,0,len(st)-2);u=(q-st[i])/(st[i+1]-st[i]);k=RND.uniform(.93,1.07,len(st))[i];h=(.90+.10*np.sqrt(np.clip(1-u,0,1)))*k*(1+.05*np.interp(l,np.arange(0,l[-1]+.02,.011),RND.normal(0,1,int(l[-1]/.011)+3)[:len(np.arange(0,l[-1]+.02,.011))]))[:,None]
    e=np.minimum(1,.35+np.minimum(l,l[-1]-l)/(w*.7))[:,None];r=w/2*h*e;V=P[:,None]+x[:,None]*(np.cos(a)*r)[...,None]+y[:,None]*(np.sin(a)*r)[...,None];g=grid(V,closev=True);f=g.F;fn=np.cross(g.V[f[:,1]]-g.V[f[:,0]],g.V[f[:,2]]-g.V[f[:,0]]);ax=np.repeat(P,seg,0);return g if (fn*(g.V[f[:,0]]-ax[f[:,0]])).sum()>0 else g.flip()
def _beats(L,step):
    """where one scale ends and the next begins"""
    s=np.cumsum(RND.uniform(.78,1.24,int(L/step*1.3)+6)*step);return np.r_[0,s]
def seam(P,e1,e2,w=.0055,step=.0026,close=False,seg=9,run=.085,w2=None):
    """a flat scaled bead laid in the corner where two sheets meet: P the corner line, e1 and e2 the ways out of the corner along either sheet. Uneven in width and beat, with stops and starts every run or so"""
    P=np.asarray(P,float);E1,E2=[np.broadcast_to(np.asarray(e,float),P.shape) for e in(e1,e2)]
    if close:P,E1,E2=[np.r_[a,a[:1]] for a in(P,E1,E2)]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=int(d[-1]/(step/4));l=np.linspace(0,d[-1],n);I=lambda A:np.stack([np.interp(l,d,A[:,k]) for k in range(3)],1);P,E1,E2=I(P),un(I(E1)),un(I(E2));m=E1+E2;m=un(m)
    st=_beats(d[-1]+step*4,step);kn=np.arange(0,d[-1]+.03,.013);wob=lambda s_:np.interp(l,kn,RND.normal(0,s_,len(kn)));stops=np.r_[0,np.cumsum(RND.uniform(.7,1.35,int(d[-1]/run*1.6)+2)*run)];j=np.clip(np.searchsorted(stops,l)-1,0,len(stops)-2);a=l-stops[j];b=stops[j+1]-l
    if not close:b=np.minimum(b,d[-1]-l)
    W=w*(1+wob(.07));W=W*(1+.07*np.exp(-(a/.0050)**2))*(1-.13*np.exp(-(b/.0040)**2));H=w*(.17+wob(.02))*(1+.45*np.exp(-(a/.0055)**2))-w*.10*np.exp(-((b-.0025)/.0028)**2);w2=w2 or w
    v=np.linspace(0,1,seg);arc=4*v*(1-v);q=l[:,None]-step*1.15*arc[None]+step*1.3;i=np.clip(np.searchsorted(st,q)-1,0,len(st)-2);u=(q-st[i])/(st[i+1]-st[i]);rp=(np.clip(1-u,0,1)**.6-.5)*step*.13*RND.uniform(.6,1.3,len(st))[i]*np.minimum(1,arc*2.2)[None]
    s1=wob(.05);V=P[:,None]+E1[:,None]*(W[:,None]*(1+s1[:,None])*(1-v)[None])[...,None]+E2[:,None]*(W[:,None]*w2/w*(1-s1[:,None])*v[None])[...,None]+m[:,None]*(H[:,None]*arc[None]+rp)[...,None];g=grid(V);return g if (g.N*np.repeat(m,seg,0)).sum()>0 else g.flip()
def rope_twist(P,r,strands=3,seg=10,pitch=6.,close=False):
    """laid rope: strands round each other"""
    t,a,b=frames(P,None,close);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];M=[]
    for k in range(strands):f=2*np.pi*(L/(r*2*pitch)+k/strands);q=P+a*(np.cos(f)*r*.5)[:,None]+b*(np.sin(f)*r*.5)[:,None];M.append(tube(q,r*.54,seg,close))
    return cat(M)
# ---------- letters ----------
_tx={}
def letters(s,size=.05,depth=.002,bevel=.0004,space=1.0,width=1.0):
    """words out of Blender's own letters, standing on z=0 and looking to +z, middle at the origin"""
    import bpy
    k=(s,size,depth,bevel,space,width)
    if k not in _tx:
        c=bpy.data.curves.new('t','FONT');c.body=s;c.size=1;c.extrude=0;c.bevel_depth=0;c.space_character=space;c.resolution_u=14 if size>=.025 else 6;o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=o.evaluated_get(dg).to_mesh();V=np.array([v.co[:2] for v in me.vertices]);ed={}
        for f in me.polygons:
            v=list(f.vertices)
            for a,b in zip(v,v[1:]+v[:1]):ed[(a,b)]=ed.get((a,b),0)+1
        E={a:b for a,b in ed if (b,a) not in ed};L=[]
        while E:
            a,b=E.popitem();l=[a]
            while b!=a and b in E:l.append(b);b=E.pop(b)
            L.append(V[l])
        bpy.data.objects.remove(o);h=V[:,1].max()-V[:,1].min() if s.upper()!=s else V[:,1].max()-V[:,1].min();L=[(l-[(V[:,0].max()+V[:,0].min())/2,(V[:,1].max()+V[:,1].min())/2])*[size/h*width,size/h] for l in L];outs=[l for l in L if area(l)>0];ho=[l for l in L if area(l)<=0];M=[]
        for o_ in outs:
            hs=[g for g in ho if inside(g[:1],o_)[0]];M.append(plate([_soft(_thin(o_),size,bevel*1.2) for o_ in[o_]+hs],depth,bevel,2,back=False).mv(0,0,depth))
        _tx[k]=cat(M)
    return _tx[k]
def _soft(l,size,least=0.):
    """the sharp corners of large letters get a small radius, as a cutter or a mould leaves them"""
    if size<.025:return l
    a=l-np.roll(l,1,0);b=np.roll(l,-1,0)-l;la,lb=np.linalg.norm(a,axis=1),np.linalg.norm(b,axis=1);c=(a*b).sum(1)/(la*lb);k=np.where(c<.9,np.minimum(max(size*.018,least),.35*np.minimum(la,lb)),0.);return rounded([(p[0],p[1],q) for p,q in zip(l,k)],step=1.,deg=24)
def _thin(l,e=2e-5):
    d=np.linalg.norm(np.roll(l,-1,0)-l,axis=1);return l[d>e]
def noise(p,s=1.,seed=0,oct=3):
    """soft wandering numbers -1..1 for points n x 3"""
    p=np.asarray(p,float)/s;r=np.zeros(len(p));a=1.
    for o in range(oct):
        i=np.floor(p).astype(np.int64);f=p-i;f=f*f*(3-2*f)
        def h(a):
            q=(a[:,0]*374761393+a[:,1]*668265263+a[:,2]*2147483647+(seed+o)*1274126177)&0xffffffff;q=((q^(q>>13))*1274126177)&0xffffffff;return ((q^(q>>16))&0xffff)/32767.5-1
        v=0
        for c in range(8):d=np.array([c&1,c>>1&1,c>>2&1]);w=np.prod(np.where(d,f,1-f),1);v=v+w*h(i+d)
        r+=a*v;a*=.5;p=p*2.03+7.1
    return r/1.75
# ---------- keeping parts ----------
class Kit:
    """all pieces of one file: add(part, name, material, Mesh); both=True: the same mirrored to the left side"""
    def __init__(s,name):s.name,s.L=name,[]
    def add(s,part,name,m,g,both=False):
        if isinstance(g,(list,tuple)):g=cat(g)
        assert np.isfinite(g.V).all() and np.isfinite(g.N).all(),name
        if g.deep is not None and g.deep.any():      # what lies deep in the gap is a piece of its own
            for k,nm,mt in((g.deep,name+'_in','gap dark'),(~g.deep,name,m)):
                u,i=np.unique(g.F[k],return_inverse=True);s.add(part,nm,mt,Mesh(g.V[u],i.reshape(-1,3),g.N[u],g.UV[u]),both)
            return g
        s.L.append((part,name,m,g))
        if both:s.L.append((part,name+'_l',m,g.mir()))
        return g
    def save(s):
        d={};tot={}
        for i,(p,n,m,g) in enumerate(s.L):d[f'{i:04d}|{p}|{n}|{m}|V']=g.V.astype(np.float32);d[f'{i:04d}|{p}|{n}|{m}|F']=g.F.astype(np.int32);d[f'{i:04d}|{p}|{n}|{m}|N']=g.N.astype(np.float32);d[f'{i:04d}|{p}|{n}|{m}|U']=g.UV.astype(np.float32);tot[p]=tot.get(p,0)+len(g.F)
        np.savez(f'{OUT}/k_{s.name}.npz',**d);print(s.name,{k:f'{v/1e3:.0f}k' for k,v in tot.items()})
def kit(name):
    z=np.load(f'{OUT}/k_{name}.npz');L={}
    for k in z.files:a=k.split('|');L.setdefault(tuple(a[:4]),{})[a[4]]=z[k]
    return [(k[1],k[2],k[3],Mesh(v['V'],v['F'],v['N'],v['U'])) for k,v in L.items()]
def disc(r,f,n=64,m=16,flip=False,rin=0.):
    """a round sheet: height f(x,y) over the plane, directions worked out from it"""
    a=np.arange(n)/n*2*np.pi;R=np.linspace(rin,r,m+1);rr,aa=np.meshgrid(R,a,indexing='ij');x,y=rr*np.cos(aa),rr*np.sin(aa);h=1e-5;V=np.stack([x,y,f(x,y)],-1);N=un(np.stack([-(f(x+h,y)-f(x-h,y))/2/h,-(f(x,y+h)-f(x,y-h))/2/h,np.ones_like(x)],-1));i,j=np.meshgrid(np.arange(m),np.arange(n),indexing='ij');q=lambda i,j:(i*n+j%n).ravel();F=np.concatenate([np.stack([q(i,j),q(i+1,j),q(i+1,j+1)],1),np.stack([q(i,j),q(i+1,j+1),q(i,j+1)],1)]);V=V.reshape(-1,3);e=V[F];F=F[np.linalg.norm(np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]),axis=1)>1e-13];M=Mesh(V,F,N.reshape(-1,3),V[:,:2].copy());return M.flip() if flip else M
def sheet(q,f,step,flip=False,holes=()):
    """a flat outline filled with a fine square net, height f(x,y); for lenses with a pattern"""
    q=q if area(q)>0 else q[::-1];q=rounded([(a[0],a[1],0) for a in q],step=step*1.5);lo,hi=q.min(0),q.max(0);g=np.stack(np.meshgrid(np.arange(lo[0]+step/2,hi[0],step),np.arange(lo[1]+step/2,hi[1],step),indexing='ij'),-1).reshape(-1,2);L=[q]+[h if area(h)<0 else h[::-1] for h in holes];k=inside(g,q)&(_dist(g,L)>step*.5)
    for h in holes:k&=~inside(g,h)
    P=np.concatenate(L+[g[k]]);F=fill(L,g[k]);x,y=P.T;h=1e-5;V=np.stack([x,y,f(x,y)],-1);M=Mesh(V,F,un(np.stack([-(f(x+h,y)-f(x-h,y))/2/h,-(f(x,y+h)-f(x,y-h))/2/h,np.ones_like(x)],-1)),V[:,:2].copy());return M.flip() if flip else M
def lipped(q,f,step,r=.0020,h=.0080,n=4):
    """a moulded trim piece: an outline filled at height f(x,y), its edge rolled over (radius r) and turned back by h"""
    q=ccw_(q);e=inset(q,r);m=sheet(e,f,step);b=rounded([(a[0],a[1],0) for a in e],step=step*1.5);k=len(b);b=m.V[:k];p=b[:,:2];t=un(np.roll(p,-1,0)-np.roll(p,1,0));o=np.stack([t[:,1],-t[:,0]],1);V=[];N=[]
    for a in np.linspace(0,np.pi/2,n+1):V.append(np.c_[p+o*r*math.sin(a),b[:,2]-r*(1-math.cos(a))]);N.append(np.c_[o*math.sin(a),np.full(k,math.cos(a))])
    V.append(V[-1]-[0,0,h]);N.append(N[-1]);w=grid(np.array(V),closev=True);w.N=np.concatenate(N);x=w.F;fn=np.cross(w.V[x[:,1]]-w.V[x[:,0]],w.V[x[:,2]]-w.V[x[:,0]]);w=w if (fn*w.N[x[:,0]]).sum()>0 else Mesh(w.V,x[:,::-1],w.N);return cat([m,w])
def ccw_(q):return q if area(q)>0 else q[::-1]
def hexnet(q,pitch,wire,depth,lay):
    """a honeycomb inside a flat outline; lay(n x 2, depth)->points in space. Every cell is a six-cornered hole with walls"""
    q=q if area(q)>0 else q[::-1];lo,hi=q.min(0)-pitch,q.max(0)+pitch;dx=pitch;dy=pitch*math.sqrt(3)/2;C=[]
    for j in range(int((hi[1]-lo[1])/dy)+1):
        for i in range(int((hi[0]-lo[0])/dx)+1):C.append((lo[0]+i*dx+(j%2)*dx/2,lo[1]+j*dy))
    C=np.array(C);C=C[inside(C,q)|(_dist(C,[q])<pitch*.6)];a=np.arange(6)*np.pi/3+np.pi/6;R=pitch/math.sqrt(3);u=np.stack([np.cos(a),np.sin(a)],1);ri=R-wire/2/math.cos(np.pi/6);rb=ri+wire*.18;rings=[(R,0),(rb,0),(ri,wire*.2),(ri,depth)];n=len(C);V=[];F=[]
    for k,(r,d) in enumerate(rings):V.append(lay((C[:,None]+u*r).reshape(-1,2),d))
    V=np.stack(V,1).reshape(-1,3);ix=lambda c,s,k:(c*6+s%6)*4+k;c,s=np.meshgrid(np.arange(n),np.arange(6),indexing='ij');c,s=c.ravel(),s.ravel()
    for k in range(3):F+=[np.stack([ix(c,s,k),ix(c,s+1,k),ix(c,s+1,k+1)],1),np.stack([ix(c,s,k),ix(c,s+1,k+1),ix(c,s,k+1)],1)]
    F=np.concatenate(F);f=F[:len(c)];t=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]);b=(lay(C,depth)-lay(C,0)).mean(0);return soft(Mesh(V,F if (t@b).sum()<0 else F[:,::-1]),40)      # the rims look out, away from the depth

def clip(m,n,d):
    """keeps the part of a Mesh where p.n >= d (cut clean along the plane, open there)"""
    return cutaway(m,m.V@np.asarray(n,float)-d)
def cutaway(m,h):
    """keeps the part of a Mesh where h (one number for each corner) is not below 0"""
    if (h[m.F]>=0).all():return m
    k=h[m.F]>=0;c=k.sum(1);F=[m.F[c==3]];V=[m.V];N=[m.N];U=[m.UV];o=len(m.V)
    for want in(1,2):
        f=m.F[c==want];kk=k[c==want]
        if not len(f):continue
        i=(kk if want==1 else ~kk).argmax(1);r=np.arange(len(f));a,b,e=f[r,i],f[r,(i+1)%3],f[r,(i+2)%3];t1=h[a]/(h[a]-h[b]);t2=h[a]/(h[a]-h[e]);L=lambda X,q,t:X[a]+(X[q]-X[a])*t[:,None]
        V+=[L(m.V,b,t1),L(m.V,e,t2)];N+=[un(L(m.N,b,t1)),un(L(m.N,e,t2))];U+=[L(m.UV,b,t1),L(m.UV,e,t2)];p=o+r;q=o+len(f)+r;o+=2*len(f)
        F+=[np.stack([a,p,q],1)] if want==1 else [np.stack([p,b,e],1),np.stack([p,e,q],1)]
    V=np.concatenate(V);F=np.concatenate(F);e=V[F];F=F[np.linalg.norm(np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]),axis=1)>1e-13];w,inv=np.unique(F,return_inverse=True);return Mesh(V[w],inv.reshape(-1,3),np.concatenate(N)[w],np.concatenate(U)[w])
def grid(V,closeu=False,closev=False,flip=False):
    """a net of points (n x k x 3) as a smooth sheet"""
    n,k=V.shape[:2];g=lambda c,ax:(np.roll(V,-1,ax)-np.roll(V,1,ax)) if c else np.gradient(V,axis=ax);N=un(np.cross(g(closeu,0),g(closev,1)));i,j=np.meshgrid(np.arange(n if closeu else n-1),np.arange(k if closev else k-1),indexing='ij');q=lambda i,j:((i%n)*k+j%k).ravel();F=np.concatenate([np.stack([q(i,j),q(i+1,j),q(i+1,j+1)],1),np.stack([q(i,j),q(i+1,j+1),q(i,j+1)],1)]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[:,0],axis=0),axis=1))];c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[0],axis=0),axis=1))];m=Mesh(V.reshape(-1,3),F,N.reshape(-1,3),np.stack(np.broadcast_arrays(s[:,None],c[None]),-1).reshape(-1,2));return m.flip() if flip else m

def ribbon(P,w,T,across,r=.001,close=False):
    """a flat bar or band along P, its width lying along `across`"""
    P=np.asarray(P,float);t=un(np.roll(P,-1,0)-np.roll(P,1,0)) if close else un(np.gradient(P,axis=0));a=np.broadcast_to(np.asarray(across,float),P.shape);a=un(a-t*(a*t).sum(1,keepdims=True));return pull(P,rrect(w,T,min(r,T*.49),deg=30),fr=(t,a,np.cross(t,a)),close=close)
def gbox(w,h,d,r=.02,step=.008,k=4):
    """a rounded box with a fine net all over, to be bent and quilted afterwards"""
    c=np.array([w,h,d])/2;r=min(r,c.min()*.999);core=c-r;V=[];N=[];F=[];o=0;e0=np.tan(np.linspace(-np.pi/4,0,k+1));L=[]
    for a in range(3):m=max(2,int(math.ceil(2*core[a]/step))+1);p=np.linspace(-core[a],core[a],m);L.append((np.r_[np.full(k,-core[a]),p,np.full(k,core[a])],np.r_[e0[:-1],np.zeros(m),-e0[:-1][::-1]]))
    for ax in range(3):
        b1,b2=(ax+1)%3,(ax+2)%3
        for s in(1,-1):
            P1,P2=np.meshgrid(L[b1][0],L[b2][0],indexing='ij');D1,D2=np.meshgrid(L[b1][1],L[b2][1],indexing='ij');S=np.zeros(P1.shape+(3,));e=np.zeros_like(S);S[...,ax]=s*core[ax];S[...,b1]=P1;S[...,b2]=P2;e[...,ax]=s;e[...,b1]=D1;e[...,b2]=D2;e=un(e);n,m=P1.shape;V.append((S+e*r).reshape(-1,3));N.append(e.reshape(-1,3));i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij');q=lambda x,y:(o+x*m+y).ravel();f=np.concatenate([np.stack([q(i,j),q(i+1,j),q(i+1,j+1)],1),np.stack([q(i,j),q(i+1,j+1),q(i,j+1)],1)]);F.append(f if s>0 else f[:,::-1]);o+=n*m
    V=np.concatenate(V);F=np.concatenate(F);e=V[F];g=np.linalg.norm(np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]),axis=1)>1e-13;return Mesh(V,F[g],np.concatenate(N)).uv()
def bumps(m,f):
    """every corner pushed along its own direction by f(V,N); directions worked out anew from the net"""
    V=m.V+m.N*f(m.V,m.N)[:,None];key=np.round(m.V*1e6).astype(np.int64);_,i,w=np.unique(key,axis=0,return_index=True,return_inverse=True);w=w.ravel();F=w[m.F];n=facing(V[i],F);return Mesh(V,m.F,n[w],m.UV)
def fewer(m,f,keep):
    """leaves out triangles where a shape is flat and keeps them where it bends; the corners go back onto f=0"""
    import bpy
    d=bpy.data.meshes.new('w');d.from_pydata(m.V.tolist(),[],m.F.tolist());o=bpy.data.objects.new('w',d);bpy.context.scene.collection.objects.link(o);q=o.modifiers.new('d','DECIMATE');q.ratio=keep;q.use_collapse_triangulate=True;dg=bpy.context.evaluated_depsgraph_get();dg.update();e=o.evaluated_get(dg).to_mesh();V=np.empty(len(e.vertices)*3,np.float32);e.vertices.foreach_get('co',V);e.calc_loop_triangles();F=np.empty(len(e.loop_triangles)*3,np.int32);e.loop_triangles.foreach_get('vertices',F);bpy.data.objects.remove(o);bpy.data.meshes.remove(d)
    V=V.reshape(-1,3).astype(float);F=F.reshape(-1,3);gr=lambda V:np.stack([(f(V+e)-f(V-e))/2e-4 for e in np.eye(3)*1e-4],1)
    for _ in range(2):g=gr(V);st=g*(f(V)/np.maximum((g*g).sum(1),1e-3))[:,None];l=np.linalg.norm(st,axis=1,keepdims=True);V=V-st*np.minimum(1,.0006/np.maximum(l,1e-9))
    return Mesh(V,F,un(gr(V)))
def mend(m,lim=.65,most=14):
    """closes pinholes in a net and irons out single corners that point somewhere else than all their neighbours"""
    V,F,N=m.V.astype(float).copy(),m.F.copy(),m.N.astype(float).copy()
    H=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);key=lambda a:a[:,0].astype(np.int64)*len(V)+a[:,1];rim=H[~np.isin(key(H),key(H[:,::-1]))];go={}
    for i,j in rim[:,::-1].tolist():go.setdefault(i,[]).append(j)          # the missing side runs the other way round
    new=[]
    while go:
        i=next(iter(go));L=[i]
        while L[-1] in go:
            j=go[L[-1]].pop()
            if not go[L[-1]]:del go[L[-1]]
            if j==L[0]:break
            if j in L:L=L[:L.index(j)+1]
            else:L.append(j)
        else:continue
        if 3<=len(L)<=most:new.append(L)
    if new:
        c=len(V);V=np.r_[V,[V[L].mean(0) for L in new]];N=np.r_[N,un(np.array([N[L].sum(0) for L in new]))];F=np.r_[F,[(L[k],L[(k+1)%len(L)],c+q) for q,L in enumerate(new) for k in range(len(L))]]
    n=len(V);E=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0);w=np.maximum(np.bincount(E.ravel(),minlength=n),1)[:,None];nb=lambda X:np.stack([np.bincount(E[:,0],X[E[:,1],k],n)+np.bincount(E[:,1],X[E[:,0],k],n) for k in range(3)],1)
    s=(un(nb(N))*N).sum(1)<lim
    for _ in range(2):t=s.copy();t[E[s[E[:,1]],0]]=True;t[E[s[E[:,0]],1]]=True;s=t
    for _ in range(12):V[s]=(nb(V)/w)[s]
    f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);g=np.stack([sum(np.bincount(F[:,c],f[:,k],n) for c in range(3)) for k in range(3)],1);N[s]=un(g[s]+1e-15);return Mesh(V,F,N).uv()
def nets(f,lo,hi,h,keep=1.,look=3e-4):
    if keep<1:return fewer(nets(f,lo,hi,h,look=look),f,keep)
    # the skin f=0 of a shape given as a function (negative inside), as an even net of triangles; directions straight from f
    n=np.ceil((np.asarray(hi,float)-lo)/h).astype(int)+1;ax=[lo[i]+np.arange(n[i])*h for i in range(3)];G=np.empty(n,np.float32);Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij');yz=np.stack([Y.ravel(),Z.ravel()],1)
    # first a look at every fourth point, then all points near the skin; far from it only the side counts
    c4=[np.minimum(np.arange(0,m+3,4),m-1) for m in n];C=np.concatenate([f(np.stack(np.meshgrid([ax[0][i]],ax[1][c4[1]],ax[2][c4[2]],indexing='ij'),-1).reshape(-1,3)).reshape(1,len(c4[1]),len(c4[2])) for i in c4[0]]).astype(np.float32);nr=(np.abs(C)<h*4*1.9)|False
    for a in range(3):q=nr.copy();q[tuple(slice(1,None) if b==a else slice(None) for b in range(3))]|=nr[tuple(slice(None,-1) if b==a else slice(None) for b in range(3))];q[tuple(slice(None,-1) if b==a else slice(None) for b in range(3))]|=nr[tuple(slice(1,None) if b==a else slice(None) for b in range(3))];nr=q
    sg=C<0
    for a in range(3):A=tuple(slice(1,None) if b==a else slice(None) for b in range(3));B=tuple(slice(None,-1) if b==a else slice(None) for b in range(3));d=sg[A]!=sg[B];nr[A]|=d;nr[B]|=d
    ne=[np.clip((np.arange(m)+2)//4,0,len(c)-1) for m,c in zip(n,c4)]
    for i in range(n[0]):
        g=C[ne[0][i]][np.ix_(ne[1],ne[2])].ravel();k=nr[ne[0][i]][np.ix_(ne[1],ne[2])].ravel()
        if k.any():g[k]=f(np.c_[np.full(k.sum(),ax[0][i]),yz[k]])
        G[i]=g.reshape(n[1],n[2])
    s=G<0;c=np.zeros(tuple(n-1),np.int32)
    for d in np.ndindex(2,2,2):c+=s[d[0]:n[0]-1+d[0],d[1]:n[1]-1+d[1],d[2]:n[2]-1+d[2]]
    cell=np.argwhere((c>0)&(c<8));ix=-np.ones(tuple(n-1),np.int64);ix[tuple(cell.T)]=np.arange(len(cell));P=np.zeros((len(cell),3));w=np.zeros(len(cell))
    for a in range(3):
        for b in np.ndindex(2,2):
            o0=np.insert(np.array(b),a,0);o1=np.insert(np.array(b),a,1);g0=G[tuple((cell+o0).T)];g1=G[tuple((cell+o1).T)];k=(g0<0)!=(g1<0);t=np.where(k,g0/np.where(g0==g1,1,g0-g1),0);p=cell+o0+0.;p[:,a]+=t;P[k]+=p[k];w[k]+=1
    V=np.asarray(lo,float)+P/w[:,None]*h
    for _ in range(3):
        g=np.stack([(f(V+e)-f(V-e))/(2e-4) for e in np.eye(3)*1e-4],1);st=g*(f(V)/np.maximum((g*g).sum(1),1e-3))[:,None];l=np.linalg.norm(st,axis=1,keepdims=True);V=V-st*np.minimum(1,h*.35/np.maximum(l,1e-9))
    F=[]
    for a in range(3):
        b,c_=(a+1)%3,(a+2)%3;sl=[slice(None)]*3;s0=np.take(s,range(n[a]-1),a);s1=np.take(s,range(1,n[a]),a);e=np.argwhere(s0!=s1);k=(e[:,b]>0)&(e[:,c_]>0)&(e[:,b]<n[b]-1)&(e[:,c_]<n[c_]-1);e=e[k];q=[]
        for db,dc in((1,1),(0,1),(0,0),(1,0)):u=e.copy();u[:,b]-=db;u[:,c_]-=dc;q.append(ix[tuple(u.T)])
        q=np.stack(q,1);inside_=s0[tuple(e.T)];q=np.where(inside_[:,None],q,q[:,::-1]);F+=[q[:,[0,1,2]],q[:,[0,2,3]]]
    F=np.concatenate(F);F=F[(F>=0).all(1)];g=np.stack([(f(V+e)-f(V-e)) for e in np.eye(3)*look],1);e=V[F];A=np.linalg.norm(np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]),axis=1);return Mesh(V,F[A>1e-13],un(g)).uv()
