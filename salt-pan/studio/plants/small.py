"""SMALL THINGS that lie on the shore. Each is a part of its own; it lies on the ground (y=0, a few millimetres sunk in) with its middle at the origin.
   nutdry a dry coconut, half stripped · husk half a husk, open side up · driftA a log 1.7 m · driftB a forked branch .9 m · cockle, cockleup (hollow side up) · turban, auger, cowrie · coral · stone1..5 · weed a line of seaweed 2.4 m along x,
   made so that two of them laid end to end pass for one"""
from common import *
import crown as CR
from woody import body,grain,branch
from strokes import *
from solid import field,skinof,normals,smin,paint
def shellpics(rng):
    H,W=1536,1536;v=((np.arange(H)+.5)/H)[:,None];u=((np.arange(W)+.5)/W)[None];A=np.array;T=lambda a,b:tile(H,W,a,b,rng)
    # cockle: u round its edge from hinge to hinge, v from the beak to the edge: growth lines, rust, cream, worn at the beak
    ln=T(60,5)*.5+T(170,9)*.5+T(420,16)*.35;ru=cockleribs(u);grow=lines(((v**1.25*11+.10*T(5,4))%1.)-.5,.05);band=ss(-.25,.8,T(8,3)+.45*T(26,5)+.25*T(70,9)+.5*(v-.5));c=mix(A([.60,.52,.40]),A([.40,.215,.105]),(band*.80)[...,None])*np.exp(.10*ln+.08*T(300,300))[...,None];c=mix(c,A([.66,.60,.50]),(ru**2*.40*ss(.0,.8,T(30,60)+.6))[...,None]);c*=(1-.34*(1-ru)**2)[...,None]*(1-.30*grow)[...,None];c=mix(c,A([.62,.57,.49]),(ss(.30,.05,v+.03*T(9,20))*.7)[...,None]);sc=ss(1.0,1.5,np.abs(T(50,90)));c=mix(c,A([.66,.62,.54]),(sc*.5)[...,None]);dirt=ss(.3,1.,tfbm(H,W,14,14,rng,5)-.6*ru);c=mix(c,A([.16,.125,.085]),(dirt*.5)[...,None]);save_rgb('cockle.jpg',np.clip(c,.02,.88));save_gray('cockle_relief.jpg',.5+.10*ln-.12*grow+.05*T(300,300)-.06*sc)
    # its inside: white, flushed with rose and brown toward one side; two marks where the muscles sat and the line that joins them
    x,z=(u-.5)*2,v;mm=np.zeros((H,W),np.float32);ed=mm.copy()
    for sx,r in((-1,.105),(1,.125)):d=np.sqrt(((x-sx*.56)/(r*1.1))**2+((z-.62)/r)**2)+.06*T(16,16);mm=np.maximum(mm,1-ss(.90,1.,d));ed=np.maximum(ed,np.exp(-((d-.97)/.05)**2))
    pal=np.exp(-((z-(.80-.05*np.cos(x*3)))/.006)**2)*(np.abs(x)<.54);c=A([.62,.575,.51])*np.exp(.05*T(9,9)+.04*T(120,4)+.03*T(60,120))[...,None];c=mix(c,A([.50,.33,.27]),(ss(-.2,1.1,x+.35*T(4,4))*ss(.98,.4,v)*.55)[...,None]);c=mix(c,A([.33,.215,.165]),(ss(.45,.05,v)*.45)[...,None]);c=mix(c,c*A([.80,.76,.72]),(mm*.8)[...,None]);c*=(1-.28*ed-.18*pal)[...,None];c*=(1-.10*T(200,3)*mm)[...,None];save_rgb('cockle_in.jpg',np.clip(c,.02,.88));save_gray('cockle_in_relief.jpg',.5-.20*mm+.08*ed-.10*pal+.03*T(70,6)*mm)
    # auger: v along the coil, u round the tube; cream, with a brown band broken into flames
    H2,W2=512,4096;v2=((np.arange(H2)+.5)/H2)[:,None];T2=lambda a,b:tile(H2,W2,a,b,rng);u2=((np.arange(W2)+.5)/W2)[None];fl=ss(-.1,.5,np.sin(u2*TA*150+1.2*T2(6,300)+3*np.sin(v2*TA))*.7+.5*T2(8,500))*(.35+.65*ss(.2,.7,np.cos((v2-.62)*TA)));c=mix(A([.60,.52,.41]),A([.36,.185,.085]),(fl*.95)[...,None])*np.exp(.10*T2(4,2400)+.07*T2(60,900))[...,None];c=mix(c,A([.60,.56,.49]),(ss(.3,.9,tfbm(H2,W2,6,60,rng,5))*.55)[...,None]);save_rgb('auger.jpg',np.clip(c,.02,.9))
    # turban: v round the tube (0 the seam), u along the coil (long, because the last turn is so much longer than the first)
    W2=4096;H2=512;v2=((np.arange(H2)+.5)/H2)[:,None];u2=((np.arange(W2)+.5)/W2)[None];w=u2*TA*46+2.6*tile(H2,W2,4,60,rng)+4*v2;fl=ss(.05,.42,np.sin(w)*.6+.7*tile(H2,W2,9,160,rng)+.25*tile(H2,W2,24,700,rng));gl=tile(H2,W2,3,1300,rng)*.6+tile(H2,W2,5,2000,rng)*.4;c=mix(A([.52,.44,.33]),A([.17,.085,.045]),(fl*.85)[...,None]);sp=np.cos(v2*TA*14)*.5+.5;c=mix(c,A([.60,.53,.43]),(sp**4*.35)[...,None])*np.exp(.13*gl+.10*tfbm(H2,W2,8,90,rng,4))[...,None];c=mix(c,A([.50,.47,.40]),(ss(.2,.8,tfbm(H2,W2,7,90,rng,5))*.45)[...,None]);c=mix(c,A([.10,.075,.05]),(ss(.6,1.,tfbm(H2,W2,30,500,rng,4))*.5)[...,None]);save_rgb('turban.jpg',np.clip(c,.02,.9))
    # cowrie: v along, u round; its back is where the sine of the turn is greatest (u=.75, see cowrie()). Spots and rings on the back, thinning out down the sides; the base and the slit pale
    H,W=1536,1536;v=((np.arange(H)+.5)/H)[:,None];an=-((np.arange(W)+.5)/W*TA)[None];up=np.sin(an)*np.ones((H,1));f=v*PI;P=p3(-np.cos(f)*1.6,np.sin(f)**.74*np.sin(an),np.sin(f)**.74*np.cos(an));n=noise3(P*3,5);back=ss(-.28,.30,up+.16*n);side=np.exp(-((up+.10+.10*n)/.22)**2);c=mix(A([.66,.60,.53]),A([.335,.205,.120]),back[...,None])*np.exp(.09*noise3(P*9,6)+.05*noise3(P*40,7))[...,None];c=mix(c,A([.44,.33,.26]),(side*.35)[...,None])
    M=430;ff=np.arccos(rng.uniform(-.985,.985,M));aa=rng.uniform(-.35,PI+.35,M);O_=p3(-np.cos(ff)*1.6,np.sin(ff)**.74*np.sin(aa),np.sin(ff)**.74*np.cos(aa));R_=rng.uniform(.030,.082,M)*np.where(np.sin(aa)>.2,1.1,.7);d=np.full((H,W),9.,np.float32);d2=d.copy();dk=np.zeros((H,W),np.float32);kept=[]
    for j in range(M):
        if any(np.linalg.norm(O_[j]-O_[i])<(R_[j]+R_[i])*1.12 for i in kept):continue
        kept.append(j);e=np.sqrt(((P-O_[j])**2).sum(-1))/R_[j]+.10*n;m=e<d;d2=np.where(m,d,np.minimum(d2,e));dk=np.where(m,(rng.random()<.32)*1.,dk);d=np.where(m,e,d)
    sp=1-ss(.72,1.0,d);c=mix(c,mix(A([.62,.555,.47]),A([.115,.055,.032]),dk[...,None]),(sp*.88*ss(-.30,.05,up))[...,None]);c=mix(c,A([.20,.105,.060]),(np.exp(-((d-1.12)/.16)**2)*.55*(1-dk)*ss(-.1,.2,up))[...,None]);ml=np.exp(-((an+PI*1.5-.35+.05*np.sin(v*9)+PI)%TA-PI)**2/.0030);c=mix(c,A([.50,.40,.29]),(ml*.5*back)[...,None]);c=mix(c,A([.30,.17,.12]),(np.exp(-(np.minimum(v,1-v)/.030)**2)*.6)[...,None]);save_rgb('cowrie.jpg',np.clip(c,.02,.88))
def cockleribs(u):
    """0..1: how high the ribs stand, u from hinge to hinge; 26 of them, a little closer at the sides"""
    x=(np.asarray(u)-.5)*2;p=x-.07*np.sin(x*PI);return (.5+.5*np.cos(p*PI*26))**.75
def sphere(name,m,f,gz,gw,target,H=1024,W=2048,colour=None,**k):
    """a closed lump: f(directions) gives the radius; its picture is laid round by longitude and latitude"""
    la=(np.arange(gz)+.5)/gz*PI;lo=(np.arange(gw))/gw*TA;D=np.stack([np.sin(la)[:,None]*np.cos(lo),-np.cos(la)[:,None]*np.ones(gw),np.sin(la)[:,None]*np.sin(lo)],-1);D[0]=(0,-1,0);D[-1]=(0,1,0);V=f(D)
    if colour is not None:
        a=(np.arange(H)+.5)/H*PI;b=(np.arange(W)+.5)/W*TA;E=np.stack([np.sin(a)[:,None]*np.cos(b),-np.cos(a)[:,None]*np.ones(W),np.sin(a)[:,None]*np.sin(b)],-1);save_rgb(m+'.jpg',np.clip(colour(E),.01,.9));mat(m,k.get('kind','stone'),k.get('color',(.3,.28,.25)),rough=k.get('rough',.8),spec=.35,tex=dict(color=m+'.jpg',scale=(1,1)),bump=None,dust=.6)
    return skin(name,m,V[:,::-1] if k.get('flip') else V,np.linspace(0,1,gz),target)
def stones(rng):
    """five stones. Veins are thin flat sheets that go right through the stone: on its skin nearly straight lines, crossing, sometimes broken off, a hair proud or sunk; the second is layered, no two layers alike"""
    O={};spec=[((.085,.034,.060),(.125,.118,.110),(.27,.25,.22),1),((.050,.024,.040),(.33,.30,.255),(.20,.175,.145),2),((.032,.020,.027),(.075,.072,.072),(.17,.165,.16),3),((.062,.040,.050),(.43,.395,.335),(.25,.215,.17),4),((.021,.011,.018),(.24,.145,.095),(.33,.24,.17),5)]
    for i,(r,a,b,sd) in enumerate(spec):
        r=np.array(r);a,b=np.array(a),np.array(b);pit=i==3;q0=np.random.default_rng(700+i);R=float(r.mean());ve=[]
        if i!=3:
            n0=nrm(q0.normal(0,1,3))
            for j in range((9,4,8,0,3)[i]):n_=nrm(n0+q0.normal(0,.28 if j%3 else 1.2,3));ve.append((n_,q0.uniform(-.75,.75)*R,R*q0.choice([.006,.010,.020,.042],p=[.35,.3,.2,.15]),q0.uniform(-.1,.7),q0.uniform(0,99)))
        ed=np.sort(q0.uniform(-1.3,1.3,26));lay=nrm(np.array([.22,1,.12]))
        def veins(P):
            m=np.zeros(P.shape[:-1])
            for n_,d,w,br,s in ve:
                e=np.sum(P*n_,-1)-d+R*.030*noise3(P/R*1.6+s,sd)+R*.008*noise3(P/R*7+s,sd+1);x=noise3(P/R*1.3+s*3,sd+2);k=(1-ss(.55,1.,np.abs(e)/(w*(.75+.5*noise3(P/R*3+s,sd+3)))))*ss(-.25-br*.5,-.10-br*.5,x);m=np.maximum(m,k)
            return m
        def layers(P):
            h=np.sum(P*lay,-1)/r[1]+.10*noise3(P/R*1.4,sd+5)+.03*noise3(P/R*5,sd+6);j=np.searchsorted(ed,h);ha=_h(j,sd);j2=np.clip(j,0,len(ed)-1);d=np.minimum(np.abs(h-ed[j2]),np.abs(h-ed[np.clip(j-1,0,len(ed)-1)]));return ha,d
        def raw(D):
            q=np.sign(D)*np.abs(D)**.92;l=1+.13*fbm3(D*1.1+sd*9,sd,3)+.018*fbm3(D*5+sd*3,sd+9,3)+.0030*fbm3(D*26,sd+20,3)
            for n_,d in fl:l=np.minimum(l,mix(l,d/np.maximum(np.sum(D*n_,-1),.05),.85)*(1) if True else l)      # flats where it broke once
            if pit:l=l-.075*ss(.12,.55,noise3(D*7+3,40))-.05*ss(.15,.5,noise3(D*17,41))-.03*ss(.2,.5,noise3(D*41,43))+.02*fbm3(D*30,42,2)
            return q*r*l[...,None]
        fl=[(nrm(q0.normal(0,1,3)),q0.uniform(.90,1.02)) for _ in range(3)]
        def f(D):
            V=raw(D);o=nrm(V/r**2);h=0
            if ve:h=h+veins(V)*(.00030 if i in(0,4) else -.00028)*(R/.05)**.5
            if i==1:ha,d=layers(V);h=h+.0006*ha-.0006*np.exp(-(d/.022)**2)
            V=V+o*np.asarray(h)[...,None] if np.ndim(h) else V;V[...,1]=np.maximum(V[...,1],-r[1]*.75);V[...,1]+=r[1]*.70;return V
        def col(E):
            P=raw(E);n=fbm3(E*2.2+sd*9,sd+50,5,.6);g=fbm3(P*900,sd+60,3,.7);sp=noise3(P*2600,sd+61);c=mix(a,b,ss(-.5,.8,n)[...,None])*np.exp(.26*g+.16*sp)[...,None];c=mix(c,c*2.1+.02,(ss(.55,.75,noise3(P*1500,sd+62))*.35)[...,None])
            if i==1:ha,d=layers(P);c=mix(a,b,np.clip(.5+.75*ha,0,1)[...,None])*np.exp(.16*g+.10*sp+.10*ha)[...,None];c*=(1-.45*np.exp(-(d/.016)**2))[...,None];c=mix(c,np.array([.30,.17,.09]),(ss(.45,.9,ha)*.5)[...,None])
            if ve:c=mix(c,np.array([.47,.45,.41])*np.exp(.12*sp+.15*n)[...,None],(veins(P)*.86)[...,None])
            if pit:c=c*(1-.6*ss(.1,.5,noise3(E*7+3,40)))[...,None]*(1-.4*ss(.15,.5,noise3(E*17,41)))[...,None]
            wet=ss(-.35,-.75,E[...,1]+.12*n);return c*(1-.35*wet)[...,None]
        O[f'stone{i+1}']=[sphere(f'stone{i+1}',f'stone{i+1}',f,480,720,[150e3,90e3,60e3,150e3,45e3][i],*((1024,2048) if i in(0,1,3) else (640,1280)),col)]
    return O
def _h(j,sd):x=np.sin(np.asarray(j)*12.9898+sd*3.1)*43758.5453;return (x-np.floor(x))*2-1
def cockle(name,up,rng):
    """one valve, 48 mm wide. Its edge is a nearly round line through the hinge; every earlier edge is the same line, smaller, and turned in about the hinge, as such a shell grows: so all ribs fan out from the beak"""
    nt,k=130,26*14+1;t=np.linspace(.012,1,nt);u=np.linspace(0,1,k);w=(u-.5)*2;S=.0245;ph=w*PI*.985;X=np.sin(ph)*S*(1+.03*np.cos(ph)+.05*np.sin(ph));Z=(1+np.cos(ph))*S*.93;hin=ss(.80,1.,np.abs(w));Z=Z+hin*.0015
    tn=lambda q:np.clip(-1.02*np.log(np.maximum(q,1e-3)),0,2.75);al=tn(t)[:,None];rb=cockleribs(u);gr=np.zeros(nt)
    for g0 in(.38,.55,.68,.79,.87,.94):gr-=np.exp(-((t-g0)/.0055)**2)
    base=p3(X[None]*t[:,None]*(1-.10*(al/2.75)),Z[None]*t[:,None]*np.sin(al),Z[None]*t[:,None]*np.cos(al));edge=ss(.93,1.,t)[:,None];base[...,1]-=.0016*edge**2
    N=nrm(np.cross(np.gradient(base,axis=0),np.gradient(base,axis=1)));N=N*np.sign(N[nt*2//3,k//2,1]);amp=.00068*t[:,None]**.85*(1-.55*hin[None]);O=base+N*(amp*(rb[None]-.35)+.00016*gr[:,None]*t[:,None]+.00008*noise3(p3(t[:,None]*60,w[None]*9,0),3)*t[:,None])[...,None]
    th=.00125*(.45+.75*t[:,None]);innr=ss(.90,.985,t)[:,None];I=base-N*(th+.0011*hin[None]*(1-.3*t[:,None])-.00040*(rb[None]-.5)*innr*2.-.00045*np.exp(-(((np.abs(w)-.56)/.11)[None]**2+((t-.62)/.10)[:,None]**2)**2))[...,None]
    g=Geo();F=np.stack([(i:=np.arange(nt-1)[:,None]*k+np.arange(k-1)[None]),i+1,i+k+1,i+k],-1).reshape(-1,4);z=nt*2//3;ok=np.cross(O[z,k//2+1]-O[z,k//2],O[z+1,k//2]-O[z,k//2])[1]>0;Fo=F if ok else F[:,::-1];uv=p3(u[None],t[:,None]).reshape(-1,2);g.add(O.reshape(-1,3),Fo,uv=uv,m=0,ao=np.clip(.72+.28*rb[None]*np.ones((nt,1)),0,1));g.add(I.reshape(-1,3),Fo[:,::-1],uv=uv,m=1)
    def strip(a,b,m,vv,flip):
        n=len(a);x=np.linspace(0,1,5)[:,None,None];bul=np.sin(x*PI)*.00022;d=nrm(a-np.roll(a,3,0)) if False else 0;q=a[None]*(1-x)+b[None]*x;o=nrm(q.mean(0)-np.array([0,.004,S*.9]));q=q+o[None]*bul;f=np.stack([(i:=np.arange(4)[:,None]*n+np.arange(n-1)[None]),i+1,i+n+1,i+n],-1).reshape(-1,4);g.add(q.reshape(-1,3),f if flip else f[:,::-1],uv=p3(np.broadcast_to(vv[0],(5,n)),np.broadcast_to(vv[1],(5,n))).reshape(-1,2),m=m)
    strip(O[-1],I[-1],0,(u,.96),ok);strip(O[:,0],I[:,0],1,(.02,t*.5+.4),not ok);strip(O[:,-1],I[:,-1],1,(.98,t*.5+.4),ok)
    # the hinge: a narrow plate under the beak with two teeth in the middle and one at each side
    n=60;x=np.linspace(-1,1,n);w_=.0086;y0=-.0008;pl=lambda q:p3(x*w_,y0+0*x-.0012*q+(.0013*np.exp(-((np.abs(x)-.10)/.045)**2)+.0008*np.exp(-((np.abs(x)-.72)/.06)**2)-.0009*np.exp(-(x/.045)**2))*(q>.2)*(q<.9),(.0010+q*.0030*(1-.93*x**2)))
    q=np.array([0,.15,.3,.45,.6,.75,.9,1.]);V=np.stack([pl(a) for a in q]);V[...,1]=-V[...,1]*0+ (V[...,1]);f=np.stack([(i:=np.arange(len(q)-1)[:,None]*n+np.arange(n-1)[None]),i+1,i+n+1,i+n],-1).reshape(-1,4);g.add(V.reshape(-1,3),f,uv=p3(np.broadcast_to(x*.1+.5,(len(q),n)),np.broadcast_to(q[:,None]*.05+.30,(len(q),n))).reshape(-1,2),m=1);g.add((V+[0,.0011,0]).reshape(-1,3),f[:,::-1],uv=np.full((len(q)*n,2),.3),m=1)
    P=np.concatenate(g.V)
    for i in range(len(g.V)):
        q=g.V[i]-np.array([0,0,S*.93])
        if up:q=q*[1,-1,-1];c,s=math.cos(.13),math.sin(.13);q=np.stack([q[:,0],q[:,1]*c-q[:,2]*s,q[:,1]*s+q[:,2]*c],1)
        g.V[i]=q
    lo=np.concatenate(g.V)[:,1].min()
    for i in range(len(g.V)):g.V[i]=g.V[i]-[0,lo+(.0012 if up else .0010),0]
    return g.obj(name,['cockle','nacre'],sharp=70)
def coil(name,m,turns,k,wid,rise,size,cols,rib,rng,axis_tilt,lip=1.12,tall=1.12,steps=70,flat=1.):
    """a snail's house: a tube that grows by k at every turn round an axis; open at its mouth"""
    n=int(turns*steps);th=np.linspace(-turns*TA,0,n);g_=k**(th/TA);a=np.linspace(0,TA,cols,endpoint=False);ph=a-PI*.0;cr=np.cos(ph);sr=np.sin(ph);cr,sr=[np.sign(q)*np.abs(q)**flat for q in(cr,sr)];sh=1+.10*np.cos(3*ph+.6)
    li=1+(lip-1)*ss(-.35,0,th);r=wid*li[:,None]*sh[None]*(1+rib(th[:,None],ph[None])+.004*np.sin(th[:,None]*61+2*np.cos(ph[None]*2))*np.sin(th[:,None]*7.3)**2);x=(1+r*cr[None])*g_[:,None];y=(-rise*1.0+r*sr[None]*tall)*g_[:,None];V=np.stack([x*np.cos(th)[:,None],y,x*np.sin(th)[:,None]],-1)*size
    g=Geo();F=grid(n,cols);j=np.tile(np.arange(cols),n-1);i=np.repeat(np.arange(n-1),cols);u=lambda i,j:np.stack([i/n*1.,j/cols],-1);uvc=np.stack([u(i,j),u(i,j+1),u(i+1,j+1),u(i+1,j)],1);T=V.reshape(-1,3);P=np.cross(T[F[:,1]]-T[F[:,0]],T[F[:,3]]-T[F[:,0]]);c=T.reshape(n,cols,3).mean(1)[i];out=np.sum(P*(T[F[:,0]]-c),1)
    if np.median(out)<0:F=F[:,::-1];uvc=uvc[:,::-1]
    # the inside, seen through the mouth: the same tube a little narrower, for the last turn
    L_=min(60,steps);q=n-L_;ce=V.mean(1,keepdims=True);In=(ce+(V-ce)*np.interp(np.arange(n),[n-L_,n-8,n-1],[.90,.92,.97])[:,None,None])[q:];g.add(T,F,uvc=uvc,m=0);Fi=grid(L_,cols)
    g.add(In.reshape(-1,3),Fi[:,::-1] if np.median(out)>0 else Fi,m=1);E=np.concatenate([V[-1],mix(V[-1],In[-1],.5)+(V[-1]-V[-3]).mean(0)*.35,In[-1]]);f=grid(3,cols);g.add(E,f if np.median(out)>0 else f[:,::-1],uv=np.tile([[.99,.5]],(3*cols,1)),m=1);R=rotm(axis_tilt)
    A=np.concatenate(g.V)@R.T;lo=A.min(0);mid=(A.min(0)+A.max(0))/2
    for i in range(len(g.V)):g.V[i]=g.V[i]@R.T-np.array([mid[0],lo[1]+.0012,mid[2]])
    return g.obj(name,[m,'lipwhite'])
def rotm(e):
    X,Y,Z=e;cx,sx,cy,sy,cz,sz=math.cos(X),math.sin(X),math.cos(Y),math.sin(Y),math.cos(Z),math.sin(Z);return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
def cowrie():
    """a cowrie, slit side down; 39 mm. The back is a smooth dome, the base nearly flat, its two lips toothed"""
    gz,gw=300,420;t=np.linspace(0,1,gz);f=t*PI;a=-np.arange(gw)/gw*TA;R=np.sin(f)**.74;x=-np.cos(f)*.0195*(1+.05*np.sin(f));ca,sa=np.cos(a),np.sin(a);w=.0125*R*(1+.12*np.cos(f));y=np.where(sa>0,np.abs(sa)**.92*.0126,-np.abs(sa)**.50*.0040);V=np.zeros((gz,gw,3));V[...,0]=x[:,None];V[...,2]=ca[None]*w[:,None]*(1+.035*(sa<.1));V[...,1]=y[None]*R[:,None]*(1+.10*np.cos(f+.4)*(sa>0)[...,None].T if False else 1)
    c0=.0014*np.sin(f*1.2)[:,None]+.0010*np.cos(f*2)[:,None];q=ca*w[:,None]-c0;fa=np.sin(f)[:,None]**.5;sl=np.where(sa<0,np.exp(-(q/.00095)**4),0)*fa;ph=(x*TA/.00165)[:,None]+q*260*np.sign(q);te=np.where(sa<0,np.exp(-((np.abs(q)-.0023)/.0013)**2),0)*(np.cos(ph)*.5+.5)**1.4*fa;lipz=np.where(sa<0,np.exp(-((np.abs(q)-.0022)/.0016)**2),0)*fa;V[...,1]+=.0060*sl+.0006*te-.0005*lipz+.0040;V[...,1]-=V[...,1].min()+.0009;hol=1-.8*sl*np.ones((gz,gw));return skin('cowrie','cowrie',V[:, ::-1] if False else V,t,90000,hol)
def coral(rng):
    """a broken piece of staghorn coral, 12 cm: branches that run into each other, small cups all over, the broken end full of pores"""
    pass
    seg=[]
    def br(p,d,r,l,lev):
        b=nrm(rng.normal(0,1,3));n=9;c=curve([p,p+d*l*.5+b*l*.10,p+d*l+b*l*.05],n);x=np.linspace(0,1,n);seg.append((c,r*np.interp(x,[0,.1,.8,1],[1.08,1,.82,.62])));T,N,B=frames(c)
        if lev<2:
            for i in range(int(rng.integers(2,4)) if lev else 4):q=rng.uniform(.30,.92);j=min(n-2,int(q*(n-1)));a=rng.uniform(0,TA) if lev else i*2.1;o=N[j]*math.cos(a)+B[j]*math.sin(a);o[1]*=.65;br(c[j],nrm(T[j]*.8+o*.85),r*rng.uniform(.70,.82),l*rng.uniform(.48,.72),lev+1)
    d0=nrm(np.array([1,.05,.1]));p0=np.array([-.060,.010,0]);br(p0,d0,.0088,.088,0);P=np.concatenate([c for c,_ in seg]);cell=.00062;n,ax,D=field(P.min(0)-.014,P.max(0)+.014,cell)
    for c,r in seg:paint(D,ax,cell,c,r,.0042)
    X,Y,Z=np.meshgrid(*ax,indexing='ij');q=p3(X,Y,Z);near=np.abs(D)<.004;D[near]+=(.00075*noise3(q[near]*150,5)+.00035*noise3(q[near]*420,6)).astype(np.float32)
    # broken off: a rough, slanting face
    g_=np.sum((q-(p0+d0*.004))*nrm(d0*1.+np.array([0,.28,.18])),-1);cut=near|(D<0);e=np.full(D.shape,-1.,np.float32);e[cut]=(-(g_[cut]+.0016*noise3(q[cut]*330,7)+.0010*noise3(q[cut]*900,8)));D=np.maximum(D,e);del X,Y,Z,q
    V,F=skinof(D,ax);N=normals(V,F);f_=np.sum((V-(p0+d0*.004))*nrm(d0+np.array([0,.28,.18])),-1)<.0030;f_&=(N@d0)<-.35;g=Geo();gr=noise3(V*700,9);g.add(V,F,m=np.where(f_[F[:,0]],2,0),ao=np.clip(.86+.25*gr,.5,1))
    # the cups: one beside the other, each a short tube with a star of six walls inside
    from mathutils.kdtree import KDTree
    A_=np.linalg.norm(np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]),axis=1)/2;i=rng.choice(len(F),30000,p=A_/A_.sum());b=rng.random((30000,1));p=mix(V[F[i,0]],V[F[i,2]],b);nn=nrm(N[F[i,0]]);ok=~f_[F[i,0]];p,nn=p[ok],nn[ok];kd=KDTree(len(p));[kd.insert(q,j) for j,q in enumerate(p)];kd.balance();dead=np.zeros(len(p),bool);keep=[];sz=rng.uniform(.00045,.00082,len(p))
    for j in range(len(p)):
        if dead[j]:continue
        keep.append(j)
        for _,h,d in kd.find_range(p[j],.0019):dead[h]=True
    keep=np.array(keep);p,nn,s=p[keep],nn[keep],sz[keep];tip=nrm(p-P[np.argmin(((p[:,None]-P[None])**2).sum(-1),1)]);grow=nrm(np.array([1.,.25,.1]));o=nrm(nn+grow*rng.uniform(.25,.75,(len(p),1)));e1=nrm(np.cross(o,(.1,.9,.3)));e2=np.cross(o,e1);K=10;a=np.arange(K)/K*TA;M=len(p);r=np.array([2.7,1.9,1.45,1.18,.86,.62,.50]);z=np.array([-.45,.10,.62,.98,1.05,.62,-.10]);w=1+.10*rng.normal(0,1,(M,1,K));st=1
    Q=p[:,None,None]+(np.cos(a)[None,None]*r[None,:,None]*w*st)[...,None]*(e1*s[:,None])[:,None,None]+(np.sin(a)[None,None]*r[None,:,None]*w*st)[...,None]*(e2*s[:,None])[:,None,None]+(z[None,:,None]*np.ones((M,1,K)))[...,None]*(o*s[:,None])[:,None,None];Q=np.concatenate([Q,np.repeat((p+o*s[:,None]*.0)[:,None,None],K,2)],1);L=len(r)+1;I=np.arange(M)[:,None,None]*L*K+np.arange(L-1)[None,:,None]*K;j=np.arange(K)[None,None];f=np.stack([I+j,I+(j+1)%K,I+K+(j+1)%K,I+K+j],-1).reshape(-1,4);g.add(Q.reshape(-1,3),f,m=np.tile(np.repeat([0,0,0,0,0,1,1],K),M),ao=np.tile(np.repeat([.8,.85,.95,1,1,.5,.25,.2],K),M))
    # pores of the broken end
    i=np.nonzero(f_)[0];i=rng.choice(i,min(520,len(i)),False)
    for q in i:
        o=N[q];e1=nrm(np.cross(o,(.1,.9,.3)));e2=np.cross(o,e1);r=rng.uniform(.00016,.00042);b=np.arange(7)/7*TA;R=np.stack([V[q]+o*h+(np.cos(b)[:,None]*e1+np.sin(b)[:,None]*e2)*r*x for x,h in((1.25,.00006),(1.0,.00009),(.6,.00005),(.02,.00003))]);g.add(R.reshape(-1,3),grid(4,7),m=np.repeat([2,1,1],7))
    P=g.corners();lo=np.sort(P[:,1])[200];mid=(P.min(0)+P.max(0))/2
    for i in range(len(g.V)):g.V[i]=g.V[i]-[mid[0],lo+.0015,mid[2]]
    return g.obj('coral',['coral','coraldark','coralcut'])
def drift(rng):
    """two pieces of driftwood. Their ends were broken long ago and the sea has rounded them: the grain runs out at the end, as in any piece of wood"""
    P=curve([(-.86,.085,.03),(-.5,.075,-.03),(-.1,.09,-.02),(.35,.080,.05),(.84,.060,.02)],80);R=np.interp(np.linspace(0,1,80),[0,.06,.14,.5,.9,1],[.088,.083,.079,.066,.052,.047]);kn=[(.28,.30,.024),(.52,.12,.022),(.70,.42,.017),(.40,.78,.016),(.62,.90,.019),(.18,.60,.018)]
    A,f=body('driftA','driftA',P,R,rng,'drift','driftA',170000,4096,1024,1400,320,('worn','broken'),knots=kn,oval=.05,capamp=(1.,.75));n=0
    for ky,kx,r in kn:
        i=int(ky*(len(f['S'])-1));a=kx*TA;d=f['N'][i]*math.cos(a)+f['B'][i]*math.sin(a)
        if d[1]<.05:continue          # (none underneath, or the log would stand on it)
        O,_=branch(f'driftA_{n}',f,i,a,r*.82,r*rng.uniform(1.3,3.0),rng,'drift',f'driftA_{n}',.75,rng.normal(0,.25),('broken','worn')[n%2],r*1.15);A+=O;n+=1
    P=curve([(-.44,.022,.02),(-.2,.035,-.02),(.05,.030,.0),(.28,.045,.05),(.46,.030,.03)],80);R=np.interp(np.linspace(0,1,80),[0,.3,1],[.024,.020,.013])
    B,f=body('driftB','driftB',P,R,rng,'drift','driftB',80000,3072,512,1100,170,('worn','broken'),knots=[(.42,.20,.014),(.7,.55,.008)],capamp=(1.,1.3));i=int(.40*len(f['S']));a=math.atan2(*[nrm(np.array([.0,.30,-.95]))@f[q][i] for q in('B','N')])
    O,h=branch('driftB_0',f,i,a,.0132,.30,rng,'drift','driftB_0',1.05,.22,'broken',.017,34000,H=2048,gz=520,gw=130,capamp=(1,1.2));B+=O;i=int(.55*len(h['S']));O,_=branch('driftB_1',h,i,2.2,.0065,.045,rng,'drift','driftB_1',.9,0,'worn',.008);B+=O
    i=int(.70*len(f['S']));a=math.atan2(*[nrm(np.array([.0,.9,.4]))@f[q][i] for q in('B','N')]);O,_=branch('driftB_2',f,i,a,.0080,.028,rng,'drift','driftB_2',.8,0,'broken',.010);B+=O
    for O in(A,B):
        lo=min(min(v.co.z for v in o.data.vertices) for o in O)
        for o in O:sh=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',sh);q=sh.reshape(-1,3);q[:,2]-=lo+.008;o.data.vertices.foreach_set('co',q.ravel());o.data.update()
    return dict(driftA=A,driftB=B)
def weedpic(rng):
    """the heap's own skin, .5 m square, repeating: ribbons of sea grass lying over each other, wet and dark, sand in the gaps"""
    from PIL import Image,ImageDraw
    N=2048;dot=.5/N;L=np.array([[.050,.038,.019],[.036,.032,.015],[.075,.052,.025],[.024,.020,.013],[.095,.066,.033],[.040,.043,.017],[.13,.095,.052]]);im=Image.new('RGB',(N,N),(20,16,10));hh=Image.new('L',(N,N),40);d=ImageDraw.Draw(im);e=ImageDraw.Draw(hh);M=7600
    for i in range(M):
        ln=rng.uniform(.03,.20)/dot;n=9;a=rng.normal(0,.55)+(PI if rng.random()<.5 else 0);t=np.linspace(0,1,n);an=a+rng.normal(0,.8)*t+.4*np.sin(t*rng.uniform(1,5)+rng.uniform(0,6));x=rng.uniform(0,N)+np.concatenate([[0],np.cumsum(np.cos(an[1:]))])*ln/n;y=rng.uniform(0,N)+np.concatenate([[0],np.cumsum(np.sin(an[1:]))])*ln/n;w=int(rng.uniform(.0013,.0036)/dot);c=L[rng.integers(len(L))]*np.exp(rng.normal(0,.25));q=.35+.65*(i/M);z=int(60+150*i/M+rng.uniform(-20,40));f=lambda c:tuple(int(v) for v in lin2srgb(np.clip(c,0,.8))*255);c0=c*q
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                X=x+ox;Y=y+oy
                if X.max()<-9 or X.min()>N+9 or Y.max()<-9 or Y.min()>N+9:continue
                P=list(zip(X,Y));s_=[(a_+1.5,b_+2.5) for a_,b_ in P];d.line(s_,fill=f(c0*.25),width=w+4,joint='curve');d.line(P,fill=f(c0),width=w,joint='curve');d.line(P,fill=f(c0*1.45),width=max(1,w//4));e.line(s_,fill=max(0,z-60),width=w+3,joint='curve');e.line(P,fill=z,width=w,joint='curve');e.line(P,fill=max(0,z-14),width=max(1,w//5))
    A=np.asarray(im,np.float32)[::-1]/255;A=np.where(A<=.04045,A/12.92,((A+.055)/1.055)**2.4);h=np.asarray(hh,np.float32)[::-1]/255;T=lambda y,x:tile(N,N,y,x,rng,True);sa=ss(.25,.75,T(5,5)*.6+T(17,17)*.5-1.2*(h-.45))*np.clip(.6+.7*T(500,500),0,1);A=mix(A*np.exp(.10*T(700,700))[...,None],np.array([.40,.32,.235])*np.exp(.22*T(900,900))[...,None],(sa*.80)[...,None]);save_rgb('weedmat.jpg',np.clip(A,.004,.8),89);save_gray('weedmat_relief.jpg',np.clip(.12+.75*h+.05*sa*T(800,800),0,1),87)
def weed(rng):
    """the line the last tide left, 2.4 m along x: a wet, matted heap of sea grass lying flat, thinning out to ragged edges; over it loose ribbons, sprigs of brown weed with their bladders, crumbs of dried foam at the
       sea's side, sand, bits of shell, leaf and stick"""
    g=Geo();L=2.4;W=TA/L;mid=lambda x:.10*np.sin(x*W)+.045*np.sin(2*x*W+1)+.03*np.sin(5*x*W+2);per=lambda x,z,f,s:noise3(p3(np.cos(x*W)*L/TA*f,np.sin(x*W)*L/TA*f,z*f+s),int(s));wid=lambda x,sg:np.clip(.088+.034*np.sin(3*x*W+1+sg)+.040*np.sin(7*x*W+sg*2)+.016*np.sin(19*x*W+sg*5),.012,.2)
    def pile(x,z):
        x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float));e=z-mid(x);w=np.where(e<0,wid(x,-1),wid(x,1));t=np.abs(e)/w;h=.021*np.clip(1-t**1.7,-1,1)*np.clip(.62+.38*np.sin(3*x*W+1)+.30*np.sin(8*x*W),.22,1.3);return h+(.0062*per(x,z,17,3)+.0038*per(x,z,48,5)+.0018*per(x,z,120,7))*ss(1.6,.6,t)-.0012
    nx,nz=760,150;x=np.linspace(-L/2,L/2,nx)[:,None];z=mid(x)+np.linspace(-.23,.23,nz)[None];h=pile(x,z);V=p3(x,h,z);F=np.stack([(i:=np.arange(nx-1)[:,None]*nz+np.arange(nz-1)[None]),i+1,i+nz+1,i+nz],-1).reshape(-1,4);F=F[h.ravel()[F].max(1)>-.0015];g.add(V.reshape(-1,3),F,uv=p3(x*2/1.2*1.2/1.*1.,(z)*2.).reshape(-1,2),m=4,ao=np.clip(.75+.02/.005*0+.35*(h-boxblur(h.astype(np.float32),6,6))/.004,.45,1))
    # loose ribbons: smooth bends, lying on the heap, some reaching out over the sand
    n=34;M=2300;s=np.linspace(0,1,n)[None];x=rng.uniform(-L/2,L/2,M)[:,None];z=mid(x)+rng.normal(0,.075,(M,1))*(1+1.1*(rng.random((M,1))<.16));a=rng.normal(0,.7,(M,1))+PI*(rng.random((M,1))<.5);ln=rng.uniform(.05,.40,(M,1));tu=a+rng.normal(0,1.0,(M,1))*s+.55*np.sin(s*rng.uniform(1.5,5.5,(M,1))+rng.uniform(0,6,(M,1)));px=x+np.cumsum(np.cos(tu),1)*ln/n;pz=z+np.cumsum(np.sin(tu),1)*ln/n;up=rng.random((M,1));h=np.maximum(pile(px,pz),.0003)+.0008+.0032*up*(.5+.5*np.sin(s*rng.uniform(3,9,(M,1))+up*40))+.022*(rng.random((M,1))<.045)*ss(.6,1,s)**2*rng.random((M,1))
    c=p3(px,h,pz)
    for _ in range(3):c[:,1:-1,1]=(c[:,:-2,1]+2*c[:,1:-1,1]+c[:,2:,1])/4
    T=nrm(np.gradient(c,axis=1));b=nrm(np.cross(T,(0,1,0)));ro=.42*np.sin(s*rng.uniform(1,7,(M,1))+rng.uniform(0,6,(M,1)))+rng.normal(0,.16,(M,1));o=np.cross(b,T);b,o=b*np.cos(ro)[...,None]+o*np.sin(ro)[...,None],o*np.cos(ro)[...,None]-b*np.sin(ro)[...,None];w=rng.uniform(.0014,.0036,(M,1))*np.interp(s,[0,.04,.9,1],[.6,1,.9,.25]);cu=w*rng.uniform(-.1,.5,(M,1));V=np.stack([c-b*w[...,None]+o*cu[...,None],c,c+b*w[...,None]+o*cu[...,None]],2);V[...,1]=np.maximum(V[...,1],.0004);i=np.arange(M)[:,None,None]*n*3+np.arange(n-1)[None,:,None]*3+np.arange(2)[None,None];q=rng.integers(0,8,M)[:,None,None];g.add(V.reshape(-1,3),np.stack([i,i+1,i+4,i+3],-1).reshape(-1,4),uv=p3((q+np.array([.1,.5,.9])[None,None])/8,s[...,None]).reshape(-1,2),m=0)
    for i in range(44):   # the brown weed
        x=rng.uniform(-L/2,L/2);z=mid(x)+rng.normal(0,.075);p=np.array([x,max(0,pile(x,z))+.003,z])
        for j in range(int(rng.integers(3,8))):
            a=rng.uniform(0,TA);l=rng.uniform(.05,.17);d=np.array([math.cos(a),0,math.sin(a)]);nn=26;c=curve([p,p+d*l*.35+rng.normal(0,.012,3)*[1,0,1],p+d*l*.7+rng.normal(0,.018,3)*[1,0,1],p+d*l+rng.normal(0,.025,3)*[1,0,1]],nn);c[:,1]=np.maximum(pile(c[:,0],c[:,2]),0)+.0022+.004*rng.random()*np.sin(np.linspace(0,PI,nn));tube(g,c,np.linspace(.0011,.0006,nn),7,m=1)
            for q in range(int(l*210)):
                f=rng.integers(1,nn-1);o=nrm(rng.normal(0,1,3)*[1,.35,1]);b=c[f]
                if rng.random()<.24:
                    e=b+o*.006;r=rng.uniform(.0014,.0029);e[1]=max(e[1],r*.8);t=np.linspace(0,PI,8);tube(g,np.array([b,e-o*r*.9]),[.0004,.0004],5,m=1);tube(g,e-o*(np.cos(t)*r*1.08)[:,None],np.sin(t)*r+.00004,12,m=1)
                else:
                    m=9;s=np.linspace(0,1,m);le=rng.uniform(.010,.028);cc=b+o*le*s[:,None]+np.array([0,-1,0])*le*.35*s[:,None]**2;cc[:,1]=np.maximum(cc[:,1],np.maximum(pile(cc[:,0],cc[:,2]),0)+.0008);bb=nrm(np.cross(o,np.array([0,1,0])+rng.normal(0,.35,3)));wv=(.10+.02*np.sin(s*40))*np.interp(s,[0,.2,.5,.8,1],[.25,.85,1,.7,.05])*le;k=np.arange(m-1)*3;V=np.stack([cc-bb*wv[:,None]+[0,.0006,0],cc,cc+bb*wv[:,None]+[0,.0006,0]],1).reshape(-1,3);g.add(V,np.concatenate([np.stack([k+h,k+h+1,k+h+4,k+h+3],1) for h in(0,1)]),m=2)
    def bits(M,sp,lo,hi,asp,m,uvf,lift=.0008,bow=.12):   # small curved flakes: 4 x 4 corners
        x=rng.uniform(-L/2,L/2,M);z=mid(x)+rng.normal(0,sp,M);a=rng.uniform(0,TA,M);l=rng.uniform(lo,hi,M);w=l*rng.uniform(*asp,M);t=np.linspace(-1,1,4);U,Vv=np.meshgrid(t,t,indexing='ij');ro=1+.25*noise3(p3(U[None]*1.3+np.arange(M)[:,None,None]*3.1,Vv[None]*1.3,0),8);X=U[None]*l[:,None,None]/2*ro;Y=Vv[None]*w[:,None,None]/2*ro;ti=rng.normal(0,.20,(2,M))[...,None,None];hh=np.maximum(pile(x,z),0)[:,None,None]+lift+bow*l[:,None,None]*(1-U[None]**2)*.5*rng.choice([-1,1],M)[:,None,None]+X*ti[0]+Y*ti[1];ca,sa=np.cos(a)[:,None,None],np.sin(a)[:,None,None];V=p3(x[:,None,None]+X*ca-Y*sa,np.maximum(hh,.0004),z[:,None,None]+X*sa+Y*ca);i=np.arange(M)[:,None,None]*16+np.arange(3)[None,:,None]*4+np.arange(3)[None,None];g.add(V.reshape(-1,3),np.stack([i,i+1,i+5,i+4],-1).reshape(-1,4),uv=uvf(M,U,Vv).reshape(-1,2),m=m)
    bits(90,.10,.02,.10,(.05,.16),3,lambda M,U,V:p3((rng.integers(0,8,M)[:,None,None]+.5+V[None]*.4)/8,.35+U[None]*.1),.003,.08);bits(230,.13,.003,.016,(.4,1.),5,lambda M,U,V:p3(rng.uniform(.2,.8,M)[:,None,None]+U[None]*.03,rng.uniform(.5,.9,M)[:,None,None]+V[None]*.03),.0014,.22)
    for i in range(26):   # sticks
        x=rng.uniform(-L/2,L/2);z=mid(x)+rng.normal(0,.09);a=rng.normal(0,.9);l=rng.uniform(.03,.15);q=np.linspace(-.5,.5,14);X=x+np.cos(a)*q*l;Z=z+np.sin(a)*q*l+.004*np.sin(q*7+i);r=rng.uniform(.0010,.0032);h=np.maximum(pile(X,Z),0).max()+r*.7;tube(g,p3(X,h+q*rng.normal(0,.05)*l,Z),r*(1+.12*np.sin(q*23+i)),9,m=6)
    # crumbs of dried foam along the seaward edge, in broken lines
    M=2600;x=rng.uniform(-L/2,L/2,M);li=rng.integers(0,3,M);z=mid(x)+wid(x,1)+np.array([.012,.045,.10])[li]+.014*per(x,0*x+li,9,11)+rng.normal(0,.0022,M);ok=per(x,0*x+li*3.,6,13)>-.12;x,z=x[ok],z[ok];r=.0004*np.exp(rng.exponential(.55,len(x))).clip(1,5);K=7;a=np.arange(K)/K*TA;V=np.stack([p3(x[:,None]+np.cos(a)*r[:,None]*q,np.maximum(pile(x,z),0)[:,None]+r[:,None]*h-.0001,z[:,None]+np.sin(a)*r[:,None]*q) for q,h in((1,0),(.85,.38),(.45,.62),(.02,.68))],1);i=np.arange(len(x))[:,None,None]*4*K+np.arange(3)[None,:,None]*K;j=np.arange(K)[None,None];g.add(V.reshape(-1,3),np.stack([i+j,i+K+j,i+K+(j+1)%K,i+(j+1)%K],-1).reshape(-1,4),m=7)
    return g.obj('weed',['seagrass','sargasso','sargleaf','leaf_dead','weedmat','cockle','stickwood','foamdry'])
def materials(rng):
    import fronds as FR;CR.materials();FR.materials();shellpics(rng);weedpic(np.random.default_rng(55));mat('weedmat','leaf',(.055,.043,.024),rough=.42,spec=.5,dust=.3,tex=dict(color='weedmat.jpg',bump='weedmat_relief.jpg',scale=(1,1)));mat('stickwood','bark',(.12,.085,.06),rough=.8,spec=.3,bump=dict(type='grain',size=.0012,depth=.0003));mat('foamdry','salt' if 'salt' in KINDS else 'stone',(.55,.52,.46),rough=.95);H,W=1024,512;c=[]
    for i in range(8):
        r=np.random.default_rng(200+i);w=64;b=np.array([[.050,.040,.020],[.075,.055,.026],[.035,.034,.016],[.12,.085,.042],[.028,.024,.016],[.090,.082,.030],[.055,.050,.022],[.16,.12,.065]][i]);c.append(np.clip(b*np.exp(.35*tfbm(H,w,9,2,r,4)+.15*tile(H,w,8,24,r))[...,None],.004,.8))
    save_rgb('seagrass.jpg',np.concatenate(c,1));leafy('seagrass',kind='leaf',color=(.075,.06,.028),rough=.45,spec=.5,thin=.3,two=True,dust=.3,tex=dict(color='seagrass.jpg',scale=(1,1)));mat('sargasso','leaf',(.115,.068,.022),rough=.5,spec=.45);leafy('sargleaf',kind='leaf',color=(.105,.066,.020),rough=.5,spec=.45,thin=.4,two=True,dust=.3)
    mat('cockle','stone',(.5,.4,.3),rough=.55,spec=.45,tex=dict(color='cockle.jpg',bump='cockle_relief.jpg',scale=(1,1)));mat('nacre','stone',(.56,.48,.41),rough=.30,spec=.6,coat=.25,coatRough=.25,tex=dict(color='cockle_in.jpg',bump='cockle_in_relief.jpg',scale=(1,1)));mat('auger','stone',(.5,.4,.3),rough=.35,spec=.5,tex=dict(color='auger.jpg',scale=(1,1)));mat('lipwhite','stone',(.58,.50,.42),rough=.35,spec=.5);mat('coralcut','stone',(.66,.63,.57),rough=.95,bump=dict(type='grain',size=.0005,depth=.0003));mat('turban','stone',(.4,.3,.2),rough=.45,spec=.5,tex=dict(color='turban.jpg',scale=(1,1)),two=True);mat('cowrie','stone',(.5,.38,.27),rough=.12,spec=.6,coat=.6,coatRough=.05,tex=dict(color='cowrie.jpg',scale=(1,1)));mat('coral','stone',(.60,.57,.50),rough=.9,bump=dict(type='grain',size=.0008,depth=.0002));mat('coraldark','stone',(.30,.27,.22),rough=.95)
def make():
    rng=np.random.default_rng(19);t0=time.time();new();materials(rng);P={}
    import husks as HU;F=HU.fields();HU.materials();P['nutdry']=[HU.nutdry(np.random.default_rng(32),F)];P['husk']=[HU.husk(np.random.default_rng(33),F)];P.update(drift(rng));P['cockle']=[cockle('cockle',False,rng)];P['cockleup']=[cockle('cockleup',True,rng)]
    P['turban']=[coil('turban','turban',5.5,2.05,.62,1.30,.0165,64,lambda t,p:.020*np.cos(p*14)+.035*np.maximum(np.cos(t*11),0)**3*np.exp(-((np.sin(p-.9)-1)/.25)**2),rng,(1.35,.4,.2))]
    P['auger']=[coil('auger','auger',21,1.145,1.62,34.,.00215,56,lambda t,p:.030*np.cos(t*15)*np.exp(-((np.sin(p-.2)-.75)/.45)**2)-.050*np.exp(-((np.sin(p)-.93)/.05)**2)+.012*np.cos(p*26),rng,(0,.7,1.5708-.055),1.03,1.64,44,.60)]
    P['cowrie']=[cowrie()];P['coral']=[coral(rng)];P.update(stones(rng));P['weed']=[weed(rng)]
    for k,O in P.items():
        for i,o in enumerate(O):o['part']=k;softshade([o],max(.0009,min(.012,max(o.dimensions)/60)),max(.02,min(.25,max(o.dimensions)*.35)),thin=())
        print(k,sum(len(o.data.loops)-2*len(o.data.polygons) for o in O),[np.round(np.stack(bbox(o)),3).tolist() for o in O[:1]])
    json.dump(MATS,open(OUT+'/small_mats.json','w'));save_blend('small');print('small',time.time()-t0);return P
def lay(P):
    """all of them side by side, for a picture"""
    at=dict(nutdry=(-.55,0,.25),husk=(-.12,0,.30),driftA=(0,0,-.75),driftB=(.15,0,-.25),cockle=(.28,0,.50),cockleup=(.36,0,.55),turban=(.46,0,.46),auger=(.40,0,.40),cowrie=(.54,0,.55),coral=(.55,0,.30),stone1=(-.35,0,.62),stone2=(-.20,0,.70),stone3=(-.10,0,.62),stone4=(.02,0,.72),stone5=(.10,0,.58),weed=(0,0,1.15))
    for k,O in P.items():
        for o in O:o.location=G2B(at[k]).tolist()
if __name__=='__main__':P=make()
