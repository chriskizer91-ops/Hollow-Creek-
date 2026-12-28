"""PICTURES FOR THE HEART OF THE CROWN: leaf stalks (living, four kinds side by side round), the ribs further out, the cloth of the sheaths, old leaf bases, flower sheaths, nuts and their caps."""
from strokes import *
A=np.array
def stalks(rng):
    """petiole: four stalks side by side, each a quarter of u (its upper side at the seam, the under side in the middle); v = metres from the foot / 1.3"""
    H,w=4096,768;dy=1.3/H;C=[];R=[]
    kinds=[((.092,.140,.034),(.115,.150,.045),.075,.20),((.140,.158,.040),(.165,.160,.050),.095,.35),((.205,.165,.044),(.190,.160,.052),.13,.55),((.110,.142,.036),(.145,.155,.046),.085,.75)]
    for i,(a,b,foot,wear) in enumerate(kinds):
        r=np.random.default_rng(rng.integers(1<<30));dx=.17/w;v=((np.arange(H)+.5)*dy)[:,None].astype(F32);u=((np.arange(w)+.5)/w)[None].astype(F32);T=lambda ly,lx:tile(H,w,1.3/ly,.17/lx,r);N=lambda ly,lx,o=4,g=.6:tfbm(H,w,1.3/ly,.17/lx,r,o,g)
        s1=T(.16,.0055)*.6+T(.07,.0026)*.4;s2=streak(H,w,70,r,2)*.5+streak(H,w,26,r)*.5;soft=N(.12,.05);cl=N(.018,.012,5,.65);top=(.5+.5*np.cos(u*TA))
        c=mix(A(a),A(b),ss(.1,1.1,v+.12*soft)[...,None])*np.exp(.10*soft+.10*s1+.055*s2)[...,None];c=mix(c,c*A([1.25,1.12,.85]),(top*.45)[...,None])
        # the bloom: a thin pale wax, rubbed off along lines and where things touched
        blo=np.clip(.62+.55*N(.05,.03,5,.6)-.30*s1-.5*ss(.6,1.5,np.abs(T(.03,.05))),0,1)*ss(.10,.32,v)*(1-.35*top);c=mix(c,A([.250,.285,.215])*np.exp(.10*cl)[...,None],(blo*.42*(1-.45*wear))[...,None])
        # brown only at the clasping foot, running up in tongues along the fibres
        f=v+.05*s1+.030*T(.05,.012)+.045*np.abs(u*2-1)-.02;br=1-ss(foot*.80,foot*1.9,f);brn=mix(A([.070,.042,.024]),A([.165,.108,.062]),np.clip(.5+.5*s1+.35*s2,0,1)[...,None]);yl=np.exp(-((f-foot*2.0)/(foot*.55))**2);c=mix(c,A([.215,.150,.040])*np.exp(.15*s1)[...,None],(yl*.60)[...,None]);c=mix(c,brn,br[...,None])
        rel=.5+.070*s1+.030*s2+.05*br*s2
        # specks and scars
        o=newout(H,w);cracks(H,w,dy,r,int(120+260*wear),(.003,.05),(.00015,.0007),o,amps=((.02,.0006),(.004,.0002)));k=np.clip(o['k'],0,1)
        for _ in range(int(130+240*wear)):
            y,x=r.uniform(.06,1.3)/dy,r.uniform(0,w);ry=r.uniform(.0006,.0035)*(1+3*(r.random()<.05))/dy;rx=ry*dy/dx*r.uniform(.3,.8);h=int(ry*2.2)+2;g=int(rx*2.2)+2;yy=np.arange(max(0,int(y)-h),min(H,int(y)+h));xx=np.arange(int(x)-g,int(x)+g);d=np.sqrt(((yy[:,None]-y)/ry)**2+((xx[None]-x)/rx)**2)+.30*cl[np.ix_(yy,xx%w)];q=np.ix_(yy,xx%w);hal=(1-ss(1.0,2.1,d))*.45;c[q]=mix(c[q],A([.235,.175,.060]),hal[...,None]);c[q]=mix(c[q],A([.060,.036,.020]),((1-ss(.55,1.05,d))*.85)[...,None]);rel[q]-=.10*(1-ss(.55,1.05,d))
        for _ in range(int(5+16*wear)):   # rubbed corky places
            y,x=r.uniform(.12,1.3)/dy,r.uniform(0,w);ry=r.uniform(.008,.05)/dy;rx=r.uniform(.0025,.010)/dx;h=int(ry*1.7);g=int(rx*1.7)+2;yy=np.arange(max(0,int(y)-h),min(H,int(y)+h));xx=np.arange(int(x)-g,int(x)+g);q=np.ix_(yy,xx%w);d=np.sqrt(((yy[:,None]-y)/ry)**2+((xx[None]-x)/rx)**2)+.55*cl[q]+.2*s1[q];m=1-ss(.72,.84,d);c[q]=mix(c[q],A([.215,.150,.092])*np.exp(.28*s2[q]+.3*cl[q])[...,None],(m*.9)[...,None]);c[q]*=(1-.5*np.exp(-((d-.80)/.07)**2))[...,None];rel[q]+=.09*m*(.4+cl[q])
        c*=(1-.75*k)[...,None];rel-=.3*k;c*=np.exp(.05*T(.0011,.0006))[...,None];C.append(np.clip(c,.005,.8));R.append(rel+.02*T(.0011,.0006))
    save_rgb('petiole.jpg',np.concatenate(C,1),90);save_gray('petiole_relief.jpg',np.concatenate(R,1),88)
    # the rib between the leaflets, half a metre, repeating: four kinds; and dead ones, three greys
    H,w=2048,512;dy=.5/H
    for dead in(0,1):
        C=[];R=[]
        for i in range(4):
            r=np.random.default_rng(rng.integers(1<<30));u=((np.arange(w)+.5)/w)[None].astype(F32);T=lambda y,x:tile(H,w,y,x,r,True);s1=T(3,18)*.6+T(7,38)*.4;s2=T(40,240)*.6+T(90,250)*.5;cl=T(28,9)*.5+T(70,22)*.35+T(150,50)*.2;top=.5+.5*np.cos(u*TA);o=newout(H,w)
            if dead:
                a,b=[((.150,.105,.066),(.225,.170,.115)),((.205,.180,.148),(.270,.240,.200)),((.115,.076,.046),(.180,.128,.080)),((.175,.140,.104),(.250,.215,.170))][i];c=mix(A(a),A(b),np.clip(.5+.5*s1+.4*cl,0,1)[...,None])*np.exp(.18*s2)[...,None];cracks(H,w,dy,r,260,(.006,.09),(.00015,.0009),o,wrapy=True);c=mix(c,A([.055,.036,.022]),(ss(.45,1.,cl)*.5)[...,None])
            else:
                a,b=[((.120,.150,.040),(.165,.170,.050)),((.160,.160,.044),(.200,.178,.052)),((.215,.165,.044),(.225,.170,.055)),((.140,.152,.040),(.190,.170,.050))][i];c=mix(A(a),A(b),np.clip(.35+.4*s1+.5*top,0,1)[...,None])*np.exp(.09*s2+.10*cl)[...,None];c=mix(c,A([.255,.270,.190]),(np.clip(.4+.8*cl,0,1)*.22*(1-top))[...,None]);cracks(H,w,dy,r,110,(.003,.03),(.00012,.0004),o,wrapy=True);c=mix(c,A([.075,.045,.022]),(ss(.62,.80,T(60,14)*.7+cl*.5)*.8)[...,None])
            k=np.clip(o['k'],0,1);c*=(1-.75*k)[...,None];C.append(np.clip(c,.005,.8));R.append(.5+.06*s1+.05*s2+.04*cl-.3*k)
        n='rib_dead' if dead else 'rib';save_rgb(n+'.jpg',np.concatenate(C,1),90);save_gray(n+'_relief.jpg',np.concatenate(R,1),88)
def cloth(rng):
    """the sheath's cloth, .16 m square, repeating: two layers of coarse threads that cross, fine ones between them, holes one can look into"""
    H=W=2048;D=.16/H;y,x=np.mgrid[0:H,0:W].astype(F32);hgt=np.full((H,W),-1.,F32);tone=np.zeros((H,W),F32);wob=[tile(H,W,9,9,rng,True)*7+tile(H,W,30,30,rng,True)*2.5 for _ in range(3)]
    for lay,(n,sl,wd,z) in enumerate(((46,5,3.6,.0),(52,-6,3.0,.35),(150,3,1.5,-.35),(120,-2,1.5,-.2))):   # n threads across, leaning sl widths over the height (whole numbers: it repeats)
        p=(x/W*n+y/H*sl+wob[lay%3]*n/W*(1.2 if lay<2 else 2.2));i=np.floor(p);f=p-i-.5;j=(i%n).astype(int);rw=rng.uniform(.55,1.5,n).astype(F32)*wd;jit=rng.uniform(-.28,.28,n).astype(F32);d=np.abs(f-jit[j])*W/n/rw[j];alive=(rng.random(n)<(.96 if lay<2 else .7))[j];cut=tile(H,W,5,n//2,rng,True)>-.75;h=np.where((d<1)&alive&cut,np.sqrt(np.clip(1-d*d,0,1))*.35*rw[j]/3+z+.10*np.sin(y/H*TA*(n//2)+j*2.4),-1);m=h>hgt;hgt=np.where(m,h,hgt);tone=np.where(m,rng.normal(0,1,n).astype(F32)[j]+lay*3,tone)
    lay=np.floor((tone+1.5)/3);bare=hgt<=-1;q=mix(A([.115,.070,.040]),A([.265,.180,.108]),np.clip(.40+.35*hgt+.16*((tone+1.5)%3-1.5),0,1)[...,None]);q*=np.exp(.12*streak(H,W,30,rng)+.10*tile(H,W,12,12,rng,True)+.14*tile(H,W,400,400,rng,True))[...,None];q=np.where(bare[...,None],A([.030,.018,.011]),q);q*=(1-.40*ss(.25,-.5,hgt))[...,None];save_rgb('coir_sheet.jpg',np.clip(q,.004,.8),88);save_gray('coir_sheet_relief.jpg',np.clip(.55+.30*np.maximum(hgt,-1),0,1),86)
def boots(rng):
    """old leaf bases and flower sheaths. boot: u round, v metres / .55. boat: u 0 .. .5 the felt outside with its ribs, .5 .. 1 the smooth inside; v along"""
    H,W=2048,2048;T=lambda y,x:tile(H,W,y,x,rng);d=.55/H;s1=T(7,60)*.6+T(16,130)*.45;s2=streak(H,W,60,rng,2)*.5+streak(H,W,20,rng)*.5;soft=tfbm(H,W,6,6,rng,5);o=newout(H,W);cracks(H,W,d,rng,520,(.01,.22),(.0002,.0020),o);cracks(H,W,d,rng,900,(.002,.02),(.00015,.0005),o,flat=True)
    c=mix(A([.115,.076,.046]),A([.235,.190,.142]),np.clip(.45+.5*soft+.35*s1,0,1)[...,None])*np.exp(.15*s1+.15*s2)[...,None];pl=ss(.12,.18,tfbm(H,W,14,26,rng,5,.6));c=mix(c,A([.165,.110,.066])*np.exp(.2*s1+.2*s2)[...,None],(pl*.7)[...,None]);k=np.clip(o['k'],0,1);c=mix(c,A([.022,.014,.009]),(k*.92)[...,None]);save_rgb('boot.jpg',np.clip(c,.005,.8),89);save_gray('boot_relief.jpg',.5+.10*s1+.06*s2-.10*pl-.4*k+.08*o['e'],88)
    H,W=2048,2048;h=W//2;v=((np.arange(H)+.5)/H)[:,None];u=((np.arange(h)+.5)/h)[None];T=lambda y,x:tile(H,h,y,x,rng);rb=.5+.5*np.cos(u*TA*26+1.4*T(3,8));s1=T(6,70)*.6+T(18,140)*.4;fel=tfbm(H,h,260,130,rng,3,.7);soft=tfbm(H,h,7,5,rng,5);wo=ss(.05,.30,soft+.35*T(12,40)-.25*rb)
    c=mix(A([.185,.130,.082]),A([.105,.068,.042]),wo[...,None])*np.exp(.20*s1+.26*fel*(1-wo*.6)+.10*soft)[...,None]*(.80+.32*rb)[...,None];c=mix(c,A([.24,.20,.155]),(ss(.5,1.1,soft-.2*s1)*.5)[...,None]);o=newout(H,h);cracks(H,h,.0004,rng,60,(.03,.3),(.0004,.0016),o);k=np.clip(o['k'],0,1);c*=(1-.8*k)[...,None];ro=.5+.17*(rb-.5)*.8+.05*s1+.07*fel*(1-wo)-.3*k
    i1=T(5,50)*.6+T(16,120)*.4;ci=mix(A([.235,.150,.070]),A([.300,.220,.125]),np.clip(.5+.5*i1,0,1)[...,None])*np.exp(.10*T(60,250)+.12*soft)[...,None];ci=mix(ci,A([.10,.06,.032]),(ss(.55,1.1,tfbm(H,h,14,6,rng,5))*.7)[...,None]);save_rgb('boat.jpg',np.clip(np.concatenate([c,ci],1),.005,.8),89);save_gray('boat_relief.jpg',np.concatenate([ro,.5+.05*i1],1),88)
def nuts(rng):
    """eight nuts, two beside each other, four above each other (each 2048 round, 1024 along, v 0 at the stalk). Worked out in space, so nothing runs together at the ends.
       0 green  1 green, scarred  2 yellow green  3 gold  4 gold, turning  5 half dry  6 dry brown  7 old grey"""
    H,W=1024,2048;f=((np.arange(H)+.5)/H*PI)[:,None];a=((np.arange(W)+.5)/W*TA)[None];z=(1-np.cos(f))/2;P=np.stack([np.sin(f)*np.cos(a),np.sin(f)*np.sin(a),np.broadcast_to(1.35*(z*2-1),(H,W))],-1).astype(F32);Q=np.zeros((4*H,2*W,3),F32);R=np.zeros((4*H,2*W),F32)
    def n3(p,s,o=3,g=.55):r=0;t=0;w=1.;return_=0
    base=[((.085,.128,.022),(.110,.142,.030)),((.105,.135,.028),(.135,.145,.034)),((.165,.170,.030),(.215,.185,.036)),((.300,.185,.028),(.360,.215,.036)),((.290,.165,.028),(.260,.140,.030)),((.200,.145,.036),(.170,.110,.036)),((.165,.112,.066),(.225,.165,.108)),((.215,.185,.150),(.275,.245,.205))]
    dry=[.05,.10,.12,.10,.30,.62,2,2];scar=[.35,1.,.55,.4,.8,.8,.5,.3];vz=np.broadcast_to(z,(H,W))
    for i in range(8):
        s=900+i*37;q=P+i*7.7;n1=fbm3(q*1.6,s,3);n2=fbm3(q*7,s+9,3,.6);lon=noise3(np.stack([np.cos(a)*np.ones((H,1))*22,np.sin(a)*np.ones((H,1))*22,vz*5+i*3],-1),s+20)*.6+noise3(np.stack([np.cos(a)*np.ones((H,1))*50,np.sin(a)*np.ones((H,1))*50,vz*9+i*3],-1),s+21)*.5;gr=tile(H,W,400,700,rng);sn=np.sin(f)
        b,t=A(base[i][0]),A(base[i][1]);old=i>=6;c=mix(b,t,np.clip(.5+.6*n1+.25*n2,0,1)[...,None])*np.exp(.10*n2+(.22 if old else .07)*lon+.05*gr)[...,None];rel=.5+(.02 if old else .005)*gr+(.10 if old else .012)*lon
        if not old:   # tiny pale dots under the skin
            d1,_,_=cells(H,W,120,240,rng);c=mix(c,t*1.45,(np.clip(1-d1/.23,0,1)*.45*sn)[...,None])
        # it dries from the cap down, in tongues
        e=vz-dry[i]*.55+.10*n1+.06*n2+.05*lon
        if not old:
            br=mix(A([.115,.066,.034]),A([.190,.125,.070]),np.clip(.5+.5*lon+.4*n2,0,1)[...,None])*np.exp(.10*gr)[...,None];w=1-ss(-.012,.03,e);c=mix(c,A([.250,.165,.040]),(np.exp(-((e-.035)/.035)**2)*.6)[...,None]);c=mix(c,br,w[...,None]);rel+=w*(.05*lon-.03)
        # corky streaks that mites leave under the cap, with cracks across
        mi=(1-ss(.10,.42+.12*n1,vz))*ss(.10,.22,noise3(np.stack([np.cos(a)*np.ones((H,1))*3.2,np.sin(a)*np.ones((H,1))*3.2,vz*1.2+i*9],-1),s+30)*.8+.35*n2+.12*lon-(.35-.3*scar[i]));cx=lines(tile(H,W,46,40,rng),.09)
        c=mix(c,A([.205,.145,.092])*np.exp(.22*lon+.14*gr)[...,None],(mi*.88)[...,None]);c*=(1-.55*mi*cx)[...,None];rel+=mi*(.07-.22*cx)
        # rubbed where they touch each other, scratched by the leaves
        for j in range(int(3+5*scar[i])):
            c0=nrm(rng.normal(0,1,3)*[1,1,.8]);d=np.arccos(np.clip(P@c0/np.linalg.norm(P,axis=-1),-1,1))/rng.uniform(.10,.30)+.38*n2+.16*lon;w=1-ss(.72,.88,d);c=mix(c,A([.175,.112,.064])*np.exp(.20*n2+.16*gr+.12*lon)[...,None],(w*rng.uniform(.45,.92))[...,None]);c*=(1-.35*np.exp(-((d-.86)/.06)**2))[...,None];rel+=.05*w
        o=newout(H,W);cracks(H,W,.0003,rng,int(26*scar[i]),(.012,.09),(.0003,.0013),o,slant=.55,amps=((.03,.004),(.008,.0008)));k=np.clip(o['k'],0,1);c=mix(c,A([.215,.150,.085]),(k*.8)[...,None]);rel+=.12*k-.05*o['e']
        if old:o=newout(H,W);cracks(H,W,.0003,rng,110,(.02,.14),(.0003,.0016),o);k=np.clip(o['k'],0,1);c*=(1-.8*k)[...,None];rel-=.35*k
        dirt=ss(.45,1.0,fbm3(q*3.4,s+50,4,.65));c=mix(c,A([.045,.036,.024]),(dirt*.45)[...,None])
        # the blunt end: a small dark navel
        e=1-vz;c=mix(c,A([.060,.036,.020]),((1-ss(.0012,.0050,e))*.9)[...,None]);y,x=divmod(i,2);Q[y*H:(y+1)*H,x*W:(x+1)*W]=np.clip(c,.005,.85);R[y*H:(y+1)*H,x*W:(x+1)*W]=rel
    save_rgb('nut.jpg',Q,90);save_gray('nut_relief.jpg',R,88)
    # the cap's scales: u across, v from the middle out. Four side by side
    H,w=1024,512;C=[];Rr=[]
    for i in range(4):
        r=np.random.default_rng(60+i);v=((np.arange(H)+.5)/H)[:,None];u=((np.arange(w)+.5)/w*2-1)[None];l=tile(H,w,4,46,r)*.6+tile(H,w,12,110,r)*.5;n=tfbm(H,w,8,6,r,5);g=tile(H,w,300,160,r);ed=ss(.55,1.,np.maximum(v,np.abs(u))+.12*n);c=mix(A([.165,.120,.050]) if i<2 else A([.150,.098,.050]),A([.105,.062,.032]),np.clip(ed+.4*n,0,1)[...,None])*np.exp(.20*l+.12*g+.14*n)[...,None];c=mix(c,A([.205,.165,.115]),(ss(.3,1.,n+.3*l)*.45)[...,None]);o=newout(H,w);cracks(H,w,.00008,r,60,(.004,.03),(.0001,.0006),o);k=np.clip(o['k'],0,1);c*=(1-.75*k)[...,None];C.append(np.clip(c,.005,.8));Rr.append(.5+.10*l+.05*g-.3*k)
    save_rgb('calyx.jpg',np.concatenate(C,1),90);save_gray('calyx_relief.jpg',np.concatenate(Rr,1),88)
ALLP=dict(stalks=(stalks,81),cloth=(cloth,82),boots=(boots,83),nuts=(nuts,84))
if __name__=='__main__':
    for n in sys.argv[1:] or ALLP:t=time.time();f,s=ALLP[n];f(np.random.default_rng(s));print(n,round(time.time()-t),flush=True)
