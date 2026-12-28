"""ENDS AND JOINTS OF WOOD.
   Cap     the end of a log, a stake, a branch as a landscape over its cross section: rings, rays, cracks from the heart and from the rim, and how it was made: sawn, old (sawn once, weathered), broken (splinters),
           worn (broken long ago, rounded by sea and sand), mallet (sawn, then hammered). Its picture is looked at down the grain, so on the walls of the splinters it runs along them like wood does.
   Body    the surface of a round body, for things that grow on it: how high a place lies over it, and the place under it
   graft   makes the foot of a branch flow out of the body it grows on: its foot runs out along the bark in a hollow curve, no edge, no gap"""
from strokes import *
class Cap:
    def __init__(k,kind,R,c,g,d,rng,N=512,amp=1.,heart=None):
        """R radius, c g d the wood's colours (fresh, grey, dark). heart: where the tree's middle lies, in R (planks: far outside, so that the rings are parts of wide arcs)"""
        k.R=R;k.L=1.18*R;k.N=N;A=np.array;x=((np.arange(N)+.5)/N*2-1)*k.L;X,Y=x[None],x[:,None];o=rng.normal(0,.13,2)*R if heart is None else np.asarray(heart)*R;sd=int(rng.integers(1<<20));q=p3(X/R,Y/R,0*X);th=np.arctan2(Y-o[1],X-o[0]);rr=np.hypot(X-o[0],Y-o[1])*(1+.07*noise3(p3(np.cos(th)*1.3,np.sin(th)*1.3,0*th),sd)+.03*noise3(p3(np.cos(th)*3,np.sin(th)*3,rr0(X,Y,o)/R*3),sd+1));e=np.hypot(X,Y)/R
        sp=min(.0034,max(.0011,R/(16 if heart is None else 15)));w=rr/sp+1.6*noise3(p3(rr/sp*.31,0*rr,0*rr),sd+2);f=w%1.;late=f**3*(1-ss(.93,1.,f));own=_own(np.floor(w).astype(int),sd);ray=streakr(th,rr,R,sd);fib=tile(N,N,N/2.6,N/2.6,rng)*.6+tile(N,N,N/5,N/5,rng)*.5;soft=fbm3(q*1.7,sd+5,4);D=np.zeros((N,N))
        # cracks: from the heart outward, and from the rim inward
        old=kind in('old','worn');n1=0 if heart is not None else int(rng.integers(3,6)) if kind!='broken' else 2;n2=int(rng.integers(9,17)) if kind!='broken' else 4
        for j in range(n1+n2):
            a=rng.uniform(0,TA) if heart is None else math.atan2(*(rng.uniform(-1,1,2)*R*[.28,1]-o)[::-1]);h=j<n1;l=(rng.uniform(.45,1.05) if h else rng.uniform(.12,.55))*R;wd=(rng.uniform(.010,.030) if h else rng.uniform(.006,.020))*R*(1.6 if old else 1.);t=(rr/l if h else (1.02-(e if heart is None else np.abs(Y)/R))*R/l);path=(.10*noise3(p3(rr/R*3,0*rr+j,0*rr),sd+7)+.035*noise3(p3(rr/R*11,0*rr+j,0*rr),sd+8))*(1 if heart is None else .22);da=np.abs(np.angle(np.exp(1j*(th-a-path))))*np.maximum(rr,.03*R);hw=wd*np.sqrt(np.clip(1-t,0,1))*(.35+.65*np.minimum(1,rr/(.3*R)) if h else 1);v=np.clip(1.1-da/np.maximum(hw,R*2.4/N*.4),0,1)*(t<1)*(t>-.4);D=np.maximum(D,v*np.minimum(1,hw/(.4*wd)))
        z=np.zeros((N,N));wear=0.
        if kind in('sawn','mallet'):
            a=rng.uniform(0,PI);s=X*math.cos(a)+Y*math.sin(a);z+=R*rng.uniform(.02,.06)*(X*math.cos(a+1)+Y*math.sin(a+1))/R+.00012*np.sin(s/.0011*TA*.5+2*soft)+.00016*noise3(p3(s/.0021,0*s,0*s),sd+9)+.00035*soft;dep=min(.007,.11*R)
        if kind=='mallet':
            for _ in range(14):b=rng.normal(0,.42,2)*R;r=rng.uniform(.30,.6)*R;z-=.0011*ss(1,.80,np.hypot(X-b[0],Y-b[1])/r)
            m=ss(.55,1.0,e+.12*soft);z-=.0035*m**2;z+=m*.0012*noise3(q*[13,13,1],sd+11);wear=.6
        if kind=='old':z+=R*.05*(X*.8+Y*.6)/R+.0011*(late-.3)+.0030*soft-.0035*(1-ss(0,.5,rr/R))+.0010*noise3(q*9,sd+12);dep=min(.022,.22*R);wear=1.
        if kind in('broken','worn'):
            z,cr=splinters(X,Y,R,rng,N,(1. if kind=='broken' else .36)*amp);dep=.05*R;D=np.maximum(D*.7,cr*(.55 if kind=='broken' else .55));wear=1. if kind=='worn' else .35
            if kind=='worn':z=low2(z,int(.030*N))*.55+low2(z,int(.007*N))*.30-R*.16*e**2.4+.0012*(late-.3)*min(1,R/.03)+.03*R*soft+R*.018*noise3(q*7,sd+13)+R*.012*noise3(q*[24,24,1],sd+15)
        k.z=z-dep*D**.8;k.D=D
        c,g,d=A(c),A(g),A(d);col=mix(c*1.02,c*(.62 if heart is None else .42),np.clip(late*(.75 if heart is None else 1.)+.10*own,0,1)[...,None])*np.exp(.13*ray+.12*fib+.10*soft+.06*own)[...,None];gr=np.clip(wear*(.55+.5*soft+.35*late),0,1);col=mix(col,mix(g*.92,d*2.2,np.clip(.35-.5*soft+.5*(1-late)*.4,0,1)[...,None])*np.exp(.16*fib+.12*ray)[...,None],(gr*(.8 if kind=='old' else .6 if old else .55))[...,None])
        if kind=='mallet':col=mix(col,A([.115,.085,.060])*np.exp(.2*fib)[...,None],(ss(.35,1.,.6+.6*soft-.2*e)*.55)[...,None])
        if kind=='old':col=mix(col,A([.30,.31,.25])*np.exp(.2*fib)[...,None],(ss(.25,.42,fbm3(q*4,sd+14,4,.62))*.6)[...,None]);col*=(1-.25*ss(.3,-.6,soft))[...,None]
        if kind in('broken','worn'):zz=low2(z,int(.03*N));col*=np.clip(1-.40*ss(0,.14*R,zz-z)+.12*ss(0,.1*R,z-zz),.45,1.15)[...,None]
        k.col=np.clip(col*(1-.88*D)[...,None],.006,.85);k.rel=np.clip(.5+.10*(late-.3)+.10*fib*(1.4 if old else 1)+.05*ray-.3*D,0,1);k.kind=kind
    def at(k,x,y,A=None):N=k.N;return bil(k.z if A is None else A,np.clip((np.asarray(y)/k.L+1)/2*N,.5,N-.51),np.clip((np.asarray(x)/k.L+1)/2*N,.5,N-1.6))
    def uv(k,x,y,e,n=2):return p3(((np.asarray(x)/k.L+1)/2*.99+.005+e)/n,(np.asarray(y)/k.L+1)/2*.99+.005)
def rr0(X,Y,o):return np.hypot(X-o[0],Y-o[1])
def _own(i,sd):return _h(i,sd)
def _h(i,sd):x=np.sin(i*12.9898+sd%97)*43758.5453;return (x-np.floor(x))*2-1
def streakr(th,rr,R,sd):return noise3(p3(np.cos(th)*26,np.sin(th)*26,rr/R*1.6),sd+3)*.7+noise3(p3(np.cos(th)*60,np.sin(th)*60,rr/R*2.4),sd+4)*.6
def low2(z,r):
    r=max(1,r);b=np.pad(z,r*2,'edge');return boxblur(boxblur(b,r,r),r,r)[r*2:-r*2,r*2:-r*2]
def splinters(X,Y,R,rng,N,amp):
    """a break: bundles of fibre, each with its own height; a slope to one side, one long tongue; long thin ones on top"""
    a=rng.uniform(0,TA);z=amp*R*(.34*(X*math.cos(a)+Y*math.sin(a))/R);cr=np.zeros((N,N))
    for n,h in((5,.42),(11,.26),(26,.13)):
        # cells stretched along the rings of the wood
        P=rng.uniform(-1.2,1.2,(n*n,2))*R;H=rng.normal(0,1,n*n);T=rng.normal(0,.7,(n*n,2));wx=X+.10*R*noise3(p3(X/R*3,Y/R*3,0*X+n),n);wy=Y+.10*R*noise3(p3(X/R*3,Y/R*3,0*X+n+9),n);d1=np.full((N,N),9.);d2=d1.copy();I=np.zeros((N,N),int)
        for j in range(n*n):d=np.hypot(wx-P[j,0],(wy-P[j,1])*1.5)/R*n;m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));I=np.where(m,j,I);d1=np.where(m,d,d1)
        z=z+amp*R*h*(H[I]+ (T[I,0]*(X-P[I,0])+T[I,1]*(Y-P[I,1]))/R*n*.35);cr=np.maximum(cr,np.exp(-((d2-d1)/.10)**2)*(.9 if n<20 else .5))
    b=rng.normal(0,.35,2)*R;t=np.hypot((X-b[0]),(Y-b[1])*1.7)/R;z=z+amp*R*.9*(1-ss(.16,.42,t+.10*noise3(p3(X/R*6,Y/R*6,0*X),33)));return z,cr
def capmesh(g,cap,ring,C,T,X,Y,x,y,e,m,nr,ez=0.):
    """closes a body whose last ring of corners is ring (K x 3) with the landscape cap: C the middle of the end, T outward, X Y directions across, x y the ring's places on the cross section. e: which half of the picture"""
    K=len(ring);q=np.concatenate([np.linspace(1,0,nr)**.92]);xx=q[:,None]*x[None];yy=q[:,None]*y[None];z=cap.at(xx,yy);z0=(ring-C)@T-cap.at(x,y);V=C+xx[...,None]*X+yy[...,None]*Y+(z+z0[None]*q[:,None]**3)[...,None]*T;V[0]=ring;F=grid(nr,K);u=cap.uv(xx,yy,e);a=np.cross(V[1,0]-V[0,0],V[0,1]-V[0,0])@T
    g.add(V.reshape(-1,3),F if a<0 else F[:,::-1],uv=u.reshape(-1,2),m=m,ao=1-.75*cap.at(xx,yy,cap.D))
def capsheet(name,caps):
    """the pictures of a body's two ends side by side"""
    N=max(c.N for c in caps if c);bl=lambda c,k:(np.full((N,N,3),.2) if k else np.full((N,N),.5)) if c is None else (c.col if k else c.rel);save_rgb(name+'.jpg',np.concatenate([bl(c,1) for c in caps],1),92);save_gray(name+'_relief.jpg',np.concatenate([bl(c,0) for c in caps],1),90)
class Body:
    def __init__(k,V,P=None):
        """V rows x K x 3"""
        k.V=V;k.P=V.mean(1) if P is None else np.asarray(P);k.T=nrm(np.gradient(k.P,axis=0));n,K=V.shape[:2];x=V[:,0]-k.P;x=nrm(x-k.T*np.sum(x*k.T,-1,keepdims=True));k.N=x;k.B=np.cross(k.T,x);d=V-k.P[:,None];k.R=np.linalg.norm(d-k.T[:,None]*np.sum(d*k.T[:,None],-1,keepdims=True),axis=-1);a=np.arctan2(np.sum(d*k.B[:,None],-1),np.sum(d*k.N[:,None],-1));k.sg=1 if np.median(np.sin(a[:,K//4]))>0 else -1;k.K=K
        k.th=np.unwrap(k.sg*a,axis=1);k.th-=k.th[:,:1]
    def locate(k,Q):
        Q=np.asarray(Q,np.float64);sh=Q.shape[:-1];q=Q.reshape(-1,3);i=np.concatenate([np.argmin(((c[:,None]-k.P[None])**2).sum(-1),1) for c in np.array_split(q,max(1,len(q)//4000))]);ds=np.linalg.norm(np.gradient(k.P,axis=0),axis=1);f=np.clip(i+np.sum((q-k.P[i])*k.T[i],1)/ds[i],0,len(k.P)-1.001);j=f.astype(int);w=(f-j)[:,None];L=lambda A:A[j]*(1-w)+A[j+1]*w;P,T,N,B=L(k.P),nrm(L(k.T)),nrm(L(k.N)),nrm(L(k.B));d=q-P;h=np.sum(d*T,1,keepdims=True);d=d-h*T;l=np.linalg.norm(d,axis=1);a=k.sg*np.arctan2(np.sum(d*B,1),np.sum(d*N,1));u=(a/TA*k.K)%k.K;j2=u.astype(int);v=u-j2;j3=(j2+1)%k.K;j2%=k.K;R=(k.R[j,j2]*(1-v)+k.R[j,j3]*v)*(1-w[:,0])+(k.R[j+1,j2]*(1-v)+k.R[j+1,j3]*v)*w[:,0];return q,P,h*T,d,l,R,sh
    def height(k,Q):_,_,_,_,l,R,sh=k.locate(Q);return (l-R).reshape(sh)
    def foot(k,Q,sink=0.):q,P,h,d,l,R,sh=k.locate(Q);return (P+h+d/np.maximum(l,1e-9)[:,None]*(R-sink)[:,None]).reshape(sh+(3,)),nrm(d).reshape(sh+(3,))
def graft(V,parent,k,ns=18,sink=.0004,wild=0.,sd=0):
    """V rows x K x 3: a branch that starts inside parent (a Body). Gives the rows to use: W new corners, f for each corner the (broken) row number of V it stands for (negative: metres before the row where the branch stands free, times -1), k: how wide the hollow curve is"""
    n,K=V.shape[:2];h=parent.height(V);inn=h<0;i0=np.array([np.nonzero(inn[:,j])[0].max() if inn[:,j].any() else 0 for j in range(K)]);i0=np.minimum(i0,n-4);j=np.arange(K);h0,h1=h[i0,j],h[i0+1,j];w=np.clip(-h0/np.maximum(h1-h0,1e-9),0,1)[:,None];X=V[i0,j]*(1-w)+V[i0+1,j]*w;a=np.arange(K)/K*TA;kk=k*(1+wild*noise3(p3(np.cos(a)*2,np.sin(a)*2,0*a+sd),sd+3));s=np.concatenate([np.zeros((1,K)),np.cumsum(np.linalg.norm(np.diff(V,axis=0),axis=-1),0)]);s0=s[i0,j]+np.linalg.norm(X-V[i0,j],axis=-1);sA=np.minimum(s0+kk,s[-2]);fA=np.array([np.interp(sA[q],s[:,q],np.arange(n)) for q in range(K)])
    fr=lambda f:(lambda i,w:V[i,j]*(1-w)[:,None]+V[i+1,j]*w[:,None])(np.minimum(f.astype(int),n-2),f-np.minimum(f.astype(int),n-2));Ap=fr(fA);c=V[np.minimum(i0+1,n-1),:].mean(1) if False else np.stack([V[i0[q]].mean(0) for q in range(K)]);_,N=parent.foot(X);o=X-c;o=o-N*np.sum(o*N,-1,keepdims=True);d=Ap-X;d=d-N*np.sum(d*N,-1,keepdims=True);o=nrm(nrm(o)-nrm(d)*.35*(np.linalg.norm(d,axis=-1,keepdims=True)/kk[:,None]));C,_=parent.foot(X+o*kk[:,None]*.95,sink)
    t=np.linspace(0,1,ns,endpoint=False)[:,None,None];W0=(1-t)**2*C[None]+2*t*(1-t)*X[None]+t*t*Ap[None]
    # nothing of the curve may dip under the bark, but for its very edge
    hh=parent.height(W0);need=sink*1.5*np.minimum(1,np.arange(ns)/2.)[:,None];ft,NN=parent.foot(W0);W0=np.where((hh<need)[...,None]&(np.arange(ns)>0)[:,None,None],ft+NN*need[...,None],W0);L=np.linalg.norm(np.diff(np.concatenate([W0,Ap[None]]),axis=0),axis=-1)[::-1].cumsum(0)[::-1]
    m=n-int(fA.min());f=fA[None]+(n-1-fA)[None]*np.linspace(0,1,m)[:,None];W1=np.stack([fr(np.minimum(q,n-1.0001)) for q in f]);return np.concatenate([W0,W1]),np.concatenate([fA[None]*0+0*L,f]),np.concatenate([L,0*f]),fA
