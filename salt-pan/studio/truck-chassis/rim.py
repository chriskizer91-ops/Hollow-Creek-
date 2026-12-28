"""WHEEL: rim (beadlock, cast centre, hub, cap, nuts, valve, weights), disc, and the caliper with the steering knuckle it sits on.
   About the wheel's own centre, axle along z, outside at +z."""
from kit import *
import tyre,plan
from skin import cutby
def valvecap():
    """the black cap on the valve, with the shallow ribs the fingers hold"""
    p=turn([(.0036,.0290,0),(.0049,.0290,.0004),(.0050,.0335,.002),(.0050,.0385,.0008),(.0041,.0412,.0011),(.0012,.0412,.0004),(0,.0409)],144,'rubberPart',4,.0022,name='valvecap');r=np.hypot(p.V[:,0],p.V[:,1]);a=np.arctan2(p.V[:,1],p.V[:,0]);z=p.V[:,2]
    g=np.clip((z-.0296)/.0006,0,1)*np.clip((.0382-z)/.0008,0,1)*(r>.0042);d=.00016*g*(1-np.cos(18*a));k=nrm(np.c_[p.V[:,:2],0*z]+1e-12);t=np.c_[-k[:,1],k[:,0],0*z];p.V=p.V-k*d[:,None];p.N=nrm(p.N+t*(.00016*g*18*np.sin(18*a)/np.maximum(r,.002))[:,None]);return p
def materials():
    mat('rimBlack','paint',(.016,.016,.0172),rough=.42,spec=.42,coat=.18,coatRough=.25,bump=dict(type='orange',size=.0012,depth=.00002))
    mat('ringMetal','metal',(.105,.105,.11),rough=.40,bump=dict(type='brushed',size=.0006,depth=.00001))
    mat('machined','metal',(.56,.56,.555),rough=.30,bump=dict(type='brushed',size=.0005,depth=.00001))
    zincs();mat('nutChrome','chrome',(.58,.58,.59),rough=.12);mat('blackSteel','metal',(.05,.05,.052),rough=.48,spec=.5)
    mat('castIron','metal',(.105,.098,.092),rough=.62,bump=dict(type='cast',size=.0016,depth=.00012));mat('rotor','metal',(.43,.42,.405),rough=.25,bump=dict(type='brushed',size=.0004,depth=.000006));mat('rotorBlue','metal',(.385,.395,.415),rough=.22,bump=dict(type='brushed',size=.0004,depth=.000006));mat('rotorRim','metal',(.115,.066,.042),metal=.35,rough=.74,bump=dict(type='cast',size=.0008,depth=.00006))
    mat('rustDark','metal',(.034,.020,.0145),metal=.15,rough=.88,bump=dict(type='cast',size=.0012,depth=.00011));mat('ironBare','metal',(.185,.165,.150),rough=.50,bump=dict(type='cast',size=.0010,depth=.00005))
    mat('rust','metal',(.062,.031,.019),metal=.20,rough=.82,bump=dict(type='cast',size=.0010,depth=.00008));mat('hubSteel','metal',(.24,.235,.23),rough=.45,bump=dict(type='cast',size=.0014,depth=.00006))
    mat('ballChrome','metal',(.50,.50,.51),rough=.16);mat('rubberPart','rubber',(.018,.018,.019),rough=.7);mat('leadGrey','metal',(.30,.30,.31),rough=.55);mat('caliperPaint','paint',(.060,.060,.064),rough=.45,coat=.2,coatRough=.25,bump=dict(type='cast',size=.0014,depth=.00006))
    mat('padDark','plastic',(.055,.05,.047),rough=.85);mat('brass','metal',(.55,.38,.16),rough=.32);mat('weld','metal',(.16,.155,.15),rough=.5);mat('hose','rubber',(.016,.016,.017),rough=.55,bump=dict(type='weave',size=.0012,depth=.00008))
def zincs():
    """bolts, nuts and washers by age: new, yellowed, dull, brown (save() in kit.py gives every one its age), black ones among them"""
    mat('zinc','metal',(.50,.49,.45),rough=.42);mat('zincNew','metal',(.52,.515,.49),rough=.38,bump=dict(type='cast',size=.0010,depth=.000015));mat('zincYellow','metal',(.40,.355,.235),rough=.47,bump=dict(type='cast',size=.0010,depth=.00002))
    mat('zincOld','metal',(.235,.222,.195),rough=.62,bump=dict(type='cast',size=.0009,depth=.00004));mat('boltBrown','metal',(.105,.058,.034),metal=.35,rough=.80,bump=dict(type='cast',size=.0008,depth=.00007))
VA=PI/4;VR=.1655;NB=24;RB=.2068                                  # beadlock bolts, radius of their circle
def scuffs(seed,n,r0,depth=.0006,wide=.012,fr=None):
    """small dents along an edge, from stones"""
    rg=np.random.default_rng(seed);A=rg.uniform(0,TAU,n);W=rg.uniform(.25,1,n)*wide;D=rg.uniform(.2,1,n)**2*depth
    def wob(th,r,z):
        w=np.zeros_like(th);k=np.clip((r-r0)/.004,0,1) if fr is None else fr(r,z)
        for a,b,d in zip(A,W,D):x=((th-a+PI)%TAU-PI)*r/b;w-=d*np.exp(-x*x*4)*(1+.6*np.sin(x*9+a))
        return w*k
    return wob
def rim():
    t0=time.time();out=[];rg=np.random.default_rng(11)
    # the barrel: bead seats, safety humps, drop centre, the lip at the back, the shelf for the ring in front (r, z, rounding)
    outer=[(.1905,.1185,.0012),(.2145,.1185,.0010),(.2145,.1160,.0008),(.2325,.1160,.0015),(.2325,.1105,.0020),(.2165,.1085,.004),(.2140,.0830,.004),(.2172,.0790,.0025),(.2140,.0745,.004),(.2060,.0660,.010),(.1955,.0480,.012),(.1935,-.0400,.012),(.2090,-.0640,.012),(.2130,-.0800,.004),(.2172,-.0850,.0025),(.2140,-.0900,.004),(.2162,-.1240,.0045),(.2330,-.1284,.0030),(.2360,-.1345,.0040),(.2320,-.1415,.0035),(.2230,-.1412,.004),(.2095,-.1340,.006),(.2075,-.0920,.008),(.2030,-.0720,.012),(.1885,-.0480,.012),(.1885,.0440,.012),(.1905,.0600,.008)]
    X,M=fillet(outer[::-1],True,6,.012);M=M;p=turn((X,M),320,'rimBlack',closed=True,wob=scuffs(3,40,.228,.0005,.010,lambda r,z:np.clip((r-.229)/.003,0,1)*(z<0)),name='barrel')
    c=p.V.mean(0);
    if (p.N[:,:2]*p.V[:,:2]).sum(1)[np.hypot(p.V[:,0],p.V[:,1])>.232].mean()<0:p=p.flip()
    out.append(p)
    # the centre: eight round windows, six nuts in their wells, cast in one with the barrel (its rim dips into the barrel wall)
    NW,RW,rw=8,.1368,.0272;wa=np.arange(NW)*TAU/NW+TAU/16;na=np.arange(6)*TAU/6+TAU/12
    front=[(.0905,.1320,.0030),(.0948,.1172,.0070),(.112,.1112,.030),(.160,.1090,.030),(.1800,.1005,.008)]
    prof=outline([(.050,.079,.002),(.050,.132,.0025)]+front+[(.1905,.1005,.001),(.1905,.080,.001),(.1770,.080,.008),(.160,.0905,.012),(.110,.0905,.012),(.093,.079,.006)],.0005,.02,30,.0045)
    F,_=fillet([(.02,.1320,0)]+front+[(.21,.1005,0)],False,30,.001);k=F[:,0]>.0915;fr,fz=np.linspace(.0915,.2,800),None;fz=np.interp(fr,F[k,0],F[k,1]);w=np.hanning(23);w/=w.sum();fz=np.convolve(np.pad(fz,11,mode='edge'),w,'valid');fs_=np.gradient(fz,fr)
    def f(P):
        x,y,z=P.T;r=L2(x,y);th=np.arctan2(y,x);d=prof(r,z)
        a=(th-wa[0]+PI/NW)%(TAU/NW)-PI/NW;wx=r*np.cos(a)-RW;wy=r*np.sin(a);q=L2(wx,wy)
        rib=fi(slab(np.abs(r*np.sin((th-wa[0])%(TAU/NW)-PI/NW))-.0052,z,.072,.095,.002),np.abs(r-.134)-.036,.004);d=fu(d,rib,.006)                                   # ribs on the back between the windows
        h=(z-np.interp(r,fr,fz).astype(f32))/np.sqrt(1+np.interp(r,fr,fs_).astype(f32)**2)                                     # height over the dish itself: the lip round a window stands equally high all the way
        lip=slab(np.abs(q-rw-.0036)-.0042,h,-.010,.0030,.0034);d=fus(d,lip,.0062)
        d=fss(d,q-rw,.0030)
        a=(th-na[0]+PI/6)%(TAU/6)-PI/6;nx=r*np.cos(a)-.06985;ny=r*np.sin(a);q=L2(nx,ny);d=fs(d,np.maximum(q-.0165,.1200-z),.0022);d=fs(d,np.maximum(q-.0100,z-.2),.0012)
        d=fs(d,np.maximum((q-.0104)*.72-(z-.1150)*.69,np.maximum(.1140-z,z-.1212)),.0006)
        return fs(d,L2(x-VR*math.cos(VA),y-VR*math.sin(VA))-.0062,.0012)
    slack=lambda P:np.interp(P[:,2],[.090,.100],[2.2,1.])
    c=cast(f,(-.194,-.194,.058),(.194,.194,.136),.00080,.00007,'rimBlack','centre',far=.0075,fine=.0006,grow=.42,slack=slack,least=.00010);out.append(c)
    # the ring that holds the bead, turned from a thick plate, its lip rolled back over the tyre
    ring=[(.1862,.1186,.0006),(.1862,.1296,.0016),(.1898,.1318,.0010),(.2168,.1318,.0025),(.2205,.1365,.0040),(.2290,.1398,.0060),(.2400,.1412,.0060),(.2455,.1372,.0032),(.2445,.1328,.0016),(.2385,.1296,.004),(.2352,.1286,.003),(.2160,.1286,.0010),(.2160,.1186,.0008)]
    X,M=fillet(ring[::-1],True,7,.006);p=turn((X,M),360,'ringMetal',closed=True,wob=scuffs(8,70,.222,.0007,.009,lambda r,z:np.clip((r-.226)/.006,0,1)*(z>.133)),name='ring')
    if p.N[np.argmax(p.V[:,2])][2]<0:p=p.flip()
    out.append(p)
    b=hexbolt(.008,'zinc',True,'ringbolt')
    for k in range(NB):
        a=k*TAU/NB+.06;q=np.array([RB*math.cos(a),RB*math.sin(a),.1317]);out.append(place(b,q,(rg.normal(0,.004),rg.normal(0,.004),1),rng=rg).copy(name=f'ringbolt{k}'))
    # hub: flange with its studs, drum behind it, the cap in front
    hub=turn([(.047,-.002,.001),(.047,-.012,.001),(.066,-.012,.002),(.0660,.040,.006),(.0705,.0575,.004),(.0860,.0580,.003),(.0860,.0785,.0015),(.0500,.0787,.001),(.0480,.1290,.001),(.0350,.1300,.002),(.0350,.1000,0)][:],160,'hubSteel',5,.02,name='hub');out.append(hub)
    cap=[(.0525,.1285,.0),(.0525,.1345,.0012),(.0492,.1360,.0010),(.0492,.1560,.0030),(.0455,.1625,.0060),(.0300,.1658,.030),(.0262,.1660,.0006),(.0258,.1648,.0006),(0,.1652)]
    out.append(turn(cap,160,'blackSteel',7,.01,name='cap'))
    # knurled band round the cap and our small mountain on it
    n=72
    def kn(P):x,y,z=P.T;r=L2(x,y);th=np.arctan2(y,x);a=((th*n/TAU+.5)%1-.5)*TAU/n*r;return fi(fu(r-.0495,np.maximum(L2(a,(r-.0494)*1.)-.0011,0*r-1),.0004),np.abs(z-.1455)-.0062,.0008)
    out.append(cast(lambda P:kn(P),(-.052,-.052,.138),(.052,.052,.153),.00055,.00016,'blackSteel','cap',far=.004,fine=.0005,grow=1.,cut=lambda P:.0484-L2(P[:,0],P[:,1])))
    m=[np.array([(-.0135,-.0075),(-.0035,.0095),(.0005,.0035),(.0040,.0080),(.0135,-.0075)])]
    out.append(cast(lambda P:slab(np.abs(poly2(P[:,0],P[:,1],m[0]))-.0011,P[:,2],.160,.1662,.0004),(-.018,-.013,.1635),(.018,.015,.168),.0003,.0001,'nutChrome','badge',fine=.00035,grow=1.2,quiet=True,cut=lambda P:.1650-P[:,2]))
    # wheel nuts: closed, hexagon with a cone foot
    def nut(P):x,y,z=P.T;r=L2(x,y);h=np.maximum(np.abs(x),.5*np.abs(x)+.8660254*np.abs(y))-.0105;b=fi(fi(h,(r-.0118)*.5+(z-.0275)*.866,.0010),-z+.0030,.0006);d=fu(b,L2(r,np.maximum(z-.0285,0)/.80)-.0090,.0015);return fu(d,slab(r-.0126-np.minimum(z-.0045,0)*.8,z,.0008,.0048,.0005),.0004)
    nn=cast(nut,(-.0145,-.0145,-.001),(.0145,.0145,.040),.0005,.00012,'nutChrome','nut',fine=.0005,far=.003,grow=.9,quiet=True,cut=lambda P:.0004-P[:,2])
    for a in na:out.append(place(nn,(.06985*math.cos(a),.06985*math.sin(a),.1158),(0,0,1),rng=rg).copy(name=f'nut{a:.1f}'))
    # valve: rubber foot, brass stem with its thread, cap
    a=VA;o=np.array([.1655*math.cos(a),.1655*math.sin(a),.0965]);d=nrm(np.array([math.cos(a)*-.10,math.sin(a)*-.10,1]));A=aim(d)
    out+=[turn([(.0095,.0078,.001),(.0090,.0110,.0015),(.0060,.0128,.002),(.0052,.0180,.001),(.0040,.0195,0)],96,'rubberPart',5,name='valve').mul(A,o),threaded(.0036,.028,.0008,'brass',64,'valve').mul(A,o+d*.012),valvecap().mul(A,o)]
    # stick-on balance weights inside the barrel, two rows
    for a0,z0,k in((2.1,.028,5),(-1.0,-.022,4)):
        for i in range(k):
            a=a0+i*.0905;r=.1885;w=cast(lambda P:box(P,(0,0,0),(.0021,.0080,.0095),.0010),(-.004,-.010,-.012),(.004,.010,.012),.0006,.0002,'leadGrey','weight',fine=.0007,grow=1.2,quiet=True) if i==0 else w
            out.append(w.mul(Rz(a),((r-.0018)*math.cos(a),(r-.0018)*math.sin(a),z0+rg.normal(0,.0002))).copy(name=f'weight{a0}{i}'))
    out=[q for q in out if q is not None];save('rim',out);print(f'rim: {sum(q.nt for q in out):,} triangles, {time.time()-t0:.0f} s');return out
def line(txt,size,gap=1.25):
    x=0;L=[]
    for ch in txt:
        if ch==' ':x+=size*.55;continue
        w=tyre.glyph(ch,size,.0004)[1];L.append((ch,x));x+=w+size*gap/6
    return [(c,q-x/2) for c,q in L]

def disc():
    """turns with the wheel: two friction rings with vanes between them, the hat. The faces are almost flat; what the pads swept is polished and scored unevenly, what they did not reach has gone rusty"""
    t0=time.time();out=[];n=150
    def face(z,sg,sd):
        """(r, z) with directions from the inner edge to the outer one: scores of every width, none like the next, two or three that a stone has cut"""
        rg=np.random.default_rng(sd);R0_,R1_=.0945,.1565;q=[];r=.0974
        while r<.1540:
            w=float(np.clip(rg.lognormal(math.log(.00042),.75),.0002,.0015));q.append((r+w/2,w,rg.uniform(.006,.030)*MM*min(1,w/.0005)*(1 if rg.random()<.45 else .35)));r+=w+float(np.clip(rg.lognormal(math.log(.00035),1.1),.00004,.0045))
        for x in rg.uniform(.102,.150,3):q.append((x,rg.uniform(.0006,.0011),rg.uniform(.07,.12)*MM))
        s=np.unique(np.r_[[R0_+.0006,R0_+.0008,.0968,.09705,.0973,.1541,.15435,.1546,R1_-.0008,R1_-.0006],np.linspace(.0975,.1540,30),np.concatenate([c+w*np.array([-.5,-.2,.2,.5]) for c,w,_ in q])]);s=s[np.r_[True,np.diff(s)>3e-5]]
        worn=.00035;st=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
        def h(x):
            y=-worn*(st(x,.0968,.0973)-st(x,.1541,.1546))+.00005*np.sin((x-.0974)/.0566*PI)                      # the band stands a little lower than its rims, and a hair hollow
            for c,w,d in q:t=np.clip(np.abs(x-c)/(w/2),0,1);y=y-d*(np.cos(t*PI)+1)/2
            return y
        e=8e-6;sl=(h(s+e)-h(s-e))/(2*e);X=np.stack([s,z+sg*h(s)],1);M=nrm(np.stack([-sl*sg,np.full(len(s),1.)],1)*np.array([1,sg]) if sg>0 else np.stack([-sl,np.full(len(s),-1.)],1));return X,M
    for z0,z1,fz,sg,sd in((-.0440,-.0350,-.0440,-1,5),(-.0250,-.0160,-.0160,1,6)):
        X,M=face(fz,sg,sd)
        if sg>0:X,M=X[::-1],M[::-1]                                    # so that the skin looks outwards
        p=turn((X,M),n,'rotor',name='rotor');fl=p.N[p.I[0,0]]@np.cross(p.V[p.I[0,1]]-p.V[p.I[0,0]],p.V[p.I[0,2]]-p.V[p.I[0,0]]);p=p if fl>0 else Piece(p.V,p.I[:,::-1],p.N,p.mat,p.uv,p.name);rr=np.hypot(p.V[p.I][:,:,0],p.V[p.I][:,:,1]).mean(1);rim_=(rr<.0971)|(rr>.15435);mid=(rr>.111)&(rr<.1423)
        for q,m in((rim_,'rotorRim'),(mid&~rim_,'rotorBlue'),(~mid&~rim_,'rotor')):out.append(Piece(p.V,p.I[q],p.N,m,p.uv,'rotor'))
        zb=z1 if sg<0 else z0;c0=[(.0951,fz,.0006),(.0945,fz-sg*.0006,.0006),(.0945,zb,.0004),(.1565,zb,.0004),(.1565,fz-sg*.0006,.0006),(.1559,fz,.0006)]
        Y,Q=fillet(c0,False,3)
        if ((Q[:,0]*(Y[:,0]-.1255)).sum())<0:Q=-Q
        p=turn((Y,Q),n,'rust',name='rotor',wob=lambda th,r,z:.00006*noise(np.stack([np.cos(th)*r,np.sin(th)*r,z],1),.004,2)*np.clip((r-.150)/.004,0,1));fl=(p.N[p.I[:,0]]*np.cross(p.V[p.I[:,1]]-p.V[p.I[:,0]],p.V[p.I[:,2]]-p.V[p.I[:,0]])).sum();out.append(p if fl>0 else p.flip().copy()) if False else out.append(p if fl>0 else Piece(p.V,p.I[:,::-1],p.N,p.mat,p.uv,p.name))
    v=cast(lambda P:box(P,(0,0,0),(.0265,.0023,.0062),.0018),(-.029,-.004,-.0075),(.029,.004,.0075),.0010,.0004,'rust','vane',fine=.0016,far=.007,grow=1.5,quiet=True)
    for k in range(36):a=k*TAU/36;out.append(v.mul(Rz(a+.35),(.1262*math.cos(a),.1262*math.sin(a),-.0300)).copy(name='vane'))
    hat=[(.0945,-.0350,.0006),(.0885,-.0350,.001),(.0885,.0510,.004),(.0600,.0510,.001),(.0600,.0578,.001),(.0920,.0578,.005),(.0950,-.0160,.0015),(.0980,-.0160,.0005),(.0980,-.0250,.0005),(.0945,-.0250,.0005)]
    X,M=fillet(hat[::-1],True,4,.010);p=turn((X,M),144,'rust',closed=True,name='hat')
    if (p.N[:,:2]*p.V[:,:2]).sum(1)[np.hypot(p.V[:,0],p.V[:,1])<.0887].mean()>0:p=p.flip()
    # rust in clouds, darker where it is old, and bare iron where hands and wheels have rubbed it off
    q=cutby(p,lambda P:noise(P,.021,3)+.55*noise(P,.0080,4)+.25*noise(P,.0030,5)-.34,'rustDark',.0042);out+=q[1:]
    out+=cutby(q[0],lambda P:np.minimum(noise(P,.017,8)+.6*noise(P,.006,9)+.30*noise(P,.0024,10)-.30-.6*np.clip((.0905-np.hypot(P[:,0],P[:,1]))/.004,0,1),1),'ironBare',.0042)
    save('disc',out);print(f'disc: {sum(q.nt for q in out):,} triangles, {time.time()-t0:.0f} s');return out
CA=math.radians(133)                              # where the caliper sits: up and to the back
def caliper():
    """the caliper itself with pads, pins, nipple; the same for all four corners"""
    out=[];rg=np.random.default_rng(4);ex=np.array([math.cos(CA),math.sin(CA),0]);ey=np.array([-ex[1],ex[0],0]);R=np.stack([ex,ey,[0,0,1.]],1)          # own frame: x outward from the hub, y along the rim of the disc
    def f(P):
        x,y,z=P.T;r=L2(x,y);a=np.arctan2(y,x);s=a*.145                                             # s: way along the arc at the middle radius
        arc=box(np.stack([r-.1445,s,z+.0320],1),(0,0,0),(.0330,.0690,.0560),.009)                   # both halves in one, still full
        ends=np.minimum(np.abs(s)-.0480,0);d=fi(arc,(r-.1445)*.45+(np.abs(s)-.0690)*.89-.0065,.006)  # its corners taken off
        for q,zz,h in((-.0235,-.0850,.0125),(.0235,-.0850,.0125)):d=fu(d,cyl(np.stack([r-.1350,s-q,z],1),(0,0,zz-h if zz<-.05 else zz-h),(0,0,zz+h),.0212,.0035),.004)       # over the pistons
        d=fs(d,slab(np.maximum(r-.1640,-(r-.05)),z,-.0545,-.0055+.0) if False else np.maximum(r-.1635,np.abs(z+.0300)-.0158),.002)              # room for the disc
        d=fs(d,np.maximum(np.maximum(np.abs(s)-.0415,np.abs(z+.0300)-.0315),.1300-r),.0040)          # the window over the pads
        for q in(-.0560,.0560):d=fs(d,np.abs(L2(s-q,(z+.030)*0+0*r)-0)-.0004 if False else np.maximum(np.abs(z+.0300)-.0006,.0*r-1) if False else L2(r-.1790,s-q)-.0002,.0006) if False else d
        d=d+.0011*np.exp(-((z+.0300)/.0013)**2)*np.clip((r-.120)/.01,0,1)                                      # the parting line of the two halves
        for q in(-.0585,.0585,-.0585,.0585):d=fs(d,np.maximum(L2(r-.1660,s-q)-.0095,.0185-z),.0012) # wells for the bolts that hold the halves
        return d
    lo=np.array([.095,-.088,-.105]);hi=np.array([.186,.088,.034]);out.append(cast(f,lo,hi,.0014,.0003,'caliperPaint','caliper',far=.009,fine=.0011,grow=.6))
    pol=lambda r,s,z:np.array([r*math.cos(s/.145),r*math.sin(s/.145),z])
    from_z=hexbolt(.010,'blackSteel',False,'calbolt')
    for q in(-.0585,.0585):out.append(place(from_z,pol(.1660,q,.0184),(0,0,1),rng=rg));out.append(place(from_z,pol(.1660,q,-.0877),(0,0,-1),rng=rg))
    # pads: steel backs, lining, pins with their clips, a leaf spring
    for z0,sg in((-.0440,-1),(-.0160,1)):
        for a,b,w,h,m in((.0,.0085,.0385,.0270,'padDark'),(.0088,.0140,.0400,.0290,'blackSteel')):
            zz=sorted((z0+sg*(a+.0002),z0+sg*b));out.append(cast(lambda P,zz=zz,w=w,h=h:slab(box(np.stack([L2(P[:,0],P[:,1])-.1300,np.arctan2(P[:,1],P[:,0])*.13,0*P[:,0]],1),(0,0,0),(h,w,1),.004),P[:,2],zz[0],zz[1],.0008),(.092,-.05,zz[0]-.002),(.168,.05,zz[1]+.002),.0014,.0004,m,'pad',fine=.0010,far=.009,grow=1.,quiet=True))
    for q in(-.028,.028):out.append(rod(pol(.1560,q,-.0640),pol(.1560,q,.0040),.0030,20,'zinc',.0008,'padpin'));out.append(turn([(.0030,0,.0003),(.0055,0,.0004),(.0055,.0035,.0008),(0,.0035)],24,'zinc').mul(np.eye(3),pol(.1560,q,.0010)))
    sp=smooth([pol(.1600,-.040,-.030),pol(.1540,-.028,-.030),pol(.1625,0,-.030),pol(.1540,.028,-.030),pol(.1600,.040,-.030)],.003);out.append(sweep(sp,rsec(.0012,.016,.0004,2),'zinc',name='padspring',up=(0,0,1)) if False else sweep(sp,rsec(.016,.0011,.0004,2),'zinc',(0,0,1),name='padspring'))
    # bleed nipple with its cap, the bridge pipe between the halves
    for q in(.0620,):
        b=pol(.1720,q,-.066);d=nrm(pol(1,q,0)-np.array([0,0,0]));out+=[place(hexhead(.0100,.0050,'brass'),b,d),turn([(.0032,.004,0),(.0032,.012,.0005),(.0024,.0125,.0003),(.0024,.0150,.0005),(0,.0150)],24,'brass').mul(aim(d),b),turn([(.0040,.0110,.0005),(.0040,.0190,.0015),(0,.0190)],24,'rubberPart').mul(aim(d),b)]
    pts=[pol(.1760,-.0640,-.074),pol(.1835,-.0670,-.070),pol(.1845,-.0690,-.055),pol(.1845,-.0690,-.006),pol(.1835,-.0670,.006),pol(.1760,-.0640,.010)]
    out.append(tube(bend(pts,.006,.002),.0024,14,'zinc',name='bridgepipe'))
    for z in(-.074,.010):out.append(place(hexhead(.0100,.0070,'brass'),pol(.1755,-.0640,z),nrm(pol(1,-.0640,0))))
    out=[p.mul(R) for p in out]
    # the brake fluid comes in here: a banjo on the back, bolted through copper rings
    h=plan.HOSEF['a'];b=np.array([h[0]*.985,h[1]*.985,-.0905]);out+=[rod(b+np.array([0,0,.012]),b+np.array([0,0,-.0005]),.0085,28,'caliperPaint'),turn([(.0045,-.0012,0),(.0082,-.0012,.0003),(.0082,0,.0003),(.0045,0,0)],28,'brass',2).mul(np.eye(3),b+np.array([0,0,-.0003])),turn([(.0040,-.0110,.0004),(.0092,-.0110,.0012),(.0092,-.0015,.0012),(.0040,-.0015,.0004)],32,'zinc',3,closed=True).mul(np.eye(3),b),place(hexhead(.0135,.0060,'zinc'),b+np.array([0,0,-.0110]),(0,0,-1),.2)]
    e=np.array(h,float);q=b+np.array([0,0,-.0062]);u=nrm(h*[1,1,0])      # a short steel pipe carries the hose end inwards, past the edge of the wheel, on a small bracket
    out+=[tube(bend([q,q+np.array([0,0,-.010]),q-u*.020+np.array([0,0,-.022]),e-u*.020+np.array([0,0,.020]),e+np.array([0,0,.012]),e],.007,.0015),.0036,18,'zinc',name='bridgepipe'),place(hexhead(.0140,.010,'zinc'),e+np.array([0,0,.012]),(0,0,-1),.2)]
    return out
def lettersOn(side):
    """NOIZY raised on the caliper's outside, read from outside the wheel"""
    out=[];x=0;L=[]
    for ch in 'NOIZY':g,w=tyre.glyph(ch,.0125,.0006,1.05);L.append((g,x+w/2));x+=w+.0052
    x-=.0052
    for g,q in L:
        s=(q-x/2);a=CA-s/.1525 if side>0 else CA+s/.1525                                             # runs clockwise as one looks at it
        up=np.array([math.cos(a),math.sin(a),0]);z=np.array([0,0,1.*side]);rt=np.cross(up,z);A=np.stack([rt,up,z],1);w=g.V[:,0].max();out.append(g.copy(mat='nutChrome',name='badge').mul(A,up*(.1500-.00625)+z*(.0238*side)-rt*(w/2-.001)))
    return out
SH=.0520                      # where the shield sits
EARS=[math.radians(x) for x in(202,262,28,88)]          # where the shield is screwed to the knuckle
def shield(front=True):
    """the sheet behind the disc that keeps stones out. Front: two pieces, open where the caliper sits, for the axle's neck when steered, and round the steering arm. Every edge is folded over"""
    deg=math.radians;loops=[];out=[];rg=np.random.default_rng(3)
    if front:
        ho=lambda q:((abs(math.cos(q))/.0975)**3+(abs(math.sin(q))/.0945)**3)**(-1/3)
        def sector(a0,a1,ri,ro=.1530,c=.009):
            f=[lambda a:ro,ri];at=lambda r,a:np.array([r*math.cos(a),r*math.sin(a)]);A=np.linspace(a0,a1,int((a1-a0)/.02)+1);m=.013;o=[];i=[]
            for a in A:
                if (a-a0)*ro>m and (a1-a)*ro>m:o.append(at(ro,a))
                if (a-a0)*ri(a)>m and (a1-a)*ri(a)>m:i.append(at(ri(a),a))
            rd=lambda p,q,s:list(fillet([(*p,0),(*q,c),(*s,0)],False,7)[0][1:-1]);w=lambda a,b:(at(ri(a),a)*.5+at(ro,a)*.5)
            L=np.array(o+rd(o[-1],at(ro,a1),w(a1,0))+rd(w(a1,0),at(ri(a1),a1),i[-1])+i[::-1]+rd(i[0],at(ri(a0),a0),w(a0,0))+rd(w(a0,0),at(ro,a0),o[0]));return L[np.r_[True,np.linalg.norm(np.diff(L,axis=0),axis=1)>1e-5]]
        def under(a):s=.1085/max(abs(math.sin(a)),.3);h=ho(a);return h if not deg(235)<a<deg(330) else .5*(h+s+math.sqrt((h-s)**2+.00015*0+.00006))
        loops=[sector(CA+deg(34),deg(303),under),sector(deg(-23),CA-deg(34),ho)];p=[plate(L,.0016,[],.0005,'blackSteel',2,'shield',.02) for L in loops]
        s=hexbolt(.006,'zinc',True,'shieldbolt')
        for a in EARS:out.append(place(s,(.1050*math.cos(a),.1050*math.sin(a),-SH-.0008-.0072),(0,0,-1),rng=rg));out.append(place(hexhead(.010,.0040,'zinc',flange=.0075),(.1050*math.cos(a),.1050*math.sin(a),-SH+.0008),(0,0,1),rng=rg))
    else:
        n=360;a=TAU*np.arange(n)/n;k=np.clip((np.abs((a-CA+PI)%TAU-PI)-deg(31))/deg(5),0,1);r=.1010+(.1530-.1010)*k*k*(3-2*k);O=np.stack([r*np.cos(a),r*np.sin(a)],1);p=[plate(O,.0016,[ring2(0,0,.080,96)],.0005,'blackSteel',2,'shield',.02)];loops=[O]
    out+=[q.at((0,0,-SH-.0008)) for q in p]
    for L in loops:
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[L,L[:1]],axis=0),axis=1))];m=int(l[-1]/.0025);s=np.arange(m)/m*l[-1];e=np.stack([np.interp(s,l,np.r_[L,L[:1]][:,j]) for j in(0,1)],1);g=e.copy()
        for _ in range(3):g=(np.roll(g,1,0)+g*2+np.roll(g,-1,0))/4
        out.append(tube(np.c_[g,np.full(m,-SH-.0002)],.0021,10,'blackSteel',False,'shield',closed=True))              # its rolled edge
    return out
def knuckle():
    """front right: the housing that turns round the swivel ball, its seal, the arms for caliper and steering rods"""
    out=[];rg=np.random.default_rng(9);ex=np.array([math.cos(CA),math.sin(CA),0]);ey=np.array([-ex[1],ex[0],0]);T,D=plan.TIE,plan.DRAG
    def f(P):
        x,y,z=P.T;r=L2(x,y);R3=L2(x,y,z)
        d=fi(np.maximum(R3-.0845,.0755-R3),np.maximum(-.0275-z,z-.012),.0015)                                                   # the housing
        d=fu(d,slab(np.maximum(r-.0868,.0735-r),z,-.0385,-.0265,.0012),.003)                                                      # flange of the seal
        u=(P-(ex*.12).astype(f32))@ex.astype(f32);v=P@ey.astype(f32)
        ar=fi(slab(np.maximum(np.abs(v)-.0665-np.clip((.050-(u+.12-.085))*.0,0,1),u-.0520),z,-.0690,-.0565,.002),np.maximum(np.maximum(.0800-r,r-.1795),.045-(u+.12)),.003)      # plate to the caliper, behind the shield
        ar=fs(ar,np.maximum(np.abs(v)-.0300,.1000-(u+.12)) if False else L2(u-.022,v)-.0260,.002)
        nk=caps(P,ex*.082+ey*.030+np.array([0,0,-.034]),ex*.098+ey*.036+np.array([0,0,-.062]),.0120);nk2=caps(P,ex*.082-ey*.030+np.array([0,0,-.034]),ex*.098-ey*.036+np.array([0,0,-.062]),.0120)
        d=fuse(.006,d,ar,nk,nk2)
        for q in(-.0585,.0585):d=fu(d,cyl(P,ex*.1660+ey*q+np.array([0,0,-.0720]),ex*.1660+ey*q+np.array([0,0,-.0560]),.0135,.0015),.004)
        # the steering arm: from under the ball forward and in, to a flat boss with the two rods, one over and one under it
        arm=pipe(P,[(.004,-.0790,-.0300),(.055,-.0840,-.0480),(.115,-.0770,-.0730),(.165,-.0520,-.1220),(T[0]+.004,-.0275,T[2])],[.0190,.0180,.0165,.0150,.0130],20,(1,1.3,1))
        boss=slab(caps(P*np.array([1,0,1],f32),(T[0],0,T[2]),(D[0],0,D[2]),.0195),y,T[1]+.0290,D[1]-.0290,.002);arm=fu(arm,boss,.007);d=fu(d,arm,.008)
        for q in EARS:                                                                                                     # ears for the shield
            e=np.array([math.cos(q),math.sin(q),0]);d=fu(d,caps(P,e*.083+np.array([0,0,-.034]),e*.0935+np.array([0,0,-.0585]),.0052),.004);d=fu(d,cyl(P,e*.105+np.array([0,0,-.0600]),e*.105+np.array([0,0,-.0531]),.0085,.0012),.003);d=fu(d,caps(P,e*.0935+np.array([0,0,-.0570]),e*.103+np.array([0,0,-.0570]),.0032),.003)
        # a rib that carries the brake hose's bracket
        d=fu(d,fi(box(P,(-.030,.0850,-.0340),(.016,.014,.005),.002),.0790-R3,.002),.004)
        return d
    out.append(cast(f,(-.175,-.115,-.206),(.256,.185,.014),.0019,.0005,'hubSteel','knuckle',far=.010,fine=.0014,grow=.6))
    out+=[place(hexbolt(.012,'zinc',True,out=.004),(T[0],D[1]-.0291,T[2]),(0,1,0),rng=rg),place(hexbolt(.012,'zinc',True,out=.004),(D[0],T[1]+.0291,D[2]),(0,-1,0),rng=rg)]
    # seal: retainer ring with its screws, felt and lip
    out.append(turn([(.0715,-.0385,.0005),(.0715,-.0415,.001),(.0865,-.0415,.001),(.0865,-.0385,.0005)][::1],160,'zinc',3,closed=True,name='sealring'))
    X=turn([(.0660,-.0402,.0008),(.0740,-.0382,.0008),(.0740,-.0350,.0008),(.0665,-.0365,.0010)],160,'rubberPart',3,closed=True,name='seal');out.append(X)
    s=hexbolt(.006,'zinc',False,'sealbolt')
    for k in range(12):a=(k+.5)*TAU/12;out.append(place(s,(.0805*math.cos(a),.0805*math.sin(a),-.0414),(0,0,-1),rng=rg))
    b=hexbolt(.014,'zinc',True,'mount')
    for q in(-.0585,.0585):out.append(place(b,ex*.1660+ey*q+np.array([0,0,-.0719]),(0,0,-1),rng=rg))
    return out
def bracket_rear():
    """rear: the plate on the axle's end that carries caliper and shield"""
    rg=np.random.default_rng(10);ex=np.array([math.cos(CA),math.sin(CA),0]);ey=np.array([-ex[1],ex[0],0])
    def f(P):
        x,y,z=P.T;r=L2(x,y);u=P@ex.astype(f32);v=P@ey.astype(f32);d=slab(r-.0840,z,-.0690,-.0265,.002)
        ar=slab(np.maximum(np.abs(v)-.0665,np.maximum(np.abs(u-.0900)-.0830,r-.1795)),z,-.0690,-.0565,.002);ar=fs(ar,L2(u-.135,v)-.0250,.002);d=fu(d,ar,.006)
        for q in(-.0585,.0585):d=fu(d,cyl(P,ex*.1660+ey*q+np.array([0,0,-.0720]),ex*.1660+ey*q+np.array([0,0,-.0560]),.0135,.0015),.004)
        return fs(d,r-.0460,.0015)
    out=[cast(f,(-.175,-.090,-.075),(.090,.185,-.022),.0019,.0005,'hubSteel','carrier',far=.011,fine=.0014,grow=.7)];b=hexbolt(.014,'zinc',True,'mount')
    for q in(-.0585,.0585):out.append(place(b,ex*.1660+ey*q+np.array([0,0,-.0719]),(0,0,-1),rng=rg))
    s=hexbolt(.012,'zinc',True,'mount')
    for k in range(6):
        a=(k+.5)*TAU/6+.25
        if abs((a-CA+PI)%TAU-PI)>.45:out.append(place(s,(.0665*math.cos(a),.0665*math.sin(a),-.0689),(0,0,-1),rng=rg))
    return out
def mz(ps):return [p.mul(np.diag([1,1,-1.])) for p in ps]
def calipers():
    t0=time.time();c=caliper();k=knuckle();b=bracket_rear();f,r=shield(True),shield(False)
    save('caliper',c+lettersOn(1)+k+f);save('caliperFL',mz(c+k+f)+lettersOn(-1));save('caliperRR',c+lettersOn(1)+b+r);save('caliperRL',mz(c+b+r)+lettersOn(-1));print(f'calipers: {sum(q.nt for q in c+k+f):,} and {sum(q.nt for q in c+b+r):,} triangles, {time.time()-t0:.0f} s')
if __name__=='__main__':
    new();tyre.materials();materials()
    for w in (sys.argv[1:] or ['rim','disc','calipers']):dict(rim=rim,disc=disc,calipers=calipers)[w]()
