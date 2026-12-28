"""BOTH SOLID AXLES: tubes, differential with its cover, the balls the front wheels steer on, brackets for every link, spring and shock, pads for the bump stops,
   brake lines, breathers. Axle frame: middle of the axle, z across, x forward."""
from kit import *
import plan,links
def materials():
    [mat(n,'paint',c,rough=r,spec=.40,bump=dict(type='cast',size=.0018,depth=d)) for n,c,r,d in(('axleBlack',(.0215,.0212,.0215),.56,.00005),('axleDull',(.030,.0290,.0280),.64,.00006),('axleGrey',(.043,.0405,.0375),.72,.00007))]          # thin paint from a can, gone grey
    mat('diffCast','metal',(.040,.040,.042),metal=.1,rough=.55,bump=dict(type='cast',size=.0017,depth=.00014));mat('coverGrey','metal',(.20,.20,.205),rough=.42,bump=dict(type='cast',size=.0013,depth=.00006));mat('redRing','paint',(.42,.020,.012),rough=.35,coat=.4,coatRough=.15);mat('coverRed','paint',(.36,.0190,.0115),rough=.40,coat=.30,coatRough=.22,bump=dict(type='cast',size=.0013,depth=.00006))
    mat('linePipe','metal',(.30,.31,.30),rough=.34);mat('plug','metal',(.33,.32,.30),rough=.4)
TR=.0450                                                                # the axle tube's radius
def hull(cs,n=20):
    """the outline round several circles (x, y, r), as a rubber band would lie"""
    P=np.concatenate([ring2(x,y,r,4*n) for x,y,r in cs]);i=np.lexsort((P[:,1],P[:,0]));P=P[i]
    def half(P):
        H=[]
        for p in P:
            while len(H)>1 and (H[-1][0]-H[-2][0])*(p[1]-H[-2][1])-(H[-1][1]-H[-2][1])*(p[0]-H[-2][0])<=1e-12:H.pop()
            H.append(p)
        return H
    a,b=half(P),half(P[::-1]);L=np.array(a[:-1]+b[:-1]);out=[L[0]]
    for p in L[1:]:
        if np.linalg.norm(p-out[-1])>4e-4:out.append(p)
    L=np.array(out);Q=[]                                                # long straight sides get points in between
    for p,q in zip(L,np.roll(L,-1,0)):k=max(1,int(np.linalg.norm(q-p)/.02));Q+=[p+(q-p)*i/k for i in range(k)]
    return np.array(Q)
def inhull(H,p):return bool(inpoly(np.asarray(p,float)[None],H)[0])
def tang(c0,r0,c1,r1,side,ins=.0045,u0=.0,u1=.62):
    """the straight side of the band round two circles, moved in by 'ins': its two ends (from u0 to u1 of the way)"""
    a,b=np.array(c0,float),np.array(c1,float);d=b-a;D=np.linalg.norm(d);q=math.atan2(d[1],d[0])+side*math.acos((r0-r1)/D);n=np.array([math.cos(q),math.sin(q)]);p0,p1=a+n*(r0-ins),b+n*(r1-ins);return tuple(p0+(p1-p0)*u0),tuple(p0+(p1-p0)*u1)
def tubeweld(H,z,side,seed,r=TR,w=.0042,m='axleBlack',c=(0,0),name='bracket'):
    """the seam where a plate standing across the tube meets it: along the tube's round, only where the plate stands out"""
    a=np.linspace(0,TAU,400,endpoint=False);k=np.array([inhull(H,(c[0]+(r+.004)*math.cos(q),c[1]+(r+.004)*math.sin(q))) for q in a]);out=[]
    if k.all():return [weld(np.stack([c[0]+r*np.cos(a[::4]),c[1]+r*np.sin(a[::4]),np.full(100,z)],1),w,m,closed=True,seed=seed,name=name)]
    s=int(np.argmin(k));a=np.roll(a,-s);k=np.roll(k,-s);i=0
    while i<400:
        if k[i]:
            j=i
            while j<400 and k[j]:j+=1
            if j-i>6:q=a[i:j];out.append(weld(np.stack([c[0]+r*np.cos(q),c[1]+r*np.sin(q),np.full(j-i,z)],1),w,m,seed=seed+i,name=name))
            i=j
        else:i+=1
    return out
def bolt_through(c,half,d,rg,axis=(0,0,1),m='zinc',name='bolt'):
    """a bolt through a joint: head on one side, nut with some thread on the other"""
    A=aim(axis);c=np.asarray(c,float);a=A[:,2];return [place(hexbolt(d,m,True),c+a*half,a,rng=rg),place(hexbolt(d,m,True,out=d*.35),c-a*half,-a,rng=rg),rod(c-a*half,c+a*half,d/2,20,m,name=name)]
def clevis(circles,eyes,z,inner,t,rg,holes=(),seed=0,m='axleBlack',web=None,tube_=True,cones=False):
    """two plates across the tube at z-inner and z+inner. circles: what the outline goes round; eyes: [(x, y, bolt)]; web: corner points of a plate that ties the two"""
    H=hull(circles);h=[ring2(x,y,d/2+.0003,28) for x,y,d in eyes]+[ring2(*q,40) for q in holes];o=[]
    for s in(1,-1):
        p=plate(H,t,h,.0008,m,3,'bracket',.03).at((0,0,z+(inner if s>0 else -inner-t)));o.append(p)
        if tube_:o+=tubeweld(H,z+s*(inner+t),s,seed+s*7)+tubeweld(H,z+s*inner,s,seed+s*7+3)
        for q in holes:                                                # a rolled lip round the lightening holes
            zz=z+s*(inner+t);o.append(turn([(q[2]-.0005,-.0006,.0003),(q[2]+.0030,-.0006,.0004),(q[2]+.0030,.0009,.0010),(q[2]-.0005,.0014,.0008)],56,m,3,closed=True,name='bracket').mul(aim((0,0,s)),(q[0],q[1],zz)))
    for x,y,d in eyes:o+=bolt_through((x,y,z),inner+t,d,rg)
    if cones:                                                           # tapered distance pieces up to the ball of the joint
        for x,y,d in eyes:
            for s in(1,-1):o.append(turn([(d/2+.0001,.0120,0),(.0098,.0120,.0004),(.0125,inner-.004,.002),(.0125,inner+.0002,.0002),(d/2+.0001,inner+.0002,0)],40,'zinc',3,name='spacer').mul(aim((0,0,s)),(x,y,z)))
    if web:
        for a,b in web:                                                 # a plate from one side to the other along the line a-b
            a,b=np.array(a),np.array(b);d=nrm(b-a);n_=np.array([-d[1],d[0]]);L=np.linalg.norm(b-a);A=np.array([[d[0],0,n_[0]],[d[1],0,n_[1]],[0,1,0]]);A=A if np.linalg.det(A)>0 else np.array([[d[0],0,-n_[0]],[d[1],0,-n_[1]],[0,1,0]]);o.append(plate([(0,-inner+.0002,.004),(L,-inner+.0002,.004),(L,inner-.0002,.004),(0,inner-.0002,.004)],t*.8,(),.0008,m,3,'bracket').mul(A,(a[0],a[1],z)))
            for s in(1,-1):e=np.linspace(.004,L-.004,24);o.append(weld(np.stack([a[0]+d[0]*e,a[1]+d[1]*e,np.full(24,z+s*(inner-.0004))],1),.0026,m,seed=seed+31+s,name='bracket'))
    return o
def housing():
    """the differential about its own middle: cover to +x, pinion to -x. The tubes come in along z"""
    rg=np.random.default_rng(21);t=.012
    # outline of the cover's flange: seen from the front, a rounded ten-sided plate
    K=[(.118*math.cos(a)*(1 if True else 0),.1180*math.sin(a)) for a in (np.arange(10)+.5)*TAU/10];O=[(z*.93,y,.040) for z,y in K];ol=outline(O,.0008,.05);bp=[( .1055*math.cos(a)*.93,.1055*math.sin(a)) for a in (np.arange(10)+.5)*TAU/10]
    pin=-plan.PINF[0];py=plan.PINF[1]
    def f(P):
        x,y,z=P.T;g=ol(z,y);d=slab(g+.012+np.clip(-x-.01,0,.2)*.42,x,-.090,.036,.022)                                          # the pot
        d=fu(d,ell(P,(-.012,0,.028),(.098,.108,.070)),.012)                                                                          # room for the crown wheel, to one side
        d=fu(d,cyl(P,(-.050,py*.4,0),(-(pin-.062),py,0),.0680,.006,.0440),.022)                                                     # the pinion's nose
        d=fu(d,cyl(P,(-(pin-.080),py,0),(-(pin-.0615),py,0),.0500,.004),.004)                                                       # its seal housing
        d=fu(d,cyl(P,(0,0,-.128),(0,0,.128),.0580,.004),.016)                                                                        # sleeves the tubes are pressed into
        for s in(1,-1):d=fu(d,cyl(P,(0,0,s*.112),(0,0,s*.126),.0625,.003),.003)
        for s in(1,-1):d=fu(d,fi(np.abs(y-s*np.interp(np.abs(z),[0,.13],[.088,.050]).astype(f32)*0-0)-.0045,np.maximum(L2(x*.95,z*.80)-.100,np.maximum(-.13-x,x-.028)),.003),.006)      # a web all round at tube height
        up=fi(np.abs(z)-.0048,np.maximum(np.maximum(-(pin-.070)-x,x+.03),np.abs(y-py*.7)-np.interp(-x,[.03,.10,.20],[.100,.083,.052]).astype(f32)),.003);d=fu(d,up,.006)       # webs over and under the nose
        d=fu(d,slab(g-.0005,x,.0255,.0385,.0022),.005)                                                                               # the flange
        for zz,yy in bp:d=fu(d,cyl(P,(.012,yy,zz),(.034,yy,zz),.0105,.002),.004)                                                    # bosses behind its bolts
        d=fu(d,cyl(P,(-.030,-.085,.040),(-.030,-.114,.040),.0150,.002),.005)                                                        # drain boss
        return fs(d,np.maximum(.0383-x,g-.0022),.0015)                                                                               # room to lift the cover off
    o=[cast(f,(-(pin-.055),-.128,-.134),(.066,.128,.134),.0018,.00011,'diffCast','diff',far=.03,most=90000)]
    # seam where the tubes go in
    for s in(1,-1):o.append(weld(ringpath(TR+.0008,s*.1272,160),.0050,'axleBlack',closed=True,seed=5+s))
    # ring painted red between the housing and its cover
    loop=ol.O if len(ol.O)<400 else ol.O[::2];d=nrm(np.roll(loop,-1,0)-np.roll(loop,1,0));grow=loop+np.stack([d[:,1],-d[:,0]],1)*.0016
    A=np.array([[0,0,1.],[0,1,0],[1,0,0]]);A=A if np.linalg.det(A)>0 else A                                                          # plate x,y,z to z,y,x (mirrored: put right by mul)
    o.append(plate(grow,.0062,(),.0012,'redRing',3,'ring').mul(A,(.0385,0,0)))
    def c(P):
        x,y,z=P.T;g=ol(z,y);r=L2(z*1.07,y);d=slab(g-.0002,x,.0445,.0520,.0018);h=.0470+.0370*np.sqrt(np.maximum(1-(r/.094)**2.6,0))-np.clip(-y-.055,0,.03)*.10
        d=fu(d,fi((x-h)*.80,np.maximum(r-.0915,.046-x),.003),.006)                                                                     # the dome
        ribs=fi(np.abs((z+.0105)%.021-.0105)-.0023,np.maximum((x-h-.0042)*.85,np.maximum(r-.082,.0300-L2(z*1.0,y-.016)) if False else r-.083),.0014);ribs=fi(ribs,-(np.maximum(np.abs(z)-.0465,np.abs(y-.030)-.0155)),.002);d=fu(d,ribs,.0025)      # upright cooling ribs, a clear field for the name
        for zz,yy in bp:d=fu(d,cyl(P,(.046,yy,zz),(.0535,yy,zz),.0112,.0012),.0025);d=fs(d,np.maximum(L2(y-yy,z-zz)-.0098,.0535-x),.0008)
        d=fu(d,cyl(P,(.060,-.028,.050),(.0800,-.028,.050),.0145,.0015),.003)                                                          # filler plug's boss
        return np.maximum(d,.0444-x)
    o.append(cast(c,(.0432,-.128,-.122),(.098,.128,.122),.0010,.00006,'coverRed','cover',far=.03,most=120000))
    for zz,yy in bp:o.append(place(hexbolt(.010,'zinc',False,flange=True),(.0534,yy,zz),(1,0,0),rng=rg))
    o.append(place(hexhead(.017,.007,'plug'),(.0800,-.028,.050),(1,0,0),.3));o.append(place(hexhead(.019,.007,'plug'),(-.030,-.114,.040),(0,-1,0),.8))
    import tyre
    x=0;L=[]
    for ch in 'NOIZY':g,w=tyre.glyph(ch,.0165,.0012,1.);L.append((g,x));x+=w+.0042
    x-=.0042;up=np.array([0,1,0.]);nx=np.array([1.,0,0]);rt=np.cross(up,nx);B=np.stack([rt,up,nx],1)                                      # read from ahead
    for g,q in L:
        yy=.030;k=g.copy(mat='alu',name='badge').mul(B,rt*(q-x/2)+up*(yy-.0082));k.V[:,0]+=.0470+.0370*np.sqrt(1-(np.hypot(k.V[:,2]*1.07,k.V[:,1])/.094)**2.6)-.0002;o.append(k)
    # yoke on the pinion, with its nut and seal
    y=cast(yoke2,(-.024,-.046,-.046),(.0640,.046,.046),.0014,.0001,'jointSteel','yoke',most=9000);o.append(y.mul(Rx(PI/2),(-pin,py,0)));o.append(turn([(.030,-(pin-.0625),0),(.0440,-(pin-.0625),.001),(.0440,-(pin-.0600),.0008),(.030,-(pin-.0600),0)],64,'rubberPart').mul(aim((1,0,0)),(0,py,0)) if False else rod((-(pin-.058),py,0),(-(pin-.066),py,0),.0360,64,'rubberPart',.001))
    return o
def yoke2(P):
    x,y,z=P.T;R=.030;arms=fi(fu(box(P,(.016,0,0),(.034,.0165,.0420),.006),cyl(P,(.030,0,0),(.0630,0,0),R+.004,.002),.010),(L2(x-.004,y)-.0500 if False else np.maximum(-.021-x,0*x-1)),.004);d=fs(arms,np.maximum(np.abs(z)-.0262,x-.030),.006);return fs(d,L2(x,y)-.0128,.001)
def tubes(z0,z1,r=TR):return turn([(0,z0,0),(r,z0,.001),(r,z1,.001),(0,z1,0)],96,'axleBlack',2,.04,name='tube')
def line(pts,rad=.012,r=.0026,m='linePipe'):return tube(bend(pts,rad,.004),r,12,m,name='line')
def clip(p,d,r=.0026):
    """a small clamp that holds a pipe to what it runs along; p on the pipe, d outwards"""
    return [place(cast(lambda P:fuse(.0015,np.maximum(np.abs(L2(P[:,0],P[:,2])-r-.0009)-.0008,np.abs(P[:,1])-.0060),box(P,(.0090,0,-.0028),(.0060,.0060,.0008),.0004)),(-.006,-.007,-.006),(.017,.007,.006),.0008,.0001,'zinc','clip',most=700,quiet=True),p,d,0),place(hexhead(.008,.0035,'zinc'),np.asarray(p)+aim(d)@np.array([.0095,0,-.0020]),d,.2)]
_clip=None
def clips(ps):
    """many of them: made once"""
    global _clip
    if _clip is None:_clip=cast(lambda P:fuse(.0015,np.maximum(np.abs(L2(P[:,0],P[:,2])-.0026-.0009)-.0008,np.abs(P[:,1])-.0060),box(P,(.0090,0,-.0028),(.0060,.0060,.0008),.0004)),(-.006,-.007,-.006),(.017,.007,.006),.0008,.0001,'zinc','clip',most=700,quiet=True)
    o=[]
    for p,d,along in ps:                                              # d outwards, along: the pipe's way
        d=nrm(np.asarray(d,float));y=np.asarray(along,float);y=nrm(y-d*(y@d));x=np.cross(y,d);A=np.stack([x,y,d],1);o+=[_clip.mul(A,p),hexhead(.008,.0035,'zinc').mul(A,np.asarray(p)+A@np.array([.0095,0,-.0020]))]
    return o
def axle(front):
    t0=time.time();rg=np.random.default_rng(31+front);DZ=plan.DIFF_F if front else plan.DIFF_R;o=[];H=housing();S=np.eye(3) if front else Ry(PI);o+=[p.mul(S,(0,0,DZ)) for p in H];ze=.757 if front else .8425
    o+=[tubes(-ze,DZ-.120),tubes(DZ+.120,ze)]
    low,up,coil,shock=(plan.LOWF,plan.UPF,plan.COILF,plan.SHOCKF) if front else (plan.LOWR,plan.UPR,plan.COILR,plan.SHOCKR)
    for s in(1,-1):
        a=low['a'];o+=clevis([(0,0,.043),(a[0],a[1],.0300)],[(a[0],a[1],.016)],s*a[2],.0322,.006,rg,seed=100*s+7,web=[tang((0,0),.043,(a[0],a[1]),.0300,1 if front else -1,u0=.25,u1=.66)])
        c,k=coil['a'],shock['a']
        if front:o+=clevis([(.006,.018,.036),(c[0],c[1],.0250),(k[0],k[1],.0250)],[(c[0],c[1],.014),(k[0],k[1],.014)],s*c[2],.0262,.006,rg,[(.036,.066,.0125)],seed=100*s+17,web=[tang((.006,.018),.036,(k[0],k[1]),.0270,-1,u0=.25,u1=.62)])
        else:o+=clevis([(0,-.014,.0400),(c[0],c[1],.0235),(k[0],k[1],.0235)],[(c[0],c[1],.014),(k[0],k[1],.014)],s*c[2],.0335,.006,rg,[(.066,-.030,.0100),(-.066,-.030,.0100)],seed=100*s+17,web=[tang((0,-.014),.040,(c[0],c[1]),.0250,-1,u0=.15,u1=.60),tang((0,-.014),.040,(k[0],k[1]),.0250,1,u0=.15,u1=.60)])
        # spacers that fill the plates beside the narrower eye of the coilover
        for e_,hw in((c,.0205),(k,.0225)):
            g=(.0262 if front else .0335)-hw
            for q in(1,-1):o.append(turn([(.0072,0,.0003),(.0115,0,.0004),(.0115,g,.0004),(.0072,g,.0003)],32,'zinc',2,closed=True,name='spacer').mul(aim((0,0,q)),(e_[0],e_[1],s*c[2]+q*hw)))
        # the pad the bump stop lands on
        xp,zp=plan.STOPF if front else plan.STOPR;o+=[plate([(-.034,-.0215,.006),(.034,-.0215,.006),(.034,.0215,.006),(-.034,.0215,.006)],.006,(),.0012,'axleBlack',3,'pad').mul(np.array([[1,0,0],[0,0,1],[0,1,0]]),(xp,.0520,s*zp))]
        for q in(1,-1):o.append(plate([(-.030,0,.002),(.030,0,.002),(.022,-.040,.002),(-.022,-.040,.002)],.005,(),.0008,'axleBlack',2,'pad').at((xp,.0523,s*zp+q*.013-.0025)));o.append(weld(np.stack([xp+np.linspace(-.022,.022,20),np.full(20,.0505),np.full(20,s*zp+q*(.0160))],1),.0026,'axleBlack',seed=3,name='pad'))
        if front:
            # the ball, its neck and flange
            z0=.87;b=[(.0440,z0-.1000,0),(.0440,z0-.0620,.006),(.0445,z0-.0560,.0)];n=.0445;an=math.asin(n/.072);arc=[(.072*math.sin(q),z0-.072*math.cos(q)) for q in np.linspace(an,2.10,30)]
            M=np.array([(math.sin(q),-math.cos(q)) for q in np.linspace(an,2.10,30)]);ball=turn((np.array(arc),M),128,'ballChrome',name='ball');neck=turn([(.0440,z0-.1010,0),(.0440,z0-.0600,.004),(.0448,z0-.0555,0)],96,'hubSteel',3,name='ball');end=turn([(arc[-1][0],arc[-1][1],0),(0,arc[-1][1],0)],96,'hubSteel',name='ball')
            fl=turn([(.0445,z0-.1165,0),(.0700,z0-.1165,.0015),(.0700,z0-.1000,.0015),(.0440,z0-.1000,.0)],128,'hubSteel',4,name='ball');co=turn([(TR-.001,z0-.150,0),(TR+.0040,z0-.146,.002),(TR+.0095,z0-.1210,.004),(.0700,z0-.1210,.002),(.0700,z0-.1160,.001),(.040,z0-.1160,0)],96,'axleBlack',4,name='tube')
            G=[ball,neck,end,fl,co,weld(ringpath(TR+.0014,z0-.1492,160),.0036,'axleBlack',closed=True,seed=9)]
            for k in range(8):q=(k+.5)*TAU/8;G.append(place(hexbolt(.010,'zinc',True),(.0590*math.cos(q),.0590*math.sin(q),z0-.1000),(0,0,1),rng=rg) if False else place(hexbolt(.010,'zinc',False),(.0605*math.cos(q),.0605*math.sin(q),z0-.1209),(0,0,-1),rng=rg))
            o+=[p.mul(np.diag([1,1,s])) if s<0 else p for p in G]
    if front:
        a=up[0]['a'];o+=clevis([(a[0],a[1],.0260),(-.030,.050,.034),(-.045,.090,.030)],[(a[0],a[1],.014)],a[2],.0288,.006,rg,cones=True,seed=211,tube_=False,web=[((-.012,.096),(-.045,.140))]) if False else clevis([(a[0],a[1],.0260),(-.040,.070,.036)],[(a[0],a[1],.014)],a[2],.0288,.006,rg,cones=True,seed=211,tube_=False,web=[tang((-.040,.070),.036,(a[0],a[1]),.0260,-1,u0=.20,u1=.62)])
        a=up[1]['a'];o+=clevis([(0,0,.043),(a[0],a[1],.0260)],[(a[0],a[1],.014)],a[2],.0288,.006,rg,cones=True,holes=[(-.034,.082,.0130)],seed=221,web=[tang((0,0),.043,(a[0],a[1]),.0260,-1,u0=.12,u1=.72)])
        # the track bar's bracket: a box of plates in front of the housing, over the tie rod
        a=plan.TRACK['a'];i=.0278;X0,X1=a[0]-i,a[0]+i
        for xx,s in((X0-.006,-1),(X1,1)):
            h=hull([(-a[2],a[1],.0255),(-a[2]+.052,a[1]-.006,.0195)]);p=plate(h,.006,[ring2(-a[2],a[1],.0072,28)],.0008,'axleBlack',3,'bracket').mul(np.array([[0,0,1.],[0,1,0],[-1,0,0]]),(xx,0,0));o.append(p)
        o+=bolt_through(a,i+.006,.014,rg,(1,0,0))
        T1=a[1]+.0260;O1=[(-.030,.020,.006),(.030,-.012,.012),(.062,.018,.02),(.094,.104,.018),(X1+.004,.118,.004),(X1+.004,T1,.005),(.072,T1,.03),(-.005,.080,.02)];O2=[(-.055,.070,.01),(.018,.070,.006),(.040,.127,.012),(X0-.0002,.127,.004),(X0-.0002,T1,.005),(.060,T1,.03),(-.030,.125,.02)]
        for O,z,tw in((O1,a[2]+.0268,True),(O2,a[2]-.0785,False)):
            o.append(plate(O,.006,[ring2(*((.052,.080,.0150,40) if tw else (.070,.1505,.0125,40)))],.0008,'axleBlack',3,'bracket').at((0,0,z)))
            if tw:L=fillet(O,True,5)[0];o+=tubeweld(L,z+.006,1,41)+tubeweld(L,z,1,43)
        o.append(plate([(.071,.0660,.002),(X1+.0055,.0660,.002),(X1+.0055,.1082,.002),(.071,.1082,.002)],.005,(),.0008,'axleBlack',3,'bracket').mul(np.array([[1,0,0],[0,0,1.],[0,1,0]]),(0,a[1]+.0256,a[2]-.0787)))
        for zz in(a[2]+.0268,):e=np.linspace(.076,X1,40);o.append(weld(np.stack([e,np.full(40,a[1]+.0256),np.full(40,zz)],1),.0028,'axleBlack',seed=int(zz*1e3),name='bracket'))
        # brake lines are on the knuckles; a breather on top
        o+=[place(hexhead(.014,.010,'zinc'),(-.02,.0445,-.12),(0,1,0),.2),tube(smooth([(-.02,.052,-.12),(-.022,.075,-.12),(-.040,.088,-.125),(-.066,.070,-.17),(-.0560,.040,-.215),(-.0530,.020,-.30)],.004),.0050,14,'hose',name='hose')]
    else:
        for a in(up[0]['a'],up[1]['a']):
            top=hull([(a[0],a[1],.0260),(.030,.060,.040)]);o+=clevis([(a[0],a[1],.0260),(.020,.030,.046)],[(a[0],a[1],.014)],a[2],.0288 if a[2]>.1 else .0370,.006,rg,cones=True,holes=[(.045,.090,.0120)],seed=231+int(a[2]*100),tube_=a[2]<.05,web=[tang((.020,.030),.046,(a[0],a[1]),.0260,1,u0=.30,u1=.72)])
        # brake lines from the tee along the tubes to both calipers, a breather
        T=np.array([.055,.062,.05]);o+=[cast(lambda P:fuse(.0025,box(P,(0,-.004,0),(.0085,.0095,.0110),.002),cyl(P,(0,-.006,-.020),(0,-.006,.020),.0062,.001)),(-.011,-.016,-.022),(.011,.008,.022),.0011,.0001,'brass','tee',most=1500,quiet=True).at(T-np.array([0,.0065,0])),plate([(-.014,-.012,.003),(.014,-.012,.003),(.014,.030,.003),(-.014,.030,.003)],.004,(),.0008,'axleBlack',2,'bracket').at((.0530,.018,.047))]
        for s in(1,-1):
            y=T[1]-.0125;P=[(T[0],y,T[2]+.018),(T[0],y,T[2]+.040),(.030,.1010,T[2]+.052)] if s>0 else [(T[0],y,T[2]-.018),(T[0]+.001,y-.012,.0290),(.0565,.008,.0290),(.0345,-.0345,.0280),(.0345,-.0345,-.080),(.020,TR+.0010,-.125)]
            if s>0:P+=[(-.004,.1105,plan.DIFF_R),(-.004,.1010,plan.DIFF_R+.085),(.018,.0640,plan.DIFF_R+.116),(.018,TR-.0010,plan.DIFF_R+.150)]
            e=plan.HOSEF['a'];zz=s*(.87-.105);P+=[(.018,TR-.0010,s*.52),(.018,TR-.0010,s*.690),(-.030,.095,s*.745),(e[0],e[1]-.030,zz),(e[0],e[1],s*(.87-.1000))];o.append(line(P,.018));o+=clips([((.018,TR-.0010,s*q),(.37,.93,0),(0,0,1)) for q in(.365,.665)])
        o+=[place(hexhead(.014,.010,'zinc'),(-.02,.0445,-.16),(0,1,0),.2),tube(smooth([(-.02,.052,-.16),(-.018,.075,-.16),(.004,.088,-.15),(.030,.078,-.12),(.0440,.050,-.10),(.050,.020,-.10)],.004),.0050,14,'hose',name='hose')]
    n='axleF' if front else 'axleR';save(n,tidy(o,n));print(f'{n}: {sum(p.nt for p in o):,} triangles, {time.time()-t0:.0f} s');return o
if __name__=='__main__':
    import tyre,rim;new();tyre.materials();rim.materials();links.materials();materials()
    for w in(sys.argv[1:] or ['F','R']):axle(w=='F')
