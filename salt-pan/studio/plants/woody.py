"""WOOD with a grain: driftwood, stakes, poles, planks, mangrove stems. grain() draws the relief and the colour of a wooden surface (round x along), body() makes
   a round or squared body of it, its ends sawn, broken, worn, hammered or pointed (ends.py), and lets a branch grow out of another body. Thinned with skin()."""
from common import *
from ends import *
STY=dict(drift=dict(c=(.205,.172,.135),g=(.300,.275,.235),d=(.060,.045,.034),deep=.0030,gap=.0070,crack=1.4,red=.15),
         stake=dict(c=(.270,.180,.100),g=(.32,.265,.195),d=(.115,.070,.040),deep=.0007,gap=.0030,crack=.5,red=.5),
         pole=dict(c=(.250,.205,.155),g=(.30,.27,.225),d=(.070,.052,.038),deep=.0011,gap=.0045,crack=1.2,red=.3),
         post=dict(c=(.190,.155,.122),g=(.33,.30,.255),d=(.048,.036,.027),deep=.0032,gap=.0080,crack=1.8,red=.3),
         mang=dict(c=(.180,.140,.105),g=(.27,.245,.205),d=(.060,.042,.030),deep=.0010,gap=.0060,crack=.5,red=.5))
def grain(H,W,Z,C,rng,style,knots=()):
    """Z metres long, C round. Gives relief (m) for the shape, finer relief, colour. knots: (place along 0..1, round 0..1, radius)"""
    q=STY[style];A=np.array;x=((np.arange(W)+.5)/W*C)[None].astype(np.float32);y=((np.arange(H)+.5)/H*Z)[:,None].astype(np.float32);warp=np.zeros((H,W),np.float32);kn=np.zeros((H,W),np.float32);h=np.zeros((H,W),np.float32)
    for ky,kx,r in knots:   # the grain runs round a knot
        dx=(x-kx*C+C/2)%C-C/2;dy=y-ky*Z;d=np.sqrt(dx**2+(dy*.62)**2)/r;warp+=np.sign(dx)*r*1.0*np.exp(-(d/1.5)**2)*np.clip(np.abs(dx)/r*2,0,1);kn=np.maximum(kn,1-ss(.75,1.05,np.sqrt(dx**2+dy**2)/r));h+=r*.16*np.exp(-(d/1.3)**2)
    wx=((x+warp+.004*tile(H,W,Z*3,3,rng))/C)%1.;ix=(wx*W).astype(int)%W;rows=np.arange(H)[:,None];own=lambda a:a[rows,ix]
    f1=own(tile(H,W,Z*2.2,C/q['gap'],rng)+.3*tile(H,W,Z*7,C/q['gap']*1.7,rng));f2=own(tile(H,W,Z*5,C/q['gap']*2.6,rng));f3=own(tile(H,W,Z*16,min(W/3,C/.0011),rng));lump=tfbm(H,W,Z*4,4,rng,4);where=np.clip(.6+.7*tfbm(H,W,Z*4,5,rng,3),.1,1.2)
    v1=np.exp(-(f1/.13)**2)*where;v2=np.exp(-(f2/.2)**2)*np.clip(where-.1,0,1);h+=q['deep']*(-1.0*v1-.45*v2+.35*f1)+q['deep']*.7*lump;crack=np.zeros((H,W),np.float32)
    for j in range(int(q['crack']*(2+Z*C*22))):   # it splits along the grain as it dries
        sy=rng.uniform(0,Z);ln=rng.uniform(.10,.45)*min(1,Z);wd=rng.uniform(.0007,.0021)*(C/.35)**.4;r0,r1=int(max(0,(sy-ln/2)/Z*H)),int(min(H,(sy+ln/2)/Z*H))
        if r1-r0<8:continue
        t=(y[r0:r1,0]-sy)/ln*2;n=np.stack([t*1.2+j*7,0*t+.5,0*t+j],1);half=wd*np.sqrt(np.clip(1-t*t,0,1))*np.clip(.8+.8*noise3(n*3,2),.2,1.5);cx=rng.uniform(0,W)+W/C*(.004*noise3(n,3)+.0012*noise3(n*5,4));w=int(wd*4*W/C)+3;x0=int(cx.mean());xi=np.arange(-w-4,w+5)+x0;d=np.abs(xi[None]-cx[:,None])*C/W;v=np.clip(1-(d/np.maximum(half,1.5e-4)[:,None])**2,0,1)**.6*np.minimum(1,half/wd)[:,None];c=xi%W;crack[r0:r1][:,c]=np.maximum(crack[r0:r1][:,c],v);h[r0:r1][:,c]-=wd*3.2*v
    fuzz=tfbm(H,W,Z/.008,C/.006,rng,3,.6);fine=.00016*f3+.00012*fuzz;soft=tfbm(H,W,Z*5,5,rng,5);hi=np.clip(f1*.6+f2*.3+.5*soft,-1.2,1.2);col=mix(A(q['c']),A(q['g']),(ss(-.5,.9,hi+.3*lump))[...,None])*np.exp(.16*f3+.12*fuzz+.10*f2)[...,None]
    col=mix(col,col*A([1.18,.92,.70]),(ss(.2,1.1,tfbm(H,W,Z*4,4,rng,4))*q['red'])[...,None]);col=mix(col,A(q['d']),(kn*.75*(.7+.3*np.cos(kn*18)))[...,None]);col*=(1-.62*v1*np.clip(q['deep']/.002,.35,1))[...,None]*(1-.30*v2)[...,None]*(1-.82*crack)[...,None]
    hs1=streak(H,W,max(8,int(.045*H/Z)),rng)*.6+streak(H,W,max(6,int(.016*H/Z)),rng)*.5;hs1=hs1[rows,ix];col*=np.exp((.13+.05*q['crack'])*hs1)[...,None];fine=fine+.00009*hs1;o=newout(H,W);cracks(H,W,Z/H,rng,int(q['crack']*(150+1500*Z*C)),(.006,.09),(.00015,.0008),o,area=None,amps=((.03,.0008),(.006,.0003)),slant=.012);k2=np.clip(o['k'],0,1);k2=k2[rows,ix];col*=(1-.72*k2)[...,None];fine=fine-.00045*k2
    spots=ss(.72,.95,tfbm(H,W,Z*30,C*30,rng,4,.6));col=mix(col,A(q['d'])*.8,(spots*.45)[...,None]);return h,fine,np.clip(col,.006,.85),crack
def body(name,m,P,R,rng,style,tex,target=60000,H=2048,W=1024,gz=900,gw=300,ends=('worn','worn'),square=0.,knots=(),up=(1,0,0),paint=None,kind='bark',rough=.85,oval=0.,on=None,hollow_=.02,flat=None,capamp=(1.,1.),heart=None):
    """P the middle line (n x 3), R its radius along (n). ends (foot, head), one of: sawn, old, broken, worn, mallet (see ends.py), point (cut to a point with an axe), None (open: it stands in another body).
       square 0 round .. 1 a batten. flat (a,b): how much wider and thinner than round (planks). paint(col,relief,s,u,rng) may colour it over. on: the Body it grows out of (its foot must start inside); hollow_: how wide its foot runs out.
       tex: name of its pictures; the ends have tex_ends. Gives the objects' list, and f: the middle line, and f['body'], its surface"""
    P=np.asarray(P,np.float64);s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);Z=s[-1];R=np.broadcast_to(np.asarray(R,np.float64),(len(P),));Rm=float(R.mean());C=TA*Rm*(1 if flat is None else sum(flat)/2)
    h,fine,col,crack=grain(H,W,Z,C,rng,style,knots);th=np.arange(gw)/gw*TA;S=np.linspace(0,Z,gz);q=STY[style];caps=[None,None];Re=(float(R[0]),float(R[-1]))
    for e in(0,1):
        if ends[e] not in(None,'point'):caps[e]=Cap(ends[e],Re[e]*(1 if flat is None else max(flat)),q['c'],q['g'],q['d'],np.random.default_rng(rng.integers(1<<30)),384 if Rm<.03 else 640,capamp[e],heart)
    if square:c=np.maximum(np.abs(np.cos(th)),np.abs(np.sin(th)));nn=9.;sq=(np.abs(np.cos(th))**nn+np.abs(np.sin(th))**nn)**(-1/nn);shape=mix(1.,sq*.92,square)
    else:shape=np.ones(gw)
    # rows close together at the ends, where the edge is rounded
    for e in(0,1):
        if caps[e] is None:continue
        ed=dict(sawn=.0022,mallet=.0030,old=.13*Re[e],broken=.0025,worn=.30*Re[e])[ends[e]];ed=min(ed,.5*Re[e]);t=np.linspace(0,1,9 if ends[e] in('sawn','broken') else 26);r=ed*(1-(1-t)**2)
        S=np.concatenate([r,S[S>ed*1.05]]) if e==0 else np.concatenate([S[S<Z-ed*1.05],Z-r[::-1]])
    g=len(S);T,N,B=frames(P,up);L=lambda A:np.stack([np.interp(S,s,A[:,i]) for i in range(3)],1);Pc,Tc,Nc,Bc=L(P),nrm(L(T)),nrm(L(N)),nrm(L(B));Rr=np.interp(S,s,R)
    ix=(np.arange(gw)/gw*W).astype(int);kx=max(0,int(W/gw/2));hs=boxblur(h,max(0,int(H/gz/2)),kx);iy=np.clip((S/Z*H).astype(int),0,H-1);Hh=hs[iy][:,ix];lob=1+.035*noise3(p3(S[:,None]*3/max(.3,Rm*8),np.cos(th)[None],np.sin(th)[None]),21)*(1-square*.8)+oval*np.cos(2*th)[None];rad=(Rr[:,None]*lob+Hh)*shape;Sz=np.repeat(S[:,None],gw,1);edge=np.ones((g,gw))
    fx,fy=(1.,1.) if flat is None else flat
    for e in(0,1):
        k=caps[e];d=(S if e==0 else Z-S)
        if ends[e]=='point':   # three or four flats meet in a blunt, crushed point
            n=int(rng.integers(3,5));a0=rng.uniform(0,TA)
            for i in range(n):a=a0+i*TA/n+rng.normal(0,.15);l=Rm*rng.uniform(4.2,6.5);co=np.cos(th-a);dd=Rm*(.10+.98*np.clip(d/l,0,2)+.02*noise3(p3(d*0+i,d/.004,0*d),3))+.0006*np.sin(d/l*7+i);rad=np.where(co>.05,np.minimum(rad,dd[:,None]/np.maximum(co,.05)[None]),rad)
            continue
        if k is None:continue
        ed=dict(sawn=.0022,mallet=.0030,old=.13*Re[e],broken=.0025,worn=.30*Re[e])[ends[e]];ed=min(ed,.5*Re[e]);t=np.clip(1-d/ed,0,1);ar=np.sqrt(np.clip(1-t*t,0,1));ke=dict(worn=.24,old=.13).get(ends[e],ed/Re[e]);wob=1+(.35*noise3(p3(np.cos(th)*1.8,np.sin(th)*1.8,0*th+e*5),14))*(ends[e] in('worn','old'));edge*=1-(ke*wob)[None]*(1-ar)[:,None]
        if ends[e]=='mallet':rad=rad*(1+(.035+.05*np.clip(noise3(p3(np.cos(th)*4,np.sin(th)*4,0*th),15),0,1))[None]*np.exp(-(d/.009)**1.5)[:,None])
        if ends[e]=='worn':edge*=1-.12*np.clip(1-d/(Re[e]*2.6),0,1)[:,None]**2
        rr=rad[0 if e==0 else -1]*edge[0 if e==0 else -1];z=k.at(np.cos(th)*rr*fx,np.sin(th)*rr*fy);dz=z[None]*np.exp(-(d/(Re[e]*1.6+np.abs(z).max()*2))**2)[:,None];Sz=Sz+(dz if e else -dz)
    rad=rad*edge;V=Pc[:,None]+(np.cos(th)[None]*rad*fx)[...,None]*Nc[:,None]+(np.sin(th)[None]*rad*fy)[...,None]*Bc[:,None]+(Sz-S[:,None])[...,None]*Tc[:,None];vv=Sz/Z
    pic,rel=col,fine
    if paint is not None:
        m0=pic[::8,::8].mean((0,1));pic,rel=paint(pic,rel,(np.arange(H)+.5)/H*Z,(np.arange(W)+.5)/W,rng);tint=np.clip(pic[::8,::8].mean((0,1))/m0,.4,1.05)
        for c in caps:
            if c:c.col=np.clip(c.col*tint*np.clip(1-.30*c.D,0,1)[...,None],.004,.85)
    for e in(0,1):   # the wood by a weathered end is darker and greyer
        if ends[e] in('sawn','old','mallet'):y=(np.arange(H)+.5)/H*Z;d=(y if e==0 else Z-y)[:,None];w=np.exp(-d/(Rm*(1.1 if ends[e]=='old' else .35)))*np.clip(.6+.6*tile(H,W,Z*30,14,rng),0,1);pic=pic*(1-(.45 if ends[e]=='old' else .25)*w)[...,None]
    save_rgb(tex+'.jpg',pic);save_gray(tex+'_relief.jpg',.5+rel/.0016);T_=lambda n:dict(color=n+'.jpg',bump=n+'_relief.jpg',scale=(1,1));mat(m,kind,tuple(np.round(pic.mean((0,1)),4).tolist()),rough=rough,spec=.3,dust=.6,tex=T_(tex))
    cm=Z/H;dp=np.maximum(boxblur(h,int(.007/cm),int(.007/(C/W)))-h,0);hol=np.exp(-dp/.0028*.8)[iy][:,ix];full=V
    if on is not None:
        V,f,l,fA=graft(V,on,hollow_);j=np.arange(gw)[None];i=np.minimum(f.astype(int),g-2);w=f-i;vA=vv[np.minimum(fA.astype(int),g-1),np.arange(gw)];vv=np.where(l>0,vA[None]-l/Z,vv[i,j]*(1-w)+vv[i+1,j]*w);lo=min(0,float(vv.min())-.002);vv=(vv-lo)/(1-lo);hol=hol[i,j];hol=hol*(1-.35*np.exp(-np.arange(len(V))/4.))[:,None]
    o=skin(name,m,V,np.clip(vv,0,1),target,hol);O=[o]
    if any(caps):
        me=m+'_ends';capsheet(tex+'_ends',[c or caps[1-i] for i,c in enumerate(caps)]);mat(me,kind,tuple(np.round(next(c for c in caps if c).col.mean((0,1)),4).tolist()),rough=min(1,rough+.05),spec=.25,dust=.6,tex=T_(tex+'_ends'));G=Geo()
        for e in(0,1):
            k=caps[e]
            if k is None:continue
            i=0 if e==0 else -1;rr=rad[i];x,y=np.cos(th)*rr*fx,np.sin(th)*rr*fy;st=max(1,gw//(220 if Rm>.03 else 130));ring=full[i];capmesh(G,k,ring,Pc[i],Tc[i]*(1 if e else -1),Nc[i],Bc[i],x,y,e,0,int(np.clip(Re[e]/(.0016 if Rm>.03 else .0009),12,64)))
        O.append(G.obj(name+'_ends',[me]))
    return O,dict(P=Pc,N=Nc,B=Bc,T=Tc,S=S,R=Rr,body=Body(full,Pc),caps=caps)
def branch(name,parent,i,a,r,ln,rng,style,tex,rise=.7,bend=0.,end='broken',k=None,target=9000,**kw):
    """a branch (or what is left of it) that grows out of the body parent at its row i, turn a: swollen at its foot, the bark running into it"""
    f=parent;d=nrm(f['N'][i]*math.cos(a)+f['B'][i]*math.sin(a)+f['T'][i]*rise);p=f['P'][i];R=f['R'][i];l0=R*math.sqrt(1+rise**2)*.98;L=l0+ln;side=nrm(np.cross(d,f['T'][i]));c=curve([p,p+d*l0,p+d*(l0+ln*.5)+side*bend*ln*.25,p+d*L+side*bend*ln],60);x=np.linspace(0,1,60)*L;sw=min(.55,max(.05,.78*R/r-1));Rr=r*(1+sw*np.exp(-np.maximum(x-l0,0)/(r*1.1)))*np.interp(x,[0,l0,L],[1,1,.80]);kw={**dict(H=1024,W=512,gz=max(90,int(L/.0022)),gw=max(56,int(TA*r/.0021))),**kw}
    return body(name,tex,c,Rr,rng,style,tex,target,ends=(None,end),on=f['body'],hollow_=k or r*.95,**kw)
