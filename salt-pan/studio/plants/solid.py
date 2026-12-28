"""ONE CLOSED SKIN round things that run into each other (coral branches, slag, knots): a field of distances d (below nothing = inside) on a grid, and its skin (surface nets)."""
from common import *
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def field(lo,hi,cell):
    n=np.ceil((np.asarray(hi)-lo)/cell).astype(int)+1;ax=[lo[i]+np.arange(n[i])*cell for i in range(3)];return n,ax,np.full(n,9.,np.float32)
def paint(D,ax,cell,c,R,k,shape=None):
    """adds round things: c n x 3 the middle line, R its radii; each piece only within its own box. k: how softly it runs into what is there"""
    c=np.asarray(c);R=np.broadcast_to(R,(len(c),))
    for i in range(len(c)-1):
        a,b,ra,rb=c[i],c[i+1],R[i],R[i+1];m=max(ra,rb)+k*1.6+cell*2;s=[slice(max(0,int((min(a[j],b[j])-m-ax[j][0])/cell)),min(len(ax[j]),int((max(a[j],b[j])+m-ax[j][0])/cell)+2)) for j in range(3)];X,Y,Z=np.meshgrid(*[ax[j][s[j]] for j in range(3)],indexing='ij');ab=b-a;t=np.clip(((X-a[0])*ab[0]+(Y-a[1])*ab[1]+(Z-a[2])*ab[2])/(ab@ab+1e-12),0,1);d=np.sqrt((X-a[0]-ab[0]*t)**2+(Y-a[1]-ab[1]*t)**2+(Z-a[2]-ab[2]*t)**2)-(ra+(rb-ra)*t)
        if shape is not None:d=d+shape(X,Y,Z)
        D[tuple(s)]=smin(D[tuple(s)],d,k)
def skinof(D,ax):
    """the skin of the field: corners and four-cornered faces, seen from outside"""
    n=D.shape;I=D<0;C=np.zeros((n[0]-1,n[1]-1,n[2]-1),np.uint8)
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):C+=I[a:n[0]-1+a,b:n[1]-1+b,c:n[2]-1+c]
    act=(C>0)&(C<8);ix=np.full(act.shape,-1,np.int64);w=np.argwhere(act);ix[act]=np.arange(len(w));S=np.zeros((len(w),3));K=np.zeros(len(w))
    for a0,a1 in[((0,0,0),(1,0,0)),((0,1,0),(1,1,0)),((0,0,1),(1,0,1)),((0,1,1),(1,1,1)),((0,0,0),(0,1,0)),((1,0,0),(1,1,0)),((0,0,1),(0,1,1)),((1,0,1),(1,1,1)),((0,0,0),(0,0,1)),((1,0,0),(1,0,1)),((0,1,0),(0,1,1)),((1,1,0),(1,1,1))]:
        p,q=w+a0,w+a1;dp,dq=D[tuple(p.T)],D[tuple(q.T)];m=(dp<0)!=(dq<0);t=np.where(m,dp/np.where(m,dp-dq,1),0)[:,None];S+=np.where(m[:,None],p+(q-p)*t,0);K+=m
    S/=K[:,None];cell=np.array([a[1]-a[0] for a in ax]);V=S*cell+np.array([a[0] for a in ax]);F=[]
    for x in range(3):
        y,z=(x+1)%3,(x+2)%3;s0=[slice(None)]*3;s1=[slice(None)]*3;s0[x]=slice(0,n[x]-1);s1[x]=slice(1,n[x]);s0[y]=s1[y]=slice(1,n[y]-1);s0[z]=s1[z]=slice(1,n[z]-1);A,B=I[tuple(s0)],I[tuple(s1)]
        for fl,M in((0,A&~B),(1,~A&B)):
            e=np.argwhere(M);e[:,y]+=1;e[:,z]+=1
            if not len(e):continue
            def g(dy,dz):q=e.copy();q[:,y]-=dy;q[:,z]-=dz;return ix[tuple(q.T)]
            f=np.stack([g(1,1),g(0,1),g(0,0),g(1,0)],1);F.append(f[:,::-1] if fl else f)
    return V,np.concatenate(F)
def normals(V,F):
    n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);o=np.zeros_like(V)
    for i in range(4):
        for k in range(3):o[:,k]+=np.bincount(F[:,i],n[:,k],len(V))
    return nrm(o)
