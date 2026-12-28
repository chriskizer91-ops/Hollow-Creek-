"""THE ROOF RACK: rails on the roof, clamps, welded basket, four lamps, two cases, traction boards, bedroll, small bag, straps with buckles, aerial."""
from lines import *
from lamps import *
K=Kit('rack')
A=lambda n,m,g,both=False,part='body':K.add(part,n,m,g,both)
BS='black steel';BT='black trim'
yr_=lambda x,z:float(roof(np.array(x),np.array(z)))
# ---------- rails on the roof ----------
RZ=.600;RL_=[-2.045,-1.440,-.760,-.215];xs=np.linspace(-2.072,-.188,74);h=.0400*np.minimum(1,np.minimum(ss(-2.082,-2.030,xs),ss(-.178,-.230,xs))+.30);P=np.stack([xs,[yr_(x,RZ) for x in xs]+h,np.full(74,RZ)],1);osec=lambda w,h_,n=32,e=2.6:np.stack([w/2*np.sign(np.cos(a:=np.arange(n)/n*2*np.pi))*np.abs(np.cos(a))**(2/e),h_/2*np.sign(np.sin(a))*np.abs(np.sin(a))**(2/e)],1)
tp=np.minimum(1,.55+.45*np.minimum(ss(-2.074,-2.040,xs),ss(-.186,-.220,xs)));A('rail','black satin',pull(P,osec(.032,.024),up=(0,1,0),scale=np.stack([tp,tp],1)),True)
for i,x in enumerate(RL_):
    y=yr_(x,RZ);w=np.linspace(0,1,12);sec=osec(1,1,40,3.2);pl=pull(np.array([[x,y-.004+v*.040,RZ] for v in w]),sec,fr=(np.tile(A3(0,1,0),(12,1)),np.tile(A3(1,0,0),(12,1)),np.tile(A3(0,0,-1),(12,1))),scale=np.stack([.105-.050*np.sin(w*np.pi/2)+.0*w,.040-.010*np.sin(w*np.pi/2)],1));A(f'rail_foot{i}','black satin',pl,True);n=normal(green,T_(x,RZ,green));A(f'rail_pad{i}',RUB,pull(np.array([[x,y-.0060,RZ],[x,y+.0010,RZ]]),sec*[.110,.045],fr=(np.tile(A3(0,1,0),(2,1)),np.tile(A3(1,0,0),(2,1)),np.tile(A3(0,0,-1),(2,1)))),True)
# ---------- clamps and posts ----------
YL=2.1350;YU=2.2330;ZF=.6640;X0,X1=-2.0600,-.2050
for i,x in enumerate((-1.960,-1.140,-.300)):
    y=yr_(x,RZ)+.040;A(f'clamp{i}',BS,[box(.060,.022,.050,.005,4).mv(x,y+.0125,RZ),box(.054,.016,.046,.004,4).mv(x,y-.0125,RZ),box(.044,YL-y-.030,.0080,.0020,3).mv(x,(YL+y+.010)/2,RZ+.012),box(.050,.008,.040,.002,3).mv(x,YL-.0200,RZ)],True)
    A(f'clamp_bolts{i}','zinc',[bolts([[x+dx,y+.0235,RZ-.012] for dx in(-.017,.017)],(0,1,0),.0070,'cap'),put(bolt(.0070,'nut'),(x-.017,y-.0205,RZ-.012),(0,-1,0)),put(bolt(.0070,'nut'),(x+.017,y-.0205,RZ-.012),(0,-1,0)),bolts([[x,YL-.045,RZ+.0160]],(0,0,1),.0080)],True)
# ---------- basket ----------
def ring(y,z,r,rc,x0=X0,x1=X1):return tube(path([(x0,y,-z,rc),(x1,y,-z,rc),(x1,y,z,rc),(x0,y,z,rc)],step=.06,deg=7,close=True),r,28,close=True)
A('basket_low',BS,ring(YL,ZF,.0160,.050));A('basket_up',BS,ring(YU,.6770,.0130,.050,X0-.004,X1+.000))
slx=np.linspace(-1.885,-.330,10);sl=[pull(np.array([[x,YL-.0010,-ZF+.006],[x,YL-.0010,ZF-.006]]),rrect(.030,.020,.0045,deg=12),up=(0,1,0)) for x in slx];A('basket_slats',BS,sl)
wl=[];c=rrect(.0315,.0215,.005,deg=20);c=np.r_[c,c[:1]]
for x in slx:
    for s in(1,-1):wl.append(weld(np.c_[c[:,0]+x,c[:,1]+YL-.001,s*(ZF-np.sqrt(np.maximum(.0165**2-c[:,1]**2,0)))],.0050,.0036,seg=8))
A('basket_welds',BS,wl)
ps=[];pw=[];ci=lambda x,y,z,r:np.array([[x+r*math.cos(a),y,z+r*math.sin(a)] for a in np.linspace(0,2*np.pi,20)])
for x in np.linspace(-1.93,-.33,6):
    for s in(1,-1):ps.append(tube(np.array([[x,YL,s*ZF],[x,YU,s*.6770]]),.0095,18,cap=False));pw+=[weld(ci(x,YL+.0135,s*(ZF+.0015),.0100),.0048,.0036,seg=8),weld(ci(x,YU-.0110,s*.6757,.0100),.0045,.0036,seg=8)]
for z in(-.42,0,.42):ps.append(tube(np.array([[X0,YL,z],[X0-.004,YU,z]]),.0095,18,cap=False));pw+=[weld(ci(X0,YL+.0135,z,.0100),.0048,.0036,seg=8),weld(ci(X0-.004,YU-.0110,z,.0100),.0045,.0036,seg=8)]
A('basket_posts',BS,ps);A('basket_postwelds',BS,pw)
# wind plate behind the lamps, folded, with long holes
hl=[slot(.110,.020,(x,.012)) for x in np.linspace(-.52,.52,7)];wp=plate([rounded([(-.630,-.040,.008),(.630,-.040,.008),(.605,.040,.012),(-.605,.040,.012)],step=.1)]+hl,.0025,.0010,2);Rw=basis((1,.55,0),(0,0,-1));A('wind_plate',BS,wp.tf(Rw,(-.2450,2.1880,0)));A('wind_bolts','zinc',bolts([A3(-.2450,2.1880,0)+Rw@A3(x,-.030,.0002) for x in(-.60,-.2,.2,.60)],Rw[:,2],.0060,'button'));A('wind_foot',BS,[box(.035,.004,.030,.001,2).mv(-.225,YL+.0175,z) for z in(-.60,-.2,.2,.60)])
# ---------- four lamps ----------
CL=cube_lamp()
for i,z in enumerate((-.50,-.17,.17,.50)):
    R=basis((1,-.06,0),(0,0,-1));p=A3(-.1330,2.2230,z)
    for m,g in CL.items():A(f'rooflamp{i}_{m.replace(" ","_")}',{'led ditch':'led roof'}.get(m,m),cat(g).tf(R,p,1.12))
    A(f'rooflamp_bracket{i}',BS,[ribbon(path([(-.180,2.2230,z-.0640),(-.180,YL+.0185,z-.0640,.008),(-.180,YL+.0185,z+.0640,.008),(-.180,2.2230,z+.0640)],step=.02,deg=12),.030,.0035,(1,0,0)),box(.034,.0040,.040,.001,2).mv(-.187,YL+.0165,z)]);A(f'rooflamp_bolts{i}','zinc',[bolts([[-.180,2.2230,z+.0660]],(0,0,1),.0075),bolts([[-.180,2.2230,z-.0660]],(0,0,-1),.0075),bolts([[-.180,YL+.0205,z]],(0,1,0),.0080)])
    w=path([(-.200,2.215,z+.01),(-.222,2.200,z+.012,.012),(-.232,YL+.024,z+.020,.012),(-.228,YL+.0195,z+.060,.02),(-.226,YL+.0195,z+.12)],step=.006,deg=12);A(f'rooflamp_wire{i}','rubber',tube(w,.0030,8))
A('roof_loom','rubber',[tube(np.array([[-.226,YL+.0195,-.40],[-.226,YL+.0195,.63]]),.0045,10)])
# ---------- cases ----------
def case(L=.560,H=.215,B=.540,latch=(0.,0.),seed=1,label=None):
    """a hard case, long side along x, standing on y=0; its latches look to -x"""
    G={};hs=.140;lo=box(L-.010,hs,B-.010,.020,8);up=box(L-.010,H-hs-.004,B-.010,.020,8);lo=lo.mv(0,hs/2,0);up=up.mv(0,(H+hs+.004)/2,0)
    cs=[lo,up];
    for x in(-1,1):   # corner ribs and side ribs
        for z in np.linspace(-B/2+.075,B/2-.075,4):cs+=[box(.012,hs-.050,.024,.0045,4).mv(x*(L/2-.0040),hs/2-.002,z),box(.012,H-hs-.034,.024,.0045,4).mv(x*(L/2-.0040),(H+hs)/2-.004,z)]
    for z in(-1,1):
        for x in np.linspace(-L/2+.075,L/2-.075,4):cs+=[box(.024,hs-.050,.012,.0045,4).mv(x,hs/2-.002,z*(B/2-.0040)),box(.024,H-hs-.034,.012,.0045,4).mv(x,(H+hs)/2-.004,z*(B/2-.0040))]
    for x in np.linspace(-L/2+.060,L/2-.060,7):cs.append(box(.034,.012,B-.070,.0050,4).mv(x,H-.0030,0))
    q=rrect(L+.004,B+.004,.024,step=.05,deg=8);cs+=[plate([q,ins(q,.012)],.011,.0030,4).tf(basis((0,1,0),(1,0,0)),(0,hs+.0012,0)),plate([q,ins(q,.012)],.011,.0030,4).tf(basis((0,1,0),(1,0,0)),(0,hs+.0152,0))];G['case']=cs
    G[RUB]=[plate([ins(q,.0035),ins(q,.012)],.005,.0010,2).tf(basis((0,1,0),(1,0,0)),(0,hs+.0045,0))]
    lt=[];pn=[]
    for z,op in zip((-.150,.150),latch):
        c_,s_=math.cos(op),math.sin(op);pv=A3(-L/2-.0050,hs-.028,z);tn=np.array([[c_,-s_,0],[s_,c_,0],[0,0,1.]]);lt+=[pull(np.array([[-L/2-.0065,hs-.030,z],[-L/2-.0095,hs-.012,z],[-L/2-.0100,hs+.010,z],[-L/2-.0085,hs+.026,z],[-L/2-.0045,hs+.034,z]]),rrect(.046,.0052,.0018,deg=20),up=(-1,0,0)).mv(*-pv).tf(tn,pv)];pn+=[tube(np.array([[-L/2-.0050,hs-.028,z-.029],[-L/2-.0050,hs-.028,z+.029]]),.0030,12)];lt+=[box(.012,.016,.0060,.0020,3).mv(-L/2-.0010,hs-.028,z+s*.0265) for s in(1,-1)]
    G['black satin']=lt;G['steel']=pn
    rs=np.random.RandomState(seed);sc=[]        # scratches: hair fine, lighter, mostly along the ribs and the rims
    for _ in range(46):
        l=rs.uniform(.008,.070);k=rs.randint(3);a=rs.normal(0,.17)
        if k==0:x=np.linspace(-L/2+.060,L/2-.060,7)[rs.randint(7)]+rs.uniform(-.011,.011);a*=.12;p=A3(x,H+.00302,rs.uniform(-.17,.17));R=np.array([[math.sin(a),0,math.cos(a)],[0,1,0],[math.cos(a),0,-math.sin(a)]])@np.diag([1,1,-1.])
        elif k==1:s1=rs.choice((-1,1));p=A3(rs.uniform(-.2,.2),rs.uniform(.045,.115),s1*(B/2-.00498));R=np.array([[math.cos(a),0,math.sin(a)*0],[math.sin(a),0,math.cos(a)],[0,s1,0]]);R[:,2]=np.cross(R[:,0],R[:,1])
        else:p=A3(-L/2+.00498,rs.uniform(.045,.10),rs.uniform(-.11,.11));R=np.stack([un(A3(0,math.sin(a),math.cos(a))),A3(-1,0,0),A3(0,0,0)],1);R[:,2]=np.cross(R[:,0],R[:,1])
        w=rs.uniform(.0002,.0006);t=np.linspace(-1,1,7);sc.append(pull(np.c_[t*l/2,0*t,rs.normal(0,.02)*l*(1-t*t)],np.array([(w/2,-.00004),(0,.00008),(-w/2,-.00004)]),up=(0,1,0),qclose=False,scale=np.c_[np.sqrt(1-t*t)*.94+.06,np.ones(7)]).tf(R,p))      # thin at both ends, a trace bent
    G['scuff']=sc
    if label:       # a sticker, put on by hand and not quite straight
        p,n,w_,a=label;Rl=basis(n,np.cross((0,1,0),n));Rl=Rl@np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]]);G['plate white']=[plate(rrect(w_,w_*.42,.0045,deg=9),.0003,.0001,1).tf(Rl,np.asarray(p)+np.asarray(n)*.0004)];G['plate ink']=[letters('NOIZY',w_*.155,.0002,.00005,space=1.15,width=1.0).tf(Rl,np.asarray(p)+np.asarray(n)*.00055-Rl[:,1]*w_*.02)]
    ha=curve(np.array([(-L/2-.006,hs-.050,-.062),(-L/2-.016,hs-.056,-.055),(-L/2-.018,hs-.070,-.040),(-L/2-.0185,hs-.073,0),(-L/2-.018,hs-.070,.040),(-L/2-.016,hs-.056,.055),(-L/2-.006,hs-.050,.062)]),50);G['rubber']=[pull(ha,osec(.016,.012,24,2.6),up=(-1,0,0))];G['case']+=[box(.010,.022,.020,.003,3).mv(-L/2-.0010,hs-.050,s*.0640) for s in(1,-1)]
    return G
fl=YL+.0100
CASE=[(1,.022,-1.640,case(seed=5,label=(A3(.004,.074,.540/2-.0050),A3(0,0,1),.104,.05))),(-1,-.035,-1.628,case(latch=(0.,.95),seed=8,label=(A3(-.560/2+.0050,.080,.012),A3(-1,0,0),.092,-.07)))]      # the two are not twins: turned a little, one latch hanging open, their own scratches and stickers
rot=lambda a:np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
for i,(s,a,cx_,CS) in enumerate(CASE):
    for m,g in CS.items():A(f'case{i}_{m.replace(" ","_")}',m,cat(g).tf(rot(a),(cx_,fl+.0060,.320*s)))
def band(pts,w=.025,T=.0018,up=None,close=False,step=.012,deg=9):
    """a woven strap along points (x,y,z[,radius])"""
    P=path(pts,step=step,deg=deg,close=close);return pull(P,rrect(w,T,.0008,deg=45),up=up,close=close)
def buckle(p,R):
    """a cam buckle lying on its strap: y along the strap, z outwards, z=0 the strap's top"""
    return dict(zinc=[plate([rrect(.036,.040,.004),rrect(.0285,.010,.002,(0,.010)),rrect(.0285,.010,.002,(0,-.010))],.0030,.0010,2).mv(0,0,.0031).tf(R,p),pull(np.array([[0,-.012,.0052],[0,.002,.0100],[0,.014,.0082]]),rrect(.026,.0030,.001,deg=30),up=(0,0,1)).tf(R,p),tube(np.array([[-.0165,-.008,.0052],[.0165,-.008,.0052]]),.0024,12).tf(R,p)])
# two long straps over both cases, drawn tight: flat on the ribs, sharp round the lids' edges and over the rims, a little slack in the gap between, and down to the rack's side bars, where a hook holds them
Hc,Bc=.215,.265;Y0=fl+.0060
def wz(i,x,zl):
    """where a point zl across case i lies across the truck, at x along it"""
    s,a,cx_,_=CASE[i];return .320*s-math.tan(a)*(x-cx_)+zl/math.cos(a)
from lamps import *
for j,x in enumerate((-1.787,-1.4925)):
    half=[(.050,Hc+.0040,.03),(.228,Hc+.0040,.02),(.2440,Hc+.0014,.02),(Bc+.0012,Hc+.0010,.0165),(Bc+.0014,.1600,.004),(.2737,.1555,.002),(.2737,.1290,.002)];L=[]
    for i,s in((0,1),(1,-1)):
        o=[(x,Y0+y,wz(i,x,zl*s),r_) for zl,y,r_ in half];inn=[(x,Y0+y,wz(i,x,zl*-s),r_) for zl,y,r_ in half[:4]]
        inn[-1]=(x,Y0+Hc+.0012,wz(i,x,-(Bc-.006)*s),.012);e=np.array(o[-1][:3]);C_=A3(x,YL,s*ZF);v=(e-C_)[1:]*[1,s];rb_=.0194;ph=math.atan2(v[0],v[1])-math.acos(rb_/np.linalg.norm(v));tp_=C_+A3(0,rb_*math.sin(ph),s*rb_*math.cos(ph));d=un(e-tp_);he=tp_+d*.052
        hk=np.array([he+d*.004,he-d*.02]+[tp_]+[C_+A3(0,rb_*math.sin(t),s*rb_*math.cos(t)) for t in np.linspace(ph,ph-math.radians(205),16)[1:]]);tt=un(np.gradient(hk,axis=0));uu=np.cross(tt,A3(1,0,0));A(f'casehook{i}{j}','zinc',[pull(hk,rrect(.022,.0032,.0011,deg=20),up=uu),tube(np.array([[x-.0165,*he[1:]],[x+.0165,*he[1:]]]),.0030,14)])
        dbl=he+d*np.linspace(0,.045,8)[:,None];ud=np.cross(d,A3(1,0,0));ud=ud*np.sign(ud[1]*1.);A(f'casestrap_sewn{i}{j}','strap',pull(dbl+ud*.0021,rrect(.0255,.0019,.0008,deg=45),up=np.tile(ud,(8,1))))
        side=[tuple(he)+(0,)]+o[::-1]+inn;L.append(side)
    zg=(L[0][-1][2]+L[1][-1][2])/2;pp=L[0]+[(x,Y0+Hc-.0030,zg,.06)]+L[1][::-1];P=path(pp,step=.010,deg=7);t=un(np.gradient(P,axis=0));upv=np.cross(t,A3(1,0,0));upv=upv*np.sign(upv[len(P)//2,1]);P[:,0]+=.0025*np.sin(P[:,2]*9+j)*np.exp(-((np.abs(P[:,2])-.32)/.2)**2);A(f'casestrap{j}','strap',pull(P,rrect(.026,.0018,.0008,deg=45),up=upv))
    ib=j;s=(1,-1)[ib];zb_=.320*s+.085*s;pb=A3(x,Y0+Hc+.0040+.0009,zb_);R=np.stack([A3(1,0,0),A3(0,0,s*1.),A3(0,1,0)],1);R=np.stack([np.cross(R[:,1],R[:,2]),R[:,1],R[:,2]],1)
    for m,g in buckle(pb,R).items():A(f'casebuckle{j}',m,g)
    q=curve(np.array([(0,-.016,.0010),(0,-.010,.0012),(0,-.003,.0042),(0,.003,.0042),(0,.010,.0012),(0,.030,.0011),(0,.070,.0012),(0,.095,.0030),(0,.118,.0075)]),44)@R.T+pb if False else (curve(np.array([(-.016,.0010),(-.010,.0012),(-.003,.0044),(.003,.0044),(.010,.0012),(.030,.0011),(.066,.0012),(.090,.0030),(.112,.0085)]),44)@np.stack([-R[:,1],R[:,2]],0)+pb);tt=un(np.gradient(q,axis=0));uu=np.cross(tt,R[:,0]);uu=uu*np.sign(uu[:,1:2]);A(f'casestrap_tail{j}','strap',pull(q,rrect(.0255,.0017,.0008,deg=45),up=uu))
# ---------- traction boards ----------
def board(L=.880,H=.136):
    q=rounded([(-L/2,-H/2+.030,.012),(-L/2+.040,-H/2,.012),(L/2-.040,-H/2,.012),(L/2,-H/2+.030,.012),(L/2,H/2-.030,.012),(L/2-.040,H/2,.012),(-L/2+.040,H/2,.012),(-L/2,H/2-.030,.012)],step=.05);xs=np.arange(-9,10)*.0440;hs=[slot(.030,.0105,(x+.022,y)) for x in xs[1:-2] for y in(-.0175,.0175)]+[slot(.066,.026,(s*(L/2-.0530),0)) for s in(1,-1)];b=[plate([q]+hs,.0085,.0022,3)];st=[]
    for x in[v for v in xs[2:-2] if abs(abs(v)-.280)>.030]:      # no studs where the straps lie
        for y in(-.035,0,.035):st.append(turned([(.0085,-.001),(.0060,.0085,.0012),(.0030,.0105,.0010),(0,.0105)],14).mv(x,y,0))
    b.append(plate([ins(q,.004),ins(q,.0095)],.012,.0018,3).mv(0,0,.0035));return cat(b),cat(st)
b,st=board();cy=2.2100
for s in(1,-1):
    R=basis((0,0,s),(s,0,0));R=np.stack([A3(s,0,0),A3(0,1,0),A3(0,0,s)],1)
    for k,dz in enumerate((.0,.0135)):A(f'board{s}{k}','orange',[b.tf(R,(-1.040+.004*k,cy+.001*k,s*(.7035+dz)))]+([st.tf(R,(-1.040+.004,cy+.001,s*(.7035+dz)))] if k else []))
    for j,x in enumerate((-.760,-1.320)):
        zo=s*.7210;zi=s*.6610;pp=[(x,YU+.0165,zi,.012),(x,cy+.0720,zo+.0*s,.012),(x,cy-.0720,zo,.012),(x,YL-.0185,zi-.0*s,.012)];P=path(pp,step=.008,deg=10,close=True);t=un(np.roll(P,-1,0)-np.roll(P,1,0));u_=np.cross(t,A3(1,0,0));u_=u_*np.sign((u_*(P-P.mean(0))).sum());A(f'boardstrap{s}{j}','strap',pull(P,rrect(.036,.0022,.0009,deg=45),up=u_,close=True));A(f'boardknob{s}{j}',BS,[turned([(.0250,0),(.0250,.0060,.0020),(.0200,.0160,.004),(.0110,.0190,.003),(0,.0190)],40).tf(R,(x,cy,zo+s*.0008))]+[box(.0100,.0300,.0120,.0040,4).mv(0,0,.0130).tf(R,(x,cy,zo+s*.0008))])
# ---------- bedroll and small bag ----------
def roll_(r,L,mat,name,c,straps,p=.0125,seed=3,cinch=.0085):
    """a mat rolled up: rough cloth, spiral ends, drawn in where the straps are"""
    n,m=96,120;a=np.arange(n)/n*2*np.pi;z=np.linspace(-L/2,L/2,m);zz,aa=np.meshgrid(z,a,indexing='ij');pt=np.stack([np.cos(aa)*r,np.sin(aa)*r,zz],-1).reshape(-1,3);nz=noise(pt*[1,1,.55],.060,seed,3).reshape(m,n);fine=noise(pt*[1,1,.25],.018,seed+7,2).reshape(m,n);g=sum(np.exp(-((zz-q)/.020)**2) for q in straps);near=sum(np.exp(-((zz-q)/.070)**2) for q in straps);R=r+.0028*nz-cinch*g+near*.0042*fine*(1-g)+.0008*fine
    st=((aa-.9)/(2*np.pi))%1;R=R+.0055*(st-.5)*1.0-np.where(st>.985,(st-.985)/.015*.0055,0);sag=.006*np.maximum(0,-np.sin(aa))**2;R=R-sag;er=.012;ed=np.minimum(L/2-np.abs(zz),er)/er;R=R-er*.55*(1-np.sqrt(np.maximum(1-(1-ed)**2,0)));V=np.stack([np.cos(aa)*R,np.sin(aa)*R,zz],-1);g_=grid(V,closev=True);f=g_.F;fn=np.cross(g_.V[f[:,1]]-g_.V[f[:,0]],g_.V[f[:,2]]-g_.V[f[:,0]]);g_=g_ if (fn*g_.V[f[:,0]]*[1,1,0]).sum()>0 else g_.flip();M=[g_]
    for e,s in((0,-1),(m-1,1)):
        Re=R[e];rr=np.linspace(0,1,30);ra,ta=np.meshgrid(rr,a,indexing='ij');q=ra*Re[None];ph=(q/p-ta/(2*np.pi)*1.0)%1;d=-.0042*(1-np.clip(np.abs(ph-.5)*2,0,1)**4*1.0)*0-.0045*np.exp(-((ph-.5)/.13)**2)*np.clip((1-ra)*9,0,1)-.004*(1-ra)**2;W=np.stack([np.cos(ta)*q,np.sin(ta)*q,s*L/2+s*d],-1);h_=grid(W,closev=True);f=h_.F;e_=h_.V[f];k=np.linalg.norm(np.cross(e_[:,1]-e_[:,0],e_[:,2]-e_[:,0]),axis=1)>1e-12;h_.F=f[k];f=h_.F;fn=np.cross(h_.V[f[:,1]]-h_.V[f[:,0]],h_.V[f[:,2]]-h_.V[f[:,0]]);h_=h_ if fn[:,2].sum()*s>0 else h_.flip();M.append(h_)
    A(name,mat,cat(M).mv(*c));return R
def rollstrap(r,c,z,name,w=.030):
    a=np.linspace(-np.pi*.5+.55,np.pi*1.5-.55,70);q=[(c[0]+math.cos(t)*r,c[1]+math.sin(t)*r) for t in a];xm=c[0];P=np.array([(xm+.0185,YL-.0125,z)]+[(x,y,z) for x,y in q]+[(xm-.0185,YL-.0125,z)]);P=np.r_[P,[[xm-.0185,YL-.0125,z]]][:-1];d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];u=np.linspace(0,d[-1],110);P=np.stack([np.interp(u,d,P[:,k]) for k in range(3)],1);t=un(np.gradient(P,axis=0));up=np.cross(A3(0,0,1),t);up=up*np.sign((up*(P-np.array([c[0],c[1],z]))).sum());A(name,'strap',pull(P,rrect(w,.0022,.0009,deg=45),up=up));A(name+'_under','strap',box(.0390,.0022,w,.0009,1).mv(xm,YL-.0129,z))
    b=.75;pb=A3(c[0]+math.cos(b)*(r+.001),c[1]+math.sin(b)*(r+.001),z);nb=A3(math.cos(b),math.sin(b),0);R=np.stack([A3(0,0,1),np.cross(nb,A3(0,0,1)),nb],1);A(name+'_buckle','black satin',[box(w+.012,.046,.0095,.0035,4).mv(0,.004,.0050).tf(R,pb),box(w+.004,.016,.0085,.003,4).mv(0,-.028,.0048).tf(R,pb),box(.006,.018,.0040,.0015,3).mv(w/2+.004,-.018,.0055).tf(R,pb),box(.006,.018,.0040,.0015,3).mv(-w/2-.004,-.018,.0055).tf(R,pb)]);return pb,R
bc=(-1.0212,YL+.0100+.1080,0);roll_(.1080,.9160,'olive cloth','bedroll',bc,(-.300,.300));B1=[rollstrap(.1010,bc,z,f'rollstrap{i}') for i,z in enumerate((-.300,.300))]
sc=(-.5028,YL+.0100+.0665,0);roll_(.0665,.5480,'grey cloth','bag',sc,(-.170,.170),p=.0105,seed=11,cinch=.0065);B2=[rollstrap(.0612,sc,z,f'bagstrap{i}',.022) for i,z in enumerate((-.170,.170))]
# loose ends of the straps: they hang and may swing (each its own part)
TAILS=[]
for i,((p,R),L,w) in enumerate(zip(B1+B2,(.15,.12,.085,.095),(.030,.030,.022,.022))):
    q=p+R@A3(0,-.030,.0100);out=A3(1,0,0);P=curve(np.array([q,q+R@A3(0,-.018,.004),q+A3(.012,-.040,.002),q+A3(.010+.05*L,-.040-L*.5,.004),q+A3(.006,-.040-L,.002)]),26);P[:,1]=np.maximum(P[:,1],YL+.0135);t=un(np.gradient(P,axis=0));up=np.cross(A3(0,0,1),t);up=un(up);K.add(f'ropes_{i}',f'tail{i}','strap',pull(P,rrect(w,.0020,.0008,deg=45),up=up));TAILS.append([float(v) for v in q])
json.dump(TAILS,open(OUT+'/tails.json','w'))
# ---------- aerial ----------
ax,az=-2.1000,-.6200;ab=2.1500;A('aerial_bracket',BS,[box(.070,.0040,.040,.0012,2).mv(-2.098,ab-.004,az),box(.030,.030,.036,.003,3).mv(-2.066,YL-.0,az)]);A('aerial_ubolt','zinc',bolts([[-2.071,ab-.002,az+.011],[-2.071,ab-.002,az-.011]],(0,1,0),.0055,'nut'));A('aerial_base','black satin',turned([(.0190,-.012),(.0190,.0,.002),(.0150,.016,.003),(.0110,.022,.002),(.0110,.0300)],40).tf(basis((0,1,0)),(ax,ab,az)))
t=np.linspace(0,1,420);nw=11;co=np.stack([ax+.0098*np.cos(t*2*np.pi*nw),ab+.028+.075*t,az+.0098*np.sin(t*2*np.pi*nw)],1);A('aerial_spring','steel',[tube(co,.0027,10),turned([(.0125,0),(.0125,.010,.002),(.0070,.020,.003),(.0050,.0350,.002),(.0032,.0370)],32).tf(basis((0,1,0)),(ax,ab+.100,az))])
yw=np.linspace(ab+.130,3.078,60);bow=.020*((yw-ab)/.93)**1.4;A('aerial_whip','black satin',tube(np.stack([ax-bow,yw,np.full(60,az)],1),1.,14,scale=np.linspace(.0030,.0014,60)));A('aerial_tip','hook red',turned([(0,-.0125),(.0060,-.0118,.002),(.0118,-.004,.006),(.0118,.004,.006),(.0055,.0118,.003),(0,.0125)],28).tf(basis((0,1,0)),(ax-bow[-1],3.0850,az)))
if __name__=='__main__':K.save()
