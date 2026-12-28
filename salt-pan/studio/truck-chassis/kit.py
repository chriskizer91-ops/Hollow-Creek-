"""THE WORKSHOP's own tools for the wheels and the chassis: turned parts, bent tubes, plates, castings, bolts, welds.
   Lengths in metres, GAME coordinates (x forward, y up, z right). Everything is a Piece: corner points, their directions (exact, from the
   shape itself, not guessed from the triangles), triangles, one material name, uv in metres.

   turn(profile)            a turned part about the z axis from a profile of corners (r, z, rounding)
   sweep(path, section)     a section drawn along a path;  tube(path, r);  bend(corners, radii) makes the path
   plate(outline, ...)      a sheet with holes and rounded edges
   cast(f, ...)             a casting: f(P) is the distance to its skin; joints are rounded by fu, fs, fi
   hexbolt, nut, stud ...   small standard parts, made once and set in many places"""
import os,sys,math,time,json,ctypes
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.dirname(HERE))
os.environ.setdefault('OUT',HERE+'/out')
from shop import *
import shop;HERE=os.path.dirname(os.path.abspath(__file__))
WORK=OUT+'/work';os.makedirs(WORK,exist_ok=True)
PI=math.pi;TAU=2*PI;MM=.001
f32=np.float32
def nrm(a):return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-20)
# ---------------------------------------------------------------- pieces
class Piece:
    def __init__(s,V,I,N=None,mat='steel',uv=None,name=''):
        s.V=np.asarray(V,np.float64).reshape(-1,3);s.I=np.asarray(I,np.int64).reshape(-1,3);s.mat=mat;s.name=name
        s.N=flatN(s.V,s.I) if N is None else np.asarray(N,np.float64).reshape(-1,3);s.uv=np.zeros((len(s.V),2),f32) if uv is None else np.asarray(uv,f32).reshape(-1,2)
    def copy(s,mat=None,name=None):return Piece(s.V.copy(),s.I.copy(),s.N.copy(),mat or s.mat,s.uv.copy(),s.name if name is None else name)
    def mul(s,A,t=(0,0,0)):
        """turned, scaled or mirrored by the matrix A, then moved by t"""
        A=np.asarray(A,np.float64);q=s.copy();q.V=s.V@A.T+np.asarray(t,np.float64);q.N=nrm(s.N@np.linalg.inv(A));
        if np.linalg.det(A)<0:q.I=q.I[:,::-1]
        return q
    def at(s,t):return s.mul(np.eye(3),t)
    def flip(s):q=s.copy();q.I=q.I[:,::-1];q.N=-q.N;return q
    @property
    def nt(s):return len(s.I)
def flatN(V,I):
    """directions of the corner points from the triangles around them, weighted by the angle there"""
    a,b,c=V[I[:,0]],V[I[:,1]],V[I[:,2]];n=nrm(np.cross(b-a,c-a));N=np.zeros_like(V)
    for k,(p,q,r) in enumerate(((a,b,c),(b,c,a),(c,a,b))):
        w=np.arccos(np.clip((nrm(q-p)*nrm(r-p)).sum(1),-1,1));np.add.at(N,I[:,k],n*w[:,None])
    return nrm(N)
def join(ps,name=None,mat=None):
    """several pieces as one loose piece (they keep one random number in the film)"""
    V,N,U,I,o=[],[],[],[],0
    for p in ps:V.append(p.V);N.append(p.N);U.append(p.uv);I.append(p.I+o);o+=len(p.V)
    return Piece(np.concatenate(V),np.concatenate(I),np.concatenate(N),mat or ps[0].mat,np.concatenate(U),name if name is not None else ps[0].name)
def tidy(parts,name):
    """one piece for each material and name, so that Blender gets few objects"""
    d={}
    for p in parts:d.setdefault((p.name,p.mat),[]).append(p)
    return [join(v,k[0]) for k,v in d.items()]
AGES=dict(zinc=(('zincNew',.24),('zincYellow',.52),('zincOld',.76),('boltBrown',.88),('blackSteel',9)),axleBlack=(('axleBlack',.40),('axleDull',.68),('axleGrey',9)),linkBlack=(('linkBlack',.55),('linkDull',9)),frameBlack=(('frameBlack',.52),('frameDull',.80),('frameGrey',9)))
def aged(p):
    """a piece taken apart into its loose bolts, nuts, washers, brackets, beads, each with its own age (a neighbourhood ages together, a washer not quite like its bolt)"""
    if not p.nt:return []
    k=np.round(p.V*1e5).astype(np.int64);h=k[:,0]*73856093^k[:,1]*19349663^k[:,2]*83492791;_,i,inv=np.unique(h,return_index=True,return_inverse=True);J=np.ascontiguousarray(inv.ravel()[p.I],np.int32);g=np.zeros(len(i),np.int32);import skin;skin.lib()[1].loose(len(i),skin.c_(J),ctypes.c_int64(len(J)),g.ctypes.data_as(ctypes.c_void_p))
    t=g[J[:,0]];out=[];u,q=np.unique(t,return_inverse=True);q=q.ravel();T=p.V[p.I];lo=np.full((len(u),3),1e9);hi=-lo;np.minimum.at(lo,q,T.min(1));np.maximum.at(hi,q,T.max(1));c=(lo+hi)/2;d=np.sort(hi-lo,1);r=lambda x,s:(hash3(*np.round(x).astype(np.int64).T,s)+1)/2;S=AGES[p.mat];n=(noise(c,.45,3)+1)/2
    if p.mat=='zinc':a=.35*n+.65*r(c*45,5)+np.where(d[:,0]<.0030,.22*(r(c*1e4,6)-.5),0);a=np.where(d[:,2]>.075,a*.62,a)              # long bars and big plates never go all brown
    else:a=.45*n+.55*r(c*300,8)
    b=np.searchsorted(np.array([e for _,e in S]),a)
    for j in np.unique(b):I=p.I[b[q]==j];v,z=np.unique(I.ravel(),return_inverse=True);out.append(Piece(p.V[v],z.reshape(-1,3),p.N[v],S[j][0],p.uv[v],p.name))
    return out
def save(name,parts):
    parts=[q for p in parts for q in (aged(p) if p.mat in AGES else [p])];d={}
    for i,p in enumerate(parts):d[f'{i}V']=p.V.astype(f32);d[f'{i}N']=p.N.astype(f32);d[f'{i}I']=p.I.astype(np.uint32);d[f'{i}U']=p.uv;d[f'{i}M']=np.array([p.mat,p.name])
    np.savez(f'{WORK}/{name}.npz',n=len(parts),**d);print(f'saved {name}: {len(parts)} pieces, {sum(p.nt for p in parts):,} triangles')
def load(name):
    z=np.load(f'{WORK}/{name}.npz');return [Piece(z[f'{i}V'],z[f'{i}I'],z[f'{i}N'],str(z[f'{i}M'][0]),z[f'{i}U'],str(z[f'{i}M'][1])) for i in range(int(z['n']))]
# ---------------------------------------------------------------- frames and turning
def Rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a):c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def aim(d,up=(0,1,0),spin=0.):
    """a matrix that lays the z axis along d (x stays as near to 'up' x d as it can), spun by 'spin' about itself"""
    d=nrm(np.asarray(d,float));u=np.asarray(up,float)
    if abs(d@nrm(u))>.98:u=np.array([1.,0,0])
    x=nrm(np.cross(u,d));y=np.cross(d,x);return np.stack([x,y,d],1)@Rz(spin)
def aimx(d,up=(0,1,0)):
    """a matrix that lays the x axis along d"""
    d=nrm(np.asarray(d,float));u=np.asarray(up,float)
    if abs(d@nrm(u))>.98:u=np.array([1.,0,0])
    z=nrm(np.cross(d,u));y=np.cross(z,d);return np.stack([d,y,z],1)
# ---------------------------------------------------------------- profiles
def fillet(pts,closed=False,seg=6,fine=None):
    """corners (a, b, rounding) to a line of points with exact directions (to the left of the way it runs is inside, so the direction points right).
    rounding 0 keeps a hard edge (two points in one place). returns points, directions"""
    P=[np.array(p[:2],float) for p in pts];R=[(p[2] if len(p)>2 else 0.) for p in pts];n=len(P);X=[];M=[]
    nor=lambda t:np.array([t[1],-t[0]])
    for i in range(n):
        if not closed and i in(0,n-1):
            t=nrm(P[1]-P[0] if i==0 else P[-1]-P[-2]);X.append(P[i]);M.append(nor(t));continue
        a,b,c=P[i-1],P[i],P[(i+1)%n];t0,t1=nrm(b-a),nrm(c-b);cr=t0[0]*t1[1]-t0[1]*t1[0];ang=math.atan2(cr,t0@t1)
        if abs(ang)<1e-4:X.append(b);M.append(nor(nrm(t0+t1)));continue
        r=R[i]
        if r<=1e-9:X+=[b,b];M+=[nor(t0),nor(t1)];continue
        cut=r*math.tan(abs(ang)/2);lim=.499*min(np.linalg.norm(b-a),np.linalg.norm(c-b));
        if i-1==0 and not closed:lim=max(lim,min(.98*np.linalg.norm(b-a),.499*np.linalg.norm(c-b)))
        if i+1==n-1 and not closed:lim=max(lim,min(.98*np.linalg.norm(c-b),.499*np.linalg.norm(b-a)))
        if cut>lim:r*=lim/cut;cut=lim
        s=max(2,int(math.ceil(abs(ang)/(PI/2)*seg)));sg=math.copysign(1,ang);o=b-t0*cut+sg*r*np.array([-t0[1],t0[0]])
        for k in range(s+1):
            f=ang*k/s;m=nor(t0);m=np.array([m[0]*math.cos(f)-m[1]*math.sin(f),m[0]*math.sin(f)+m[1]*math.cos(f)]);X.append(o+sg*r*m);M.append(m)
    X,M=np.array(X),np.array(M)
    if fine:                                   # no step longer than 'fine'
        Y,Q=[],[];m=len(X)
        for i in range(m if closed else m-1):
            j=(i+1)%m;l=np.linalg.norm(X[j]-X[i]);k=max(1,int(math.ceil(l/fine)));Y.append(X[i]);Q.append(M[i])
            for q in range(1,k):t=q/k;Y.append(X[i]*(1-t)+X[j]*t);Q.append(nrm(M[i]*(1-t)+M[j]*t))
        if not closed:Y.append(X[-1]);Q.append(M[-1])
        X,M=np.array(Y),np.array(Q)
    return X,M
def turn(prof,n=128,mat='steel',seg=6,fine=None,a0=0.,a1=TAU,closed=False,name='',wob=None):
    """profile corners (r, z, rounding) turned about z. Runs so that the outside lies to the right of the way: going up in z on the outside. wob(theta, r, z) moves points along their direction"""
    X,M=(prof if isinstance(prof,tuple) else fillet(prof,closed,seg,fine));full=abs(a1-a0-TAU)<1e-9;m=len(X)
    th=a0+(a1-a0)*np.arange(n+1)/n;c,s=np.cos(th)[:,None],np.sin(th)[:,None];r,z=X[None,:,0],X[None,:,1]
    V=np.stack([r*c,r*s,np.broadcast_to(z,(n+1,m))],-1).reshape(-1,3);N=np.stack([M[None,:,0]*c,M[None,:,0]*s,np.broadcast_to(M[None,:,1],(n+1,m))],-1).reshape(-1,3)
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];uv=np.stack([np.broadcast_to((th*max(X[:,0].mean(),1e-4))[:,None],(n+1,m)),np.broadcast_to(l[None],(n+1,m))],-1).reshape(-1,2)
    q=m if closed else m-1;i,j=np.meshgrid(np.arange(n),np.arange(q),indexing='ij');j2=(j+1)%m;a=(i*m+j).ravel();b=((i+1)*m+j).ravel();cc=((i+1)*m+j2).ravel();d=(i*m+j2).ravel()
    I=np.concatenate([np.stack([a,b,cc],1),np.stack([a,cc,d],1)]);
    if wob is not None:
        w=wob(np.repeat(th,m),np.tile(X[:,0],n+1),np.tile(X[:,1],n+1));V=V+N*w[:,None]
    A=np.linalg.norm(np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]),axis=1);I=I[A>1e-13]
    p=Piece(V,I,N,mat,uv,name)
    if wob is not None:p.N=seamN(p,n,m)
    return p
def seamN(p,n,m):
    """directions again after the points were moved, the first and last row counted as one"""
    N=flatN(p.V,p.I).reshape(n+1,m,3);e=nrm(N[0]+N[-1]);N[0]=e;N[-1]=e;return N.reshape(-1,3)
def disk(r,z,up=1,n=128,mat='steel',hole=0.):
    return turn([(r,z,0),(hole,z,0)] if up>0 else [(hole,z,0),(r,z,0)],n,mat)
# ---------------------------------------------------------------- paths
def bend(pts,rad=.04,step=.008,deg=3.):
    """corner points to a smooth path: straight pieces and bends of the given radius (one for all, or one for each corner), a ring at least every deg degrees"""
    P=[np.asarray(p,float) for p in pts];n=len(P);R=[rad]*n if np.isscalar(rad) else list(rad);O=[P[0]]
    for i in range(1,n-1):
        a,b,c=P[i-1],P[i],P[i+1];u,v=nrm(b-a),nrm(c-b);ca=np.clip(u@v,-1,1);ang=math.acos(ca)
        if ang<1e-3:O.append(b);continue
        r=R[i];cut=r*math.tan(ang/2);lim=.49*min(np.linalg.norm(b-a),np.linalg.norm(c-b));
        if cut>lim:r*=lim/cut;cut=lim
        k=max(2,int(math.ceil(math.degrees(ang)/deg)));ax=nrm(np.cross(u,v));nn=np.cross(ax,u);o=b-u*cut+nn*r
        for q in range(k+1):f=ang*q/k;O.append(o+r*(-nn*math.cos(f)+u*math.sin(f)))
    O.append(P[-1]);X=[O[0]]
    for a,b in zip(O[:-1],O[1:]):
        l=np.linalg.norm(b-a)
        if l<1e-7:continue
        k=max(1,int(math.ceil(l/step)));X+=[a+(b-a)*q/k for q in range(1,k+1)]
    return np.array(X)
def smooth(pts,step=.008):
    """a soft curve through the points (hoses, cables)"""
    P=np.asarray(pts,float);n=len(P);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.5)];T=np.zeros_like(P)
    for i in range(n):
        if i==0:T[i]=(P[1]-P[0])/(l[1]-l[0])
        elif i==n-1:T[i]=(P[-1]-P[-2])/(l[-1]-l[-2])
        else:d0,d1=l[i]-l[i-1],l[i+1]-l[i];T[i]=((P[i]-P[i-1])/d0*d1+(P[i+1]-P[i])/d1*d0)/(d0+d1)
    X=[P[0]]
    for i in range(n-1):
        h=l[i+1]-l[i];k=max(2,int(math.ceil(np.linalg.norm(P[i+1]-P[i])*1.15/step)))
        for q in range(1,k+1):t=q/k;X.append((2*t**3-3*t**2+1)*P[i]+(t**3-2*t**2+t)*h*T[i]+(-2*t**3+3*t**2)*P[i+1]+(t**3-t**2)*h*T[i+1])
    return np.array(X)
def frames(X,up=None,closed=False):
    """tangent and two cross directions along a path, without twist"""
    n=len(X);T=np.empty_like(X)
    if closed:T=nrm(np.roll(X,-1,0)-np.roll(X,1,0))
    else:T[1:-1]=nrm(nrm(X[2:]-X[1:-1])+nrm(X[1:-1]-X[:-2]));T[0]=nrm(X[1]-X[0]);T[-1]=nrm(X[-1]-X[-2])
    U=np.empty_like(X);u=np.asarray(up if up is not None else ((0,1,0) if abs(T[0][1])<.9 else (1,0,0)),float);u=nrm(u-T[0]*(u@T[0]));U[0]=u
    for i in range(1,n):
        if up is not None:u=np.asarray(up,float);u=nrm(u-T[i]*(u@T[i]))
        else:
            v=np.cross(T[i-1],T[i]);s=np.linalg.norm(v)
            if s>1e-9:v/=s;a=math.atan2(s,T[i-1]@T[i]);u=u*math.cos(a)+np.cross(v,u)*math.sin(a)+v*(v@u)*(1-math.cos(a))
            u=nrm(u-T[i]*(u@T[i]))
        U[i]=u
    return T,U,np.cross(T,U)
def circ(r,n=20):a=TAU*np.arange(n)/n;X=np.stack([np.cos(a),np.sin(a)],1);return X*r,X
def sweep(X,sec,mat='steel',up=None,caps=True,scale=None,closed=False,name='',twist=0.,ovl=None):
    """sec: (points, directions) in the two cross directions (u, w), closed and running left about; scale: one number or pair for each point of the path"""
    S,SN=sec;X=np.asarray(X,float);T,U,W=frames(X,up,closed);n,m=len(X),len(S);sc=np.ones((n,2)) if scale is None else np.broadcast_to(np.asarray(scale,float).reshape(n,-1),(n,2))
    if twist:a=np.linspace(0,twist,n)[:,None];U,W=U*np.cos(a)+W*np.sin(a),W*np.cos(a)-U*np.sin(a)
    if ovl is not None:X=X+ovl
    a=S[None,:,0]*sc[:,:1];b=S[None,:,1]*sc[:,1:];V=(X[:,None]+a[...,None]*U[:,None]+b[...,None]*W[:,None]).reshape(-1,3)
    na=SN[None,:,0]*sc[:,1:];nb=SN[None,:,1]*sc[:,:1];N=nrm(na[...,None]*U[:,None]+nb[...,None]*W[:,None])
    if scale is not None:
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];ds=np.gradient(sc,np.maximum(l,np.arange(n)*1e-9),axis=0) if n>2 else np.zeros_like(sc)
        N=nrm(N-(S[None,:,0]*ds[:,:1]*SN[None,:,0]+S[None,:,1]*ds[:,1:]*SN[None,:,1])[...,None]*T[:,None])
    N=N.reshape(-1,3);r=n if closed else n-1;i,j=np.meshgrid(np.arange(r),np.arange(m),indexing='ij');i2=(i+1)%n;j2=(j+1)%m
    A,B,C,D=(i*m+j).ravel(),(i*m+j2).ravel(),(i2*m+j2).ravel(),(i2*m+j).ravel();I=np.concatenate([np.stack([A,B,C],1),np.stack([A,C,D],1)])
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];p=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))];uv=np.stack([np.repeat(l,m),np.tile(p,n)],1)
    ps=[Piece(V,I,N,mat,uv,name)]
    if caps and not closed:
        for e,sg in((0,-1),(n-1,1)):
            v=V[e*m:e*m+m];c=v.mean(0);k=np.arange(m);q=np.stack([k,(k+1)%m,np.full(m,m)],1);q=q if sg>0 else q[:,::-1];ps.append(Piece(np.r_[v,c[None]],q,np.tile(T[e]*sg,(m+1,1)),mat,None,name))
    return join(ps,name)
def tube(X,r,n=20,mat='steel',caps=True,name='',scale=None,closed=False):return sweep(X,circ(r,n),mat,None,caps,scale,closed,name)
def rsec(w,h,r,seg=5):
    """a rounded box section, w along the first cross direction (up), h along the second"""
    a,b=w/2,h/2;X,N=fillet([(-a,-b,r),(a,-b,r),(a,b,r),(-a,b,r)],True,seg);return X,N
def rod(a,b,r,n=24,mat='steel',rnd=.0008,name='',fine=.05):
    """a round bar from a to b with rounded ends"""
    a,b=np.asarray(a,float),np.asarray(b,float);L=np.linalg.norm(b-a);return turn([(0,0),(r,0,rnd),(r,L,rnd),(0,L)],n,mat,3,fine,name=name).mul(aim(b-a),a)
def between(p,a,b,up=(0,1,0),spin=0.):
    """a part made along z from 0, set at a and pointing to b"""
    a,b=np.asarray(a,float),np.asarray(b,float);return p.mul(aim(b-a,up,spin),a)
# ---------------------------------------------------------------- plates
def _tri(loops,steiner=None):
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    V=np.concatenate(loops+([steiner] if steiner is not None and len(steiner) else []));E=[];o=0
    for l in loops:n=len(l);E+=[(o+i,o+(i+1)%n) for i in range(n)];o+=n
    out=delaunay_2d_cdt([Vector((float(a),float(b))) for a,b in V],E,[],0,1e-7)
    X=np.array([tuple(v) for v in out[0]]);F=np.array([f for f in out[2] if len(f)==3],np.int64);c=X[F].mean(1);keep=np.zeros(len(F),bool)
    for l in loops:keep^=inpoly(c,l)
    F=F[keep];a,b,cc=X[F[:,0]],X[F[:,1]],X[F[:,2]];s=(b[:,0]-a[:,0])*(cc[:,1]-a[:,1])-(b[:,1]-a[:,1])*(cc[:,0]-a[:,0]);F[s<0]=F[s<0][:,::-1];return X,F[np.abs(s)>1e-14]
def inpoly(p,l):
    x,y=p[:,0],p[:,1];r=np.zeros(len(p),bool);a=l;b=np.roll(l,-1,0)
    for (x0,y0),(x1,y1) in zip(a,b):
        if y0==y1:continue
        r^=((y0>y)!=(y1>y))&(x<(x1-x0)*(y-y0)/(y1-y0)+x0)
    return r
def ring2(cx,cy,r,n=40):a=TAU*np.arange(n)/n;return np.stack([cx+r*np.cos(a),cy+r*np.sin(a)],1)
def slot2(cx,cy,l,r,ang=0.,n=16):
    a=np.linspace(-PI/2,PI/2,n);X=np.r_[np.stack([l/2+r*np.cos(a),r*np.sin(a)],1),np.stack([-l/2-r*np.cos(a),-r*np.sin(a)],1)];c,s=math.cos(ang),math.sin(ang);return X@np.array([[c,s],[-s,c]])+[cx,cy]
def area2(l):x,y=l[:,0],l[:,1];return .5*np.sum(x*np.roll(y,-1)-np.roll(x,-1)*y)
def plate(outline,t=.006,holes=(),bev=.001,mat='steel',seg=3,name='',grid=.04,fine=.03,bulge=None,crisp=None,steiner=None):
    """a sheet in the x-y plane from z=0 to z=t. outline: corners (x, y, rounding) or a ready loop; holes: loops. edges rounded by bev; crisp: a rounding of its own for the edge at z=0"""
    if isinstance(outline,np.ndarray):L=outline;L=L if area2(L)>0 else L[::-1];d=nrm(np.roll(L,-1,0)-np.roll(L,1,0));M=np.stack([d[:,1],-d[:,0]],1)
    else:
        p=[tuple(o) for o in outline];A=area2(np.array([o[:2] for o in p]));p=p if A>0 else p[::-1];L,M=fillet([(a[0],a[1],a[2] if len(a)>2 else .001) for a in p],True,6,fine);k=np.r_[True,np.linalg.norm(np.diff(L,axis=0),axis=1)>1e-7];L,M=L[k],M[k]
        if np.linalg.norm(L[0]-L[-1])<1e-7:L,M=L[:-1],M[:-1]
    loops=[(L,M)]
    for h in holes:
        h=h if area2(h)<0 else h[::-1];d=nrm(np.roll(h,-1,0)-np.roll(h,1,0));loops.append((h,np.stack([d[:,1],-d[:,0]],1)))
    ps=[];a=np.linspace(0,PI/2,seg+1);prof=([(-bev*(1-math.sin(x)),bev*(1-math.cos(x)),math.sin(x),-math.cos(x)) for x in a] if crisp is None else [(-bev,0,0,-1)]+[(-crisp*(1-math.sin(x)),crisp*(1-math.cos(x)),math.sin(x),-math.cos(x)) for x in np.linspace(0,PI/2,seg)])+[(-bev*(1-math.cos(x)),t-bev*(1-math.sin(x)),math.cos(x),math.sin(x)) for x in a]
    tops=[]
    for l,m in loops:
        n=len(l);V=[];N=[]
        for o,z,no,nz in prof:V.append(np.c_[l+m*o,np.full(n,z)]);N.append(np.c_[m*no,np.full(n,nz)])
        k=len(prof);i,j=np.meshgrid(np.arange(k-1),np.arange(n),indexing='ij');j2=(j+1)%n;A,B,C,D=(i*n+j).ravel(),(i*n+j2).ravel(),((i+1)*n+j2).ravel(),((i+1)*n+j).ravel()
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))];ps.append(Piece(np.concatenate(V),np.r_[np.c_[A,B,C],np.c_[A,C,D]],np.concatenate(N),mat,np.stack([np.tile(s,k),np.repeat([q[1] for q in prof],n)],1),name));tops.append(l-m*bev)
    st=None
    if steiner is not None:
        g=steiner;k=np.zeros(len(g),bool)
        for l in tops:k^=inpoly(g,l)
        g=g[k];al=np.concatenate(tops);st=g[np.concatenate([np.min(np.linalg.norm(q[:,None]-al[None],axis=2),1) for q in np.array_split(g,len(g)//4000+1)])>fine*.45]
    elif grid:
        lo,hi=tops[0].min(0),tops[0].max(0);gx,gy=[np.arange(lo[i]+grid*.5,hi[i],grid) for i in(0,1)]
        if len(gx) and len(gy):
            g=np.stack(np.meshgrid(gx,gy),-1).reshape(-1,2);k=np.zeros(len(g),bool)
            for l in tops:k^=inpoly(g,l)
            g=g[k];al=np.concatenate(tops);
            if len(g):dm=np.min(np.linalg.norm(g[:,None]-al[None],axis=2),1) if len(g)*len(al)<4e7 else np.ones(len(g));g=g[dm>grid*.3]
            st=g
    X,F=_tri(tops,st)
    for z,s in((0,-1),(t,1)):ps.append(Piece(np.c_[X,np.full(len(X),z)],F if s>0 else F[:,::-1],np.tile([0,0,s],(len(X),1)),mat,X,name))
    return join(ps,name)
# ---------------------------------------------------------------- castings: distances
def L2(*a):s=a[0]*a[0];[s:=s+b*b for b in a[1:]];return np.sqrt(s)
def ball(P,c,r):return L2(P[:,0]-c[0],P[:,1]-c[1],P[:,2]-c[2])-r
def box(P,c,h,r=0.):
    q=np.abs(P-np.asarray(c,f32))-(np.asarray(h,f32)-r);return np.minimum(q.max(1),0)+L2(*np.maximum(q,0).T)-r
def obox(P,c,h,R,r=0.):return box((P-np.asarray(c,f32))@np.asarray(R,f32),(0,0,0),h,r)     # R: columns are the box's own axes
def cyl(P,a,b,r,rnd=0.,r2=None):
    """a round bar from a to b; r2: another radius at b (a cone, nearly exact when it is not steep)"""
    a,b=np.asarray(a,f32),np.asarray(b,f32);d=b-a;L=float(np.linalg.norm(d));d=d/L;q=P-a;t=q@d;w=np.sqrt(np.maximum((q*q).sum(1)-t*t,0));
    R=r if r2 is None else r+(r2-r)*np.clip(t/L,0,1);e=w-R+rnd;f=np.abs(t-L/2)-L/2+rnd;return np.minimum(np.maximum(e,f),0)+L2(np.maximum(e,0),np.maximum(f,0))-rnd
def caps(P,a,b,r,r2=None):
    a,b=np.asarray(a,f32),np.asarray(b,f32);d=b-a;t=np.clip(((P-a)@d)/float(d@d),0,1);q=P-a-t[:,None]*d;return np.sqrt((q*q).sum(1))-(r if r2 is None else r+(r2-r)*t)
def pipe(P,pts,rad,n=18,flat=(1,1,1)):
    """a round bar along a soft curve through pts, its radius going from one number to the next; flat squeezes it"""
    X=smooth(pts,1e9 if False else np.linalg.norm(np.diff(np.asarray(pts,float),axis=0),axis=1).sum()/n);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];Q=np.asarray(pts,float);k=[int(np.argmin(np.linalg.norm(X-q,axis=1))) for q in Q];R=np.interp(l,l[k],np.broadcast_to(rad,(len(Q),)));fl=np.asarray(flat,f32);P=P*fl;X=X*np.asarray(flat,float);d=None
    for a,b,r0,r1 in zip(X[:-1],X[1:],R[:-1],R[1:]):e=caps(P,a,b,r0,r1);d=e if d is None else np.minimum(d,e)
    return d/max(1.,float(max(flat))**.5)
def tor(P,c,ax,R,r):
    ax=nrm(np.asarray(ax,f32));q=P-np.asarray(c,f32);t=q@ax;w=np.sqrt(np.maximum((q*q).sum(1)-t*t,0));return L2(w-R,t)-r
def ell(P,c,h):
    q=(P-np.asarray(c,f32));k0=np.sqrt(((q/np.asarray(h,f32))**2).sum(1));k1=np.sqrt(((q/np.asarray(h,f32)**2)**2).sum(1));return np.where(k0<1e-4,-min(h),k0*(k0-1)/np.maximum(k1,1e-9))
def poly2(X,Y,pts):
    """distance to a closed outline in the plane, negative inside"""
    p=np.asarray(pts,f32);d=np.full(X.shape,1e9,f32);s=np.ones(X.shape,bool);n=len(p)
    for i in range(n):
        a,b=p[i],p[i-1];ex,ey=b[0]-a[0],b[1]-a[1];wx,wy=X-a[0],Y-a[1];t=np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-20),0,1);d=np.minimum(d,(wx-ex*t)**2+(wy-ey*t)**2)
        c1=Y>=a[1];c2=Y<b[1];c3=ex*wy>ey*wx;s^=(c1&c2&c3)|(~c1&~c2&~c3)
    d=np.sqrt(d);return np.where(s,d,-d)
def outline(pts,h=.0005,m=.03,seg=20,soft=0.):
    """the distance to a closed outline as a smooth table: corners (x, y, rounding) or ready points. returns f(X, Y), negative inside. Round corners come out truly round; soft: they swell and die away over this length instead of starting at once"""
    if isinstance(pts,np.ndarray):O=pts
    else:
        p=[tuple(q) for q in pts];p=p if area2(np.array([q[:2] for q in p]))>0 else p[::-1];O,_=fillet(p,True,seg);O=O[np.r_[True,np.linalg.norm(np.diff(O,axis=0),axis=1)>1e-7]]
    lo=O.min(0)-m;hi=O.max(0)+m;n=np.ceil((hi-lo)/h).astype(int)+4;X,Y=np.meshgrid(lo[0]+(np.arange(n[0])-1)*h,lo[1]+(np.arange(n[1])-1)*h,indexing='ij');T=np.concatenate([poly2(x.astype(f32),y.astype(f32),O) for x,y in zip(np.array_split(X.ravel(),max(1,X.size//200000)),np.array_split(Y.ravel(),max(1,X.size//200000)))]).reshape(n).astype(f32)
    if soft:w=np.hanning(int(soft/h)//2*2+3)[1:-1];w=(w/w.sum()).astype(f32);j=len(w)//2;T=np.apply_along_axis(lambda a:np.convolve(np.pad(a,j,mode='edge'),w,'valid'),0,T);T=np.apply_along_axis(lambda a:np.convolve(np.pad(a,j,mode='edge'),w,'valid'),1,T).astype(f32)
    def f(x,y):
        a=np.clip((x-lo[0])/h+1,1,n[0]-3.001);b=np.clip((y-lo[1])/h+1,1,n[1]-3.001);i=a.astype(np.int64);j=b.astype(np.int64);u=(a-i).astype(f32);v=(b-j).astype(f32)
        w=lambda t:((1-t)**3/6,(3*t**3-6*t*t+4)/6,(-3*t**3+3*t*t+3*t+1)/6,t**3/6);wu,wv=w(u),w(v);k=i*n[1]+j;F=T.ravel();r=0
        for p in range(4):
            q=0
            for z in range(4):q=q+wv[z]*F[k+(p-1)*n[1]+(z-1)]
            r=r+wu[p]*q
        return r
    f.O=O;return f
def slab(d2,z,z0,z1,r=0.):
    """an outline given height from z0 to z1, its edges rounded by r"""
    e=d2+r;f=np.abs(z-(z0+z1)/2)-(z1-z0)/2+r;return np.minimum(np.maximum(e,f),0)+L2(np.maximum(e,0),np.maximum(f,0))-r
def fuc(a,b,r):return np.maximum(r,np.minimum(a,b))-L2(np.maximum(r-a,0),np.maximum(r-b,0)) if r>0 else np.minimum(a,b)     # joined, the corner filled round
def fic(a,b,r):return -fuc(-a,-b,r)    # what both have, the edge rounded
def fsc(a,b,r):return fic(a,-b,r)                                                                                             # b taken out of a
def fus(a,b,r):h=np.maximum(1-np.abs(a-b)/(2.4*r),0);return np.minimum(a,b)-.4*r*h*h*h                                               # joined, the hollow swelling and dying away softly (no line where it starts)
def fss(a,b,r):return -fus(-a,b,r)                                                                                              # b taken out, softly
# bigger roundings swell and die away softly, small ones (below 2.8 mm) are parts of a circle
def fu(a,b,r):return fus(a,b,r) if r>=.0028 else fuc(a,b,r)
def fi(a,b,r):return -fu(-a,-b,r)
def fs(a,b,r):return -fu(-a,b,r)
def fuse(r,*a):
    d=a[0]
    for b in a[1:]:d=fu(d,b,r)
    return d
def grad(f,P,e=2e-4):
    G=np.empty_like(P)
    for k in range(3):q=P.copy();q[:,k]+=e;a=f(q);q[:,k]-=2*e;G[:,k]=(a-f(q))/(2*e)
    return G
def _chunk(f,P,n=300000):
    return f(P) if len(P)<=n else np.concatenate([f(P[i:i+n]) for i in range(0,len(P),n)])
def snap(f,V,h,it=3,e=2e-4):
    P=V.astype(f32)
    for _ in range(it):
        d=_chunk(f,P);g=np.concatenate([grad(f,P[i:i+200000],e) for i in range(0,len(P),200000)]);s=(d/np.maximum((g*g).sum(1),.25))[:,None]*g;l=np.linalg.norm(s,axis=1,keepdims=True);P=(P-s*np.minimum(1,h/np.maximum(l,1e-12))).astype(f32)
    return P.astype(np.float64)
def nets(f,lo,hi,h,B=6):
    """the skin f=0 as a fine net of triangles; only the cells near the skin are worked out"""
    lo,hi=np.asarray(lo,float),np.asarray(hi,float);nb=np.maximum(np.ceil((hi-lo)/(h*B)).astype(int),1);n=nb*B+1
    c=[lo[k]+(np.arange(nb[k])+.5)*B*h for k in range(3)];C=np.stack(np.meshgrid(*c,indexing='ij'),-1).reshape(-1,3).astype(f32);dc=_chunk(f,C).reshape(nb)
    near=np.abs(dc)<B*h*.87*1.6;D=np.repeat(np.repeat(np.repeat(np.where(dc<0,-1.,1.).astype(f32),B,0),B,1),B,2);D=np.pad(D,((0,1),)*3,mode='edge');del C
    bi=np.argwhere(near);o=np.stack(np.meshgrid(*[np.arange(B+1)]*3,indexing='ij'),-1).reshape(-1,3)
    for i in range(0,len(bi),700):
        q=(bi[i:i+700,None]*B+o[None]).reshape(-1,3);D[q[:,0],q[:,1],q[:,2]]=f((lo+q*h).astype(f32))
    s=(D<0);k=s[:-1].astype(np.uint8)+s[1:];k=k[:,:-1]+k[:,1:];k=k[:,:,:-1]+k[:,:,1:];act=np.argwhere((k>0)&(k<8));del k
    ids=np.full(tuple(n-1),-1,np.int32);ids[act[:,0],act[:,1],act[:,2]]=np.arange(len(act))
    acc=np.zeros((len(act),3));cnt=np.zeros(len(act));cor=[(a,b,c) for a in(0,1) for b in(0,1) for c in(0,1)]
    for a in cor:
        for ax in range(3):
            if a[ax]:continue
            b=list(a);b[ax]=1;da=D[act[:,0]+a[0],act[:,1]+a[1],act[:,2]+a[2]];db=D[act[:,0]+b[0],act[:,1]+b[1],act[:,2]+b[2]];m=(da<0)!=(db<0);t=da[m]/(da[m]-db[m]);p=np.tile(np.array(a,float),(m.sum(),1));p[:,ax]=t;acc[m]+=p;cnt[m]+=1
    V=lo+(act+acc/cnt[:,None])*h;F=[]
    for ax in range(3):
        u,v=[(1,2),(2,0),(0,1)][ax];sl=[slice(None)]*3;s2=[slice(None)]*3;sl[ax]=slice(0,-1);s2[ax]=slice(1,None);e=np.argwhere(s[tuple(sl)]!=s[tuple(s2)]);e=e[(e[:,u]>0)&(e[:,v]>0)&(e[:,u]<n[u]-1)&(e[:,v]<n[v]-1)];ins=s[e[:,0],e[:,1],e[:,2]]
        q=[]
        for du,dv in((1,1),(0,1),(0,0),(1,0)):w=e.copy();w[:,u]-=du;w[:,v]-=dv;q.append(ids[w[:,0],w[:,1],w[:,2]])
        q=np.stack(q,1);q[~ins]=q[~ins][:,::-1];F.append(q)
    Q=np.concatenate(F);del D,s,ids;V=snap(f,V,h,2);d1=np.linalg.norm(V[Q[:,0]]-V[Q[:,2]],axis=1);d2=np.linalg.norm(V[Q[:,1]]-V[Q[:,3]],axis=1);w=d1<=d2
    I=np.concatenate([Q[w][:,[0,1,2]],Q[w][:,[0,2,3]],Q[~w][:,[0,1,3]],Q[~w][:,[1,2,3]]]);return V,I
def raw_mesh(name,V,I):
    d=bpy.data.meshes.new(name);n,m=len(V),len(I);d.vertices.add(n);d.vertices.foreach_set('co',np.asarray(V,f32).ravel());d.loops.add(m*3);d.loops.foreach_set('vertex_index',np.asarray(I,np.int32).ravel());d.polygons.add(m);d.polygons.foreach_set('loop_start',np.arange(m,dtype=np.int32)*3);d.update(calc_edges=True);return d
def thin(V,I,ratio):
    """fewer triangles where the skin is flat (Blender's own collapse)"""
    d=raw_mesh('thin',V,I);o=bpy.data.objects.new('thin',d);bpy.context.scene.collection.objects.link(o);m=o.modifiers.new('d','DECIMATE');m.ratio=ratio;m.use_collapse_triangulate=True
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);q=e.to_mesh();q.calc_loop_triangles();A=np.empty(len(q.vertices)*3,f32);q.vertices.foreach_get('co',A);T=np.empty(len(q.loop_triangles)*3,np.int32);q.loop_triangles.foreach_get('vertices',T);A=A.reshape(-1,3).astype(float);T=T.reshape(-1,3).astype(np.int64)
    e.to_mesh_clear();bpy.data.objects.remove(o);bpy.data.meshes.remove(d);return A,T
def split(V,I,L,extra=()):
    """no side longer than L: long sides are cut in the middle, neighbours alike"""
    V=np.asarray(V);ex=list(extra)
    for _ in range(12):
        E=np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1);u,inv=np.unique(E,axis=0,return_inverse=True);inv=inv.ravel();l=np.linalg.norm(V[u[:,0]]-V[u[:,1]],axis=1);c=l>(L((V[u[:,0]]+V[u[:,1]])/2) if callable(L) else L)
        if not c.any():break
        nid=np.full(len(u),-1);nid[c]=len(V)+np.arange(c.sum());V=np.r_[V,(V[u[c,0]]+V[u[c,1]])/2];ex=[np.r_[x,(x[u[c,0]]+x[u[c,1]])/2] for x in ex];m=nid[inv].reshape(3,-1).T;k=(m>=0).sum(1);O=[I[k==0]]
        for r in range(3):
            a,b,cc=I[:,r],I[:,(r+1)%3],I[:,(r+2)%3];x,y,z=m[:,r],m[:,(r+1)%3],m[:,(r+2)%3]
            q=(x>=0)&(y<0)&(z<0);O+=[np.stack([a[q],x[q],cc[q]],1),np.stack([x[q],b[q],cc[q]],1)]
            q=(x>=0)&(y>=0)&(z<0);O+=[np.stack([x[q],b[q],y[q]],1),np.stack([a[q],x[q],y[q]],1),np.stack([a[q],y[q],cc[q]],1)]
        q=k==3;a,b,cc=I[q].T;x,y,z=m[q].T;O+=[np.stack(t,1) for t in((a,x,z),(x,b,y),(z,y,cc),(x,y,z))];I=np.concatenate(O)
    return (V,I)+tuple(ex)
def clip(V,I,w):
    """only the side where w (a number for each corner) is below 0, cut clean along w=0"""
    n=(w[I]<0).sum(1);O=[I[n==3]];new={};X=[];at=len(V)
    def mid(a,b):
        k=(a,b) if a<b else (b,a)
        if k not in new:t=w[k[0]]/(w[k[0]]-w[k[1]]);new[k]=at+len(X);X.append(V[k[0]]+(V[k[1]]-V[k[0]])*t)
        return new[k]
    o=[]
    for t in I[(n==1)|(n==2)]:
        q=[]
        for i in range(3):
            a,b=int(t[i]),int(t[(i+1)%3])
            if w[a]<0:q.append(a)
            if (w[a]<0)!=(w[b]<0):q.append(mid(a,b))
        o+=[(q[0],q[i],q[i+1]) for i in range(1,len(q)-1)]
    V=np.r_[V,np.array(X)] if X else V;I=np.concatenate(O+([np.array(o)] if o else []));u,q=np.unique(I.ravel(),return_inverse=True);return V[u],q.reshape(-1,3)
def sheeted(V,I,N,t,mat,name,uv):
    """a skin given the thickness t towards N: both faces and the edge all round"""
    E=np.r_[I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]];k=np.sort(E,1);u,i,c=np.unique(k,axis=0,return_index=True,return_counts=True);B=E[i[c==1]];W=V+N*t;m=len(V);r=np.arange(len(B)*4).reshape(-1,4);X=np.stack([V[B[:,0]],V[B[:,1]],W[B[:,1]],W[B[:,0]]],1)
    f=nrm(np.cross(X[:,1]-X[:,0],N[B[:,0]]));a={}                                                              # the edge's direction, evened out from one short piece to the next
    s=np.zeros((m,3));np.add.at(s,B[:,0],f);np.add.at(s,B[:,1],f);F=np.stack([s[B[:,0]],s[B[:,1]],s[B[:,1]],s[B[:,0]]],1);F=nrm(F);F=np.where((F*f[:,None]).sum(2,keepdims=True)>.8,F,f[:,None])
    return [Piece(V,I[:,::-1],-N,mat,uv,name),Piece(W,I,N,mat,uv,name),Piece(X.reshape(-1,3),np.r_[r[:,[0,1,2]],r[:,[0,2,3]]],F.reshape(-1,3),mat,X.reshape(-1,3)[:,[0,1]].astype(f32),name)]
_even=None
def even(f,V,I,lo,hi,eps,g=.45,slack=None,turns=4):
    """the dense net V, I of the skin f=0 made into a good one (remesh.cpp): sides from lo on tight roundings to hi on flat faces, growing by g for every metre away from an edge,
       straying by about eps. slack: a number for each point, how many times coarser it may be there (what nobody sees). Every corner lies on the skin and has the skin's own direction"""
    global _even
    if _even is None:
        so=WORK+'/remesh.so'
        if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(HERE+'/remesh.cpp'):assert os.system(f'g++ -O3 -march=native -ffast-math -shared -fPIC {HERE}/remesh.cpp -o {so}')==0
        _even=ctypes.CDLL(so)
    c=lambda a:a.ctypes.data_as(ctypes.c_void_p);F=ctypes.c_double
    def true(P):P=P.astype(f32);return nrm(np.concatenate([grad(f,P[i:i+200000],1.2e-4) for i in range(0,len(P),200000)]).astype(float)) if len(P) else P.astype(float)
    def work(V,N,I,rounds,least,most,relaxed):
        room=int(len(V)*(1 if most>50 else 3))+20000;A=np.zeros((room,3));B=np.zeros((room,3));T=np.zeros((room*2+40000+len(I),3),np.int32);A[:len(V)]=V;B[:len(V)]=N;T[:len(I)]=I;n=ctypes.c_int(len(V));m=ctypes.c_int(len(I));C=np.ascontiguousarray(slack(V.astype(f32)),np.float64) if slack else None
        r=_even.work(c(A),c(B),ctypes.byref(n),c(T),ctypes.byref(m),ctypes.c_long(room),ctypes.c_long(len(T)),F(eps),F(lo),F(hi),F(g),c(C) if slack else None,rounds,F(least),F(most),F(relaxed));assert r==0,'no room';return A[:n.value].copy(),B[:n.value].copy(),T[:m.value].astype(np.int64)
    N=true(V);V,N,I=work(V,N,I,14,.70,1e9,0.)
    for k in range(turns):V=snap(f,V,max(lo*3,.0008),2,1.2e-4);N=true(V);V,N,I=work(V,N,I,4,.72,1.38,.6)
    V=snap(f,V,max(lo*3,.0008),3,1.2e-4);return V,I,true(V)
def cast(f,lo,hi,h=.0015,tol=.0001,mat='cast',name='',keep=None,far=.05,quiet=False,cut=None,most=None,fine=None,grow=.7,slack=None,least=.00024):
    """the skin of f as a Piece: a dense net of width h, made even (see even), directions from f itself. fine: the shortest side (tight roundings), far: the longest. cut: where it is above 0 the skin is left out"""
    t=time.time();V,I=nets(f,lo,hi,h);n0=len(I);V,I,N=even(f,V,I,fine or max(h*.75,.0003),min(far,.015) if far else .015,max(tol,least)*.45,grow,slack)
    if cut is not None:m=_chunk(cut,V.astype(f32))>0;I=I[~m[I].all(1)];u,q=np.unique(I.ravel(),return_inverse=True);V=V[u];N=N[u];I=q.reshape(-1,3)      # what need not be there
    g=nrm(np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]));bad=((g[:,None]*N[I]).sum(2).min(1)<0)
    # a corner right on a crease that has no rounding of its own takes the mean way its triangles look
    if bad.any():k=np.unique(I[bad].ravel());N[k]=flatN(V,I)[k]
    p=Piece(V,I,N,mat,uvbox(V,N),name)
    if not quiet:e=np.abs(_chunk(f,V[I].mean(1).astype(f32)));print(f'  casting {name}: {n0:,} to {len(I):,} triangles, strays {np.percentile(e,97)*1000:.3f} mm, {bad.sum()} folded, {time.time()-t:.1f} s');sys.stdout.flush()
    return p
def uvbox(V,N):
    k=np.abs(N).argmax(1);return np.where((k==0)[:,None],V[:,[2,1]],np.where((k==1)[:,None],V[:,[0,2]],V[:,[0,1]])).astype(f32)
def section(name,pieces,axis=2,at=0.,u=0,v=1,lo=(-.5,-.5),hi=(.5,.5),W=1400,labels=()):
    """a cut through pieces by the plane axis=at, as a drawing in out/work (to see gaps and thicknesses)"""
    from PIL import Image,ImageDraw
    H=int(W*(hi[1]-lo[1])/(hi[0]-lo[0]));im=Image.new('RGB',(W,H),(250,250,248));d=ImageDraw.Draw(im);C={}
    for p in pieces:
        a=p.V[p.I][:,:,axis]-at;k=(a.min(1)<0)&(a.max(1)>=0);T=p.V[p.I[k]];a=a[k];c=C.setdefault(p.mat,tuple(int(x) for x in np.random.default_rng(len(C)+3).uniform(0,190,3)));S=[]
        for i,j in((0,1),(1,2),(2,0)):m=(a[:,i]<0)!=(a[:,j]<0);t=np.where(m,a[:,i]/np.where(m,a[:,i]-a[:,j],1),np.nan);S.append(T[:,i]+(T[:,j]-T[:,i])*t[:,None])
        S=np.stack(S,1);ok=~np.isnan(S[:,:,0]);
        for q,o in zip(S,ok):
            r=q[o];
            if len(r)==2:d.line([tuple(((r[z][u]-lo[0])/(hi[0]-lo[0])*W,H-(r[z][v]-lo[1])/(hi[1]-lo[1])*H)) for z in(0,1)],fill=c,width=2)
    for i,(m,c) in enumerate(C.items()):d.text((8,8+i*13),m,fill=c)
    im.save(f'{WORK}/{name}.png');return f'{WORK}/{name}.png'
# ---------------------------------------------------------------- noise that is the same every time
def hash3(i,j,k,s=0):
    h=(i.astype(np.int64)*374761393+j.astype(np.int64)*668265263+k.astype(np.int64)*2147483647+s*1274126177)&0xffffffff;h=((h^(h>>13))*1274126177)&0xffffffff;h^=h>>16;return (h&0xffffff)/16777215.*2-1
def noise(P,size,seed=0):
    q=np.asarray(P,np.float64)/size;i=np.floor(q).astype(np.int64);t=q-i;t=t*t*(3-2*t);r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):r=r+hash3(i[:,0]+a,i[:,1]+b,i[:,2]+c,seed)*(t[:,0] if a else 1-t[:,0])*(t[:,1] if b else 1-t[:,1])*(t[:,2] if c else 1-t[:,2])
    return r
# ---------------------------------------------------------------- bolts, nuts, washers, welds
_std={}
def hexhead(af,h,mat='zinc',flange=0.,dish=.4,name=''):
    """a hexagon head standing on z=0; af across the flats; its top corners turned off as on a real one, every edge broken a little"""
    k=('hex',round(af,5),round(h,5),round(flange,5),mat)
    if k not in _std:
        R=af/2/math.cos(PI/6);C=[(R*math.cos(q*PI/3),R*math.sin(q*PI/3),af*.030) for q in range(6)];L,M=fillet(C,True,4,af*.11)[:2];n=len(L);r=np.linalg.norm(L,axis=1);u=L/r[:,None];e=af*.012;rc=af*.468;zt=h-(r-rc)*.577;ch=nrm(np.c_[u*.5,np.full(n,.866)]);up=np.tile([0,0,1.],(n,1));side=np.c_[M,np.zeros(n)];z0=-.0006
        ring=lambda q,z,N:(np.c_[u*np.reshape(q,(-1,1)),np.broadcast_to(z,(n,))],N)
        rings=[ring(r-e*.7,z0,-up),ring(r,z0+e*.7,side),ring(r,zt-e,side),ring(r-e,zt+e*.35,ch),ring(np.full(n,rc+e),h-e*.5,ch),ring(np.full(n,rc-e*1.5),h,up)]
        V=np.concatenate([q for q,_ in rings]+[[[0,0,z0],[0,0,h]]]);N=np.concatenate([q for _,q in rings]+[[[0,0,-1.],[0,0,1.]]]);i=np.arange(n);j=(i+1)%n;m=len(rings);I=[np.c_[np.full(n,m*n),j,i],np.c_[np.full(n,m*n+1),(m-1)*n+i,(m-1)*n+j]]
        for q in range(m-1):a,b=q*n,(q+1)*n;I+=[np.c_[a+i,a+j,b+j],np.c_[a+i,b+j,b+i]]
        ps=[Piece(V,np.concatenate(I),N,mat,uvbox(V,N),name)]
        if flange:ps.append(turn([(0,-.0006,0),(flange,-.0006,.0003),(flange,.0012,.0005),(af*.46,.0026,.0004),(0,.0026,0)],56,mat,3))
        _std[k]=join(ps,name)
    p=_std[k].copy();p.name=name;return p
def grades(af,h,mat):
    """the three short raised strokes on a bolt's head that tell its strength. Each hangs by a cone hidden under the face on the middle of the head, so that it stays one piece with its bolt and ages with it"""
    w,hi,q=af*.030,max(af*.013,.00012),4;out=[];a=np.arange(q+1)/q*PI-PI/2;x0,x1=af*.20,af*.385
    c=np.r_[np.c_[x1+w*np.cos(a),w*np.sin(a)],np.c_[x0-w*np.cos(a),-w*np.sin(a)]];n=np.r_[np.c_[np.cos(a),np.sin(a)],np.c_[-np.cos(a),-np.sin(a)]];m=len(c);i=np.arange(m);j=(i+1)%m;z=lambda v:np.full((m,1),v);e=w*.45
    rings=[(c+n*w*.35,h-.0002,np.c_[n*.9,z(.45)]),(c,h+hi*.45,np.c_[n*.9,z(.45)]),(c-n*e*.35,h+hi*.85,np.c_[n*.6,z(.8)]),(c-n*e,h+hi,np.c_[n*.1,z(1.)])]
    V=np.concatenate([np.c_[r,z(v)] for r,v,_ in rings]+[[[0,0,h],[(x0+x1)/2,0,h+hi]]]);N=nrm(np.concatenate([k for *_,k in rings]+[[[0,0,1.],[0,0,1.]]]));I=[np.c_[z(4*m)[:,0],j,i],np.c_[z(4*m+1)[:,0],3*m+i,3*m+j]]
    for k in range(3):A,B=k*m,(k+1)*m;I+=[np.c_[A+i,A+j,B+j],np.c_[A+i,B+j,B+i]]
    for t in(.5,.5+TAU/3,.5+2*TAU/3):out.append(Piece(V@Rz(t).T,np.concatenate(I).astype(np.int64),N@Rz(t).T,mat,uvbox(V,N)))
    return out
def threaded(r,L,pitch,mat='zinc',n=28,name=''):
    """a threaded end from z=0 up to L with its end chamfered; the thread is a true screw line"""
    k=('thr',round(r,5),round(L,5),round(pitch,5),mat)
    if k not in _std:
        d=.54*pitch;st=8;T=int(math.ceil(L/pitch))+1;z=np.arange(T*st+1)/st*pitch-pitch;ph=np.arange(T*st+1)%st/st;prof=np.interp(ph,[0,.12,.44,.56,.88,1],[0,0,1,1,0,0]);th=np.arange(n+1)/n*TAU
        Z=z[None]+th[:,None]/TAU*pitch;Rr=np.maximum(np.minimum(r-d*(1-prof)[None],r-np.maximum(Z-(L-d*1.2),0)*1.),.0004);Zc=np.clip(Z,0,L);V=np.stack([Rr*np.cos(th)[:,None],Rr*np.sin(th)[:,None],Zc],-1);m=len(z)
        i,j=np.meshgrid(np.arange(n),np.arange(m-1),indexing='ij');a,b,c,e=(i*m+j).ravel(),((i+1)*m+j).ravel(),((i+1)*m+j+1).ravel(),(i*m+j+1).ravel();I=np.r_[np.c_[a,b,c],np.c_[a,c,e]];V=V.reshape(-1,3);ar=np.linalg.norm(np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]),axis=1);I=I[ar>1e-12];p=Piece(V,I,None,mat);
        cap=turn([(r-d*1.2,L,0),(0,L,0)],n,mat);_std[k]=join([p,cap])
    p=_std[k].copy();p.name=name;return p
def washer(r0,r1,t,mat='zinc',name=''):return turn([(r0,0,.0002),(r1,0,.0003),(r1,t,.0004),(r0,t,.0002)],48,mat,3,closed=True,name=name)
def hexbolt(d=.010,mat='zinc',wash=True,name='bolt',out=0.,flange=False):
    """a bolt head as seen from outside, standing on z=0 along +z. d: thread; out: length of thread standing out beyond a nut instead of a head"""
    af,h={.006:(.010,.004),.008:(.013,.0053),.010:(.016,.0064),.012:(.018,.0075),.014:(.021,.0088),.016:(.024,.010),.018:(.027,.0115),.020:(.030,.0125),.022:(.032,.014)}[round(d,4)];ps=[];z=0.
    if wash:t=d*.17;ps.append(washer(d*.53,d*1.02,t,mat,name));z=t
    if out:ps+=[hexhead(af,h*1.25,mat,name=name).at((0,0,z)),threaded(d/2,h*1.25+out,d*.15,mat,name=name).at((0,0,z))]
    else:ps.append(hexhead(af,h,mat,flange=af*.62 if flange else 0,name=name).at((0,0,z)));ps+=[g.at((0,0,z)) for g in grades(af,h,mat)]
    return join(ps,name)
def place(p,at,d,spin=None,rng=None):
    """a standard part (standing on z=0) set at a point, looking along d; turned by chance unless told"""
    return p.mul(aim(d,spin=(rng.uniform(0,TAU) if rng is not None else (spin or 0.))),at)
def weld(X,r=.004,mat='weld',nrmdir=None,closed=False,seed=0,name='weld',ripple=.0030):
    """a welded seam along the path X (points close together): a bead with the scales a torch leaves, never quite even"""
    X=np.asarray(X,float);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];tot=l[-1]+(np.linalg.norm(X[0]-X[-1]) if closed else 0);n=max(8,int(tot/ripple*5));s=np.arange(n)/n*tot if closed else np.linspace(0,tot,n)
    Xc=np.r_[X,X[:1]] if closed else X;lc=np.r_[l,tot] if closed else l;Y=np.stack([np.interp(s,lc,Xc[:,k]) for k in range(3)],1);q=np.c_[s,np.zeros(n),np.zeros(n)]
    ph=s/ripple+noise(q,.02,seed)*.9;rp=1-.062*(ph%1)**1.5;w=r*(1+.13*noise(q,.017,seed+1)+.06*noise(q,.005,seed+2))*rp
    if closed:e=min(12,n//4);t=np.linspace(0,1,e);w[-e:]=w[-e:]*(1-t)+w[0]*t
    else:e=np.minimum(s,tot-s);w=w*np.clip(e/(r*1.2),.25,1)**.5
    return sweep(Y,circ(1,10),mat,None,not closed,w,closed,name)
def bead(X,n,w=.0036,h=.0013,mat='weld',seed=0,name='weld',ripple=.0030,crater=True):
    """a run of weld laid in a corner or on a face: broad and flat, its scales curved like moons, round at the start, a small crater where the torch was taken away.
       n: the direction the bead looks (one, or one for each point of X)"""
    X=np.asarray(X,float);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];tot=l[-1];k=max(10,int(tot/ripple*4));s=np.linspace(0,tot,k+1);Y=np.stack([np.interp(s,l,X[:,i]) for i in range(3)],1);n=np.broadcast_to(np.asarray(n,float),X.shape);M=nrm(np.stack([np.interp(s,l,n[:,i]) for i in range(3)],1));T=nrm(np.gradient(Y,axis=0));M=nrm(M-T*(M*T).sum(1,keepdims=True));B=np.cross(T,M)
    q=np.c_[s,np.zeros(k+1),np.zeros(k+1)];e0=np.clip(s/(w*1.1),0,1);e1=np.clip((tot-s)/(w*1.1),0,1);end=np.sqrt(np.maximum(1-(1-np.minimum(e0,e1))**2,0));W=w*(1+.12*noise(q,.016,seed+1)+.06*noise(q,.005,seed+2))*np.maximum(end,.03);H=h*(1+.16*noise(q,.012,seed+3))*np.maximum(end,.02);Y=Y+B*(noise(q,.022,seed+4)*.0005)[:,None]
    u=np.linspace(-1,1,11);ph=s[:,None]/ripple+.55*u[None]**2+(noise(q,.02,seed)*.9)[:,None];z=H[:,None]*((1-u[None]**2)*(1-.30*(ph%1)**1.6)-.0*ph);z=z-.0004*np.abs(u[None])**3-.0011*(1-np.maximum(end,0))[:,None]          # its ends run into the steel
    if crater:z=z-H[:,None]*.75*np.exp(-(((tot-s-w*.75)/(w*.42))[:,None]**2+(u[None]*1.6)**2))
    V=(Y[:,None]+B[:,None]*(W[:,None]*u[None])[...,None]+M[:,None]*z[...,None]).reshape(-1,3);m=len(u);i,j=np.meshgrid(np.arange(k),np.arange(m-1),indexing='ij');p=(i*m+j).ravel();I=np.r_[np.c_[p,p+m,p+m+1],np.c_[p,p+m+1,p+1]];N=flatN(V,I)
    if (N*np.repeat(M,m,0)).sum(1).mean()<0:I=I[:,::-1];N=-N
    return Piece(V,I,N,mat,None,name)
def ringpath(r,z=0.,n=200,c=(0,0,0),axis=(0,0,1)):a=TAU*np.arange(n)/n;return np.stack([r*np.cos(a),r*np.sin(a),np.full(n,z)],1)@aim(axis).T+np.asarray(c)
# ---------------------------------------------------------------- to Blender, light from the sky, and quick looks
def to_blender(p,name=None,sx=None):
    """a Piece as a Blender object with its exact directions. sx: drawn 1/sx as long along x by the object's own scale"""
    d=raw_mesh(name or p.name or 'p',G2B(p.V),p.I);uv=d.uv_layers.new(name='uv');uv.data.foreach_set('uv',p.uv[p.I.ravel()].astype(f32).ravel());d.materials.append(bpy.data.materials[p.mat]);d.shade_smooth()
    a=d.attributes.new('custom_normal','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',nrm(G2B(p.N)).astype(f32).ravel());d.update();o=bpy.data.objects.new(name or p.name or 'p',d);bpy.context.scene.collection.objects.link(o)
    if sx:o.scale=(1/sx,1,1);bpy.context.view_layer.update()
    return o
_lib=None
def lib():
    global _lib
    if _lib is None:
        so=WORK+'/quick.so'
        if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(HERE+'/quick.c'):assert os.system(f'gcc -O3 -march=native -ffast-math -shared -fPIC -fopenmp {HERE}/quick.c -o {so}')==0
        _lib=ctypes.CDLL(so)
    return _lib
_sky={}
def quick(name,pieces,eye,look=(0,0,0),fov=35,W=960,H=432,ss=2,sky='day4',turn=0.,nd=72,ground=None,clay=False,expo=1.,R=1400,up=(0,1,0),every=None):
    """a fast picture in out/work/<name>.jpg (not the film's light, but its sky and sun) for looking at shapes"""
    from PIL import Image
    t0=time.time();p=pieces;off=np.r_[0,np.cumsum([len(q.V) for q in p])];V=np.concatenate([q.V for q in p]).astype(f32);N=np.concatenate([q.N for q in p]).astype(f32);I=np.concatenate([q.I+o for q,o in zip(p,off)]).astype(np.uint32);ms=sorted({q.mat for q in p});M=np.concatenate([np.full(len(q.V),ms.index(q.mat),np.int32) for q in p])
    Q=np.array([(*(MATS[m]['color'] if not clay else (.45,.45,.45)),MATS[m]['metal'] if not clay else 0,max(MATS[m]['rough'],.12) if not clay else .5) for m in ms],f32)
    if ground is not None:
        g=np.array([(-30,ground,-30),(30,ground,-30),(30,ground,30),(-30,ground,30)],f32);I=np.r_[I,(np.array([(0,2,1),(0,3,2)])+len(V)).astype(np.uint32)];V=np.r_[V,g];N=np.r_[N,np.tile(f32([0,1,0]),(4,1))];M=np.r_[M,np.full(4,len(ms),np.int32)];Q=np.r_[Q,f32([[.16,.14,.14,0,.35]])]
    e=np.asarray(eye,float);D=nrm(np.asarray(look,float)-e);Rr=nrm(np.cross(D,up));U=np.cross(Rr,D);w,h=W*ss,H*ss;k=w/2/math.tan(math.radians(fov)/2);n=w*h;GP=np.zeros((n,3),f32);GN=np.zeros((n,3),f32);GM=np.empty(n,np.int32);c=lambda a:np.ascontiguousarray(a).ctypes.data_as(ctypes.c_void_p);l=lib();F=ctypes.c_float
    a=[np.asarray(x,f32) for x in(e,Rr,U,D)];l.gbuf(c(V),c(N),c(M),len(V),c(I),len(I),c(a[0]),c(a[1]),c(a[2]),c(a[3]),F(k),w,h,c(GP),c(GN),c(GM))
    if sky not in _sky:_sky[sky]=sky_image(sky)
    img,Lj,kk=_sky[sky];j=np.arange(nd)+.5;y=1-2*j/nd;ph=j*2.399963;r=np.sqrt(1-y*y);dirs=np.stack([r*np.cos(ph),y,r*np.sin(ph)],1).astype(f32)
    cp,sp=math.cos(-turn),math.sin(-turn);b=np.stack([dirs[:,0]*cp-dirs[:,2]*sp,dirs[:,1],dirs[:,0]*sp+dirs[:,2]*cp],1);col=[];sm=img.reshape(64,16,64,32,3).mean((1,3))
    for x,yy,z in b:u=(math.atan2(z,x)/TAU+.5)%1;v=.5+math.asin(np.clip(yy,-1,1))/PI;col.append(sm[min(int(v*64),63),min(int(u*64),63)])
    col=np.array(col)*4*PI/nd;siz=np.full(nd,.25)
    if max(Lj['sunCol'])>.02 and Lj['sunEl']>0:
        el=Lj['sunEl'];sc=np.array(Lj['sunCol'])*kk*3.14
        s=np.array([math.cos(el)*math.cos(turn),math.sin(el),math.cos(el)*math.sin(turn)]);rg=np.random.default_rng(1)
        for q in range(4):dirs=np.r_[dirs,nrm(s+rg.normal(0,.004,3))[None].astype(f32)];col=np.r_[col,sc[None]/4];siz=np.r_[siz,.0]
    out=np.zeros((n,3),f32);sz=siz.astype(f32);col=col.astype(f32);rng=np.linalg.norm(np.ptp(GP[GM>=0],0)) if (GM>=0).any() else 1
    l.light(c(V),len(V),c(I),len(I),c(GP),c(GN),c(GM),ctypes.c_size_t(n),c(a[0]),c(dirs.astype(f32)),c(col),c(sz),len(dirs),R,F(max(rng*4e-4,5e-5)),c(Q),THREADS,c(out))
    bg=GM<0;out[bg]=(.30,.33,.38);back=(GM>=0)&((GM&(1<<20))>0);out[back]=out[back]*.2+f32([.6,0,.5])*.5
    lum=out[~bg].max(1);expo=expo*.8/max(float(np.percentile(lum,93)),1e-6);out[~bg]*=expo;o=out.reshape(H,ss,W,ss,3);o=o/(1+o*.55)*1.25;o=np.clip(o,0,1).mean((1,3))**(1/2.2);Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(f'{WORK}/{name}.jpg',quality=93);print(f'quick {name}: {len(I):,} triangles, {time.time()-t0:.1f} s, seen from behind {back.mean():.2%}');return f'{WORK}/{name}.jpg'
