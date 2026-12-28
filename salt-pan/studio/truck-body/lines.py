"""THE LINES THE PANELS MEET AT, and small helpers to find points on the skin. Used by every part file."""
from geo import *
from surf import low,green,whole,bump_f,bump_r,sills,shoot,onto,normal,side,plan,ss,ramp,Line,top,glass,roof,screen,nose,tail
W=.002          # half a gap
def S_(x,y,F=low,t=(.0,1.4)):return shoot(F,A3([x,y,0.]),A3(0,0,1),*t)[0]          # a point seen from the side
def T_(x,z,F=low,t=(.9,2.4)):return shoot(F,A3([x,0.,z]),A3(0,1,0),*t)[0]           # from above
def X_(z,y,F=low,t=(1.6,2.8)):return shoot(F,A3([0.,y,z]),A3(1,0,0),*t)[0]          # from the front
def B_(z,y,F=whole,t=(1.2,2.8)):return shoot(F,A3([0.,y,z]),A3(-1,0,0),*t)[0]       # from behind
def loop(ch,items,step=.01,deg=8.):
    """a closed line on the skin: (point, corner radius) one after the other, or a list of points for a smooth stretch"""
    q=[]
    for it in items:
        if isinstance(it,list):
            u=ch.flat(np.array(it));u=curve(u,max(8,int(np.linalg.norm(np.diff(u,axis=0),axis=1).sum()/step)));q+=[(a[0],a[1],0) for a in u]
        else:a=ch.flat(it[0][None])[0];q.append((a[0],a[1],it[1]))
    return rounded(q,step=step,deg=deg)
Sw=lambda x,y:S_(x,y,whole);Tw=lambda x,z:T_(x,z,whole)
PAINT='paint';RUB='rubber seal'
# ---------- the lines the panels meet at ----------
xA=lambda y:.9185+.0205*(np.asarray(y)-.66)            # wing / front door
xB=lambda y:-.1675+.0340*(np.asarray(y)-.66)           # front door / rear door
up=lambda xf,y0,y1,n:[(S_(xf(y),y),0) for y in np.linspace(y0,y1,n)[1:-1]]      # the same line in small steps: panels drawn on different papers must share more than its ends, or the gap wanders
ZL=.8835                                               # how far in the doors' ledge reaches
XC=[S_(x,y) for x,y in curve([(-1.1235,1.40),(-1.114,1.32),(-1.102,1.225),(-1.080,1.170)],13)]
# over the shoulder, up to the glass: in small steps too, for the paper of one panel squeezes what the other stretches
_sh=lambda x0,x1,zs:[T_(x0+(x1-x0)*(z-zs[0])/(zs[-1]-zs[0]),z) for z in zs]
XT=_sh(-1.1235,-1.1239,(.9135,.9110,.9080,.9040,.9000,.8965));XC=XT[::-1]+XC      # rear door / side, from the top down
XAT=_sh(.9329,.9334,(.9155,.9125,.9090,.9050,.9010,.8970));XBT=_sh(-.1436,-.1426,(.9190,.9155,.9120,.9080,.9040,.9000,.8965))      # the same for the front and the middle gap, from below up
ARCH=dict(front=1.530,rear=-1.360)
def arch(c,a,h,n=2.8,y0=.72,k=72,ylo=.60):
    """the wheel opening's line (x,y): half width a at y0, h high above it"""
    t=np.linspace(0,np.pi,k);x=c+a*np.sign(np.cos(t))*np.abs(np.cos(t))**(2/n);y=y0+h*np.abs(np.sin(t))**(2/n);P=np.stack([x,y],1);P=np.concatenate([[[c+a,ylo]],P,[[c-a,ylo]]]);e=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];u=np.linspace(0,e[-1],k*2);return np.stack([np.interp(u,e,P[:,0]),np.interp(u,e,P[:,1])],1)
def arch_mid(c):return arch(c,.565,.44)
def gutter(K,F,P,name,w=.014,depth=.0105,mat='gap dark',close=False,both=True):
    """what one sees at the bottom of a gap"""
    P=onto(F,np.asarray(P));n=normal(F,P);t=un(np.roll(P,-1,0)-np.roll(P,1,0)) if close else un(np.gradient(P,axis=0));b=np.cross(n,t);Q=np.array([(-w/2,-.004),(-w/2,0),(-.002,0),(-.0012,.0035),(.0012,.0035),(.002,0),(w/2,0),(w/2,-.004)])[::-1];K.add('body','gap_'+name,mat,pull(P-n*depth,Q,close=close,qclose=False,fr=(t,b,n)) if (np.cross(t,b)*n).sum()>0 else pull(P-n*depth,Q,close=close,qclose=False,fr=(t,-b,n)),both)
def line(ch,pts,n=60):
    u=ch.flat(np.array(pts));return ch.lift(curve(u,n))
def seg(ch,a,b,n=30):u=ch.flat(np.array([a,b]));return ch.lift(u[0]+(u[1]-u[0])*np.linspace(0,1,n)[:,None])
HEM=roll(.0011,.017,5,.0036)          # a sheet folded over sharply: 1.1 mm round; from 3.6 mm down the wall is dark (no paint and no sun gets there)
def gapw(a=.00012,b=.00013,k=0.):
    """half a gap that is not quite even along its length: 4.0 to 4.5 mm in all"""
    return lambda p:W+a+b*np.sin(p[:,1]*7.3+p[:,0]*2.1+k)
def S_loop(q,F=low):return shoot(F,np.c_[q,np.zeros(len(q))],A3(0,0,1),0,1.4)
def dish_hem(r,depth,run,rb,n=5,wall=0.):
    """over the rim, down a slope and round into the bottom"""
    al=math.atan2(depth,run);a=np.linspace(0,al,n+1);L=[(r-r*math.sin(t)-0*r,r*(1-math.cos(t)),t) for t in a];d0,h0,_=L[-1];e=np.linspace(al,0,n+1);dx=rb*(np.sin(al)-np.sin(e));dh=rb*(np.cos(e)-np.cos(al));h1=depth-dh[-1];k=(h1-h0)/math.tan(al) if al<1.55 else 0;L+=[(d0-k-x,h1+y,t) for x,y,t in zip(dx,dh,e)];return L
LAMP=[(X_(.4665,1.2625),.010),(X_(.4665,1.0420),.012),(X_(.60,1.0420),0),(X_(.72,1.0420),0),(X_(.80,1.0420),0),(X_(.855,1.0430),.012),(S_(2.1430,1.0950),.016),(S_(2.1330,1.2660),.012),(X_(.875,1.2660),0),(X_(.84,1.2650),0),(X_(.80,1.2640),0),(X_(.72,1.2630),0),(X_(.60,1.2625),0)]      # the headlamp's outline
GR=.4562;GB0,GT0=1.0365,1.2633        # half the opening for the grille and its black frame; its lower and upper edge
Tg=lambda x,z:T_(x,z,green);Sg=lambda x,y:S_(x,y,green);Xg=lambda z,y:X_(z,y,green,(-.6,2.6))
zS=lambda y:.7875-.226*(y-1.6)         # windscreen's side edge
DZ=.7060                 # the roof's seam
zT=lambda y:zS(y)+.0024*np.clip((y-1.84)/.13,0,1)**2      # the same, drawn softly into the roof's seam at the top
screen_edge=lambda s=1:[(Xg(s*zT(y),y),0) for y in np.r_[1.967,1.964,1.960,1.955,1.949,1.942,1.934,1.925,1.915,1.90,np.linspace(1.88,1.52,18)]]      # windscreen and pillar meet along these points
DT=1.9535                              # top of the door frames
xF=lambda y:.8580-1.352*(y-1.43)       # front edge of the front door's frame
xQ=lambda y:-2.0935+.270*(y-1.44)       # rear edge of the rear side window
TG=[(.7100,1.94),(.7440,1.70),(.7750,1.475)]      # tailgate's edge (z,y), up to where it bends over into the roof
LT=1.4100;LB=1.1520;LI=.6680;XT=-2.1740          # tail lamp: top, bottom, inside, its tip on the side
tl_curve=[Sw(*p) for p in((-2.1740,1.4070),(-2.2150,1.388),(-2.2560,1.358),(-2.2900,1.312),(-2.3120,1.260),(-2.3260,1.205),(-2.3350,LB+.001))]
XE=Line(np.array([(p[1],p[0]) for p in tl_curve])[::-1])          # the lamp's front edge: where along the truck it is at a height
def tl_end(y):return Sw(float(XE(y)),y)
def tl_row(y,z0,step=.012):
    """points round the rear corner at one height, from z0 on the back to the lamp's front edge on the side; always the same ones, for the lamp and for the metal round it"""
    o=A3(-2.02,y,.60);p,q=B_(z0,y),tl_end(y);a0,a1=[math.atan2(t[2]-o[2],-(t[0]-o[0])) for t in(p,q)];a=np.linspace(a0,a1,max(4,int(np.linalg.norm(p-q)*1.25/step)));r=shoot(whole,o,np.stack([-np.cos(a),0*a,np.sin(a)],1),.02,1.0);r[0],r[-1]=p,q;return [t for t in r]
def tl_edge(y0,y1,step=.010):return [tl_end(y) for y in np.linspace(y0,y1,max(3,int(abs(y1-y0)*1.2/step)))]
RW=[(B_(.752,1.478),.040),(B_(.728,1.62),0),(B_(.6860,1.9180),.045),(B_(-.6860,1.9180),.045),(B_(-.728,1.62),0),(B_(-.752,1.478),.040)]     # rear window's opening
PL=[(B_(.232,1.0960),.018),(B_(.232,1.2840),.030),(B_(-.232,1.2840),.030),(B_(-.232,1.0960),.018)]
yr=1.0440
xBg=lambda y:-.1425+.078*(np.asarray(y)-1.41)          # front / rear door between the windows
xCg=lambda y:-1.1240+.036*(np.asarray(y)-1.41)         # rear door / rear side window
def off(F,d):
    """the same skin, d further in"""
    return lambda p:F(p)+d
def ccw(q):return q if area(q)>0 else q[::-1]
def ins(q,d):
    """a closed line on paper, d further inside (negative: outside)"""
    return inset(ccw(q),d)
GK=dict(kind='q',c=(-1.30,.90),R=1.05,t=(.5,1.9))          # the paper the tailgate is cut out on: unrolled round a line across the truck, so that it can bend over into the roof
def gate_edge(n=34):
    """the tailgate's edge on the right side, from the lamp's top to the roof's rear corner"""
    L=Line(np.array(TG)[::-1][:,::-1]);p=[B_(float(L(y)),y) for y in np.linspace(LT+.02,1.93,n)];x0=p[-1][0];return p+[Tw(x,z) for x,z in zip(np.linspace(x0+.004,-2.121,9),np.linspace(.7104,.7061,9))]
GZ=float(Line(np.array(TG)[::-1][:,::-1])(LT))          # where that edge meets the lamp
gate_corner=lambda:Tw(-2.118,DZ)
gate_top=lambda n=15:[Tw(-2.118,z) for z in np.linspace(DZ,-DZ,n)]
def innerline(q,d,s=.010,step=.004):
    """a line d further inside with gently rounded corners and no loops where the corner is tighter than d"""
    q=ccw(q);e=ins(q,d);a=q;b=np.roll(q,-1,0)-a;L=(b*b).sum(1);m=np.full(len(e),9.)
    for i in range(0,len(e),500):
        w=e[i:i+500,None]-a;t=np.clip((w*b).sum(2)/L,0,1);m[i:i+500]=np.linalg.norm(w-b*t[...,None],axis=2).min(1)
    e=e[m>d*.985];c=np.r_[e,e[:1]];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];n=int(l[-1]/step);t=np.arange(n)/n*l[-1];r=np.stack([np.interp(t,l,c[:,k]) for k in(0,1)],1);f=np.fft.rfftfreq(n,l[-1]/n)
    return np.fft.irfft(np.fft.rfft(r,axis=0)*np.exp(-2*(np.pi*f*s)**2)[:,None],n,axis=0)
def pane(K,part,name,F,kind,q,mat,T=.004,off_=.003,frit=0,dots=0,both=True,cell=.05,**c):
    """a sheet of glass T thick on the skin F, off_ below it, with the black border baked on its inside"""
    k=lambda d:Chart(off(F,d),kind,**c);o=skin(k(off_),[q],roll(.0006,T/2,2),cell=cell,tol=3);i=skin(k(off_+T),[q],None and 0 or [(0.,0.,0.)],cell=cell,tol=3).flip();K.add(part,name,mat,[o,_edge(k,q,off_,T),i],both)
    if frit:
        c1=k(off_+T+.0005);r=[ccw(q),innerline(q,frit)];a=skin(c1,r,[(0.,0.,0.)],cell=cell,tol=3);D=[]
        if dots:
            for j,(rd,g) in enumerate(((.0011,.0022),(.0008,.0050),(.0005,.0074))):
                l=innerline(q,frit+g);e=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[l,l[:1]],axis=0),axis=1))];n=int(e[-1]/.0034);t=(np.arange(n)+(j%2)*.5)/n*e[-1];l=np.r_[l,l[:1]];p=np.stack([np.interp(t,e,l[:,0]),np.interp(t,e,l[:,1])],1);P=c1.lift(p);N=normal(c1.F,P);x=un(np.cross(N,A3(0,1,0)));y=np.cross(N,x);w=np.arange(6)/6*2*np.pi;V=(P[:,None]+x[:,None]*(np.cos(w)*rd)[None,:,None]+y[:,None]*(np.sin(w)*rd)[None,:,None]).reshape(-1,3);f=np.array([[0,2,4],[0,1,2],[2,3,4],[4,5,0]]);f=(np.arange(n)[:,None,None]*6+f).reshape(-1,3);m=Mesh(V,f,np.repeat(N,6,0));e=V[f[0]];D.append(m if np.cross(e[1]-e[0],e[2]-e[0])@N[0]>0 else Mesh(V,f[:,::-1],m.N))
        a=cat([a]+D);K.add(part,name+'_band','glass band',a.flip(),both)      # seen from both sides (the material says so)
def _edge(k,q,o,T):
    """the ground edge between the two faces"""
    p,n,t=loop3(k(o),q);b=np.cross(n,t);e=k(o).flat(p+b*.001);s=1 if (inside(e,ccw(q)).mean()<.5) else -1;m=len(p);P1=p-n*T/2;P2=k(o+T).lift(k(o).flat(p));N=b*s;i=np.arange(m);j=(i+1)%m;F=np.concatenate([np.stack([i,j,m+j],1),np.stack([i,m+j,m+i],1)]);V=np.r_[P1,P2];g=np.cross(V[F[0,1]]-V[F[0,0]],V[F[0,2]]-V[F[0,0]])@N[0];return Mesh(V,F if g>0 else F[:,::-1],np.r_[N,N])
