"""THE STEERING WHEEL (about its own middle, its axis +z of its own frame, +y up when straight) and THE DRIVER: a person of 1.75 m, seated, hands at the wheel, plain clothes, cap, dark glasses, scarf, thin leather gloves.
Shapes of flesh and cloth are given as functions (negative inside) and turned into even nets by nets()."""
from lines import *
from lamps import badge
K=Kit('driver')
gs=lambda x,c,w:np.exp(-((x-c)/w)**2)
WC=A3(.2800,1.4050,-.3800);WN=un(A3(-.8820,.4710,0));WU=un(A3(.4710,.8820,0));WZ=A3(0,0,1.);RW_=.187
WR=np.stack([WZ,WU,WN],1)             # wheel frame -> body frame: x right, y up, z to the driver
if np.linalg.det(WR)<0:WR=np.stack([-WZ,WU,WN],1)
# ---------- the wheel ----------
def S(n,m,g):K.add('steer',n,m,g)
a=np.arange(256)/256*2*np.pi;ring=np.stack([RW_*np.cos(a),RW_*np.sin(a),0*a],1)
sec=lambda k:np.stack([(.0150-.0012*np.cos(2*(t:=np.arange(40)/40*2*np.pi)))*np.cos(t),(.0160+.0009*np.sin(3*t))*np.sin(t)],1)
rim=pull(ring,sec(0),up=(0,0,1),close=True)
def grip(V):
    r=np.hypot(V[:,0],V[:,1]);t=np.arctan2(V[:,1],V[:,0]);d=np.stack([V[:,0]*(1-RW_/r),V[:,1]*(1-RW_/r),V[:,2]],1);n=un(d);back=np.clip(-n[:,2],0,1)**2;return V+n*(-.0011*back*(.5-.5*np.cos(t*44))+.00022*noise(V,.02,2,2))[:,None]
S('rim','leather black',rim.bend(grip))
st=np.arange(0,168)/168*2*np.pi;L=[]
for t in st:
    e=np.array([math.cos(t),math.sin(t),0]);b=np.array([-e[1],e[0],0]);p=lambda q,s_:e*(RW_-.0163*math.cos(q))+A3(0,0,.0163*math.sin(q))+b*s_;L.append(tube(np.array([p(-.17,-.0012),p(-.06,-.0004)-e*.0006,p(.06,.0004)-e*.0006,p(.17,.0012)]),.00042,6))
S('stitches','thread',L);S('seam','leather black',tube(np.stack([(RW_-.01585)*np.cos(a),(RW_-.01585)*np.sin(a),0*a],1),.0005,8,close=True))
sp=[]
for t in(0.,np.pi,-np.pi/2):
    q=rounded([(.030,-.021,.003),(.090,-.0165,.02),(.176,-.0140,.0),(.176,.0140,.0),(.090,.0165,.02),(.030,.021,.003)],step=.006,deg=7);h=[slot(.022-.004*i,.0125-.002*i,(.078+.0300*i,0)) for i in range(3)]
    g=plate([q]+h,.0034,.0008,2,step=.006).bend(lambda V:np.c_[V[:,:2],V[:,2]-.0260*ss(.175,.045,V[:,0])]);c,s=math.cos(t),math.sin(t);sp.append(g.tf(np.array([[c,-s,0],[s,c,0],[0,0,1.]])))
S('spokes','black satin',sp);S('hub','black satin',turned([(.034,-.060),(.034,-.030,.002),(.052,-.027,.002),(.052,-.0215,.001),(0,-.0215)],72))
S('hub_bolts','zinc',bolts([(.043*math.cos(t),.043*math.sin(t),-.0214) for t in np.arange(6)*np.pi/3+np.pi/6],(0,0,1),.0050,'socket' if 0 else 'hex',False))
S('horn','leather black',turned([(.0355,-.0215),(.0350,-.0050,.0035),(.024,-.0015,.02),(0,-.0008)],72));S('horn_ring','chrome',turned([(.0385,-.0216),(.0380,-.0150,.0012),(.0352,-.0148)],72))
b1,b2,b3=badge(.022,.0100);S('horn_badge','chrome',[g.tf(np.diag([.75,.75,.45]),(0,0,-.0040)) for g in(b1,b3)] if 0 else [b1.mv(0,0,-.0060),b3.mv(0,0,-.0060)]);S('horn_mark','badge dark',b2.mv(0,0,-.0060))
# ---------- shapes as functions ----------
def smn(k,*D):
    r=D[0]
    for d in D[1:]:h=np.clip(.5+.5*(d-r)/k,0,1);r=d*(1-h)+r*h-k*h*(1-h)
    return r
def smx(k,*D):return -smn(k,*[-d for d in D])
def cap(V,a_,b,r0,r1=None):
    """a round limb from a to b, r0 thick at a, r1 at b"""
    r1=r0 if r1 is None else r1;a_=np.asarray(a_,float);ab=np.asarray(b,float)-a_;t=np.clip((V-a_)@ab/(ab@ab),0,1);return np.linalg.norm(V-a_-t[:,None]*ab,axis=1)-(r0+(r1-r0)*t)
def along(V,a_,b):a_=np.asarray(a_,float);ab=np.asarray(b,float)-a_;return (V-a_)@ab/(ab@ab)
def egg(V,c,r,R=None):
    p=V-np.asarray(c,float);p=p if R is None else p@R;r=np.asarray(r,float);k0=np.linalg.norm(p/r,axis=1);k1=np.linalg.norm(p/(r*r),axis=1);return k0*(k0-1)/np.maximum(k1,1e-9)
def slab(V,c,h,r,R=None):
    p=V-np.asarray(c,float);p=p if R is None else p@R;q=np.abs(p)-(np.asarray(h,float)-r);return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
def near(d,V,f,w=.022):
    """add small shapes f(V) only close to the skin: saves time"""
    k=np.abs(d)<w;d=d.copy();d[k]+=f(V[k]);return d
def ridge(V,s,seed,sh=1.0):
    """long soft folds: ridges of a wandering field"""
    n=noise(V,s,seed,2);return (1-(np.sqrt(n*n+.0100)-.1)*1.9).clip(0,1)**sh          # the crest is round, not a knife's edge
def fr3(z,x):z=un(np.asarray(z,float));x=np.asarray(x,float);x=un(x-z*(x@z));return np.stack([x,np.cross(z,x),z],1)
# ---------- the pose ----------
Z0=-.380;P3=lambda x,y,z:A3(x,y,Z0+z)
UP=un(A3(-.300,.954,0));HIP=A3(-.095,1.165,Z0);NB=HIP+UP*.525
SH={s:P3(-.222,1.606,s*.178) for s in(1,-1)}
hipj={s:HIP+A3(0,0,s*.090) for s in(1,-1)};KN={1:P3(.316,1.172,.150),-1:P3(.300,1.180,-.195)};AN={1:P3(.700,1.020,.088),-1:P3(.655,.998,-.245)}
FD={1:un(A3(.60,.80,.02)),-1:un(A3(.80,.60,-.04))};FNn={1:un(A3(-.80,.60,0)),-1:un(A3(-.60,.80,0))}
AG=math.radians(17);G={s:WC+WZ*s*RW_*math.cos(AG)+WU*RW_*math.sin(AG) for s in(1,-1)};RAD={s:un(G[s]-WC) for s in(1,-1)};TAN={s:un(np.cross(WN,RAD[s]))*(1 if np.cross(WN,RAD[s])@WU>0 else -1) for s in(1,-1)}
def hp(s,a_,b,t):return G[s]+RAD[s]*(a_-(max(t,0)**2 if b<.045 else 0)/(2*RW_))+WN*b+TAN[s]*t          # hand frame: a outwards, b to the driver, t up along the rim
WR_={s:hp(s,.030,.093,-.012) for s in(1,-1)}
def elbow(S0,W,l1,l2,hint):
    d=W-S0;L=np.linalg.norm(d);d/=L;x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(l1*l1-x*x,1e-6));hint=np.asarray(hint,float);o=un(hint-d*(hint@d));return S0+d*x+o*h
EL={s:elbow(SH[s],WR_[s],.292,.262,(0,-1,s*.55)) for s in(1,-1)}
print('elbows',{s:np.round(EL[s],3) for s in EL},'reach',round(float(np.linalg.norm(WR_[1]-SH[1])),3))
D=lambda n,m,g:K.add('driver',n,m,g)
# ---------- gloves ----------
def hit(f,P,dr,r=.4):
    """walk from P along dr until the skin of f is met"""
    P=np.array(P,float);dr=np.broadcast_to(np.asarray(dr,float),P.shape);t=np.zeros(len(P))
    for _ in range(60):t=np.minimum(t+f(P+dr*t[:,None])*.7,r)
    return P+dr*t[:,None]
RHO=Line([(-215,.0246),(-196,.0246),(-140,.0252),(-72,.0263),(-30,.0288),(0,.0325),(24,.0368),(60,.0440)])      # how far a finger's middle stands from the middle of the rim, round it (degrees)
def limb(V,a_,b,up,w0,h0,w1,h1):
    """a flattened limb: w wide and h thick (half), from a to b; up: the thin direction"""
    a_=np.asarray(a_,float);ab=np.asarray(b,float)-a_;L=np.linalg.norm(ab);e=ab/L;u=un(np.asarray(up,float)-e*(np.asarray(up,float)@e));w_=np.cross(e,u);q=V-a_;x=q@e;t=np.clip(x/L,0,1);w=w0+(w1-w0)*t;h=h0+(h1-h0)*t;o=x-t*L;k=np.sqrt(((q@w_)/w)**2+((q@u)/h)**2+(o/((w+h)/2))**2+1e-9);return (k-1)*np.minimum(w,h)
def hand(s):
    """a thin leather glove on a hand that holds the rim: every finger one smooth curl of three bones, wider and wrinkled at the joints, pressed flat where it lies on the wheel"""
    TT=[.0318,.0108,-.0100,-.0298];WW=[.0096,.0100,.0097,.0086];LL=[1.,1.05,1.0,.86];JT=((-34,-98,-150),(-34,-100,-154),(-34,-98,-150),(-36,-94,-140))
    def loc(V):q=V-G[s];t=q@TAN[s];return q@RAD[s]+t*t/(2*RW_),q@WN,t
    def finger(V,k):
        a_,b_,t=loc(V);rho=np.hypot(a_,b_);ph=(np.degrees(np.arctan2(b_,a_))-100)%360-260;e=-204*LL[k];p_=np.clip(ph,e+16,40);rc=RHO(p_);tf=TT[k]+.0006*np.sin(np.radians(p_)*1.4+k);J=JT[k];bulge=sum(gs(p_,j,13) for j in J);bone=sum(gs(p_,(J[i]+J[i+1])/2,15) for i in range(2))
        w=WW[k]*(1-.13*ss(-60,e,p_))*(1+.055*bulge-.035*bone);h=w*(.93-.10*ss(e+45,e+16,p_));q1=(rho-rc-.0007*bulge)/h;q2=(t-tf)/w;q3=np.radians(np.maximum(e+16-ph,0)+np.maximum(ph-40,0))*rc/(w*.95);d=(np.sqrt(np.sqrt(q1**4+q2**4+1.2*q1**2*q2**2+1e-9)+q3**2)-1)*np.minimum(w,h)
        n=np.abs(d)<.008
        if n.any():
            P,R_,T_=p_[n],q1[n],(t-tf)[n];w_=noise(V[n],.012,140+k,2);out=ss(-.1,.5,R_);f=0*P
            for j in J:
                x=(P-j)/57.3*.025+.0011*w_;f=f+out*(-.00055*(.5+.5*np.cos(x*2*np.pi/.0030))*gs(x,0,.0052))-(1-out)*.0013*gs(x+.0004*np.sin(T_*500),0,.0012)-(1-out)*.0006*gs(x,.0034,.0009)
            f=f+.00050*gs(np.abs(T_)-WW[k]*.62,0,.00100)*out-.00035*ridge(np.stack([P/57.3*.025,T_*1.6,0*P+k],1),.011,150+k,2.2)       # the seams along the finger's back, fine creases
            d=d.copy();d[n]+=f
        return d
    def f(V):
        a_,b_,t=loc(V);n_=un(RAD[s]*.995-WN*.05);M=np.stack([n_,WN,TAN[s]],1)
        palm=smn(.012,slab(V,hp(s,.0318,.051,.0005),(.0122,.0345,.0398),.0118,M),limb(V,hp(s,.026,.074,-.008),hp(s,.030,.103,-.012),RAD[s],.0265,.0205,.0272,.0212),limb(V,hp(s,.0215,.070,-.026),hp(s,.0235,.036,-.031),RAD[s],.0130,.0120,.0105,.0105))
        th_=smn(.010,limb(V,hp(s,.0200,.080,.006),hp(s,.0085,.0480,.0330),RAD[s],.0165,.0150,.0132,.0125),limb(V,hp(s,.0085,.0480,.0330),hp(s,.0005,.0318,.0560),RAD[s]*.5-WN*.8,.0116,.0104,.0108,.0098),limb(V,hp(s,.0005,.0318,.0560),hp(s,.0002,.0262,.0800),RAD[s]*.2-WN*1.,.0110,.0092,.0100,.0074))
        kn=[hp(s,.0360,.0160,t_) for t_ in TT];wr=hp(s,.034,.088,-.010);back=ss(.030,.040,a_);g=0*a_
        for k in kn:g=g-.0030*gs(np.linalg.norm(V-k,axis=1),.004,.0105)*back
        for k in kn:u=k-wr;q=V-wr;x=np.clip((q@u)/(u@u),0,1);g=g-.0010*gs(np.linalg.norm(q-x[:,None]*u,axis=1),.0,.0062)*back*ss(.02,.3,x)
        for i in range(3):u=(kn[i]+kn[i+1])/2;g=g+.0022*gs(np.linalg.norm((V-u)-WN*np.clip((V-u)@WN,-.002,.022)[:,None],axis=1),0,.0055)*back
        palm=palm+g;fing=smn(.0024,*[finger(V,k) for k in range(4)]);b=smn(.0060,palm,fing);b=smn(.0085,b,th_)
        cuff=cap(V,hp(s,.030,.100,-.012),WR_[s]+un(EL[s]-WR_[s])*.040,.0292,.0325);b=smn(.012,b,cuff)
        def fine(W):
            aw,bw,tw=loc(W);w=noise(W,.02,36,2);bk=ss(.026,.036,aw)*ss(.018,.030,bw);j=np.linalg.norm(W-hp(s,.0045,.0318,.0560),axis=1);j2=np.linalg.norm(W-hp(s,.0085,.0480,.0330),axis=1);T1=(W-hp(s,.0005,.0318,.0560))@un(hp(s,.0002,.0262,.0800)-hp(s,.0005,.0318,.0560))
            r_=-.0007*ridge(W,.022,34,2.2)*ss(.0,.03,bw+.01)-.0011*(.5+.5*np.cos((bw-.093+.004*w)*2*np.pi/.0080))*gs(bw,.093,.013)
            r_+=-.0009*(.5+.5*np.cos((T1+.0012*w)*2*np.pi/.0034))*gs(T1,0,.0060)*gs(j,0,.016)-.0010*ridge(W,.014,38,1.8)*gs(j2,.0,.020)
            for i in range(3):x=(TT[i]+TT[i+1])/2;r_+=(.00075*gs(tw-x*(1-.25*ss(.03,.08,bw)),0,.00110)-.00030*gs(np.abs(tw-x*(1-.25*ss(.03,.08,bw))),.0028,.0010))*bk*ss(.078,.070,bw)          # three darts on the back of the hand
            r_+=-.0006*gs(bw,.0560,.0006)*ss(-.004,-.012,aw-.040)*0;return r_
        b=near(b,V,fine,.008);b=smx(.0016,b,np.where((np.abs(t)<.085),.0167-np.hypot(a_,b_),-1.));e=un(EL[s]-WR_[s]);return smx(.0020,b,(V-(WR_[s]+e*.034))@e)
    P=np.array([hp(s,a_,b_,t_) for a_ in(-.028,.046) for b_ in(-.026,.10) for t_ in(-.030,.082)]+[WR_[s]+un(EL[s]-WR_[s])*.045]);lo=P.min(0)-.020;hi=P.max(0)+.020;return nets(f,lo,hi,.00130,.62),f
for s in(1,-1):
    g,fh=hand(s);D(f'glove{s}','glove leather',g);e=un(EL[s]-WR_[s]);R=fr3(e,TAN[s]);n=120;t=np.arange(n)/n*2*np.pi
    def rnd(o,off_,f=fh):
        c=WR_[s]+e*o;dr=np.cos(t)[:,None]*R[:,0]+np.sin(t)[:,None]*R[:,1];r=np.full(n,.030)
        for _ in range(14):r-=f(c+dr*r[:,None])*.9
        return c+dr*(r+off_)[:,None]
    th=[]
    for i in range(3):
        x0=([.0318,.0108,-.0100,-.0298][i]+[.0318,.0108,-.0100,-.0298][i+1])/2;bs=np.arange(.0300,.0730,.0034)
        for b_ in bs:
            q=np.array([hp(s,.062,b_+v,x0*(1-.25*float(ss(.03,.08,b_)))+(.0011 if side>0 else -.0011)) for side in(1,) for v in(0,.0011,.0022)])-TAN[s]*.0011;p=hit(fh,q,-RAD[s],.05);th.append(tube(p+RAD[s]*np.array([-.0002,.00025,-.0002])[:,None],.00033,6))
    D(f'glove_stitches{s}','thread',th);D(f'glove_strap{s}','strap',ribbon(rnd(-.002,.0009),.013,.0016,np.tile(e,(n,1)),.0005,close=True));p=rnd(-.002,.0025)[12];D(f'glove_snap{s}','chrome',turned([(.0058,-.0004),(.0052,.0012,.0008),(0,.0017)],32).tf(basis(un(p-(WR_[s]-e*.002))),p-un(p-(WR_[s]-e*.002))*.0008));D(f'glove_seam{s}','thread',tube(rnd(.026,.0002),.00045,6,close=True))
# ---------- shirt ----------
def shirt(V):
    y=(V-HIP)@UP;x=(V-HIP)@A3(.954,.300,0);z=V[:,2]-Z0
    # torso: rings of egg shapes along the spine
    d=smn(.055,egg(np.stack([x,y,z],1),(.012,.060,0),(.118,.150,.172)),egg(np.stack([x,y,z],1),(.018,.270,0),(.112,.190,.165)),egg(np.stack([x,y,z],1),(-.004,.390,0),(.098,.100,.178)))
    d=smn(.05,d,cap(V,HIP+UP*.44,NB+UP*.01,.075,.058))
    for s in(1,-1):d=smn(.045,d,cap(V,NB-UP*.045+A3(0,0,s*.06),SH[s],.050,.058))
    arms=[]
    for s in(1,-1):
        up=un(SH[s]-EL[s]);e=un(EL[s]-WR_[s]);end=WR_[s]+e*.016;ar=smn(.020,cap(V,SH[s],EL[s],.0600,.0480),cap(V,EL[s],end-e*.05,.0490,.0370));tu=along(V,SH[s],EL[s]);tf=along(V,EL[s],WR_[s]);k=np.abs(ar)<.03
        if k.any():
            W=V[k];u=tu[k]*.292;v=tf[k]*.262;h=un(np.cross(np.cross(SH[s]-EL[s],WR_[s]-EL[s]),SH[s]-WR_[s])+1e-9);inner=un(un(SH[s]-EL[s])+un(WR_[s]-EL[s]));q=((W-EL[s])@inner);w=noise(W,.055,41+s,2)*.020;rr=np.linalg.norm(W-EL[s],axis=1)
            f=-.0060*gs(rr,.0,.095)*np.cos((u+w)*2*np.pi/.030)*ss(-.06,.03,q)-.0042*ridge(W@np.stack([up*.45,inner,np.cross(up,inner)],1),.050,43+s,1.6)-.0030*ridge(W@np.stack([e*.55,inner,np.cross(e,inner)],1),.038,53+s,1.8)*ss(-.02,.05,v)-.0035*np.cos((v+w*.6)*2*np.pi/.024)*gs(v,.215,.040)*ss(.30,.22,v)
            ar=ar.copy();ar[k]+=f
        cuff=cap(V,end+e*.058,end-e*.03,.0425,.0408);cuff=smx(.0015,cuff,-(V-end)@e*-1*-1 if False else (V-(end+e*.052))@e,-((V-end)@e));ar=smx(.004,ar,-((V-(end+e*.010))@e));ar=smn(.003,ar,cuff);ar=smx(.0012,ar,-cap(V,end+e*.004,end-e*.08,.0350,.0358));arms.append(ar)
    d=smn(.028,d,arms[0]);d=smn(.028,d,arms[1])
    def folds(W):
        yy=(W-HIP)@UP;xx=(W-HIP)@A3(.954,.300,0);zz=W[:,2]-Z0;w=noise(W,.10,61,2)
        f=-.0075*gs(yy,.085,.070)*(.5+.5*np.cos((yy+.030*w+.25*np.abs(zz))*2*np.pi/.043))*ss(-.02,.05,xx)-.0060*ridge(np.stack([xx*.6,yy*.55+np.abs(zz)*.55,zz*.9],1),.085,62,1.6)
        for s in(1,-1):q=np.linalg.norm(W-(SH[s]-UP*.075+A3(.03,0,-s*.02)),axis=1);f+=-.0060*gs(q,.02,.075)*ridge(np.stack([xx,(yy-.4)*.5+zz*s*.5,zz],1),.030,64+s,1.5)
        pl=np.abs(zz-.004);f+=-.0018*ss(.0190,.0145,pl)*ss(.02,.06,xx);return f-.0005*noise(W,.012,66,2)
    d=near(d,V,folds,.03);hem=.012-.10*0+.010*np.cos(z*14);d=smx(.0025,d,hem-y-.020);neck=cap(V,NB-UP*.03,NB+UP*.2,.0635,.0800);return smx(.003,d,-neck)
D('shirt','shirt cloth',mend(mend(nets(shirt,(-.46,1.10,Z0-.36),(.32,1.78,Z0+.36),.0036,.50,look=2e-3))))
def on(f,P,dr,off_=0.):
    """points pushed along dr until they lie on f"""
    P=np.array(P,float);dr=np.broadcast_to(np.asarray(dr,float),P.shape);t=np.zeros(len(P))
    for _ in range(40):t-=f(P+dr*t[:,None])*.6
    return P+dr*(t+off_)[:,None]
FW=A3(.954,.300,0)
bt=on(shirt,[HIP+UP*y+FW*.2+A3(0,0,.004) for y in(.10,.185,.27,.355,.43)],-FW,-.0002) if False else np.array([HIP+UP*y+FW*.2+A3(0,0,.004) for y in(.10,.185,.27,.355,.43)])
bt=hit(shirt,bt,-FW);D('shirt_buttons','button',[turned([(.0052,-.0004),(.0052,.0012,.0008),(.0034,.0014,.0005),(0,.0009)],28).tf(basis(FW),p) for p in bt])
st_=np.array([HIP+UP*(y+v)+FW*.2+A3(0,0,.004+s*.0128) for s in(1,-1) for y in np.arange(.045,.432,.0036) for v in(0,.0012,.0024)]);st_=(hit(shirt,st_,-FW)+FW*np.tile([-.0002,.00035,-.0002],len(st_)//3)[:,None]).reshape(-1,3,3);D('shirt_stitches','thread',[tube(p,.00032,6) for p in st_])
# collar: two wings of cloth lying on the chest
for s in(1,-1):
    a_=np.linspace(0,1,40);R=fr3(UP,FW);ang=np.radians(np.where(True,18+150*a_,0))*s;c=NB+UP*.004;top=np.array([c+(R[:,0]*math.cos(q)+R[:,1]*math.sin(q)*(1 if R[2,1]>0 else -1))*(.0660)+UP*(.0180-.012*math.cos(q)) for q in ang]);bot=np.array([c+(R[:,0]*math.cos(q)+R[:,1]*math.sin(q)*(1 if R[2,1]>0 else -1))*(.0860+.022*gs(k,0,.25))+UP*(-.026-.030*gs(k,0,.22)-.012*math.cos(q)) for q,k in zip(ang,a_)])
    V=np.stack([top*(1-v)+bot*v+UP*.007*math.sin(v*np.pi) for v in np.linspace(0,1,14)],1);g=grid(V);g=g if (g.N@FW)[:14*10].mean()>0 else g.flip();h=Mesh(g.V-g.N*.0016,g.F[:,::-1],-g.N,g.UV);D(f'collar{s}','shirt cloth',[g,h,tube(np.concatenate([V[0,::1],V[1:,-1],V[-1,::-1][1:]])-0*UP,.0011,8)])
# ---------- trousers ----------
def jeans(V):
    y=(V-HIP)@UP;z=V[:,2]-Z0;d=egg(V,HIP+A3(-.004,.004,0),(.118,.108,.168));L=[]
    for s in(1,-1):
        th=cap(V,hipj[s]+A3(.01,-.004,0),KN[s],.0860,.0590);e=un(AN[s]-KN[s]);en=AN[s]-e*.030;sh=cap(V,KN[s],en,.0610,.0575);l=smn(.028,th,sh);k=np.abs(l)<.035
        if k.any():
            W=V[k];q=np.linalg.norm(W-KN[s],axis=1);tt=along(W,KN[s],AN[s])*.42;w=noise(W,.07,71+s,2)*.022;f=-.0050*gs(q,0,.085)*(.5+.5*np.cos(((W-KN[s])@e+w)*2*np.pi/.036))-.0060*ridge(W*[.45,1,1],.055,73+s,1.6)-.0075*gs(tt,.34,.075)*(.5+.5*np.cos((tt+w)*2*np.pi/.034))
            u=un(np.cross(e,A3(0,0,1)));f+=-.0012*gs((W-KN[s])@A3(0,0,1)-s*.050,0,.0018)*0;l=l.copy();l[k]+=f
        l=smn(.006,l,cap(V,KN[s]+e*.16,en+e*.05,.0520,.0535));l=smx(.003,l,(V-en)@e);l=smx(.0015,l,-cap(V,en-e*.012,en+e*.05,.0470,.0478));L.append(l)      # the cloth never sinks into the boot's shaft
    d=smn(.035,d,L[0],L[1])
    def fo(W):zz=np.abs(W[:,2]-Z0);xx=W[:,0]-HIP[0];return -.0085*gs(xx,.095,.050)*(.5+.5*np.cos((xx*1.0+zz*.55+.02*noise(W,.06,77,2))*2*np.pi/.034))*ss(1.17,1.21,W[:,1])-.0004*noise(W,.010,78,2)
    d=near(d,V,fo,.03);return smx(.004,d,y-.045)
D('trousers','jeans',mend(nets(jeans,(-.28,.900,Z0-.37),(.78,1.34,Z0+.27),.0044,.50)))
# ---------- boots ----------
for s in(1,-1):
    f_,n_=FD[s],FNn[s];R=np.stack([f_,n_,un(np.cross(f_,n_))],1);hl=AN[s]-f_*.052-n_*.086;loc=lambda V:(V-hl)@R
    def half(x):return np.interp(x,[-.002,.02,.06,.11,.17,.205,.235,.258],[.026,.033,.032,.034,.046,.045,.034,.012])
    def boot(V):
        p=loc(V);x,y,z=p.T;top=np.interp(x,[0,.05,.09,.13,.18,.22,.262],[.105,.105,.098,.074,.056,.050,.030]);w=half(np.clip(x,0,.258));mid=.128;dx=np.abs(x-mid)-(mid-.012);k=np.stack([np.maximum(dx,0),y-np.minimum(y,top),z],1);d=np.sqrt(np.maximum(np.abs(x-mid)-.108,0)**2+(z*.040/w)**2)-.038;d=smx(.022,d,y-top,-y+.012);an=cap(V,AN[s]-un(AN[s]-KN[s])*.075,AN[s]-n_*.03,.0480,.0430);d=smn(.022,d,an)
        d=near(d,V,lambda W:(lambda q:-.0022*ridge(q*[1.6,1,.45],.035,81+s,1.7)*gs(q[:,0],.150,.05)*ss(.03,.06,q[:,1])-.0030*(.5+.5*np.cos(q[:,0]*2*np.pi/.03))*gs(q[:,0],.07,.04)*ss(.07,.10,q[:,1])+.0010*gs(q[:,0],.200-.12*(q[:,2]/.05)**2*0,.0012)*ss(.02,.03,q[:,1]))(loc(W)),.02);return smx(.003,d,-(V-(AN[s]-un(AN[s]-KN[s])*.082))@un(AN[s]-KN[s]))
    def sole(V):
        p=loc(V);x,y,z=p.T;w=half(np.clip(x,0,.258))+.0050;mid=.128;d=np.sqrt(np.maximum(np.abs(x-mid)-.110,0)**2+(z*.040/w)**2)-.0425;h=np.where(x<.085,0.,.0)+.011*gs(x,.105,.028);tr=.0040*(np.cos(x*2*np.pi/.0165)>.1)*(y<.009);return smx(.0016,d,y-.0190,-(y-h)+tr*0)
    P=np.array([hl,hl+f_*.27,hl+n_*.12,AN[s]-un(AN[s]-KN[s])*.09]);lo=P.min(0)-.06;hi=P.max(0)+.06;D(f'boot{s}','boot leather',nets(boot,lo,hi,.0032,.6));D(f'sole{s}','rubber',nets(sole,lo,hi,.0030,.6))
    lc=[];ey_=[]
    for k in range(5):
        x=.088+.0145*k;pr=np.array([hl+f_*(x+.004*j)+n_*.16+R[:,2]*q for q,j in zip(np.linspace(-.021,.021,15),np.sin(np.linspace(0,np.pi,15)))]);q_=hit(boot,pr,-n_,.2);h_=1e-4;m_=[un(np.array([boot((p+e)[None])[0]-boot((p-e)[None])[0] for e in np.eye(3)*h_])) for p in(q_[0],q_[-1])];lc.append(tube(q_+n_*np.where(np.minimum(np.arange(15),14-np.arange(15))<1,-.0016,.0013)[:,None],.0019,8));ey_+=[turned([(.0042,-.0004),(.0042,.0007,.0005),(.0031,.0013,.0005),(.0022,.0007,.0004),(.0021,-.0008)],24).tf(basis(m),p) for m,p in zip(m_,(q_[0],q_[-1]))]
    D(f'laces{s}','strap',lc);D(f'eyelets{s}','steel dark' if 'steel dark' in __import__('mats').M else 'steel',ey_)
# ---------- head ----------
HC_=A3(-.198,1.8150,Z0);tl=math.radians(-3);HR=np.array([[math.cos(tl),-math.sin(tl),0],[math.sin(tl),math.cos(tl),0],[0,0,1.]]);hl_=lambda V:(V-HC_)@HR;HP=lambda *p:HC_+HR@A3(*p)
def cran(p):return smn(.03,egg(p,(-.014,.034,0),(.0955,.0800,.0760)),egg(p,(.018,.020,0),(.070,.075,.0680)))
def head(V):
    p=hl_(V);z=np.abs(p[:,2]);m=np.stack([p[:,0],p[:,1],z],1);d=cran(p);d=smn(.030,d,egg(p,(.033,-.030,0),(.0540,.0800,.0565)));d=smn(.024,d,cap(m,(-.004,-.062,.050),(.056,-.094,.017),.0150,.0140));d=smn(.018,d,egg(p,(.0755,-.0965,0),(.0140,.0130,.0170)))
    d=smn(.016,d,cap(m,(.0800,.0215,.012),(.0700,.0235,.043),.0085,.0085));d=smx(.014,d,-egg(m,(.0960,.0030,.0310),(.0180,.0120,.0170)));d=smn(.010,d,egg(m,(.0700,.0010,.0310),(.0125,.0125,.0125)));d=smn(.020,d,egg(m,(.0600,-.0230,.0430),(.0180,.0140,.0165)))
    d=smn(.009,d,cap(p,(.0850,.0140,0),(.1035,-.0265,0),.0060,.0070),egg(m,(.1030,-.0290,0),(.0092,.0078,.0084)));d=smn(.005,d,egg(m,(.0945,-.0325,.0105),(.0095,.0066,.0056)));d=smx(.003,d,-egg(m,(.0990,-.0385,.0058),(.0060,.0046,.0030)))
    q=m.copy();q[:,0]+=.55*z*z/.024*.35;d=smn(.0055,d,egg(q,(.0850,-.0578,0),(.0080,.0042,.0235)),egg(q,(.0840,-.0664,0),(.0080,.0048,.0195)));d=smx(.0022,d,-egg(q,(.0940,-.0620,0),(.0058,.0009,.0235)));d=smx(.004,d,-cap(p,(.0950,-.0440,0),(.0945,-.0515,0),.0020,.0020));d=smx(.010,d,-egg(m,(.0910,-.0790,0),(.0080,.0055,.0200)))
    ear=egg(m,(-.010,-.004,.0765),(.0180,.0310,.0085),np.array([[.96,.10,.26],[-.12,.99,0],[-.25,-.03,.966]]).T);ear=smx(.004,ear,-egg(m,(-.006,-.004,.0850),(.0105,.0200,.0065)));ear=smx(.0025,ear,-egg(m,(-.0035,-.0075,.0850),(.0080,.0098,.0085)));ear=smn(.0030,ear,egg(m,(.0035,-.0075,.0790),(.0040,.0055,.0045)),cap(m,(-.0125,-.0190,.0830),(-.0125,.0060,.0842),.0024),cap(m,(-.0125,.0060,.0842),(-.0035,.0150,.0818),.0022));d=smn(.006,d,ear)
    nk=cap(V,HP(-.026,-.055,0),NB,.0500,.0560);nk=smn(.012,nk,cap(V,HP(.026,-.100,0),NB+FW*.050,.0150,.0140));nk=smn(.004,nk,egg(V,(HP(.026,-.100,0)*.62+(NB+FW*.050)*.38)+FW*.0090,(.0085,.0120,.0080)))
    for s in(1,-1):nk=smn(.007,nk,cap(V,HP(-.020,-.050,s*.0585),NB+FW*.0500+A3(0,0,s*.015)-UP*.006,.0125,.0088));nk=smn(.016,nk,cap(V,HP(-.080,-.030,s*.017),NB-FW*.030-UP*.02+A3(0,0,s*.090),.0190,.0250))      # the two muscles from behind the ear to the breastbone, and the nape
    d=smn(.018,d,nk)
    def fine(W):
        q=hl_(W);x,y=q[:,0],q[:,1];z=np.abs(q[:,2]);m=np.stack([x,y,z],1);w=noise(W,.016,93,2);nl=cap(m,(.0885,-.0290,.0165),(.0790,-.0560,.0300),0.);ey=np.arctan2(y-.001,-(x-.062));re=np.hypot(y-.001,x-.062);f=.0011*gs(nl,0,.0030)-.0004*gs(nl,.005,.004)
        f=f+.00055*(.5+.5*np.cos(ey*9+1.5*w))**3*gs(re,.017,.007)*ss(.045,.052,z)+.0007*gs(y+.0165+.10*(z-.03),0,.0016)*ss(.012,.020,z)*ss(.050,.040,z)*ss(.05,.07,x)       # by the nose, by the eyes, under the eyes
        f=f+.0008*(gs(y+.118+.18*x+.0010*w,0,.0014)+gs(y+.134+.22*x-.0010*w,0,.0014))*ss(-.09,-.10,y)+.0010*(gs(y+.086-.25*x+.0008*w,0,.0016)+gs(y+.072-.25*x,0,.0014))*ss(-.055,-.070,x)       # rings of the neck, creases of the nape
        return f+.00030*ridge(np.stack([x,y*1.3,z],1),.010,92,2.)*ss(.03,-.02,y)*ss(.0,.04,x)+.00012*noise(W,.0045,94,2)
    return near(d,V,fine,.006)
hd=nets(head,HC_-A3(.125,.150,.100),HC_+A3(.130,.125,.100),.0019)
def beard_at(p):
    """how deep a place on the face lies inside the beard (metres), and how much it is moustache"""
    z=np.abs(p[:,2]);x,y=p[:,0],p[:,1];m_=np.stack([x,y,z],1);w=.0030*noise(np.stack([x*2.4+y,y*.9,p[:,2]*2.4],1),.010,101,2)
    up_=np.interp(x,[-.020,.010,.022,.050,.066,.078,.090,.115],[.030,.020,-.018,-.0390,-.0465,-.0470,-.0455,-.0450]);lo=np.interp(x,[-.02,.02,.06,.10],[-.080,-.096,-.1150,-.120]);lp_=egg(m_,(.088,-.0648,0),(.021,.0056,.0188));mo=ss(-.0680,-.0590,y+.10*np.maximum(z-.018,0))*ss(.040,.026,z)*ss(.060,.075,x);return np.minimum.reduce([up_-y-w,y-lo-w,x-.010-w*.6+.02*ss(-.03,-.06,y),lp_-w*.25]),mo
def hair_at(p):
    """the same for the hair that shows under the cap"""
    z=np.abs(p[:,2]);line=-.064+.75*np.maximum(p[:,0]+.030,0)+.35*np.maximum(p[:,0]-.02,0)+5.5*np.minimum(z,.055)**2*ss(-.02,-.05,p[:,0]);return np.minimum.reduce([p[:,1]-line+.0045*noise(p,.014,95,3),.046-p[:,0]+.002*noise(p,.010,96,2),egg(np.stack([p[:,0],p[:,1],z],1),(-.008,-.006,.078),(.024,.036,.020))])
fc=hl_(hd.V[hd.F].mean(1));bdep,bmo=beard_at(fc);hdep=hair_at(fc);rsd=np.random.RandomState(7);ra=rsd.rand(len(fc))
def part_(name,m,k):u,i=np.unique(hd.F[k],return_inverse=True);D(name,m,Mesh(hd.V[u],i.reshape(-1,3),hd.N[u]))
k_h=hdep>.0040+.0035*(ra-.5);k_b=(~k_h)&((ss(-.002,.012,bdep)*.95>ra)|(hdep>.0010+.0030*(ra-.5)))
part_('head','skin',~(k_h|k_b));part_('stubble','skin stubble',k_b);part_('scalp','scalp',k_h)      # the skin is darker where hair grows out of it
def lipreg(V):
    p=hl_(V);z=np.abs(p[:,2]);q=np.stack([p[:,0]+.55*z*z/.024*.35,p[:,1],z],1);return egg(q,(.0890,-.0621,0),(.030,.0084-.0,.0236))
D('lips','lips',nets(lambda V:smx(.0012,head(V)-.00022,lipreg(V)),HP(.070,-.075,0)-A3(0,0,.028),HP(.106,-.050,0)+A3(0,0,.028),.0011))
def strands(name,mat,P,N,Fl,L,rad,lift,bend,curl,seed,seg=3,over=.0005):
    """single hairs: thin three sided threads that leave the skin at P, first along N, then lying over into the direction Fl"""
    q=np.random.RandomState(seed);n=len(P);t=np.linspace(0,1,seg+1)[None,:,None];Fl=un(Fl+q.normal(0,.16,(n,3)));S0=un(np.cross(N,Fl));d0=un(N*lift+Fl*(1-lift)+S0*q.normal(0,.10,(n,1)));L=(L*q.uniform(.62,1.22,n))[:,None,None];ph=q.uniform(0,6.28,(n,1,1));om=q.uniform(2.,4.5,(n,1,1));sg_=q.normal(0,1,(n,1,1))
    C=(P-N*.0007)[:,None]+d0[:,None]*L*t+(Fl-N*lift*.9+A3(0,-.25,0))[:,None]*L*bend*t*t+S0[:,None]*L*curl*(np.sin(ph+om*t)-np.sin(ph))*t*.6+N[:,None]*L*curl*.25*sg_*t*t
    for _ in range(2):
        dd=head(C.reshape(-1,3)).reshape(n,seg+1);low=over+.0016*t[...,0]*np.minimum(1,L[...,0]/.01);C=C+N[:,None]*(np.maximum(low-dd,0)*(t[...,0]>0))[...,None]
    T=un(np.gradient(C,axis=1));a=un(np.cross(T,un(N+.3*S0)[:,None]));b=np.cross(T,a);g=np.arange(3)/3*2*np.pi;R=rad*q.uniform(.75,1.2,(n,1,1,1))*(1-.72*t[...,None]**1.6);O=a[:,:,None]*np.cos(g)[:,None]+b[:,:,None]*np.sin(g)[:,None];V=(C[:,:,None]+O*R).reshape(n,-1,3);O=O.reshape(n,-1,3);V=np.concatenate([V[:,:3*seg],C[:,-1:]],1);O=np.concatenate([O[:,:3*seg],T[:,-1:]],1);m=3*seg+1;i=np.arange(seg-1)[:,None]*3+np.arange(3)[None];j=np.arange(seg-1)[:,None]*3+(np.arange(3)[None]+1)%3;b_=3*seg-3;f=np.concatenate([np.stack([i,j,j+3],-1).reshape(-1,3),np.stack([i,j+3,i+3],-1).reshape(-1,3),np.array([[b_,b_+1,3*seg],[b_+1,b_+2,3*seg],[b_+2,b_,3*seg]])]);F=(np.arange(n)[:,None,None]*m+f[None]).reshape(-1,3);g_=Mesh(V.reshape(-1,3),F,O.reshape(-1,3));e=g_.V[F[:200]];s_=(np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0])*g_.N[F[:200,0]]).sum();D(name,mat,g_ if s_>0 else Mesh(g_.V,F[:,::-1],g_.N))
def roots(prob,n,seed):
    """n places on the head, more where prob is higher"""
    q=np.random.RandomState(seed);T=hd.V[hd.F];A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)*prob;c=np.cumsum(A);i=np.searchsorted(c,q.rand(n)*c[-1]);u,v=q.rand(2,n);k=u+v>1;u[k],v[k]=1-u[k],1-v[k];w=np.stack([1-u-v,u,v],1);return (T[i]*w[...,None]).sum(1),un((hd.N[hd.F[i]]*w[...,None]).sum(1))
tow=lambda v:v@HR.T
# beard and moustache: thick in the middle, thin and scattered towards the edges
pb_=ss(-.004,.014,bdep)*(.75+.25*bmo)*(hdep<0)+.03*(bdep>-.010)*(bdep<.002)*(hdep<0);P,N=roots(pb_,9500,21);p=hl_(P);bd,mo=beard_at(p);sz=np.sign(p[:,2]);z=np.abs(p[:,2]);fr=ss(.030,.075,p[:,0]);un_=ss(-.095,-.108,p[:,1])
fl_=np.stack([-.18+.62*fr+.25*un_,-1.+.35*un_,sz*(.16-.30*fr*ss(.02,.05,z))],1);fm=np.stack([.18+0*z,-.60+0*z,sz*.95*ss(0,.010,z)],1);fl_=fl_*(1-mo[:,None])+fm*mo[:,None];L=(.0085+.0095*ss(-.070,-.100,p[:,1])*fr+.0015*mo)*(.45+.55*ss(-.002,.012,bd))
strands('beard','beard',P,N,tow(un(fl_)),L,.000115,.42,.42,.16,22)
g_=np.random.RandomState(5).rand(len(P))<.10;strands('beard_grey','beard grey',P[g_],N[g_],tow(un(fl_[g_])),L[g_]*1.05,.000115,.45,.40,.20,23)
# the hair under the cap, cut short, longer at the neck
ph_=ss(-.004,.016,hdep)*(fc[:,1]<.058)+.02*(hdep>-.007)*(hdep<0);P,N=roots(ph_,10500,31);p=hl_(P);bk=ss(-.02,-.07,p[:,0]);sz=np.sign(p[:,2]);fl_=np.stack([-.62*(1-bk)-.10*bk,-.80-.2*bk,sz*(-.10*bk)],1);L=(.0120+.0050*bk)*(.30+.70*ss(-.002,.020,hair_at(p)))
strands('hair','hair',P,N,tow(un(fl_)),L,.000110,.30,.30,.13,32)
# eyebrows
for s in(1,-1):
    q=np.random.RandomState(40+s);n=520;u=q.beta(1.3,1.5,n);y0=np.interp(u,[0,.35,.7,1],[.0190,.0235,.0255,.0190])+q.normal(0,1,n)*np.interp(u,[0,.4,1],[.0026,.0022,.0009]);z0=(.0110+.0390*u)*s;o=np.stack([0*u+.125,y0,z0],1);P=HC_+o@HR.T;P=hit(head,P,tow(np.array([[-1.,0,0]]))[0],.09);h=2e-4;N=un(np.stack([head(P+e)-head(P-e) for e in np.eye(3)*h],1));fl_=np.stack([-.25-.3*u,np.interp(u,[0,.3,1],[.85,.35,-.25]),s*(.35+.9*u)],1);strands(f'brow{s}','hair',P,N,tow(un(fl_)),np.full(n,.0078),.00011,.28,.25,.10,50+s)
# cap: six panels, a button, a brim with rows of stitching
def dome(u,v,o):
    """u round, v 0 rim .. 1 top"""
    c,s=np.cos(u),np.sin(u);y0=.030+.026*c;top=.1290;e=np.sin(v*np.pi/2);r=np.cos(v*np.pi/2)**.80;x=-.012+(.1040*c)*r;z=.0835*s*r;y=y0+(top-y0)*e-.004*np.cos(6*u)*0;pan=np.abs(((u/(np.pi/3)+.5)%1)-.5)*np.pi/3;k=o-.0011*gs(pan,0,.028)*ss(1.0,.8,v)+.0006*gs(pan,.040,.009)*ss(.98,.8,v)+.0011*noise(np.stack([x,y,z],-1).reshape(-1,3),.045,97,2).reshape(x.shape);n=un(np.stack([x+.012,(y-.045)*.95,z*1.25],-1));return np.stack([x,y,z],-1)+n*k[...,None]
u=np.linspace(0,2*np.pi,168,endpoint=False);v=np.linspace(0,.985,34);U,W_=np.meshgrid(u,v,indexing='ij');toB=lambda P:HC_+P@HR.T;g=grid(toB(dome(U,W_,0*U+.0048)),closeu=True);c0=HP(-.012,.045,0);g=g if ((g.V-c0)*g.N).sum(1).mean()>0 else g.flip();gi=grid(toB(dome(U,W_,0*U+.0030)),closeu=True);gi=gi if ((gi.V-c0)*gi.N).sum(1).mean()<0 else gi.flip();rimc=toB(dome(u[:,None],np.zeros((168,1)),np.full((168,1),.0039)))[:,0];D('cap','cap cloth',[g,gi,tube(rimc,.0013,10,close=True)]);D('cap_button','cap cloth',turned([(.0072,-.002),(.0070,.0022,.0018),(0,.0034)],32).tf(HR@basis((0,1,0)),HP(-.012,.1325,0)))
bu=np.linspace(-1.12,1.12,70);bv=np.linspace(0,1,22);BU,BV=np.meshgrid(bu,bv,indexing='ij')
def brim(BU,BV,o):
    L=.076*np.cos(BU/1.12*np.pi/2)**.55;b0=dome(BU,0*BU,0*BU+.0035);x=b0[...,0]+L*BV;z=b0[...,2]*(1-.02*BV);y=b0[...,1]+.004-.10*BV*L-.0*z-2.6*z*z*BV-.9*z*z*0+o;return np.stack([x,y,z],-1)
bt_=grid(toB(brim(BU,BV,.0014)));bt_=bt_ if (bt_.N[:,1].mean()>0) else bt_.flip();bb=grid(toB(brim(BU,BV,-.0014)));bb=bb if bb.N[:,1].mean()<0 else bb.flip();D('cap_brim','cap cloth',[bt_,bb,tube(toB(brim(bu,np.ones(70),0*bu)),.0021,10)]);D('cap_stitch','cap thread',[tube(toB(brim(bu[3:-3],np.full(64,q),0*bu[3:-3]+.0016)),.00038,6) for q in(.90,.76,.62,.48)])
# glasses
LN=[]
for s in(1,-1):
    q=rounded([(-.027,.0175,.010),(.026,.0165,.012),(.0225,-.0205,.017),(-.018,-.0205,.017)],step=.003,deg=6);q=q*[s,1];q=ccw(q);cv=lambda x,y:-6.*(x*s*1.0+.0)**2*0-3.2*(x*x+y*y);B=HR@fr3(A3(1,-.06,s*.26),A3(-s*.26*0,0,-1.));ctr=HP(.0985,.0000,s*.0345)
    L_=plate([q],.0020,.0004,2,step=.004).bend(lambda V:np.c_[V[:,:2],V[:,2]+cv(V[:,0],V[:,1])]).tf(B,ctr);D(f'glasses_lens{s}','glass smoke',L_);e_=np.c_[q,cv(q[:,0],q[:,1])-.001];D(f'glasses_frame{s}','black gloss',tube((e_*[1.02,1.02,1])@B.T+ctr,.0019,12,close=True))
    hinge=HP(.0880,.0120,s*.0665);D(f'glasses_arm{s}','black gloss',[ribbon(curve(np.array([HP(.0935,.0125,s*.0600),hinge,HP(.050,.0125,s*.0745),HP(-.010,.0150,s*.0815),HP(-.034,.0020,s*.0800)]),50),.0060,.0026,HR[:,1],.0010)])
D('glasses_bridge','black gloss',tube(curve(np.array([HP(.1030,.0040,.0085),HP(.1085,.0075,0),HP(.1030,.0040,-.0085)]),20),.0016,12))
# scarf: loose rounds of thin cloth
def scarf(V):
    p=V-(NB+UP*.026);R=fr3(UP,FW);q=p@R;a_=np.arctan2(q[:,1],q[:,0]);r=np.hypot(q[:,0]*.93,q[:,1]);h=q[:,2]-.004;w1,w2=.006*np.sin(a_*2+.7),.007*np.sin(a_*3+2.);fr=.5+.5*np.cos(a_)
    d=np.hypot((r-(.0760+.012*fr)),(h+.012+.022*fr-w1)*.80)-.0175;d2=np.hypot(r-(.0715+.006*fr),(h-.016+.010*fr-w2)*.80)-.0155;d3=egg(q,(.086,.004,-.040),(.024,.052,.040));d=smn(.006,d,d2);d=smn(.010,d,d3)
    return near(d,V,lambda W:(lambda t,s_:-.0046*(.5+.5*np.sin(t*1.0+s_)))((W-NB)@UP*2*np.pi/.0125+2.6*noise(W,.045,98,2),1.4*np.sin(a_[np.abs(d)<.02]*2))-.0022*ridge(W,.02,99,1.6),.02)
D('scarf','scarf cloth',mend(nets(scarf,NB-A3(.13,.09,.14),NB+A3(.16,.11,.14),.0024,.6)))
# the seat belt as it is worn: over the left shoulder, across the chest to the tunnel side, and over the lap
n=70;A0=A3(-.215,1.712,-.728);sh=P3(-.215,1.70,-.092);bk=P3(-.190,1.150,.215);t=np.linspace(0,1,n);body=lambda V:np.minimum(shirt(V),jeans(V))
mid=np.array([P3(-.185,1.70,-.190),P3(-.09,1.655,-.160),P3(-.02,1.55,-.106),P3(.02,1.42,-.008),P3(.03,1.30,.085),P3(-.02,1.215,.160)])      # clear of the scarf
c=curve(mid,n);cen=HIP+UP*np.clip(((c-HIP)@UP),0,.47)[:,None];dr=un(cen-c);w=hit(body,c+(-dr)*.10,dr,.3)-dr*.0030
def smooth(P,k=6):
    for _ in range(k):P=np.r_[P[:1],(P[:-2]+2*P[1:-1]+P[2:])/4,P[-1:]]
    return P
w=smooth(w,14)-dr*.0022;P=np.concatenate([curve(np.array([A0,A0*.5+w[0]*.5+A3(0,.004,0),w[0]]),16)[:-1],w,curve(np.array([w[-1],bk*.6+w[-1]*.4,bk]),10)[1:]])
def grad_(V,e=1e-3):return un(np.stack([body(V+np.eye(3)[k]*e)-body(V-np.eye(3)[k]*e) for k in range(3)],1))
P=curve(P,170)
for i_ in range(90):          # it pulls itself tight, and the shirt holds it off
    P[1:-1]+=.45*((P[:-2]+P[2:])/2-P[1:-1])
    if i_%3==2:d=body(P);m=d<.0045;m[:12]=m[-12:]=False;P[m]+=grad_(P[m])*(.0045-d[m])[:,None]
P=smooth(P,3);T=un(np.gradient(P,axis=0));cc=HIP+UP*np.clip(((P-HIP)@UP),0,.47)[:,None];o=un(P-cc);ac=smooth(un(np.cross(o,T)),8);D('belt_chest','belt',ribbon(P,.046,.0014,un(ac),.0006))
lp=curve(np.array([P3(-.20,1.120,-.215),P3(-.06,1.26,-.165),P3(.03,1.30,-.06),P3(.03,1.30,.06),P3(-.06,1.26,.165),bk]),60);dr=un(HIP+A3(.02,-.02,0)-lp);w=smooth(hit(body,lp-dr*.10,dr,.3)-dr*.0030,14)-dr*.0020;w[0]=lp[0];T=un(np.gradient(w,axis=0));D('belt_lap','belt',ribbon(w,.046,.0014,un(np.cross(-dr,T)),.0006))
if __name__=='__main__':K.save()
