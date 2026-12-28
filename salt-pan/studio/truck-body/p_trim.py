"""ON THE OUTSIDE: wheel flares, sliders, mirrors, snorkel, wipers and their louvred panel, washer jets, ditch lights, mud flaps, door handles."""
from lines import *
from lamps import *
K=Kit('trim')
A=lambda n,m,g,both=False,part='body':K.add(part,n,m,g,both)
BT='black trim'
# ---------- flares ----------
def arcs(c,k=150,leg=14,ylo=.629):
    """outer and inner line of a flare, point for point"""
    th=np.linspace(0,np.pi,4000);E=lambda a,h,n,t:np.stack([c+a*np.sign(np.cos(t))*np.abs(np.cos(t))**(2/n),.72+h*np.abs(np.sin(t))**(2/n)],1);M=E(.565,.44,2.82,th);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(M,axis=0),axis=1))];t=np.interp(np.linspace(0,l[-1],k),l,th);o,i=E(.637,.512,2.85,t),E(.488,.363,2.8,t);y=np.linspace(ylo,.72,leg,endpoint=False)
    L=lambda q,a:np.concatenate([np.c_[np.full(leg,c+a),y],q,np.c_[np.full(leg,c-a),y[::-1]]]);return L(o,.637),L(i,.488)
W0=.149
PO=rounded([(-.0006,-.0020,0),(-.0006,.0044,.0020),(.0130,.0056,.0040),(.0150,.0100,.0030),(.0560,.0850,.0100),(.0750,.0890,.0),(.1130,.0985,.0200),(.1395,.0800,.0230),(.1480,.0250,.03),(.1490,-.0300,0),(.1492,-.0550,0)],close=False,step=.004,deg=7)
def flare(c,name,joints=()):
    """a moulded flare, in one piece or in more: every end is rounded over 1.8 mm and closed"""
    O,I=arcs(c);zb=shoot(low,np.c_[O,np.zeros(len(O))],A3(0,0,1),0,1.4)[:,2];ys=O[:,1];sk=S_loop(np.c_[O[:,0],np.minimum(np.maximum(ys,.6),2)],sills)[:,2];zb=np.where((ys<.842)&(O[:,0]>-1.0)&(O[:,0]<1.4),sk,zb);zb=np.convolve(np.pad(zb,4,'edge'),np.ones(9)/9,'valid');U=np.arange(len(O))*1.;up_=lambda P:un(np.stack([-np.gradient(P[:,1]),np.gradient(P[:,0])],1));NP=up_(PO)
    def sec(u,d=0.):
        """the section at place u of the arc, d thinner all round"""
        o,i=[np.array([np.interp(u,U,q[:,k]) for k in(0,1)]) for q in(O,I)];z=np.interp(u,U,zb);k=.95+.05*float(ss(.63,.93,o[1]));p=PO-NP*d;w,h=p[:,0],p[:,1];return np.c_[o[None]*(1-w/W0)[:,None]+i[None]*(w/W0)[:,None],z+h*(1+(k-1)*ss(.004,.02,h))+np.clip(.9515-z,0,.06)*ss(.005,.085,h)]
    L=np.linalg.norm(np.diff((O+I)/2,axis=0),axis=1).mean();r=.0018;hg=.00225;cuts=[0.]+[x for q in joints for x in(q-hg/L,q+hg/L)]+[len(O)-1.];pieces=[];caps=[];lows=[];cords=[]
    for j in range(0,len(cuts),2):
        a,b=cuts[j],cuts[j+1];us=np.r_[a+r/L,[u for u in U if a+2*r/L<u<b-2*r/L],b-r/L];rows=[sec(u) for u in us];ta,tb=[un((sec(u+.2)-sec(u-.2)).mean(0)) for u in(us[0],us[-1])];ang=np.linspace(0,np.pi/2,6)[1:]
        ra=[sec(us[0],r*(1-math.cos(t)))-ta*r*math.sin(t) for t in ang];rb=[sec(us[-1],r*(1-math.cos(t)))+tb*r*math.sin(t) for t in ang];g=grid(np.array(ra[::-1]+rows+rb));m=g.V.reshape(-1,len(PO),3);f=g.F;fn=np.cross(g.V[f[:,1]]-g.V[f[:,0]],g.V[f[:,2]]-g.V[f[:,0]]);g=g if fn[:,2].sum()>0 else g.flip()
        for e,(q,t) in enumerate(((ra[-1],-ta),(rb[-1],tb))):
            n=np.broadcast_to(t,g.N[:len(PO)].shape);k=slice(0,len(PO)) if e==0 else slice(-len(PO),None);g.N[k]=n;R=basis(t,(0,0,1));u=(q-q[0])@R;f=fill([ccw(u[:,:2])]);f=f if area(u[:,:2])>0 else (len(u)-1-f);end=(e==0 and a==0) or (e==1 and b==len(O)-1);(lows if end else caps).append(Mesh(q,f,np.array(n)))
        pieces.append(g);P=np.c_[O,zb+.0012];P[:,:2]+=un(O-I)*.0012;w=np.r_[a,[u for u in U if a<u<b],b];cords.append(tube(np.stack([np.interp(w,U,P[:,k]) for k in range(3)],1),.0024,8,edge=.0008))
    for j,g in enumerate(pieces):A(f'flare_{name}{j}','flare',g,True)
    A(f'flare_ends_{name}','flare',lows,True);A(f'flare_cord_{name}',RUB,cords,True)
    if caps:       # the joint: dark walls, and a rubber strip at its bottom
        A(f'flare_joint_{name}','gap dark',caps+[g for q in joints for v in [np.array([sec(q+e*.0035/L) for e in(-1,1)])] for pr in [np.stack([_low(sec(q+e*.0035/L)) for e in(-1,1)])] for g in [_face(grid(pr))]],True)
    ii=np.linspace(8,len(O)-9,9).astype(int);p=np.array([np.r_[I[i],zb[i]-.010] for i in ii]);n=np.array([np.r_[un(np.r_[-(O[i]-I[i]),0])] for i in ii]);A(f'flare_screws_{name}','zinc',bolts(p,n,.0055,'button',False),True)
def _low(v):
    """a section sunk: half its height near the rim, 9 mm further in"""
    h=PO[:,1];n=un(np.stack([-np.gradient(h),np.gradient(PO[:,0])],1));d=np.where(PO[:,0]<.0145,np.maximum(h,0)*.5,.009);e1=un(v[-1]*[1,1,0]-v[0]*[1,1,0]);return v-(e1*n[:,:1]+A3(0,0,1)*n[:,1:])*d[:,None]
def _face(g):
    f=g.F;return g if np.cross(g.V[f[:,1]]-g.V[f[:,0]],g.V[f[:,2]]-g.V[f[:,0]])[:,2].sum()>0 else g.flip()
O=arcs(ARCH['rear'])[0];_xc=np.array([p[:2] for p in XC]);_d=O[:,0]-np.interp(O[:,1],_xc[::-1,1],_xc[::-1,0]);_i=[i for i in range(len(O)-1) if _d[i]*_d[i+1]<=0 and O[i,1]>1.15 and O[i,0]>-1.3][0];cut=_i+_d[_i]/(_d[_i]-_d[_i+1]);print('rear flare joint on the door gap at',np.round(O[_i]+(O[_i+1]-O[_i])*(cut-_i),4))
flare(ARCH['front'],'front');flare(ARCH['rear'],'rear',[cut])
# ---------- door handles ----------
for n,(xc,yc) in dict(front=(.055,1.3125),rear=(-.915,1.3235)).items():
    s0=S_(xc,yc);nn=normal(low,s0);R=basis(nn,(1,0,0));b=box(.1230,.0235,.0125,.0055,6);b=b.bend(lambda V:np.stack([V[:,0],V[:,1],V[:,2]-.9*V[:,0]**2+.0018*np.cos(V[:,1]*130)-.0010],1));A(f'handle_{n}','chrome',b.tf(R,s0+nn*.0015),True);A(f'handle_foot_{n}',BT,[box(.016,.017,.022,.003,3).tf(R,s0+R[:,0]*x-nn*.0120) for x in(-.049,.049)],True)
    if n=='front':
        lp=S_(xc-.0930,yc);nl=normal(low,lp);A('lock','chrome',[turned([(.0098,-.002),(.0098,.0014,.0008),(.0070,.0018,.0004),(.0068,.0006),(.0048,.0006)],40).tf(basis(nl,(1,0,0)),lp)],True);A('lock_core','steel',[plate([circle(.0049,28),slot(.0016,.0066,deg=30)[:, :]],.003,.0002,1).mv(0,0,.0007).tf(basis(nl,(1,0,0)),lp)],True)
# ---------- mirrors ----------
EYE=A3(-.10,1.83,-.38)          # the driver's eye: all three mirrors are turned so that he looks straight back down the truck
def aim(p,back):
    """how a mirror at p has to face so that the eye sees what lies in the direction back"""
    return un(un(EYE-np.asarray(p,float))+un(np.asarray(back,float)))
def mirror_shell(e=0.,tilt=0.):
    """looks to +z (forward on the truck); 260 wide, 164 high, 140 deep; its open end is cut slanting (tilt), towards the driver"""
    m=plate(rrect(.236+2*e,.164+2*e,.047+e,deg=5,step=.008),.138+e,.0440,14,rb=.006,step=.007).mv(0,0,e);m=m.bend(lambda V:np.stack([V[:,0],V[:,1],V[:,2]-np.clip(1+V[:,2]/.138,0,1)*(.95*V[:,0]**2+.9*V[:,1]**2)],1));return m.bend(lambda V:np.stack([V[:,0],V[:,1],V[:,2]*(1-tilt*(V[:,0]+.118)/.138)],1))
def lip(m,y0,sg,r=.0010):
    """the clean cut of a shell at the height y0 becomes a rounded lip; the shell lies on the side sg of the cut"""
    m=clip(m,(0,sg,0),sg*y0)
    for k in(.08,.30,.62,1.):q=y0+sg*r*k;m=cat([clip(m,(0,1,0),q),clip(m,(0,-1,0),-q)])
    a=np.arcsin(1-np.clip(sg*(m.V[:,1]-y0)/r,0,1));Y=A3(0,1,0)-m.N*m.N[:,1:2];Y=un(Y+1e-9);return Mesh(m.V-m.N*(r*(1-np.cos(a)))[:,None],m.F,un(m.N*np.cos(a)[:,None]-sg*Y*np.sin(a)[:,None]),m.UV)
def on_shell(tilt,s0=-.0880):
    """bends something flat (x along, y up, z outwards) round the front of a mirror housing: x=0 lies at s0"""
    def at(x,y):
        d=np.clip(.118+x,1e-5,.044);z=-(.044-np.sqrt(.044**2-(.044-d)**2));z=z-np.clip(1+z/.138,0,1)*(.95*x*x+.9*y*y);return np.stack([x,y,z*(1-tilt*(x+.118)/.138)],-1)
    X=np.linspace(-.1175,.05,1500);P=at(X,0*X-.029);S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];S-=np.interp(s0,X,S);h=1e-5
    def f(V):x=np.interp(V[:,0],S,X);y=V[:,1];n=un(np.cross(at(x+h,y)-at(x-h,y),at(x,y+h)-at(x,y-h)));return at(x,y)+n*V[:,2:3]
    return f
MR=basis((1,.0,.10),(0,0,-1));mp=A3(.7930,1.5210,1.0800)
if np.linalg.det(MR)<0:raise SystemExit('mirror frame')
br=np.array([[-1,0,0],[0,1,0],[0,0,-1.]])
for sd,back,tilt in((1,(-1,-.030,.045),math.tan(math.radians(19.))),(-1,(-1,-.030,-.045),math.tan(math.radians(10.5)))):
    nm='right' if sd>0 else 'left';shell_=lambda e=0.:mirror_shell(e,tilt);rim=lambda g:g.bend(lambda V:np.stack([V[:,0],V[:,1],V[:,2]+tilt*(V[:,0]+.118)],1))
    def M_(name,m,g):A(f'mirror_{name}_{nm}',m,g if sd>0 else g.mir())
    mz=lambda g:g.tf(MR,mp,(.907,1,1))
    M_('shell',PAINT,mz(lip(shell_(),-.0372,1)));M_('tray',BT,mz(lip(shell_(.0004),-.0387,-1)));M_('line','gap dark',mz(clip(clip(shell_(-.0009),(0,1,0),-.0420),(0,-1,0),.0340)))
    # the repeater: a rubber bed, a ribbed reflector with four little lamps, and a lens with thickness and round edges over it
    LR=.0860;yR=-.0262;w_=.0150;fR=on_shell(tilt,-.0560);pl=lambda q,T,r_,h,**k:plate(q,T,r_,3,**k).mv(0,yR,h).bend(fR)
    M_('repeater_bed','rubber',mz(pl([rrect(LR+.0034,w_+.0034,.0050,deg=9,step=.003),rrect(LR-.0004,w_-.0004,.0034,deg=9,step=.003)],.0030,.0007,.0016,step=.004)))
    xs_=np.linspace(-.4995,.4995,173)*(LR-.0008);ys_=np.linspace(-.5,.5,5)*(w_-.0008);gx,gy=np.meshgrid(xs_,ys_,indexing='ij');rf_=grid(np.stack([gx,gy+yR,.0003+.0005*np.abs(np.sin(gx*math.pi/.0040))],-1));rf_=rf_ if rf_.N[:,2].mean()>0 else rf_.flip();M_('repeater_back','reflector',mz(rf_.bend(fR)))
    M_('repeater_leds','bulb amber',mz(cat([turned([(.0020,-.0004),(.0020,.0004,.0002),(.0011,.0011,.0004),(0,.0013)],20).mv(x,yR,.0004) for x in(-.030,-.010,.010,.030)]).bend(fR)))
    M_('repeater','lens amber',mz(pl(rrect(LR-.0006,w_-.0006,.0033,deg=9,step=.003),.0014,.0009,.0032,step=.004)))
    M_('bezel',BT,mz(rim(plate([rrect(.220,.148,.040,deg=6),rrect(.186,.134,.031,deg=6)],.010,.0030,4).tf(br,(0,0,-.1400)))))
    M_('well','gap dark',mz(rim(cat([Mesh(np.r_[a_:=np.c_[rrect(.188,.136,.032,deg=6),np.full(len(rrect(.188,.136,.032,deg=6)),-.1380)],a_+[0,0,.046]],np.concatenate([np.stack([i_:=np.arange(len(a_)),(i_+1)%len(a_),(i_+1)%len(a_)+len(a_)],1),np.stack([i_,(i_+1)%len(a_)+len(a_),i_+len(a_)],1)])).flip()]))))
    gc_=mz(rim(Mesh(np.array([[0,0,-.1240]]),np.zeros((0,3),int),np.array([[0,0,1.]])))).V[0];w_=gc_*[1,1,sd];nn=aim(w_,back);print('mirror',nm,'at',w_.round(3),'faces',nn.round(3));Rg=basis(nn*[1,1,sd],(0,0,-1));q_=rrect(.1660,.1290,.0275,deg=6)
    M_('glass','mirror',sheet(q_,lambda x,y:-.35*(x*x+y*y),.02).tf(Rg,gc_));M_('rim',BT,plate([rrect(.1690,.1320,.0290,deg=6),rrect(.1635,.1265,.0262,deg=6)],.0045,.0010,3).tf(Rg,gc_+Rg[:,2]*(-.0018)));M_('back',BT,plate(rrect(.1690,.1320,.0290,deg=6),.004,.001,1).tf(Rg,gc_-Rg[:,2]*.0085))
# its foot on the door and the arm
Cm=Chart(off(green,-.0060),'z',t=(.1,1.2));sail=rounded([(.6650,1.4180,.008),(.8620,1.4180,.008),(.7255,1.5190,.012),(.6880,1.5230,.012)],step=.01,deg=8);A('mirror_sail',BT,skin(Cm,[sail],[(0.0035,0,0),(.0020,.0006,.5),(.0006,.0022,1.1),(0,.0045,1.5708),(0,.0110,1.5708)],cell=.03),True)
a0=S_(.7330,1.4580,green)+A3(0,0,-.004);arm=curve(np.array([a0,a0+A3(0,0,.022),a0+A3(-.006,.0010,.050),A3(.7150,1.4570,.9500),A3(.7150,1.4560,1.0100)]),30);A('mirror_arm',BT,[pull(arm,rounded([(-.030,-.0130,.008),(.030,-.0130,.008),(.028,.0140,.010),(-.028,.0140,.010)],step=.02,deg=10),up=(0,1,0),scale=np.interp(np.linspace(0,1,30),[0,.25,.6,1],[1.18,1.0,.90,.95])),turned([(.0180,-.018),(.0180,.0170,.003),(.0100,.0190,.002),(0,.0190)],32).tf(basis((0,1,0)),(.7290,1.4560,.9620))],True)
# ---------- snorkel on the right side ----------
_o=path([(.8080,1.4780,.9280),(.1850,1.9230,.8330,.100),(.1810,2.0430,.8260)],step=.008,deg=4);_o=_o[_o[:,0]<.66];_n=np.array([(1.1450,1.2640,.8700),(1.1080,1.2830,.9260),(1.0600,1.3150,.9760),(.9950,1.3580,.9960),(.9200,1.4060,.9830),(.8300,1.4640,.9560),(.7400,1.5265,.9260)])      # one sweep: slanting out of the wing, over the corner and up along the pillar
P=curve(np.r_[_n,_o[:-4:6],_o[-1:]],150);u=np.linspace(0,1,150)
def morph(u):
    """from a flat oval at the wing over a rounded box along the pillar to a circle under the head"""
    n=72;a=np.arange(n)/n*2*np.pi;Q=[]
    for v in u:e=2+1.6*ss(.30,.48,v)*ss(1.0,.86,v);w=.0455+.0035*ss(.28,.5,v)-.0055*ss(.8,1,v);h=.0455-.0040*ss(.28,.5,v)+.0025*ss(.8,1,v);Q.append(np.stack([w*np.sign(np.cos(a))*np.abs(np.cos(a))**(2/e),h*np.sign(np.sin(a))*np.abs(np.sin(a))**(2/e)],1))
    return np.array(Q)
t,_,_=frames(P);oz=np.array([np.r_[0,0,1.]]*150);oz[:26]=A3(.45,.75,.35);oz=un(oz-t*(oz*t).sum(1,keepdims=True))
for _ in range(120):oz[1:-1]=un((oz[:-2]+oz[1:-1]+oz[2:])/3);oz=un(oz-t*(oz*t).sum(1,keepdims=True))
FP=off(low,-.0050)          # the top of the foot plate
_g=pull(P,morph(u),fr=(t,np.cross(oz,t),oz),cap=False);Vs=_g.V.reshape(150,-1,3);na=Vs.shape[1]
def on_tube(uu):
    """points of the tube, one for each line along it"""
    x=np.clip(uu,0,1)*149;i=np.minimum(x.astype(int),148);f=(x-i)[:,None];j=np.arange(na);return Vs[i,j]*(1-f)+Vs[i+1,j]*f
def rise(h):
    """where each line along the tube stands h over the plate"""
    lo,hi=np.zeros(na),np.full(na,.32)
    for _ in range(40):m=(lo+hi)/2;v=FP(on_tube(m));lo,hi=np.where(v<h,m,lo),np.where(v<h,hi,m)
    return (lo+hi)/2
rf=.0055;u0=rise(0.);u1=rise(rf);C0_=on_tube(u0);C1=on_tube(u1);mid_=C0_.mean(0);nq=normal(FP,C0_);ot=C0_-mid_;ot=un(ot-nq*(ot*nq).sum(1,keepdims=True));C2=onto(FP,C0_+ot*rf);bz_=[C2*(1-k)**2+C0_*2*k*(1-k)+C1*k*k for k in np.linspace(0,1,8)]       # a real fillet where tube and plate meet
rows=[on_tube(u1+(1-u1)*k) for k in np.r_[np.linspace(0,1,190)[1:]]];_s=grid(np.array(bz_+rows),closev=True);f=_s.F;fn=np.cross(_s.V[f[:,1]]-_s.V[f[:,0]],_s.V[f[:,2]]-_s.V[f[:,0]]);ax=P[np.minimum((np.repeat(np.linspace(0,1,197),na)*149).astype(int),149)];_s=_s if (fn*(_s.V[f[:,0]]-ax[f[:,0]])).sum()>0 else _s.flip();A('snorkel_pipe','snorkel',_s)
for k in(0,na//2):       # the fine line the mould leaves along both sides
    q=np.array([on_tube(np.full(na,x))[k] for x in np.linspace(float(u1[k])+.004,.985,160)]);w=np.array([on_tube(np.full(na,x))[k]-P[int(x*149)] for x in np.linspace(float(u1[k])+.004,.985,160)]);A(f'snorkel_seam{k}','snorkel',pull(q,np.array([(.0009,-.0002),(.00035,.00035),(-.00035,.00035),(-.0009,-.0002)]),up=un(w),qclose=False))
print('snorkel leaves the wing at',mid_.round(4),'over',np.ptp(C0_[:,0]).round(3),np.ptp(C0_[:,1]).round(3))
fx,fy=float(C0_[:,0].min()+C0_[:,0].max())/2,float(C0_[:,1].min()+C0_[:,1].max())/2;fw,fh_=np.ptp(C0_[:,0])+.066,np.ptp(C0_[:,1])+.050
fq=rrect(fw,fh_,.034,(fx,fy),step=.012,deg=7);A('snorkel_foot','snorkel',skin(Chart(FP,'z',t=(0,1.4)),[fq],[(.0045,0,0),(.0026,.0007,.5),(.0009,.0024,1.1),(0,.0046,1.5708),(0,.0060,1.5708)],cell=.02));A('snorkel_gasket',RUB,skin(Chart(off(low,-.0012),'z',t=(0,1.4)),[rrect(fw+.003,fh_+.003,.0355,(fx,fy),step=.012,deg=7)],[(.0010,0,0),(0,.0010,1.5708),(0,.0030,1.5708)],cell=.02))
A('snorkel_screws','zinc',[bolts([p],normal(FP,p),.0060,'button') for p in [S_(fx+dx*(fw/2-.0195),fy+dy*(fh_/2-.0195),FP)+normal(FP,S_(fx+dx*(fw/2-.0195),fy+dy*(fh_/2-.0195),FP))*.0003 for dx in(-1,1) for dy in(-1,1)]])
for j,i in enumerate((52,104)):
    fr=(t[i-3:i+4],np.cross(oz,t)[i-3:i+4],oz[i-3:i+4]);c=P[i];o_=morph(u[i:i+1])[0];b=np.cross(t[i],oz[i]);R=np.stack([np.cross(oz[i],t[i]),oz[i],t[i]],1);ring=pull(np.array([c+R[:,2]*v for v in(-.0085,-.0080,.0080,.0085)]),ins(ccw(o_),-.0022),fr=(np.repeat(t[i][None],4,0),np.repeat(R[:,0][None],4,0),np.repeat(R[:,1][None],4,0)),scale=np.array([.994,1,1,.994]))
    A(f'snorkel_clamp{j}','steel',[ring]);g=S_(float(xF(c[1]-.030))+.016,c[1]-.030,green);A(f'snorkel_bracket{j}','black steel',[tube(np.array([c-R[:,1]*.030-R[:,0]*.0,g-A3(0,0,.004)]),.0060,16),turned([(.0165,-.002),(.0165,.0035,.0012),(0,.0045)],28).tf(basis(normal(green,g)),g)]);A(f'snorkel_clampbolt{j}','zinc',[put(bolt(.006,'cap',False),c+R[:,0]*(-.0535)+R[:,1]*.004,R[:,2]),box(.010,.016,.014,.002,2).tf(R,c+R[:,0]*(-.0535)+R[:,1]*0)])
# the head: a rounded box with a mouth full of bars, lid and rain edge
hc=A3(.2200,2.0930,.8230);hb=box(.200,.1180,.1200,.022,8).bend(lambda V:np.stack([V[:,0],V[:,1]-.10*np.maximum(V[:,0],0)*0,V[:,2]*(1-.12*np.clip(-V[:,0]/.1,0,1))],1));hb=clip(hb,(-1,0,0),-.0900);A('snorkel_head','snorkel',hb.tf(None,hc))
fr=basis((1,0,0),(0,0,-1));A('snorkel_mouth','snorkel',[plate([rrect(.1190,.1170,.021,deg=8),rrect(.0960,.0880,.010,deg=9)],.016,.0040,5).tf(fr,hc+A3(.1040,0,0)),plate(rrect(.104,.098,.01),.002,.0004,1).tf(fr,hc+A3(.0700,0,0))]);A('snorkel_bars','black gloss',[pull(np.array([[.0,-.045,0],[.0,.045,0]]),rrect(.0026,.0120,.0010,deg=30)).tf(fr,hc+A3(.0960,0,z)) for z in np.linspace(-.042,.042,11)]+[pull(np.array([[-.049,0,0],[.049,0,0]]),rrect(.0100,.0026,.0010,deg=30)).tf(fr,hc+A3(.0965,y,0)) for y in np.linspace(-.036,.036,7)])
A('snorkel_neck','snorkel',turned([(.0445,-.012),(.0500,-.010,.002),(.0500,.012,.003),(.0440,.014)],72).tf(basis((0,1,0)),(.1810,2.0270,.8265)));A('snorkel_neckband','steel',[turned([(.0502,-.006),(.0512,-.006,.0004),(.0512,.006,.0004),(.0502,.006)],72).tf(basis((0,1,0)),(.1810,2.0270,.8265)),box(.016,.010,.012,.0015,2).tf(basis((0,1,0)),(.1810-.0545,2.0270,.8265))])
# ---------- panel under the windscreen, wipers, washer jets ----------
zc=np.linspace(-.815,.815,101);xg=Xg_=np.array([Xg(z,1.3900)[0] for z in zc]);xf=1.0295-.004*(1-(zc/.838)**2)
top_y=lambda z:1.3860-.0072*(z/.87)**2
def strip(x0,x1,y0,y1,yb,name,m):
    """a rounded bar across the truck between two lines"""
    V=[];r=.0025
    for a in range(len(zc)):q=rounded([(x1[a],yb,0),(x1[a],top_y(zc[a])+y1,r),(x0[a],top_y(zc[a])+y0,r),(x0[a],yb,0)],close=False,step=1,deg=18);V.append(np.c_[q,np.full(len(q),zc[a])])
    k=min(map(len,V));g=grid(np.array([v[:k] for v in V]));f=g.F;fn=np.cross(g.V[f[:,1]]-g.V[f[:,0]],g.V[f[:,2]]-g.V[f[:,0]]);A(name,m,g if fn[:,1].sum()>0 else g.flip())
strip(xf-.0130,xf,.0010,-.0010,1.360,'cowl_front',BT);strip(xg-.002,xg+.0110,.0060,.0010,1.360,'cowl_back',RUB)
rb=[]
for z in np.arange(-.792,.7925,.0095):
    a=np.interp(z,zc,xg)+.009;b=np.interp(z,zc,xf)-.011
    if b-a>.006:rb.append(box(b-a,.012,.0042,.0012,2).mv((a+b)/2,top_y(z)-.0075,z))
A('cowl_ribs',BT,rb);A('cowl_dark','black gloss',[box(.16,.003,1.62,.001,1).mv(.965,1.3625,0)]);A('cowl_ends',BT,[box(.100,.022,.030,.003,3).mv(.975,1.3790,.8130)],True)
def glassp(z,y,h):p=Xg(z,y);return p+normal(green,p)*h
for n,zp,z0,z1,yb in(('r',.12,.02,.66,1.4600),('l',-.50,-.62,.06,1.4560)):
    pv=A3(1.0060,1.3880,zp);A(f'wiper_pivot_{n}','black satin',[turned([(.0200,-.006),(.0200,.002,.002),(.0135,.006,.003),(.0125,.030,.003),(.0150,.034,.002),(.0150,.0480,0)]+[(a,b,0) for a,b in zip(.0150*np.cos(np.linspace(.12,math.pi/2,12))**.45,.0480+.0072*np.sin(np.linspace(.12,math.pi/2,12)))],48).tf(basis((.30,1,0)),pv)]);zm=(z0+z1)/2;hd=pv+un(A3(.30,1,0))*.043
    mid=glassp(zm,yb+.004,.030);arm=curve(np.array([hd,hd+(mid-hd)*.22+A3(-.002,.004,0),hd+(mid-hd)*.62+A3(0,.006,0),mid]),46);A(f'wiper_arm_{n}','black satin',[pull(arm,rounded([(-.0085,-.0035,.0015),(.0085,-.0035,.0015),(.0060,.0050,.003),(-.0060,.0050,.003)],step=1,deg=15),up=normal(green,mid),scale=np.linspace(1.2,.62,46)),tube(np.array([hd+(mid-hd)*.10,hd+(mid-hd)*.45])-normal(green,mid)*.0040,.0032,10)])
    bl=np.array([glassp(z,yb,.0125) for z in np.linspace(z0,z1,60)]);up=np.array([normal(green,glassp(z,yb,0)) for z in np.linspace(z0,z1,60)]);A(f'wiper_rubber_{n}','rubber',pull(bl,np.array([(-.0034,0),(-.0034,-.0024),(-.0010,-.0036),(-.0005,-.0118),(.0005,-.0118),(.0010,-.0036),(.0034,-.0024),(.0034,0)]),up=up));A(f'wiper_strip_{n}','black satin',pull(bl+up*.0008,rrect(.0084,.0016,.0005,deg=30),up=up))
    def yoke(a,b,h0,h1,w):
        """a bow that presses the blade down at both ends"""
        z=np.linspace(a,b,34);s=np.linspace(-1,1,34);h=h0+(h1-h0)*(1-np.abs(s)**2.2);p=np.array([glassp(q,yb,.0125+k) for q,k in zip(z,h)]);return pull(p,rounded([(-w,-.0022,.0006),(w,-.0022,.0006),(w*.8,.0022,.0014),(-w*.8,.0022,.0014)],step=1,deg=20),up=np.array([normal(green,glassp(q,yb,0)) for q in z]),scale=np.interp(np.abs(s),[0,.25,1],[1.15,1,.62]))
    L_=z1-z0;A(f'wiper_bows_{n}','black satin',[yoke(z0+L_*.17,z1-L_*.17,.0065,.0170,.0060),yoke(z0+L_*.015,z0+L_*.33,.0030,.0080,.0050),yoke(z1-L_*.33,z1-L_*.015,.0030,.0080,.0050),box(.020,.012,.012,.002,3).tf(basis(normal(green,mid),(0,0,1)),glassp(zm,yb+.002,.0300))])
for s in(1,-1):
    p=T_(1.100,.300*s);R=basis(normal(low,p),(1,0,0));j=turned([(.0125,-.001),(.0125,.0025,.0010),(.0095,.0072,.003)]+[(.0088*math.cos(t),.0076+.0020*math.sin(t),0) for t in np.linspace(.25,math.pi/2,9)],64,deg=7).bend(lambda V:np.stack([V[:,0]*1.15,V[:,1],V[:,2]],1));A(f'jet{s}',BT,j.tf(R,p));A(f'jet_ball{s}','chrome',[box(.0036,.0036,.0036,.0017,6).tf(R,p+R@A3(-.0080,.0036*q,.0058)) for q in(1,-1)])
# ---------- ditch lights on the bonnet's edge ----------
dp=A3(1.0300,1.4870,.8530);Rd=basis((1,-.05,.10),(0,0,-1));rr=.0530
D_={'black steel':[turned([(0,-.0420),(.030,-.0420,.004),(.0445,-.0280,.010),(.0510,-.0050,.006),(.0530,.0060,.0015),(.0530,.0300,.0015),(.0500,.0320,.0008),(.0478,.0285,.0008),(.0476,.0240)],96)]+[pull(np.array([[0,0,-.0425],[0,0,-.0425-.0]])+np.array([[0,-.03,0],[0,.03,0]]),rrect(.003,.012,.0010,deg=30)) for _ in range(0)],
 'chrome':[],'lens clear':[disc(.0474,lambda x,y:.0275-1.2*(x*x+y*y),80,8),sheet(circle(.0474,80),lambda x,y:.0243-1.2*(x*x+y*y)-.0005*(1-np.cos(x*2*np.pi/.0072)),.0014,True)],
 'reflector':[lathe([(.0120,-.0180)]+[(math.sqrt(4*.010*(h)+.0120**2),-.0180+h) for h in np.linspace(.0002,.0500,20) if math.sqrt(4*.010*h+.0120**2)<.0470],80).flip()],'led ditch':[turned([(.0100,-.0185),(.0100,-.0165,.001),(0,-.0135)],32)]}
for m,g in D_.items():
    if g:A('ditch_'+m.replace(' ','_'),m,cat(g).tf(Rd,dp),True)
A('ditch_fins','black steel',[box(.0030,.0750-.018*abs(i)/3,.0160,.0010,2).mv(i*.0100,0,-.0420).tf(Rd,dp) for i in range(-3,4)],True)
bz=.8370;yb_=T_(1.02,.850)[1];A('ditch_bracket','black steel',[box(.060,.0034,.040,.0012,3).mv(1.020,yb_+.0035,.8570),box(.060,.022,.0034,.0012,3).mv(1.020,yb_-.0058,.8387)]+[plate([rounded([(-.016,-.0,.003),(.016,0,.003),(.014,.052,.010),(-.014,.052,.010)],step=.02)],.0040,.0010,3).tf(np.eye(3),(1.018,yb_+.0030,.8530+s*.0+.002)) for s in(0,)],True)
A('ditch_bolts','zinc',[bolts([[1.036,yb_+.0055,.862],[1.004,yb_+.0055,.862]],(0,1,0),.0055,'button'),bolts([dp+A3(-.012,-.047,.0065)],(0,0,1),.0070,'hex')],True);A('ditch_wire','rubber',tube(path([tuple(dp+A3(-.052,-.006,0)),tuple(dp+A3(-.070,-.030,0))+(.012,),(dp[0]-.068,yb_+.012,.845,.01),(dp[0]-.060,yb_-.006,.8375)],step=.004,deg=12),.0028,10),True)
# ---------- sliders ----------
SB='black steel';o_=path([(-.7180,.6880,.845),(-.7180,.6780,.9700,.055),(-.6350,.6780,.9925,.050),(.7880,.6780,.9925,.050),(.8680,.6780,.9700,.055),(.8680,.6880,.845)],step=.03,deg=6);A('slider_tube',SB,tube(o_,.0300,48),True)
A('slider_inner',SB,[pull(np.array([[-.760,.6900,.8850],[.930,.6900,.8850]]),rrect(.046,.050,.0075,deg=10),up=(0,1,0))],True)
hl=[rrect(.092,.0200,.0099,(x,-.9590),step=.03) for x in np.linspace(-.56,.74,11)];A('slider_step',SB,plate([rrect(1.510,.0520,.008,(.080,-.9590),step=.05)]+hl,.005,.0014,3).tf(basis((0,1,0),(1,0,0)),(0,.7130,0)),True)
gr=[];
for x in np.linspace(-.60,.79,48):gr.append(box(.0070,.0026,.0045,.0011,2).mv(x,.7138,.9785));gr.append(box(.0070,.0026,.0045,.0011,2).mv(x+.012,.7138,.9400))
A('slider_grip',SB,gr,True)
for i,x in enumerate((-.50,.09,.68)):A(f'slider_leg{i}',SB,[pull(np.array([[x,.6880,.9780],[x,.6980,.6200]]),rrect(.050,.040,.006,deg=12),up=(0,1,0)),plate([rrect(.12,.11,.012),*[circle(.006,16,(a,b)) for a in(-.045,.045) for b in(-.04,.04)]],.008,.0012,3).tf(basis((0,0,1),(1,0,0)),(x,.700,.622))],True);A(f'slider_legbolts{i}','zinc',bolts([[x+a,.700+b,.6222] for a in(-.045,.045) for b in(-.04,.04)],(0,0,1),.010),True)
lq=lambda x,z:np.c_[rrect(.052,.042,.007)[:,0]+x,rrect(.052,.042,.007)[:,1]+.690,np.full(len(rrect(.052,.042,.007)),z)];A('slider_welds',SB,[weld(np.r_[lq(x,.8605),lq(x,.8605)[:1]],.006,.0036) for x in(-.50,.09,.68)],True)
# ---------- mud flaps ----------
rq=rounded([(-.0055,-.0005,0),(.0055,-.0005,0),(.0038,.0040,.0014),(-.0038,.0040,.0014)],step=1,deg=20);rq=np.repeat(rq,np.where(rq[:,1]<-.0004,2,1),0)      # a rib; its foot is sharp, so those two corners are there twice
for n,x0,sg in(('front',.990,-1),('rear',-1.900,-1)):
    f=plate(rounded([(-.130,-.160,.014),(.130,-.160,.014),(.130,.160,.004),(-.130,.160,.004)],step=.02),.0090,.0022,3,step=.02);rib=[pull(np.array([[z,-.135,0],[z,-.004,0]]),rq,up=(0,0,1)) for z in np.linspace(-.095,.095,7)];lt=letters('NOIZY',.040,.0028,.0008,space=1.25,width=1.05).mv(0,.052,-.0002);R=basis((-1,0,0),(0,0,-1) if False else (0,0,1));c=A3(x0-.0045,.480,.830)
    bw=lambda V:np.stack([V[:,0],V[:,1],V[:,2]+.010*np.clip((.10-V[:,1])/.26,0,2)**2*1.0-.0020*np.sin(V[:,0]*24)*np.clip((.12-V[:,1])/.28,0,1)],1)
    det=1
    L=[('flap','rubber',cat([f]+rib+[lt]).bend(bw).tf(R,c)),('flap_strip','steel',plate([rrect(.262,.030,.004)],.003,.0008,2).tf(R,c+A3(-.0030,.1400,0))),('flap_bolts','zinc',bolts([c+A3(-.0032,.1400,z) for z in(-.10,-.033,.033,.10)],(-1,0,0),.0070)),('flap_hanger',SB,box(.004,.060,.262,.0012,2).mv(x0+.0070,.640,.830)+box(.045,.004,.262,.0012,2).mv(x0+.026,.668,.830))]
    for nm,m_,g in L:A(f'{nm}_{n}',m_,g);A(f'{nm}_{n}_left',m_,g.mv(0,0,-1.660))      # moved over, not mirrored: the letters stay readable
if __name__=='__main__':K.save()
