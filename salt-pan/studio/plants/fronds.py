"""FRONDS of a coconut palm. fronds(specs, seed) makes many at once and gives a list of Geo (materials MATS_F by number) and what the film set must know of each.
   A frond is an elastic rod that bends by its own weight, with leaflets that are elastic rods again: so the old ones hang and the young ones stand by themselves.

   spec: p foot (where the sheath leaves the stem), az which way, el how steep it starts, L length, age 0 (just open) .. 1 (last green), state 'live' 'dead' 'spear',
         soft how easily it bends (1), twist of the rib, n leaflets a side, wind a push (vector), fine True: more corners across a leaflet, hold radius of the stem it embraces
   uv of the leaflets: u = how many sixteenths along the frond the leaflet is rooted (whole number) + (strip + .5 + c/2)/8; strip 0..7 of the leaf picture, c -1..1 across, 0 at the fold.
                       A leaflet is two halves that meet in a groove over its middle rib (the rib stands out below); toward the tip many have split along it
                       v = 0 at the leaflet's foot, 1 at its tip
   uv of the ribs:     u = (which of four + round 0..1)/4; v = metres from the foot / 1.3 on the stalk (petiole), / .5 further out (rib, rib_dead; it repeats)"""
from common import *
from trunk import wrapnormals,hairs
MATS_F=['leaf_green','leaf_old','leaf_dead','rib','rib_dead','petiole']
ROWS=np.array([0,.010,.024,.042,.066,.098,.14,.19,.245,.305,.365,.425,.485,.545,.60,.655,.705,.755,.80,.84,.876,.908,.936,.96,.981,1.])
ROWS_MID=np.array([0,.012,.032,.066,.11,.165,.23,.30,.37,.44,.51,.575,.64,.70,.76,.815,.865,.91,.955,1.])      # the crowns nobody can climb to
ROWS_FAR=np.array([0,.05,.18,.40,.65,.86,1.])
def fronds(specs,seed=1,lod=1.,rows=None):
    rng=np.random.default_rng(seed);B=len(specs);n=56;g=lambda k,d:np.array([s.get(k,d) for s in specs],np.float64)
    az,el,L,age,soft,tw=g('az',0),g('el',.6),g('L',5.),g('age',.5),g('soft',1),g('twist',.3);dead=np.array([s.get('state')=='dead' for s in specs]);spear=np.array([s.get('state')=='spear' for s in specs])
    p0=np.array([s['p'] for s in specs],np.float64);x=(np.arange(n)+.5)/n;out=np.stack([np.cos(az),0*az,np.sin(az)],1);side=np.stack([-np.sin(az),0*az,np.cos(az)],1)
    # ---------- the ribs ----------
    # it leaves the stem steeply, inside the sheaths of the others, and turns outward in the first half metre
    e0=np.where(dead,.25,np.where(spear,el,np.minimum(el+.55*(1-.3*age),1.45)));t0=out*np.cos(e0)[:,None]+np.array([0,1,0])*np.sin(e0)[:,None];turn=e0-el
    k0=np.zeros((B,n,3));bump=np.exp(-((x[None]*L[:,None]-.30)/.20)**2);bump/=bump.sum(1,keepdims=True)*(L/n)[:,None];k0-=(turn[:,None]*bump)[...,None]*side[:,None]
    k0+=(g('sideways',0)[:,None]*1.6*x[None]/L[:,None])[...,None]*np.array([0,1,0])                                                      # a bow to one side
    for i in range(B):k0[i]+=np.stack([noise3(np.stack([x*4+i*7,x*0+seed,x*0+3.3*j],1),seed+j) for j in range(3)],1)*.10*(.3+x)[:,None]     # nothing grows straight
    thick=np.stack([np.interp(x,[0,.08,.2,.5,.8,1],[1.15,1.05,1,.70,.36,.16])]*B);EI=1.0*thick**2.7*(L/5.)[:,None]**2.;w=np.interp(x,[0,.18,.26,.5,.8,1],[.35,.30,1,1,.55,.2])[None]*np.ones((B,1))
    w=w*(.040*soft*(1-.0*age)*np.where(dead,1.6,1)*np.where(spear,.25,1))[:,None];gw=np.array([0,-1.,0])+np.array([s.get('wind',(0,0,0)) for s in specs])
    if dead.any():EI[dead]*=.55
    r,t=rods(p0,t0,L,EI,w,n,gw,k0,it=90,relax=.3)
    T=np.concatenate([t,t[:,-1:]],1);T[:,1:-1]=nrm(t[:,1:]+t[:,:-1]);S=np.zeros_like(T);S[:,0]=nrm(side-T[:,0]*np.sum(side*T[:,0],-1,keepdims=True))
    for i in range(1,n+1):S[:,i]=nrm(S[:,i-1]-T[:,i]*np.sum(S[:,i-1]*T[:,i],-1,keepdims=True))
    N=np.cross(S,T);u=np.linspace(0,1,n+1);a=(tw[:,None]*ss(.15,1.,u)[None]**1.2+.10*np.sin(u*9+az[:,None]*5));S,N=S*np.cos(a)[...,None]+N*np.sin(a)[...,None],N*np.cos(a)[...,None]-S*np.sin(a)[...,None]
    at=lambda A,i,s:(lambda f,j:A[i,j]*(1-f)[...,None]+A[i,j+1]*f[...,None])(*(lambda q:(q-np.minimum(q.astype(int),n-1),np.minimum(q.astype(int),n-1)))(np.clip(s,0,1)*n))
    geos=[Geo() for _ in specs];info=[]
    for i,sp in enumerate(specs):rib(geos[i],sp,rng,lambda s,i=i:(at(r,i,s),nrm(at(T,i,s)),nrm(at(N,i,s)),nrm(at(S,i,s))),L[i],dead[i],spear[i],lod,i)
    # ---------- the leaflets, all of them in one go ----------
    I=[];X=[];SD=[];K=[];Gr=[]
    for i,sp in enumerate(specs):
        m=int(sp.get('n',95));pet=sp.get('petiole',.215)
        for sd in(1,-1):
            q=(np.arange(m)+.5)/m;q=1-(1-q)**1.08;q=q+rng.normal(0,.22/m,m)+.9/m*noise3(p3(q*m/3.3,i*7.+sd,0),seed+3)+sd*.12/m;s=pet+(.997-pet)*np.clip(q,0,1);lost=sp.get('lost',.05 if dead[i] else .014);keep=rng.random(m)>lost*(1+(6*np.clip(noise3(p3(q*9,i*3.+sd,4),seed+4)-.25,0,1) if dead[i] else 0))
            I.append(np.full(keep.sum(),i));X.append(s[keep]);SD.append(np.full(keep.sum(),sd));K.append(np.arange(m)[keep]);Gr.append(noise3(p3(q[keep]*m/4.5,i*5.+sd*2,9),seed+5))
    I,X,SD,Gr=[np.concatenate(a) for a in(I,X,SD,Gr)];m=len(I);pet=np.array([s.get('petiole',.215) for s in specs])[I];z=np.clip((X-pet)/(1-pet),0,1);A=age[I];D=dead[I];Y=spear[I];jit=lambda s:rng.normal(0,s,m)
    P,Tt,Nn,Ss=at(r,I,X),nrm(at(T,I,X)),nrm(at(N,I,X)),nrm(at(S,I,X))
    size=g('leaf',.92)[I]*1.10*(L[I]/5.)**.5;ln=size*(.40+.60*ss(-.02,.27,z))*(1-.70*ss(.42,1.03,z)**1.15)*(1+jit(.06))*np.where(D,.90,1.)*np.where(Y,.8,1.)
    ph=mix(1.30,.48,z**1.05)+jit(.07)+.09*Gr+np.where(D,jit(.20)+.35*Gr,0);vv=mix(.62,.16,np.clip(A*1.4,0,1))*(1-.45*z)+jit(.09)+.16*Gr+np.where(D,-.35+.6*Gr,0);ph=np.where(Y,.07+jit(.02),ph);vv=np.where(Y,1.0,vv)
    dv=nrm(Tt*np.cos(ph)[:,None]+(Ss*(SD*np.cos(vv))[:,None]+Nn*np.sin(vv)[:,None])*np.sin(ph)[:,None])
    hw,ht=halfs(X,L[I]);root=P+Ss*(SD*hw*.80)[:,None]+Nn*(ht*.35)[:,None]
    nn=20;xx=(np.arange(nn)+.5)/nn;lEI=np.interp(xx,[0,.1,.4,.8,1],[1.5,1.2,.8,.24,.07])[None]*(size/.9)[:,None]**2.*np.exp(rng.normal(0,.36,m))[:,None]
    lw=np.interp(xx,[0,.15,.5,.85,1],[.5,1,1,.6,.2])[None]*(mix(2.2,7.5,np.clip(A,0,1)**.8)*np.array([s.get('droop',1.) for s in specs])[I]*np.where(D,2.6,1.)*np.where(Y,.02,1.))[:,None];gl=gw[I]
    # a little wish to grow on in the plane of the frond, bowed toward its tip
    kl=(np.cross(dv,Tt)*(.55*(1-.4*z))[:,None])[:,None]*np.ones((1,nn,1))+np.where(D,1.5,.42)[:,None,None]*rng.normal(0,1.,(m,1,3))*np.linspace(0,1.6,nn)[None,:,None]*np.where(Y,.1,1.)[:,None,None]
    lr,lt=rods(root,dv,ln,lEI,lw,nn,gl,kl,it=34,relax=.4)
    lT=np.concatenate([lt,lt[:,-1:]],1);lT[:,1:-1]=nrm(lt[:,1:]+lt[:,:-1]);nb=np.zeros_like(lT)
    # the face of a leaflet: up like the frond's, turned a little about its own line, as slats lie
    roll=(.50-.25*z)*SD*np.where(D,.3,1)+jit(.17)+.20*Gr;q=nrm(Nn-dv*np.sum(Nn*dv,-1,keepdims=True));nb[:,0]=rot(q,dv,roll)
    for i in range(1,nn+1):nb[:,i]=nrm(nb[:,i-1]-lT[:,i]*np.sum(nb[:,i-1]*lT[:,i],-1,keepdims=True))
    uu=np.linspace(0,1,nn+1);tws=(rng.normal(0,1,m)*np.where(D,2.2,.30+.50*A)+np.where(rng.random(m)<.07+.10*A,rng.normal(0,1.6,m),0)*np.where(Y,0,1))[:,None]*uu[None]**1.4+(rng.normal(0,.13,m)[:,None]*np.sin(uu*7+rng.uniform(0,6,m)[:,None]));bb=np.cross(lT,nb);nb,bb=nb*np.cos(tws)[...,None]+bb*np.sin(tws)[...,None],bb*np.cos(tws)[...,None]-nb*np.sin(tws)[...,None]
    far=lod>=2;R0=ROWS_FAR if far else ROWS if rows is None else rows;J=len(R0);cs=np.array([0,1.]) if far else np.array([0,.10,.55,1.]);nc=len(cs)
    for i,sp in enumerate(specs):
        k=I==i
        if not k.any():continue
        kk=np.nonzero(k)[0];M=len(kk);old=A[kk];rv=rng.random(M)
        # how it ends: whole and pointed, split along the fold, or broken off
        pb=np.where(D[kk],.42,.025+.09*old);ps=np.where(D[kk],.35,.16+.42*old)*(0 if spear[i] else 1);broken=(rv<pb)&~Y[kk];split=(~broken)&(rv<pb+ps);Rs=np.where(split,1-rng.uniform(.05,.42,M)**1.0*np.where(rng.random(M)<.7,.55,1.),2.);Rb=np.where(broken,rng.uniform(.70,.97,M),1.)
        half=.0225*sp.get('wide',1.)*(size[kk]/.92)**.6*(1-.35*ss(.75,1.,z[kk]))*(1-.35*(1-ss(0,.12,z[kk])))*np.exp(rng.normal(0,.08,M))*np.where(D[kk],rng.uniform(.62,.90,M),1.)
        fold=np.interp(R0,[0,.05,.2,.6,1],[1.30,.80,.40,.34,.62])[None]+rng.normal(0,.09,M)[:,None]+np.where(D[kk],.25+.75*rng.random(M),0)[:,None];curl=np.where(D[kk],rng.uniform(.6,2.5,M),rng.normal(.10,.24,M)+.45*old*rng.random(M))[:,None]*np.interp(R0,[0,.1,.5,1],[.2,.8,1,1.5])[None]
        if spear[i]:fold=fold*0+1.35;curl=curl*0
        jg=rng.normal(0,.030,(M,2,nc));jg[:,0,0]=jg[:,1,0];sd2=rng.uniform(0,99,M)
        uo=np.floor(np.clip(X[kk],0,.9999)*16);strip=rng.integers(0,8,M)
        # which picture: green, yellowing or dead; the oldest leaflets of a frond go first at its foot and tip
        q=old+rng.normal(0,.07,M)+.10*ss(.75,1,z[kk])+.08*(1-ss(0,.12,z[kk]))+.05*Gr[kk];mt=np.where(D[kk],2,np.where(q>.90,1,0));mt=np.where((mt==1)&(rng.random(M)<.14),2,mt) if not dead[i] else mt
        for h,sg in enumerate((-1.,1.)):
            RR=R0[None,:,None]*(1-(1-Rb[:,None,None]-jg[:,h][:,None])*broken[:,None,None]);f=np.clip(RR,0,1)*nn;j=np.minimum(f.astype(int),nn-1);f=f-j;ii=kk[:,None,None];p0_,p1_=lr[ii,j],lr[ii,j+1];ds=(ln[kk]/nn)[:,None,None,None];t0_,t1_=lT[ii,j]*ds,lT[ii,j+1]*ds;F_=f[...,None];F2=F_*F_;F3=F2*F_
            C_=(2*F3-3*F2+1)*p0_+(F3-2*F2+F_)*t0_+(-2*F3+3*F2)*p1_+(F3-F2)*t1_;n_=nrm(nb[ii,j]*(1-F_)+nb[ii,j+1]*F_);b_=nrm(bb[ii,j]*(1-F_)+bb[ii,j+1]*F_);Rm=RR.mean(2)
            pr=(.24+.76*ss(0,.15,Rm))*(1-ss(.42,1.0,Rm)**1.25*(np.where(split,.80,.985) if not far else np.where(broken,.88,.985))[:,None]);wd=half[:,None]*pr*(1+.05*noise3(p3(Rm*13,sd2[:,None],sg),3));wave=.16*np.sin(Rm*(9+8*rng.random(M))[:,None]+rng.uniform(0,6,M)[:,None])*ss(.1,.5,Rm);f0=fold+sg*wave;a1=f0+.35*curl;a2=f0+curl
            x_=np.zeros((M,J,nc));y_=np.zeros((M,J,nc));lift=.040*wd/ (1.) *np.interp(Rm,[0,.1,.9,1],[.4,1,1,.2])
            if far:x_[...,1]=np.cos(a1);y_[...,1]=-np.sin(a1)
            else:
                x_[...,1]=.10*np.cos(f0);y_[...,1]=-.10*np.sin(f0);x_[...,2]=x_[...,1]+.45*np.cos(a1);y_[...,2]=y_[...,1]-.45*np.sin(a1);x_[...,3]=x_[...,2]+.45*np.cos(a2);y_[...,3]=y_[...,2]-.45*np.sin(a2)
            x_*=wd[...,None];y_*=wd[...,None]
            if not far:y_[...,0]-=lift*1.6
            # split: each half runs out into its own point and goes its own way
            g_=np.clip((Rm-Rs[:,None])/np.maximum(1-Rs[:,None],.03),0,1)*split[:,None];cen=wd*.5;tp=(1-g_**1.6*.97)[...,None];x_=cen[...,None]+(x_-cen[...,None])*tp;y_=y_*tp;le=((1-Rs)*ln[kk])[:,None];x_+=(g_**1.4*le*rng.uniform(.03,.22,M)[:,None])[...,None];y_+=(g_**1.6*le*rng.normal(-.06,.13,M)[:,None])[...,None]
            V=C_+(sg*x_)[...,None]*b_+y_[...,None]*n_;U=(uo+strip/8.)[:,None,None]+(.5+sg*cs*.5)[None,None]/8.;vU=np.broadcast_to(np.where(broken[:,None,None],np.minimum(RR+.0,1)*1.0,RR),(M,J,nc));vU=np.where((broken&~D[kk])[:,None,None],vU+(1-Rb)[:,None,None]*ss(.75,1.,R0)[None,:,None],vU)
            a_=np.arange(M)[:,None,None]*(J*nc)+np.arange(J-1)[None,:,None]*nc+np.arange(nc-1)[None,None];F=np.stack([a_,a_+1,a_+nc+1,a_+nc],-1);F=(F if sg>0 else F[...,::-1]).reshape(-1,4);V=V.reshape(-1,3)
            if sp.get('off') is not None:V=sp['off'](V)
            geos[i].add(V,F,uv=p3(np.broadcast_to(U,(M,J,nc)),np.clip(vU,0,1)).reshape(-1,2),m=np.repeat(mt,(J-1)*(nc-1)))
            if not far:   # threads where a tip has torn
                fr=np.nonzero((split|broken)&(rng.random(M)<.25+.5*old))[0];V4=V.reshape(M,J,nc,3)
                if len(fr):
                    e=rng.integers(1,nc,len(fr));p_=V4[fr,-1,e];d_=nrm(V4[fr,-1,e]-V4[fr,-4,e]);u_=np.stack([(uo+strip/8.)[fr]+.06,np.full(len(fr),.985)],1)
                    for mm in np.unique(mt[fr]):o=mt[fr]==mm;n0=len(geos[i].V);hairs(geos[i],np.repeat(p_[o],2,0),nrm(np.repeat(d_[o],2,0)+rng.normal(0,.25,(2*o.sum(),3))),np.repeat(ln[kk][fr][o],2)*rng.uniform(.02,.13,2*o.sum()),rng,int(mm),t=(.00025,.0007),n=5);geos[i].U[n0]=np.repeat(np.repeat(u_[o],2,0),16,0)
        info.append(dict(p=np.round(p0[i],4).tolist(),dir=np.round(nrm(at(T,i,np.array(.2))),4).tolist(),az=round(float(az[i]),4),L=round(float(L[i]),3),age=round(float(age[i]),3),state=sp.get('state','live'),tip=np.round(r[i,-1],3).tolist(),leaflets=int(M)))
    return geos,info
def halfs(s,L):
    """half the rib's width and height at s (0..1) of a frond of length L"""
    k=(np.asarray(L)/5.)**.8;m=np.asarray(s)*np.asarray(L);w=np.interp(s,[.09,.22,.45,.75,1.],[.034,.026,.0175,.0085,.0018])*k;h=np.interp(s,[0,.05,.10,.22,.45,.75,1.],[.010,.014,.019,.0185,.0140,.0072,.0016])*k;return w,h
def rib(g,sp,rng,at,L,dead,spear,lod,num):
    """the stalk and the rib in one body: corners 20 mm apart on the first 1.3 m, 37 round"""
    far=lod>=2;PL=1.29;m=np.concatenate([np.arange(0,min(PL,L*.9),.020 if not far else .11),np.linspace(min(PL,L*.9),L,int((L-min(PL,L*.9))/(.055 if not far else .35))+2)]);s=m/L;n=len(m);k=36 if not far else 9;P,T,N,S=at(s);w,h=halfs(s,L);hold=sp.get('hold',.13);cw=sp.get('clasp',.125);sd=rng.uniform(0,99)
    base=np.exp(-(m/.23)**1.6);W=w+(cw-w)*base*(m<1.2);a=np.arange(k+1)/k*TA;a[-1]=0;ca,sa=np.cos(a),np.sin(a);pr=np.zeros((n,k+1,2))
    for i in range(n):
        q=ss(.14,.34,s[i]);x=np.sign(sa)*np.abs(sa)**.85*W[i];up=np.maximum(ca,0);dn=np.minimum(ca,0)
        # the stalk is hollowed above; further out a ridge stands between the two rows of leaflets
        top=h[i]*(mix(.55-.75*(1-np.abs(sa))*(1-base[i]),.95*np.clip(1-np.abs(sa),0,1)**.8+.12,q))*(ca>0);bot=h[i]*1.15*dn;y=np.where(ca>0,top*np.minimum(1,up*3),bot);y=y+base[i]*x**2/(2*max(hold,.03));pr[i]=np.stack([y,x],-1)
    if spear:pr*=.8
    pr*=(1+.040*noise3(p3(m[:,None]*9,ca[None]*1.2,sa[None]*1.2+sd),5)+.016*noise3(p3(m[:,None]*26,ca[None]*3,sa[None]*3+sd),6)+(.030 if dead else .007)*noise3(p3(m[:,None]*3.5,ca[None]*9,sa[None]*9+sd),7))[...,None];V=P[:,None]+pr[...,:1]*N[:,None]+pr[...,1:]*S[:,None];V=np.concatenate([V,V[-1:].mean(1,keepdims=True)+T[-1]*.002+0*V[-1:]]);m=np.append(m,m[-1]+.002)
    if sp.get('off') is not None:V=sp['off'](V.reshape(-1,3)).reshape(V.shape)
    old=sp.get('age',.5);kind=int(sp.get('kind',(0 if old<.3 else 3 if old<.55 else 1 if old<.78 else 2) if rng.random()<.75 else rng.integers(4)));from_=0 if dead else int(np.searchsorted(m,min(PL,L*.9)-1e-6));u=(kind+.004+.992*np.arange(k+1)/k)[None]/4;NN=wrapnormals(V).reshape(V.shape);a_=np.arange(len(V)-1)[:,None]*(k+1)+np.arange(k)[None];F=np.stack([a_,a_+1,a_+k+2,a_+k+1],-1)
    if from_:g.add(V[:from_+1].reshape(-1,3),F[:from_].reshape(-1,4),uv=p3(u,m[:from_+1,None]/1.3).reshape(-1,2),m=5,N=NN[:from_+1].reshape(-1,3))
    Vb=V[from_:];a_=a_[:len(Vb)-1];F=np.stack([a_,a_+1,a_+k+2,a_+k+1],-1);g.add(Vb.reshape(-1,3),F.reshape(-1,4),wrap=True,uv=p3(u,m[from_:,None]/.5+sd%1).reshape(-1,2),m=4 if dead else 3,N=NN[from_:].reshape(-1,3))
def materials():
    leafy('leaf_green',kind='leaf',color=(.070,.098,.028),rough=.42,spec=.5,thin=.55,two=True,dust=.4,tex=dict(color='leaf_green.jpg',bump='leaf_relief.jpg',scale=(1,1)))
    leafy('leaf_old',kind='leaf',color=(.175,.120,.038),rough=.55,spec=.4,thin=.5,two=True,dust=.6,tex=dict(color='leaf_old.jpg',bump='leaf_relief.jpg',scale=(1,1)))
    leafy('leaf_dead',kind='leaf',color=(.155,.103,.055),rough=.8,spec=.25,thin=.25,two=True,dust=.8,through=(1.2,.95,.6),tex=dict(color='leaf_dead.jpg',bump='leaf_relief.jpg',scale=(1,1)))
    import crown;crown.materials()
if __name__=='__main__':
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/tools');new();materials();sp=[dict(p=(0,3,0),az=0,el=.55,L=5.2,age=.35,twist=.5),dict(p=(0,3,-2.4),az=0.2,el=-.05,L=5.1,age=.85,twist=-.7,n=100),dict(p=(0,3,2.4),az=-.2,el=1.1,L=5.,age=.05,twist=.3),dict(p=(0,3,4.4),az=0,el=-1.1,L=4.6,age=1,state='dead')]
    t=time.time();G,inf=fronds(sp,3);print('fronds',time.time()-t,[g.tris() for g in G]);O=[g.obj(f'f{i}',MATS_F) for i,g in enumerate(G)];import qt;S=qt.Set(O)
    q=np.array(inf[0]['tip']);S.shot('f_a',(2.3,3.95,.9),(2.6,3.55,0),44,sky='day12plain',turn=1.0,spp=12,expo=-.3);S.shot('f_b',(1.9,2.9,-1.2),(2.0,2.55,-2.0),44,sky='day4',turn=2.0,spp=12);S.shot('f_c',(.35,2.0,5.5),(.5,1.9,4.4),44,sky='day4',turn=2.,spp=12);S.shot('f_d',(.9,3.75,.55),(.65,3.35,0),44,sky='day12plain',turn=1.0,spp=12,expo=-.3)
