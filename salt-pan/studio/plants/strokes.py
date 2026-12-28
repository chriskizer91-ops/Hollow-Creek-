"""STROKES and small fields for pictures of bark, wood and stone: cracks drawn one by one (sharp edged, with a ragged path), patches of lichen, fibres.
   All pictures are laid out as rows upward (v), columns round (u, they repeat). dot = metres a dot."""
from common import *
F32=np.float32
def walk(n,rng,step,amps):
    """a ragged sideways path of n steps (metres): amps [(length of a wave in m, how far it goes in m)]"""
    s=np.arange(n)*step;o=np.zeros(n)
    for L,a in amps:o+=a*noise3(np.stack([s/L+rng.uniform(0,999),0*s+rng.uniform(0,99),0*s],1),int(rng.integers(1<<20)))
    return o
def cracks(H,W,dot,rng,N,length,width,out,amps=((.030,.0016),(.008,.0007),(.0022,.00035)),slant=.04,deep=3.,area=None,flat=False,wrapy=False):
    """N cracks along v (flat=True: along u). length (lo,hi), width (lo,hi) metres. Into out: 'd' depth in metres (greatest wins), 'k' 0..1 how dark, 'e' the worn rim beside them.
       area(y,x) in metres -> 0..1 how likely a crack is there"""
    D,K,E=out['d'],out['k'],out['e'];A,B=(W,H) if flat else (H,W)
    for _ in range(int(N)):
        ln=length[0]*(length[1]/length[0])**(rng.random()**1.3);wd=width[0]*(width[1]/width[0])**(rng.random()**1.7)*min(1.,(ln/length[1])**.45+.25);c0=rng.uniform(0,A)*dot;x0=rng.uniform(0,B)*dot
        if area is not None and rng.random()>area(*((x0,c0) if flat else (c0,x0))):continue
        n=max(4,int(ln/dot));r=np.arange(n)+int(c0/dot-n/2);x=x0+walk(n,rng,dot,amps)+(np.arange(n)-n/2)*dot*rng.normal(0,slant);t=np.linspace(-1,1,n);hw=wd/2*np.clip(1-np.abs(t)**2.2,0,1)**.7*np.clip(1+1.3*walk(n,rng,dot,((.006,.6),(.0016,.45))),.12,2.2)
        if flat or wrapy:ok=np.ones(n,bool);r=r%A
        else:ok=(r>=0)&(r<A);r,x,hw=r[ok],x[ok],hw[ok]
        if len(r)<2:continue
        w=int(max(wd*1.6,.0012)/dot)+2;xi=np.floor(x/dot).astype(int)[:,None]+np.arange(-w,w+1)[None];d=np.abs((xi+.5)*dot-x[:,None]);h=np.maximum(hw,dot*.18)[:,None]
        v=np.clip(1.15-d/h,0,1);v=np.minimum(1,v*1.8)*np.minimum(1,hw/(dot*.55))[:,None];rim=np.exp(-((d-h)/(.0005+.35*h))**2)*(d>h);c=(xi%B);R=np.broadcast_to(r[:,None],c.shape);q=(c,R) if flat else (R,c)
        D[q]=np.maximum(D[q],v*np.minimum(deep*hw*2,.0065)[:,None]);K[q]=np.maximum(K[q],v);E[q]=np.maximum(E[q],rim*np.minimum(1,hw/.0005)[:,None])
def newout(H,W):return {k:np.zeros((H,W),F32) for k in 'dke'}
def patches(H,W,dot,rng,N,size,rough=.35,wrapy=False):
    """lichen: N spots of size (lo,hi) metres radius with lobed edges. Gives m 0..1 (inside), q: how far from the rim inward 0..1"""
    m=np.full((H,W),-1.,F32);n1=tfbm(H,W,H*dot/.012,W*dot/.012,rng,4,.62)
    for _ in range(int(N)):
        r=size[0]*(size[1]/size[0])**(rng.random()**1.6);y,x=rng.uniform(0,H*dot),rng.uniform(0,W*dot);w=int(r*1.7/dot)+2;a=np.arange(int(y/dot)-w,int(y/dot)+w+1);b=np.arange(int(x/dot)-w,int(x/dot)+w+1);ok=np.ones(len(a),bool) if wrapy else (a>=0)&(a<H);a=a[ok]%H;yy=((np.arange(int(y/dot)-w,int(y/dot)+w+1)[ok]+.5)*dot-y)[:,None];xx=((b+.5)*dot-x)[None];b=b%W
        if not len(a):continue
        s=rng.uniform(.75,1.3);v=1-np.sqrt((yy*s)**2+(xx/s)**2)/r;q=np.ix_(a,b);m[q]=np.maximum(m[q],(v+rough*n1[q]*(1.1-.5*np.clip(v,0,1))).astype(F32))
    return ss(-.01,.03,m),np.clip(m,0,1)
def cells(H,W,ny,nx,rng,wrapy=True):
    """a crowd of points (one a cell): distance to the nearest and the next (in cells) and a random number for the nearest"""
    ny,nx=int(max(2,ny)),int(max(2,nx));P=rng.random((ny,nx,2)).astype(F32);R=rng.random((ny,nx)).astype(F32);y=((np.arange(H)+.5)/H*ny).astype(F32);x=((np.arange(W)+.5)/W*nx).astype(F32);iy=y.astype(int);ix=x.astype(int);d1=np.full((H,W),9.,F32);d2=d1.copy();r=np.zeros((H,W),F32)
    for a in(-1,0,1):
        for b in(-1,0,1):
            j=(iy+a)%ny if wrapy else np.clip(iy+a,0,ny-1);i=(ix+b)%nx;py=(iy+a)[:,None]+P[j][:,i,0]-y[:,None];px=(ix+b)[None]+P[j][:,i,1]-x[None];d=py*py+px*px;n=d<d1;d2=np.where(n,d1,np.minimum(d2,d));r=np.where(n,R[j][:,i],r);d1=np.where(n,d,d1)
    return np.sqrt(d1),np.sqrt(d2),r
def low(h,r):
    """a mean over a square, twice (soft), round sideways"""
    return boxblur(boxblur(h,r,r),r,r) if r>0 else h
def bil(A,y,x,wrapy=False):
    """A at rows y, columns x (dots, may be fractions); round sideways"""
    H,W=A.shape[:2];y=np.asarray(y)-.5;x=np.asarray(x)-.5
    if not wrapy:y=np.clip(y,0,H-1.001)
    i=np.floor(y).astype(int);j=np.floor(x).astype(int);f=(y-i);g=(x-j);i1=(i+1)%H if wrapy else np.minimum(i+1,H-1);i=i%H
    if A.ndim>2:f=f[...,None];g=g[...,None]
    j1=(j+1)%W;j=j%W;return (A[i,j]*(1-g)+A[i,j1]*g)*(1-f)+(A[i1,j]*(1-g)+A[i1,j1]*g)*f
def streak(H,W,ly,rng,lx=1):
    """hair fine streaks along v: every column (or lx columns) its own, ly dots long"""
    n=max(2,int(H/ly)+2);G=rng.normal(0,1,(n,max(2,W//lx))).astype(F32);y=(np.arange(H)+.5)/H*(n-1.001);i=y.astype(int);f=(y-i)[:,None].astype(F32);f=f*f*(3-2*f);a=G[i]*(1-f)+G[i+1]*f
    return a if lx==1 else np.repeat(a,lx,1)[:,:W] if a.shape[1]*lx>=W else np.pad(np.repeat(a,lx,1),((0,0),(0,W-a.shape[1]*lx)),'wrap')
def lines(a,w):
    """thin lines where a field goes through nothing (w: how wide, in units of the field)"""
    return np.exp(-(a/w)**2)
