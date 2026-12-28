"""TRUNK of a coconut palm. Each ring between two scars is a sleeve of its own: its upper edge turns outward to a thin worn ledge (a half moon: strong on one side, thin on the other) and
   folds in over the next sleeve, which begins sunk under it. So the ledges are real, sharp and never folded, and the rows of corners lie along them.
   The skin comes from the sheets of bark.py (one ring of a sheet for every sleeve, turned at random).

   stem(spec) the middle line as in src/palms.js:  x = lean (1-(1-h)^q)(.55+.45h) + S sin(5.34h) h(1-h) 1.6,  z = .7 S sin(5h+1) h(1-.6h),  y = h H.  spec['line'] instead: own points
   At the foot: the boss. Hundreds of roots break out of the bark, each through a small torn collar, run down side by side and go into the sand."""
from common import *
import bark as BK
from strokes import bil
def stem(sp,h):
    h=np.asarray(h,np.float64)
    if 'line' in sp:
        a=np.array(sp['line'],np.float64);c=curve(a,200);k=np.interp(h,c[:,1]/sp['H'],np.arange(200));i=np.clip(k.astype(int),0,198);f=(k-i)[...,None];p=c[i]*(1-f)+c[i+1]*f;p[...,1]=h*sp['H'];lo=h<0
        if np.any(lo):d=nrm(c[1]-c[0]);p[lo]=c[0]+d*(h[lo]*sp['H']/d[1])[:,None]
        return p
    g=np.maximum(1-h,0);H,le,q,S=sp['H'],sp['lean'],sp['q'],sp['S'];return np.stack([le*(1-(g+1e-5)**q)*(.55+.45*h)+S*np.sin(h*5.34)*h*(1-h)*1.6,h*H,S*.7*(np.sin(h*5+1)*h*(1-h*.6))],-1)
def radius(sp,y):
    H=sp['H'];t=np.clip(y/H,0,1);r=.100+.040*(1-t)+(.125*np.exp(-np.maximum(y,0)/.36)+.045*np.exp(-np.maximum(y,0)/1.7))*sp.get('foot',1.)+.012*ss(.92,1,t);return r*(.72+.3*sp['size'])*sp.get('stout',1.)
class Line:
    """the middle line by its own length s, s=0 at the ground"""
    def __init__(L,sp,below=.42):
        h=np.linspace(-below/sp['H'],1.,1200);P=stem(sp,h);s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);s-=np.interp(0,h,s);L.s=np.linspace(s[0],s[-1],1000);L.P=np.stack([np.interp(L.s,s,P[:,i]) for i in range(3)],1)
        for _ in range(3):L.P[1:-1]=(L.P[:-2]+2*L.P[1:-1]+L.P[2:])/4
        L.T,L.N,L.B=frames(L.P,(1,0,0));L.end=L.s[-1]
    def at(L,s):f=lambda A:np.stack([np.interp(s,L.s,A[:,i]) for i in range(3)],-1);return f(L.P),nrm(f(L.T)),nrm(f(L.N)),nrm(f(L.B))
class Trunk:
    def __init__(k,sp,rng):
        k.sp=sp;k.L=Line(sp);k.rng=rng;k.sheet={n:np.load(f'{OUT}/{n}.npz')['L'] for n in BK.SHEETS};end=k.L.end;z=[-.30]
        while z[-1]<end+.02:h=max(0,z[-1])/max(end,4);z.append(z[-1]+min(.140 if z[-1]<1.1 else .108,(mix(.130,.060,ss(.04,.8,h))*sp.get('ringstep',1.))*rng.uniform(.62,1.32)))
        z[-1]=end+.02;k.z=np.array(z);n=len(z);k.az=rng.uniform(0,TA,n);k.st=rng.uniform(.35,1.25,n);k.k1=rng.uniform(.004,.015,n);k.k2=rng.uniform(.002,.008,n);k.bumps=None
        k.sd=rng.integers(1,9999)
    def line(k,i,t):
        """the scar i round the trunk (lengths up the stem at the turns t)"""
        c,s=np.cos(t),np.sin(t);q=np.stack([c,s,0*t+i*3.7],-1);v=k.z[i]+k.k1[i]*np.cos(t-k.az[i])+k.k2[i]*np.cos(2*t+k.az[i]*3)+.0042*noise3(q*[2.2,2.2,1],k.sd)+.0022*noise3(q*[9,9,1],k.sd+1)+.0011*noise3(q*[34,34,1],k.sd+2)
        return np.minimum(v,k.L.end+.03) if i==len(k.z)-1 else v
    def ledge(k,i,t):
        """how far the ledge under scar i stands out: a half moon"""
        q=np.stack([np.cos(t),np.sin(t),0*t+i*5.1],-1);m=(.5+.5*np.cos(t-k.az[i]))**1.5;s=k.z[i];old=1-.55*float(np.exp(-max(s,0)/.5));return (.0005+.0040*m*k.st[i])*np.clip(1+.55*noise3(q*[3,3,1],k.sd+3)+.45*noise3(q*[14,14,1],k.sd+4),.12,2)*(.18+.82*ss(-.30,.0,noise3(q*[6,6,1]+7,k.sd+8)))*old*k.sp.get('ringamp',1.)
    def smooth(k,s,t,y):
        """the trunk's radius without its skin: not quite round, softly lumpy"""
        q=np.stack([np.cos(t)*1.1,np.sin(t)*1.1,s*1.7],-1);return radius(k.sp,y)*(1+.020*np.cos(2*t+1+.3*s)+.026*noise3(q,k.sd+5)+.012*noise3(q*2.7,k.sd+6))
    def extra(k,s,t):
        """the bark swells where roots push out"""
        if k.bumps is None:return 0*s
        a,b,h=k.bumps;o=np.zeros(s.shape)
        for A,B,h_ in zip(a,b,h):   # (every row of a sleeve has one height nearly; the window is small)
            d=(np.angle(np.exp(1j*(t-A))))*k.R0;m=(np.abs(d)<.035)&(s<B+.03)&(s>B-.10)
            if m.any():w=s[m]-B;o[m]+=h_*np.exp(-(d[m]/.011)**2)*np.where(w>0,np.exp(-(w/.012)**2),np.exp(-(w/.045)**2))
        return np.minimum(o,.016)
    def surface(k,s,t):
        """radius of the bark at length s, turn t (soft: skin and ledges left out), and the point"""
        P,T,N,B=k.L.at(s);r=k.smooth(s,t,P[...,1])+k.extra(s,t);return r,P,T,N,B
    def point(k,s,t,off=0.):
        r,P,T,N,B=k.surface(s,t);r=r+off;return P+(np.cos(t)*r)[...,None]*N+(np.sin(t)*r)[...,None]*B,(np.cos(t))[...,None]*N+(np.sin(t))[...,None]*B,T
    def sleeves(k,g,near=2.5,fine=.0031,far=.0063,lod=1.):
        """all the rings into the Geo g (materials 0 bark_stem, 1 bark_foot)"""
        rng=np.random.default_rng(k.sd+77);last=(-1,-1)
        for i in range(len(k.z)-1):
            s0=k.z[i];gap0=k.z[i+1]-s0;R=float(radius(k.sp,max(s0,0)*k.sp['H']/k.L.end));C=TA*R;nr=s0<near;hi_=1+.75*float(ss(3.2,6.5,s0))+.5*float(ss(7.,9.5,s0));foot=s0<.85+.3*rng.random() or (s0<1.7 and rng.random()<.3);nm='bark_foot' if foot else 'bark_stem';Lh=k.sheet[nm];q=BK.SHEETS[nm];K=int(max(24,round(C/((fine if nr else far*hi_)*lod)/8)*8))
            while True:
                w=int(rng.integers(q['n']))
                if (nm,w)!=last:break
            last=(nm,w);mir=rng.choice([-1,1]);mult=2 if C>1.30 else 1;roll=.25-mir*k.az[i]/TA*mult+rng.normal(0,.03);t=np.arange(K+1)/K*TA;t[-1]=TA;tt=np.where(np.arange(K+1)==K,0,t);lo,hi=k.line(i,tt),k.line(i+1,tt);hi=np.maximum(hi,lo+.018);A,B=k.ledge(i,tt),k.ledge(i+1,tt)
            # rows by their height above the lower scar: close together at both edges
            n=max(3,int(gap0/((.0050 if nr else .0100*hi_)*lod)));ea=np.array([-.0040,-.0006,.0010,.0026,.0050]) if lod<2 else np.array([-.004,0,.004]);eb=np.array([.0120,.0070,.0036,.0016,.0005]) if lod<2 else np.array([.010,.003]);inner=np.linspace(0,1,n+2)[1:-1];gap=hi-lo
            D=np.concatenate([np.repeat(ea[:,None],K+1,1),ea[-1]+(gap-eb[0]-ea[-1])[None]*inner[:,None],gap[None]-eb[:,None],gap[None]+0*eb[:1,None],gap[None]-.0006],0);nD=len(D);S=lo[None]+D;Tt=np.broadcast_to(tt,S.shape);dt=np.maximum(gap[None]-D,0);da=np.maximum(D,0)
            P,T,N,Bn=k.L.at(S);r=k.smooth(S,Tt,P[...,1])+(k.extra(S,Tt) if s0<.62 else 0)
            U=mir*(np.arange(K+1)[None]/K)*mult+roll;pix=np.clip(D/BK.DOT,.6,q['h']-.6);h=bil(Lh[w],pix/4,(U%1.)*BK.W/4);edge=np.clip(np.minimum(da/.004,dt/.004),0,1);r=r+h*(.25+.75*edge)
            r+=B[None]*(.55*np.exp(-(dt/.0065)**1.5)+.45*np.exp(-(dt/.022)**1.6))                                              # the ledge
            r-=(A[None]*.50+.0004)*np.exp(-(da/.0050)**1.3)                                 # the next one starts under it
            r[0]-=A*.6+.004;r[-2]-=.0007+B*.28;r[-1]-=B*1.0+.004
            V=P+(np.cos(Tt)*r)[...,None]*N+(np.sin(Tt)*r)[...,None]*Bn;v=(w*q['h']+pix)/4096.;F=np.stack([(a:=np.arange(nD-1)[:,None]*(K+1)+np.arange(K)[None]),a+1,a+K+2,a+K+1],-1).reshape(-1,4)
            g.add(V.reshape(-1,3),F,uv=np.stack([U*np.ones((nD,1)),v],-1).reshape(-1,2),m=1 if foot else 0,N=wrapnormals(V),ao=np.clip(1+h/.0045,.35,1)*(1-.65*np.exp(-(da/.0045)**1.5)*np.clip(.3+A/.0035,0,1)[None])*(1-.8*(np.arange(nD)>=nD-1))[:,None])
    def hairs(k,g,n,rng,top=3.4,m=2):
        """fibres that have come loose at the ledges"""
        i=rng.integers(1,np.searchsorted(k.z,top),n);t=np.where(rng.random(n)<.7,k.az[i]+rng.normal(0,.9,n),rng.uniform(0,TA,n))
        for a in np.unique(i):
            j=i==a;tt=t[j]%TA;s=k.line(a,tt)-rng.uniform(.0,.004,j.sum());p,o,T=k.point(s,tt,k.ledge(a,tt)*.8);up=rng.choice([-1,1],j.sum(),p=[.65,.35]);d=nrm(T*(up*rng.uniform(.6,1.4,j.sum()))[:,None]+o*rng.uniform(.10,.9,j.sum())[:,None]+rng.normal(0,.35,p.shape));hairs(g,p,d,rng.uniform(.004,.028,j.sum())*rng.uniform(.4,1.2,j.sum()),rng,m)
def wrapnormals(V):
    """directions of a sleeve whose last column lies on its first"""
    a=np.gradient(V,axis=0);W=V[:,:-1];b=np.roll(W,-1,1)-np.roll(W,1,1);b=np.concatenate([b,b[:,:1]],1);return -nrm(np.cross(a,b)).reshape(-1,3)
def hairs(g,p,d,ln,rng,m,t=(.00009,.00022),sag=.5,n=6):
    """many loose fibres in one go: flat ribbons"""
    M=len(p);x=np.linspace(0,1,n)[None,:,None];c=p[:,None]+d[:,None]*ln[:,None,None]*x+np.array([0,-1,0])*ln[:,None,None]*sag*x**2+rng.normal(0,.16,(M,1,3))*ln[:,None,None]*x**2+rng.normal(0,.07,(M,1,3))*ln[:,None,None]*np.sin(x*5);w=nrm(np.cross(d,rng.normal(0,1,(M,3))))[:,None]*rng.uniform(*t,(M,1,1))*(1-.6*x);V=np.stack([c-w,c+w],2).reshape(-1,3);b=np.arange(M)[:,None]*2*n+np.arange(n-1)[None]*2;F=np.stack([b,b+1,b+3,b+2],-1).reshape(-1,4);g.add(V,F,m=m,N=np.repeat(nrm(d+rng.normal(0,.6,(M,3))),2*n,0))
# ---------- the roots ----------
def rootpics(rng):
    """four roots side by side round (each a quarter of u), v along: .25 m, it repeats. Brown, red brown, grey and dead, dark and damp"""
    from strokes import streak,cracks,newout,lines,F32
    H,W=2048,512;dot=.25/H;C=[];R=[]
    for i,(a,b) in enumerate((((.155,.105,.066),(.235,.185,.135)),((.150,.082,.045),(.215,.150,.100)),((.215,.190,.155),(.290,.265,.225)),((.080,.055,.036),(.150,.112,.076)))):
        r=np.random.default_rng(rng.integers(1<<30));T=lambda y,x:tile(H,W,y,x,r,True);n=T(14,5)*.6+T(33,11)*.4;wr=T(9,26)*.6+T(22,58)*.4;st=streak(H,W,40,r)*.5+streak(H,W,14,r)*.4;st=np.where(np.arange(H)[:,None]>H-60,st*((H-np.arange(H))/60.)[:,None]+st[:1]*(1-(H-np.arange(H))/60.)[:,None],st);o=newout(H,W);cracks(H,W,dot,r,70,(.002,.011),(.00012,.0005),o,flat=True,amps=((.004,.0009),(.0012,.0003)),wrapy=True);cracks(H,W,dot,r,46,(.006,.035),(.0001,.0005),o,wrapy=True)
        peel=ss(.28,.34,T(11,3)*.6+T(26,8)*.45+T(60,20)*.2);c=mix(np.array(a),np.array(b),np.clip(.45+.5*n+.35*wr,0,1)[...,None])*np.exp(.17*st+.12*T(300,150)+.2*wr)[...,None];c=mix(c,np.array(a)*[1.25,.95,.8]*np.exp(.2*st)[...,None],(peel*.6)[...,None]);c=mix(c,np.array([.33,.29,.23]),(ss(.7,1.2,T(40,12)+.4*T(120,40))*.4)[...,None]);c*=(1-.8*np.clip(o['k'],0,1))[...,None];C.append(np.clip(c,.006,.8));R.append(.5+.13*wr+.05*st+.06*n-.12*peel-.45*np.clip(o['k'],0,1)+.03*T(300,150))
    save_rgb('root.jpg',np.concatenate(C,1),90);save_gray('root_relief.jpg',np.concatenate(R,1),88)
def roots(k,g,n,rng,m=(0,1,2,3),env=.34,lod=1.):
    """the boss. m: materials of g for bark, root, fibre, sand. Gives where the sand begins"""
    sp,L=k.sp,k.L;sc=sp.get('foot',1.);k.R0=float(radius(sp,.25));levels=np.linspace(.60*sc+.05,-.62,34);NL=len(levels)
    # the top of the boss is uneven; on a leaning trunk the underside has more of them
    t=rng.uniform(0,TA,n);E=lambda t:env*sc*(1+.22*np.sin(t*2+sp['seed'])+.20*np.sin(t*3+1.3*sp['seed'])+.16*np.sin(t*7+sp['seed']*.7));hh=lambda s,t:(lambda p:p[...,1])(k.point(s,t)[0]);t0=np.linspace(0,TA,97);sg=np.array([np.interp(0,hh(sq:=np.linspace(-.6,1.1,120),0*sq+a),sq) for a in t0]);ground=lambda t:np.interp(t%TA,t0,sg)
    s0=ground(t)+E(t)*(1-.97*rng.random(n)**.92)+rng.normal(0,.014,n);r=rng.uniform(.0030,.0062,n)*rng.choice([1,1,1.25],n);k.bumps=(t,s0,.0035*rng.uniform(.5,1.5,n));dead=rng.random(n)<.15;stop=np.where(dead,s0-rng.uniform(.03,.17,n),-9);bud=(rng.random(n)<.10)&(s0-ground(t)>.10);stop=np.where(bud,s0-rng.uniform(.010,.045,n),stop);dead&=~bud
    # side by side: at every level the roots that pass there push each other aside, and are drawn to the trunk
    X=np.full((NL,n),np.nan);Y=np.full((NL,n),np.nan);R_=[k.surface(np.full(97,l),t0)[0].mean() for l in levels];th=t.copy();of=-r*1.1;sl=rng.uniform(.05,.20,n);tw=rng.normal(0,.05,n);home=t.copy()
    for j,l in enumerate(levels):
        a=l<s0
        if not a.any():continue
        d=s0-l;rr=r*(1-.35*np.clip(d/.7,0,1));gap=levels[0]-levels[1];th=th+a*tw*gap/R_[j]*3*np.sin(l*9+t*7);want=np.where(d<.03,-r*1.1+(d/.03)*r*2.0,rr*.9+(d-.03)*sl*.55);of=np.where(a,np.where(d<.03,want,np.maximum(of,want*.6)),of)
        x=th*R_[j];ia=np.nonzero(a)[0];xa,ya,ra=x[ia],of[ia],rr[ia];fixed=d[ia]<.022;C=TA*R_[j]
        for it in range(26):
            dx=(xa[:,None]-xa[None]+C/2)%C-C/2;dy=ya[:,None]-ya[None];q=np.sqrt(dx*dx+dy*dy)+1e-7;ov=np.clip((ra[:,None]+ra[None])*.93-q,0,None);np.fill_diagonal(ov,0);xa=xa+np.where(fixed,0,(dx/q*ov).sum(1)*.32+np.clip((home[ia]*R_[j]-xa+C/2)%C-C/2,-.02,.02)*.035);ya=ya+np.where(fixed,0,(dy/q*ov).sum(1)*.32);ya=np.where(fixed,ya,np.maximum(ya-.0005,ra*.82))
        th[ia]=xa/R_[j];of[ia]=ya;X[j,ia]=th[ia];Y[j,ia]=ya
    k_=14 if lod<2 else 7;lay=np.nanpercentile(Y,88,axis=1)
    for i in range(n):
        a=np.nonzero(~np.isnan(X[:,i]))[0]
        if len(a)<3:continue
        s=np.concatenate([[s0[i]+.013,s0[i]+.001],levels[a]]);T_=np.concatenate([[t[i],t[i]],X[a,i]]);O=np.concatenate([[-r[i]*2.4,-r[i]*1.15],Y[a,i]])
        for _ in range(2):T_[2:-1]=(T_[1:-2]+2*T_[2:-1]+T_[3:])/4;O[2:-1]=(O[1:-2]+2*O[2:-1]+O[3:])/4
        aoR=(s,np.clip(.30+.70*ss(-.1,.9,O/np.interp(-s,-levels,lay)),0,1));c=k.point(s,T_,O)[0];low_=np.nonzero(c[:,1]<-.085)[0];br=(dead[i] or bud[i]) and stop[i]>s[-1]
        if br:q=np.append(0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1)));e=float(np.interp(-stop[i],-s,q));q2=np.linspace(0,max(e,.022),9);c=np.stack([np.interp(q2,q,c[:,h]) for h in range(3)],1)
        elif len(low_):c=c[:max(4,low_[0]+1)]
        ln=np.linalg.norm(np.diff(c,axis=0),axis=1).sum();N_=int(np.clip(ln/(.0105 if lod<2 else .04),8,60));c=curve(c,N_);x=np.linspace(0,1,N_);sa=x*ln;wob=.0011*np.stack([noise3(p3(sa*38+i*3.1,0,q*5.),k.sd+9) for q in range(3)],1)*ss(.02,.08,sa)[:,None];c=c+wob
        rr=r[i]*(1-.35*np.clip(sa/.7,0,1))*(1+.07*noise3(np.stack([sa*55+i,0*x,0*x],1),k.sd+10)+.05*noise3(np.stack([sa*160+i,0*x,0*x],1),k.sd+11));kind=2 if br else int(rng.choice([0,1,2,3],p=[.42,.22,.20,.16]))
        T1,N1,B1=frames(c,(1,.2,0));an=np.arange(k_+1)/k_*TA;an2=np.where(np.arange(k_+1)==k_,0,an);w=1+.055*noise3(p3(np.cos(an2)[None]*1.6,np.sin(an2)[None]*1.6,sa[:,None]*26+i),k.sd+12)
        rad=rr[:,None]*w
        if br and bud[i]:rad=rad*np.sqrt(np.clip(1-((sa-sa[-1]+r[i]*1.6)/(r[i]*1.62)).clip(0)**2,.0004,1))[:,None]   # a young one: a round blunt tip
        br=br and not bud[i]
        if br:   # broken off: a splintered, hollowed end
            jg=noise3(p3(np.cos(an2)*2.4,np.sin(an2)*2.4,i*1.),4)*r[i]*1.3+noise3(p3(np.cos(an2)*6,np.sin(an2)*6,i*1.),5)*r[i]*.7;c2=c[-1]+T1[-1]*r[i]*.2;c=np.concatenate([c,[c2],[c2-T1[-1]*r[i]*.35],[c2-T1[-1]*r[i]*.8]]);N1,B1,T2=[np.concatenate([q,q[-1:],q[-1:],q[-1:]]) for q in(N1,B1,T1)];rad=np.concatenate([rad,rad[-1:]*.97,rad[-1:]*.74,rad[-1:]*.05]);sa=np.concatenate([sa,sa[-1]+np.array([.001,.003,.006])])
        V=c[:,None]+(np.cos(an2)[None]*rad)[...,None]*N1[:,None]+(np.sin(an2)[None]*rad)[...,None]*B1[:,None]
        if br:V[-3]+=jg[:,None]*T1[-1];V[-4]+=jg[:,None]*T1[-1]*.6
        v0=rng.random();u=(kind+.004+.992*np.arange(k_+1)/k_)/4;F=np.stack([(a:=np.arange(len(c)-1)[:,None]*(k_+1)+np.arange(k_)[None]),a+1,a+k_+2,a+k_+1],-1).reshape(-1,4);g.add(V.reshape(-1,3),F,uv=np.stack([np.broadcast_to(u,V.shape[:2]),np.broadcast_to((sa/.25+v0)[:,None],V.shape[:2])],-1).reshape(-1,2),m=m[1],N=wrapnormals(V),ao=np.broadcast_to(np.interp(np.interp(sa,[0,max(ln,1e-3)],[s[0],s[0]-ln*.95]),aoR[0][::-1],aoR[1][::-1])[:,None],V.shape[:2]))
        if br and lod<2:hairs(g,c[-4]+rng.normal(0,r[i]*.4,(7,3)),nrm(T1[-1]+rng.normal(0,.35,(7,3))),rng.uniform(.004,.016,7),rng,m[2])
        if lod<2:collar(k,g,s0[i],t[i],r[i],rng,m[0],i)
    # sand that the wind has left between them
    kk=360 if lod<2 else 60;tt=np.arange(kk+1)/kk*TA;tt[-1]=0;sgr=ground(tt);p,o,_=k.point(sgr,tt);o=nrm(o*[1,0,1]);nr=26 if lod<2 else 6;q=np.linspace(0,1,nr)[:,None];env_=np.array([np.nanmax(np.where(np.abs(np.angle(np.exp(1j*(X-a))))<.09,np.where(np.abs(levels[:,None])<.06,Y,np.nan),np.nan),initial=.01) for a in tt[::4]]);env_=np.interp(np.arange(kk+1)%kk,np.arange(kk+1)[::4],env_);env_=(np.roll(env_[:-1],3)+env_[:-1]+np.roll(env_[:-1],-3))/3;env_=np.append(env_,env_[0])
    rd=-.02+(env_+.02)[None]*np.clip(q/.45,0,1)+.30*np.clip((q-.45)/.55,0,1)**1.4;cs=np.stack([np.cos(tt),np.sin(tt),0*tt],-1);hump=(.030+.016*noise3(cs*3,k.sd+20)+.010*noise3(cs*11,k.sd+21))[None]*np.interp(q,[0,.42,.55,.75,1],[1,.92,.55,.18,0])
    V=p[None]+o[None]*rd[...,None];V[...,1]=0;V[...,1]=hump-.004*q[...]-.0005+.0022*noise3(V*np.array([60,0,60])+3,k.sd+22)*(1-q)+.0011*noise3(V*np.array([210,0,210])+3,k.sd+23)*(1-q);F=np.stack([(a:=np.arange(nr-1)[:,None]*(kk+1)+np.arange(kk)[None]),a+kk+1,a+kk+2,a+1],-1).reshape(-1,4);nn=wrapnormals(V);nn*=np.sign(nn[:,1:2]+1e-9);g.add(V.reshape(-1,3),F,uv=V[...,[0,2]].reshape(-1,2),m=m[3],N=nn)
def collar(k,g,s,t,r,rng,m,i):
    """the torn rim of bark round a root where it comes out: a little crater, higher above, ragged"""
    n=18;a=np.arange(n+1)/n*TA;a2=np.where(np.arange(n+1)==n,0,a);q=np.array([0,.10,.24,.42,.68,1.]);sd=k.sd+i;c=np.stack([np.cos(a2),np.sin(a2),0*a2+i*2.3],-1);rag=np.clip(.75+.75*noise3(c*[2.4,2.4,1],31)+.65*noise3(c*[7,7,1],32),.05,2.2);w=(.0042+.0038*rng.random())*np.clip(1+.6*noise3(c*[1.7,1.7,1]+9,33),.5,1.8)
    el=r*1.02*np.where(np.sin(a2)<0,1.7,1.15);rho=(el*.80)[None]*(1-q[:,None]*0)+q[:,None]*(w+el*.2)[None];cr=(.0012+.0030*rng.random())*rag*np.interp(np.sin(a2),[-1,-.2,1],[.25,.8,1.15]);h=np.interp(q,[0,.10,.24,.42,.68,1],[.35,.95,1.,.62,.24,0])[:,None]*cr[None]-.0007*(q[:,None]>.99)
    x=rho*np.cos(a2)[None];y=rho*np.sin(a2)[None];S=s+y-.002;T=t+x/k.R0;V,_,_=k.point(S,T,h+.0002);w_=int(i)%6;U=(x+rng.random()*.9)/.9;v=(w_*682+240+y/BK.DOT)/4096.;F=np.stack([(b:=np.arange(5)[:,None]*(n+1)+np.arange(n)[None]),b+n+1,b+n+2,b+1],-1).reshape(-1,4);N=wrapnormals(V);o=k.point(np.array([s]),np.array([t]))[1][0]
    if np.sum(N@o)<0:N=-N
    Q=V.reshape(-1,3);fn=np.cross(Q[F[:,1]]-Q[F[:,0]],Q[F[:,3]]-Q[F[:,0]])
    if np.sum(fn@o)<0:F=F[:,::-1]
    g.add(Q,F,uv=np.stack([U,v],-1).reshape(-1,2),m=m,N=N)
MATS_T=['bark_stem','bark_foot','fibre','root','palm_sand']
def materials():
    BK.materials();mat('root','bark',(.17,.125,.085),rough=.85,spec=.3,dust=.5,tex=dict(color='root.jpg',bump='root_relief.jpg',scale=(1,1)));mat('fibre','cloth',(.17,.115,.070),rough=.9,spec=.2,two=True,dust=.3);mat('palm_sand','sand',(.43,.35,.255),rough=.95,spec=.2,bump=dict(type='grain',size=.0008,depth=.0004))
def make(name,sp,rng,lod=1.):
    k=Trunk(sp,rng);A=Geo();B=Geo();roots(k,B,int(sp.get('roots',760)*sp.get('foot',1.)/lod**1.5),rng,m=(1,3,2,4),lod=lod);k.sleeves(A,lod=lod)
    if lod<2:k.hairs(A,2600,rng)
    return [A.obj(name+'_trunk',MATS_T),B.obj(name+'_roots',MATS_T)],k.L,k
if __name__=='__main__':
    t0=time.time();sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/tools')
    if not os.path.exists(OUT+'/root.jpg') or 'pics' in sys.argv:rootpics(np.random.default_rng(710))
    new();materials();sp=dict(H=9.4,lean=2.55,q=1.62,S=-.34,size=.96,seed=23,foot=1.0);O,L,k=make('t0',sp,np.random.default_rng(23));print('trunk',round(time.time()-t0,1),[len(o.data.loop_triangles) or len(o.data.polygons)*2 for o in O],len(k.z))
    import qt;S=qt.Set(O);S.shot('t_foot',(1.25,.62,1.15),(.05,.28,0),42,spp=12);S.shot('t_near',(.75,1.55,.55),(.18,1.50,0),40,spp=12);S.shot('t_root',(.62,.30,.52),(.2,.12,.1),46,spp=12)
