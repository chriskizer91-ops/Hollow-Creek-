"""THE FRAME: everything that is fixed to the body and lies under it. Body frame (x forward, y up, z right, ground at y=0 at rest). Made in groups, each saved by itself:
   steel    rails, cross members, link brackets, spring towers, bump stops, body mounts, steering box
   drive    gearbox, transfer case, engine's underside (a part of its own: 'engine')
   pipes    exhaust, tank, skid plates, heat shields, brake and fuel lines, wiring
   shells   floor pan, wheel arches"""
from kit import *
import plan,links,axles
from skin import cutby
from axles import hull,clevis,bolt_through,tang,line,clips,inhull
XF,XR=plan.XF,plan.XR
mz=lambda ps:[p.mul(np.diag([1,1,-1.])) for p in ps]
def materials():
    [mat(n,'paint',c,rough=r,spec=.42,coat=k,coatRough=.34,bump=dict(type='orange',size=.0017,depth=d)) for n,c,r,k,d in(('frameBlack',(.0170,.0168,.0175),.48,.22,.00005),('frameDull',(.0245,.0238,.0232),.60,.05,.00006),('frameGrey',(.0360,.0340,.0315),.70,0.,.00007))]          # the same black by age: still shining a little, dull, gone grey
    for k in range(HEAT):q=k/(HEAT-1)*5;mat(f'exhaust{k:02d}','metal',tuple(float(np.interp(q,range(6),[c[i] for c in((.262,.248,.226),(.270,.224,.148),(.180,.124,.083),(.108,.080,.083),(.074,.077,.092),(.068,.060,.054))])) for i in range(3)),metal=float(np.interp(q,[0,4,5],[1,1,.75])),rough=float(np.interp(q,[0,5],[.52,.62])),bump=dict(type='cast',size=.0013,depth=.00004))      # what heat does to a pipe: bare, straw, brown, violet, blue, burnt
    mat('exhaustRust','metal',(.105,.052,.027),metal=.2,rough=.86,bump=dict(type='cast',size=.0010,depth=.00014));mat('exhaustStain','metal',(.150,.094,.058),metal=.7,rough=.70,bump=dict(type='cast',size=.0011,depth=.00007));mat('exhaustTail','metal',(.170,.150,.128),metal=1,rough=.62,bump=dict(type='cast',size=.0014,depth=.00005))
    mat('stopCream','plastic',(.62,.50,.27),rough=.55);mat('underSeal','plastic',(.020,.020,.021),rough=.85,bump=dict(type='cast',size=.0035,depth=.00025));mat('linerBlack','plastic',(.022,.022,.023),rough=.72,bump=dict(type='grain',size=.0012,depth=.00006))
    mat('alloyCast','metal',(.300,.295,.285),metal=.85,rough=.62,bump=dict(type='cast',size=.0016,depth=.00010));mat('alloyDull','metal',(.205,.196,.182),metal=.75,rough=.64,bump=dict(type='cast',size=.0016,depth=.00010));mat('alloyGrime','metal',(.128,.115,.098),metal=.55,rough=.60,bump=dict(type='cast',size=.0016,depth=.00010));mat('alloyOil','metal',(.074,.063,.050),metal=.35,rough=.46,bump=dict(type='cast',size=.0016,depth=.00010));mat('ironCast','metal',(.075,.072,.070),metal=.6,rough=.62,bump=dict(type='cast',size=.0020,depth=.00016));mat('exhaustSteel','metal',(.262,.248,.226),rough=.52,bump=dict(type='cast',size=.0014,depth=.00003));mat('exhaustDark','metal',(.088,.074,.064),metal=.7,rough=.66,bump=dict(type='cast',size=.0012,depth=.00006))
    mat('tankBlack','plastic',(.020,.020,.021),rough=.48,bump=dict(type='grain',size=.0014,depth=.00005));mat('skidSteel','metal',(.135,.132,.128),metal=1,rough=.56,bump=dict(type='brushed',size=.0010,depth=.00003));mat('skidScraped','metal',(.255,.25,.243),metal=1,rough=.40,bump=dict(type='brushed',size=.0007,depth=.00004));mat('foil','metal',(.62,.62,.63),rough=.28,bump=dict(type='brushed',size=.0012,depth=.00003))
    mat('loom','plastic',(.015,.015,.016),rough=.6,bump=dict(type='weave',size=.0022,depth=.00015));mat('lineGreen','metal',(.16,.18,.13),rough=.4);mat('beltBlack','rubber',(.016,.016,.017),rough=.65)
# ---------------------------------------------------------------- the rails
_K=np.array([(-2.45,.455),(-1.95,.455),(-1.75,.462),(-1.05,.462),(-.84,.530),(1.00,.530),(1.20,.425),(1.30,.392),(1.40,.388),(1.72,.388),(1.90,.405),(2.36,.420)])
_X=np.linspace(-2.6,2.6,1041);_Z=np.interp(_X,_K[:,0],_K[:,1]);_w=np.exp(-(np.arange(-24,25)*.005/.035)**2);_Z=np.convolve(np.pad(_Z,24,mode='edge'),_w/_w.sum(),'valid')
zc=lambda x:np.interp(x,_X,_Z)                                        # middle of the right rail across
X0,X1=-2.292,2.322                                                   # the rail's ends; the bumpers' arms begin at -2.300 and 2.340
TOP=[(X0,.7447,.004),(-1.88,.757,.10),(-1.70,.812,.10),(-1.10,.812,.10),(-.90,.664,.10),(.93,.664,.12),(1.215,.812,.10),(1.815,.812,.10),(1.99,.742,.10),(X1,.7361,.004)]
BOT=[(X1,.6257,.004),(1.975,.634,.10),(1.82,.716,.10),(1.195,.716,.10),(.925,.540,.12),(-.80,.540,.10),(-1.06,.706,.10),(-1.68,.708,.10),(-1.88,.655,.10),(X0,.6425,.004)]
W2=.036;LAP=.003                                                     # half its width; two pressings, the outer one lies over the inner one by the thickness of the sheet
_L=[fillet(q,False,8,.01)[0] for q in(TOP,BOT[::-1])]
def ytop(x):return float(np.interp(x,_L[0][:,0],_L[0][:,1]))
def ybot(x):return float(np.interp(x,_L[1][:,0],_L[1][:,1]))
HOLES=[(-2.155,.693,.016),(-1.99,.700,.020),(-1.47,.760,.022),(-1.25,.760,.022),(-.62,.602,.026),(-.30,.602,.026),(-.12,.602,.012),(.30,.602,.026),(.44,.602,.012),(.80,.602,.022),(1.13,.716,.018),(1.42,.762,.020),(1.648,.762,.018),(1.86,.742,.014),(2.06,.685,.022),(2.262,.682,.018)]
def rail():
    """the right rail: a closed box of two pressed halves, bent in plan along zc; the outer half laps over the inner one, a step of 3 mm along the whole length, welded there in runs. Its holes are sleeved through"""
    O=[tuple(t) for t in TOP]+[tuple(b) for b in BOT];O=O if area2(np.array([q[:2] for q in O]))>0 else O[::-1];O,M=fillet(O,True,22,.016);k=np.linalg.norm(O-np.roll(O,1,0),axis=1)>1e-5;O,M=O[k],M[k];H=[ring2(a,b,q-.0025,64) for a,b,q in HOLES];o=[];zl=-.004
    for q,z0,z1,cr in((O-M*LAP,-W2,.012,None),(O,zl,W2,.0008)):
        r=plate(q,z1-z0,H,.0085 if cr is None else .0088,'frameBlack',7,'rail',.028,.014,crisp=cr);x=r.V[:,0];sl=(zc(x+.002)-zc(x-.002))/.004;r.V[:,2]+=zc(x)+z0;r.N[:,0]-=sl*r.N[:,2];r.N=nrm(r.N);o.append(r)
    for a,b,r_ in HOLES:
        for sd in(1,-1):q=turn([(r_+.0080,-.0008,0),(r_+.0074,.0010,.0006),(r_+.0030,.0016,.0012),(r_,-.0040,.0040),(r_,-.0125,0)],64,'frameBlack',3,name='rail').mul(aim((0,0,sd)),(a,b,sd*W2));x=q.V[:,0];sl=(zc(x+.002)-zc(x-.002))/.004;q.V[:,2]+=zc(x);q.N[:,0]-=sl*q.N[:,2];q.N=nrm(q.N);o.append(q)          # bent along with the rail
    # runs of weld in the step, laid by hand: no two alike, here and there one that was put down twice
    rg=np.random.default_rng(41)
    for L,sg in((_L[0],1),(_L[1],-1)):
        d=nrm(np.gradient(L,axis=0));n=np.stack([-d[:,1],d[:,0]],1);n*=np.sign(n[:,1:])*sg;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];x=.035+rg.uniform(0,.05)
        while x<s[-1]-.06:
            e=x+rg.choice([.042,.055,.068,.082,.105],p=[.18,.30,.27,.17,.08])*rg.uniform(.85,1.15);e=min(e,s[-1]-.02);t=np.arange(x,e,.003);P=np.stack([np.interp(t,s,L[:,i]) for i in(0,1)],1);N=nrm(np.stack([np.interp(t,s,n[:,i]) for i in(0,1)],1));up=np.c_[N,np.full(len(t),-.95)]
            for _ in range(1+(rg.random()<.12)):o.append(bead(np.c_[P-N*(.0013+_*.0004),zc(P[:,0])+zl-.0017-_*.0014],up,rg.uniform(.0036,.0046),rg.uniform(.0011,.0017),'frameBlack',int(1e4*x)+int(sg*7)+_*31,'rail',rg.uniform(.0030,.0040)))
            x=e+rg.uniform(.075,.150)
    return o
def ends():
    """what closes the right rail in front and at the back and holds the bumpers"""
    rg=np.random.default_rng(83);o=[];F=np.array([[0,0,1.],[0,1,0],[-1,0,0]]);run=lambda P,n,k,w=.0034,h=.0014:o.append(bead(P,n,w,h,'frameBlack',k,'endplate'))
    x=X1;z=float(zc(x));y=(ytop(x)+ybot(x))/2+.006;C=[(-.0600,-.0690,.008),(.0600,-.0690,.008),(.0600,.0790,.008),(-.0600,.0790,.008)]
    for a,t,bv in((x,.0088,.0010),(x+.0092,.0088,.0010)):o.append(plate(C,t,(),bv,'frameBlack',3,'endplate').mul(F,(a,y,z)))
    for k,(a,b) in enumerate((((-.040,-.0625),(.040,-.0625)),((-.030,.0505),(.036,.0505)),((-.0405,-.040),(-.0405,.036)),((.0405,-.044),(.0405,.030)))):
        q=np.linspace(0,1,30)[:,None];P=np.array(a)*(1-q)+np.array(b)*q;out=np.array([(0,-1),(0,1),(-1,0),(1,0)][k],float);run(np.c_[np.full(30,x-.0006),P[:,1]+(ybot(x)-.0004-y+.0625 if k==0 else ytop(x)+.0004-y-.0505 if k==1 else 0)+y,z+P[:,0]*(1 if k<2 else .0)+(0 if k<2 else out[0]*(W2+.0004))],(-1,out[1],out[0]),900+k)
    for a in(-.0465,.0465):
        for c in(-.0545,.0660):p=np.array([0,y+c,z+a]);o+=[place(hexbolt(.012,'zinc',True),p+[x+.0180,0,0],(1,0,0),rng=rg),place(hexbolt(.012,'zinc',True,out=.004),p+[x,0,0],(-1,0,0),rng=rg)]
    for zz in(.387,.395,.437,.445):e=np.linspace(.6925,.7480,24);run(np.stack([np.full(24,x+.0181),e,np.full(24,zz+(-.0005 if zz in(.387,.437) else .0005))],1),(1,0,-1 if zz in(.387,.437) else 1),910+int(zz*1e3))
    x=X0;z=float(zc(x));y0,y1=ybot(x),ytop(x);o.append(plate([(-.050,y0-.012,.008),(.050,y0-.012,.008),(.050,y1+.012,.008),(.020,.8060,.012),(-.022,.8060,.012),(-.050,y1+.012,.008)],.0080,(),.0010,'frameBlack',3,'endplate').mul(F,(x-.0080,0,z)))
    o.append(plate([(-2.3002,.690,.002),(-2.3655,.690,.014),(-2.3655,.8000,.014),(-2.3002,.8000,.002)],.0082,(),.0010,'frameBlack',3,'endplate').at((0,0,.4515)))
    for y in(.7205,.7695):o+=[place(hexbolt(.016,'zinc',True),(-2.3300,y,.4515),(0,0,-1),rng=rg)]
    for s,zz in((-1,.4513),):e=np.linspace(.694,.796,40);run(np.stack([np.full(40,-2.3003),e,np.full(40,zz)],1),(-1,0,s),930)
    for k,(yy,n) in enumerate(((y0-.0004,-1),(y1+.0004,1))):e=np.linspace(-.030,.032,30);run(np.stack([np.full(30,x+.0006),np.full(30,yy),z+e],1),(1,n,0),940+k)
    for s in(1,-1):e=np.linspace(y0+.012,y1-.012,30);run(np.stack([np.full(30,x+.0006),e,np.full(30,z+s*(W2+.0004))],1),(1,0,s),950+s)
    return o
def side(L,t,holes=(),z_out=True,x0=None,**k):
    """a plate lying on the rail's outer (or inner) face, following its bend"""
    p=plate(L,t,holes,k.pop('bev',.0010),'frameBlack',3,'fish',.03,.02);p.V[:,2]=p.V[:,2]+W2-.0002 if z_out else -(p.V[:,2]+W2-.0002);
    if not z_out:p.I=p.I[:,::-1];p.N[:,2]*=-1
    p.V[:,2]+=zc(p.V[:,0]);return p
def cross(pts,r,rad=.06,rosette=True,m='frameBlack',seed=0,name='cross'):
    """a tube from rail to rail with a flange and a weld where it meets them"""
    X=bend(pts,rad,.012);o=[tube(X,r,48,m,False,name)]
    for a,b in((X[0],X[1]),(X[-1],X[-2])):
        d=nrm(b-a)
        if rosette:o+=[turn([(r-.001,-.012,0),(r+.016,-.012,.001),(r+.016,-.0035,.0015),(r-.001,-.0035,0)],64,m,3,closed=True,name=name).mul(aim(d),a)]
        o.append(weld(ringpath(r+.0004,-.003 if rosette else 0,int(r*4000),a,d),.0042,m,closed=True,seed=seed+int(a[2]>0)*9,name=name))
    return o
def rail_in(x):return float(zc(x))-W2                                     # inner face
def rail_out(x):return float(zc(x))+W2
def box_between(a,b,w,h,r=.006,m='frameBlack',up=(0,1,0),name='arm'):
    if abs(nrm(np.asarray(b,float)-np.asarray(a,float))@np.asarray(up,float))>.97:up=(0,0,1)                    # upright pieces: w runs along the truck, h across it
    return sweep(np.stack([np.asarray(a,float)+(np.asarray(b,float)-np.asarray(a,float))*t for t in np.linspace(0,1,6)]),rsec(w,h,r,4),m,up,True,name=name)
def tower(front):
    """the hoop over spring and shock, right side"""
    rg=np.random.default_rng(51+front);o=[];C,S=(plan.COILF['b'],plan.SHOCKF['b']) if front else (plan.COILR['b'],plan.SHOCKR['b'])
    if front:P=[(1.350,.800,.392),(1.366,1.205,.536),(1.758,1.205,.536),(1.770,.800,.392)];r=.0190;rb=.102                  # each side one long bend
    else:zz=W2+.462+.0162;P=[(-1.110,.758,zz),(-1.112,.850,zz),(-1.116,1.045,.544),(-1.604,1.045,.544),(-1.608,.850,zz),(-1.610,.758,zz)];r=.0165;rb=(.10,.112,.112,.10)
    X=bend(P,rb,.010) if front else bend(P,[0,*rb,0],.010);o.append(tube(X,r,56,'frameBlack',True,'tower'))
    for c,inner,b,hw in((C,.0245 if front else .0265,.014,.0205),(S,.0275,.014,.0225)):
        n0=len(o)
        yb=P[1 if front else 2][1];o+=clevis([(c[0],c[1],.0228),(c[0]-.040,yb,r*.8),(c[0]+.040,yb,r*.8)],[(c[0],c[1],b)],c[2],inner,.006,rg,seed=int(abs(c[0])*977),m='frameBlack',tube_=False)
        for s in(1,-1):
            zz=c[2]+s*(inner+.0062);
            if inner+.006>r:                                                    # the plates stand beside the tube: small distance pieces and welds
                e=np.linspace(-.036,.036,20);o.append(weld(np.stack([c[0]+e,np.full(20,yb-r*.72),np.full(20,c[2]+s*(inner-.0006))],1),.0030,'frameBlack',seed=int(1e3*abs(c[0]))+s,name='tower'))
        o.append(plate([(-.036,-inner+.0002,.003),(.036,-inner+.0002,.003),(.036,inner-.0002,.003),(-.036,inner-.0002,.003)],.005,(),.0008,'frameBlack',3,'tower').mul(np.array([[1,0,0],[0,0,1.],[0,1,0]]),(c[0],yb-.0025,c[2])))
        for q in(1,-1):o.append(turn([(.0072,0,.0003),(.0115,0,.0004),(.0115,inner-hw,.0004),(.0072,inner-hw,.0003)],32,'zinc',2,closed=True,name='spacer').mul(aim((0,0,q)),(c[0],c[1],c[2]+q*hw)))
        if not front:o[n0:]=[p.at(-np.array(c)).mul(Rx(plan.TILT),np.array(c)) for p in o[n0:]]        # the bracket leans with the spring
    # feet: flanged shoes on the rail, and a gusset beside each leg
    if not front:
        for a in(P[0],P[-1]):
            zr=W2+.462;x=a[0];o.append(plate([(-.040,-.032,.010),(.040,-.032,.010),(.040,.034,.010),(-.040,.034,.010)],.005,(),.0010,'frameBlack',3,'tower').at((x,.772,zr-.0022)))
            for k_,h_ in((0,.804),(1,.771)):e=fillet([(x-.0118-k_*.001,h_,0),(x-.0118-k_*.001,.7566,.007),(x+.0118+k_*.001,.7566,.007),(x+.0118+k_*.001,h_-.004,0)],False,8,.003)[0];o.append(weld(np.c_[e,np.full(len(e),zr+.0036-k_*.0008)],.0046,'frameBlack',seed=int(1e3*abs(x))+k_,name='tower'))        # round the end of the leg and up both sides
            L=fillet([(-.040,-.032,.010),(.040,-.032,.010),(.040,.034,.010),(-.040,.034,.010)],True,5,.01)[0];o.append(weld(np.c_[L+[x,.772],np.full(len(L),zr+.0002)],.0036,'frameBlack',closed=True,seed=int(1e3*abs(x))+5,name='tower'))
        return o
    for a,b in((P[0],P[1]),(P[-1],P[-2])):
        x=a[0];y=ytop(x);n=-1 if a is P[0] else 1;n=n if front else -n
        o.append(plate([(-.036,-.030,.008),(.036,-.030,.008),(.036,.030,.008),(-.036,.030,.008)],.006,(),.0010,'frameBlack',3,'tower').mul(np.array([[1,0,0],[0,0,1.],[0,1,0]]),(x,y-.0004,float(zc(x)))))
        X0=np.array(P[0 if a is P[0] else -1],float);d=nrm(np.array(b,float)-X0);q=X0+d*((y+.006-X0[1])/d[1]);o.append(weld(ringpath(r+.001,0,120,q,(0,1,0))+np.outer(np.cos(np.arange(120)*TAU/120),[0,0,0]),.0044,'frameBlack',closed=True,seed=int(1e3*abs(x)),name='tower'))
        g=[(0,0,.002),(n*.075,0,.006),(n*.075,.012,.004),(n*.010,.120,.006),(0,.120,.002)] if front else [(0,0,.002),(n*.055,0,.006),(n*.055,.010,.004),(n*.008,.060,.004),(0,.060,.002)]
        A=np.array([[1,0,0],[0,d[1],0],[0,d[2],1.]]);p=plate(g,.005,(),.0008,'frameBlack',3,'tower').mul(A,(x+d[0]/d[1]*.0+n*r*.8,y+.0055,q[2]-.0025));o.append(p)
    return o
def stop(front):
    """cream bump stop in its cup beside the rail, right side"""
    x=(XF if front else XR)+(plan.STOPF if front else plan.STOPR)[0];z=(plan.STOPF if front else plan.STOPR)[1];y0=plan.Y0+plan.UP+.058-.0005;s=1 if front else -1;rz=(rail_out if front else rail_in)(x);R=.0185
    o=[turn([(0,y0,0),(.0105,y0,.005),(.0150,y0+.014,.006),(.0120,y0+.024,.004),(.0170,y0+.036,.006),(.0140,y0+.047,.004),(R+.0028,y0+.0565,.003),(R+.0028,y0+.0642,.0012),(R-.0004,y0+.0645,.0004),(R-.0004,y0+.0862,0),(0,y0+.0862,0)],64,'stopCream',6,name='stop').mul(aim((0,1,0)),(x,0,z)),turn([(R+.0002,y0+.064,.0004),(R+.0032,y0+.064,.0010),(R+.0032,y0+.086,.003),(0,y0+.086,0)],64,'frameBlack',4,name='stop').mul(aim((0,1,0)),(x,0,z))]
    a,b=sorted((rz-s*.002,z+s*.020));o.append(plate([(-.030,a,.003),(.030,a,.003),(.024,b,.012),(-.024,b,.012)] if s>0 else [(-.024,a,.012),(.024,a,.012),(.030,b,.003),(-.030,b,.003)],.006,(),.001,'frameBlack',3,'stop').mul(np.array([[1,0,0],[0,0,1.],[0,1,0]]),(x,y0+.0855,0)))
    o.append(place(hexbolt(.010,'zinc',True),(x,y0+.0915,z),(0,1,0),.3))
    for q in(-.023,.018):o.append(plate([(0,0,.001),(s*(abs(z-rz)+.012),0,.004),(0,-.0,.001),(0,.026,.003)] if False else [(0,0,.001),(abs(z-rz)+.010,0,.004),(abs(z-rz)+.010,.006,.002),(.006,.030,.004),(0,.030,.001)],.005,(),.0008,'frameBlack',2,'stop').mul(np.array([[0,0,1.],[0,1,0],[s,0,0]]),(x+q,y0+.0912,rz-s*.001)))
    e=np.linspace(-.028,.028,30);o.append(weld(np.stack([x+e,np.full(30,y0+.0850),np.full(30,rz+s*.0004)],1),.0034,'frameBlack',seed=77+front,name='stop'));return o
SLIDER=(-.50,.09,.68)                                      # x of the three legs of each side bar (they belong to the body's maker: plates of .12 x .11 at z .614, y .645 to .755)
def sliderfoot(x):
    """what a side bar's leg is bolted to: a face plate on two gussets, welded to the outside of the rail"""
    zr=rail_out(x);o=[plate([(-.060,-.055,.006),(.060,-.055,.006),(.060,.055,.006),(-.060,.055,.006)],.0065,[ring2(a,b,.0060,20) for a in(-.044,.044) for b in(-.040,.040)] if False else (),.0010,'frameBlack',3,'mount').at((x,.700,.6073))]
    for q in(-.0445,.0385):
        G=[(zr-.0012,.558,.004),(zr+.010,.558,.006),(.6076,.655,.010),(.6076,.744,.004),(.600,.744,.006),(zr+.004,.676,.012),(zr-.0012,.6545,.001)];o.append(plate(G,.006,(),.0008,'frameBlack',3,'mount').mul(np.array([[0,0,1.],[0,1,0],[1,0,0]]),(x+q,0,0)))
        for e in(-.0004,.0064):y=np.linspace(.562,.652,34);o.append(weld(np.stack([np.full(34,x+q+e),y,np.full(34,zr+.0004)],1),.0032,'frameBlack',seed=int(1e3*(x+4)+1e4*e+1e2*q),name='mount'));y=np.linspace(.660,.740,30);o.append(weld(np.stack([np.full(30,x+q+e),y,np.full(30,.6070)],1),.0026,'frameBlack',seed=int(1e3*(x+5)+1e4*e+1e2*q),name='mount'))
    n=hexhead(.0165,.0095,'zinc')
    for a in(-.050,.050):
        for b in(-.0445,.0445):o.append(place(n,(x+a,.700+b,.6074),(0,0,-1),.1+a*9+b*5))
    return o
def bodymount(x,out,yt,w=.075):
    """an arm out from the rail with a rubber puck the body stands on. out: z of the puck, yt: underside of the body there"""
    o=[];zr=rail_out(x);y1=yt-.034;f=lambda P:body(P)
    def body(P):
        X,Y,Z=P.T;t=np.clip((Z-zr)/(out-zr),-.2,1.4);h=.030*(1-t)+.011;ww=w/2*(1-.22*t);cy=y1-h;d=slab(np.maximum(np.abs(X-x)-ww,0*X-1),Y,-9,9)if False else np.maximum(np.abs(X-x)-ww,np.maximum(np.abs(Y-cy)-h,np.maximum(zr-.004-Z,Z-out-.034)));d=fi(np.maximum(np.abs(X-x)-ww,np.maximum(zr-.004-Z,Z-out-.034)),np.abs(Y-cy)-h,.006)
        inner=np.maximum(np.abs(X-x)-ww+.0045,np.maximum(Y-(y1-.0050),zr+.004-Z));d=fs(d,inner,.0016)                                    # pressed from sheet: open below
        return fs(d,np.maximum(L2(X-x,Z-out)-.0100,y1-.02-Y),.0010)
    o.append(cast(body,(x-w/2-.004,y1-.086,zr-.006),(x+w/2+.004,y1+.003,out+.038),.0018,.00015,'frameBlack','mount',most=9000,quiet=True))
    e=np.linspace(-w/2+.004,w/2-.004,30);o.append(weld(np.stack([x+e,np.full(30,y1+.0002),np.full(30,zr+.0004)],1),.0040,'frameBlack',seed=int(1e3*(x+4)),name='mount'))
    A=aim((0,1,0));o+=[turn([(.0100,0,.0005),(.0300,0,.003),(.0275,.012,.004),(.0300,.024,.003),(.0290,.030,.0025),(.0100,.030,.0005)],64,'rubberPart',4,closed=True,name='mount').mul(A,(x,y1,out)),turn([(0,.030,0),(.0340,.030,.0008),(.0340,.0345,.001),(0,.0345,0)],64,'zinc',2,name='mount').mul(A,(x,y1,out))]
    o+=[turn([(.0062,0,.0004),(.0250,0,.002),(.0230,-.013,.003),(.0062,-.013,.0004)][::-1],48,'rubberPart',4,closed=True,name='mount').mul(A,(x,y1-.0052,out)),turn([(.0060,-.0135,0),(.0265,-.0135,.0008),(.0265,-.0170,.0008),(.0060,-.0170,0)][::-1],48,'zinc',2,name='mount').mul(A,(x,y1-.0052,out)),place(hexbolt(.012,'zinc',True),(x,y1-.0221,out),(0,-1,0),.7)];return o
def steering_box():
    c,u=plan.PIT['c'],plan.PIT_UP;rg=np.random.default_rng(61);X,Z=c[0],c[2];y0=c[1]+u+.031;yb=.738;zb=-.328
    def f(P):
        x,y,z=P.T;d=fuse(.012,cyl(P,(X,y0,Z),(X,yb+.045,Z),.0400,.004),cyl(P,(X-.115,yb,zb),(X+.105,yb,zb),.0480,.006),cyl(P,(X-.155,yb,zb),(X-.110,yb,zb),.0340,.004),cyl(P,(X,yb+.045,Z),(X,yb+.056,Z),.0460,.002))
        for a,b in((-.075,.032),(.075,.032),(-.075,-.032),(.075,-.032)):d=fu(d,cyl(P,(X+a,yb+b,zb-.066),(X+a,yb+b,zb-.02),.0150,.002),.008)                      # feet to the rail
        for k in range(6):d=fu(d,slab(np.abs(L2(y-yb,z-zb)-.0480)-.0022,x,X-.098+k*.034,X-.093+k*.034,.0015),.002)
        return fu(d,cyl(P,(X-.045,yb+.040,zb+.012),(X-.045,yb+.064,zb+.012),.0130,.0015),.004)
    o=[cast(f,(X-.160,y0-.003,zb-.069),(X+.112,yb+.068,zb+.074),.0021,.00016,'ironCast','steerbox',far=.03,most=22000)]
    for a in range(4):q=a*PI/2+PI/4;o.append(place(hexbolt(.010,'zinc',False,flange=True),(X+.0350*math.cos(q),yb+.0558,Z+.0350*math.sin(q)),(0,1,0),rng=rg))
    for a in range(4):q=a*PI/2+PI/4;o.append(place(hexbolt(.010,'zinc',False,flange=True),(X+.1048,yb+.0350*math.cos(q),zb+.0350*math.sin(q)),(1,0,0),rng=rg))
    o+=[place(hexhead(.014,.010,'zinc'),(X,yb+.056,Z),(0,1,0),.2),rod((X,y0+.002,Z),(X,c[1]+u+.024,Z),.0165,48,'jointSteel',.001),turn([(.017,0,0),(.0300,0,.001),(.0300,.0035,.001),(.017,.0035,0)],48,'rubberPart').mul(aim((0,-1,0)),(X,y0,Z))]
    o.append(plate([(X-.105,yb-.056,.012),(X+.105,yb-.056,.012),(X+.105,yb+.012,.03),(X+.050,yb+.060,.02),(X-.105,yb+.060,.012)],.007,(),.001,'frameBlack',3,'steerbox').at((0,0,-rail_in(X)-.0010)))
    # to the steering column: two joints, a splined shaft; two hoses to the pump
    a=np.array([X-.158,yb,zb]);b=np.array([1.60,.930,-.364]);e=np.array([1.12,1.035,-.376])
    for p,q in((a,b),(b,e)):
        d=nrm(q-p);o+=[rod(p+d*.022,q-d*.022,.0105,32,'zinc'),rod(p+d*.055,q-d*.075,.0150,32,'frameBlack')]
    for p in(a,b):o+=[ps.mul(aimx(nrm(b-a if p is a else e-b)),p) for ps in joint_small()]
    for z,dz in((-.012,.0),(.016,.014)):
        p=np.array([X-.045,yb+.066,zb+.012+z*0]);o+=[tube(smooth([p+np.array([dz*2,0,0]),p+np.array([dz*2-.010,.040,.004]),p+np.array([-.036-dz,.115+dz,.016]),p+np.array([-.075,.205+dz,.065]),np.array([1.775,1.075+dz*1.4,-.160])],.008),.0072,20,'hose',False,'hose'),place(hexhead(.019,.013,'zinc'),p+np.array([dz*2,-.002,0]),(0,1,0),.3)]
    return o
_js=None
def joint_small():
    global _js
    if _js is None:y=cast(lambda P:axles.yoke2(P*2.6)/2.6,(-.012,-.018,-.018),(.0250,.018,.018),.0011,.0001,'jointSteel','steerjoint',most=1800,quiet=True);_js=[y,y.mul(np.diag([-1,1,-1.])@Rx(PI/2)),rod((0,0,-.0160),(0,0,.0160),.0040,16,'zinc'),rod((0,-.0160,0),(0,.0160,0),.0040,16,'zinc')]
    return _js
def steel():
    t0=time.time();rg=np.random.default_rng(71);o=[];r=rail();o+=r+mz(r);print(f'  rails {time.time()-t0:.0f} s')
    # strengthening plates over the axles, rosette welds
    for x0,x1 in((1.34,1.72),(-1.55,-1.17)):
        T=.787 if x0>0 else .797                                             # in front the spring's seat comes close when the axle is twisted
        xs=[x0,x0+.05,x1-.05,x1];H=[ring2(a,b,c+.0075,40) for a,b,c in HOLES if x0<a<x1];p=side([(x0,.760,.01),(x0+.045,.725,.012),(x1-.045,.725,.012),(x1,.760,.01),(x1-.045,T,.012),(x0+.045,T,.012)],.0045,H)
        L=fillet([(x0,.760,.01),(x0+.045,.725,.012),(x1-.045,.725,.012),(x1,.760,.01),(x1-.045,T,.012),(x0+.045,T,.012)],True,5,.02)[0];w=weld(np.c_[L,zc(L[:,0])+W2+.0006],.0032,'frameBlack',closed=True,seed=int(x0*100)+500,name='fish');o+=[p,w]+mz([p,w])
    # cross members
    q=rail_in;o+=cross([(-2.243,.692,-q(-2.243)),(-2.243,.692,q(-2.243))],.0300,seed=1)+cross([(-1.835,.700,-q(-1.835)),(-1.835,.700,q(-1.835))],.0280,seed=2)
    AR=[(-.735,.632,-q(-.735)),(-.735,.688,-.430),(-.735,.698,-.300),(-.735,.7055,-.150),(-.735,.7430,-.060),(-.735,.7430,.143),(-.735,.7055,.198),(-.735,.698,.300),(-.735,.688,.430),(-.735,.632,q(-.735))];o+=cross(AR,.0180,.10,False,seed=3)
    o+=cross([(2.20,.690,-q(2.20)),(2.20,.690,q(2.20))],.0280,seed=4)
    # under the gearbox: a pressed box, bolted between two brackets, with the rubber mount on it
    f=lambda P:fs(fuse(.008,box(P,(.21,.570,0),(.0330,.0170,.470),.006),box(P,(.21,.586,0),(.050,.006,.075),.004)),np.minimum.reduce([np.maximum(L2(P[:,0]-.21,P[:,2]-z_)-.0150,.545-P[:,1]) for z_ in(-.33,-.22,.22,.33)]),.002)
    o.append(cast(f,(.155,.550,-.473),(.265,.595,.473),.0024,.00018,'frameBlack','gearcross',far=.04,most=22000))
    for s in(1,-1):
        z=s*(rail_in(.21)-.030);o.append(plate([(-.055,-.034,.005),(.055,-.034,.005),(.055,.033,.005),(-.055,.033,.005)],.007,(),.001,'frameBlack',3,'gearcross').mul(np.array([[1,0,0],[0,0,1.],[0,1,0]]),(.21,.5872,z)));o.append(plate([(-.055,0,.004),(.055,0,.004),(.040,.050,.01),(-.040,.050,.01)],.007,(),.001,'frameBlack',3,'gearcross').at((.21,.590,s*(rail_in(.21)+.0015)-.0035)))
        for a in(-.034,.034):o.append(place(hexbolt(.012,'zinc',True),(.21+a*.7,.5528,z+s*0),(0,-1,0),rng=rg));o.append(place(hexbolt(.012,'zinc',True),(.21+a*1.1,.5942,z),(0,1,0),rng=rg))
    o+=[turn([(0,.592,0),(.030,.592,.002),(.034,.600,.003),(.027,.626,.004),(.034,.652,.003),(.034,.660,.001),(0,.660,0)],64,'rubberPart',4,name='gearmount').mul(aim((0,1,0)),(.21,0,0))]
    # the flat bar behind the transfer case
    o+=[box_between((-.275,.566,-rail_in(-.275)-.001),(-.275,.566,rail_in(-.275)+.001),.012,.050,.003,name='bar')]
    for s in(1,-1):e=np.linspace(-.022,.022,16);o.append(weld(np.stack([-.275+e,np.full(16,.5725),np.full(16,s*rail_in(-.275))],1),.0036,'frameBlack',seed=600+s,name='bar'))
    # brackets for the links, both sides
    for s in(1,-1):
        for k,(b,d) in enumerate(((plan.LOWF['b'],1),(plan.LOWR['b'],-1))):
            x,y=b[0],b[1];o+=clevis([(x,y,.0310),(x-.050,.640,.018),(x+.050,.640,.018)],[(x,y,.016)],s*b[2],.0308,.006,rg,seed=700+k,m='frameBlack',tube_=False,web=[tang((x-d*.050,.640),.018,(x,y),.0310,d,u0=.05,u1=.60)])
            o.append(plate([(-.066,-.0310,.002),(.066,-.0310,.002),(.066,.0310,.002),(-.066,.0310,.002)],.005,(),.0008,'frameBlack',3,'bracket').mul(np.array([[1,0,0],[0,0,1.],[0,1,0]]),(x,.6540,s*b[2])))
            for q_ in(-1,1):e=np.linspace(-.060,.060,40);o.append(weld(np.stack([x+e,np.full(40,.6545),np.full(40,s*(b[2]+q_*.0312))],1),.0030,'frameBlack',seed=720+k+q_,name='bracket'))
        # upper front: an arm in from the rail
        b=plan.UPF[0 if s>0 else 1]['b'];z=abs(b[2]);x=b[0]
        o.append(box_between((x-.052,.738,s*(rail_in(x-.052)+.003)),(x-.052,.738,s*(z-.034)),.044,.062,.007));o+=clevis([(x,b[1],.0265),(x-.060,.738,.026)],[(x,b[1],.014)],s*z,.0288,.006,rg,cones=True,seed=740,m='frameBlack',tube_=False);zz=rail_in(x-.052)
        # its foot stands on the rail, which is lower there
        o.append(plate([(-.040,0,.003),(.040,0,.003),(.031,.105,.003),(-.031,.105,.003)],.006,(),.0008,'frameBlack',3,'arm').at((x-.052,.655,s*(zz+.004)-.003)));L=np.array([(x-.052-.031,.716),(x-.052+.031,.716),(x-.052+.031,.760),(x-.052-.031,.760),(x-.052-.031,.716)]);L=np.concatenate([a+(c-a)*np.linspace(0,1,16,endpoint=False)[:,None] for a,c in zip(L[:-1],L[1:])]);o.append(weld(np.c_[L,np.full(len(L),s*(zz+.0005))],.0036,'frameBlack',closed=True,seed=760,name='arm'))
        o.append(plate([(0,-.004,.002),(.075,-.004,.010),(.004,-.060,.004),(0,-.060,.002)],.006,(),.0008,'frameBlack',3,'arm').mul(np.array([[0,0,1.],[0,1,0],[-s,0,0]]) if s>0 else np.array([[0,0,-1.],[0,1,0],[1,0,0]]),(x-.052-s*.003,.720,s*(zz+.003))))
        # upper rear: plates on the arched tube
        b=plan.UPR[0 if s>0 else 1]['b'];iu=.0288 if s>0 else .0370;o+=clevis([(b[0],b[1],.0265),(-.735,.706,.0190)],[(b[0],b[1],.014)],b[2],iu,.006,rg,cones=True,seed=780,m='frameBlack',tube_=False);X=bend(AR,.10,.004);yy=lambda z:float(np.interp(z,X[:,2],X[:,1]))
        for q_ in(-1,1):o.append(weld(ringpath(.0187,0,100,(-.735,yy(b[2]+q_*(iu+.0062)),b[2]+q_*(iu+.0062)),(0,0,1)),.0032,'frameBlack',closed=True,seed=790+q_,name='bracket'))
    for w in(tower(True),tower(False),stop(True),stop(False)):o+=w+mz(w)
    print(f'  towers {time.time()-t0:.0f} s')
    for x,out,yt in((.475,.660,.726),(-.150,.660,.726),(-.765,.660,.726),(-2.08,.600,.826)):w=bodymount(x,out,yt);o+=w+mz(w)
    for x in SLIDER:w=sliderfoot(x);o+=w+mz(w)
    print(f'  mounts {time.time()-t0:.0f} s')
    # track bar: a hanging box under the left rail
    b=plan.TRACK['b'];i=.0278;xx=b[0]
    for s in(1,-1):
        L=hull([(-b[2],b[1],.0265),(.361,.745,.004),(.417,.745,.004),(.361,.700,.004)]);p=plate(L,.006,[ring2(-b[2],b[1],.0072,28)],.0008,'frameBlack',3,'bracket').mul(np.array([[0,0,1.],[0,1,0],[-1,0,0]]),(xx+(i if s>0 else -i-.006),0,0));o.append(p)
    o+=bolt_through(b,i+.006,.014,rg,(1,0,0));o.append(plate([(-.034,-.424,.002),(.034,-.424,.002),(.034,-.352,.002),(-.034,-.352,.002)],.005,(),.0008,'frameBlack',2,'bracket').mul(np.array([[1,0,0],[0,0,1.],[0,1,0]]),(xx,.7035,0)))
    # steering damper: a bracket on the right rail
    b=plan.DAMP['b'];L=hull([(b[0],-b[2],.0205),(b[0]-.040,-.372,.006),(b[0]+.040,-.372,.006)])
    for y in(b[1]+.0195,b[1]-.0255):o.append(plate(L,.006,[ring2(b[0],-b[2],.0062,28)],.0008,'frameBlack',3,'bracket').mul(np.array([[1,0,0],[0,0,1.],[0,-1,0]]),(0,y,0)))
    o+=bolt_through(b,.0255,.012,rg,(0,1,0));o.append(plate([(-.048,.584,.004),(.048,.584,.004),(.048,.700,.010),(-.048,.700,.010)],.006,(),.0008,'frameBlack',3,'bracket').at((b[0],0,rail_in(b[0])-.0055)))
    o+=steering_box()
    # the rails' ends, closed by plates. In front a second plate is bolted on, the bumper's two arms are welded to it (they begin at x 2.340); at the back a tongue the arm is bolted to (from x -2.300)
    o+=ends()+mz(ends())
    o=tidy(o,'frame');save('frame_steel',o);print(f'steel: {sum(p.nt for p in o):,} triangles, {time.time()-t0:.0f} s')
# ---------------------------------------------------------------- gearbox and transfer case
def drive():
    t0=time.time();rg=np.random.default_rng(81);o=[];cy=.835
    def g(P):
        x,y,z=P.T;r=L2(y-cy,z)
        d=cyl(P,(.985,cy,0),(1.165,cy,0),.128,.010,.186)                                                                    # bell housing
        d=fu(d,cyl(P,(1.150,cy,0),(1.170,cy,0),.1960,.002),.004)
        d=fuse(.018,d,box(P,(.735,.826,0),(.262,.105,.104),.030),cyl(P,(.150,.800,0),(.500,.815,0),.078,.006,.094),box(P,(.430,.745,0),(.080,.060,.060),.02))
        d=fu(d,slab(np.maximum(np.abs(x-.480)-.0085,r-.112),z,-.2,.2),.003)                                                    # joint of tail and case
        d=fu(d,box(P,(.735,.7215,0),(.250,.0065,.118),.004),.004)                                                              # flange of the oil pan
        for k in range(7):d=fu(d,fi(np.abs(x-.520-k*.070)-.0035,np.maximum(box(P,(.735,.826,0),(.262,.112,.1105),.030),-.735+y*0+.0),.002) if False else fi(np.abs(x-.520-k*.070)-.0035,box(P,(.735,.836,0),(.255,.110,.1100),.030),.002),.004)      # ribs
        a=np.arctan2(z,y-cy);n=12;q=np.abs((a*n/TAU+.5)%1-.5)*TAU/n*r-.0032;d=fu(d,fi(q,fi(np.maximum(.990-x,x-1.150),r-(.1385+(x-.985)*.335),.002),.002),.004)      # ribs of the bell
        d=fu(d,box(P,(.21,.700,0),(.040,.040,.030),.008),.012)                                                                 # foot on the rubber mount
        for k in range(8):b=k*TAU/8+.2;d=fu(d,cyl(P,(1.140,cy+.182*math.cos(b),.182*math.sin(b)),(1.170,cy+.182*math.cos(b),.182*math.sin(b)),.0145,.002),.004)
        return d
    o.append(cast(g,(.145,.632,-.205),(1.176,1.038,.205),.0027,.00022,'alloyCast','gearbox',far=.04,most=110000));print(f'  gearbox {time.time()-t0:.0f} s')
    pan=lambda P:fu(fi(box(P,(.735,.705,0),(.232,.040,.098),.018),P[:,1]-.7180,.001),fi(fi(np.abs(P[:,2])%.036-.018+.0*P[:,0],box(P,(.735,.703,0),(.200,.0425,.080),.012),.002),P[:,1]-.70,.001) if False else fi(np.abs((P[:,2]+.0165)%.033-.0165)-.0040,box(P,(.735,.703,0),(.200,.0410,.078),.012),.003),.004)
    o.append(cast(pan,(.495,.660,-.102),(.975,.7185,.102),.0024,.0002,'ironCast','gearpan',far=.04,most=16000));b8=hexbolt(.008,'zinc',False,flange=True)
    for k in range(7):
        for s in(1,-1):o.append(place(b8,(.500+k*.0785,.7150,s*.1085),(0,-1,0),rng=rg))
    for s in(1,-1):
        for z in(-.055,.0,.055):o.append(place(b8,(.735+s*.2425,.7150,z),(0,-1,0),rng=rg))
    o.append(place(hexhead(.019,.007,'plug'),(.62,.6655,.03),(0,-1,0),.2))
    b=hexbolt(.012,'zinc',True)
    for k in range(8):q=k*TAU/8+.2;o.append(place(b,(1.1398,cy+.182*math.cos(q),.182*math.sin(q)),(-1,0,0),rng=rg))
    # transfer case: two half shells with ribs, three shafts
    F,R=plan.CASEF,plan.CASER;C=[(-0.,.800,.112),(-R[2],R[1],.088),(-F[2],F[1],.054)];H=hull(C,24);ol=outline(H,.0012,.04);H2=hull([(a,b_,c*.62) for a,b_,c in C],24);oi=outline(H2,.0012,.05)
    def t(P):
        x,y,z=P.T;g=ol(-z,y);d=slab(g+np.maximum(np.abs(x-.005)-.052,0)*.55,x,-.082,.092,.016)
        d=fu(d,slab(g-.0125,x,-.0060,.0160,.002),.005)                                                                          # flange where the halves meet
        d=fu(d,cyl(P,(.08,F[1],F[2]),(F[0]-.0655,F[1],F[2]),.0520,.003,.0415),.010);d=fu(d,cyl(P,(F[0]-.0790,F[1],F[2]),(F[0]-.0655,F[1],F[2]),.0440,.002),.003)
        d=fu(d,cyl(P,(-.07,R[1],R[2]),(R[0]+.0655,R[1],R[2]),.0640,.003,.0430),.012);d=fu(d,cyl(P,(R[0]+.0790,R[1],R[2]),(R[0]+.0655,R[1],R[2]),.0460,.002),.003)
        d=fu(d,cyl(P,(.08,.800,0),(.160,.800,0),.0900,.004),.008)
        for c,sx in((C[0],1),(C[1],-1),(C[2],1)):                                                                              # ribs fan out from every bearing
            yy,zz=y-c[1],z+c[0];rr=L2(yy,zz);a=np.arctan2(zz,yy);n=10;q=np.abs((a*n/TAU)%1-.5)*TAU/n*rr-.0028;w=fi(q,np.maximum(g+.006,np.maximum(rr-c[2]*1.05,(np.abs(x-.005)-.052)*.9+g*.0-.035)),.002);d=fu(d,w,.004)
        d=fu(d,box(P,(.045,.905,-.045),(.045,.030,.040),.008),.008);d=fu(d,cyl(P,(-.05,.70,-.080),(-.098,.70,-.080),.0130,.0015),.003)
        for a,b_ in bt:d=fu(d,cyl(P,(-.018,b_,-a),(.020,b_,-a),.0115,.002),.004)
        d=fi(d,y-.7440-np.maximum(.262-z,-.02)*.9,.003)                                                                              # cut back where the floor comes close
        return d
    L=ol.O;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[L,L[:1]],axis=0),axis=1))];n=13;d=nrm(np.roll(L,-1,0)-np.roll(L,1,0));Lo=L+np.stack([d[:,1],-d[:,0]],1)*.0085;bt=[(float(np.interp((k+.3)/n*s[-1],s[:-1],Lo[:,0])),float(np.interp((k+.3)/n*s[-1],s[:-1],Lo[:,1]))) for k in range(n)];bt=[q for q in bt if not(q[1]>.728 and -q[0]>.215)]
    o.append(cast(t,(-.176,.620,-.150),(.225,.945,.300),.0028,.00022,'alloyCast','transfer',far=.035,most=70000));print(f'  transfer case {time.time()-t0:.0f} s')
    for a,b_ in bt:o.append(place(b8,(-.0180,b_,-a),(-1,0,0),rng=rg));o.append(place(hexbolt(.008,'zinc',False,out=.003),(.0200,b_,-a),(1,0,0),rng=rg))
    o+=[place(hexhead(.022,.008,'plug'),(-.098,.70,-.080),(-1,0,0),.2)]
    y=cast(axles.yoke2,(-.024,-.046,-.046),(.0640,.046,.046),.0014,.0001,'jointSteel','yoke',most=9000)
    for j,s in((F,-1),(R,1)):A=np.diag([s,1.,s])@Rx(PI/2);o.append(y.mul(A,j));o.append(rod(j+np.array([s*.0575,0,0]),j+np.array([s*.0690,0,0]),.0350,64,'rubberPart',.001))
    # adapter ring between gearbox and transfer case, shift motor, breather hose, speed sensor
    o+=[turn([(.080,.146,0),(.1040,.146,.002),(.1040,.166,.002),(.080,.166,0)],96,'alloyCast',3,name='gearbox').mul(aim((1,0,0)),(0,.800,0))]
    for k in range(8):q=k*TAU/8;o.append(place(b8,(.1660,.800+.0930*math.cos(q),.0930*math.sin(q)),(1,0,0),rng=rg))
    o+=[turn([(0,-.045,0),(.0290,-.045,.003),(.0290,.040,.003),(.018,.048,.004),(0,.048,0)],48,'ironCast',name='transfer').mul(aim((1,0,0)),(.030,.920,-.055)),tube(smooth([(.060,.935,-.030),(.085,.965,-.010),(.20,.955,.03),(.38,.965,.05),(.50,.957,.045),(.548,.9535,.045)],.008),.0055,16,'hose',True,'hose')]+[turn([(0,0,0),(.0075,0,.001),(.0085,.010,.002),(.0130,.013,.002),(.0130,.042,.003),(0,.043,0)],36,'plug',4,name='breather').mul(aim((1,0,0)),(.540,.9535,.045)),sweep(np.stack([np.full(25,.568),.9535+.0137*np.sin(np.linspace(-.35,PI+.35,25)),.045+.0137*np.cos(np.linspace(-.35,PI+.35,25))],1),rsec(.0100,.0012,.0003,1),'zinc',(1,0,0),True,name='breather'),box_between((.568,.9450,.026),(.568,.9450,.064),.010,.0125,.001,m='alloyCast',name='breather')]
    o+=[rod((-.095,.770,.062),(-.135,.770,.062),.0095,28,'plug',.001),tube(smooth([(-.135,.770,.062),(-.165,.785,.07),(-.150,.840,.10),(-.05,.880,.12),(.10,.900,.10)],.006),.0045,14,'loom',True,'loom')]
    o=oiled(tidy(o,'drive'),.86);save('frame_drive',o);print(f'drive: {sum(p.nt for p in o):,} triangles, {time.time()-t0:.0f} s')
def engine():
    """the engine as one sees it from below and through the wheel arches: block, oil pan, pulleys, mounts, starter, filter, headers. A part of its own"""
    t0=time.time();rg=np.random.default_rng(91);o=[];cy=.880
    def f(P):
        x,y,z=P.T;d=box(P,(1.490,.930,0),(.312,.112,.128),.014)
        for k in range(4):d=fu(d,cyl(P,(1.275+k*.142,.95,.105),(1.275+k*.142,.95,.146),.052,.006),.012);d=fu(d,cyl(P,(1.275+k*.142,.95,-.105),(1.275+k*.142,.95,-.146),.052,.006),.012)
        d=fu(d,box(P,(1.490,.8260,0),(.316,.0080,.152),.003),.006);d=fu(d,box(P,(1.500,1.035,0),(.300,.012,.130),.004),.004)
        for k in range(5):d=fu(d,fi(np.abs(x-1.205-k*.142)-.004,box(P,(1.49,.90,0),(.31,.075,.139),.01),.002),.005)
        for s in(1,-1):d=fu(d,box(P,(1.545,.868,s*.140),(.045,.034,.024),.006),.008)
        return d
    o.append(cast(f,(1.170,.810,-.170),(1.812,1.052,.170),.0036,.0003,'ironCast','block',far=.04,most=52000))
    def p(P):                                                                                                                    # the pan: deep at the back, shallow over the axle
        x,y,z=P.T;d=fuse(.022,box(P,(1.262,.735,-.022),(.078,.090,.112),.022),box(P,(1.500,.808,0),(.296,.018,.128),.012));d=fu(d,box(P,(1.490,.8130,0),(.314,.0050,.150),.002),.004)
        w=fi(np.abs((x-.012)%.024-.012)-.0026,box(P,(1.262,.735,-.022),(.070,.0965,.1185),.022),.0015);d=fu(d,fi(w,y-.79,.001),.003)
        d=fu(d,fi(np.abs((z+.02)%.04-.02)-.0025,box(P,(1.50,.803,0),(.27,.0185,.112),.01),.0015),.003);return fi(d,y-.8180,.0005)
    o.append(cast(p,(1.170,.636,-.156),(1.810,.8186,.156),.0030,.00024,'alloyCast','oilpan',far=.04,most=52000));b=hexbolt(.008,'zinc',False,flange=True)
    for k in range(9):
        for s in(1,-1):o.append(place(b,(1.196+k*.0735,.8080,s*.1425),(0,-1,0),rng=rg))
    o.append(place(hexhead(.022,.008,'plug'),(1.262,.6455,-.022),(0,-1,0),.3))
    # head, cover with the name
    c=lambda P:fuse(.006,box(P,(1.500,1.075,0),(.296,.034,.110),.008),box(P,(1.500,1.140,0),(.290,.040,.080),.020),box(P,(1.500,1.108,0),(.300,.006,.096),.003));o.append(cast(c,(1.190,1.036,-.115),(1.808,1.184,.115),.0040,.0003,'alloyCast','head',far=.05,most=16000))
    # pulleys and belt in front
    A=aim((1,0,0));pul=lambda r,x0,c,m='ironCast':turn([(0,x0,0),(.022,x0,.002),(.022,x0+.004,.002),(r-.012,x0+.004,.004),(r-.008,x0-.004,.002),(r,x0-.004,.001),(r,x0+.0000,.0005)]+sum([[(r-.0025,x0+.0020+i*.0036,.0004),(r,x0+.0038+i*.0036,.0004)] for i in range(6)],[])+[(r,x0+.028,.001),(r-.008,x0+.028,.002),(r-.012,x0+.018,.004),(.030,x0+.018,.004),(.030,x0+.024,.002),(0,x0+.024,0)],96,m,3,name='pulley').mul(A,(0,c[0],c[1]))
    PU=[((cy,0),.078),((1.02,.135),.040),((1.075,-.120),.045),((1.056,.012),.050)]          # crank, alternator, pump of the steering, water pump: the belt runs over all four
    for (y,z),r in PU:o.append(pul(r,1.822,(y,z)));o.append(rod((1.795,y,z),(1.826,y,z),.020,32,'ironCast'));o.append(place(hexbolt(.014,'zinc',True),(1.846,y,z),(1,0,0),rng=rg))
    HB=hull([(-z,y,r+.0020) for (y,z),r in PU]);X=np.c_[np.full(len(HB),1.8375),HB[:,1],-HB[:,0]];o.append(sweep(X,rsec(.0050,.0240,.0008,2),'beltBlack',None,False,closed=True,name='belt') if False else belt(HB,1.8375,.0045,.0225))
    # rubber mounts to the rails
    for s in(1,-1):
        zr=rail_in(1.545);a=np.array([1.545,.868,s*.164]);e=np.array([1.545,.850,s*(zr-.004)]);o+=[turn([(0,0,0),(.036,0,.002),(.030,.018,.006),(.036,.036,.002),(0,.036,0)],48,'rubberPart',4,name='mount').mul(aim((0,-.35,s)),a),box_between(a+nrm(np.array([0,-.35,s]))*.034,e,.060,.052,.008,m='frameBlack',name='mount'),plate([(-.052,-.044,.008),(.052,-.044,.008),(.052,.040,.008),(-.052,.040,.008)],.007,(),.001,'frameBlack',3,'mount').at((1.545,.800,s*zr-(.0065 if s>0 else .0005)))]
        o.append(box_between(e+np.array([0,.0,-s*.004]),(1.545,.790,s*(zr-.004)),.056,.012,.004,name='mount'))
        for q in(-.036,.036):o.append(place(hexbolt(.012,'zinc',True),(1.545+q,.785,s*(zr-.0066)),(0,0,-s),rng=rg))
    # starter on the left, oil filter on the right
    o+=[turn([(0,0,0),(.036,0,.004),(.038,.020,.002),(.038,.130,.003),(.030,.140,.004),(.030,.165,.004),(0,.165,0)],56,'ironCast',5,name='starter').mul(aim((1,0,0)),(1.150,.800,-.178)),turn([(0,-.085,0),(.012,-.085,.002),(.0235,-.050,.006),(.0235,0,.003),(0,0,0)],48,'ironCast',5,name='starter').mul(aim((1,0,0)),(1.225,.842,-.186)),turn([(0,0,0),(.020,0,.004),(.0335,.006,.005),(.0345,.012,.001),(.0345,.075,.003),(.0365,.079,.001),(.0365,.084,.001),(0,.084,0)],72,'coverGrey',5,name='filter').mul(aim((0,.25,-1)),(1.640,.872,.236))]
    for k in range(14):q=k*TAU/14;o.append(box_between(*[np.array([1.640,.872,.236])+aim((0,.25,-1))@np.array([.0342*math.cos(q),.0342*math.sin(q),h]) for h in(.007,.024)],.0035,.0022,.0008,m='coverGrey',name='filter'))
    # headers: four short pipes on each side into one that goes down to the exhaust
    for s in(1,-1):
        for k in range(4):
            x=1.287+k*.142;o.append(tube(bend([(x,1.045,s*.100),(x,1.030,s*.205),(x-.050,.930-.012*k,s*(.262)),(1.232+k*.012,.868+.004*k,s*(.300))],.045,.010),.0190,28,'exhaustDark',False,'header'));o.append(plate([(-.036,-.030,.012),(.036,-.030,.012),(.036,.030,.012),(-.036,.030,.012)],.009,(),.001,'exhaustDark',3,'header').at((x,1.045,s*.1105-.0045)))
        o.append(cast(lambda P,s=s:caps(P*np.array([1,1,1],f32),(1.248,.885,s*.297),(1.205,.822,s*.333),.0420,.0300),(1.150,.770,min(s*.24,s*.38)),(1.300,.940,max(s*.24,s*.38)),.0032,.0003,'exhaustDark','header',most=5000,quiet=True))
    o=oiled(tidy(o,'engine'),.93);save('engine',o);print(f'engine: {sum(p.nt for p in o):,} triangles, {time.time()-t0:.0f} s')
def belt(L,x,t,w):
    """a flat belt round pulleys, in the plane across the engine; L: its middle line in (-z, y)"""
    d=nrm(np.roll(L,-1,0)-np.roll(L,1,0));M=np.stack([d[:,1],-d[:,0]],1);n=len(L);V=[];N=[];S,SN=rsec(t,w,.0006,2);m=len(S)
    for (a,b),(na,nb) in zip(S,SN):q=L+M*a;V.append(np.c_[np.full(n,x+b),q[:,1],-q[:,0]]);N.append(np.c_[np.full(n,nb),M[:,1]*na,-M[:,0]*na])
    V=np.stack(V,1).reshape(-1,3);N=np.stack(N,1).reshape(-1,3);i,j=np.meshgrid(np.arange(n),np.arange(m),indexing='ij');i2,j2=(i+1)%n,(j+1)%m;a,b,c,e=(i*m+j).ravel(),(i*m+j2).ravel(),(i2*m+j2).ravel(),(i2*m+j).ravel();I=np.r_[np.c_[a,b,c],np.c_[a,c,e]];g=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]])
    if (g*N[I[:,0]]).sum(1).mean()<0:I=I[:,::-1]
    return Piece(V,I,N,'beltBlack',None,'belt')
# ---------------------------------------------------------------- exhaust, tank, skid plates, lines
EXR=.0285
def sheet(name,mat_,O,yh,t,lo,hi,h=.0022,most=30000,holes=(),lips=(),tol=.00018,least=.0016):
    """a pressed plate lying in x-z: outline O (x, z, rounding), its middle at the height yh(x, z); holes; lips: holes with a rim drawn down. Flat first, its points closer together where it bends, then pressed"""
    def y(x,z):
        q=yh(x,z)
        for a,b,r in lips:q=q-.0042*sm((r+.0125-L2(x-a,z-b))/.0085)
        return q
    x0,x1,z0,z1=min(o[0] for o in O),max(o[0] for o in O),min(o[1] for o in O),max(o[1] for o in O);P=[];g=.0128;X,Z=[a.ravel() for a in np.meshgrid(np.arange(x0+g/2,x1,g),np.arange(z0+g/2,z1,g),indexing='ij')]
    while len(X):                                                            # a square is cut in four until what it hides from the bend is less than .05 mm
        d=g/2;c=y(X,Z);e=np.maximum.reduce([np.abs(y(X+i*d,Z+j*d)+y(X-i*d,Z-j*d)-2*c) for i,j in((1,0),(0,1),(1,1),(1,-1))]+[np.abs(y(X+i*d*.5,Z+j*d*.5)+y(X-i*d*.5,Z-j*d*.5)-2*c) for i,j in((1,0),(0,1))]);k=(e>(.00010 if least>.0012 else .00004))&(g>least*1.01);P.append(np.c_[X[~k],-Z[~k]]);X,Z=X[k],Z[k];g/=2;X=np.concatenate([X+i*g/2 for i in(-1,1) for j in(-1,1)]);Z=np.concatenate([Z+j*g/2 for i in(-1,1) for j in(-1,1)])
    P=np.concatenate(P);H=[ring2(a,-b,r,44) for a,b,r in tuple(holes)+tuple(lips)];p=plate([(q[0],-q[1],q[2]) for q in O],t,H,t*.30,mat_,4,name,steiner=P,fine=.004).mul(np.array([[1,0,0],[0,0,1.],[0,-1,0]]),(0,-t/2,0))
    x,z=p.V[:,0].copy(),p.V[:,2].copy();e=2e-4;hx=(y(x+e,z)-y(x-e,z))/(2*e);hz=(y(x,z+e)-y(x,z-e))/(2*e);p.V[:,1]+=y(x,z);n=p.N;p.N=nrm(np.stack([n[:,0]-hx*n[:,1],n[:,1],n[:,2]-hz*n[:,1]],1));p.uv=p.V[:,[0,2]].astype(f32);print(f'  pressed {name}: {p.nt:,} triangles')
    # underneath: long bright scrapes along the way the truck goes, most of them where the plate stands lowest
    m=(p.N[p.I][:,:,1].mean(1)<-.35);cut_=lambda q:(lambda v,i:Piece(p.V[v],i.reshape(-1,3),p.N[v],mat_,p.uv[v],name))(*np.unique(p.I[q].ravel(),return_inverse=True));top,low=cut_(~m),cut_(m);y0=yh(low.V[:,0],low.V[:,2]);far=float(np.percentile(y0,97)-y0.min())+1e-3
    def scr(P):
        q=np.stack([P[:,0]*.045+.012*noise(P,.09,5),0*P[:,0],P[:,2]],1).astype(f32);l=low_(P);return .62*noise(q,.0070,int(1e3*abs(x0))+1)+.60*noise(q,.0026,2)+.55*noise(np.stack([P[:,0]*.5,0*P[:,0],P[:,2]],1).astype(f32),.05,7)+.60*l-1.20
    low_=lambda P:sm((float(np.median(y0))+.0012-yh(P[:,0],P[:,2]))/.0035)*.8+.35*(1-sm((yh(P[:,0],P[:,2])-y0.min())/far))
    return [top]+cutby(low,scr,'skidScraped',.0050)
def flange_pair(p,d,seed,r=EXR,m='exhaustSteel'):
    """two flanges with three bolts and a ring between, where exhaust pipes are joined"""
    d=nrm(np.asarray(d,float));A=aim(d);rg=np.random.default_rng(seed);O=hull([((r+.014)*math.cos(a),(r+.014)*math.sin(a),.0115) for a in np.arange(3)*TAU/3+.3]);h=[ring2(0,0,r-.0005,48)];o=[plate(O,.008,h,.001,m,3,'flange').mul(A,np.asarray(p)+d*s) for s in(.0012,-.0092)]+[turn([(r,-.0014,0),(r+.0085,-.0014,.0004),(r+.0085,.0014,.0004),(r,.0014,0)],64,'exhaustDark',2,name='flange').mul(A,p)]
    for a in np.arange(3)*TAU/3+.3:q=np.asarray(p)+A@np.array([(r+.0155)*math.cos(a),(r+.0155)*math.sin(a),0]);o+=[place(hexbolt(.008,'zinc',True),q+d*.0092,d,rng=rg),place(hexbolt(.008,'zinc',True,out=.006),q-d*.0092,-d,rng=rg)]
    return o+[weld(ringpath(r+.0004,s,int(r*4200),p,d),.0032,'weld',closed=True,seed=seed+int(s*1e4)) for s in(.0100,-.0100)]
def uclamp(p,d,spin,r=EXR):
    """a U-bolt with its saddle round a pipe"""
    A=aim(d)@Rz(spin);a=np.linspace(0,PI,18);R=r+.0042;X=np.r_[[(R,-.026,0)],np.stack([R*np.cos(a),R*np.sin(a),0*a],1),[(-R,-.026,0)]];o=[tube(X,.0040,14,'zinc',name='uclamp'),box_between((-R-.010,-r*.55-.004,0),(R+.010,-r*.55-.004,0),.004,.024,.0012,m='zinc',up=(0,1,0),name='uclamp')];o+=[place(hexhead(.0130,.0065,'zinc'),(s*R,-r*.55-.0060,0),(0,-1,0),.3+s) for s in(1,-1)];return [q.mul(A,p) for q in o]
HEAT=16;WARM=[];WET=[]                                               # WARM: where a torch has been (point, way, how hot); WET: where water stands on the silencer (x, how wide)
def heat(P):
    """how hot the steel has been: 0 bare, 1 straw, 2 brown, 3 violet, 4 blue, 5 burnt dark. From the engine to the first joint, and in rings beside every weld"""
    P=np.asarray(P,f32);h=np.interp(P[:,0],[.10,.30,.52,.72,.90,1.05,1.16],[.0,.35,1.0,1.9,3.1,4.3,5.6]).astype(f32)
    for c,a,k in WARM:d=np.abs((P-np.asarray(c,f32))@np.asarray(a,f32));r=np.linalg.norm(P-np.asarray(c,f32),axis=1);h=np.where(r<.085,np.maximum(h,k*np.exp(-(d/.011)**2)+h*.5),h)
    return h+.30*noise(P,.075,71)*np.minimum(h,1)+.13*noise(P,.022,72)*np.minimum(h*2,1)
def rusty(P):
    q=noise(P,.052,81)*.80+.50*noise(P,.015,82)+.60*noise(P,.0052,83)+.55*noise(P,.0024,84);w=np.zeros(len(P))
    for x,b in WET:w=np.maximum(w,np.exp(-((P[:,0]-x)/b)**2))
    return q-1.32+.55*w*(P[:,0]<-.05)-.20*np.clip((P[:,1]-.62)/.05,-1,1)
def cutfew(p,w,m,fine=None):
    a=cutby(p,w,m,fine);return [q for q in a if q.mat!=m],[q for q in a if q.mat==m]
def oiled(o,top):
    """old light alloy: under the seams oil has crept down and held the dirt. top: the height from which it runs"""
    out=[]
    for p in o:
        if p.mat!='alloyCast' or p.nt<4000 or np.ptp(p.V,0).max()<.12:out.append(p);continue
        lo,hi=p.V[:,1].min(),min(p.V[:,1].max(),top)
        w=lambda P:.95*noise(np.stack([P[:,0],P[:,1]*.30,P[:,2]],1).astype(f32),.042,91)+.45*noise(np.stack([P[:,0],P[:,1]*.45,P[:,2]],1).astype(f32),.012,92)+.22*noise(P,.0038,93)-.62+.75*sm((lo+.45*(hi-lo)-P[:,1])/(.5*(hi-lo)))
        a,b=cutfew(p,lambda P:w(P)+.40,'alloyDull',.0064)
        out+=a
        for q in b:
            a,b2=cutfew(q,lambda P:w(P)+.16,'alloyGrime');out+=a
            for r in b2:out+=cutby(r,lambda P:w(P)-.10,'alloyOil')
    return out
def tempered(p,fine=.0040):
    """a pipe with the colours of heat on it, and rust where water stands"""
    q=[p];out=[]
    if p.mat=='exhaustSteel':
        for k in range(1,HEAT):
            n=[]
            for r in q:
                for c in cutby(r,lambda P,k=k:heat(P)-(k-.5)*5/(HEAT-1),f'exhaust{k:02d}',fine if k==1 else None):(n if c.mat[-2:]==f'{k:02d}' else out).append(c)
            q=n
            if not q:break
    out+=q;fin=[]
    for r in out:
        if r.mat not in('exhaustSteel','exhaustTail','exhaust01','exhaust02'):fin.append(r);continue
        a=cutby(r,lambda P:rusty(P)+.20,'exhaustStain',fine if r.mat=='exhaustTail' else None)
        for c in a:fin+=cutby(c,rusty,'exhaustRust') if c.mat=='exhaustStain' else [c]
    return fin
def pipes():
    t0=time.time();rg=np.random.default_rng(101);o=[];E=EXR;HOT=[];T=lambda pts,rad=.12,r=E,m='exhaustSteel',name='pipe':tube(bend(pts,rad,.0045),r,56,m,False,name)
    # ---- exhaust. right front pipe, left one that crosses under the gearbox's tail, both into the silencer; over the rear axle and out to the right
    PR=[(1.205,.822,.333),(1.165,.700,.346),(1.040,.6340,.362),(.700,.6260,.360),(.120,.6340,.345)];PL=[(1.205,.822,-.333),(1.165,.700,-.346),(1.040,.6340,-.362),(.620,.6080,-.345),(.390,.6060,-.300),(.302,.6060,-.190),(.302,.6060,.190),(.235,.6180,.290),(.120,.6340,.345)]
    HOT+=[T(PR),T(PL)];S0,S1=-.095,-.565;yS,zS=.640,.342
    HOT.append(cast(lambda P:fuse(.010,caps(P,(.225,.6326,.3477),(.110,.6342,.3447),E+.0018),caps(P,(.186,.6249,.3134),(.110,.6354,.3496),E+.0018),cyl(P,(.120,.6350,.344),(.072,yS,zS),E+.0025,.002)),(.060,.580,.262),(.258,.690,.392),.0026,.0002,'exhaustSteel','collector',fine=.0014))
    HOT+=flange_pair((.066,yS,zS),(1,0,0),3);HOT.append(tube(np.stack([np.linspace(.072,S0-.002,12),np.full(12,yS),np.full(12,zS)],1),E,44,'exhaustSteel',False,'pipe'))
    # silencer: body rolled from sheet, crimped ends, two pressed bands, dished end caps
    R=.0620;b=[(E,0,0),(E+.0010,.004,.001),(E+.0060,.010,.004),(R-.010,.018,.012),(R+.0020,.022,.0012),(R+.0020,.028,.0012),(R,.030,.0008),(R,.100,.003),(R-.0025,.106,.003),(R-.0025,.120,.003),(R,.126,.003)];L=S0-S1;prof=b+[(r,L-z,q) for r,z,q in b[::-1]];HOT.append(turn(prof,160,'exhaustSteel',4,.02,name='silencer').mul(aim((1,0,0)),(S1,yS,zS)))
    e=np.linspace(S1+.032,S0-.032,100);o.append(weld(np.stack([e,np.full(100,yS+R*math.sin(2.2)),np.full(100,zS+R*math.cos(2.2))],1),.0022,'weld',seed=5));o+=[weld(ringpath(E+.0004,0,120,(x,yS,zS),(1,0,0)),.0030,'weld',closed=True,seed=7+i) for i,x in enumerate((S0+.001,S1-.001))]
    # up over the axle, then down and out under the rail where it is highest, just behind the wheel, and back between rail and skirt: nothing of it lower than the skirt (.63)
    tail=[(S1+.004,yS,zS),(-.660,yS,.3440),(-.835,.6420,.3520),(-1.085,.7620,.3455),(-1.460,.7640,.3455),(-1.640,.6490,.3720),(-1.800,.6490,.5400),(-1.950,.6550,.5490),(-2.268,.6605,.5500)];TL=[bend(tail,.12,.0045)];HOT.append(tube(TL[0],E,56,'exhaustSteel',False,'pipe'))
    HOT+=flange_pair((-.612,yS,zS),(1,0,0),11);X=TL[0]
    def at(x):i=int(np.argmin(np.abs(X[:,0]-x)));return X[i],nrm(X[min(i+2,len(X)-1)]-X[max(i-2,0)])
    for x in(-.93,-1.335):p,d=at(x);o+=uclamp(p,d,.3 if x>-1 else -.4)
    # the tip: a wider pipe, its end rolled over, inside dark
    p,d=at(-2.225);q=np.array([-2.312,.6630,.5502]);d=nrm(q-p);HOT.append(turn([(E+.0006,.0,.0004),(E+.0024,.0,.0006),(E+.0070,.022,.010),(E+.0075,.086,.002),(E+.0060,.0905,.0022),(E+.0035,.087,.0015),(E+.0032,.030,.0),(E-.006,.028,0)],96,'exhaustTail',5,name='tip').mul(aim(d),p))
    k=int(np.searchsorted(np.r_[0,np.cumsum(np.linalg.norm(np.diff(X[::-1],axis=0),axis=1))],.16));Y=X[-k:];e=nrm(Y[-1]-Y[-3]);o+=[tube(Y,E-.0016,44,'exhaustDark',False,'pipe').flip(),disk(E+.0001,0,1,64,'exhaustSteel',E-.0017).mul(aim(e),Y[-1]+e*.0001),disk(E,0,1,44,'exhaustDark').mul(aim(nrm(Y[2]-Y[0])),Y[1])]      # one looks a hand's breadth into the pipe
    # hangers: a rod on the pipe, a rubber loop, a hook on the frame
    for x,up in((-.665,(0,.002,.070)),(-1.19,(0,-.002,.047)),(-2.205,(0,.052,-.028))):
        p,d=at(x);u=np.array(up,float);a=p+nrm(np.cross(d,np.cross(u,d)))*E;m=p+u;v=np.array([0,1.,0]);o+=[tube(smooth([a-d*.018,a,a+(m-a)*.6,m,m+d*.020],.004),.0048,16,'zinc',name='hanger'),weld(np.stack([a-d*.016,a+d*.004,a+d*.010]),.0036,'weld',seed=int(-x*100))]
        k=cast(lambda P:fs(fs(slab(np.maximum(np.abs(P[:,0])-.011+np.maximum(np.abs(P[:,1])-.012,0)*.0,L2(np.maximum(np.abs(P[:,1])-.016,0),P[:,0])-.0150) if False else L2(np.maximum(np.abs(P[:,1])-.016,0),P[:,0])-.0150,P[:,2],-.0095,.0095,.003),L2(P[:,1]+.016,P[:,0])-.0048,.001),L2(P[:,1]-.016,P[:,0])-.0048,.001),(-.018,-.034,-.012),(.018,.034,.012),.0013,.0001,'rubberPart','hanger',most=3000,quiet=True);o.append(k.mul(aim(d,(0,1,0)),m+v*.016+d*.010));h=m+v*.032;o.append(tube(smooth([h+d*.022,h-d*.004,h-d*.012+v*.010,h-d*.012+v*(.040)],.004),.0048,16,'zinc',name='hanger'))
    o+=[box_between((-2.217,.7060,.4880),(-2.217,.7060,.5290),.030,.007,.002,name='hanger')]
    WARM[:]=[((x,yS,zS),(1,0,0),k) for x,k in((S0+.001,2.9),(S1-.001,2.7),(.076,3.2),(.056,2.6),(-.602,2.5),(-.622,2.5),(.118,3.0))]+[(at(x)[0],at(x)[1],k) for x,k in((-1.19,1.0),)]
    for q in HOT:
        if q.mat=='exhaustSteel' and q.V[:,0].max()<-.62:q.mat='exhaustTail'
    WET[:]=[(S1+.010,.012),(S0-.010,.010),(S1+.103,.014),(S0-.103,.010),(S1+.060,.03)];o+=[r for q in HOT for r in(tempered(q,.0036 if q.name=='silencer' else .0040) if q.mat in('exhaustSteel','exhaustTail') else [q])]
    print(f'  exhaust {time.time()-t0:.0f} s')
    # ---- tank
    a0,a1,b0,b1,z0,z1=-.700,-.320,.505,.690,-.390,-.036;c=((a0+a1)/2,(b0+b1)/2,(z0+z1)/2)
    def tk(P):
        x,y,z=P.T;d=box(P,c,((a1-a0)/2,(b1-b0)/2,(z1-z0)/2),.032);g=np.minimum.reduce([np.abs(x-q)-.016 for q in(-.625,-.395)]);rib=fi(np.abs((x+.51+.0225)%.045-.0225)-.0085,np.maximum(np.abs(x+.51)-.085,np.abs(z-c[2])-.150),.004);d=fs(d,np.maximum(rib,-d-.005),.003)      # pressed grooves
        d=fs(d,np.maximum(g,-d-.0035),.002);return d
    o.append(cast(tk,(a0-.012,b0-.004,z0-.012),(a1+.012,b1+.004,z1+.012),.0032,.00025,'tankBlack','tank',far=.04))
    o.append(plate([(a0-.0085,-z1-.0085,.040),(a1+.0085,-z1-.0085,.040),(a1+.0085,-z0+.0085,.040),(a0-.0085,-z0+.0085,.040)],.0036,(),.0009,'tankBlack',4,'tank',.05,.008).mul(np.array([[1,0,0],[0,0,1.],[0,-1,0]]),(0,.6057,0)))                 # the seam round the middle, rolled together
    o.append(bead(*(lambda L:(np.c_[L[:,0],np.full(len(L),.6093),-L[:,1]],(0,1,0)))(fillet([(a0-.0040,-z1-.0040,.036),(a1+.0040,-z1-.0040,.036),(a1+.0040,-z0+.0040,.036),(a0-.0040,-z0+.0040,.036)],True,10,.004)[0]),.0022,.0004,'tankBlack',3,'tank',.0026))
    for x in(-.625,-.395):
        O=[(z0-.0002,b1+.026,.004),(z0-.0002,b0-.0002,.033),(z1+.0002,b0-.0002,.033),(z1+.0002,b1+.026,.004)];L,M=fillet(O,False,8,.02);Y=np.c_[np.full(len(L),x),L[:,1],L[:,0]];Y=Y[np.r_[True,np.linalg.norm(np.diff(Y,axis=0),axis=1)>1e-6]];o.append(sweep(Y,rsec(.028,.0022,.0008,2),'zinc',(1,0,0),True,name='strap'))
        for z,s in((z0,-1),(z1,1)):o+=[box_between((x,b1+.014,z+s*.004),(x,b1+.030,z+s*.004),.034,.012,.003,m='zinc',name='strap'),place(hexbolt(.008,'zinc',True,out=.012),(x,b1+.014,z+s*.004),(0,-1,0),rng=rg)]
    o.extend(sheet('tankskid','skidSteel',[(a0+.012,z0+.010,.02),(a1-.012,z0+.010,.02),(a1-.012,z1-.010,.02),(a0+.012,z1-.010,.02)],lambda x,z:.4935-.0030*sm(1-(np.abs((z-c[2]+.030)%.060-.030)-.005)/.008)*sm((.152-np.abs(x-c[0]))/.014),.0050,(a0,.484,z0),(a1,.504,z1),holes=[(c[0]+i*.15,c[2]+j*.150,.0075) for i in(-1,1) for j in(-1,1)]))
    for i in(-1,1):
        for j in(-1,1):o.append(place(hexbolt(.010,'zinc',True),(c[0]+i*.165,.4920,c[2]+j*.172),(0,-1,0),rng=rg))
    o+=[tube(smooth([(-.56,.640,-.380),(-.562,.650,-.415),(-.575,.688,-.470),(-.600,.6945,-.530),(-.625,.6945,-.620),(-.635,.6945,-.700)],.006),.0175,28,'hose',True,'filler'),turn([(.0178,-.004,.0006),(.0200,-.004,.0008),(.0200,.005,.0008),(.0178,.005,.0006)],40,'zinc',2,closed=True,name='filler').mul(aim(nrm(np.array([-.004,.02,-.05]))),(-.5615,.6475,-.408)),tube(smooth([(-.42,.688,-.12),(-.41,.702,-.13),(-.36,.704,-.22),(-.30,.690,-.36),(-.27,.640,-.478)],.006),.0050,16,'hose',True,'hose')]
    print(f'  tank {time.time()-t0:.0f} s')
    # ---- skid plates under transfer case and gearbox: pressed beads, holes to drain, countersunk by hand and scraped
    groove=lambda q,w=.0055:sm(1-(np.abs(q)-w)/.0072)
    def plate_low(n,x0,x1,z0,z1,up0,up1,xs):
        yh=lambda x,z:.5800+np.maximum(x-x1+.055,0)*up1+np.maximum(x0+.055-x,0)*up0-.0040*np.maximum.reduce([groove(z-q) for q in np.linspace(z0+.06,z1-.06,4)])*sm((np.minimum(x-x0,x1-x)-.083)/.014)
        h=[(x,z,.0065) for x in xs for z in(z0+.022,z1-.022)];dr=[(x,(z0+z1)/2+s*(z1-z0)*.0,.016) for x in np.linspace(x0+(.115 if x1-x0<.5 else .16),x1-(.115 if x1-x0<.5 else .16),3) for s in(0,)];o.extend(sheet(n,'skidSteel',[(x0,z0+.02,.012),(x0+.02,z0,.012),(x1-.05,z0,.02),(x1,z0+.05,.02),(x1,z1-.05,.02),(x1-.05,z1,.02),(x0+.02,z1,.012),(x0,z1-.02,.012)],yh,.0045,(x0-.004,.568,z0-.004),(x1+.004,.612,z1+.004),lips=dr,most=44000))
        for x,z,_ in h:o.append(place(hexbolt(.010,'zinc',True),(x,float(yh(np.array([x]),np.array([z]))[0])-.0022,z),(0,-1,0),rng=rg))
    plate_low('skidcase',-.262,.150,-.195,.262,.10,0,(-.225,.118));plate_low('skidbox',.345,1.190,-.222,.162,0,.30,(.385,.76,1.110))
    # what holds them: brackets to the cross members and to the gearbox
    for x,z0,z1,y1 in((.395,-.205,.145,.700),(1.110,-.205,.145,.690)):
        for z in(z0,z1):o.append(tube(bend([(x,.5835,z),(x,.640,z),(x,y1,z*.42)],.03,.01),.0105,24,'frameBlack',True,'skidleg'))
    for z in(-.173,.240):o.append(box_between((.118,.5835,z),(.172,.5850,z),.006,.040,.002,name='skidleg'))
    for z in(-.165,.232):o.append(box_between((-.225,.5835,z),(-.275,.5650,z),.006,.040,.002,name='skidleg'))
    # ---- in front, under the bumper: a sloping plate with round holes and our name pressed into it
    import tyre
    L=[];w=0;size=.070;rl=.0056
    for ch in 'NOIZY':S=[np.array(p,float)*size/6 for p in tyre.FONT[ch]];L.append((S,w));w+=max(q[:,0].max() for q in S)+.030
    w-=.030
    def name_d(x,z):
        u=-z+w/2;v=(x-2.275)*1.044+size/2;d=np.full(x.shape,.05)
        k=(np.abs(z)<w/2+.02)&(np.abs(x-2.275)<.06)
        if k.any():q_=np.stack([tyre.seg2(u[k]-q,v[k],p) for S,q in L for p in S]);m_=q_.min(0);d[k]=m_-.0011*np.log(np.exp(-(q_-m_)/.0011).sum(0))-rl+.0004     # where two strokes meet the press leaves a soft valley, no crease
        return d
    yh=lambda x,z:.5780+(x-1.995)*.300-.0045*np.maximum.reduce([groove(z-q) for q in(-.285,-.205,.205,.285)])*sm((np.minimum(x-1.995,2.400-x)-.053)/.016)-.0040*sm(1-(name_d(x,z)+.0010)/.0056)*(np.abs(z)<.19)
    o.extend(sheet('skidfront','skidSteel',[(1.995,-.290,.03),(2.060,-.345,.05),(2.400,-.362,.02),(2.400,.362,.02),(2.060,.345,.05),(1.995,.290,.03)],yh,.0050,(1.990,.560,-.368),(2.405,.716,.368),.0021,110000,lips=[(2.085,q,.0200) for q in(-.135,-.045,.045,.135)],least=.0008))
    sl=nrm(np.array([1,.300,0]));dn=nrm(np.cross(sl,[0,0,1.]))*-1;dn=dn if dn[1]<0 else -dn
    for x_ in(2.040,2.215,2.370):
        for s in(1,-1):z=s*(.255 if x_<2.05 else .326);y=float(yh(np.array([x_]),np.array([z]))[0]);o.append(place(hexbolt(.012,'zinc',True),(x_,y-.0024,z),dn,rng=rg));o.append(box_between((x_,y+(.0085 if x_<2.3 else .0110),z),(x_,.672 if x_<2.3 else .668,z*(1.02 if x_>2.05 else 1.30)),.045,.006,.002,name='skidleg')) if x_<2.3 else o.append(box_between((x_-.004,y+.0110,z),(2.296,.700,s*(rail_in(2.296)-.0030)),.040,.006,.002,name='skidleg'))
    print(f'  skids {time.time()-t0:.0f} s')
    # ---- heat shields: thin embossed foil over the silencer and along the pipe
    def foil(x0,x1,r,a0,a1,yc,zc_):
        nx=int((x1-x0)/.0045);na=int(r*(a1-a0)/.0045);X,A=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(a0,a1,na),indexing='ij');b=.0011*np.sin(X/.0062*1.)*np.sin(A*r/.0062);edge=np.minimum(np.minimum(X-x0,x1-X),np.minimum(A-a0,a1-A)*r);b=b*np.clip(edge/.012-.6,0,1)+.0014*np.exp(-((edge-.006)/.0022)**2);R=r+b;V=np.stack([X,yc+R*np.sin(A),zc_+R*np.cos(A)],-1).reshape(-1,3);i,j=np.meshgrid(np.arange(nx-1),np.arange(na-1),indexing='ij');p=(i*na+j).ravel();I=np.r_[np.c_[p,p+1,p+na+1],np.c_[p,p+na+1,p+na]];uv=np.stack([X,A*r],-1).reshape(-1,2);q=Piece(V,I,None,'foil',uv,'shield');q=q if (q.N*(V-np.array([0,yc,zc_]))*[0,1,1]).sum(1).mean()>0 else q.flip();k=q.flip();k.V=k.V-q.N*.0008;return [q,k]
    o+=foil(S1+.025,S0-.015,.0725,.35,PI-.35,yS,zS)
    for x in(S1+.065,S0-.055):
        for s in(1,-1):q=PI/2+s*1.0;o.append(place(hexbolt(.006,'zinc',True),(x,yS+(.0737)*math.sin(q),zS+(.0737)*math.cos(q)),(0,math.sin(q),math.cos(q)),rng=rg)) 
    # ---- brake and fuel lines along the left rail, clipped; the loom along the right one
    up_=lambda x,Q,w=.120:np.maximum.reduce([sm((w-np.abs(x-q))/.040) for q in Q])
    xs=np.arange(-.78,1.22,.01);zz=lambda x,k:-(np.vectorize(rail_in)(x)-.0072);hop=lambda x,k=0:.064*up_(x,(-.45,.62))+.030*up_(x,(.21,),.085)-(.0245,.0230,.0190)[k]*up_(x,(-.735,),.075)
    for k,(y,m,r) in enumerate(((.632,'linePipe',.0026),(.620,'lineGreen',.0042),(.606,'lineGreen',.0042))):
        yy=y+np.interp(xs,[.93,1.22],[0,.105])+hop(xs,k);X=np.stack([xs,yy,zz(xs,k)],1);X=X if k==0 else X[xs<1.088];o.append(tube(X,r,14,m,False,'line'))
        if k:                                                              # fuel, there and back: rubber hoses from the lines' ends between exhaust and wheel arch up to the engine
            e=X[-1];dx=-.0145 if k==1 else 0.;ye=1.0180 if k==1 else 1.0010;H=smooth([e+[-.004,0,.0022],e+[.004,.0004,.0024],e+[.012+dx*.4,.007,.010],(1.112+dx,.697 if k==2 else .706,-.408),(1.114+dx,.760,-.392),(1.112+dx,.830,-.350),(1.112+dx,.900,-.285),(1.140+dx*.7,.955+(.008 if k==1 else 0),-.225),(1.185+dx*.2,ye-.007,-.182),(1.200,ye,-.160),(1.200,ye,-.140)],.005)
            o.append(tube(H,.0063,18,'hose',True,'hose'));fer=lambda:turn([(.0040,-.0130,.0006),(.0076,-.0130,.0008),(.0076,.0040,.0008),(.0040,.0040,.0006)],28,'zinc',3,closed=True,name='hose')
            o+=[fer().mul(aim(H[0]-H[1]),e+[.010,.0010,.0026]),fer().mul(aim(H[-1]-H[-2]),H[-1]+[0,0,-.002]),tube(np.array([[1.2,ye,-.142],[1.2,ye,-.122]]),.0040,16,'zinc',True,'hose'),place(hexhead(.0150,.0060,'zinc',name='hose'),(1.2,ye,-.1275),(0,0,-1),.2+k)]
    for x in(-.24,-.03,.38,.84):z=float(zz(np.array([x]),0)[0]);y=.619;o.append(box_between((x,y-(.018 if x<.8 else .0085),z+.0020),(x,y+.034,z+.0020),.010,.012,.003,m='loom',name='lineclip'));o.append(place(hexhead(.010,.004,'zinc'),(x,y+.028,z+.0080),(0,0,1),.2))
    # the loom: along the inner face of the right rail, over its upper edge where a bracket stands in the way
    xs=np.arange(-1.18,1.9,.01);wob=.0025*np.sin(xs*9)+.0015*np.sin(xs*21+1);ramp=lambda q,w,k=.075:np.clip((w-np.abs(xs-q))/k,0,1);top=np.maximum.reduce([ramp(-.735,.150),ramp(-.45,.155),ramp(.62,.155),ramp(.21,.155),ramp(1.597,.215)])
    up1,ov=sm(top*1.9),sm(top*1.9-.9);X=np.stack([xs,np.array([ytop(x) for x in xs])-.024+up1*.0338+wob*(1-up1),np.vectorize(rail_in)(xs)-.0108+ov*(.0228+.016*ramp(1.545,.165)**.5)],1);X=np.r_[[(-1.225,.8300,X[0,2]-.004),(-1.212,.806,X[0,2]-.001)],X];k=np.ones(3)/3
    for c in(1,2):X[3:-1,c]=np.convolve(X[2:,c],k,'valid')
    X=smooth(X[np.r_[0,1,np.arange(3,len(X),2)]],.006);o.append(turn([(.0080,-.003,.0008),(.0150,-.003,.0012),(.0150,.002,.0012),(.0080,.004,.0010)],32,'rubberPart',3,closed=True,name='tie').mul(aim((0,1,0)),(X[0,0],.8255,X[0,2])))
    o.append(tube(X,.0078,16,'loom',True,'loom'))
    for x in np.arange(-1.12,1.9,.24):i=int(np.argmin(np.abs(X[:,0]-x)));o.append(turn([(.0076,-.0022,0),(.0092,-.0022,.0006),(.0092,.0022,.0006),(.0076,.0022,0)],24,'tankBlack',2,name='tie').mul(aim(X[i+1]-X[i-1]),X[i]))
    # brake hose ends on the body: front on the towers' rear legs, rear under the floor; hard lines to them
    h=plan.HOSEF['b']
    for s in(1,-1):
        p=h*[1,1,s];o+=[plate([(-.016,-.018,.006),(.032,-.020,.003),(.032,.020,.003),(-.016,.018,.006)],.0035,[ring2(0,0,.0068,24)],.0008,'frameBlack',2,'bracket').mul(np.array([[1,0,0],[0,0,-1.],[0,1,0]]) if False else np.array([[1,0,0],[0,0,1.],[0,-1,0]]) if s>0 else np.array([[-1.,0,0],[0,0,1.],[0,1,0]]),p),place(hexhead(.014,.012,'zinc'),p+np.array([0,.0035,0]),(0,1,0),.2)];r=[p+np.array([0,.012,0]),p+np.array([0,.032,0]),p+np.array([-.004,.046,-s*.030]),(1.312,.890,s*.372),(1.308,.835,s*.345)]+([(1.250,.800,-.342),(1.215,.742,-.376)] if s<0 else [(1.262,.806,float(rail_in(1.262))-.0290),(1.190,.746,float(rail_in(1.19))-.0180),(1.08,.680,float(rail_in(1.08))-.0075),(.98,.626,float(rail_in(.98))-.0070)]);o.append(line(r,.012,m='linePipe'))
    p=plan.HOSER['b'];o+=[plate([(-.018,-.014,.003),(.018,-.014,.003),(.018,.014,.003),(-.018,.014,.003)],.0035,[ring2(0,0,.0068,24)],.0008,'frameBlack',2,'bracket').mul(np.array([[1,0,0],[0,0,1.],[0,-1,0]]),p+np.array([0,.0050,0])),plate([(-.018,0,.002),(.018,0,.002),(.018,.028,.002),(-.018,.028,.002)],.0035,(),.0008,'frameBlack',2,'bracket').at(p+np.array([0,.004,.012])),place(hexhead(.014,.010,'zinc'),p+np.array([0,.006,0]),(0,1,0),.2),line([p+np.array([0,.014,0]),p+np.array([.0,.022,0]),p+np.array([.040,.000,-.03]),(-1.020,.768,.040),(-1.020,.766,-.300),(-1.020,.766,-.400)]+[(x,ytop(x)-.034+(.0117 if x>-.79 else .0060 if x>-.81 else 0),-(rail_in(x)-.0068)) for x in(-.975,-.92,-.86,-.80,-.78)],.018,m='linePipe')]
    o=tidy(o,'pipes');save('frame_pipes',o);print(f'pipes: {sum(p.nt for p in o):,} triangles, {time.time()-t0:.0f} s')
# ---------------------------------------------------------------- floor pan and wheel arches
_T=np.array([(-1.10,.842),(-.95,.807),(-.8,.819),(-.7,.840),(-.6,.863),(-.5,.879),(-.4,.887),(-.3,.923),(-.2,.962),(-.1,.974),(0,.993),(.1,1.018),(.2,1.032),(.3,1.035),(.4,1.045),(.5,1.058),(.6,1.070),(.7,1.079),(.8,1.082),(.9,1.090),(1.06,1.105)])
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def pan_y(x,z):
    """underside of the floor (its inside is the body's), before the pressed beads"""
    az=np.abs(z);b=.842-.100*sm((x+1.110)/.185)+.243*np.clip((x-.700)/.330,0,1)**1.15;tu=np.interp(x,_T[:,0],_T[:,1]);wt=np.interp(x,[-1.0,-.25,.0,.55,.7],[.070,.075,.150,.150,.200]);wb=np.interp(x,[-1.0,-.4,0,.55,.7],[.170,.190,.270,.265,.310]);y=np.maximum(b,b+(tu-b)*sm((wb-az)/(wb-wt)));y=np.where(x<-1.10,b,y);return y-.016
_c2=lambda f,P:f(np.asarray(P).astype(f32)).astype(float)
def shells():
    t0=time.time();o=[];h=.005;xs=np.arange(-2.405,1.046,h);zs=np.arange(-.765,.7651,h)
    def Y(x,z):
        y=pan_y(x,z);az=np.abs(z);bd=lambda q,w,s:np.clip(1-(np.abs(q)-w)/s,0,1);b=0
        flat=np.clip((az-.30)/.02,0,1)*np.clip((.70-az)/.02,0,1)
        for q in np.arange(-.556,.66,.128):b=np.maximum(b,bd(x-q,.010,.010)*flat)                                                  # beads across, both sides of the tunnel
        rf=np.clip((az+0*x-.03)/.02,0,1)*np.clip((.47-az)/.02,0,1)*0+np.clip((.72-az)/.02,0,1)
        for q in np.arange(-.66,.67,.11):b=np.maximum(b,bd(z-q,.009,.010)*np.clip((x+2.34)/.03,0,1)*np.clip((-1.16-x)/.03,0,1))       # beads along, at the back
        pk=np.maximum.reduce([sm((.080-np.abs(x-q))/.014) for q in SLIDER])*sm((az-.572)/.018)                                              # raised where a leg of the side bars goes through
        y=y-b*.0060*(1-pk);y=y-.050*sm((az-.728)/.030)*(1-pk)+.042*pk;
        y=y+.0150*sm((.070-np.abs(x+.735))/.022)*sm((.33-az)/.05)+.0135*sm((.125-np.abs(x+.025))/.02)*sm((.070-np.abs(z-.255))/.02)     # pressed pockets over the cross tube and the transfer case
        for a,c in((-.45,.38),(.35,-.42),(.35,.42),(-.02,.52),(-2.0,.0),(-1.55,.25),(-.62,-.60)):q=np.hypot(x-a,z-c);y=y-.0035*np.clip((.034-q)/.004,0,1)+.0060*np.clip((.024-q)/.003,0,1)       # drain plugs in their dents
        return y
    X,Z=np.meshgrid(xs,zs,indexing='ij');YY=Y(X,Z);V=np.stack([X,YY,Z],-1).reshape(-1,3);m=len(zs);i,j=np.meshgrid(np.arange(len(xs)-1),np.arange(m-1),indexing='ij');p=(i*m+j).ravel();I=np.r_[np.c_[p,p+m,p+m+1],np.c_[p,p+m+1,p+1]]                      # seen from below
    c=V[I].mean(1);ar=np.abs(c[:,0]-XR)<.545;I=I[~(ar&(np.abs(c[:,2])>np.where(np.abs(c[:,0]-XR)<.316,.4600,.4975)))];c=V[I].mean(1);I=I[~((c[:,0]<-2.332)&(np.abs(np.abs(c[:,2])-.465)<.0275))];g=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]);I=I if g[:,1].mean()<0 else I[:,::-1]
    u,q=np.unique(I.ravel(),return_inverse=True);V=V[u];I=q.reshape(-1,3);A,T=thin(V,I,.16);e=1e-4;fx=(Y(A[:,0]+e,A[:,2])-Y(A[:,0]-e,A[:,2]))/(2*e);fz=(Y(A[:,0],A[:,2]+e)-Y(A[:,0],A[:,2]-e))/(2*e);N=nrm(np.stack([fx,-np.ones(len(A)),fz],1));A,T,N=split(A,T,.06,(N,));fl=Piece(A,T,nrm(N),'underSeal',A[:,[0,2]],'floor');o.append(fl);e_=np.abs(A[T].mean(1)[:,2])>.718;bk=Piece(A-nrm(N)*.0016,T[e_][:,::-1],-nrm(N),'underSeal',A[:,[0,2]],'floor');o.append(bk);print(f'  floor {len(T):,} triangles {time.time()-t0:.0f} s')
    # arches: the skin round the room the wheel needs, a turret in it for spring and shock. Its outer end follows the lip of the body's flare 4 mm outside it and ends 11 mm behind the lip's inner edge
    A=np.radians(np.r_[14,18,np.arange(22,91,4)]);LR=np.array([.5130,.5145,.5261,.5427,.5632,.5867,.6105,.6319,.6488,.6599,.6653,.6658,.6626,.6570,.6501,.6429,.6363,.6309,.6272,.6258]);Q=smooth(np.stack([np.r_[A,PI-A[-2::-1]],np.r_[LR,LR[-2::-1]],0*np.r_[A,A[1:]]],1),.012)
    ZL={True:[.818,.818,.830,.852,.882,.894,.893,.892,.890,.887,.881,.875,.878,.866,.866],False:[.866,.871,.880,.876,.885,.889,.892,.893,.893,.890,.880,.867,.853,.842,.839]};ZA=np.radians([14,24,36,50,60,72,82,90,100,114,126,138,148,158,166])
    lip=lambda q:np.interp(q,Q[:,0],Q[:,1]).astype(f32);zlip=lambda q,front:np.interp(q,ZA,ZL[front]).astype(f32)
    def room(front):
        x0=XF if front else XR
        def f(P):
            x,y,z=P.T;q=np.arctan2(np.maximum(y,.60)-.457,x-x0);s=(L2(x-x0,y-.457)-lip(q)-.0040-.020*sm((zlip(q,front)-.014-z)/.060))*.94;low=np.abs(x-x0)-(.4905+.020*sm((.80-z)/.06));s=np.where(y<.60,low,s)
            if front:d=fi(s,.430-z,.030)
            else:d=fi(s,.553-z,.024);d=fu(d,fi(np.maximum(s,y-.880),.503-z,.012),.012)
            c=((1.560,1.0,.522),(.302,.236,.1160)) if front else ((-1.360,.98,.560),(.316,.184,.0980));t=box(P,c[0],c[1],.045 if front else .035);d=fu(d,t,.022)
            if not front:d=fi(d,fu(y-1.0655,.698-z,.010),.010)                                              # the seat above comes down to y 1.072 as far out as z .68
            b=sm(1-(np.abs((q*8/PI+.5)%1-.5)*PI/8*.58-.007)/.012)*sm((z-.705)/.018)*sm((zlip(q,front)-.032-z)/.018);return d+.0036*b                                                 # pressed ribs across
        return f
    def loops(V,I):
        E=np.r_[I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]];_,i,c=np.unique(np.sort(E,1),axis=0,return_index=True,return_counts=True);nx=dict(E[i[c==1]].tolist());out=[]
        while nx:
            a,b=nx.popitem();L=[a]
            while b in nx:L.append(b);b=nx.pop(b)
            out.append(L)
        return out
    for front in(True,False):
        f=room(front);x0=XF if front else XR;y1=1.246 if front else 1.128;yt=np.array([ytop(a) for a in _X])
        def cut(P):
            q=np.arctan2(np.maximum(P[:,1],.60)-.457,P[:,0]-x0);c=np.maximum.reduce([.6765-P[:,1],P[:,2]-zlip(q,front)-.011,np.minimum(np.maximum(.470 if front else .512,np.interp(P[:,0],_X,_Z)+W2+.008)-P[:,2],np.interp(P[:,0],_X,yt)+.0085-P[:,1])])
            if front:c=np.maximum(c,-np.maximum(L2(np.maximum(np.abs(P[:,0]-1.560)-.200,0),np.maximum(P[:,1]-1.075,0))-.035,P[:,2]-.470))                       # where the hoop's legs go through
            return (c if front else np.maximum(c,.043-np.sqrt((P[:,1]-.6525)**2+(P[:,2]-.545)**2)-9*(P[:,0]>-1.7))).astype(f32)                                           # round the rail with air between, at the back round the tail pipe too
        p=cast(f,(x0-.560,.640,.40),(x0+.560,y1,.920),.0042,.0003,'linerBlack','arch',far=.015,cut=lambda P:cut(P)-.012,fine=.0032,grow=1.2)
        V,I=split(p.V,p.I,lambda m:np.clip(np.abs(_c2(cut,m))*1.3,.0060,.04));V=np.r_[p.V,snap(f,V[len(p.V):],.004,2)];V,I=clip(V,I,_c2(cut,V));P=V.astype(f32);N=nrm(np.concatenate([grad(f,P[i:i+200000],1.2e-4) for i in range(0,len(P),200000)]).astype(float))
        for p in sheeted(V,I,N,.0030,'linerBlack','arch',uvbox(V,N)):o+=[p]+mz([p])
        # a rubber edge put on all round
        for L in loops(V,I):
            X=(V+N*.0015)[L]
            if len(X)<12:continue
            l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[X,X[:1]],axis=0),axis=1))];t=np.arange(0,l[-1],.0055);X=np.stack([np.interp(t,l,np.r_[X[:,i],X[:1,i]]) for i in range(3)],1)
            for _ in range(3):X=(np.roll(X,1,0)+2*X+np.roll(X,-1,0))/4
            w=tube(X,.0034,12,'rubberPart',False,'archedge',closed=True);o+=[w]+mz([w])
        # push-in clips that hold it
        for i,a in enumerate(np.linspace(.50,PI-.50,9)):
            for z in(.750,float(zlip(np.array([a]),front)[0])-.020):
                k=float(lip(np.array([a]))[0])+.010;q=snap(f,np.array([[x0+k*math.cos(a+.03*math.sin(i*5+z*90)),.457+k*math.sin(a+.03*math.sin(i*5+z*90)),z]]),.03,8);n=-nrm(grad(f,q.astype(f32),1.2e-4).astype(float))[0];c=turn([(0,.0055,0),(.0060,.0050,.001),(.0095,.0025,.001),(.0100,-.0012,.0006),(.0046,-.0014,0),(.0046,-.0052,.0004),(.0066,-.0062,.0008),(.0030,-.0145,.0010),(0,-.0148,0)][::-1],28,'tankBlack',3,name='archclip').mul(aim(n),q[0]);o+=[c]+mz([c])
    for p in o:                                                              # a dent on each side for the joint in the body's rear flare
        if p.name in('arch','archedge'):x,y,z=p.V.T;p.V[:,2]=z-np.sign(z)*.0150*sm((.050-np.abs(x+1.162))/.030)*sm((y-1.030)/.040)*sm((np.abs(z)-.800)/.070)
    o=tidy(o,'shells');save('frame_shells',o);print(f'shells: {sum(p.nt for p in o):,} triangles, {time.time()-t0:.0f} s')
if __name__=='__main__':
    import tyre,rim;new();tyre.materials();rim.materials();links.materials();axles.materials();materials()
    for w in(sys.argv[1:] or ['steel','drive','engine','pipes','shells']):globals()[w]()
