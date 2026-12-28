"""THE BARK of the coconut palms: two sheets of 4096 dots, each a stack of rings as wide as the trunk is round (.9 m, .22 mm a dot). Every ring of a trunk takes one of them,
   turned by some angle, so no two rings of a tree look the same and the bark is as fine at the top as at the foot.
   bark_stem  eight rings of the grown stem: grey skin over fine fibres, dry cracks, some with lichen       bark_foot  six rings of the old foot: browner, thicker, deep long cracks
   A ring in the picture: its lower edge is the scar where the leaf sat (a half moon: high on one side, thin on the other), above it the skin."""
from strokes import *
DOT=.90/4096;W=4096
SHEETS=dict(bark_stem=dict(n=8,h=512,seed=701),bark_foot=dict(n=6,h=682,seed=702))
def ring(H,kind,k,rng):
    """gives colour, height for the shape (m), relief finer than it (m)"""
    A=np.array;C=W*DOT;Z=H*DOT;d=((np.arange(H)+.5)*DOT)[:,None].astype(F32);th=((np.arange(W)+.5)/W*TA)[None].astype(F32);foot=kind=='bark_foot';T=lambda ly,lx:tile(H,W,Z/ly,C/lx,rng);N=lambda s,o=4,g=.55:tfbm(H,W,Z/s,C/s,rng,o,g)
    # fibres: strands of three widths, each running a little aside
    sway=(T(.060,.045)*.0016+T(.020,.018)*.0006)/DOT;cols=np.arange(W)[None]+sway;own=lambda a:bil(a,np.broadcast_to(np.arange(H)[:,None]+.5,cols.shape),cols+.5)
    s1=own(T(.050,.0052)+.5*T(.022,.0030));s2=own(T(.026,.0015)+.6*T(.011,.0009));s3=T(.0085,.00046)+.7*T(.0040,.00046)
    f0=streak(H,W,26,rng);f1=streak(H,W,60,rng,2);f2=streak(H,W,9,rng);hair=.55*f0+.45*f1+.35*f2;gaps=lines(s2+.25*hair,.16)*np.clip(.55+.6*T(.03,.02),0,1)   # the fibres themselves, a dot or two wide, and the dark between bundles
    big=N(.030,4);mid=N(.009,4);grit=N(.0016,3,.7)
    # the scar: a half moon
    az=TA*.25;cz=(.0065+.021*(.5+.5*np.cos(th-az))**1.7)*(1.+.30*tile(1,W,1,C/.05,rng)+.16*tile(1,W,1,C/.011,rng))+.0022*T(.02,.006);scar=1-ss(.72,1.06,d/np.maximum(cz,.003));skin=1-scar
    o=newout(H,W);dens=tfbm(64,256,3,7,rng,3);area=lambda y,x:np.clip(.55+.8*dens[min(63,int(y/Z*64)),int(x/C*256)%256],.05,1)*(1. if y>.012 else .25)
    m=1.5 if foot else 1.
    cracks(H,W,DOT,rng,150*m,(.012,Z*1.3),(.0003,.0034 if foot else .0021),o,area=area);cracks(H,W,DOT,rng,620,(.004,.045),(.00016,.0006),o,area=area,amps=((.010,.0008),(.002,.0002)));cracks(H,W,DOT,rng,900,(.0015,.011),(.00014,.00045),o,area=area,flat=True,amps=((.004,.0006),(.001,.00025)),deep=2.)
    h=(.0011 if foot else .0008)*big+.0004*mid+skin*(.00055*s1*m)-.0010*scar*(1+.4*big)-o['d']+.00030*o['e'];fine=skin*(.00018*s2+.00010*s3+.00006*hair-.00022*gaps)+.00012*grit+scar*(.00022*N(.0032,3)+.00008*s3+.00004*f2)
    # scales: the outermost skin has come off here and there
    f=tfbm(H,W,Z/.034,C/.011,rng,5,.62);sc=ss(.10,.14,f);h-=.00045*sc*skin;rim=np.exp(-((f-.115)/.05)**2)*skin
    # colour: dry grey skin, brown where it is young or has flaked, darker between the fibres
    grey=A([.262,.240,.205]) if not foot else A([.205,.182,.150]);brown=A([.158,.120,.084]) if not foot else A([.128,.092,.063]);t=np.clip(.62+.45*big+.25*s1+.15*mid,0,1);col=mix(brown,grey,t[...,None]).astype(F32)
    col*=(np.exp(.13*s2+.12*s3+.15*hair+.16*grit+.16*mid+.10*T(.12,.10))*(1-.42*gaps*skin))[...,None];col=mix(col,brown*1.12*(np.exp(.18*s2+.14*s3+.17*hair+.12*grit)*(1-.45*gaps))[...,None],(sc*skin*.75)[...,None]);col*=(1-.28*rim)[...,None]
    tan=A([.205,.162,.118]) if not foot else A([.150,.115,.082]);col=mix(col,tan*np.exp(.14*mid+.24*grit+.10*s3+.08*hair)[...,None],(scar*.80)[...,None])
    c1,_,_=cells(H,W,Z/.0032,C/.0032,rng,False);dots=np.clip(1-c1/.24,0,1)*scar*ss(.0015,.004,d);col*=(1-.55*dots)[...,None];fine-=.00020*dots        # where the leaf's strands went in
    col=mix(col,A([.30,.275,.235])*np.exp(.1*s3)[...,None],(ss(.9,1.8,s1+.4*s2)*skin*.40)[...,None]);dirt=ss(.25,1.1,N(.017,5,.6)-.3*s1);col=mix(col,A([.060,.050,.038]),(dirt*(.42 if foot else .30))[...,None])
    crv=np.exp(-(d/(.0009+.0016*(.5+.5*np.cos(th-az))))**2);col*=(1-.78*crv)[...,None]                                                                                        # the dark under the ledge
    lich=(k%4==1) if not foot else (k==2)
    if lich or rng.random()<.5:
        m1,q=patches(H,W,DOT,rng,95 if lich else 9,(.0016,.017 if lich else .008),.62);g=N(.0011,2,.8);c=mix(A([.37,.375,.315]),A([.30,.325,.235]),ss(-.4,.6,big)[...,None])*np.exp(.30*g+.12*mid+.05*hair)[...,None];c=mix(c,A([.43,.43,.385]),(np.exp(-(q/.10)**2)*.6)[...,None]);w=m1*np.clip(1-1.3*o['k'],0,1)*np.clip(.95-.75*ss(.1,1.1,-g-.15*hair-.3*mid),0,1);w=w*ss(-.50,.02,N(.0062,5,.65)-.35*np.clip(s1,-1,1));col=mix(col,c,(w*.76)[...,None]);fine+=.00016*w+.00012*w*g
        a1,_=patches(H,W,DOT,rng,14 if lich else 6,(.004,.022),.55);col=mix(col,A([.105,.110,.040])*np.exp(.3*grit)[...,None],(a1*.42*skin)[...,None])
    k_=o['k'];fib=np.clip(.35+.9*s3+.5*s2,0,1);inside=mix(A([.018,.012,.008]),A([.105,.070,.042]),(fib**2*.55)[...,None]);col=mix(col,inside,np.clip(k_*1.1,0,1)[...,None]);col*=(1+.16*o['e']*(1-k_))[...,None];fine+=k_*.00016*s3
    return np.clip(col,.006,.8).astype(F32),h.astype(F32),fine.astype(F32)
def sheet(name):
    """draws a sheet, saves its pictures and the part of the height that belongs to the shape (every 4th dot)"""
    q=SHEETS[name];C=np.zeros((q['n']*q['h'],W,3),F32);R=np.zeros((q['n']*q['h'],W),F32);L=[]
    for i in range(q['n']):
        rng=np.random.default_rng(q['seed']*100+i);c,h,f=ring(q['h'],name,i,rng);l=low(h,5);a=slice(i*q['h'],(i+1)*q['h']);C[a]=c;R[a]=.5+(h-l+f)/.002;L.append(l[2::4,2::4])
    save_rgb(name+'.jpg',np.pad(C,((0,4096-len(C)),(0,0),(0,0)),'edge'),89);save_gray(name+'_relief.jpg',np.pad(R,((0,4096-len(R)),(0,0)),'edge'),88);np.savez(f'{OUT}/{name}.npz',L=np.array(L));return name
def sheets():
    for n in SHEETS:
        if not(os.environ.get('KEEP_PICTURES') and os.path.exists(f'{OUT}/{n}.npz')):sheet(n)
def materials():
    for n in SHEETS:mat(n,'bark',(.19,.165,.135) if n=='bark_stem' else (.15,.12,.09),rough=.88,spec=.3,dust=.6,tex=dict(color=n+'.jpg',bump=n+'_relief.jpg',scale=(1,1)))
if __name__=='__main__':
    t=time.time()
    for n in sys.argv[1:] or SHEETS:sheet(n);print(n,round(time.time()-t))
