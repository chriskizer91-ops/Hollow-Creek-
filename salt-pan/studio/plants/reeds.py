"""REEDS: six clumps for the lagoon and the bog. Foot at the origin, .1 m of stem below it (they stand in ankle deep water); about .95 m across, 2.6 m tall at most, as in src/reeds.js.
   reedA tall, green, in plume     reedB tall, dry straw     reedC mixed, blown to one side     reedD thin, old, broken stems     grassA marsh grass, green     grassB marsh grass, dry
   Each stem with its leaves and its plume is a piece with a number; info gives its foot and height. uv of leaves: (strip+.5+c/2)/8, v 0 foot .. 1 tip."""
from strokes import *
MATS_R=['reed_stem','reed_stem_dry','reed_leaf','reed_dry','plume','sheath','reed_wet']
CL=dict(reedA=dict(n=32,grass=70,dry=.12,h=(1.9,2.55),seed=1,plume=.85),reedB=dict(n=28,grass=60,dry=.95,h=(1.75,2.45),seed=2,plume=.8),reedC=dict(n=24,grass=60,dry=.5,h=(1.7,2.5),seed=3,plume=.75,wind=.35),reedD=dict(n=17,grass=34,dry=.9,h=(1.2,2.2),seed=4,plume=.4,broken=.4,wind=.1),
 grassA=dict(n=0,grass=460,dry=.15,seed=5,tall=(.7,1.55)),grassB=dict(n=3,grass=330,dry=.8,h=(1.4,1.8),seed=6,plume=1.,tall=(.6,1.35)))
def pictures():
    rng=np.random.default_rng(8);H,W=2048,256
    for kind in('green','dry'):
        C=[]
        for i in range(8):
            r=np.random.default_rng(rng.integers(1<<30));v=((np.arange(H)+.5)/H)[:,None];c=((np.arange(W)+.5)/W*2-1)[None];a=np.abs(c);ve=np.cos(c*22*TA/2+i)*.5+.5;long=tile(H,W,6,50,r)*.5+tile(H,W,18,64,r)*.5;soft=tfbm(H,W,8,2,r,4);mid=np.exp(-(a/.07)**2)
            if kind=='green':
                b=mix(np.array([.085,.120,.040]),np.array([.140,.150,.050]),r.random());col=b*np.exp(.14*soft+.13*long+.10*(ve-.5))[...,None];col=mix(col,np.array([.22,.23,.10]),(mid*.55)[...,None]);y=np.array([.30,.235,.10]);d=np.array([.27,.20,.115]);f=.80+.17*r.random()+.05*tile(H,W,3,8,r)+.02*tile(H,W,8,40,r)
            else:
                b=mix(np.array([.300,.225,.125]),np.array([.225,.175,.115]),r.random());col=b*np.exp(.20*soft+.20*long+.14*(ve-.5))[...,None];col=mix(col,np.array([.36,.29,.18]),(mid*.4)[...,None]);y=d=np.array([.20,.145,.085]);f=.72+.2*r.random()+.08*tile(H,W,3,8,r)
            col=mix(col,y,(ss(-.14,0,v-f)*.7)[...,None]);col=mix(col,d*np.exp(.2*long)[...,None],ss(-.01,.02,v-f)[...,None]);q=ss(.55,.9,tfbm(H,W,30,4,r,4));col=mix(col,np.array([.10,.065,.035]),(q*.45)[...,None]);C.append(np.clip(col,.01,.8))
        save_rgb(f'reed_{kind}.jpg',np.concatenate(C,1))
    # stems: v in metres (one metre a picture), u round. Striped, spotted, a bloom under each knot; the wet foot is the same stem's lowest .4 m: brown, with mud, a line of salt above the water. Left half green, right half dry
    H,W=4096,512;wet=[];wr=[]
    for k,b in(('reed_stem',(.170,.172,.062)),('reed_stem_dry',(.330,.250,.140))):
        T=lambda y,x:tile(H,W,y,x,rng,True);long=T(5,60)*.5+T(16,150)*.5+T(60,250)*.4;soft=T(6,3)*.6+T(17,6)*.5;o=newout(H,W);cracks(H,W,1/H,rng,240,(.01,.12),(.0002,.0006),o,wrapy=True);c=np.array(b)*np.exp(.20*soft+.16*long)[...,None];c=mix(c,np.array([.125,.080,.042]),(ss(.45,1,T(14,6)*.8+.3*T(60,20))*.65)[...,None]);sp=ss(.75,.95,T(180,24));c=mix(c,np.array([.060,.040,.024]),(sp*.7)[...,None]);cr=np.clip(o['k'],0,1);c*=(1-.7*cr)[...,None];c=np.clip(c,.01,.8);r=.5+.10*long-.25*cr;save_rgb(k+'.jpg',c,90);save_gray(k+'_relief.jpg',r,88)
        n=int(.4*H);cw=c[:n];y=((np.arange(n)+.5)/H)[:,None]-.10+.020*soft[:n]+.006*long[:n];w=1-ss(.10,.205,y);cw=cw*(1-.72*w)[...,None];mu=np.clip(.5+.9*T(40,9)[:n]+.5*T(160,40)[:n],0,1)*(1-ss(.03,.13,y));cw=mix(cw,np.array([.070,.060,.044])*np.exp(.2*T(400,120)[:n])[...,None],(mu*.85)[...,None]);cw=mix(cw,np.array([.040,.052,.018]),(np.exp(-((y-.075)/.03)**2)*np.clip(.3+.8*T(50,14)[:n],0,1)*.6)[...,None]);sa=np.exp(-((y-.180)/.010)**2)*np.clip(.55+.7*T(200,60)[:n],0,1)+.6*np.exp(-((y-.155)/.004)**2);top=ss(.215,.245,((np.arange(n)+.5)/H)[:,None]-.10);cw=mix(cw,np.array([.46,.44,.40]),(np.clip(sa,0,1)*.55*(1-top))[...,None]);cw=cw*(1-top)[...,None]+c[:n]*top[...,None];wet.append(cw);wr.append(r[:n]+.12*mu*T(300,90)[:n])
    save_rgb('reed_wet.jpg',np.clip(np.concatenate(wet,1),.004,.8),90);save_gray('reed_wet_relief.jpg',np.concatenate(wr,1),88)
    # the sleeve at a leaf's foot: u across from edge to edge, v up. Left green, right dry: ribs, thin papery edges, split and stained
    H,W=1536,512;C=[];Rl=[]
    for k in(0,1):
        T=lambda y,x:tile(H,W,y,x,rng);u=((np.arange(W)+.5)/W)[None];v=((np.arange(H)+.5)/H)[:,None];rb=np.cos(u*TA*26+.5*T(3,8))*.5+.5;long=T(5,70)*.6+T(14,160)*.5;b=np.array([(.150,.165,.062),(.330,.255,.150)][k]);c=b*np.exp(.16*long+.14*(rb-.5)+.14*tfbm(H,W,6,3,rng,4))[...,None];ed=ss(.86,.98,np.abs(u*2-1)+.05*T(9,3));c=mix(c,np.array([.42,.345,.225]),(ed*.75)[...,None]);c=mix(c,np.array([.16,.10,.06]),(ss(.16,.0,v+.04*long)*.6+ss(.55,.95,tfbm(H,W,14,8,rng,5))*.45).clip(0,1)[...,None]);o=newout(H,W);cracks(H,W,.0001,rng,60+90*k,(.006,.05),(.0001,.0005),o);cr=np.clip(o['k'],0,1);c*=(1-.75*cr)[...,None];C.append(np.clip(c,.01,.8));Rl.append(.5+.16*(rb-.5)+.05*long-.3*cr)
    save_rgb('reed_sheath.jpg',np.concatenate(C,1),90);save_gray('reed_sheath_relief.jpg',np.concatenate(Rl,1),88)
def materials():
    leafy('reed_leaf',kind='leaf',color=(.12,.14,.05),rough=.5,spec=.4,thin=.5,two=True,dust=.3,tex=dict(color='reed_green.jpg',scale=(1,1)));leafy('reed_dry',kind='leaf',color=(.27,.21,.12),rough=.7,spec=.3,thin=.4,two=True,dust=.4,through=(1.25,1.05,.7),tex=dict(color='reed_dry.jpg',scale=(1,1)))
    mat('reed_stem','leaf',(.185,.175,.070),rough=.45,spec=.45,dust=.3,tex=dict(color='reed_stem.jpg',bump='reed_stem_relief.jpg',scale=(1,1)));mat('reed_stem_dry','leaf',(.33,.25,.14),rough=.55,spec=.4,dust=.3,tex=dict(color='reed_stem_dry.jpg',bump='reed_stem_dry_relief.jpg',scale=(1,1)));leafy('plume',kind='leaf',color=(.30,.225,.175),rough=.85,spec=.2,thin=.5,two=True,dust=.2,through=(1.3,1.1,.9));leafy('sheath',kind='leaf',color=(.28,.22,.12),rough=.65,spec=.35,thin=.25,two=True,dust=.3,through=(1.25,1.05,.7),tex=dict(color='reed_sheath.jpg',bump='reed_sheath_relief.jpg',scale=(1,1)));mat('reed_wet','leaf',(.075,.06,.035),rough=.35,spec=.5,dust=.2,tex=dict(color='reed_wet.jpg',bump='reed_wet_relief.jpg',scale=(1,1)))
XR=np.array([0,.02,.05,.09,.14,.20,.27,.35,.43,.51,.59,.67,.75,.82,.88,.93,.97,1.])
def blades(g,p,d,ln,w,droop,rng,dry,wind,twist=.6,face=None,strips=None):
    """many leaves in one go: feet p, directions d, lengths, widths; dry 0/1 for each"""
    m=len(p);n=16;x=(np.arange(n)+.5)/n;EI=np.interp(x,[0,.3,.8,1],[1.4,.8,.18,.06])[None]*(ln/.45)[:,None]**2;r,t=rods(p,d,ln,EI,np.interp(x,[0,.3,.8,1],[1,1,.6,.2])[None]*droop[:,None],n,np.array([0,-1.,0])+wind,rng.normal(0,.5,(m,1,3))*np.ones((1,n,1)),it=36,relax=.4)
    T=np.concatenate([t,t[:,-1:]],1);T[:,1:-1]=nrm(t[:,1:]+t[:,:-1]);up=np.array([0,1.,0])*np.ones((m,3)) if face is None else face;N=np.zeros_like(T);N[:,0]=nrm(up-T[:,0]*np.sum(up*T[:,0],-1,keepdims=True)+1e-5)
    for i in range(1,n+1):N[:,i]=nrm(N[:,i-1]-T[:,i]*np.sum(N[:,i-1]*T[:,i],-1,keepdims=True))
    B=np.cross(T,N);u=np.linspace(0,1,n+1);a=(rng.normal(0,twist,m)[:,None]*u**1.3*2.2+rng.normal(0,.15,m)[:,None]*np.sin(u*9));N,B=N*np.cos(a)[...,None]+B*np.sin(a)[...,None],B*np.cos(a)[...,None]-N*np.sin(a)[...,None]
    f=XR*n;j=np.minimum(f.astype(int),n-1);f=(f-j)[None,:,None];S=lambda A:A[:,j]*(1-f)+A[:,j+1]*f;C,N,B=S(r),nrm(S(N)),nrm(S(B));J=len(XR);pr=np.interp(XR,[0,.08,.3,.6,.85,1],[.55,.85,1,.80,.38,.02]);cs=np.array([-1,-.5,0,.5,1.]);fold=np.interp(XR,[0,.1,.4,1],[.9,.45,.25,.5])[None]+rng.normal(0,.08,m)[:,None]+dry[:,None]*.35*rng.random((m,1));V=np.zeros((m,J,5,3));wv=.16*np.sin(XR[None]*rng.uniform(7,16,(m,1))+rng.uniform(0,6,(m,1)))*np.interp(XR,[0,.1,.4,1],[0,.4,1,1])
    for h,c in enumerate(cs):V[:,:,h]=C+(c*w[:,None]*pr*np.cos(fold))[...,None]*B+((abs(c)**1.3*np.sin(fold)+c*wv*abs(c))*w[:,None]*pr)[...,None]*N
    st=rng.integers(0,8,m) if strips is None else strips;U=np.broadcast_to(st[:,None,None]/8+(.5+cs*.5)[None,None]/8,(m,J,5));Vv=np.broadcast_to(XR[None,:,None],(m,J,5));a=np.arange(m)[:,None,None]*(J*5)+np.arange(J-1)[None,:,None]*5+np.arange(4)[None,None];F=np.stack([a,a+1,a+6,a+5],-1).reshape(-1,4)
    g.add(V.reshape(-1,3),F,uv=np.stack([U,Vv],-1).reshape(-1,2),m=np.repeat(np.where(dry>.5,3,2),(J-1)*4))
def stem(g,foot,h,lean,arch,rng,dry,wind,plume,broken):
    """one reed: a jointed stem, leaves in two rows that the wind has turned to one side, a nodding plume"""
    n=60;x=np.linspace(0,1,n);d=np.stack([lean[0]+arch[0]*x**1.5,np.ones(n),lean[1]+arch[1]*x**1.5],1);d=nrm(d);c=np.asarray(foot)+np.concatenate([[[0,0,0]],np.cumsum((d[1:]+d[:-1])/2,0)*(h+.10)/(n-1)])+np.array([0,-.10,0])
    if broken:
        k=int(n*rng.uniform(.45,.75));ax=nrm(np.array([rng.normal(),0,rng.normal()]));a=rng.uniform(1.2,2.3);q=c[k:]-c[k];c[k:]=c[k]+rot(q,ax,np.minimum(np.arange(n-k)/1.5,1)*a)
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]);z=[.06]
    while z[-1]<L[-1]*.93:z.append(z[-1]+rng.uniform(.10,.17)*(1+.35*np.sin(PI*z[-1]/L[-1])))
    z=np.array(z[1:]);r0=rng.uniform(.0032,.0046);s=np.unique(np.concatenate([np.linspace(0,L[-1],70),[.352],*[z+q for q in(-.006,-.0025,0,.0025,.006)]]));s=s[(s>=0)&(s<=L[-1])];C=np.stack([np.interp(s,L,c[:,i]) for i in range(3)],1);dn=np.abs(s[:,None]-z[None]).min(1);R=r0*(1-.62*(s/L[-1])**1.3)*(1+.26*np.exp(-(dn/.0030)**2))
    T,N,B=stalkmesh(g,C,R,s,dry,rng);at=lambda q:np.stack([np.interp(q,s,C[:,i]) for i in range(3)],-1);tg=lambda q:nrm(np.stack([np.interp(q,s,T[:,i]) for i in range(3)],-1));rr=lambda q:np.interp(q,s,R)
    # leaves: the lower ones are gone or dry
    a0=rng.uniform(0,TA);P=[];D=[];ln=[];wd=[];dr=[];side=np.array([wind[0],0,wind[2]])
    for i,q in enumerate(z[:-1]):
        u=q/L[-1]
        if u<.16 or rng.random()<(.35 if u<.35 else .05)+(.18 if dry else 0):continue
        a=a0+PI*i+rng.normal(0,.35);o=np.array([np.cos(a),0,np.sin(a)])+side*1.6+rng.normal(0,.15,3)*[1,0,1];t=tg(q);o=nrm(o-t*np.dot(o,t));sh=min(.12,.8*(z[i+1]-q));e=q+sh;m=12
        # the sheath: a thin sleeve round the stem, open at its top
        old=dry or u<.35;sleeve(g,at,rr,tg,q-.001,e,o,old,rng)
        P.append(at(e)+o*rr(e));D.append(nrm(t*np.cos(.62)+o*np.sin(.62)));ln.append(rng.uniform(.34,.58)*np.interp(u,[.1,.5,.9],[.75,1.05,.72]));wd.append(rng.uniform(.0080,.0130)*np.interp(u,[.1,.5,.9],[.85,1,.7]));dr.append(1. if dry or rng.random()<np.interp(u,[.15,.45,1],[.9,.25,.06]) else 0.)
    if P:P,D,ln,wd,dr=map(np.array,(P,D,ln,wd,dr));blades(g,P,D,ln,wd,mix(3.,7.,rng.random(len(P)))*(1+.8*dr),rng,dr,wind,.45+.3*dry)
    if plume and not broken:
        q0=L[-1]*.875;k=20;ln=rng.uniform(.30,.42);s0=np.linspace(q0,L[-1],k);A=at(s0);t=tg(s0);nod=nrm(np.array([np.cos(a0),0,np.sin(a0)])*.6+side*3+1e-4);PP=[];DD=[];LL=[]
        for i in range(k):
            for j in range(int(rng.integers(3,6))):
                a=rng.uniform(0,TA);o=nrm(np.array([np.cos(a),0,np.sin(a)])+nod*.9);PP.append(A[i]);DD.append(nrm(t[i]*1.1+o*rng.uniform(.25,.6)));LL.append(ln*np.interp(i/(k-1),[0,.3,1],[.62,.70,.24])*rng.uniform(.6,1.15))
        m=len(PP);n2=12;LL=np.array(LL);r,tt=rods(PP,DD,LL,np.ones((m,n2))*np.interp(np.arange(n2)/n2,[0,1],[1,.3]),np.ones((m,n2))*46.,n2,np.array([0,-1.,0])+nod*1.1+wind*2,it=30);V=[];F=[];V2=[];nv=0
        for i in range(m):   # each twig, a hair, and its spikelets
            w=.00035;b=np.cross(tt[i],(0,1,.1));b=nrm(np.concatenate([b,b[-1:]]))*w;g.add(np.stack([r[i]-b,r[i]+b],1).reshape(-1,3),np.stack([np.arange(n2)*2,np.arange(n2)*2+1,np.arange(n2)*2+3,np.arange(n2)*2+2],1),m=4);q=int(LL[i]/.0064)
            u=rng.uniform(.18,1.,q)*n2;j=np.minimum(u.astype(int),n2-1);f=(u-j)[:,None];p=r[i][j]*(1-f)+r[i][j+1]*f;dd=nrm(tt[i][j]+rng.normal(0,.42,(q,3))+np.array([0,-.25,0]));l=rng.uniform(.008,.0135,q)[:,None];e=nrm(np.cross(dd,rng.normal(0,1,(q,3))));e2=np.cross(dd,e);wq=rng.uniform(.0009,.0016,q)[:,None]
            # a spikelet: three slim pointed scales, a little apart, and the silk between them
            for h in range(3):an=h*2.1;ee=e*math.cos(an)+e2*math.sin(an);ti=dd+ee*rng.uniform(.10,.26,(q,1));sd=nrm(np.cross(ti,ee));b1=p+dd*l*.12*h;V.append(np.stack([b1,b1+ti*l*.42+sd*wq*.42,b1+ti*l*(1-.12*h),b1+ti*l*.42-sd*wq*.42],1).reshape(-1,3));b0=nv+np.arange(q)*4;F.append(np.stack([b0,b0+1,b0+2,b0+3],1));nv+=q*4
            for h in range(3):ti=nrm(dd+rng.normal(0,.30,(q,3)));sd=nrm(np.cross(ti,(.3,.2,1.)))*.00011;V2.append(np.stack([p-sd,p+sd,p+ti*l*1.4],1).reshape(-1,3))
        g.add(np.concatenate(V),np.concatenate(F),m=4);V2=np.concatenate(V2);g.add(V2,np.arange(len(V2)).reshape(-1,3),m=4)
def stalkmesh(g,C,R,s,dry,rng,hole=False,K=16):
    """a reed's stem: v in metres along it, the lowest .36 m wears the wet picture"""
    T,N,B=frames(C,(1,0,0));a=np.arange(K+1)/K*TA;a[-1]=0;u0=rng.random();V=C[:,None]+(np.cos(a)[None]*R[:,None])[...,None]*N[:,None]+(np.sin(a)[None]*R[:,None])[...,None]*B[:,None];u=np.arange(K+1)/K;i=np.arange(len(C)-1)[:,None]*(K+1)+np.arange(K)[None];F=np.stack([i,i+1,i+K+2,i+K+1],-1);x=int(np.searchsorted(s,.352));x=min(x,len(s)-1);nn=nrm(V-C[:,None])
    if x:g.add(V[:x+1].reshape(-1,3),F[:x].reshape(-1,4),uv=p3((u*.98+.01+(1 if dry else 0))[None]/2,s[:x+1,None]/.4).reshape(-1,2),m=6,N=nn[:x+1].reshape(-1,3))
    if x<len(s)-1:g.add(V[x:].reshape(-1,3),F[:len(s)-1-x].reshape(-1,4),uv=p3(u[None],s[x:,None]).reshape(-1,2),m=1 if dry else 0,N=nn[x:].reshape(-1,3))
    if hole:   # broken off: a jagged rim, and one looks into the hollow stem
        jag=(.6*noise3(p3(np.cos(a)*2,np.sin(a)*2,u0*50),3)+.6*noise3(p3(np.cos(a)*6,np.sin(a)*6,u0*50),4))*R[-1]*3.2;E=V[-1]+T[-1]*jag[:,None];c=C[-1];ri=[V[-1],E,c+(E-c)*.72+T[-1]*(jag*.3)[:,None],c+(V[-1]-c)*.66-T[-1]*R[-1]*3,np.repeat((c-T[-1]*R[-1]*3.2)[None],K+1,0)];Q=np.stack(ri);i=np.arange(4)[:,None]*(K+1)+np.arange(K)[None];g.add(Q.reshape(-1,3),np.stack([i,i+1,i+K+2,i+K+1],-1).reshape(-1,4),uv=p3(u[None],np.array([.5,.51,.515,.53,.54])[:,None]).reshape(-1,2),m=1,ao=np.repeat([1,1,.8,.3,.15],K+1))
    return T,N,B
def sleeve(g,at,rr,tg,q,e,o,old,rng):
    """the foot of a leaf: a ribbed sleeve that starts tight at the knot and wraps the stem, one edge over the other; the seam opens toward the top, where a small collar carries the leaf (which stands toward o). Old ones are torn into shreds"""
    n,K=17,19;t=np.linspace(0,1,n);z=q+(e-q)*t**1.0;P,T=at(z),tg(z);x=nrm(o-T*np.sum(o*T,-1,keepdims=True));y=np.cross(T,x);r=rr(z)[:,None];w=np.linspace(-1,1,K)[None];sp=PI*(1.10-.50*ss(.55,1,t)-(.25*ss(.35,1,t) if old else 0))[:,None];an=w*sp;lift=.00004+.00032*(w>0)*np.abs(w)**.6*ss(0,.05,t)[:,None]+np.interp(t,[0,.03,.12,.6,1],[-.00035,.00012,.00022,.00032,.0008])[:,None]+.0009*np.exp(-((t-.965)/.02)**2)[:,None];R=r+lift+(.0011*np.abs(w)**6*ss(.5,1,t)[:,None]*(2.5 if old else 1));j=noise3(p3(w[0]*3,0*w[0]+rng.uniform(0,99),0*w[0]),3)
    if old:   # shreds
        sd=rng.uniform(0,99);cut=ss(-.05,.25,noise3(p3(w[0]*7,0*w[0]+sd,0*w[0]),4));top=1-.42*cut-.12*np.abs(j);tt=t[:,None]*top[None];zz=q+(e-q)*tt;P=at(zz);T_=tg(zz.ravel()).reshape(zz.shape+(3,));cu=ss(.55,1,t)[:,None]*(.0022*np.clip(j+.4,0,1.5))[None];R=np.stack([rr(zz[i]) for i in range(n)])+lift+cu;V=P+(np.cos(an)*R)[...,None]*x[:,None]+(np.sin(an)*R)[...,None]*y[:,None];vv=tt
    else:V=P[:,None]+(np.cos(an)*R)[...,None]*x[:,None]+(np.sin(an)*R)[...,None]*y[:,None]-(T[:,None]*(.010*np.abs(w)**2*ss(.7,1,t)[:,None])[...,None]);vv=t[:,None]*np.ones((1,K))
    i=np.arange(n-1)[:,None]*K+np.arange(K-1)[None];g.add(V.reshape(-1,3),np.stack([i,i+1,i+K+1,i+K],-1).reshape(-1,4),uv=p3((w*.49+.5+(1 if old else 0))/2,vv).reshape(-1,2),m=5)
def litter(g,rng,wind,rad,n,h0):
    """what lies between the feet: broken stubs that still stand, stems and leaves that fell and float on the water (.05 above the ground)"""
    for i in range(n):
        r=rad*math.sqrt(rng.random());b=rng.uniform(0,TA);f=np.array([math.cos(b)*r,-.10,math.sin(b)*r]);h=.10+rng.uniform(.06,.42)*h0;l=rng.normal(0,.16,2);c=f+np.array([l[0],1,l[1]])*np.linspace(0,h,26)[:,None];s=np.linspace(0,h,26);z=np.cumsum(rng.uniform(.09,.15,6));R=rng.uniform(.0030,.0046)*(1+.26*np.exp(-(np.abs(s[:,None]-z[None]).min(1)/.004)**2));stalkmesh(g,c,R,s,True,rng,True)
    for i in range(n//2):
        r=rad*1.1*math.sqrt(rng.random());b=rng.uniform(0,TA);a=rng.uniform(0,TA);l=rng.uniform(.18,.7);s=np.linspace(0,l,30);c=np.array([math.cos(b)*r,.049,math.sin(b)*r])+np.stack([np.cos(a)*(s-l/2),.0015*np.sin(s*9)+rng.uniform(0,.09)*np.maximum(0,s/l-.45),np.sin(a)*(s-l/2)+.01*np.sin(s*6)],1);z=np.cumsum(rng.uniform(.09,.15,7));stalkmesh(g,c,rng.uniform(.0028,.0042)*(1+.26*np.exp(-(np.abs(s[:,None]-z[None]).min(1)/.004)**2)),s+.40,True,rng,True)
    M=n*3;r=rad*1.15*np.sqrt(rng.random(M));b=rng.uniform(0,TA,M);a=rng.uniform(0,TA,M);ln=rng.uniform(.10,.42,M);J=16;t=np.linspace(0,1,J)[None];an=a[:,None]+rng.normal(0,.8,(M,1))*t+.3*np.sin(t*6+b[:,None]);X=np.cos(b)[:,None]*r[:,None]+np.cumsum(np.cos(an),1)*ln[:,None]/J;Z=np.sin(b)[:,None]*r[:,None]+np.cumsum(np.sin(an),1)*ln[:,None]/J;Y=.0512+.0015*np.sin(t*7+a[:,None])+.03*ss(.6,1,t)*(rng.random((M,1))<.25);c=p3(X,Y,Z);T=nrm(np.gradient(c,axis=1));B=nrm(np.cross(T,(0,1,0)));w=rng.uniform(.004,.0095,(M,1))*np.interp(t,[0,.1,.6,1],[.4,1,.85,.05]);cs=np.array([-1,0,1.]);V=c[:,:,None]+(w[...,None]*cs)[...,None]*B[:,:,None]+np.array([0,1,0])*(np.abs(cs)*w[...,None]*rng.uniform(-.1,.45,(M,1,1)))[...,None];i=np.arange(M)[:,None,None]*J*3+np.arange(J-1)[None,:,None]*3+np.arange(2)[None,None];q=rng.integers(0,8,(M,1,1));g.add(V.reshape(-1,3),np.stack([i,i+1,i+4,i+3],-1).reshape(-1,4),uv=p3((q+.5+cs*.5)/8,t[...,None]).reshape(-1,2),m=3)
def make(name):
    c=CL[name];rng=np.random.default_rng(100+c['seed']);O=[];pieces=[];w=c.get('wind',.12);wind=np.array([w,0,w*.35])
    for i in range(c['n']):
        r=.42*math.sqrt((i*7%c['n']+.5)/c['n'])*rng.uniform(.85,1.1);b=i*2.4+rng.uniform(0,.7);f=np.array([math.cos(b)*r,0,math.sin(b)*r]);a=b+rng.uniform(-.8,.8);l=rng.uniform(.0,.05)+r*.14;arch=np.array([wind[0]*.9,wind[2]*.9])+rng.normal(0,.07,2);h=rng.uniform(*c['h'])*(1-.18*r);dry=rng.random()<c['dry'];g=Geo()
        stem(g,f,h,np.array([math.cos(a)*l,math.sin(a)*l]),arch,rng,dry,wind,rng.random()<c['plume'],rng.random()<c.get('broken',.04));O.append(g.obj(numbered(i,name),MATS_R));pieces.append(dict(byte=byte_of(i),p=np.round(f,3).tolist(),h=round(float(h),3)))
    g=Geo();litter(g,np.random.default_rng(900+c['seed']),wind,.44,16 if c['n']>5 else 5,1. if c['n']>5 else .4);O.append(g.obj(numbered(210,name+'_low'),MATS_R));pieces.append(dict(byte=byte_of(210),kind='still',p=[0,0,0],h=1.))
    # the grass between them, a few blades to a piece
    k=c['grass'];per=6 if k<200 else 8 if k<400 else 10;lo,hi=c.get('tall',(.65,1.6))
    for i in range(0,k,per):
        m=min(per,k-i);g=Geo();r=.46*math.sqrt(rng.random());b=rng.uniform(0,TA);f=np.array([math.cos(b)*r,-.08,math.sin(b)*r]);p=f+rng.normal(0,.012,(m,3))*[1,.5,1];a=b+rng.normal(0,.8,m);l=rng.uniform(.05,.42,m);d=nrm(np.stack([np.cos(a)*l,np.ones(m),np.sin(a)*l],1));ln=rng.uniform(lo,hi,m)*(1-.2*r);dr=(rng.random(m)<c['dry']).astype(float);blades(g,p,d,ln,rng.uniform(.0040,.0066,m),rng.uniform(1.2,4.6,m),rng,dr,wind,.5,face=nrm(-np.stack([np.cos(a),0*a,np.sin(a)],1)+1e-3))
        q=200-1-i//per;O.append(g.obj(numbered(q,name+'_g'),MATS_R));pieces.append(dict(byte=byte_of(q),p=np.round(f*[1,0,1],3).tolist(),h=round(float(ln.max()),3)))
    return O,pieces
if __name__=='__main__':
    if not(os.environ.get('KEEP_OWN') and os.path.exists(OUT+'/reed_sheath_relief.jpg')):pictures()
    new();materials();info={};allo=[]
    for i,n in enumerate(CL):
        O,p=make(n);info[n]=p
        for o in O:o.location=(0,-(i-2.5)*1.7,0);o['part']=n
        allo+=O;print(n,sum(len(o.data.loops)-2*len(o.data.polygons) for o in O))
    json.dump(info,open(OUT+'/reeds.json','w'));json.dump(MATS,open(OUT+'/reeds_mats.json','w'))
    if 'bake' in sys.argv:softshade(allo,.03,.5,thin=('reed','grass'))
    save_blend('reeds')
