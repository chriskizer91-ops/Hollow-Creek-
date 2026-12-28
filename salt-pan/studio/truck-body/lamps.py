"""LAMPS, bulbs, badge, shackle and bent steel: small assemblies used at both ends of the truck."""
from lines import *
def flat_lamp(K,mk,q,d,F,lens,refl,name,bulbs,bulbmat,ribs=.0060,axis=2,T=.0030,depth=.030,both=True,cell=.02,rib_h=.0006,bs=1.,edge=.0012,part='body'):
    """a lens let into the skin: smooth outside, ribs inside, a bright trough behind it and bulbs. mk(F) makes the chart; q: the outline as points on the skin; ribs run across axis"""
    A=lambda n,m,g:K.add(part,n,m,g,both);c=mk(off(F,d));p=onto(c.F,q);o_=skin(c,[p],roll(edge,T,4),cell=cell);Fi=off(F,d+T)
    Fr=(lambda p:Fi(p)-rib_h*(1-np.cos(p[...,axis]*2*np.pi/ribs))) if ribs else Fi
    i_=skin(mk(Fr),[onto(Fi,p)],[(0.,0.,0.)],cell=ribs/6 if ribs else cell,least=.0008,tol=90 if ribs else 3).flip();A(name+'_lens',lens,[o_,i_])
    cb=mk(off(F,d+T+.0006));k=cb.flat(onto(cb.F,p));A(name+'_trough',refl,trough(cb,ins(k,.0008),depth))
    if bulbs:
        A(name+'_bulbs',bulbmat,[put(lathe(rounded([(.0052,0),(.0062,.010,.004),(.0046,.0165,.004),(0,.0180)],close=False,step=.003,deg=12),32).tf(None,(0,0,0),bs),b,nb) for b,nb in bulbs]);A(name+'_bases','steel',[put(turned([(.0085,-.006),(.0085,.0010,.001),(.0050,.0020)],32).tf(None,(0,0,0),bs),b,nb) for b,nb in bulbs])
def trough(c,q,depth,n=8):
    """a bowl behind a lens: walls that curve into the bottom"""
    q=ccw(q);w=np.ptp(q,axis=0).min()/2;t=np.linspace(0,1,n+1);V=[];m=len(q);ctr=(q.max(0)+q.min(0))/2;h=(q.max(0)-q.min(0))/2-w
    for a in t:
        d=w*.92*(1-math.cos(a*np.pi/2));z=depth*math.sin(a*np.pi/2);k=np.clip(q-ctr,-h,h)+ctr;u=k+(q-k)*(1-d/w);p=c.lift(u);V.append(p-normal(c.F,p)*z)
    V=np.concatenate(V);F=[]
    for a in range(n):i=np.arange(m);j=(i+1)%m;F+=[np.stack([a*m+i,a*m+j,(a+1)*m+j],1),np.stack([a*m+i,(a+1)*m+j,(a+1)*m+i],1)]
    F.append(fill([ccw(u)])+n*m);g=Mesh(V,np.concatenate(F));nn=normal(c.F,V[:1])[0];return soft(g if g.N[-m:].mean(0)@nn>0 else g.flip(),50)
def bulb(z0,s=1.,shield=False):
    """a halogen bulb looking to +z: socket, glass, wire; z0 is the reflector's vertex"""
    b=turned([(.0125,-.004),(.0125,.0045,.001),(.0085,.0055,.0006),(.0085,.0095,.001),(.0062,.0105)],40).tf(None,(0,0,z0),1);gl=lathe(rounded([(.0060,.0095),(.0060,.0330,.0045),(.0022,.0365,.002),(0,.0368)],close=False,step=.004,deg=12),40).mv(0,0,z0);t=np.linspace(0,1,120);co=np.stack([.0011*np.cos(t*2*np.pi*9),(t-.5)*.0085,.0011*np.sin(t*2*np.pi*9)],1)+[0,0,z0+.0215];w=tube(co,.00042,6);legs=[tube(np.array([[0,s_*.0046,z0+.009],[0,s_*.0046,z0+.0215],[0,s_*.0040,z0+.0215]]),.0004,6) for s_ in(1,-1)]
    G=dict(steel=[b]+legs,glass=[gl],wire=[w,tube(np.array([[0,-.0046,z0+.0215],[0,.0046,z0+.0215]]),.0009,8)]);
    if shield:c=lathe(rounded([(.0112,z0+.0290),(.0112,z0+.0350),(.0085,z0+.0425,.004),(0,z0+.0440)],close=False,step=.003,deg=10),48);G['shield']=[c,lathe(rounded([(0,z0+.0425),(.0075,z0+.0412,.004),(.0102,z0+.0345),(.0102,z0+.0290),(.0112,z0+.0290)],close=False,step=.003,deg=10),48)]+[tube(np.array([[math.cos(a)*.0108,math.sin(a)*.0108,z0+.0300],[math.cos(a)*.0135,math.sin(a)*.0135,z0+.018],[math.cos(a)*.0150,math.sin(a)*.0150,z0+.0050]]),.0009,8) for a in(.5,2.6,4.7)]
    return G
def cube_lamp():
    """a square work lamp, looks to +z, 100 mm wide: housing with cooling fins, frame with four screws, nine small reflectors with a light each, a clear pane"""
    G={};q=rrect(.098,.098,.013,deg=8);G['black steel']=[plate(q,.028,.003,4).mv(0,0,-.018)]+[box(.088,.0032,.020,.0010,2).mv(0,y,-.0545) for y in np.linspace(-.040,.040,9)]+[box(.060,.078,.014,.003,3).mv(0,0,-.052)]
    G['black satin']=[plate([rrect(.100,.100,.014,deg=8),rrect(.082,.082,.007,deg=10)],.011,.0022,4).mv(0,0,.0050)];G['zinc']=[bolts([[x*.0445,y*.0445,.0046] for x in(1,-1) for y in(1,-1)],(0,0,1),.0034,'cap',False)]
    G['lens clear']=[plate(rrect(.0815,.0815,.007,deg=10),.0034,.0005,2).mv(0,0,.0022)];rf=[];ld=[];bk=[]
    for i in range(3):
        for j in range(3):
            x,y=(i-1)*.0262,(j-1)*.0262;cup=lathe([(.0125*math.sqrt(t)+.0022*(1-t),-.0165+.0145*t) for t in np.linspace(.02,1,12)],36);rf.append(cup.flip().mv(x,y,0));ld.append(turned([(.0030,-.0160),(.0030,-.0145,.001),(0,-.0135)],20).mv(x,y,0))
    G['reflector']=rf;G['led ditch']=ld;G['chrome']=[plate([rrect(.0812,.0812,.006,deg=10)]+[circle(.0125,36,((i-1)*.0262,(j-1)*.0262)) for i in range(3) for j in range(3)],.0008,0,back=False).mv(0,0,-.0022)];return G
def shackle():
    """bow and pin, the pin along z, the bow hanging along -y"""
    u=[];
    for t in np.linspace(0,1,41):
        a=np.pi*(t-.5)*1.0
        u.append((0,-.047-.0265*math.cos(a)-.0,.0285*math.sin(a)))
    u=np.array([(0,.004,-.0215),(0,-.012,-.0218)]+[(0,-.030,-.0255)]+u[3:-3]+[(0,-.030,.0255),(0,-.012,.0218),(0,.004,.0215)]);P=curve(u,64);r=np.interp(np.linspace(0,1,64),[0,.1,.5,.9,1],[.0098,.0092,.0108,.0092,.0098]);b=tube(P,1.,24,scale=r);ears=[turned([(.0118,-.0085),(.0190,-.0085,.003),(.0190,.0085,.003),(.0118,.0085)],40).mv(0,0,s*.0215) for s in(1,-1)]
    pin=[turned([(0,-.0500),(.0165,-.0500,.004),(.0165,-.0325,.002),(.0108,-.0325),(.0108,.0330),(.0098,.0360),(0,.0360)],36),plate([rrect(.032,.010,.004,(.0,.0)),circle(.0025,16)],.006,.0012,3).tf(basis((1,0,0),(0,1,0)),(.003,0,-.0560))];return cat([b]+ears),cat(pin)
def fold(pts,r,T,step=1,deg=9):
    """a bent sheet of steel in section: its line with rounded bends, given thickness T"""
    c=rounded([(a,b,r) for a,b in pts],close=False,step=step,deg=deg);d=un(np.diff(c,axis=0));m=np.stack([-d[:,1],d[:,0]],1);n=np.zeros_like(c);n[0]=m[0];n[-1]=m[-1];k=m[:-1]+m[1:];n[1:-1]=k/np.maximum((k*m[1:]).sum(1),.3)[:,None];a=c+n*T/2;b=c-n*T/2;e=T*.28;x=lambda p,q:p+un(q-p)*e
    return ccw(np.concatenate([[x(a[0],b[0])],[x(a[0],a[1])],a[1:-1],[x(a[-1],a[-2])],[x(a[-1],b[-1])],[x(b[-1],a[-1])],[x(b[-1],b[-2])],b[::-1][1:-1],[x(b[0],b[1])],[x(b[0],a[0])]]))
def along_z(Q,z0,z1,n=2):
    """a section (x,y) pulled across the truck"""
    P=np.linspace([0,0,z0],[0,0,z1],n);t=np.tile(A3(0,0,np.sign(z1-z0)),(n,1));return pull(P,Q,fr=(t,np.tile(A3(1,0,0),(n,1)),np.tile(A3(0,1,0),(n,1)))) if z1>z0 else along_z(Q,z1,z0,n)
def ell(a,b,n=96):t=np.arange(n)/n*2*np.pi;return np.stack([a*np.cos(t),b*np.sin(t)],1)
def badge(a=.074,b=.030):
    """looks to +z"""
    peak=lambda k:np.array([(-.034,-.0135),(-.0085,.0135),(.0015,.0030),(.0090,.0105),(.034,-.0135),(.0245,-.0135),(.0090,.0022),(.0012,-.0062),(-.0088,.0030),(-.0245,-.0135)])*k;m=rounded([(x,y,.0009*a/.074) for x,y in peak(a/.074)],step=.01,deg=15)
    rim=plate([ell(a,b),ell(a-.0052,b-.0052)],.009,.0016,4).mv(0,0,.009);fl=plate(ell(a-.0045,b-.0045),.004,.0004,1).mv(0,0,.0052);return rim,fl,plate(m,.0030,.0007*a/.074,3,back=False).mv(0,0,.0082)
