"""PICTURES FOR THE PALM LEAVES. Each leaf picture holds eight leaflets side by side: across a leaflet u runs over an eighth of the picture (the fold in the middle),
   along it v runs from the foot 0 to the tip 1. The ribs' pictures: round, and along the whole frond 0..1."""
from common import *
S=8;W=256;H=4096
def strips(rng,kind):
    v=((np.arange(H)+.5)/H)[:,None].astype(np.float32);c=((np.arange(W)+.5)/W*2-1)[None].astype(np.float32);C=[];B=[]
    for i in range(S):
        r=np.random.default_rng(rng.integers(1<<30));lum=np.ones((H,W),np.float32);a=np.abs(c)
        # the veins: some forty fine lines on each half, running along the leaf, closer together toward the edge; every fifth a little stronger
        ph=(a**.9*38+.35*tile(H,W,5,3,r)+i*.37);ve=np.cos(ph*TA)*.5+.5;st=np.cos(ph*TA/5)*.5+.5;ve=ve*.6+st**6*.8
        long=tile(H,W,6,60,r)*.5+tile(H,W,14,120,r)*.35+tile(H,W,40,128,r)*.25          # stripes along the leaf
        soft=tfbm(H,W,7,3,r,3)
        rib=np.exp(-(a/.045)**2)*(1-.6*v);edge=ss(.90,1.,a+.03*tile(H,W,60,4,r))
        if kind=='green':
            t=r.uniform();base=mix(np.array([.050,.076,.020]),np.array([.092,.114,.030]),t);y=np.array([.17,.155,.042]);dr=np.array([.150,.092,.040])
            col=base*np.exp(.10*soft+.13*long+.07*(ve-.5))[...,None]*(1+.18*(c*(1 if i%2 else -1)))[...,None]
            col=mix(col,np.array([.20,.21,.075]),(rib*.8)[...,None]);k=ss(.985-.05*r.random(),1.02,v+.030*tile(H,W,3,9,r)+.012*tile(H,W,6,40,r)+.02*a)
            ky=ss(-.10,.02,v-.965+.04*tile(H,W,3,7,r)+.03*a+.012*tile(H,W,8,60,r));col=mix(col,y*np.exp(.1*long)[...,None],(ky*.75+0*k)[...,None]);col=mix(col,dr*np.exp(.2*long)[...,None],(edge*.35*ss(.3,1,v))[...,None])
            tip=ss(-.012,.012,v-.972-.03*r.random()+.025*tile(H,W,2,8,r)+.006*tile(H,W,8,50,r));col=mix(col,dr*(.9+.25*long+.1*ve)[...,None],tip[...,None])
            spots(col,r,r.integers(2,9),.06)
        elif kind=='old':
            t=r.uniform();base=mix(np.array([.125,.125,.030]),np.array([.235,.165,.040]),t);y=np.array([.225,.150,.034]);dr=np.array([.165,.102,.044])
            col=base*np.exp(.16*soft+.16*long+.08*(ve-.5))[...,None];col=mix(col,np.array([.26,.21,.08]),(rib*.7)[...,None])
            f=.55+.35*r.random();q=v-f+.10*tile(H,W,3,6,r)+.045*tile(H,W,5,36,r)+.10*(a-.5);col=mix(col,y*np.exp(.12*long)[...,None],(ss(-.16,.0,q)*.8)[...,None])
            col=mix(col,dr*np.exp(.28*long+.12*soft+.10*(ve-.5))[...,None],ss(-.012,.02,q)[...,None]);col=mix(col,np.array([.085,.05,.024]),(np.exp(-(q/.010)**2)*.55)[...,None])
            col=mix(col,dr*np.exp(.2*long)[...,None],(edge*.7)[...,None]);spots(col,r,16,.08)
        else:
            t=r.uniform();base=mix(np.array([.130,.080,.040]),np.array([.185,.128,.070]),t);col=base*np.exp(.30*soft+.34*long+.20*(ve-.5))[...,None]
            col=mix(col,np.array([.10,.068,.040]),(ss(.1,.9,tfbm(H,W,9,2,r,4))*.55)[...,None]);col=mix(col,np.array([.20,.14,.075]),(rib*.6)[...,None])
            col=mix(col,np.array([.19,.165,.13]),(ss(.25,1.1,tfbm(H,W,14,3,r,5))*.35)[...,None]);col*=(1-.45*ss(.55,1.,v)*r.random())[...,None];spots(col,r,22,.10,0)
        C.append(np.clip(col,.004,.9).astype(np.float32));B.append(np.clip(.35+.30*ve+.12*long+.35*rib,0,1).astype(np.float32))
    return np.concatenate(C,1),np.concatenate(B,1)
def spots(col,r,n,big,ring=1):
    """small brown marks with a yellow ring, longer along the leaf"""
    for _ in range(int(n)):
        y,x=r.uniform(0,H),r.uniform(0,W);ry=(3+16*r.random()**2)*(1+2*(r.random()<big));rx=ry*r.uniform(.25,.6)*W/256/.55*.35+1.2;y0,y1=int(max(0,y-ry*2)),min(H,int(y+ry*2)+1);x0,x1=int(max(0,x-rx*2)),min(W,int(x+rx*2)+1)
        Y,X=np.mgrid[y0:y1,x0:x1];d=np.sqrt(((Y-y)/ry)**2+((X-x)/rx)**2)[...,None];p=col[y0:y1,x0:x1];p[:]=mix(p,np.array([.20,.16,.045]),(1-ss(.8,1.8,d))*.55*ring);p[:]=mix(p,np.array([.075,.045,.022]),(1-ss(.35,1.,d))*(.5+.5*r.random()))
def rib(rng,dead):
    H,W=2048,512;v=((np.arange(H)+.5)/H)[:,None];long=tile(H,W,10,90,rng)*.5+tile(H,W,30,200,rng)*.4+tile(H,W,60,250,rng)*.3;soft=tfbm(H,W,16,3,rng,4);u=((np.arange(W)+.5)/W)[None];top=.5+.5*np.cos(u*TA)
    if dead:col=np.array([.120,.082,.052])*np.exp(.35*soft+.35*long)[...,None];col=mix(col,np.array([.22,.195,.16]),(ss(0,1,soft)*.4)[...,None])
    else:
        a,b,c,d=np.array([.085,.050,.026]),np.array([.205,.125,.032]),np.array([.185,.160,.042]),np.array([.115,.130,.036]);f=v+.012*soft
        col=mix(mix(mix(a,b,ss(.02,.10,f)[...,None]),c,ss(.12,.42,f)[...,None]),d,ss(.45,.95,f)[...,None])*np.exp(.20*soft+.26*long)[...,None]
        col=mix(col,np.array([.075,.045,.025]),(ss(.12,.75,tfbm(H,W,70,11,rng,5,.62))*(1-ss(.10,.50,v))*.8)[...,None]);col=mix(col,col*np.array([1.15,1.1,.8]),top[...,None]*.5)
    return np.clip(col,.004,.9),np.clip(.5+.35*long+.1*soft,0,1)
def make():
    rng=np.random.default_rng(51)
    for k in('green','old','dead'):
        c,b=strips(rng,k);save_rgb(f'leaf_{k}.jpg',c)
        if k=='green':save_gray('leaf_relief.jpg',.5+(b-.5)*.62)
if __name__=='__main__':make()
