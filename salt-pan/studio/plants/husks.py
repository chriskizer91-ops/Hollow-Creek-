"""THE DRY COCONUTS OF THE BEACH: one whole and shrunken, its skin half gone so that the fibres lie bare; and half of a split husk with the hollow where the shell sat.
   comb() lays fibres on a body: each one runs along the grid of the body, so it lies on it and never pierces it; a few have come loose and curl up."""
from common import *
def rotm(e):
    X,Y,Z=e;cx,sx,cy,sy,cz,sz=math.cos(X),math.sin(X),math.cos(Y),math.sin(Y),math.cos(Z),math.sin(Z);return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
def pictures(rng):
    """u round the nut, v along it (0 the stalk). huskskin: old grey skin, torn away in part (where, is kept in huskmask.npz so that the shape is torn at the same place); huskfelt: bare fibre"""
    H,W=1024,2048;A=lambda *a:np.array(a);T=lambda a,b:tile(H,W,a,b,rng);v=((np.arange(H)+.5)/H)[:,None];u=((np.arange(W)+.5)/W)[None]
    st=(.5*T(5,420)+.45*T(9,760)+.35*T(4,170))*(.7+.3*ss(-1,1,T(6,40)));wa=T(5,24)*.5+T(14,60)*.3
    felt=mix(A(.085,.050,.028),A(.250,.165,.095),ss(-1.2,1.3,st+.5*wa)[...,None])*np.exp(.18*T(8,16))[...,None];felt=mix(felt,A(.030,.018,.011),(ss(-.55,-1.5,st)*.8)[...,None])
    m=np.cos((u-.36)*TA)*1.0-.12+.42*tfbm(H,W,4,5,rng,5)+.22*T(7,90)+.10*T(16,300);skin=ss(-.10,.02,m);edge=np.exp(-((m+.03)/.05)**2)
    c=mix(A(.200,.150,.105),A(.275,.235,.190),ss(-1,1,tfbm(H,W,5,6,rng,5))[...,None]);c=mix(c,A(.110,.072,.045),(ss(.2,1.3,tfbm(H,W,9,11,rng,5))*.7)[...,None])*np.exp(.10*T(6,300)+.07*T(60,130))[...,None];c=mix(c,A(.055,.040,.030),(ss(1.0,2.0,np.abs(T(90,170))*ss(-.2,.8,T(5,7)))*.8)[...,None])
    cr=np.exp(-(T(3,46)/.05)**2)*ss(.0,.7,T(4,20));c*=(1-.75*cr)[...,None];col=mix(felt,c,skin[...,None])*(1-.35*edge)[...,None];wr=.5*T(8,240)+.3*T(24,110)
    save_rgb('huskskin.jpg',np.clip(col,.006,.8));save_gray('huskskin_relief.jpg',np.clip(.5+mix(.16*st,.05*wr-.22*cr,skin),0,1));save_rgb('huskfelt.jpg',np.clip(felt,.006,.8));save_gray('huskfelt_relief.jpg',np.clip(.5+.17*st,0,1))
    return dict(skin=skin.astype(np.float32),st=st.astype(np.float32),cr=cr.astype(np.float32),wr=wr.astype(np.float32))
MATS_H=['huskskin','huskfelt','fibre','fibrepale']
def materials():
    for n in('huskskin','huskfelt'):mat(n,'bark',(.17,.12,.08) if n=='huskskin' else (.15,.095,.055),rough=.95,spec=.15,dust=.4,tex=dict(color=n+'.jpg',bump=n+'_relief.jpg',scale=(1,1)))
    mat('fibre','cloth',(.135,.082,.045),rough=.9,spec=.2,two=True);mat('fibrepale','cloth',(.265,.180,.105),rough=.9,spec=.2,two=True)
def pick(a,v,u):H,W=a.shape;return a[np.clip((v*H).astype(int),0,H-1),(u*W).astype(int)%W]
def gridnormals(P,wrap):
    d=np.gradient(P,axis=0);e=(np.roll(P,-1,1)-np.roll(P,1,1)) if wrap else np.gradient(P,axis=1);return nrm(np.cross(d,e))
def comb(g,P,Nn,wrap,i0,b0,di,db,ln,rng,loose=.08,h=.0004,t=(.00010,.00028),up=.35):
    """M fibres that start at rows i0, columns b0 of the body P, run di rows and db columns; ln their length in metres (for the loose ends)"""
    M=len(i0);s=11;le=np.minimum(ln,.026);x=np.linspace(0,1,s)[None];n,K=P.shape[:2];wob=rng.normal(0,1,(M,3));I=np.clip(i0[:,None]+di[:,None]*x,0,n-1.001);B=b0[:,None]+db[:,None]*x+(wob[:,:1]*np.sin(x*5+wob[:,1:2]*3))*K*.006;B=B%K if wrap else np.clip(B,0,K-1.001)
    def bil(A):
        i,b=np.floor(I).astype(int),np.floor(B).astype(int);p,q=(I-i)[...,None],(B-b)[...,None];b1=(b+1)%K if wrap else np.minimum(b+1,K-1);i1=np.minimum(i+1,n-1);return (A[i,b]*(1-p)+A[i1,b]*p)*(1-q)+(A[i,b1]*(1-p)+A[i1,b1]*p)*q
    c=bil(P);N=nrm(bil(Nn));f=rng.random(M)<loose;q0=rng.uniform(.25,.8,M);y=np.clip((x-q0[:,None])/(1-q0[:,None]),0,1)*f[:,None]
    lift=(h*rng.uniform(.3,2.2,M))[:,None]*(1-.6*x)+le[:,None]*up*(rng.random(M)**1.8*1.5+.12)[:,None]*y**1.5;cu=rng.uniform(3,9,(M,1));c=c+N*lift[...,None]+(rng.normal(0,.45,(M,1,3))*(le[:,None]*y**2)[...,None])+rng.normal(0,.16,(M,1,3))*(le[:,None]*y*np.sin(y*cu))[...,None]+rng.normal(0,.16,(M,1,3))*(le[:,None]*y*(1-np.cos(y*cu)))[...,None];c[...,1]=np.maximum(c[...,1],.0012+.002*rng.random((M,1)))   # (they lie down on the sand)
    d=nrm(np.gradient(c,axis=1));w=nrm(np.cross(d,N)+rng.normal(0,.35,(M,1,3)))*(rng.uniform(*t,M)[:,None]*np.interp(x[0],[0,.1,.7,1],[.5,1,.9,.25])[None])[...,None];V=np.stack([c-w,c+w],2).reshape(-1,3);b=np.arange(M)[:,None]*2*s+np.arange(s-1)[None]*2
    pale=np.repeat((rng.random(M)<.38)[:,None],s-1,1).ravel();g.add(V,np.stack([b,b+1,b+3,b+2],-1).reshape(-1,4),m=np.where(pale,3,2))
def nutdry(rng,F):
    """whole, lying on its side; shrunk along three soft ridges, the skin a leathery sheet a good millimetre thick over the fibre"""
    n,k=230,420;f=np.linspace(.0,PI,n)[:,None];a=(np.arange(k)/k*TA)[None];z=(1-np.cos(f))/2;prof=np.sin(f)**.82*(1+.11*np.cos(f+.3));u=np.repeat(a/TA,n,0);v=np.repeat(z,k,1);sk=pick(F['skin'],v,u);st=pick(F['st'],v,u);cr=pick(F['cr'],v,u);wr=pick(F['wr'],v,u);sn=np.sin(f)**.5
    xyz=np.stack([np.cos(a)*1.5+0*f,np.sin(a)*1.5+0*f,z*3+0*a],-1);R=.092*prof*(1+.055*np.cos(3*a+.4)*np.sin(f)+.030*fbm3(xyz,3,4))+(sk*(.0016+.0004*wr-.0011*cr)+(1-sk)*(.0010*st+.0012*fbm3(xyz*np.array([5,5,1.2]),8,3)))*sn
    ax=nrm(np.array([1,.07,.25]));q=nrm(np.cross(ax,(.05,1,.1)));b=np.cross(ax,q);P=((z-.5)*.262)[...,None]*ax+(R*np.cos(a+1.55))[...,None]*q+(R*np.sin(a+1.55))[...,None]*b;P[...,1]-=P[...,1].min()+.004
    g=Geo();Fc=grid(n,k);j=np.tile(np.arange(k),n-1);i=np.repeat(np.arange(n-1),k);zz=z[:,0];uvc=np.stack([np.stack([j/k,zz[i]],-1),np.stack([(j+1)/k,zz[i]],-1),np.stack([(j+1)/k,zz[i+1]],-1),np.stack([j/k,zz[i+1]],-1)],1);N=gridnormals(P,True);ctr=P.mean((0,1))
    if np.median(np.sum(N*(P-ctr),-1))<0:N=-N
    Q=P.reshape(-1,3);c=np.cross(Q[Fc[:,1]]-Q[Fc[:,0]],Q[Fc[:,3]]-Q[Fc[:,0]])
    if np.median(np.sum(c*(Q[Fc[:,0]]-ctr),-1))<0:Fc=Fc[:,::-1];uvc=uvc[:,::-1]
    g.add(Q,Fc,uvc=uvc,m=0);M=16000;i0=rng.uniform(4,n-5,M);b0=rng.uniform(0,k,M);bare=pick(F['skin'],zz[i0.astype(int)],b0/k)<.5;i0,b0=i0[bare],b0[bare];M=len(i0);di=rng.choice([-1,1],M)*rng.uniform(12,55,M);comb(g,P,N,True,i0,b0,di,rng.normal(0,7,M),np.abs(di)/n*.27,rng,.10)
    M=420;i0=rng.uniform(1,7,M);comb(g,P,N,True,i0,rng.uniform(0,k,M),-i0*.9,rng.normal(0,9,M),rng.uniform(.012,.045,M),rng,.7,up=.8)      # the tuft where the stalk was
    # shreds of skin that lift at the torn edge
    o=g.obj('nutdry',MATS_H);return o
def husk(rng,F):
    """half of a split husk, hollow side up. One grid: the outside from rim to rim, over the split wood of the rim, through the hollow and back"""
    n=190;k,rm,ki=150,34,110;f=np.linspace(0,PI,n);Ro=.101*np.sin(f)**.80*(1+.09*np.cos(f));zi=np.clip((f/PI*1.36-.18),0,1)*PI;Ri=.064*np.sin(zi)**.7;x=-(np.cos(f))*.136;X=x[:,None];a=np.linspace(PI,TA,k)[None];nz=lambda A,B,s,e:fbm3(np.stack([A+0*B,B+0*A,0*A+0*B+s],-1),e,4)
    uo=.36+(np.linspace(0,1,k)[None]-.5)*.46;vo=np.repeat(((1-np.cos(f))/2)[:,None],k,1);uo=np.repeat(uo,n,0);sk=pick(F['skin'],vo,uo);st=pick(F['st'],vo,uo);cr=pick(F['cr'],vo,uo);wr=pick(F['wr'],vo,uo)
    ro=Ro[:,None]*(1+.035*nz(X*14,a*2,1,3)+.03*np.cos(3*a+1))+(sk*(.0016+.0004*wr-.0011*cr)+(1-sk)*.0010*st)*np.sin(f)[:,None]**.5;o=np.stack([np.cos(a)*ro,np.sin(a)*ro*.92],-1)
    rt=np.linspace(0,1,rm+2)[1:-1][None];rag=lambda s:.0065*nz(X*30,rt*3+s,s,4)+.0022*nz(X*9,rt*60,s+2,5)-.008*np.sin(rt*PI)*(.6+.4*nz(X*12,rt*0,s+4,2));yo=o[:,-1],o[:,0]
    fa=np.sin(f)[:,None]**.6;r1=np.stack([mix(yo[0][:,:1],Ri[:,None],rt),mix(yo[0][:,1:],0*X,rt)+rag(3)*fa],-1);b=np.linspace(TA,PI,ki)[None];ri=Ri[:,None]*(1+.05*nz(X*30,b*5,9,6)+.02*nz(X*8,b*40,10,7));i_=np.stack([np.cos(b)*ri,np.sin(b)*ri*.92],-1);r2=np.stack([-mix(Ri[:,None],-yo[1][:,:1],rt),mix(0*X,yo[1][:,1:],rt)+rag(11)*fa],-1)
    c=np.concatenate([o,r1,i_,r2],1);K=c.shape[1];P=np.stack([np.repeat(X,K,1),c[...,1],c[...,0]],-1)@rotm((.12,.5,.20)).T;P[...,1]-=P[...,1].min()+.004;g=Geo();Fc=grid(n,K);j=Fc[:,0]%K;N=gridnormals(P,True)
    top=np.array([0,1.,0])
    if np.median(np.sum(N[20:-20,k//3:2*k//3]*top,-1))>0:N=-N      # the outside looks down
    Q=P.reshape(-1,3);cc=np.cross(Q[Fc[:,1]]-Q[Fc[:,0]],Q[Fc[:,3]]-Q[Fc[:,0]]);w=(j>k//3)&(j<2*k//3)
    uv_o=np.concatenate([uo,.2+.12*np.repeat(np.arange(rm+ki+rm)[None]/90,n,0)*3],1);uvc=np.stack([np.stack([uv_o.ravel()[Fc[:,h]],np.repeat(vo[:,:1],K,1).ravel()[Fc[:,h]]],-1) for h in range(4)],1);la=j==K-1;uvc[la]=uvc[la][:, :]*0+np.array([.3,.5]);uvc[(j==k-1)]=uvc[(j==k-1)]*np.array([0,1])+np.array([.59,0]);mm=np.where(j<k-1,0,1)
    if np.median(np.sum(cc[w]*top,-1))>0:Fc=Fc[:,::-1];uvc=uvc[:,::-1]
    g.add(Q,Fc,uvc=uvc,m=mm);L=.27
    def lay(M,b0,b1,dr,lo,up,ln=(12,60)):i0=rng.uniform(4,n-5,M);di=rng.choice([-1,1],M)*rng.uniform(*ln,M);comb(g,P,N,True,i0,rng.uniform(b0,b1,M),di,rng.normal(0,dr,M),np.abs(di)/n*L,rng,lo,up=up)
    lay(5200,k-2,k+rm+2,2.5,.13,.45);lay(5200,K-rm-2,K+1,2.5,.13,.45);lay(4200,k+rm,K-rm,9,.05,.3,(8,34));lay(420,k-9,k+3,3,.6,.7);lay(420,-3,9,3,.6,.7)
    return g.obj('husk',MATS_H)
def fields():
    """the masks of the skin picture, made once and kept"""
    f=f'{OUT}/huskmask.npz'
    if os.path.exists(f) and os.path.exists(f'{OUT}/huskskin.jpg'):return dict(np.load(f))
    F=pictures(np.random.default_rng(31));np.savez(f,**F);return F
def burst(rng,lod=1.):
    """the nut a young palm grows from: dry, lying on its side half sunk in the sand, its upper side split along its length where the shoot pushed out; the split gapes round the shoot (which stands at the origin), its lips
       are torn skin over fibre, turned up and dried; finer splits run from it. The body is a skin with a deep groove: nothing is cut open, so nothing can be seen through"""
    F=fields();far=lod>=2;n,k=(230,460) if not far else (26,40);f=np.linspace(0,PI,n)[:,None]
    # the corners of a ring stand closer together at the split (a=0 is up)
    t=np.arange(k)/k;a=(TA*t-.62*np.sin(TA*t)*(1.4 if not far else 1.))[None];z=(1-np.cos(f))/2;prof=np.sin(f)**.80*(1+.10*np.cos(f+.3));sn=np.sin(f)**.5;u=np.repeat(((a/TA)+.36)%1,n,0);v=np.repeat(z,k,1);sk=pick(F['skin'],v,u);st=pick(F['st'],v,u);cr=pick(F['cr'],v,u);wr=pick(F['wr'],v,u)
    d=(a+PI)%TA-PI;xyz=p3(np.cos(a)*1.5,np.sin(a)*1.5,z*3);R=.090*prof*(1+.060*np.cos(3*a+2.2)*np.sin(f)+.032*fbm3(xyz,41,4))+(sk*(.0018+.0004*wr-.0011*cr)+(1-sk)*(.0010*st+.0012*fbm3(xyz*np.array([5,5,1.2]),48,3)))*sn
    zc=.60;x=(z-zc)*.262;rag=noise3(p3(z*24,np.sign(d)*3.,2),51)*.5+noise3(p3(z*70,np.sign(d)*3.,3),52)*.35+noise3(p3(z*9,np.sign(d)*3.,4),53)*.6
    # half its width in metres: widest at the shoot, running out to a hair both ways
    w=(.030*np.exp(-(x/.034)**2)+.013*np.exp(-(np.abs(x-.004)/.070)**3)+.0004)*(1+.30*rag)*ss(.02,.10,z)*ss(.985,.93,z);y=d*R;e=(np.abs(y)-w)/.0035;in_=1-ss(-1.6,.15,e);deep=np.minimum(.052,.006+w*1.55);floor_=deep*(1-.35*(np.abs(y)/np.maximum(w,1e-4)).clip(0,1)**2)*(1+.18*st)
    lip=np.exp(-np.clip(e,0,None)/2.6)*(e>0)*(.0065*ss(0,.012,w))*(.45+.8*rag.clip(-.6,1));R=R-in_*floor_+lip+in_*.0012*st
    for q,(z0,a0,l,m) in enumerate(((.30,.55,.16,.0022),(.78,-.7,.12,.0018),(.45,-1.35,.20,.0016),(.55,1.3,.17,.0020),(.18,-.35,.10,.0016))):   # finer splits
        yy=(d-a0-.06*noise3(p3(z*20,q,0),60))*R;ww=m*np.clip(1-((z-z0)/l)**2,0,None)**.7;c=np.clip(1-np.abs(yy)/np.maximum(ww,1e-5),0,1)*(ww>2e-4);R=R-c**.6*.011*sn;in_=np.maximum(in_,(c>.05)*.8)
    ax=nrm(np.array([.93,.10,.36]));up=nrm(np.array([0,1,0])-ax*ax[1]);b=np.cross(ax,up);P=((z-zc)*.262)[...,None]*ax+(R*np.cos(a))[...,None]*up+(R*np.sin(a))[...,None]*b;P[...,1]+=.012
    g=Geo();Fc=grid(n,k);j=np.tile(np.arange(k),n-1);i=np.repeat(np.arange(n-1),k);N=gridnormals(P,True);ctr=P.mean((0,1))
    if np.median(np.sum(N*(P-ctr),-1))<0:N=-N
    uu=np.append(a[0]/TA,a[0,0]/TA+1)+.36;zz=z[:,0];uvc=np.stack([p3(uu[j],zz[i]),p3(uu[j+1],zz[i]),p3(uu[j+1],zz[i+1]),p3(uu[j],zz[i+1])],1);Q=P.reshape(-1,3);c=np.cross(Q[Fc[:,1]]-Q[Fc[:,0]],Q[Fc[:,3]]-Q[Fc[:,0]])
    if np.median(np.sum(c*(Q[Fc[:,0]]-ctr),-1))<0:Fc=Fc[:,::-1];uvc=uvc[:,::-1]
    torn=in_.ravel()[Fc[:,0]]>.35;g.add(Q,Fc,uvc=uvc,m=np.where(torn,1,0),ao=1-.72*in_)
    if not far:
        def lay(sel,M,dr,ln,lo,up_,**kw):
            I,B=np.nonzero(sel);q=rng.integers(0,len(I),M);i0=np.clip(I[q]+rng.random(M),2,n-3);di=rng.choice([-1,1],M)*rng.uniform(*ln,M);comb(g,P,N,True,i0,B[q]+rng.random(M),di,rng.normal(0,dr,M),np.abs(di)/n*.27,rng,lo,up=up_,**kw)
        lay(in_>.5,5200,5,(8,40),.12,.35);lay((e>-1.2)&(e<.9)&(w>.002),1500,26,(3,16),.75,.9);bare=(sk<.5)&(in_<.2);lay(bare,7000,7,(12,55),.08,.35);M=320;i0=rng.uniform(1,7,M);comb(g,P,N,True,i0,rng.uniform(0,k,M),-i0*.9,rng.normal(0,9,M),rng.uniform(.012,.045,M),rng,.7,up=.8)
    return g.obj('burst',MATS_H)
if __name__=='__main__':
    t=time.time();new();F=fields();materials();A=nutdry(np.random.default_rng(32),F);B=husk(np.random.default_rng(33),F);print([bbox(o) for o in(A,B)],[sum(len(p.vertices)-2 for p in o.data.polygons) for o in(A,B)],time.time()-t);A.location=G2B((-.17,0,0)).tolist();B.location=G2B((.17,0,.03)).tolist();splat('_s_husks',[A,B],(.05,.50,.62),(0,.06,0),44,1200,760,n=1.4e7,expo=3.4)
