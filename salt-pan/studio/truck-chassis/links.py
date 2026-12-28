"""SPRINGS, SHOCKS, LINKS, SHAFTS: everything that hangs between the body and an axle. Each is made at its true length at rest from (0,0,0) along +x
   (coil: hanging down from y=0). RIGID says how far from either end a part keeps its shape; only the plain middle stretches."""
from kit import *
import plan
def materials():
    mat('linkBlack','paint',(.0145,.0145,.0155),rough=.42,spec=.45,coat=.12,coatRough=.30,bump=dict(type='orange',size=.0014,depth=.00003));mat('linkDull','paint',(.0215,.0210,.0205),rough=.55,spec=.42,bump=dict(type='orange',size=.0014,depth=.00003))          # powder coat, satin
    mat('coilRed','paint',(.52,.050,.018),metal=0,rough=.32,coat=.6,coatRough=.12);mat('shockBlue','metal',(.010,.060,.40),metal=.55,rough=.30,coat=.5,coatRough=.10);mat('shaftChrome','chrome',(.62,.62,.63),rough=.07)
    mat('alu','metal',(.62,.62,.61),rough=.32,bump=dict(type='brushed',size=.0005,depth=.00001));mat('bushRubber','rubber',(.020,.020,.021),rough=.7);mat('bushRed','rubber',(.30,.022,.016),rough=.5);mat('jointSteel','metal',(.26,.255,.25),rough=.42,bump=dict(type='cast',size=.0012,depth=.00005))
    mat('grease','plastic',(.10,.045,.02),rough=.25,trans=.0);mat('shaftPaint','metal',(.045,.045,.047),metal=.2,rough=.42);mat('decal','paper',(.70,.70,.69),rough=.4)
def eye(w=.044,R=.0245,rb=.0065,bolt=.014,rubber='bushRubber',ax=(0,0,1),name='eye',body='linkBlack'):
    """a joint's eye about the origin, its axis along z: sleeve, rubber bush with its lips, steel tube"""
    h=w/2;o=[turn([(R-.0048,-h,.0005),(R,-h,.0010),(R,h,.0010),(R-.0048,h,.0005)],64,body,3,closed=True,name=name)]
    for s in(1,-1):o.append(turn([(bolt/2+.0028,h-.004,0),(R-.0040,h-.004,.0),(R-.0040,h+.0002,.0004),(R-.0022,h+.0030,.0015),(bolt/2+.0045,h+.0038,.0012),(bolt/2+.0028,h+.0025,.0006)],56,rubber,4,closed=True,name=name).mul(np.diag([1,1,float(s)])))
    o.append(turn([(bolt/2,-h-.0055,.0004),(bolt/2+.0032,-h-.0055,.0006),(bolt/2+.0032,h+.0055,.0006),(bolt/2,h+.0055,.0004)],40,'zinc',3,closed=True,name=name));q=[p.mul(aim(ax)) for p in o];return q
def rodend(L=.052,R=.0195,th=.010,rs=.0115,name='rodend'):
    """a ball joint in a forged eye at the origin, its bolt axis along z, its shank with thread and lock nut running along +x"""
    f=lambda P:fs(fuse(.008,cyl(P,(0,0,-th),(0,0,th),R,.002),cyl(P,(R*.6,0,0),(L*.62,0,0),rs*1.12,.002)),L2(P[:,0],P[:,1])-R*.66,.001)
    zb=max(th,rs*1.12)+.003;o=[cast(f,(-R-.002,-R-.002,-zb),(L*.62+.004,R+.002,zb),.0011,.00006,'jointSteel',name,most=5200,quiet=True)]
    b=R*.70;q=np.linspace(-1.42,1.42,28);o.append(turn((np.stack([b*np.cos(q),b*np.sin(q)],1),np.stack([np.cos(q),np.sin(q)],1)),56,'shaftChrome',name=name))
    for s in(1,-1):o.append(turn([(R*.665,th*.86,.0003),(R*.665,th+.0006,.0003),(R*.80,th+.0006,.0004),(R*.80,th*.86,0)][::-1],56,'zinc',2,closed=True,name=name).mul(np.diag([1,1,float(s)])))
    o.append(threaded(rs*.92,L*.62,.0016,'zinc',24,name).mul(aim((1,0,0)),(L*.42,0,0)));o.append(hexhead(rs*3.0,.0105,'zinc',name=name).mul(aim((1,0,0)),(L*.72,0,0)));return o
def flipx(ps,L):return [p.mul(np.diag([-1,1,-1.]),(L,0,0)) for p in ps]
def bar(L,r,x0,x1,m='linkBlack',step=.03,n=32,name='bar'):return tube(np.stack([np.linspace(x0,x1,int((x1-x0)/step)+2),np.zeros(int((x1-x0)/step)+2),np.zeros(int((x1-x0)/step)+2)],1),r,n,m,True,name)
def seam(x,r,seed,m='weld',rr=.0042):return weld(ringpath(r+.0004,x,120,axis=(1,0,0))[:, :]*1.0 if False else np.stack([np.full(120,x),r*np.cos(np.arange(120)*TAU/120),r*np.sin(np.arange(120)*TAU/120)],1),rr,m,closed=True,seed=seed)
def sticker(x,r,w,txt,side=1,h=.010):
    """our name on a thin label round a tube"""
    import tyre
    o=[];p=0;L=[]
    for ch in txt:
        if ch==' ':p+=h*.5;continue
        g,wd=tyre.glyph(ch,h,.00035,.9);L.append((g,p));p+=wd+h*.22
    for g,q in L:
        X=g.V[:,0]+x-p/2+q;a=(g.V[:,1]-h/2)/r;R=r+g.V[:,2]-.00005;V=np.stack([X,R*np.sin(a)*1.,R*np.cos(a)],1);N=np.stack([g.N[:,0],g.N[:,1]*np.cos(a)+g.N[:,2]*np.sin(a),g.N[:,2]*np.cos(a)-g.N[:,1]*np.sin(a)],1);o.append(Piece(V,g.I,N,'decal',None,'label'))
    return o
def low():
    """lower arm: thick tube, bushed eyes at both ends, a threaded end for setting the length at the body"""
    L=float(np.linalg.norm(plan.LOWF['b']-plan.Pose0().axle('F',plan.LOWF['a'])));r=.0222;o=eye(.050,.0285,bolt=.016)+flipx(eye(.050,.0285,bolt=.016),L)
    f=lambda P:fs(fu(fu(cyl(P,(.020,0,0),(.070,0,0),r-.0015,.002),cyl(P,(0,0,-.0240),(0,0,.0240),.0280,.001),.010),box(P,(.030,0,0),(.012,.012,.0165),.004),.004),L2(P[:,0],P[:,1])-.0255,0)
    c=cast(f,(-.030,-.030,-.026),(.0712,.030,.026),.0013,.00008,'linkBlack','fork',most=9000);o+=[c]
    o+=[turn([(.0125,.0660,0),(.0215,.0660,.001),(.0215,.0800,.001),(.0125,.0800,0)],6,'zinc',2,name='locknut').mul(aim((1,0,0)))] if False else [hexhead(.041,.014,'zinc',name='locknut').mul(aim((1,0,0)),(.0705,0,0)),threaded(.0165,.030,.0022,'zinc',36,'thread').mul(aim((1,0,0)),(.060,0,0))]
    o+=[turn([(.0165,.0860,.0),(.0222,.0860,.0010),(.0222,.0920,0)],36,'linkBlack').mul(aim((1,0,0)))]+[bar(L,r,.0915,L-.062)]
    o+=flipx([cast(lambda P:fs(fu(cyl(P,(.012,0,0),(.0625,0,0),r,.0005),cyl(P,(0,0,-.0240),(0,0,.0240),.0280,.001),.008),L2(P[:,0],P[:,1])-.0255,0),(-.030,-.030,-.026),(.0632,.030,.026),.0013,.00008,'linkBlack','fork',most=6000)],L)
    o+=[seam(L-.0605,r,3)];return 'linkLow',o,L,(.125,.10)
def up():
    """upper arm: a steel ball in a forged eye at both ends (it can lean in its bracket), threaded into the tube and locked with a nut"""
    L=float(np.linalg.norm(plan.UPF[0]['b']-plan.Pose0().axle('F',plan.UPF[0]['a'])));r=.0165;e=rodend(.052,.0235,.0095,.0110)+[turn([(.0115,.0470,.0006),(r-.002,.0470,.0015),(r,.0490,.001),(r,.0640,0)],48,'linkBlack',4,name='bung').mul(aim((1,0,0)))]
    o=e+flipx(e,L)+[bar(L,r,.0638,L-.0638),seam(.0640,r,5,rr=.0030),seam(L-.0640,r,6,rr=.0030)];return 'linkUp',o,L,(.09,.09)
def track():
    L=float(np.linalg.norm(plan.TRACK['b']-plan.Pose0().axle('F',plan.TRACK['a'])));r=.0160;o=eye(.044,.0235,bolt=.014)+flipx(eye(.044,.0235,bolt=.014),L);e=cast(lambda P:fs(fu(cyl(P,(.012,0,0),(.055,0,0),r,.0005),cyl(P,(0,0,-.0210),(0,0,.0210),.0230,.001),.007),L2(P[:,0],P[:,1])-.0208,0),(-.025,-.025,-.024),(.0558,.025,.024),.0012,.00008,'linkBlack','fork',most=6000)
    o+=[e]+flipx([e],L)+[bar(L,r,.054,L-.054),seam(.0555,r,7,rr=.0036),seam(L-.0555,r,8,rr=.0036)];return 'linkTrack',o,L,(.09,.09)
def tie():
    """tie rod: ball joints with their boots, adjusting sleeves with clamps"""
    a=plan.Pose0();A,B=a.knuckle(1,plan.TIE),a.knuckle(-1,plan.TIE);L=float(np.linalg.norm(A-B));r=.0165;o=[]
    e=balljoint(+1)+[threaded(.0095,.050,.0016,'zinc',28).mul(aim((1,0,0)),(.050,0,0))]+sleeve(.080,.155,.0190)
    o+=e+flipx([p.mul(np.diag([1,-1,-1.]) if False else np.eye(3)) for p in e],L) if False else e+[p.mul(np.diag([-1,1,1.]),(L,0,0)) for p in e];o+=[bar(L,r,.150,L-.150)];return 'linkTie',o,L,(.17,.17)
def balljoint(up=1):
    """a rod's ball joint: the housing about the origin, its stud and boot pointing up (+y) or down, the shank along +x"""
    u=float(up);f=lambda P:fuse(.007,cyl(P,(0,-.0150*u,0),(0,.0110*u,0),.0190,.004),cyl(P,(.010,0,0),(.0560,0,0),.0125,.0015))
    o=[cast(f,(-.022,-.022,-.022),(.058,.022,.022),.0012,.00007,'jointSteel','ball',most=6500,quiet=True)]
    b=[(.0168,.0100,.0008),(.0186,.0120,.0020),(.0178,.0150,.0018),(.0196,.0175,.0018),(.0160,.0215,.0020),(.0165,.0240,.0015),(.0100,.0285,.0012),(.0062,.0290,.0)]
    A=aim((0,u,0));o+=[turn(b,48,'rubberPart',4,name='boot').mul(A),rod((0,.018*u,0),(0,.050*u,0),.0062,20,'zinc'),turn([(.0185,.0100,.0004),(.0192,.0108,.0004),(.0192,.0124,.0004),(.0180,.0128,.0004)],48,'zinc',2,closed=True).mul(A)]
    o+=[turn([(.0040,-.0172,.0004),(.0045,-.0160,.001),(.0120,-.0155,.0005),(.0120,-.0145,0)],24,'jointSteel').mul(A).flip() if False else rod((0,-.0145*u,0),(0,-.0215*u,0),.0032,12,'brass')]
    return o
def sleeve(x0,x1,r):
    f=lambda P:fs(fs(cyl(P,(x0,0,0),(x1,0,0),r,.0012),cyl(P,(x0-.01,0,0),(x0+.02,0,0),.0098),.0005),box(P,((x0+x1)/2,-r,0),(.2,r*.7,.0011),0),.0005);o=[cast(f,(x0-.002,-r-.002,-r-.002),(x1+.002,r+.002,r+.002),.0013,.00008,'linkBlack','sleeve',most=5000,quiet=True)]
    for x in(x0+.012,x1-.012):
        o.append(cast(lambda P:fs(fuse(.003,np.maximum(np.abs(L2(P[:,1],P[:,2])-r-.0022)-.0022,np.abs(P[:,0]-x)-.0060),box(P,(x,-r-.0085,0),(.0060,.0090,.0062),.0015)),box(P,(x,-r-.010,0),(.02,.0100,.0014),0),.0004),(x-.008,-r-.020,-r-.006),(x+.008,r+.006,r+.006),.0011,.00008,'zinc','clamp',most=2600,quiet=True))
        o+=[place(hexbolt(.006,'zinc',False),(x,-r-.0115,.0061),(0,0,1),.3),place(hexbolt(.006,'zinc',False,out=.003),(x,-r-.0115,-.0061),(0,0,-1),.7)]
    return o
def drag():
    p=plan.Pose0();f,e,D=p.pitman();L=float(np.linalg.norm(e-D));o=[]
    a=balljoint(1)+[threaded(.0095,.050,.0016,'zinc',28).mul(aim((1,0,0)),(.050,0,0))]+sleeve(.080,.150,.0190);b=[q.mul(np.diag([-1,1,1.]),(L,0,0)) for q in balljoint(-1)]+[threaded(.0095,.030,.0016,'zinc',28).mul(aim((-1,0,0)),(L-.050,0,0)),hexhead(.024,.011,'zinc').mul(aim((-1,0,0)),(L-.064,0,0))]
    o+=a+b+[bar(L,.0160,.145,L-.074)]
    # the boss the damper bolts to
    t=(1-plan.DAMP['t'])*L;o+=[cast(lambda P:fuse(.004,cyl(P,(t-.016,0,0),(t+.016,0,0),.0200,.0015),cyl(P,(t,0,0),(t,.0225,0),.0125,.0015)),(t-.018,-.022,-.022),(t+.018,.024,.022),.0013,.0001,'linkBlack','boss',most=3000,quiet=True),rod((t,.015,0),(t,plan.DAMP['lift']+.006,0),.0058,20,'zinc'),place(hexbolt(.012,'zinc',True),(t,plan.DAMP['lift']+.0202,0),(0,1,0),.4)]
    return 'linkDrag',o,L,(.26,.09)
def damper():
    p=plan.Pose0();f,e,D=p.pitman();q=D+(e-D)*plan.DAMP['t']+np.array([0,plan.DAMP['lift'],0]);L=float(np.linalg.norm(plan.DAMP['b']-q));B=.300
    o=eye(.026,.0190,bolt=.012,body='shockBlue')+flipx(eye(.026,.0190,bolt=.012,body='zinc'),L)
    prof=[(0,.0170,0),(.0090,.0170,.002),(.0255,.0260,.006),(.0255,B-.012,.004),(.0225,B-.0040,.002),(.0100,B,.001),(.0072,B+.0012,0)];o+=[turn(prof,64,'shockBlue',5,.03,name='body').mul(aim((1,0,0))),bar(L,.0068,B,L-.018,'shaftChrome',n=28),turn([(.0068,L-.040,0),(.0100,L-.039,.001),(.0100,L-.016,.001),(0,L-.016,0)],32,'zinc').mul(aim((1,0,0)))]
    o+=sticker(.165,.0255,.1,'NOIZY',h=.020);return 'linkDamper',o,L,(B+.004,.045)
# ---------------------------------------------------------------- coil and shocks: made along +y from the lower eye, or along -y from the upper one
FLAT=.75
def coil(which='F'):
    """one coil from y=0 (top) down to y=-1. Its wire is round at the length it has at rest. uv.y = height of a point over the middle of the wire (metres), so that the
       film set can keep it round at every length: y = (Y*L0 - uv.y)*(L/L0) + uv.y, with Y from the file, L0 = info length at rest"""
    q=plan.COILF if which=='F' else plan.COILR;P=plan.Pose0();L=float(np.linalg.norm(q['b']-P.axle(which,q['a'])))-plan.SEAT0-plan.SEAT1;c=plan.WIREF if which=='F' else plan.WIRER;n=int(c['turns']*72);t=np.linspace(0,1,n+1);a=t*c['turns']*TAU;f=FLAT/c['turns']       # the last three quarters of a turn lie flat at either end
    w=np.clip(t/f,0,1)*0+np.interp(t,[0,f,1-f,1],[0,0,1,1]);g=np.minimum(t,1-t);y=-(c['r']*1.02+(L-2.04*c['r'])*0)-(L-2.04*c['r'])*0;lead=np.interp(t,[0,f*.6,f,1-f,1-f*.6,1],[0,.4*c['r'],1.6*c['r'],L-2.04*c['r']-1.6*c['r'],L-2.04*c['r']-.4*c['r'],L-2.04*c['r']]);k=np.ones(25)/25;ls=np.convolve(np.pad(lead,12,mode='edge'),k,'valid');yc=-(c['r']*1.02+ls)
    X=np.stack([c['R']*np.cos(a),yc,c['R']*np.sin(a)],1);R=np.interp(t,[0,.02,1-.02,1],[c['r']*.96,c['r'],c['r'],c['r']*.96]);p=sweep(X,circ(1,22),'coilRed',(0,1,0),True,R,name='coil');yy=np.r_[np.repeat(yc,22),np.full(23,yc[0]),np.full(23,yc[-1])];p.uv=np.stack([p.uv[:,0],p.V[:,1]-yy],1).astype(f32);return [p],L
BODY,ROD=.385,.425                             # the rods at the back are 2 cm shorter: wheel up .14 leaves .452 from eye to eye there, down .18 needs .772
def shocklow(coilover,W=None):
    """lower half about its own eye, up along +y. coilover: aluminium body with thread, collar and seat for the coil. else: the blue bypass shock"""
    A=aim((0,1,0));o=[];RO=W['R']+.011 if W else 0;RI=W['R']-.008 if W else 0
    if coilover:
        r=.0290;o+=eye(.030,.0215,bolt=.014,body='alu',rubber='bushRubber');f=lambda P:fs(fuse(.006,cyl(P,(0,0,-.014),(0,0,.014),.0215,.001),fi(cyl(P,(0,.018,0),(0,.046,0),.0200,.002),np.maximum(np.abs(P[:,2])-.0148,-1)-np.clip((P[:,1]-.0345)*1.1,0,.02),.002)),L2(P[:,0],P[:,1])-.0185,0);o+=[cast(f,(-.030,-.024,-.024),(.030,.047,.024),.0014,.0001,'alu','lug',most=5000)]
        o+=[turn([(.018,.040,0),(r-.003,.040,.002),(r,.047,.002),(r,.098,.0004),(r-.0014,.098,0),(r-.0014,.1012,0)],72,'alu',4,.02).mul(A),threaded(r,.215,.0021,'alu',72).mul(A,(0,.098,0)) if False else screw(r,.098,.330,.0021,'alu').mul(A),turn([(r-.0014,.330,0),(r,.330,.0004),(r,BODY-.004,.0015),(r-.005,BODY,.002),(.0130,BODY,.001),(.0122,BODY-.004,0)],72,'alu',4,.02).mul(A)]
        o+=[turn([(.0125,BODY-.001,0),(.0165,BODY+.0005,.0015),(.0150,BODY+.0045,.0015),(.0112,BODY+.0055,.0005)],40,'rubberPart').mul(A)]
        z=plan.SEAT0;c=lambda P:fs(fs(slab(L2(P[:,0],P[:,2])-.0420,P[:,1],z-.026,z-.013,.0012),slab(np.minimum.reduce([L2(P[:,0]-.0420*math.cos(a),P[:,2]-.0420*math.sin(a))-.0052 for a in np.arange(8)*TAU/8]),P[:,1],0,1),.0008),L2(P[:,0],P[:,2])-r+.0004,.0004)
        o+=[cast(c,(-.044,z-.028,-.044),(.044,z-.011,.044),.0013,.0001,'alu','collar',most=9000,quiet=True),turn([(r-.0003,z-.013,.0004),(RO-.021,z-.013,.002),(RO,z-.0075,.002),(RO,z-.0020,.0014),(RO-.0035,z-.0020,.001),(RO-.0045,z-.0050,.002),(RI,z-.0002,.003),(RI-.007,z-.0002,.0),(RI-.008,z+.012,.002),(min(r+.004,RI-.011),z+.012,.001),(r-.0003,z+.004,.001)],96,'alu',4,closed=True,name='seat').mul(A)]
    else:
        r=.0350;o+=eye(.034,.0215,bolt=.014,body='zinc',rubber='bushRed');o+=[turn([(0,.0200,0),(.0150,.0200,.002),(.0165,.0400,.004),(r-.001,.0520,.006),(r,.0560,.002),(r,BODY-.030,.0)],80,'shockBlue',5,.025).mul(A),turn([(r,BODY-.030,0),(r+.0025,BODY-.029,.001),(r+.0025,BODY-.006,.002),(r-.004,BODY,.003),(.0140,BODY,.001),(.0125,BODY-.003,0)],80,'alu',4).mul(A),turn([(.0125,BODY-.001,0),(.0165,BODY+.0005,.0015),(.0150,BODY+.0045,.0015),(.0112,BODY+.0055,.0005)],40,'rubberPart').mul(A)]
        # two bypass tubes on its side with their knobs, as on a desert racer
        for a in(1.48,2.36):                                             # beside and behind, never towards the wheel
            d=np.array([math.sin(a),0,math.cos(a)]);q=lambda h,k,d=d:d*k+np.array([0,h,0]);y0,y1=.090+.05*(a>2),.290+.03*(a>2);o+=[tube(bend([q(y0,r-.004),q(y0,r+.0135),q(y1,r+.0135),q(y1,r-.004)],.012,.006),.0095,24,'shockBlue',name='bypass'),weld(ringpath(.0102,0,60,q(y0,r-.0005),d),.0022,'shockBlue',closed=True,seed=4),weld(ringpath(.0102,0,60,q(y1,r-.0005),d),.0022,'shockBlue',closed=True,seed=5)]
            o+=[place(hexhead(.015,.010,'zinc'),q(y1-.012,r+.0135),(0,1,0),.4),rod(q(y1-.004,r+.0135),q(y1+.018,r+.0135),.0070,24,'alu',.001)]
        s=[p.mul(Rz(PI/2)) for p in sticker(.180,r,.1,'NOIZY',h=.028)];o+=s
    return o
def screw(r,y0,y1,pitch,m,n=64):
    """a long fine thread, open at both ends, along z"""
    k=int((y1-y0)/pitch);st=5;ph=np.arange(k*st+1);pr=np.array([0,1,1,0,0])[ph%st]*.55*pitch;pr[0]=pr[-1]=0;z=y0+ph/st*(y1-y0)/k;th=np.arange(n+1)/n*TAU;Z=np.clip(z[None]+th[:,None]/TAU*pitch,y0,y1);R=r-.55*pitch+pr[None]+0*Z;V=np.stack([R*np.cos(th)[:,None],R*np.sin(th)[:,None],Z],-1).reshape(-1,3);m_=len(z);i,j=np.meshgrid(np.arange(n),np.arange(m_-1),indexing='ij');a,b,c,d=(i*m_+j).ravel(),((i+1)*m_+j).ravel(),((i+1)*m_+j+1).ravel(),(i*m_+j+1).ravel();I=np.r_[np.c_[a,b,c],np.c_[a,c,d]];ar=np.linalg.norm(np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]),axis=1);return Piece(V,I[ar>1e-12],None,m,None,'thread')
def shockup(coilover,W=None,res='z'):
    """upper half about its own eye, down along -y"""
    RO=W['R']+.011 if W else 0;RI=W['R']-.008 if W else 0;A=aim((0,-1,0));o=eye(.030 if coilover else .034,.0215,bolt=.014,body='alu' if coilover else 'zinc',rubber='bushRubber' if coilover else 'bushRed')
    o+=[rod((0,-.030,0),(0,-ROD+(.020 if (W and W is plan.WIRER) or res=='x' else 0),0),.0110,40,'shaftChrome',.001,fine=.03)]
    if coilover:
        f=lambda P:fs(fuse(.006,cyl(P,(0,0,-.014),(0,0,.014),.0215,.001),fi(cyl(P,(0,-.018,0),(0,-.042,0),.0190,.002),np.maximum(np.abs(P[:,2])-.0148,-1)-np.clip((-P[:,1]-.0315)*1.1,0,.02),.002)),L2(P[:,0],P[:,1])-.0185,0);o+=[cast(f,(-.030,-.043,-.024),(.030,.024,.024),.0014,.0001,'alu','lug',most=5000)]
        z=plan.SEAT1;o+=[turn([(.0112,z-.014,.001),(RO-.021,z-.014,.002),(RO,z-.0060,.002),(RO,z+.0020,.0014),(RO-.0035,z+.0020,.001),(RO-.0045,z+.0050,.002),(RI,z+.0002,.003),(RI-.007,z+.0002,.0),(RI-.008,z+.012,.002),(min(.0330,RI-.0115),z+.012,.001),(min(.0300,RI-.0145),z+.002,.001),(.0112,z+.002,.001)],96,'alu',4,closed=True,name='seat').mul(A)]
        o+=[turn([(.0112,z+.002,0),(.0300,z+.002,.003),(.0310,z+.016,.004),(.0235,z+.026,.004),(.0260,z+.036,.005),(.0160,z+.050,.004),(.0112,z+.050,.0)],56,'bushRubber',5,name='stop').mul(A)]
    else:
        o+=[turn([(0,.0200,0),(.0140,.0200,.001),(.0200,.0260,.002),(.0200,.0400,.002),(.0112,.0420,.0)],48,'zinc',4).mul(A)]
        # the reservoir beside it with its clamps, a braided hose down to the head
        c=np.array([0,-.166,-.072]) if res=='z' else np.array([-.072,-.166,0]);D=np.eye(3) if res=='z' else Ry(PI/2);o+=[turn([(0,-.100,0),(.0240,-.100,.004),(.0280,-.094,.002),(.0280,.094,.002),(.0240,.100,.004),(0,.100,0)],72,'shockBlue',5,.025).mul(aim((0,1,0)),c),turn([(.0281,-.060,.0003),(.0300,-.060,.0006),(.0300,-.045,.0006),(.0281,-.045,.0003)],64,'alu',2,closed=True).mul(aim((0,1,0)),c),turn([(.0281,.045,.0003),(.0300,.045,.0006),(.0300,.060,.0006),(.0281,.060,.0003)],64,'alu',2,closed=True).mul(aim((0,1,0)),c)]
        o+=[p.mul((Ry(PI) if res=='z' else np.eye(3))@Rz(PI/2),c) for p in sticker(0,.0280,.1,'NOIZY',h=.022)]
        o+=[tube(smooth([c+np.array([0,.100,0]),c+D@np.array([0,.1200,.004]),c+D@np.array([0,.1310,.026]),D@np.array([0,-.0360,-.030]),D@np.array([0,-.0350,-.0185])],.003),.0055,18,'hose',name='hose'),place(hexhead(.017,.010,'alu'),c+np.array([0,.099,0]),(0,1,0)),place(hexhead(.015,.006,'alu'),D@np.array([0,-.0350,-.0185]),D@np.array([0,0,-1.]))]
    return o
# ---------------------------------------------------------------- drive shafts
def shaft(which):
    a,b=(plan.CASEF,plan.PINF) if which=='F' else (plan.CASER,plan.PINR);L=float(np.linalg.norm(a-plan.Pose0().axle(which,b)));R=.0320 if which=='F' else .0380
    def yoke(P):
        x,y,z=P.T;arms=fi(fu(box(P,(.016,0,0),(.034,.0165,.0420),.006),cyl(P,(.030,0,0),(.0560,0,0),R+.001,.002),.010),(L2(x-.004,y)-.0500),.004);d=fs(arms,np.maximum(np.maximum(np.abs(z)-.0262,x-.030),-1),.006);d=fs(d,L2(x+.0,z*0+y)-.0125 if False else L2(x,y)-.0128,.001);return d
    y=cast(yoke,(-.024,-.045,-.046),(.0580,.045,.046),.0014,.0001,'jointSteel','yoke',most=9000)
    cross=[rod((0,0,-.0400),(0,0,.0400),.0085,24,'jointSteel'),rod((0,-.0400,0),(0,.0400,0),.0085,24,'jointSteel'),turn([(0,-.013,0),(.0135,-.013,.003),(.0135,.013,.003),(0,.013,0)],32,'jointSteel')]+[turn([(.0088,.0270,.0004),(.0126,.0270,.0006),(.0126,.0412,.0008),(0,.0412,0)],36,'zinc').mul(aim(d)) for d in((0,0,1),(0,0,-1),(0,1,0),(0,-1,0))]
    x0=.054;s0,s1=.200,.300                                                                       # slip joint: splines in a boot, then the tube
    A=aim((1,0,0));o=[y]+cross+[turn([(0,x0-.002,0),(R-.001,x0-.002,.001),(R,.110,.002),(R-.004,.116,.002),(R-.004,.150,.002),(R-.008,.156,.001)],56,'jointSteel',4).mul(A)]
    n=9;boot=[(R-.0060,.150,.0008)]+sum([[(R+.0045,.158+i*.0105,.0022),(R-.0050,.1632+i*.0105,.0020)] for i in range(n)],[])+[(R-.0040,.158+n*.0105,.001)];o+=[turn(boot,56,'rubberPart',3,name='boot').mul(A)]
    for x in(.1535,.156+n*.0105):o.append(turn([(R-.0035,x-.004,.0004),(R-.0015,x-.004,.0005),(R-.0015,x+.004,.0005),(R-.0035,x+.004,.0004)],56,'zinc',2,closed=True).mul(A))
    e=.156+n*.0105;o+=[turn([(R-.0090,e-.012,0),(R-.0040,e,.002),(R-.0010,e+.010,.002),(R,e+.014,0)],56,'jointSteel').mul(A),bar(L,R,e+.0135,L-.056,'shaftPaint',n=56),seam(e+.016,R,21),seam(L-.0585,R,22)]
    # balance plates spot-welded to the tube
    for x,a in((.31,.4),(L-.13,2.6)):
        w=cast(lambda P:slab(box(P,(0,0,0),(.013,.011,1),.002),L2(P[:,1],P[:,2]+R)-R,-.001,.0026,.0006) if False else fi(np.maximum(np.abs(L2(P[:,1],P[:,2])-R-.0012)-.0014,-P[:,2]),box(P,(x,0,R),(.013,.011,.02),.002),.0005),(x-.015,-.013,R-.006),(x+.015,.013,R+.004),.0011,.0001,'zinc','plate',most=900,quiet=True);o.append(w.mul(Rx(a)))
    o+=[p.mul(np.diag([-1,1,-1.])@Rx(PI/2*0),(L,0,0)) for p in[y]+cross[:3]+cross[3:]]
    return 'shaft'+which,o,L,(e+.03,.075)
HOSEARC=dict(F=.580,FL=.580,R=.508);HOSETURN=dict(F=.10,FL=-.10,R=.42)     # how long the rubber is (enough for full droop), and which way its bow turns out of the upright
def bow(L,arc):
    """how far a hose of the length arc hangs out when its ends are L apart"""
    if L>=arc:return 0.
    t=np.linspace(0,1,600);g=np.sin(PI*t)**1.5;a,b=0.,arc
    for _ in range(40):m=(a+b)/2;a,b=(m,b) if np.hypot(np.diff(t*L),np.diff(g*m)).sum()<arc else (a,m)
    return a
def hosepush(which,L0,L):
    """what is added to every point of the hose when its ends are L apart: (y, z) for the share t of its length. A hose does not stretch, its bow grows"""
    d=bow(L,HOSEARC[which])-bow(L0,HOSEARC[which]);f=HOSETURN[which];return lambda t:(-d*math.cos(f)*np.sin(PI*np.clip(t,0,1))**1.5,d*math.sin(f)*np.sin(PI*np.clip(t,0,1))**1.5)
def hose(which):
    """brake hose with crimped ends, hanging in a soft bow between its two ends"""
    h=plan.HOSEF if which[0]=='F' else plan.HOSER;p=plan.Pose0();a=p.knuckle(1,h['a']) if which[0]=='F' else p.axle('R',h['a']);L=float(np.linalg.norm(h['b']-a));t=np.linspace(0,1,90);H=bow(L,HOSEARC[which]);f=HOSETURN[which];g=np.sin(PI*t)**1.5;X=np.stack([t*L,-H*math.cos(f)*g,H*math.sin(f)*g],1)          # it leans away from the spring, so the left one is a part of its own
    o=[tube(X,.0055,18,'hose',name='hose')]
    for x,s in((0,1),(L,-1)):k=int(np.searchsorted(t*L,.024));u=nrm(X[k]-X[0]) if s>0 else nrm(X[-1-k]-X[-1]);o+=[turn([(0,.000,0),(.0070,.000,.0006),(.0080,.000,.0008),(.0080,.022,.0008),(.0068,.026,.0008),(.0056,.026,.0004),(.0054,.012,0)],28,'zinc').mul(aim(u),(x,0,0)),hexhead(.014,.009,'zinc').mul(aim(-u),(x,0,0))]
    return 'hose'+which,o,L,(.02,.02)
def pitman():
    """the pitman arm about its own axis (upright), reaching back along -x"""
    L=plan.PIT['L'];f=lambda P:fs(fuse(.010,cyl(P,(0,-.012,0),(0,.026,0),.0290,.003),pipe(P,[(-.012,.008,0),(-.07,.002,0),(-L,-.0060,0)],[.0200,.0165,.0165],10,(1,1.25,1)),cyl(P,(-L,-.0200,0),(-L,.0060,0),.0195,.002)),L2(P[:,0],P[:,2])-.0150,.001);n=place(hexhead(.036,.018,'zinc'),(0,-.012,0),(0,-1,0),.3)
    return 'pitman',[cast(f,(-L-.024,-.030,-.032),(.032,.030,.032),.0018,.00012,'jointSteel','pitman',most=9000),n,place(hexhead(.019,.012,'zinc'),(-L,.0060,0),(0,1,0),.5) if False else place(hexbolt(.012,'zinc',True,out=.004),(-L,.0060,0),(0,1,0),.5)],1.,(0,0)
def build(only=()):
    t0=time.time();info={}
    for f in(low,up,track,tie,drag,damper,lambda:shaft('F'),lambda:shaft('R'),lambda:hose('F'),lambda:hose('FL'),lambda:hose('R'),pitman):
        n,o,L,rig=f();save(n,o);info[n]=dict(length=L,rigid=rig)
    flip=lambda ps:[p.mul(Ry(PI)) for p in ps]                              # at the back the shock leans the other way: its bypass tubes point to the rear
    for w,W in(('F',plan.WIREF),('R',plan.WIRER)):c,L=coil(w);save('spring'+w,c);info['spring'+w]=dict(length=L,**W);save('coilLow'+w,shocklow(True,W));save('coilUp'+w,shockup(True,W))
    save('shockLowF',shocklow(False));save('shockUpF',shockup(False));save('shockLowR',flip(shocklow(False)));save('shockUpR',flip(shockup(False,None,'x')));json.dump(info,open(WORK+'/links.json','w'));print(info,f'{time.time()-t0:.0f} s')
if __name__=='__main__':
    import tyre,rim;new();tyre.materials();rim.materials();materials();build()
