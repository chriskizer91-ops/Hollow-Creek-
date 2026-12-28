"""MANGROVE: one small tree for the muddy shore, 3.1 m tall, on arching stilt roots. Foot at the origin (the mud's surface), roots go .2 m below it.
   uv of the leaves: (strip+.5+c/2)/8, v 0 foot .. 1 tip. Each spray of leaves is a piece with a number (info: its place, from which it nods); wood and roots stand still."""
from common import *
from strokes import *
from ends import Body,graft
MATS_M=['mang_bark','mang_twig','mang_leaf','mang_yellow','mang_bud','propagule','barnacle','mang_wet','oyster']
WET=.36          # up to here the tide climbs; the picture of the wet wood begins .2 m under the mud (v=0) and is the dry one's twin above WET
def pictures(rng):
    H,W=1024,256
    for kind in('leaf','yellow'):
        C=[]
        for i in range(8):
            r=np.random.default_rng(rng.integers(1<<30));v=((np.arange(H)+.5)/H)[:,None];c=((np.arange(W)+.5)/W*2-1)[None];a=np.abs(c);soft=tfbm(H,W,4,3,r,4);t=r.random()
            b=mix(np.array([.040,.070,.018]),np.array([.075,.105,.026]),t) if kind=='leaf' else mix(np.array([.36,.28,.040]),np.array([.30,.17,.040]),t);vein=np.abs(((v*13-a*2.6+.15*tile(H,W,3,3,r))%1)*2-1);ve=ss(.90,1.,vein)*(1-ss(.75,.95,a));mid=np.exp(-(a/.035)**2)
            col=b*np.exp(.16*soft+.05*tile(H,W,60,40,r))[...,None];col=mix(col,b*1.7+np.array([.03,.03,.005]),(ve*.35)[...,None]);col=mix(col,np.array([.20,.22,.07]),(mid*.75)[...,None]);col=mix(col,b*np.array([1.7,1.5,.9]),(ss(.93,1,a)*.5)[...,None])
            for _ in range(int(r.integers(5,30) if kind=='leaf' else 60)):
                y,x,s=r.uniform(0,H),r.uniform(0,W),r.uniform(2,7)*(1+3*(r.random()<.07));y0,y1,x0,x1=int(max(0,y-2*s)),int(min(H,y+2*s+1)),int(max(0,x-s)),int(min(W,x+s+1));Y,X=np.mgrid[y0:y1,x0:x1];d=np.sqrt(((Y-y)/1.6)**2+(X-x)**2)/s*1.6;col[y0:y1,x0:x1]=mix(col[y0:y1,x0:x1],np.array([.065,.040,.020]),((1-ss(.6,1.1,d))*.8)[...,None])
            tip=ss(.95,1.0,v+.05*a+.02*soft)*r.random();col=mix(col,np.array([.12,.07,.035]),tip[...,None]);C.append(np.clip(col,.005,.8))
        save_rgb(f'mang_{kind}.jpg',np.concatenate(C,1))
    # the bark, 1 m x .28 m, repeating both ways: grey brown, smooth, set with raised pores, rings and short cross cracks, fine splits, pale lichen
    H,W=4096,1024;d=1/H;A=np.array;T=lambda y,x:tile(H,W,y,x,rng,True);soft=T(7,3)*.6+T(17,7)*.4;mid=T(50,16)*.6+T(120,40)*.4;fi=T(380,110)*.6+T(900,260)*.5;st=T(16,170)*.6+T(40,330)*.5
    o=newout(H,W);cracks(H,W,d,rng,420,(.006,.055),(.0002,.0011),o,flat=True,amps=((.02,.0022),(.006,.0009),(.002,.0004)),slant=.05);o2=newout(H,W);cracks(H,W,d,rng,520,(.006,.07),(.00015,.0008),o2,wrapy=True);ring=np.exp(-(T(26,2)/.055)**2)*.7+np.exp(-(T(60,5)/.05)**2)*.3*ss(0,.6,T(12,6))
    d1,d2,r=cells(H,W,110,30,rng);po=(r<.55)*(1-ss(.13,.24,d1+.05*fi));sl=(r<.55)*(1-ss(.03,.07,d1));d3,_,r3=cells(H,W,260,72,rng);po2=(r3<.4)*(1-ss(.12,.26,d3+.05*fi));k=np.clip(o['k']+.8*o2['k'],0,1);m,q=patches(H,W,d,rng,46,(.004,.022),.4,True)
    c=mix(A([.150,.118,.090]),A([.235,.205,.168]),np.clip(.5+.55*soft+.3*mid,0,1)[...,None])*np.exp(.13*fi+.10*st)[...,None];c=mix(c,A([.120,.070,.042]),(ss(.2,1.,T(20,9)*.7+.4*mid)*.55)[...,None]);c=mix(c,A([.265,.205,.140])*np.exp(.15*fi)[...,None],(np.clip(po+.8*po2,0,1)*.75)[...,None]);c*=(1-.7*sl)[...,None]*(1-.35*ring)[...,None];c=mix(c,mix(A([.33,.34,.28]),A([.40,.40,.34]),(q>.5)[...,None])*np.exp(.2*fi)[...,None],(m*.62)[...,None]);c*=(1-.82*k)[...,None];c=np.clip(c*.82,.008,.8)
    h=.00055*po+.0003*po2-.0003*sl-.00065*ring+.0005*mid+.0011*soft-.8*np.minimum(o['d']+o2['d'],.0014)+.0002*m;fine=.5+.085*fi+.05*st+.10*po+.08*po2-.13*sl-.10*ring-.35*k+.05*o['e'];save_rgb('mang_bark.jpg',c,90);save_gray('mang_bark_relief.jpg',fine,88);np.savez(f'{OUT}/mang_bark.npz',L=low(h.astype(F32),2)[::4,::4])
    # the same wood where the tide wets it: dark, green with slime, mud at its foot, a line of salt where it dries
    y=((np.arange(H)+.5)/H-.2)[:,None]+.030*soft+.012*mid;w=1-ss(.24,.335,y);sli=np.exp(-((y-.13)/.10)**2)*np.clip(.55+.6*mid+.3*fi,0,1);mu=1-ss(-.01,.055,y+.02*mid);cw=c*(1-.76*w)[...,None];cw=mix(cw,A([.030,.042,.012])*np.exp(.35*fi)[...,None],(sli*.72)[...,None]);cw=mix(cw,A([.085,.074,.058])*np.exp(.16*fi+.1*mid)[...,None],(mu*.85)[...,None]);sa=np.exp(-((y-.318)/.013)**2)*np.clip(.5+.7*mid+.4*fi,0,1);cw=mix(cw,A([.44,.42,.38]),(sa*.30)[...,None]);rows=y[:,0:1]*0+((np.arange(H)+.5)/H-.2)[:,None];keep_=ss(.33,.36,rows);cw=cw*(1-keep_)[...,None]+c*keep_[...,None];save_rgb('mang_wet.jpg',np.clip(cw,.005,.8),90);save_gray('mang_wet_relief.jpg',fine+.10*(sli+mu)*fi*(1-keep_),88)
    # the oyster's shell: v from the beak to the edge: thin leaves lying over each other, grey, violet and chalk
    H=W=768;v=((np.arange(H)+.5)/H)[:,None]+.05*tile(H,W,5,7,rng)+.018*tile(H,W,14,26,rng);l=(v*13)%1.;own=tile(H,W,13,8,rng);n=tfbm(H,W,8,8,rng,5);c=mix(A([.20,.18,.165]),A([.46,.43,.38]),np.clip(l*.7+.35*n+.25*own,0,1)[...,None]);c=mix(c,A([.17,.105,.13]),(ss(.1,.9,own+.5*n)*.5)[...,None]);c=mix(c,A([.050,.058,.022]),(ss(.15,.9,n-.3*own)*.55)[...,None])*np.exp(.15*tile(H,W,160,190,rng))[...,None];c*=(1-.6*np.exp(-(np.minimum(l,1-l)/.06)**2))[...,None];save_rgb('oyster.jpg',np.clip(c,.01,.8),90);save_gray('oyster_relief.jpg',np.clip(.4+.3*l+.05*n,0,1),88)
def materials():
    mat('mang_bark','bark',(.19,.155,.12),rough=.85,spec=.3,dust=.5,tex=dict(color='mang_bark.jpg',bump='mang_bark_relief.jpg',scale=(1,1)));mat('mang_twig','bark',(.085,.062,.032),rough=.7,spec=.35,bump=dict(type='grain',size=.0015,depth=.0002))
    leafy('mang_leaf',kind='leaf',color=(.058,.090,.024),rough=.28,spec=.55,coat=.25,coatRough=.25,thin=.35,two=True,dust=.4,through=(1.7,1.6,.6),tex=dict(color='mang_leaf.jpg',scale=(1,1)));leafy('mang_yellow',kind='leaf',color=(.33,.23,.04),rough=.4,spec=.5,thin=.45,two=True,dust=.4,tex=dict(color='mang_yellow.jpg',scale=(1,1)))
    mat('mang_bud','leaf',(.24,.13,.05),rough=.4,spec=.5);mat('propagule','leaf',(.10,.115,.035),rough=.5,spec=.45,bump=dict(type='grain',size=.003,depth=.0004));mat('barnacle','stone',(.40,.375,.33),rough=.85);T=lambda n:dict(color=n+'.jpg',bump=n+'_relief.jpg',scale=(1,1));mat('mang_wet','bark',(.07,.062,.04),rough=.45,spec=.5,dust=.2,tex=T('mang_wet'));mat('oyster','stone',(.26,.235,.21),rough=.7,spec=.4,dust=.3,two=True,tex=T('oyster'))
LR=np.array([0,.03,.08,.16,.27,.40,.53,.66,.78,.88,.95,.985,1.])
def leaf(g,p,d,up,ln,w,rng,m):
    """one thick leaf, 13 rows of 7 corners, with its red stalk"""
    d=nrm(d);n=nrm(up-d*np.dot(up,d));b=np.cross(d,n);cu=rng.uniform(.15,.9);st=.018*rng.uniform(.8,1.3);a=LR*cu-.12;c=p+d*st+np.cumsum(np.concatenate([[[0,0,0]],(np.diff(LR)*ln)[:,None]*(d*np.cos(a[1:,None])-n*np.sin(a[1:,None]))]),0);nn=n*np.cos(a)[:,None]+d*np.sin(a)[:,None]
    pr=np.sin(np.clip(LR,0,1)**.82*PI)**.80*np.interp(LR,[0,.5,1],[1,1,.9]);pr[0]=.03;pr[-1]=.02;cs=np.array([-1,-.66,-.25,0,.25,.66,1]);wv=.05*np.sin(LR*11+rng.uniform(0,6));V=np.zeros((13,7,3));fo=rng.uniform(.16,.42)
    for h,q in enumerate(cs):V[:,h]=c+(q*w*pr*math.cos(fo))[:,None]*b+(np.abs(q)**1.2*w*pr*(math.sin(fo)+np.sign(q)*wv*np.abs(q)))[:,None]*nn
    s=rng.integers(0,8);U=np.broadcast_to((s+.5+cs*.5)/8,(13,7));i=np.arange(12)[:,None]*7+np.arange(6)[None];g.add(V.reshape(-1,3),np.stack([i,i+1,i+8,i+7],-1).reshape(-1,4),uv=np.stack([U,np.broadcast_to(LR[:,None],(13,7))],-1).reshape(-1,2),m=m)
    tube(g,curve([p-d*.002,p+d*st*.5-n*.001,p+d*(st+.004)],5),[.0024,.0019,.0018,.0017,.0012],6,m=4,caps=(False,True))
class Wood:
    """all the wood in one Geo; every limb is a skin of its own that flows out of the one it grows on"""
    def __init__(k,g,rng):k.g=g;k.rng=rng;k.L=np.load(f'{OUT}/mang_bark.npz')['L'];k.all=[]
    def add(k,c,R,on=None,hollow_=None,tip=False,step=.0055,cor=.0030,least=32,wild=.25):
        """c its line, R its radius there; on: the Body it grows on (c starts inside it). tip: a round end. Gives its Body"""
        rng=k.rng;c=np.asarray(c);s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]);n=max(14,int(s[-1]/step));S=np.linspace(0,s[-1],n);R=np.interp(S,s,R);c=np.stack([np.interp(S,s,c[:,i]) for i in range(3)],1)
        for _ in range(2):c[1:-1]=c[1:-1]*.5+(c[:-2]+c[2:])*.25
        K=int(np.clip(TA*R.max()/cor,least,120))//2*2;T,N,B=frames(c,(1,.1,.2));a=np.arange(K)/K*TA;tri=np.abs((np.arange(K)/K*2+1)%2-1)*.5;u0=rng.random();C=TA*float(np.median(R));sd=int(rng.integers(1<<20))
        dry=c[:,1]>=WET;x=int(np.nonzero(dry)[0].max())+1 if dry.any() else 0;x=x if x<n else None
        if x is None:v=rng.random()+S
        else:sx=S[min(x,n-1)] if x else 0;v=np.where(np.arange(n)<x,(WET+.2)+(sx-S),np.minimum(c[:,1]+.2,WET+.2))
        u=u0+tri[None]*C/.28*np.ones((n,1));vv=np.repeat(v[:,None],K,1);h=bil(k.L,(vv%1)*len(k.L),(u%1)*k.L.shape[1],True)*np.clip(R[:,None]/.012,.35,1.15);q=p3(np.cos(a)[None]*1.3,np.sin(a)[None]*1.3,S[:,None]*7+sd%99);r=R[:,None]*(1+.060*noise3(q,sd)+.035*noise3(q*[2.4,2.4,3.1],sd+1)+.03*np.cos(2*a+S[:,None]*4+sd)[...]*1)+h
        if tip:d=(s[-1]-S)/(R[-1]*1.6);r=r*np.sqrt(np.clip(1-(1-np.clip(d,0,1))**2,.0004,1))[:,None]
        V=c[:,None]+(np.cos(a)[None]*r)[...,None]*N[:,None]+(np.sin(a)[None]*r)[...,None]*B[:,None];b=Body(V,c);uv=p3(u,vv);W=V;ao=np.clip(1+h/.0016,.5,1)
        if on is not None:
            W,f,l,fA=graft(V,on,hollow_ or float(R[0])*.95,14,.0004,wild,sd);j=np.arange(K)[None];i=np.minimum(f.astype(int),n-2);w=f-i;L_=lambda A:A[i,j]*(1-w)+A[i+1,j]*w;iA=np.minimum(fA.astype(int),n-1);sg=np.sign(v[1]-v[0]+1e-9);vv=np.where(l>0,vv[iA,np.arange(K)][None]-sg*l,L_(vv));u=np.repeat(u[:1],len(W),0);uv=p3(u,vv);ao=ao[i,j]*(1-.45*np.exp(-np.arange(len(W))/3.5))[:,None]
        y=W[...,1].mean(1);y=(y[1:]+y[:-1])/2;m=np.where(y<WET+.0,7,0);F=grid(len(W),K);a1=W.reshape(-1,3);z=len(W)//2;o=np.cross(W[z,1]-W[z,0],W[z+1,0]-W[z,0])@(W[z,0]-W[z].mean(0));F=F if o>0 else F[:,::-1]
        k.g.add(a1,F,uv=uv.reshape(-1,2),m=np.repeat(m,K),N=wrapn(W,o>0),ao=ao);k.all.append((V,c,R));return b
def wrapn(V,good):
    a=np.gradient(V,axis=0);b=np.roll(V,-1,1)-np.roll(V,1,1);n=nrm(np.cross(b,a));return (n if good else -n).reshape(-1,3)
def crowd(W,g,rng):
    """barnacles and oysters where the tide stands longest, crowded, of every size; a few strays above"""
    from mathutils.kdtree import KDTree
    Q=[];N=[];A=[]
    for V,c,R in W.all:
        k=(c[:,1]>-.015)&(c[:,1]<WET)
        if k.sum()<3 or R.max()<.006:continue
        v=V[k];o=nrm(v-c[k][:,None]);Q.append(v.reshape(-1,3));N.append(o.reshape(-1,3));A.append(np.repeat(TA*R[k],v.shape[1]))
    Q,N,A=[np.concatenate(a) for a in(Q,N,A)];y=Q[:,1];de=np.exp(-np.abs((y-.13)/.105)**2.4)*np.clip(.25+1.5*noise3(Q*22,5)+.8*noise3(Q*60,6),0,1.6)+.004;p=de*A;p/=p.sum();M=5200;i=rng.choice(len(Q),M,p=p);sz=.0011*np.exp(rng.exponential(.62,M)).clip(1,6.5);oy=rng.random(M)<.030*np.exp(-((y[i]-.12)/.08)**2)*2.;sz=np.where(oy,rng.uniform(.0095,.024,M)*(1-.3*rng.random(M)),sz);o=np.argsort(-sz);i,sz,oy=i[o],sz[o],oy[o];kept=[];kd=KDTree(M);P=Q[i]
    [kd.insert(q,j) for j,q in enumerate(P)];kd.balance();dead=np.zeros(M,bool)
    for j in range(M):
        if dead[j]:continue
        kept.append(j)
        for _,h,d in kd.find_range(P[j],sz[j]*(.75 if oy[j] else 1.9)+.004):
            if h!=j and not dead[h] and h>j and d<(sz[j]*(.55 if oy[j] else .95)+sz[h]*.95):dead[h]=True
    for j in kept:
        n=N[i[j]];b1=nrm(np.cross(n,(.2,.9,.3)));b2=np.cross(n,b1);s=sz[j]
        if oy[j]:oyster(g,P[j]-n*.002,n,s,rng);continue
        K=20 if s>.0036 else 14 if s>.002 else 9;a=np.arange(K)/K*TA;ph=rng.uniform(0,6);gr=1-.10*np.abs(np.cos(3*a+ph))**8;ri=1+.05*np.cos(a*K/2);el=1+.16*np.cos(a+ph);hh=s*rng.uniform(.65,1.25);lean=(b1*rng.normal(0,.18)+b2*rng.normal(0,.18))*hh;rr=((1.12,-.12,1),(1.0,.10,1),(.84,.45,1),(.66,.80,1),(.56,.93,.6),(.46,.86,.4),(.34,.45,.3),(.16,.40,0),(.01,.47,0))
        if s<.002:rr=(rr[0],rr[2],rr[4],rr[6],rr[8])
        jag=1+.10*noise3(p3(np.cos(a)*2,np.sin(a)*2,0*a+j),7);V=np.stack([P[j]+n*z*hh*(jag if 3<=q<=5 else 1)[...,None] if False else P[j]+(n[None]*(z*hh*(jag if .7<z else np.ones(K)))[:,None])+lean*max(z,0)+((np.cos(a)*r*s*el*(1+(gr*ri-1)*w))[:,None]*b1+(np.sin(a)*r*s*el*(1+(gr*ri-1)*w))[:,None]*b2) for q,(r,z,w) in enumerate(rr)]);dk=[1,1,1,1,.95,.7,.35,.4,.45] if len(rr)==9 else [1,1,.95,.35,.45];F=grid(len(rr),K);g.add(V.reshape(-1,3),F,m=6,ao=np.repeat(np.array(dk),K))
    return len(kept),int(oy[kept].sum())
def oyster(g,p,n,s,rng):
    """two rough valves, the upper one flatter, the edge in waves, a little open; the hinge end grown onto the wood"""
    a0=rng.uniform(0,TA);b1=nrm(np.cross(n,(.2,.9,.3)));b2=np.cross(n,b1);f=b1*math.cos(a0)+b2*math.sin(a0);ti=rng.uniform(.12,.62);z=nrm(n*math.cos(ti)-f*math.sin(ti)*1.);f=nrm(f*math.cos(ti)+n*math.sin(ti));x=np.cross(z,f);K,R=36,11;a=np.arange(K)/K*TA;sd=rng.uniform(0,99);out=(1+.16*noise3(p3(np.cos(a)*1.5,np.sin(a)*1.5,0*a+sd),3)+.05*noise3(p3(np.cos(a)*4,np.sin(a)*4,0*a+sd),4));X=np.sin(a)*.62*out;Y=(1-np.cos(a))*.80*out;t=np.linspace(0,1,R)[:,None];st=.5*((t*7)%1.)
    for h in(0,1):
        w=.045*np.sin(a*6+sd)*t**3+.025*np.sin(a*13+sd)*t**4;up=(.26*np.sin(np.clip(t*1.05,0,1)*PI*.92)**.8*(1-.35*h)+.035*st)*(1 if h else -1)+w+(.10*t*(Y[None]/1.6) if h else 0)+.02*noise3(p3(X[None]*t*5,Y[None]*t*5,sd+h),5);V=p+s*((X[None]*t)[...,None]*x+((Y[None]-.35)*t+.35*t*0+.06)[...,None]*f+(up+.10)[...,None]*z);F=grid(R,K);F=F[:,::-1] if h else F;g.add(V.reshape(-1,3),F,uv=p3(np.arange(K)[None]/K*(1-0),t*.98).reshape(-1,2),m=8)
def make():
    rng=np.random.default_rng(64);t0=time.time()
    if not(os.environ.get('KEEP_OWN') and os.path.exists(OUT+'/oyster_relief.jpg')):pictures(np.random.default_rng(641))
    new();materials();G=Geo();O=[];pieces=[];W=Wood(G,rng);ends=[]
    # ---- the limbs. Each goes on by itself to its end, forking on the way
    def limb(p,d,L,r,lev,on,start=None):
        d=nrm(d);pts=[p] if start is None else [*start[0]];rad=[r*1.0] if start is None else [*start[1]];q0=len(pts);cur=pts[-1];side=[];l=lev
        while True:
            b=nrm(rng.normal(0,1,3))*L*.16;pts+=[cur+d*L*.33+b*.4,cur+d*L*.68+b+np.array([0,.05*L,0]),cur+d*L+np.array([0,.16*L,0])];rad+=[r*.93,r*.80,r*.64];side.append((cur,L,r,l));e=nrm(pts[-1]-pts[-2]);cur=pts[-1];r*=.62;L*=rng.uniform(.60,.80);l+=1
            if l>3 or L<.15:break
            x1=nrm(np.cross(e,(.2,1,.1)));a=rng.uniform(0,TA);d=nrm(e*math.cos(.26)+(x1*math.cos(a)+np.cross(e,x1)*math.sin(a))*math.sin(.26)+np.array([0,.14,0]))
        pts=np.array(pts);c=curve(pts,max(24,int(np.linalg.norm(np.diff(pts,axis=0),axis=1).sum()/.006)));sp=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]);s=np.linspace(0,1,len(c));R=np.interp(s,sp/sp[-1],rad)
        if start is None:l0=np.linalg.norm(c-c[0],axis=1);R=R*(1+.42*np.exp(-np.maximum(l0-.8*on[1],0)/(rad[0]*1.3)))
        me=W.add(c,R,None if on is None else on[0],None if on is None else rad[0]*1.05);T=nrm(np.gradient(c,axis=0));ends.append((c[-1],T[-1],R[-1]));tot=len(c)
        for pq,Lq,rq,lq in side:
            i0=int(np.argmin(np.linalg.norm(c-pq,axis=1)));m=int(rng.integers(2,4)) if lq<2 else int(rng.integers(1,3));a0=rng.uniform(0,TA)
            for h in range(m):
                j=min(tot-3,i0+int(rng.uniform(.38,.95)*Lq/.006));t=T[j];x1=nrm(np.cross(t,(.2,1,.1)));x2=np.cross(t,x1);a=a0+h*2.4;w=rng.uniform(.6,.95);dd=t*math.cos(w)+(x1*math.cos(a)+x2*math.sin(a))*math.sin(w)+np.array([0,.20,0])
                if lq<3:limb(c[j],dd,Lq*rng.uniform(.55,.75),min(rq*.52,R[j]*.72),lq+1,(me,R[j]))
                elif rng.random()<.8:ends.append((c[j]+nrm(dd)*R[j]*.6,nrm(t*.6+dd*.8),R[j]*.55))
            if lq>=2:
                for q in(.45,.72):
                    if rng.random()<.7:j=min(tot-3,i0+int(q*Lq/.006));a=rng.uniform(0,TA);t=T[j];x1=nrm(np.cross(t,(.2,1,.1)));dd=nrm(t*.6+(x1*math.cos(a)+np.cross(t,x1)*math.sin(a))*.8+np.array([0,.3,0]));ends.append((c[j]+dd*R[j]*.5,dd,R[j]*.5))
        return me
    # the stem goes down through the arches of its roots into the mud, and up into the first limb
    sp=[(-.05,-.20,-.02),(-.045,.10,-.02),(-.025,.36,-.01),(0,.62,0),(.03,.95,.02),(.10,1.35,-.03),(.06,1.75,.04),(.16,2.10,.02)];sr=[.018,.021,.027,.041,.047,.042,.036,.030];start=([np.array(q) for q in sp],sr);stem=limb(np.array(sp[-1]),(.2,1,.1),.46,.027,1,None,start);c=stem.P;yy=c[:,1];cut=int(np.argmax(yy>2.12)) or len(yy);at=lambda y:int(np.argmin(np.abs(yy[:cut]-y)));rs=lambda i:float(stem.R[i].mean())
    for i,(y,a) in enumerate(((1.12,.4),(1.35,2.7),(1.55,4.6),(1.72,1.4),(1.88,3.6),(2.02,5.6))):j=at(y);limb(c[j],(math.cos(a),.55+.05*i,math.sin(a)),rng.uniform(.62,.86)*(1-.05*i),.020*(1-.03*i),1,(stem,rs(j)))
    # ---- stilt roots: each leaves the stem, arches and forks before it reaches the mud ----
    def root(p,a,h,R,r,seed,on,fork=True,go=None):
        o=np.array([math.cos(a),0,math.sin(a)]);t=np.array([-o[2],0,o[0]])*rng.normal(0,.10);r0=on[1];w0=p+o*(r0+R*.16)+np.array([0,h*.035,0]) if go is None else p+nrm(go*.8+o)*(r0+.05)
        b=np.array([p[0],0,p[2]]);c=curve([p,w0,p+o*(R*.62+r0)+t+np.array([0,-h*.16,0]),p+o*(R*.92+r0)+t*1.6+np.array([0,-h*.55,0]),b+o*(R*1.05+r0)+t*1.8+np.array([0,.02,0]),b+o*(R*1.10+r0)+t*1.9+np.array([0,-.20,0])],max(40,int((h+R)/.006)))
        for _ in range(90):c[1:-1]=c[1:-1]*.5+(c[:-2]+c[2:])*.25   # wood never bends as sharply as a drawn line
        n=len(c);x=np.linspace(0,1,n);c+=np.stack([noise3(np.stack([x*6+seed*3,0*x,0*x+j*4],1),9) for j in range(3)],1)*.016*np.sin(x*PI)[:,None];l=np.linalg.norm(c-p,axis=1);me=W.add(c,r*np.interp(x,[0,.16,.8,1],[1.05,1,.92,.80])*(1+.05*np.sin(x*31+seed))*(1+.55*np.exp(-np.maximum(l-r0,0)/(r*1.5))),on[0],r*1.15)
        if fork:
            for q in range(int(rng.integers(1,3))):j=int(n*rng.uniform(.38,.66));root(c[j],a+rng.choice([-1,1])*rng.uniform(.45,.95),c[j][1],R*rng.uniform(.28,.52),r*rng.uniform(.60,.76),seed*5+q,(me,float(me.R[j].mean())),False,nrm(c[j+1]-c[j-1]))
    for i in range(11):h=rng.uniform(.52,.98) if i<9 else rng.uniform(1.08,1.30);j=at(h);root(c[j].copy(),i*TA/9*1.0+rng.normal(0,.20)+.3,c[j][1],rng.uniform(.26,.60)*(.7+.5*h),rng.uniform(.0125,.0205),i+1,(stem,rs(j)))
    # two that still hang in the air, with their soft brown tips
    for a,y in((1.0,1.62),(4.0,1.80)):j=at(y);p=c[j];o=np.array([math.cos(a),0,math.sin(a)]);q=curve([p,p+o*.14+[0,.01,0],p+o*.25+[0,-.20,0],p+o*.27+[0,-.62,0],p+o*.26+[0,-.86,0]],160);W.add(q,np.interp(np.linspace(0,1,160),[0,.08,.6,.93,1],[.013,.010,.0085,.0092,.0085]),stem,.012,tip=True)
    n=crowd(W,G,rng);O.append(G.obj(numbered(240,'mang'),MATS_M));pieces.append(dict(byte=byte_of(240),kind='still'));print('wood',G.tris(),'limbs',len(W.all),'ends',len(ends),'barnacles and oysters',n,round(time.time()-t0))
    # ---- sprays of leaves at the end of every twig ----
    for i,(p,e,r) in enumerate(ends):
        g=Geo();n=int(rng.integers(5,9));L=.06+.013*n;ax=nrm(e+np.array([0,.45,0])+rng.normal(0,.12,3));c=curve([p,p+(e+ax)*.5*L*.5,p+ax*L],10);c=curve(c,34);x=np.linspace(0,1,34);tube(g,c,np.interp(x,[0,.1,1],[r*1.25,r,.0036])*(1+.14*np.abs(np.sin(x*PI*n))**9),14,m=1);c=c[np.linspace(0,33,10).astype(int)];x1=nrm(np.cross(ax,(.3,.1,1.)));x2=np.cross(ax,x1);a0=rng.uniform(0,TA)
        for q in range(n):
            f=q/(n-1);b=c[min(9,int(2+f*7))]
            for h in(0,1):
                if rng.random()<.10:continue
                a=a0+q*PI/2+h*PI+rng.normal(0,.16);o=x1*math.cos(a)+x2*math.sin(a);t=mix(1.45,.42,f)+rng.normal(0,.12);d=ax*math.cos(t)+o*math.sin(t);u=nrm(ax*math.sin(t)-o*math.cos(t)+np.array([0,.55,0]));l=mix(.128,.066,f**2)*rng.uniform(.85,1.2);leaf(g,b+o*.003,d+np.array([0,-.10*(1-f),0]),u,l,l*rng.uniform(.21,.26),rng,3 if(f<.2 and rng.random()<.28) else 2)
        tube(g,np.array([c[-1],c[-1]+ax*.012,c[-1]+ax*.030,c[-1]+ax*.045]),[.0036,.0040,.0028,.0004],8,m=4)
        if rng.random()<.42:   # the hanging seedlings, already sprouted on the tree
            for q in range(int(rng.integers(1,3))):
                o=nrm(np.array([rng.normal(),0,rng.normal()]));b=c[3]+o*.006;l=rng.uniform(.13,.27);k=curve([b,b+o*.022+[0,-.004,0],b+o*.032+[0,-.05,0],b+o*.034+[0,-.05-l*.5,0]+o*.004,b+o*.030+[0,-.05-l,0]],22);x=np.linspace(0,1,22);tube(g,k,np.interp(x,[0,.10,.16,.22,.26,.40,.75,.94,1],[.0018,.0020,.0085,.0095,.0050,.0052,.0070,.0050,.0006]),10,m=5)
                tube(g,k[2:6]+0,[.004,.0105,.0110,.0065],8,m=1)
        O.append(g.obj(numbered(i%239,'mspray'+str(i)),MATS_M));pieces.append(dict(byte=byte_of(i%239),kind='spray',p=np.round(p,3).tolist()))
    json.dump(dict(pieces=pieces,H=3.1),open(OUT+'/mangrove.json','w'));json.dump(MATS,open(OUT+'/mangrove_mats.json','w'));softshade(O,.022,.45,thin=('mspray',));print('mangrove',time.time()-t0,sum(len(o.data.loops)-2*len(o.data.polygons) for o in O));save_blend('mangrove');return O
if __name__=='__main__':
    O=make();print(np.min([bbox(o)[0] for o in O],0),np.max([bbox(o)[1] for o in O],0))
    if len(sys.argv)>1:
        sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/tools');import qt;S=qt.Set(O);W=dict(all=((3.4,1.6,4.0),(.1,1.45,0),50),joint=((.55,.95,.55),(.02,.82,0),40),joint2=((.42,1.85,.45),(.08,1.72,.02),40),tide=((.95,.35,.55),(.35,.14,.05),38),shells=((.62,.24,.30),(.36,.13,.05),30))
        for k in sys.argv[1:]:e,l,f=W[k];S.shot('m_'+k,e,l,f,sky='day4',turn=2.2,spp=12,ground='wet')
