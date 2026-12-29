"""The skies of the films, at the size of a film. This is the film's own sky maker (lantern-engine, drive/sky/make.py: real air, real clouds, worked out once and kept as a picture all
round) with only the skies the game has, made for a picture of 8192 x 2048 instead of 2048 x 512. The same clouds stand at the same places: everything in it goes by kilometres and by the
angle in the sky, nothing by the dot, so a larger picture only shows more of them. What is new for the large one: the torn edges of the high lumps and the threads of the Milky Way go on
into finer sizes, and the tables of the clear air are closer meshed. air.c works out the air, clouds.c the clouds, milky.c the Milky Way, range.c the far land.
   across: atan(z,x)/2pi, the sun stands in the middle; up: the square root of the height, bottom row the horizon.
Used by ../make_film_skies.py."""
import ctypes as ct,hashlib,os,subprocess
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));TAU=2*np.pi;P=lambda a:a.ctypes.data_as(ct.c_void_p);W,H=8192,2048;TMP=None;C=None;KEEP=[];rgb=lambda *a:np.array(a,np.float32)
def build(tmp,threads):
    """tmp: a folder for what is worked out once"""
    global C,TMP;TMP=tmp;os.makedirs(tmp,exist_ok=True);so=os.path.join(tmp,'clouds.so');src=[os.path.join(HERE,n) for n in ('air.c','clouds.c','milky.c','range.c')]
    if not os.path.exists(so) or any(os.path.getmtime(f)>os.path.getmtime(so) for f in src):subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-w','-o',so+'.new',src[1],'-lm','-lmvec']);os.replace(so+'.new',so)
    C=ct.CDLL(so);f,i,p=ct.c_float,ct.c_int,ct.c_void_p
    C.heap_add.argtypes=[f,f,p,i]+[f]*7+[ct.c_uint];C.sheet_add.argtypes=[i,p,i]+[f]*6;C.sheet_tint.argtypes=[f]*3;C.picture.argtypes=[p,i,i,i,p,f];C.air_make.argtypes=[p,i];C.streaks.argtypes=[p,p,p,p,i,i,f];C.air_size.argtypes=[i,i,i];C.air_night.argtypes=[p];C.near2.argtypes=[p,i,i,p,p,i,p,p,p]
    C.milky.argtypes=[p,p,i,i,p];C.grain.argtypes=[p,i,i,p,ct.c_double]+[f]*4+[ct.c_uint];C.range_make.argtypes=[p,i,i,i,p,i];C.lamp_set.argtypes=[f,f,p,p,f,f];C.sheet_where.argtypes=[f]*4;C.phase_blunt.argtypes=[f];C.set_threads.argtypes=[i]
    C.set_threads(threads);C.noise_make()

# ---------- what clouds are made of ----------
def field(rng,n,lo,hi,beta=1.5,sx=1.):
    """soft random hills that repeat: waves between lo and hi to the picture, the long ones stronger; mean 0, spread 1"""
    k=np.fft.fftfreq(n)*n;kx,ky=np.meshgrid(k*sx,k);r=np.hypot(kx,ky);r[0,0]=1;w=r**-beta*(r>=lo)*np.exp(-(r/hi)**4);w[0,0]=0;a=np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))*w).real.astype(np.float32);return a/a.std()
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def cirrus(seed,cover=.0,n=2048,wave=.26,tail=34.):
    """combed threads: seeds of ice drawn out along a wavy wind, thick here and there and gone elsewhere"""
    r=np.random.default_rng(seed);psi=field(r,n,1,4,2.6)+.22*field(r,n,4,14,2.);dy,dx=np.gradient(psi);s=n/40;vx=1.+wave*2*dy*s;vy=-wave*2*dx*s;l=np.hypot(vx,vy)+.25;vx,vy=[(a/l*3.).astype(np.float32) for a in (vx,vy)]
    def comb(a,f):o=np.zeros((n,n),np.float32);a=np.ascontiguousarray(a.astype(np.float32));C.streaks(P(o),P(a),P(vx),P(vy),n,int(np.ceil(np.log2(max(f*3.2,16)/16))),f);return o
    fine=comb(field(r,n,30,420,.35),tail);fine/=fine.std();mid=comb(field(r,n,6,60,1.),tail*.7);mid/=mid.std();heads=comb(np.maximum(field(r,n,14,160,.6)-1.9,0),tail*1.5);heads/=heads.std()
    tuft=field(r,n,8,90,1.3);big=comb(field(r,n,2,22,1.5),n*.10);big=.75*big/big.std()+.55*field(r,n,1.5,6,1.8);c=sm(-.7,1.9,big+cover+.45*mid+.30*tuft);a=c*(.30+.22*np.exp(.42*fine)+.20*np.maximum(heads,0)**.8)*np.exp(.35*mid+.12*tuft);a=np.maximum(a-.05,0)
    th=comb(field(r,n,10,900,.72),tail*2.6);th=th/th.std()+.55*field(r,n,5,300,1.25);th=np.exp(.60*th/th.std());return np.ascontiguousarray(np.stack([(lambda q:q/(1+q*.28)*1.28)(a/np.percentile(a,97)),(lambda q:q/(1+q*.15)*1.15)(th/th.mean())]).astype(np.float32))
def cells(seed,per=46,n=2048,cover=.2):
    """rows of small rounded lumps with blue gaps between them (altocumulus): how high each one bulges"""
    r=np.random.default_rng(seed);m=per*per;q=(np.stack(np.meshgrid(np.arange(per),np.arange(per)),-1).reshape(-1,2)+r.uniform(.12,.88,(m,2)))/per
    for _ in range(2):  # push neighbours apart, so that the lumps are of one family
        q=q%1.;e=q[:,None]-q[None];e-=np.rint(e);d=np.sqrt((e*e).sum(-1));i=np.argsort(d,1,kind='stable')[:,:7];d=np.take_along_axis(d,i,1);v=(q[:,None]-q[i[:,1:]]+.5)%1.-.5;q=q+(v*np.maximum(1.05/per-d[:,1:],0)[...,None]/np.maximum(d[:,1:],1e-6)[...,None]).sum(1)*.35
    y,x=np.mgrid[0:n,0:n].astype(np.float32)/n;w1,w2=field(r,n,2,7,1.9),field(r,n,2,7,1.9);s1_,s2_=field(r,n,30,120,1.2),field(r,n,30,120,1.2);X=np.ascontiguousarray((x+w1*.020+s1_*.0022)%1.);Y=np.ascontiguousarray((y+w2*.020+s2_*.0022)%1.)
    q=np.ascontiguousarray(q%1.);d0,d1,i=np.zeros((n,n),np.float32),np.zeros((n,n),np.float32),np.zeros((n,n),np.int32);C.near2(P(q),m,per,P(X),P(Y),n*n,P(d0),P(d1),P(i));d0*=per;d1*=per;size=r.uniform(.62,1.0,m)[i]
    big=field(r,n,1.5,6,1.7);mid=field(r,n,6,26,1.2);c=big*.55+mid*.30+cover;k=np.clip(.62+.34*c,.0,1.05)*size;h=1-(d0/np.maximum(k*.80,.05))**2;e=np.clip((d1-d0)*3.2,0,1);h=np.minimum(h,e*1.2-.12)
    a=np.maximum(h,0)**.75*sm(-1.1,.35,c);return np.ascontiguousarray(a.astype(np.float32))
def banks(seed,n=2048,cover=0.,waves=30,wide=5.,holes=.30):
    """long banks with a rippled underside, torn at the edges: how much each place sags"""
    r=np.random.default_rng(seed);b=field(r,n,2,14,1.7,sx=wide)+.42*field(r,n,8,60,1.4,sx=2.2);w=field(r,n,2,9,1.9);y,x=np.mgrid[0:n,0:n].astype(np.float32)/n
    rip=.5+.5*np.sin(TAU*(waves*x+int(waves*.35)*y)+2.3*w+.9*field(r,n,6,30,1.5));c=sm(-.25,1.5,b+cover);a=c*(.62+.46*rip*sm(-.6,.8,field(r,n,2,8,1.6)))-holes*np.maximum(field(r,n,16,140,1.1),0)*(1-.55*c);return np.ascontiguousarray(np.clip(a,0,1.15).astype(np.float32))
def broken(seed,cover=0.,n=2048):
    """low cloud torn into rags and islands of every size, thick in the middle and thin at the edges"""
    r=np.random.default_rng(seed);f=field(r,n,2,8,1.6)*.58+field(r,n,8,44,1.0)*.62+field(r,n,30,200,1.05)*.30;return np.ascontiguousarray((sm(.10,2.7,f+cover)**.78*1.15).astype(np.float32))
def heap(rng,w,h,base,turrets=8,gens=2,squash=1.,lean=0.,flare=0.,spread=.75):
    """a cumulus of balls, w wide and h high (km), standing on base: columns of balls, balls out of those, balls out of those"""
    B=[]
    def grow(b,g):
        if g==0:return
        for _ in range(rng.integers(5,9)):
            a=rng.uniform(0,TAU);c=rng.uniform(-.25,1);q=np.sqrt(1-c*c);r=b[3]*rng.uniform(.34,.58);k=b[3]*rng.uniform(.78,.98);p=[b[0]+k*q*np.cos(a),b[1]+k*c*b[4],b[2]+k*q*np.sin(a),r,1.]
            if p[1]>base-.2*r:B.append(p);grow(p,g-1)
    for i in range(turrets):
        a=rng.uniform(0,TAU);q=np.sqrt(rng.uniform(0,1));x=q*np.cos(a)*w*.5*.7;z=q*np.sin(a)*w*.5;H=h*(1-spread*q**1.2)*rng.uniform(.55,1.);r0=min(w*rng.uniform(.11,.18),h*.42)*(1-.25*q)
        if i==0:x=0;z=rng.uniform(-.2,.2)*w;H=h;r0=min(w*.17,h*.4)
        y=base+r0*.35
        while True:
            f=(y-base)/max(H,1e-3);r=r0*(1.08-.45*f+flare*max(0,f-.6))*rng.uniform(.82,1.12);b=[x+lean*(y-base)+rng.normal()*.12*r,y,z+rng.normal()*.15*r,r,squash]
            if y+r*.9>base+H:
                r=max(.45*r,min(r,base+H-y))
                if r>.25*r0:b[3]=r;B.append(b);grow(b,gens)
                break
            B.append(b);grow(b,gens);y+=r*rng.uniform(.65,.95)
    # a wide low foot, so that it stands on one flat floor
    for _ in range(int(6+w)):
        a=rng.uniform(0,TAU);q=np.sqrt(rng.uniform(0,1));r=min(w*.09,h*.22)*rng.uniform(.6,1.2);b=[q*np.cos(a)*w*.42,base+r*.4,q*np.sin(a)*w*.55,r,.8];B.append(b);grow(b,min(gens,1))
    return np.ascontiguousarray(np.array(B,np.float32))
def stand(rng,az,dist,w,h,base,fine=1.,**k):
    """put a heap at az degrees from the sun (+ to the right), dist km off."""
    a=float((np.pi+np.radians(az))%TAU);px=TAU/8192*dist;B=heap(rng,w,h,base,**k);C.heap_add(a,dist,P(B),len(B),float(max(max(w,h)/210,px*1.2)/fine),float(np.clip(w/9,.12,1.5)),.55,45. if w>1.5 else 30.,float(np.clip(px*1.1,.022,.09)),base,.35,int(rng.integers(1<<30)))
def sheet(kind,tex,size,h,thick,sig,turn,far=420.,tint=(1.,1.,1.)):KEEP.append(tex);C.sheet_add(kind,P(tex),tex.shape[-1],size,h,thick,sig,turn,far);C.sheet_tint(*tint)
def kept(n,make):
    """worked out once, kept in the folder"""
    f=os.path.join(TMP,n+'.npy')
    if not os.path.exists(f):np.save(f+'.new.npy',make());os.replace(f+'.new.npy',f)
    return np.ascontiguousarray(np.load(f))

# ---------- the skies ----------
# air: the sun's height in degrees; haze: how much, and how high it reaches (km); dust: the thin veil 19 km up that turns twilights rose;
# ozone (x normal); warm: how much of the evening's yellow the film stock keeps out; teal: how far orange leans to coral and blue to teal; rich: how strong the colours are
def air(sun,haze=.06,high=1.4,dust=.01,ozone=1.2,ground=.35,thin=1.,warm=-.4,teal=.6,rich=1.2,g=(.72,.92,.2),night=False):
    C.air_size(361 if night else 1081,361,384);C.heaps_clear();C.sheets_clear();C.beams(0);C.phase_blunt(0);KEEP.clear();p=np.array([np.radians(sun),haze,high,g[0],g[1],g[2],dust,ozone,ground,thin,warm,teal,rich],np.float32);C.air_make(P(p),512 if night else 1024);C.air_clear()
def line(r,n,near=95,far=175,w=(6,16),h=(1.4,4.6),base=1.5):
    """a broken line of far clouds along the edge of the world"""
    for i in range(n):stand(r,r.uniform(-180,180),r.uniform(near,far),r.uniform(*w),r.uniform(*h),base,turrets=7,gens=1)
def families(r,n,near=26,far=58,w=(1.,5.2),clear=6,flat=(.28,.5),base=1.45):
    """nearer ones, small and ragged, that stand together"""
    for i in range(n):
        a0=r.uniform(-180,180);d0=r.uniform(near,far)
        for j in range(r.integers(2,6)):
            az=a0+r.normal()*9;x=r.uniform(*w)
            if abs(az)>clear:stand(r,az,d0*r.uniform(.85,1.2),x,x*r.uniform(*flat),base,turrets=6)
def dusk():
    r=np.random.default_rng(21);air(1.7,haze=.045,high=1.5,dust=.03,ozone=1.4,warm=-.5,rich=1.15,teal=.72)
    for az,d,w,h in [(36,78,17,7.6),(-55,92,24,8.6),(-86,60,13,5.6),(101,96,22,8.4),(143,72,15,6.8),(-140,99,20,8.6),(172,86,19,7.4),(-22,124,16,6.2),(66,112,14,6.4),(-112,118,18,7.4)]:stand(r,az,d,w,h,1.5,turrets=11)  # the great ones, far off
    line(r,54);families(r,13);sheet(0,kept('dusk-c',lambda:cirrus(4,cover=-.15,n=3072)),98,11.6,.09,1.7,.5,tint=(1.42,.88,.60));C.beams(1);return dict(level=.32,film=(.035,.035),veil=(.27,(1.,.58,.33),(.88,.56,.56),.045))
def ember():
    r=np.random.default_rng(8);air(-1.35,haze=.05,high=1.6,dust=.045,ozone=1.5,warm=-.45,rich=1.05,teal=.78)
    line(r,16,near=130,far=200,h=(.35,.9),w=(8,20),base=1.2);sheet(1,kept('ember-b',lambda:banks(5,cover=-.35)),110,5.4,.30,7.,1.45);sheet(0,kept('ember-c',lambda:cirrus(11,cover=.0,n=3072)),90,9.2,.08,1.7,1.0,tint=(1.2,.95,.75));return dict(level=.22,film=(.10,.055),veil=(.42,(1.,.44,.20),(.66,.42,.52),.05))
def blue():
    r=np.random.default_rng(3);air(-7.6,haze=.05,high=1.8,dust=.05,ozone=1.35,warm=-.4,rich=1.,teal=.7)
    line(r,14,near=130,far=200,h=(.35,.8),w=(8,20),base=1.2);sheet(1,kept('blue-b',lambda:banks(12,cover=-1.2,wide=7.)),130,3.4,.16,9.,1.5);sheet(0,kept('blue-c',lambda:cirrus(17,cover=-1.,n=3072)),90,8.6,.07,1.5,1.3);return dict(level=.055,film=(.17,.24),veil=(.16,(.95,.42,.46),(.30,.36,.55),.05))

# the tropical night: 'stars' and 'moon' are one place. Where things stand, in degrees from the middle of the picture (the last glow), + to the right
PLACE=dict(glow=0.,cone=-17.,milky=50.,storm=104.,moon=-124.,isles=-146.);MW=[0.,10.5,52.]   # the bright middle of the Milky Way: its place (PLACE.milky), height, and how steeply the band climbs to the right (degrees)
def rows():v=(np.arange(H)+.5)/H;return v*v*np.pi/2
def off(deg):a=(np.arange(W)+.5)/W*TAU-np.pi-np.radians(deg);return np.abs((a+np.pi)%TAU-np.pi)
def night_air(rose=1.,moon=0.,lift=1.):
    """the clear sky, painted by hand after photographs: indigo above, violet lower, over the sunset a thin band of rose. Light as it stands in the picture"""
    air(-16,haze=.05,high=1.1,dust=.0,ozone=1.2,night=True);h,w=512,361;v=(np.arange(h)+.5)/h;el=(v*v*np.pi/2)[:,None,None];a=(np.arange(w)/(w-1)*np.pi)[None,:,None];e=np.degrees(el)
    c=rgb(.00200,.00260,.0116)+rgb(.0032,.0021,.0105)*np.exp(-(e/24)**1.2)+rgb(.0068,.0034,.0105)*np.exp(-(e/7.)**1.15)     # indigo, blue-violet, violet
    s=np.exp(-(a/.72)**2);t=np.exp(-(a/1.65)**2)
    c=c*(1-min(rose,1)*.55*s*np.exp(-(e/3.2)**1.3)*rgb(.4,.8,1.))+rose*(t*rgb(.0052,.0008,.0050)*np.exp(-(e/9.)**1.3)+s*rgb(.0190,.0021,.0062)*np.exp(-(e/3.4)**1.35)+s*rgb(.056,.0110,.0070)*np.exp(-(e/1.35)**1.25)+.35*t*rgb(.016,.0026,.0062)*np.exp(-(e/1.5)**1.3))
    c=c*(1-.30*np.exp(-(e/.55)**1.4)*(1-.6*s))*lift   # the lowest air is thick and a little darker
    c=np.ascontiguousarray(np.broadcast_to(c,(h,w,3)).astype(np.float32));KEEP.append(c);C.air_night(P(c))
def grade(o):
    """as such pictures are developed: richer colours, the dark lanes a little deeper"""
    l=o@rgb(.25,.6,.15);l=l[...,None];o=np.maximum(l+(o-l)*1.9,0);return o*(l/(l+.012))**.85*1.75
def milky_way():
    """the Milky Way and the faint stars, without the air before them"""
    par=rgb(np.pi+np.radians(PLACE['milky']+MW[0]),np.radians(MW[1]),np.radians(MW[2]))
    def make():o=np.zeros((H,W,3),np.float32);d=np.zeros((H,W),np.float32);C.milky(P(o),P(d),W,H,P(par));o=grade(o*.052);g=np.zeros((H,W,3),np.float32);C.grain(P(g),W,H,P(d),2.4e6,np.radians(.028),.0006,.80,34.,5);o+=g*.00045;return o.astype(np.float16)
    return kept(f"milky-{W}-{hashlib.md5(open(os.path.join(HERE,'milky.c'),'rb').read()).hexdigest()[:8]}",make).astype(np.float32)
def behind(k=1.):
    """what stands behind the air: the thick low air dims it and warms it"""
    o=milky_way();s=np.sin(rows())[:,None,None].astype(np.float32);o*=(k*np.exp(-.105/(s+.040))*np.exp(-rgb(0,.012,.042)/(s+.035))).astype(np.float32);return o
def far_heaps(r,skip=()):
    """tropical cumulus along the edge of the world, 60 to 150 km off, some of them towering"""
    for az,d,w,h in [(-41,92,20,6.6),(-33,120,16,5.2),(21,112,18,5.4),(31,84,11,3.9),(83,104,21,6.8),(74,132,15,5.0),(136,96,18,6.2),(151,126,20,6.4),(-74,108,19,6.3),(-88,88,12,4.3),(-168,98,20,6.6),(172,124,15,5.2)]:
        if not any(abs(az-b)<c for b,c in skip):stand(r,az,d,w,h,.9,.72,turrets=10,spread=.62)
    for i in range(40):   # and low banks of small ones, long and flat-footed
        az=r.uniform(-180,180);d=r.uniform(84,170);w=r.uniform(9,24);h=r.uniform(.8,2.1)
        if not any(abs(az-b)<c for b,c in skip):stand(r,az,d,w,h,.9,.72,turrets=9,gens=2 if h>1.4 else 1,squash=.8,spread=.45)
def LAND():
    """the far land: az, distance, half width, half depth, height (km), volcano or chain, roughness, number"""
    c=PLACE['cone'];i=PLACE['isles'];A=lambda a:float((np.pi+np.radians(a))%TAU)
    return np.array([[A(c),62,15.,14,3.7,1,1,3],[A(c-7.5),86,11,9,1.7,1,1,5],[A(c+8.5),64,7,4,.62,0,1.2,8],[A(c-14),98,13,5,1.0,0,1.,2],[A(c+16),110,9,5,.95,0,1.,12],
                     [A(i),58,8,4,.80,0,1.1,4],[A(i+11),92,13,10,2.3,1,1,9],[A(i-10),74,9,4,.85,0,1.,6],[A(i+25),120,14,6,1.25,0,1.,14],
                     [A(88),104,12,5,1.05,0,1.,7],[A(70),82,6,3,.55,0,1.3,16],[A(128),66,6,4,.72,0,1.1,11],[A(178),100,14,6,1.3,0,1.,13]],np.float32)
def lamp(az,el,lo,hi,a,b):C.lamp_set(float(az),float(el),P(lo),P(hi),a,b)
def ang(az,el):
    """the angle (radians) between every dot and one place in the sky"""
    e=rows()[:,None];return np.arccos(np.clip(np.sin(e)*np.sin(el)+np.cos(e)*np.cos(el)*np.cos(off(np.degrees(az-np.pi)))[None],-1,1))[...,None].astype(np.float32)
def gap(tex,size,turn,x,z,r0,r1):
    """slide a sheet so that a hole in it, r0 km wide with cloud round it out to r1, stands at x z"""
    n=tex.shape[0];s=n//256;q=tex.reshape(256,s,256,s).mean((1,3));k=(np.arange(256)+128)%256-128;a,b=np.meshgrid(k,k);r=np.hypot(a,b)*size/256;d=(r<r0)*1.;e=((r>r0*1.3)&(r<r1))*1.;f=np.fft.fft2(q);g=lambda m:np.fft.ifft2(f*np.conj(np.fft.fft2(m/m.sum()))).real
    v=g(e)-3.5*g(d);j,i=np.unravel_index(np.argmax(v),v.shape);u,w=(x*np.cos(turn)+z*np.sin(turn))/size%1*256,(-x*np.sin(turn)+z*np.cos(turn))/size%1*256;return np.ascontiguousarray(np.roll(tex,(int(round(w-j))*s,int(round(u-i))*s),(0,1)))
ROSE=(np.pi,np.radians(1.2),rgb(.05,.010,.016),rgb(.44,.115,.150),.004,.032)
def stars():
    r=np.random.default_rng(12);night_air();lamp(*ROSE);C.phase_blunt(.5);far_heaps(r,[(PLACE['cone'],6)]);return dict(fix=1,level=.0075,back=behind())
def moon():
    """an hour later: the last glow is gone, a big moon low over the islands, broken cloud round it (the light round the moon is not in it: the moon stands where the clock says)"""
    r=np.random.default_rng(12);el,col=np.radians(13.),rgb(.86,.93,1.12);az=np.pi+np.radians(PLACE['moon']);night_air(rose=.13,lift=1.12);lamp(az,el,col*.07,col*.17,-.02,.03);C.phase_blunt(1.);far_heaps(r,[(PLACE['cone'],6)])
    def at(h):q=h/np.tan(el);return float(q*np.cos(az)),float(q*np.sin(az))
    x,z=at(3.3);sheet(1,gap(broken(9,-.35),38,.6,x,z,1.45,4.6),38,3.3,.50,8.5,.6,150.);C.sheet_where(x*1.3,z*1.3,9.,34.)
    x,z=at(9.);sheet(0,kept('moon-c',lambda:cirrus(23,cover=-.7,n=2048)),70,9.,.07,.42,2.6,300.);C.sheet_where(x,z,14.,50.)
    a=np.degrees(ang(az,el));return dict(fix=1,level=.0075,back=behind(.42)*(1-.75*np.exp(-a/28)),lim=.26)
# one day at the same place: the sun climbs out of the middle of the picture, right over where the last glow stood
# sun's height: brightness, how violet (the rose and purple before sunrise), high dust, haze
DAY={-10:(.024,1.,.05,.05),-7:(.060,1.,.06,.05),-4.5:(.125,.85,.06,.05),-2:(.21,.55,.05,.045),0.7:(.31,.28,.04,.04),4:(.60,.10,.02,.03),12:(1.2,.0,.01,.024),35:(2.1,.0,.0,.020),78:(2.8,.0,.0,.020)}
def day(e,plain=False):
    """plain: the same sky without the bright glow round the sun: the game draws the sun itself and moves it"""
    level,violet,dust,haze=DAY[e];r=np.random.default_rng(12);low=float(np.clip((12-e)/12,0,1))
    air(e,haze=haze,high=1.4,dust=dust,ozone=1.35,warm=-.45*low+.65*(1-low),rich=1.08+.20*(1-low),teal=.62*low+.22*(1-low),**(dict(g=(.25,.25,0.)) if plain else {}))
    far_heaps(r,[(PLACE['cone'],6)]);sheet(0,kept('threads',lambda:cirrus(4,cover=-.35,n=3072)) if e<8 else kept('wisps',lambda:cirrus(4,cover=-1.15,n=3072)),98,11.6,.09,1.5 if e<8 else 1.0,.5,tint=(1.12+.23*low,1.12-.22*low,1.12-.47*low))
    if e>8:families(np.random.default_rng(17),16,near=22,far=62,w=(1.6,6.),clear=4,flat=(.30,.55),base=.9)     # by day the trade wind's own clouds: small white heaps
    sheet(1,kept('lumps',lambda:cells(6,per=64,cover=-1.05)),30,5.2,.12,4.0,.9,150.,tint=(1+.2*low,1-.06*low,1-.18*low))
    def after(o):
        if violet:   # what is teal in clean air is violet in the tropics' damp one: a little red and blue in, green out, most where it is dark
            q=o[...,:3];l=q@rgb(.30,.59,.11);b=np.clip((q[...,2]-q[...,0])/(l+1e-6),0,1)[...,None]*violet;q*=(1+b*rgb(.62,-.34,.30))*(1+violet*rgb(.05,-.13,.05))
    return dict(level=level,after=after,film=(.05+.05*float(np.clip((1.5-e)/5,0,1)),.08+.19*float(np.clip((2.5-e)/5,0,1)) if e<8 else .02))   # red leans to rose while the sun is under the edge
SKIES=dict(stars=stars,moon=moon,dusk=dusk,ember=ember,blue=blue,**{f'day{e:g}':(lambda e=e:day(e)) for e in DAY},**{f'day{e:g}plain':(lambda e=e:day(e,True)) for e in DAY if e>8})
def sky(n,spp=3,say=lambda s:None):
    """one of them: H x W x 4, light and how much of what is behind the clouds lets through"""
    J=SKIES[n]();say(f'{C.heaps()} heaps of cloud');C.heaps_light();say('lit');o=np.zeros((H,W,4),np.float32);back=J.pop('back',None)
    if back is not None:back=np.ascontiguousarray(back.astype(np.float32))
    C.picture(P(o),W,H,spp,P(back) if back is not None else None,1e9);del back;C.heaps_clear();say('drawn')
    # brightness: the middle brightness of the lower sky is set to level
    v=(np.arange(H)+.5)/H;b=v<.62;k=1. if J.get('fix') else J['level']/float(np.exp(np.log(np.maximum(o[b][...,:3]@rgb(.2126,.7152,.0722),1e-12)).mean()));o[...,:3]*=np.float32(k);m=o[...,:3].max(-1,keepdims=True);x=np.maximum(m/J.get('lim',60*J['level'])-1,0);o[...,:3]*=(1+x/(1+x))/(1+x);del m,x
    if 'after' in J:J['after'](o)
    # film: a very pure red leans to coral, as it does on film. veil: the last haze over the horizon, lit from all round
    kg,kb=J.get('film',(0.,0.));r,g,b=[o[...,i].copy() for i in range(3)];o[...,1]=g+np.float32(kg)*np.maximum(r-g,0);o[...,2]=b+np.float32(kb)*np.maximum(r-b,0);q=J.get('veil')
    if q:el=v*v*np.pi/2;az=(np.arange(W)+.5)/W*TAU;ta=(.5-.5*np.cos(az))[None,:,None];w=np.exp(-el/q[3])[:,None,None];o[...,:3]=(o[...,:3]+(np.array(q[2])*(1-ta)+np.array(q[1])*ta)*q[0]*J['level']*(1+1.2*ta**4)*w*(1-.55*w)*1.6).astype(np.float32);o[...,3]*=1-.35*w[...,0].astype(np.float32)
    return o
