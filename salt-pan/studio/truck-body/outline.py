"""is it still the same truck? outlines of the new one and of the game's, from three sides, in steps of a centimetre"""
import numpy as np,geo,os
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/ref/'
def dots(P,F):
    """points on the triangles, no further apart than 5 mm along the edges"""
    T=P[F];o=[T.reshape(-1,3)]
    for a,b in((0,1),(1,2),(2,0)):
        e=T[:,b]-T[:,a];n=np.minimum(np.ceil(np.linalg.norm(e,axis=1)/.005).astype(int),400);k=n>1
        for m in np.unique(n[k]):
            i=np.where(n==m)[0];t=np.arange(1,m)/m;o.append((T[i,a][:,None]+e[i][:,None]*t[None,:,None]).reshape(-1,3))
    return np.concatenate(o)
def ref():
    L=[]
    for p in('body','hood','bodyG'):z=np.load(H+p+'.npz');L.append(dots(z['P'].astype(float),z['I'].reshape(-1,3)))
    return np.concatenate(L)
def new():
    L=[]
    for k in 'shell glass nose tail trim rack'.split():
        for p,n,m,g in geo.kit(k):L.append(dots(g.V.astype(float),g.F))
    return np.concatenate(L)
def edge(P,a,b,lo,hi,s=.01):
    i=((P[:,a]-lo)/s).astype(int);n=int((hi-lo)/s);k=(i>=0)&(i<n);i=i[k];v=P[k,b];mx=np.full(n,-9.);mn=np.full(n,9.);np.maximum.at(mx,i,v);np.minimum.at(mn,i,v);return mn,mx
if __name__=='__main__':
    R,N=ref(),new();print('box game',R.min(0).round(3),R.max(0).round(3));print('box new ',N.min(0).round(3),N.max(0).round(3))
    for nm,a,b,lo,hi in(('side, height over length',0,1,-2.75,2.8),('front, height over width',2,1,-1.25,1.25),('top, width over length',0,2,-2.75,2.8)):
        (r0,r1),(n0,n1)=edge(R,a,b,lo,hi),edge(N,a,b,lo,hi)
        for q,r,n in(('upper',r1,n1),('lower',r0,n0)):
            k=(np.abs(r)<8)&(np.abs(n)<8);d=(n-r)*k;j=np.where(np.abs(d)>.012)[0];g=np.split(j,np.where(np.diff(j)>1)[0]+1) if len(j) else [];print(f'{nm} {q}: within 12 mm on {100-100*len(j)/k.sum():.0f}%  ',' '.join(f'[{lo+a_[0]*.01:.2f}..{lo+a_[-1]*.01+.01:.2f}: {d[a_][np.abs(d[a_]).argmax()]*1000:+.0f}]' for a_ in g))
