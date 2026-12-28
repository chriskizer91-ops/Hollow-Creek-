"""THE TYRE. 37x12.5 R17 mud tyre. A carcass turned from a real cross-section, lugs cast one by one (steps, sipes, small damage) and laid over it, raised
   lettering, knurled band, ribs, mould marks. About its own centre, axle along z, the outside of the wheel at +z."""
from kit import *
from skin import cutby
from kit import _tri
fu,fi,fs=fuc,fic,fsc            # the tread is cut by a round tool
FINE=float(os.environ.get('FINE','1'))          # 2 = coarser and faster, for trying things
R0=.4535;NP=20;P0=TAU*R0/NP                      # radius of the tread's ground, pitches round the tyre, length of one
# ---------------------------------------------------------------- the cross-section
def bspline(C,n=60):
    """a very smooth line pulled along by its control points (it starts and ends on the first and last)"""
    C=np.asarray(C,float);C=np.r_[[2*C[0]-C[1]],C,[2*C[-1]-C[-2]]];X=[]
    for i in range(len(C)-3):
        for t in np.arange(n)/n:b=np.array([(1-t)**3,3*t**3-6*t*t+4,-3*t**3+3*t*t+3*t+1,t**3])/6;X.append(b@C[i:i+4])
    X.append((C[-3]+4*C[-2]+C[-1])/6);return np.array(X)
# half of the carcass between the lugs (z, r), from the middle of the tread to the bead
_B=[(0,.4535),(.030,.4533),(.060,.4527),(.090,.4515),(.112,.4500),(.130,.4478),(.145,.4425),(.1540,.4320),(.1590,.4180),(.1618,.4000),(.1632,.3800),(.1640,.3580),(.1642,.3380),(.1636,.3180),(.1614,.3000),(.1572,.2830),(.1525,.2715),(.1465,.2610),(.1392,.2525),(.1322,.2465),(.1285,.2405),(.1273,.2340),(.1271,.2260),(.1245,.2180),(.1180,.2155)]
_b=bspline(_B,40);_l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_b,axis=0),axis=1))];SMAX=_l[-1]
_s=np.linspace(0,SMAX,4001);_bz=np.interp(_s,_l,_b[:,0]);_br=np.interp(_s,_l,_b[:,1])
def _smooth(a,k=9):w=np.hanning(k+2)[1:-1];w/=w.sum();return np.convolve(np.pad(a,(k//2,k//2),mode='edge'),w,'valid')
_tz,_tr=_smooth(np.gradient(_bz,_s)),_smooth(np.gradient(_br,_s));_q=np.hypot(_tz,_tr);_nz,_nr=-_tr/_q,_tz/_q           # directions to the outside
s_of_r=lambda r:float(np.interp(-r,-_br[1200:],_s[1200:]))                                                             # the place on the wall at radius r
# what the lugs reach out to (z, r, rounding)
_E,_=fillet([(-.05,.4694,0),(0,.4700,.5),(.070,.4692,.6),(.1395,.4655,.0085),(.1648,.4400,.016),(.1700,.4080,.05),(.1700,.3700,.03),(.1660,.3500,0)],False,24,.002)
def _reach():
    H=np.zeros(len(_s))
    for i in range(0,len(_s),4):
        o=np.array([_bz[i],_br[i]]);n=np.array([_nz[i],_nr[i]]);a,b=_E[:-1]-o,_E[1:]-o;ca=a[:,0]*n[1]-a[:,1]*n[0];cb=b[:,0]*n[1]-b[:,1]*n[0];k=(ca*cb<=0)&(np.abs(ca-cb)>1e-12);t=ca[k]/(ca[k]-cb[k]);q=a[k]+(b[k]-a[k])*t[:,None];d=q@n;d=d[d>-.001];H[i]=d.min() if len(d) else 0
    return np.interp(_s,_s[::4],H[::4])
_H=_reach();_H=_smooth(_smooth(_H,61),61);HT=lambda s:np.interp(np.abs(s),_s,_H)
def lay(th,s,h):
    """from the flat sheet (angle, way across from the middle, height over the carcass) to its place on the tyre"""
    a=np.abs(s);g=np.where(s<0,-1.,1.);r=np.interp(a,_s,_br)+h*np.interp(a,_s,_nr);z=(np.interp(a,_s,_bz)+h*np.interp(a,_s,_nz))*g;return np.stack([r*np.cos(th),r*np.sin(th),z],-1)
def onto(p,th0,ku,s0=0.,ks=1.,mat=None,name=None,rot=0.):
    """a flat piece (x along the tread, y across, z up from the carcass) laid on the tyre: angle = th0 + x*ku, across = s0 + y*ks. ku and ks both negative turn it by half a turn"""
    e=2e-4;x,y,z=p.V.T
    if rot:c,s=math.cos(rot),math.sin(rot);x,y=x*c-y*s,x*s+y*c
    f=lambda x,y,z:lay(th0+x*ku,s0+y*ks,z);V=f(x,y,z);J=np.stack([(f(x+e,y,z)-f(x-e,y,z))/(2*e),(f(x,y+e,z)-f(x,y-e,z))/(2*e),(f(x,y,z+e)-f(x,y,z-e))/(2*e)],2)
    n=p.N
    if rot:n=np.stack([n[:,0]*c-n[:,1]*s,n[:,0]*s+n[:,1]*c,n[:,2]],1)
    N=nrm(np.einsum('nij,nj->ni',np.linalg.inv(J).transpose(0,2,1),n));uv=np.stack([(th0+x*ku)*.4,s0+y*ks],1);return Piece(V,p.I,N,mat or p.mat,uv,name if name is not None else p.name)
# ---------------------------------------------------------------- the tread, one pitch of one half, millimetres (along, across)
LUGS=dict(
 A=dict(o=[(9,76,3),(17,69,4),(42,72,5),(57,80,4),(60,92,5),(60.5,134,8),(59,165,8),(56,207,4),(49,213,4),(42,207,4),(40,186,5),(34,180,5),(28,186,5),(26,207,4),(19,213,4),(12,207,4),(9.5,165,8),(8,134,8),(8,94,6)],
        step=[((4,100,64,150),3.2,.40),((14,60,46,90),2.6,.34)],sipe=[[(25,79),(25,122)],[(43,82),(43,124)]],scoop=[(34.5,146,7.5,17,.62)],nick=[(60.5,112,4.0,9),(8,112,3.6,8)]),
 B=dict(o=[(80,95,4),(88,86,5),(117,83,5),(128,91,4),(130.5,104,6),(131,134,8),(128.5,165,8),(125,190,5),(116,196,5),(95,196,5),(86,190,5),(82,165,8),(79.5,134,8),(79,106,6)],
        step=[((74,104,136,150),3.2,.40),((92,76,116,94),2.6,.34)],sipe=[[(97,94),(97,125)],[(114,92),(114,125)]],scoop=[(105.5,150,9,16,.62),(105.5,181,6.5,5,.5)],nick=[(131,118,4.,9),(79,118,3.6,8)]),
 C=dict(o=[(1.5,16,4),(9.5,9,4),(12,-7,4),(17.5,-11.5,4),(27,-11.5,4),(32,-6,4),(34,7,5),(40.5,15,4),(39.5,30,7),(59,40,5),(65,50,5),(59,61.5,4),(45,63.5,5),(27,58,8),(7.5,51,5),(1.5,41,5)],
        step=[((-4,18,14,46),3.0,.36),((28,44,60,70),2.8,.36),((40,20,70,46),2.8,.36)],sipe=[[(9,34),(36,40)],[(14,18),(36,22)],[(34,51),(57,52)]],nick=[(22,-11.5,7,3.0),(17,54,7,3.2)]),
 D=dict(o=[(75,17,4),(82,8.5,4),(111,5.5,5),(121,12,4),(123.5,25,4),(114,34,7),(112,53,5),(104.5,61,4),(88,65,5),(78,59,5),(79.5,40,8),(71,29,5)],
        step=[((66,34,84,64),3.0,.36),((108,30,128,60),3.0,.36),((86,0,108,14),2.6,.34)],sipe=[[(80,20),(116,17)],[(83,34),(109,31)],[(84,49),(107,47)]],nick=[(97,7,6,3.0),(71.5,30,4,4)]))
def zig(a,b,per=.0085,amp=.0016):
    a,b=np.array(a,float)*MM,np.array(b,float)*MM;L=np.linalg.norm(b-a);n=max(2,int(round(L/per*2)));t=np.arange(n+1)/n;d=(b-a)/L;w=np.array([-d[1],d[0]]);o=np.where(np.arange(n+1)%2,amp,-amp);o[0]=o[-1]=0;return a+(b-a)*t[:,None]+w*o[:,None]
def seg2(X,Y,p):
    d=np.full(X.shape,1e9,f32)
    for a,b in zip(p[:-1],p[1:]):ex,ey=b-a;wx,wy=X-a[0],Y-a[1];t=np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey),0,1);d=np.minimum(d,(wx-ex*t)**2+(wy-ey*t)**2)
    return np.sqrt(d)
def lug(key,var,h):
    """one lug on the flat sheet; var picks small differences (wear, cuts, how deep the steps sit)"""
    L=LUGS[key];rg=np.random.default_rng(sum(map(ord,key))*100+var);o=[(a*MM,b*MM,c*MM) for a,b,c in L['o']];O,_=fillet(o if area2(np.array([q[:2] for q in o]))>0 else o[::-1],True,6);k=np.r_[True,np.linalg.norm(np.diff(O,axis=0),axis=1)>1e-6];O=O[k];D2=outline(o,.0005,.02)
    wear=.0002+.0003*rg.random();tilt=rg.normal(0,.0015,2);c0=O.mean(0);dr=math.tan(math.radians(5));cd=math.cos(math.radians(5));Z=[zig(*q) for q in L['sipe']];lo2,hi2=O.min(0),O.max(0)
    # chips torn off the edges that meet the ground first: a slanting break, longest in its middle, its floor a little rough
    mo=np.roll(O,-1,0)-np.roll(O,1,0);mo=nrm(np.stack([mo[:,1],-mo[:,0]],1));ok=np.flatnonzero((np.abs(mo[:,0])>.7)&(np.abs(O[:,1])<.128));front=ok[mo[ok,0]<0];cuts=[]
    for _ in range(int(rg.choice([0,1,2,3],p=[.15,.45,.30,.10]))):i=int(rg.choice(front if rg.random()<.75 and len(front) else ok));cuts.append((O[i]+rg.normal(0,.0015,2)*np.array([0,1]),mo[i],rg.uniform(.0028,.0068),rg.uniform(.0005,.0013),rg.uniform(.55,1.0),int(rg.integers(99))))
    def f(P,fine=2):                                                                                                              # fine 0: without hollows, slits and chips, 1: with the hollows, 2: all
        u,s,z=P[:,0],P[:,1],P[:,2];H=HT(s).astype(f32);top=H-wear+(u-c0[0])*tilt[0]+(s-c0[1])*tilt[1]*.4;e=np.clip((hi2[1]*(1) -s)/.010,0,1) if hi2[1]>.15 else 1.
        if hi2[1]>.15:top=top*(.55+.45*e*e*(3-2*e))
        d2=D2(u,s)-.0014;w=(d2-np.maximum(top-z,0)*dr)*cd;t=z-top
        for (nu,ns,ru,rs) in L.get('nick',[]):w=fs(w,(np.sqrt(((u-nu*MM)/ru)**2+((s-ns*MM)/rs)**2)-MM)*min(ru,rs)*.8+np.maximum(top*.35-z,0)*2,.0015)           # a bite out of the upper wall
        g=fi(w,t,.0013)
        for (a,b,c,d),out,frac in L['step']:                                                                                      # a lower step stands out from the wall
            q=box(np.stack([u,s,np.zeros_like(u)],1),((a+c)/2*MM,(b+d)/2*MM,0),((c-a)/2*MM,(d-b)/2*MM,1),.003);st=fi(fi(w-out*MM,q,.0015),z-H*frac,.0010);g=fu(g,st,.0012)
        for (cu,cs,ru,rs,frac) in L.get('scoop',[])*(fine>0):                                                                              # a hollow on the shoulder that throws the mud out
            x,y=(u-cu*MM)/(ru*MM),(s-cs*MM)/(rs*MM);k=np.sqrt(x*x+y*y);q=k*(k-1)/np.maximum(np.sqrt((x/(ru*MM))**2+(y/(rs*MM))**2),1e-3)          # true distance to the oval, the wall leaning out so that the mould comes free
            g=fs(g,fi((q+np.maximum(top-z,0)*.30)*.958,top*(1-frac)-z,.0022),.0014)
        for p in Z*(fine>1):q=np.maximum(seg2(u,s,p)-.00055,(top*.42-z));g=fs(g,q,.00035)
        for (q0,mm,La,dep,al,sd) in cuts*(fine>1):
            x=(u-q0[0])*-mm[1]+(s-q0[1])*mm[0];o=(u-q0[0])*mm[0]+(s-q0[1])*mm[1];near=np.abs(x)<La*1.6
            if not near.any():continue
            w2=np.full(len(u),-1.,f32);xn=x[near];w2[near]=(o[near]*math.cos(al)+t[near]*math.sin(al))+dep*(1-(xn/La)**2)*(1+.25*np.sin(xn*1900+sd))+.00016*np.sin(xn*2600+t[near]*1700+sd)+.00010*np.sin(xn*900-t[near]*3100+sd*2)-.0003
            g=fi(g,np.maximum(w2,-.004),.00035)
        return fu(g,z+.00004,.0042)
    def cut(P):
        u,s,z=P[:,0],P[:,1],P[:,2];return np.where(z<.0009,f(np.stack([u,s,np.full_like(u,.0044)],1))-.0036,-1.)
    def slack(P):                                                                                                                  # deep in a slit, in the foot of the groove and where the skin will be cut away nobody looks closely
        u,s,z=P[:,0],P[:,1],P[:,2];t=z-(HT(s)-wear);d=D2(u,s)-.0014;m=np.interp(d,[-.0045,-.003,.004,.007],[1,1,1.25,5]);return np.where((d<-.003)&(t<-.0016),np.interp(-t,[.0016,.004],[1.2,2.2]),m) if not L.get('scoop') else np.where((d<-.003)&(t<-.0016)&(np.abs(s)<.127),np.interp(-t,[.0016,.004],[1.2,2.2]),m)
    m=.0135;return cast(f,(lo2[0]-m,lo2[1]-m,-.0012),(hi2[0]+m,hi2[1]+m,.0262),h,.00031*max(1,FINE),'tyre',f'lug{key}{var}',far=.0070,cut=cut,fine=.00072*FINE,grow=1.2,slack=slack)
def stones(h):
    """the bars and studs in the grooves that push stones out"""
    def bar(L,w,H):
        f=lambda P:np.maximum(fu(fi(box(P,(0,0,0),(L/2,w/2,H*3),w*.45)-np.maximum(H-P[:,2],0)*.12,P[:,2]-H*(1-.25*np.clip(np.abs(P[:,0])/(L/2),0,1)**2),.0008),P[:,2],.0022),slab(box(P*np.array([1,1,0],f32),(0,0,0),(L/2,w/2,1),w*.45)-.0024-H*.12,P[:,2],-.001,.05))
        return cast(f,(-L/2-.006,-w/2-.006,-.0008),(L/2+.006,w/2+.006,H+.002),h,.0003,'tyre','stone',far=.0045,quiet=True,fine=.0010,grow=1.8,cut=lambda P:-.00005-P[:,2])
    h*=1.4;return bar(.040,.0042,.0050),bar(.017,.0044,.0044)
# ---------------------------------------------------------------- lettering, drawn by us: strokes for the small, cut shapes for the big
FONT={'A':[[(0,0),(2,6),(4,0)],[(.7,2),(3.3,2)]],'B':[[(0,0),(0,6),(3,6),(3.8,5.2),(3.8,3.9),(3,3.1),(0,3.1)],[(3,3.1),(4,2.3),(4,.8),(3.2,0),(0,0)]],'C':[[(4,1),(3,0),(1,0),(0,1),(0,5),(1,6),(3,6),(4,5)]],'D':[[(0,0),(0,6),(2.7,6),(4,4.7),(4,1.3),(2.7,0),(0,0)]],'E':[[(4,0),(0,0),(0,6),(4,6)],[(0,3),(3.2,3)]],'F':[[(0,0),(0,6),(4,6)],[(0,3),(3.2,3)]],
 'G':[[(4,5),(3,6),(1,6),(0,5),(0,1),(1,0),(3,0),(4,1),(4,2.8),(2.3,2.8)]],'H':[[(0,0),(0,6)],[(4,0),(4,6)],[(0,3),(4,3)]],'I':[[(1,0),(1,6)]],'J':[[(0,1),(1,0),(2.6,0),(3.6,1),(3.6,6)]],'K':[[(0,0),(0,6)],[(4,6),(0,2.6)],[(1.3,3.7),(4,0)]],'L':[[(0,6),(0,0),(3.8,0)]],'M':[[(0,0),(0,6),(2.3,2.4),(4.6,6),(4.6,0)]],'N':[[(0,0),(0,6),(4,0),(4,6)]],'O':[[(1,0),(0,1),(0,5),(1,6),(3,6),(4,5),(4,1),(3,0),(1,0)]],
 'P':[[(0,0),(0,6),(3,6),(4,5.1),(4,3.6),(3,2.7),(0,2.7)]],'Q':[[(1,0),(0,1),(0,5),(1,6),(3,6),(4,5),(4,1),(3,0),(1,0)],[(2.4,1.7),(4.2,-.3)]],'R':[[(0,0),(0,6),(3,6),(4,5.1),(4,3.7),(3,2.9),(0,2.9)],[(2.2,2.9),(4,0)]],'S':[[(0,.9),(1,0),(3,0),(4,.9),(4,2.2),(3,3),(1,3.1),(0,3.9),(0,5.1),(1,6),(3,6),(4,5.1)]],'T':[[(2,0),(2,6)],[(0,6),(4,6)]],'U':[[(0,6),(0,1),(1,0),(3,0),(4,1),(4,6)]],'V':[[(0,6),(2,0),(4,6)]],'W':[[(0,6),(1.2,0),(2.5,4),(3.8,0),(5,6)]],'X':[[(0,0),(4,6)],[(0,6),(4,0)]],'Y':[[(0,6),(2,3),(4,6)],[(2,3),(2,0)]],'Z':[[(0,6),(4,6),(0,0),(4,0)]],
 '0':[[(1,0),(0,1),(0,5),(1,6),(2.8,6),(3.8,5),(3.8,1),(2.8,0),(1,0)]],'1':[[(.4,4.8),(1.6,6),(1.6,0)]],'2':[[(0,5),(1,6),(3,6),(4,5),(4,3.8),(0,0),(4,0)]],'3':[[(0,5.2),(1,6),(3,6),(4,5.2),(4,3.9),(3,3.1),(1.6,3.1)],[(3,3.1),(4,2.3),(4,.8),(3,0),(1,0),(0,.8)]],'4':[[(3,0),(3,6),(0,2),(4.2,2)]],'5':[[(4,6),(.4,6),(.2,3.4),(2.8,3.6),(4,2.6),(4,1),(3,0),(1,0),(0,.8)]],'6':[[(3.8,5.2),(3,6),(1,6),(0,5),(0,1),(1,0),(3,0),(4,1),(4,2.4),(3,3.4),(0,3.2)]],'7':[[(0,6),(4,6),(1.4,0)]],'8':[[(1,3.1),(0,3.9),(0,5.2),(1,6),(3,6),(4,5.2),(4,3.9),(3,3.1),(1,3.1),(0,2.2),(0,.9),(1,0),(3,0),(4,.9),(4,2.2),(3,3.1)]],'9':[[(.2,.8),(1,0),(3,0),(4,1),(4,5),(3,6),(1,6),(0,5),(0,3.8),(1,2.8),(4,3)]],
 '.':[[(.4,.1),(.5,.1)]],'/':[[(0,-.4),(3,6.4)]],'-':[[(.3,3),(3,3)]],'+':[[(.2,3),(3.8,3)],[(2,1.2),(2,4.8)]],'(':[[(1.4,-.6),(.4,1),(.4,5),(1.4,6.6)]],')':[[(0,-.6),(1,1),(1,5),(0,6.6)]],'>':[[(0,3),(9,3)],[(6.2,5.4),(9,3),(6.2,.6)]],'*':[[(0,0),(2.4,4.4),(3.4,2.8),(4.6,5.2),(8,0),(0,0)]]}
_gl={}
def glyph(ch,size,H=.00055,w=.62):
    """a small raised letter, size its height: every stroke a low bar with round shoulders and round ends"""
    k=(ch,round(size,5),H,w)
    if k not in _gl:
        r=w*size/12;b=r+H*.32;ps=[];hi=0;S,SN=fillet([(-.00015,-b,0),(H,-(r-H*.02),min(H*.55,r*.5)),(H,r-H*.02,min(H*.55,r*.5)),(-.00015,b,0)],True,2)
        for p in FONT[ch]:
            P=np.array(p,float)*size/6;hi=max(hi,P[:,0].max());shut=np.linalg.norm(P[0]-P[-1])<1e-9
            if shut:P=np.r_[[(P[0]+P[1])/2],P[1:],[(P[0]+P[1])/2]]
            X=bend(np.c_[P,np.zeros(len(P))],r*1.15,size/3,24)
            if not shut:
                f=np.linspace(0,PI/2,5)[:-1];d0,d1=nrm(X[0]-X[1]),nrm(X[-1]-X[-2]);X=np.concatenate([[X[0]+d0*r*math.cos(q) for q in f],X,[X[-1]+d1*r*math.cos(q) for q in f[::-1]]]);s=np.ones(len(X));e=[max(math.sin(q),.06) for q in f];s[:4]=e;s[-4:]=e[::-1]
            else:s=np.ones(len(X))
            ps.append(sweep(X,(S,SN),'tyre',(0,0,1),False,np.stack([.55+.45*np.minimum(1,s*1.5),s],1),name='small'))
        _gl[k]=(join(ps,'small'),hi)
    return _gl[k]
def write(text,th,r,size,side=1,gap=1.25,H=.00055,mid=True,name='small'):
    """a line of small letters round the wall, its middle at angle th, its foot at radius r. side -1: the back of the tyre"""
    s0=s_of_r(r);x=0;L=[]
    for ch in text:
        if ch==' ':x+=size*.55;continue
        g,w=glyph(ch,size,H);L.append((g,x));x+=w+size*gap/6*1.05
    tot=x;off=tot/2 if mid else 0;return [onto(g,th-side*(a-off)*1/r,-side/r,side*s0,-side*1.,name=name) for g,a in L]
def raised(L,holes,z1,top=.0003,foot=.0005,lean=.22,mat='tyre',name='letter',low=-.0003):
    """a flat raised shape with leaning sides, round shoulders and a hollow where it meets the ground. L: corners (x, y, rounding) of its top, holes alike"""
    ps=[];tops=[];a=np.linspace(0,1,4);al=math.atan(lean);e=PI/2-al;prof=[]
    for q in a:f=q*e;prof.append((-top*math.tan(e/2)+top*math.sin(f),z1-top+top*math.cos(f),math.sin(f),math.cos(f)))                        # the shoulder, from the top down
    x0,z0=prof[-1][:2];za=foot*.6;prof.append((x0+(z0-za)*lean,za,math.cos(al),math.sin(al)));x1=prof[-1][0]
    if foot:prof+=[(x1+foot*.35,foot*.16,.75,.66),(x1+foot*.95,.00002,.35,.94)]
    prof.append((prof[-1][0]+.0001,low,.9,.43))
    for i,l in enumerate([L]+list(holes)):
        o,m=fillet(l if area2(np.array([q[:2] for q in l]))>0 else l[::-1],True,4,.004);k=np.r_[True,np.linalg.norm(np.diff(o,axis=0),axis=1)>1e-7];o,m=o[k],m[k]
        if np.linalg.norm(o[0]-o[-1])<1e-7:o,m=o[:-1],m[:-1]
        if i:o,m=o[::-1],-m[::-1]
        n=len(o);V=np.concatenate([np.c_[o+m*q[0],np.full(n,q[1])] for q in prof]);N=np.concatenate([np.c_[m*q[2],np.full(n,q[3])] for q in prof]);j,r=np.meshgrid(np.arange(n),np.arange(len(prof)-1));j2=(j+1)%n;A,B,C,D=[z.ravel() for z in(r*n+j,r*n+j2,(r+1)*n+j2,(r+1)*n+j)];ps.append(Piece(V,np.r_[np.c_[A,C,B],np.c_[A,D,C]],N,mat,None,name));tops.append(o+m*prof[0][0])
    X,F=_tri(tops);ps.append(Piece(np.c_[X,np.full(len(X),z1)],F,np.tile([0,0,1.],(len(X),1)),mat,None,name));return join(ps,name)
def big(ch,h=0):
    """the big letters, 40 mm high, their corners cut: a base plate 1 mm larger all round and the face on it"""
    H=40.;w=9.7;c=9.;ring=lambda W:([(c,0),(W-c,0),(W,c),(W,H-c),(W-c,H),(c,H),(0,H-c),(0,c)],[(w+3,w),(W-w-3,w),(W-w,w+3),(W-w,H-w-3),(W-w-3,H-w),(w+3,H-w),(w,H-w-3),(w,w+3)]);s=[]
    if ch=='N':W=39;q=W-w-1.5;a=[(0,0),(w,0),(w,H*(1-w/q)),(q,0),(W,0),(W,H),(W-w,H),(W-w,H*w/q),(w+1.5,H),(0,H)]
    if ch=='O':W=38;a,i=ring(W);s=[i]
    if ch=='D':W=38;a=[(0,0),(W-c-2,0),(W,c+2),(W,H-c-2),(W-c-2,H),(0,H)];s=[[(w,w),(W-w-4,w),(W-w,w+4),(W-w,H-w-4),(W-w-4,H-w),(w,H-w)]]
    if ch=='I':W=w+1;a=[(0,0),(W,0),(W,H),(0,H)]
    if ch=='Z':W=36;a=[(0,0),(W,0),(W,w),(w+2+(W-w-2)*w/(H-w+1),w),(W,H-w+1),(W,H),(0,H),(0,H-w),((W-w-2)*(H-w-w+1)/(H-w+1),H-w),(0,w-1)]
    if ch=='Y':W=39;a=[(W/2-w/2,0),(W/2+w/2,0),(W/2+w/2,H*.40),(W,H),(W-w-2,H),(W/2,H*.655),(w+2,H),(0,H),(W/2-w/2,H*.40)]
    if ch=='S':W=37;m=H/2;v=w/2;a=[(c,H),(W,H),(W,H-w),(w+2.5,H-w),(w,H-w-2.5),(w,m+v+1),(w+1,m+v),(W-c,m+v),(W,m+v-c+1),(W,c),(W-c,0),(0,0),(0,w),(W-w-2.5,w),(W-w,w+2.5),(W-w,m-v-1),(W-w-1,m-v),(c,m-v),(0,m-v+c-1),(0,H-c)]
    if ch=='T':W=37;a=[(W/2-w/2,0),(W/2+w/2,0),(W/2+w/2,H-w),(W,H-w),(W,H),(0,H),(0,H-w),(W/2-w/2,H-w)]
    if ch=='U':W=38;a=[(0,H),(0,c),(c,0),(W-c,0),(W,c),(W,H),(W-w,H),(W-w,w+3),(W-w-3,w),(w+3,w),(w,w+3),(w,H)]
    def grown(p,g):
        """an outline moved out by g along its sides"""
        p=np.array(p,float);p=p if area2(p)>0 else p[::-1];d=nrm(np.roll(p,-1,0)-p);n=np.stack([d[:,1],-d[:,0]],1);a,b=np.roll(n,1,0),n;return p+g*(a+b)/(1+(a*b).sum(1))[:,None]
    out=[]
    for g,z1,mat,rd,low in((1.1,.00095,'tyre',1.3,-.0003),(-.2,.00130,'tyreLetter',.8,.00080)):
        o=[(x*MM,y*MM,rd*MM) for x,y in grown(a,g)];hs=[[(x*MM,y*MM,rd*MM) for x,y in grown(q,-g)] for q in s];out.append(raised(o,hs,z1,.00030 if g>0 else .00018,.0005 if g>0 else 0,.25,mat,'letter'+ch,low))
    return out,W*MM
# ---------------------------------------------------------------- the carcass
RIBS=[(.3685,.0022,.0011,.0005),(.3435,.0016,.0011,.0004),(.2815,.0014,.0010,.0004),(.2560,.0052,.0034,.0018),(.2620,.0010,.0006,.0003)]     # radius, width, height, softness
def carcass(n=720):
    ds=[]
    for r,w,h,e in RIBS:c=s_of_r(r);ds.append((c,w,h,e))
    S=[np.arange(0,.118,.0075),np.linspace(.118,SMAX,72)]
    for c,w,h,e in ds:
        for q in(-1,1):S.append(c+q*w/2+np.linspace(-e*1.1,e*1.1,7))
    S=np.unique(np.round(np.concatenate(S),6));S=S[(S>=0)&(S<=SMAX)]
    def add(s):
        o=np.zeros_like(s)
        for c,w,h,e in ds:t=np.clip((w/2+e-np.abs(s-c))/(2*e),0,1);o+=h*t*t*(3-2*t)
        return o
    def prof(S,side):
        q=lambda s:np.stack([np.interp(s,_s,_br)+add(s)*np.interp(s,_s,_nr),(np.interp(s,_s,_bz)+add(s)*np.interp(s,_s,_nz))*side],1);X=q(S);e=4e-5;T=nrm(q(np.minimum(S+e,SMAX))-q(np.maximum(S-e,0)));return X,np.stack([-T[:,1]*side*-1,T[:,0]*side*-1],1)
    X,M=prof(S,1);a,b=X[::-1],M[::-1];X2,M2=prof(S[1:],-1);X=np.r_[X2[::-1],X];M=np.r_[M2[::-1],M]
    if (M[:,0]*(X[:,0]-.33)).sum()<0:M=-M
    if M[len(M)//2,0]<0:M=-M
    rg=np.random.default_rng(5);ang=rg.uniform(0,TAU,9);amp=rg.uniform(-.00016,.00022,9);wid=rg.uniform(.012,.035,9)
    def wob(th,r,z):
        q=np.stack([np.cos(th)*r,np.sin(th)*r,z],1);w=(.00010*noise(q,.085,3)+.00004*noise(q,.03,4))*np.clip((.42-r)/.03,0,1)
        for a,m,l in zip(ang,amp,wid):d=(th-a+PI)%TAU-PI;w=w+m*np.exp(-(d*r/l)**2)*np.clip((.42-r)/.03,0,1)          # where the plies meet under the rubber
        return w*np.clip((r-.236)/.01,0,1)
    # moved along the smooth wall's own direction, not the ribs': beside a rib the skin would fold over itself
    B=lambda S,side:np.stack([np.interp(S,_s,_nr),np.interp(S,_s,_nz)*side],1);D=np.r_[B(S[1:],-1)[::-1],B(S,1)];p=turn((X,M),n,'tyre',name='carcass');m=len(X);th=TAU*np.arange(n+1)/n;D=np.stack([D[None,:,0]*np.cos(th)[:,None],D[None,:,0]*np.sin(th)[:,None],np.broadcast_to(D[None,:,1],(n+1,m))],-1).reshape(-1,3)
    p.V=p.V+D*wob(np.repeat(th,m),np.tile(X[:,0],n+1),np.tile(X[:,1],n+1))[:,None];p.N=seamN(p,n,m);return p
def knurl(r0,r1,side,pitch=.0023,h=.0008,lean=.55):
    """a band of fine slanting ridges"""
    n=int(TAU*(r0+r1)/2/pitch);s0,s1=s_of_r(r1),s_of_r(r0);ys=np.array([0,.0009,.0016]);ys=np.r_[ys,np.linspace(.004,(s1-s0)-.004,3),(s1-s0)-ys[::-1]];e=np.array([-.0003,.0002,1,1,1,1,1,.0002,-.0003]);ph=np.array([0,.30,.42,.70,.82]);ht=np.array([.12,1,1,.12,.06]);th=(np.arange(n)[:,None]+ph[None]).ravel()/n*TAU;hh=np.tile(ht,n);m=len(ys)
    s=(s0+ys)[None]*np.ones((len(th),1));t=th[:,None]+side*lean*(ys-ys.mean())[None]/((r0+r1)/2);z=np.where(e[None]<.5,e[None],h*hh[:,None]);V=lay(t,side*s,z).reshape(-1,3);k=len(th);i,j=np.meshgrid(np.arange(k),np.arange(m-1),indexing='ij');i2=(i+1)%k;a,b,c,d=(i*m+j).ravel(),(i2*m+j).ravel(),(i2*m+j+1).ravel(),(i*m+j+1).ravel();I=np.r_[np.c_[a,b,c],np.c_[a,c,d]];I=I if side>0 else I[:,::-1]
    return Piece(V,I,None,'tyre',None,'knurl')
def ground(p):
    """the faces that meet the road are a material of their own: rubbed rough and a little greyer. Its border wanders along the rounded edges and round the shoulder"""
    def w(P):
        z=np.abs(P[:,2]);r=np.hypot(P[:,0],P[:,1]);T=np.interp(z,[0,.02,.06,.09,.112,.136],[.4697,.4695,.4690,.4681,.4668,.4654]);return np.minimum(r-T+.0012,.1392+.0016*noise(P,.0075,32)-z)+.0003*noise(P,.0032,31)
    return cutby(p,w,'tyreWorn')
def build():
    t0=time.time();new();materials();h=.0005*FINE;rg=np.random.default_rng(37);out=[];var=int(os.environ.get('VAR','3'))
    out.append(carcass(480))
    K={(k,v):lug(k,v,h) for k in LUGS for v in range(var)}
    st=stones(.0005*max(1,FINE*.8));seq=np.array([1,.94,1.07,1,1.07,.94,1,1.07,.94,.94,1.07,1,.94,1,1.07,.94,1.07,1,.94,1]);seq=seq/seq.sum()*TAU;at=np.r_[0,np.cumsum(seq)]
    phase=80./142.5
    for side in(1,-1):
        for i in range(NP):
            ku=seq[i]/(142.5*MM)
            for k in LUGS:
                v=int(rg.integers(var))
                # the other half is the same tread turned by half a turn: along and across both run backwards
                if side>0:th0,q=at[i],ku
                else:th0,q=at[i]+seq[i]*phase,-ku
                out.append(onto(K[k,v],th0,q,0,side,name=f'lug{side}{i}{k}'))
            for g,a,b,rot in((st[0],69.8,122,PI/2),(st[0],140.2,122,PI/2),(st[1],69,74,.5),(st[1],138,58,1.25)):
                th0=at[i] if side>0 else at[i]+seq[i]*phase
                sg=1 if side>0 else -1;c=onto(g,th0+sg*a*MM*ku,sg*ku if False else sg/R0,sg*b*MM,sg,name=f'stone{side}{i}',rot=rot);out.append(c)
    print(f'  tread laid, {time.time()-t0:.0f} s')
    # the wall: knurled band, big letters, small letters
    L={ch:big(ch) for ch in 'NOIZYSTUD'}
    for side in(1,-1):
        out.append(knurl(.3475,.3625,side))
        for th in(PI/2,-PI/2):
            r=.2915;x=0;row=[]
            for ch in 'NOIZY STUDIO':
                if ch==' ':x+=.026;continue
                (a,b),w=L[ch];row.append((a,b,x));x+=w+.0078
            tot=x-.0078
            for a,b,x in row:
                rr=r+.020
                for q in((a,b) if side>0 else (a,b.copy('tyre'))):out.append(onto(q,th-side*(x-tot/2)/rr,-side/rr,side*s_of_r(r),-side*1.,name='letter'))
        for a,txt in((0,'MUD'),(PI,'MUD')):out+=write(txt,a+0,.3005,.022,side,2.2,.0010)+write('*',a-side*.17,.302,.013,side,H=.0009)+write('*',a+side*.17,.302,.013,side,H=.0009)
        out+=write('37X12.50R17 LT  124Q  M+S',PI/2,.2690,.0088,side)
        if side>0:out+=write('LOAD RANGE D  TUBELESS RADIAL',-PI/2,.2690,.0066,side)
        if side>0:out+=write('TREAD 5 PLIES 2 STEEL 2 POLYESTER 1 NYLON   SIDEWALL 3 PLIES POLYESTER',0,.2700,.0042,side)+write('MAX LOAD 1600 KG AT 450 KPA (65 PSI) COLD   NOIZY STUDIO PRODUCTIONS',PI,.2700,.0042,side)
        # no arrow and no word for the way it rolls: the tread is the same both ways, and the left wheels are this model turned round
        if side>0:out+=write('MUD AND ROCK',-side*.36 if side>0 else .36,.3190,.0062,side)+write('MUD AND ROCK',PI-side*.36,.3190,.0062,side)+write('SALT PAN SERIES',0,.3275,.0062,side)+write('SALT PAN SERIES',PI,.3275,.0062,side)
    # marks of the mould: eight broken threads across the tread and the shoulder where its parts met, short stubs where the air went out
    sm=s_of_r(.412);th3=(np.array([(.00017,0),(.00009,.00024),(0,.00030),(-.00009,.00024),(-.00017,0),(0,-.00015)]),nrm(np.array([(.9,.4),(.6,.8),(0,1.),(-.6,.8),(-.9,.4),(0,-1.)])))
    for k in range(8):
        th=k*TAU/8+.13;x=-sm+rg.uniform(0,.01)
        while x<sm:
            l=min(rg.uniform(.007,.034),sm-x)
            if l>.004:
                n=max(6,int(l/.0022));s=x+np.linspace(0,l,n);X=lay(th+.00030*np.sin(s*60)+.00012*np.sin(s*410+k),s,np.full(n,-.00004));e=np.minimum(np.arange(n),np.arange(n)[::-1])/2.;p=sweep(X,th3,'tyre',nrm(np.array([math.cos(th),math.sin(th),.3*np.sign(x)])),True,scale=np.stack([np.clip(e,.1,1)*rg.uniform(.6,1.1),np.ones(n)],1),name='seam');out.append(p)
            x+=l+rg.uniform(.002,.016)*(1+3*(rg.random()<.2))
    stub=lambda H,l:turn([(.0016,-.0004,0),(.0011,.0004,.0004),(.00062,.0007,.0004),(.00056,H,.0002),(0,H,0)],10,'tyre',3).mul(np.array([[1,0,l],[0,1,l*.4],[0,0,1.]]))
    for side in(1,-1):
        for r,n in((.3400,24),(.2855,16),(.3775,40)):
            for k in range(n):
                if rg.random()<.25:continue
                th=k*TAU/n+rg.normal(0,.004)+.05
                if r!=.3775 and abs(math.sin(th))>.60 and r<.34:continue
                p=stub(rg.choice([.0008,.0012,.0021,.0032],p=[.4,.3,.2,.1]),rg.normal(0,.25));out.append(onto(p,th,1/r,side*s_of_r(r),1,name='stub'))
    out=[q for p in out if p.nt for q in (ground(p) if p.name[:3]=='lug' else [p])];save('tyre',out);print(f'tyre done in {time.time()-t0:.0f} s');return out
def materials():
    mat('tyre','rubber',(.0145,.0145,.0155),rough=.76,spec=.26,bump=dict(type='grain',size=.0011,depth=.00006));mat('tyreWorn','rubber',(.0190,.0185,.0180),rough=.84,spec=.22,bump=dict(type='cast',size=.0019,depth=.00020));mat('tyreLetter','rubber',(.0175,.0175,.0185),rough=.66,spec=.30,bump=dict(type='grain',size=.0011,depth=.00004))
if __name__=='__main__':build()
