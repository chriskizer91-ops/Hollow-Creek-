"""THE ROAD FLARE and THE MARKER POLES.
   The stake and the flare stand as in src/flares.js: the stake's foot at the origin, its head at y=.65, the flare bound to it from (.030,.50,0) along (.2955,.9553,0), burning end at TIP (.116,.777,0).
   stake   the split stake, .65 above the ground, .30 below   (a taller one: the set may stretch what lies between y=.02 and y=.45)
   flare   the stick in its card tube, wax at the end, a printed band, tape and wire round stake and stick   ·   ember  the burning end, slag and glowing card (lamp 'flare' off: emit is its full light)
   flareold  the same stick burnt out, lying on the ground (its middle at the origin)   ·   cap  the pulled-off cap with its striking face, lying
   float   a raft for shallow water: two crossed planks on net floats, a short post, wedge, nails, cord; the water's line at y=0. The parts flare and ember fit on it at info.float.at
   poleA   peeled pole 2.1 m with red and white tape   ·   poleB  sawn batten 1.7 m, red painted head, a tag   ·   poleC  a natural branch 1.9 m with a strip of cloth   ·   post  an old thick post 1.45 m"""
from strokes import *
from woody import body,branch
from trunk import hairs
import crown as CR
A_=np.array([.030,.50,0]);D_=nrm([.2955,.9553,0])
def pics(rng):
    from PIL import Image,ImageDraw,ImageFont
    A=np.array;H,W=2048,1024;v=((np.arange(H)+.5)/H)[:,None]
    # the card tube: u round, v along its .234 m. Waxed red card wound at a slant, a pale band with print
    im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);f=lambda s:ImageFont.load_default(size=s)
    y0=int(H*.40)
    for x in(40,W//2+40):
        d.text((x,y0),'ROAD FLARE',fill=255,font=f(66));d.text((x,y0+84),'20 MINUTES',fill=255,font=f(56));d.text((x,y0+170),'PULL CAP. STRIKE AWAY FROM YOU.',fill=255,font=f(24));d.text((x,y0+204),'HOLD LOW, POINT DOWNWIND.',fill=255,font=f(24));d.text((x,y0+238),'KEEP DRY.   LOT 27-12',fill=255,font=f(24))
        d.rectangle((x,y0-30,x+390,y0-22),fill=255);d.rectangle((x,y0+282,x+390,y0+290),fill=255)
    pr=(np.asarray(im,np.float32)/255)[::-1]*np.clip(1.15-.5*np.clip(tfbm(H,W,40,24,rng,4),0,1)*1.2,0,1);wind=(v*5.2+((np.arange(W)+.5)/W)[None])%1.;seam=np.exp(-(np.minimum(wind,1-wind)/.012)**2);fib=tile(H,W,260,200,rng)*.5+tile(H,W,120,60,rng)*.3;soft=tfbm(H,W,8,4,rng,5)
    c=A([.47,.020,.018])*np.exp(.10*soft+.05*fib)[...,None];c=mix(c,A([.55,.12,.10]),(ss(.45,1.2,tfbm(H,W,22,12,rng,4))*.35)[...,None]);band=ss(.345,.348,v)*(1-ss(.605,.608,v));c=mix(c,A([.62,.55,.43])*np.exp(.05*fib+.10*soft)[...,None],(band*np.ones((1,W)))[...,None]);p2=np.clip(pr,0,1)
    c=mix(c,A([.030,.025,.028]),(p2*.92*band)[...,None]);c*=(1-.35*seam)[...,None];wet=1-ss(.02,.16,v+.04*soft);c=mix(c,c*.55,(wet*.8*np.ones((1,W)))[...,None]);scorch=ss(.93,1.0,v+.018*tile(H,W,9,22,rng));c=mix(c,A([.045,.030,.022]),(scorch)[...,None]);sm=ss(.80,.97,v+.03*soft)*(1-scorch);c=mix(c,A([.20,.05,.03]),(sm*.6)[...,None])
    save_rgb('flare_card.jpg',np.clip(c,.005,.9));save_gray('flare_card_relief.jpg',.5+.030*fib-.22*seam+.05*soft)
    # cloth tape: u round (.17 m), v across its 44 mm: a plain weave, thread over thread, under a thin grey skin that is worn off in places
    H,W=1024,4096;y=(np.arange(H)[:,None]+.5)/H*74+.10*tile(H,W,9,20,rng);x=(np.arange(W)[None]+.5)/W*284+.10*tile(H,W,20,9,rng);ck=((np.floor(x)+np.floor(y))%2);fx,fy=x%1-.5,y%1-.5;hh=np.where(ck>0,np.cos(fy*PI)*.75+.25*np.cos(fx*PI),np.cos(fx*PI)*.75+.25*np.cos(fy*PI));n=tfbm(H,W,5,16,rng,5);wo=ss(.25,.7,n+.4*hh-.1);c=A([.165,.170,.176])*np.exp(.14*n+.16*(hh-.6))[...,None];c=mix(c,A([.34,.32,.28])*np.exp(.22*(hh-.6))[...,None],(wo*.6)[...,None]);c=mix(c,A([.10,.085,.07]),(ss(.2,1.,tfbm(H,W,9,30,rng,5)-.25*hh)*.55)[...,None]);v=(np.arange(H)[:,None]+.5)/H;ed=np.minimum(v,1-v);g1=tfbm(H,W,3,7,rng,5);g2=tile(H,W,70,6,rng)
    c=mix(c,A([.155,.120,.085])*np.exp(.10*hh)[...,None],(ss(-.35,.9,g1-.30*hh)*.62)[...,None]);c=mix(c,A([.075,.060,.046]),(ss(.085,0,ed+.03*g2+.02*g1)*.80)[...,None]);c=mix(c,A([.36,.30,.23]),(ss(.55,1.1,g2+.6*g1-.4*hh)*.45)[...,None])      # handled and out in the weather: ground-in dirt, black glue with sand along both edges, dry salt in streaks
    save_rgb('tape_grey.jpg',np.clip(c,.01,.8),92);save_gray('tape_relief.jpg',np.clip(.42+.085*hh*(1+.5*wo),0,1),92)
    # the card's burnt edge, u round (a third), v up: scorched brown, black, then a pale rim of ash; blistered, crossed by hair cracks
    H,W=512,1024;v=((np.arange(H)+.5)/H)[:,None];T=lambda a,b:tile(H,W,a,b,rng);n=T(4,8)*.6+T(12,24)*.4+T(40,80)*.25;w=v+.11*n;c=mix(A([.34,.185,.085]),A([.085,.045,.028]),ss(.02,.20,w)[...,None]);c=mix(c,A([.017,.014,.013]),ss(.14,.34,w)[...,None])*np.exp(.25*T(60,120))[...,None];c=mix(c,A([.20,.19,.18]),(ss(.52,.95,w+.25*T(20,40))*.75)[...,None]);c=mix(c,A([.44,.42,.39]),(ss(.80,1.02,w+.10*T(50,100))*.85)[...,None]);o=newout(H,W);cracks(H,W,.0001,rng,220,(.004,.03),(.00006,.0003),o);k=np.clip(o['k'],0,1);c*=(1-.6*k)[...,None];save_rgb('cardburn.jpg',np.clip(c,.006,.7),90);save_gray('cardburn_relief.jpg',np.clip(.5+.16*T(26,52)*ss(.1,.4,v)+.10*T(70,140)-.3*k,0,1),88)
    # the tag: dull aluminium, white bloom, scratches, dirt in the number
    H,W=768,512;T=lambda a,b:tile(H,W,a,b,rng);y=((np.arange(H)+.5)/H-.5)[:,None]*.048;x=((np.arange(W)+.5)/W-.5)[None]*.032;c=A([.50,.50,.48])*np.exp(.10*T(5,4)+.06*T(200,8))[...,None];c=mix(c,A([.62,.61,.57]),(ss(.2,1.2,T(9,6)+.5*T(40,30))*.6)[...,None]);sg=lambda p,q:np.hypot(y-p[0]-np.clip(((y-p[0])*(q[0]-p[0])+(x-p[1])*(q[1]-p[1]))/((q[0]-p[0])**2+(q[1]-p[1])**2),0,1)*(q[0]-p[0]),x-p[1]-np.clip(((y-p[0])*(q[0]-p[0])+(x-p[1])*(q[1]-p[1]))/((q[0]-p[0])**2+(q[1]-p[1])**2),0,1)*(q[1]-p[1]));d=np.minimum(sg((.010,.0065),(.010,-.0065)),sg((.010,-.0065),(-.011,.0015)));c*=(1-.72*np.exp(-(d/.00085)**2))[...,None];nd=np.minimum(np.hypot(y-.0185,x),np.hypot(y+.0195,x-.001));c=mix(c,A([.20,.095,.045]),(ss(.0075,.0028,nd+.0012*T(20,14))*.75)[...,None]);run=np.exp(-((x-.0003)/.0016)**2)*(y<.0185)*np.exp(-(.0185-y)/.012)*(.6+.4*T(30,40));c=mix(c,A([.24,.12,.06]),np.clip(run*.7,0,1)[...,None]);save_rgb('tag.jpg',np.clip(c,.01,.85),92)
    # cold slag: black crust, brown and grey ash; relief of bubbles. rope: one strand, its yarns laid at a slant
    H=W=1024;T=lambda a,b:tile(H,W,a,b,rng,True);d1,d2,r=cells(H,W,46,46,rng);b_=np.clip(1-d1/.42,0,1)*(r<.5);n=T(12,12)*.6+T(40,40)*.5+T(160,160)*.35;c=mix(A([.016,.013,.012]),A([.075,.050,.040]),ss(.0,1.2,n)[...,None]);c=mix(c,A([.23,.205,.18]),(ss(.55,1.2,T(18,18)+.6*T(90,90))*.7)[...,None]);c*=(1-.6*b_)[...,None];save_rgb('slag.jpg',np.clip(c,.004,.6),90);save_gray('slag_relief.jpg',np.clip(.55+.14*n-.35*b_,0,1),88)
    H,W=512,512;y=((np.arange(H)+.5)/H)[:,None];x=((np.arange(W)+.5)/W)[None];p=(x*9+y*3+.12*tile(H,W,6,6,rng,True))%1;yn=np.sin(p*PI)**.6;fz=tile(H,W,12,180,rng,True)*.6+tile(H,W,30,250,rng,True)*.4
    for n_,b in(('rope',(.40,.325,.215)),('ropeblue',(.050,.155,.235))):c=A(b)*np.exp(.20*fz+.55*(yn-.7))[...,None];c=mix(c,A([.24,.215,.18]) if n_=='ropeblue' else A([.17,.135,.09]),(ss(.1,1.,tile(H,W,5,5,rng,True)*.7+.5*tile(H,W,16,30,rng,True))*.5)[...,None]);save_rgb(n_+'.jpg',np.clip(c,.01,.8),90)
    save_gray('rope_relief.jpg',np.clip(.2+.42*yn+.08*fz,0,1),88)
    for n,b in(('red',[.46,.022,.020]),('white',[.60,.585,.54])):
        c=A(b)*np.exp(.10*tfbm(H,W,4,9,rng,4))[...,None];c=mix(c,A([.30,.25,.19]),(ss(.25,1.,tfbm(H,W,6,12,rng,5))*.45)[...,None]);c=mix(c,A(b)*.55+.06,(ss(.75,.95,tile(H,W,60,20,rng)+.5*tile(H,W,9,30,rng))*.5)[...,None]);save_rgb(f'tape_{n}.jpg',np.clip(c,.01,.85))
GLOW=(((.10,.022,.012),(.10,.006,.002)),((.20,.030,.014),(.55,.035,.009)),((.32,.050,.02),(1.9,.17,.04)),((.5,.10,.04),(5.5,.70,.17)),((.8,.2,.08),(13.,2.3,.8)),((.9,.25,.12),(28.,5.2,2.6)))      # from black through dark red to bright
def materials():
    mat('card','paper',(.47,.02,.018),rough=.42,spec=.5,coat=.35,coatRough=.25,dust=.3,tex=dict(color='flare_card.jpg',bump='flare_card_relief.jpg',scale=(1,1)));mat('cardedge','paper',(.07,.05,.04),rough=.92,spec=.25,tex=dict(color='cardburn.jpg',bump='cardburn_relief.jpg',scale=(1,1)));mat('wax','plastic',(.55,.40,.26),rough=.38,spec=.5,thin=.4);mat('char','stone',(.018,.015,.014),rough=.95,spec=.2);mat('ash','stone',(.33,.30,.27),rough=.95)
    mat('slagcold','stone',(.03,.024,.02),rough=.92,spec=.25,tex=dict(color='slag.jpg',bump='slag_relief.jpg',scale=(1,1)))
    for i,(c,e) in enumerate(GLOW):mat(f'glow{i+1}','flame',c,rough=.85,emit=e)
    mat('capplastic','plastic',(.42,.018,.016),rough=.35,spec=.5);mat('strike','paper',(.075,.030,.024),rough=.95,bump=dict(type='grain',size=.0008,depth=.0002))
    mat('tape_grey','plastic',(.26,.262,.27),rough=.40,spec=.5,tex=dict(color='tape_grey.jpg',bump='tape_relief.jpg',scale=(1,1)));mat('tape_red','plastic',(.44,.03,.026),rough=.33,spec=.5,tex=dict(color='tape_red.jpg',scale=(1,1)));mat('tape_white','plastic',(.55,.53,.48),rough=.33,spec=.5,tex=dict(color='tape_white.jpg',scale=(1,1)))
    mat('wire','metal',(.30,.24,.20),metal=.9,rough=.45);mat('nail','metal',(.20,.115,.07),metal=.6,rough=.7);mat('rope','cloth',(.38,.31,.20),rough=.9,spec=.2,tex=dict(color='rope.jpg',bump='rope_relief.jpg',scale=(1,1)));mat('ropeblue','cloth',(.05,.15,.225),rough=.65,spec=.35,tex=dict(color='ropeblue.jpg',bump='rope_relief.jpg',scale=(1,1)));mat('floatfoam','plastic',(.40,.145,.035),rough=.8,spec=.3,tex=dict(color='floatfoam.jpg',bump='floatfoam_relief.jpg',scale=(1,1)));leafy('rag',kind='cloth',color=(.42,.030,.028),rough=.9,spec=.2,thin=.45,two=True,through=(1.3,.9,.8),bump=dict(type='weave',size=.0012,depth=.0002));mat('tag','metal',(.5,.5,.48),metal=.75,rough=.42,dust=.25,tex=dict(color='tag.jpg',scale=(1,1)));mat('printed','plastic',(.02,.02,.022),rough=.6)
def ax_frame(a,d):
    d=nrm(d);x=nrm(np.cross(d,(0,0,1)) if abs(d[2])<.9 else np.cross(d,(0,1,0)));return x,np.cross(d,x)
A=lambda *a:np.array(*a)
def foampic(rng):
    # the net floats: bleached above, a brown line where the water stands, green slime under it, scuffs and pores. u is the turn, .75 or .25 straight down is found from ax_frame
    x,y=ax_frame((0,0,0),nrm((0,0,1)));H,W=1024,2048;u=((np.arange(W)+.5)/W*TA)[None];v=((np.arange(H)+.5)/H)[:,None];up=np.cos(u)*x[1]+np.sin(u)*y[1];n1=tfbm(H,W,5,3,rng,5);n2=tfbm(H,W,24,14,rng,5);h=up-.66+.12*n1+.05*n2
    c=mix(A([.36,.105,.022]),A([.47,.235,.095]),(ss(.1,1.,h)*.5)[...,None])*np.exp(.10*n2)[...,None];c=mix(c,A([.105,.070,.030]),(np.exp(-((h+.02)/.10)**2)*.55*ss(-.6,.5,n2))[...,None]);c=mix(c,A([.060,.068,.022]),(ss(.02,-.40,h)*.80*ss(-.9,.4,n2+.4))[...,None])
    sc=ss(1.5,2.1,np.abs(tile(H,W,40,5,rng))+.4*n1)+ss(1.6,2.2,np.abs(tile(H,W,7,60,rng))+.3*n1);c=mix(c,A([.50,.30,.17]),(np.clip(sc,0,1)*.6)[...,None]);po=ss(1.1,1.9,tile(H,W,150,300,rng));sl=np.exp(-((h-.055)/.022)**2)*np.clip(.5+.9*n2,0,1);c=mix(c,A([.50,.47,.42]),(sl*.6)[...,None]);c=mix(c,A([.12,.09,.055]),(ss(.35,1.1,n2+.5*n1)*.45)[...,None]);c*=(1-.55*po)[...,None];save_rgb('floatfoam.jpg',np.clip(c,.01,.8));save_gray('floatfoam_relief.jpg',np.clip(.5+.03*tile(H,W,110,220,rng)-.12*po-.05*np.clip(sc,0,1),0,1))
def lathe(g,a,d,prof,k,m,uv=None,wob=None,flip=False):
    """prof: (along, radius) rows, round the line a+d*t. uv: rows' v; u is the turn"""
    d=nrm(d);x,y=ax_frame(a,d);t=np.arange(k)/k*TA;pr=np.asarray(prof,np.float64);n=len(pr);R=pr[:,1][:,None]*np.ones((1,k));Z=pr[:,0][:,None]*np.ones((1,k))
    if wob is not None:dz,dr=wob(np.arange(n)[:,None],t[None]);R=R+dr;Z=Z+dz
    V=np.asarray(a)+Z[...,None]*d+(np.cos(t)[None]*R)[...,None]*x+(np.sin(t)[None]*R)[...,None]*y;F=grid(n,k);j=np.tile(np.arange(k),n-1);i=np.repeat(np.arange(n-1),k);v=np.linspace(0,1,n) if uv is None else np.asarray(uv);uvc=np.stack([np.stack([j/k,v[i]],-1),np.stack([(j+1)/k,v[i]],-1),np.stack([(j+1)/k,v[i+1]],-1),np.stack([j/k,v[i+1]],-1)],1);V=V.reshape(-1,3)
    # rings that shrink to nothing close the body; the faces must look outward
    c=np.asarray(a);q=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,3]]-V[F[:,0]]);ce=(V[F[:,0]]+V[F[:,2]])/2;ctr=V.mean(0);s=np.sum(q*(ce-ctr));
    if (s<0)!=flip:F=F[:,::-1];uvc=uvc[:,::-1]
    g.add(V,F,uvc=uvc,m=m)
def bevel_ring(z0,z1,r0,r1,e,n=4):
    """profile of a band from z0 to z1, inner radius r0, outer r1, with round edges e"""
    t=np.linspace(0,PI/2,n);return [(z0,r0)]+[(z0+e*(1-math.sin(a)),r1-e*(1-math.cos(a))) for a in t[::-1]][::-1][::-1]+[(z1-e*(1-math.sin(a)),r1-e*(1-math.cos(a))) for a in t[::-1]]+[(z1,r0)]
def stick(burnt,rng):
    """the flare itself along +y from the origin: card tube with a crimped foot, wax, the inside, the burnt end. Gives Geo by part"""
    M=['card','cardedge','wax','char','ash','slagcold','capplastic','tape_grey'];g=Geo();e=Geo();R=.0145;d=(0,1,0);o=np.zeros(3);n=60;z=np.linspace(.0016,.234,n);lump=lambda i,t:(0*t+0*i,.00022*np.sin(t*2+i*.12)+.00012*np.sin(t*5+i*.4))
    lathe(g,o,d,[(.0055,0.0002),(.0052,.0112),(.0012,.0127),(.0,.0133),(.0003,.0141)]+[(q,R) for q in z],96,0,uv=[0,0,0,.002,.004]+list(z/.234),wob=lambda i,t:(0*i*t,np.where(i>3,1,0)*(.00020*np.sin(t*2+i*.12)+.00010*np.sin(t*5+i*.4))))
    # wax poured into the foot, not quite level
    lathe(g,o,d,[(.0022,.0002),(.0020,.0060),(.0026,.0105),(.0006,.0126)],64,2,wob=lambda i,t:(.0004*np.sin(t*2+i),0*t*i))
    # the card's burnt edge: split into tongues, each curled outward and thinned to a leaf of ash
    K=420;t=np.arange(K)/K*TA;nz=lambda q,s:noise3(p3(np.cos(t)*q,np.sin(t)*q,0*t+s),5);sp=np.zeros(K)
    for a in rng.uniform(0,TA,10):sp=np.maximum(sp,rng.uniform(.4,1)*np.exp(-(np.angle(np.exp(1j*(t-a)))/rng.uniform(.03,.10))**2))
    top=np.maximum(.0015,.0150+.0055*nz(2.6,3)+.0022*nz(8,4)+.0008*nz(26,6)+.0004*nz(60,7)-.0130*sp);cur=np.clip(.45+.9*nz(3.2,8),.0,1.3);nr=40;x=np.linspace(0,1,nr)[:,None];z=.2320+x*top[None];hh=x*top[None]/.016;out=.0046*cur[None]*hh**2.4;fold=(.0007*np.sin(t*13+3*nz(2,1))[None]+.0005*noise3(p3(np.cos(t)[None]*7,np.sin(t)[None]*7,hh*2.2),9))*np.minimum(1,hh*1.6)**1.3;rr=R+.0001+out+fold;rr[0]=R-.0001;zz=z-.45*out*x;Vo=p3(np.cos(t)[None]*rr,zz,np.sin(t)[None]*rr);th=(.0014*(1-x)**1.2+.00012);Vi=p3(np.cos(t)[None]*(rr-th),zz-.2*out,np.sin(t)[None]*(rr-th));F=grid(nr,K);jj=np.arange(K);tu=np.arange(K+1)/K*3
    I=np.repeat(np.arange(nr-1),K);J=np.tile(jj,nr-1);vv=.02+.96*np.clip(hh/1.35,0,1);vv=np.concatenate([vv,vv[:,:1]],1);uvc=np.stack([p3(tu[J],vv[I,J]),p3(tu[J+1],vv[I,J+1]),p3(tu[J+1],vv[I+1,J+1]),p3(tu[J],vv[I+1,J])],1);fl=np.cross(Vo[3,1]-Vo[3,0],Vo[4,0]-Vo[3,0])@(Vo[3,0]*[1,0,1])<0;rv=lambda q,k:q[:,::-1] if k else q;g.add(Vo.reshape(-1,3),rv(F,fl),uvc=rv(uvc,fl),m=1);g.add(Vi.reshape(-1,3),rv(F,not fl),uvc=rv(uvc,not fl)*[1,.30]+[0,.45],m=1);E=np.concatenate([Vo[-1],Vi[-1]]);j2=(jj+1)%K;g.add(E,rv(np.stack([jj,j2,j2+K,jj+K],1),fl),m=4)
    # melted wax and slag that ran down: each begins as a thin film under the rim, gathers to a run and ends in a bead; all lie flat on the card
    for i in range(3 if burnt else 13):
        a0=i*2.4+rng.normal(0,.3);l=float(np.exp(rng.uniform(math.log(.012),math.log(.075))));n=70;k=17;s=np.linspace(0,1,n);w=np.linspace(-1,1,k);bead=rng.uniform(.0011,.0020);wd=rng.uniform(.0009,.0014);hw=(np.interp(s,[0,.80,1],[wd,wd*.8,wd*.8])+rng.uniform(.0020,.0050)*np.exp(-(s*l/rng.uniform(.0025,.0050))**1.3))*(1+.16*noise3(p3(s*7+i,0*s,0*s),3));zb=bead*1.25;zz=np.clip((s*l-(l-2*zb))/zb,0,2)-1;cap_=np.where(s*l>l-2*zb,np.sqrt(np.clip(1-zz**2,0,1)),0);hw=np.where(s*l>l-zb,bead*np.maximum(cap_,.02),np.maximum(hw,bead*cap_));h=np.interp(s,[0,.12,.3,.78,.90,.96,1],[.00025,.00030,.00048,.00050,.0005,.0005,.0005]);h=np.where(s*l>l-zb,bead*.8*cap_,np.maximum(h,bead*.8*cap_));an=a0+w[None]*hw[:,None]/R+(.05*np.sin(s*5+i)*l/.03)[:,None];r=R-.00006+(h[:,None]+.00006)*np.sqrt(np.clip(1-w**2,0,1))[None]**(.8)*(1+.10*noise3(p3(s[:,None]*12+i,w[None],0),4));z=.2345-s*l;V=p3(np.cos(an)*r,z[:,None],np.sin(an)*r);I=np.arange(n-1)[:,None]*k+np.arange(k-1)[None];F=np.stack([I,I+1,I+k+1,I+k],-1).reshape(-1,4);q=np.cross(V[n//2,k//2+1]-V[n//2,k//2],V[n//2+1,k//2]-V[n//2,k//2])@(V[n//2,k//2]*[1,0,1]);g.add(V.reshape(-1,3),F if q>0 else F[:,::-1],uv=p3(w[None]*.1+.5,s[:,None]*.3).reshape(-1,2),m=2 if i%3 else 5)
    # the slag: one crust from the card's inside over the rough hump into the crater. Bubbles, holes, flakes. In 'flare' it is cold and black; 'ember' is the same skin where it glows, a breath above
    pr=[(.2330,.0133),(.2400,.0131),(.2470,.0127),(.2550,.0119),(.2640,.0106),(.2720,.0090),(.2790,.0077),(.2838,.0068),(.2865,.0057),(.2862,.0046),(.2835,.0038),(.2800,.0031),(.2775,.0018),(.2770,.0001)]
    if burnt:pr=[(.2330,.0133),(.2360,.0126),(.2370,.0112),(.2330,.0098),(.2240,.0088),(.2130,.0078),(.2060,.0060),(.2035,.0035),(.2030,.0001)]
    c=curve([(b_,a_,0) for a_,b_ in pr],170)[:,:2];n,K=170,260;t=np.arange(K)/K*TA;B0=p3(np.cos(t)[None]*c[:,:1],c[:,1:],np.sin(t)[None]*c[:,:1]);T2=np.gradient(c,axis=0);nn=nrm(np.stack([T2[:,1],-T2[:,0]],1));Nn=p3(np.cos(t)[None]*nn[:,:1],nn[:,1:],np.sin(t)[None]*nn[:,:1]);am=np.minimum(1,c[:,0]/.004)[:,None]*np.interp(np.arange(n),[0,14,n],[0,1,1])[:,None]
    q=B0*1000;d=.0011*fbm3(q*.22,41,3)+.0008*np.abs(noise3(q*.55,42))-.0003+.00035*noise3(q*1.5,43)+.00016*noise3(q*3.4,44);fk=noise3(q*.42+9,45);d+=.0007*ss(.10,.16,fk)+.0005*ss(.32,.36,fk);hot=np.zeros((n,K))
    for _ in range(130):   # bubbles that burst: a hole with a raised lip
        i,j=rng.integers(12,n-6),rng.integers(K);r=rng.uniform(.0004,.0017);l=np.linalg.norm(B0-B0[i,j],axis=-1)/r;d+=-r*.95*np.clip(1-l**2,0,1)**.7+r*.22*np.exp(-((l-1.1)/.22)**2);hot=np.maximum(hot,np.clip(1-l,0,1))
    V=B0+Nn*(d*am)[...,None];F=grid(n,K);z=20;ok=np.cross(V[z,1]-V[z,0],V[z+1,0]-V[z,0])@Nn[z,0]>0;F=F if ok else F[:,::-1];uv=p3(t[None]/TA*2,np.linspace(0,1,n)[:,None]*1.2);hol=np.clip(1-.75*hot+.0*d,.2,1)*np.clip(.8+d/.002*.3,.4,1);g.add(V.reshape(-1,3),F,uv=uv.reshape(-1,2),m=5,ao=hol)
    if burnt:return g,None,M
    y=B0[...,1];Te=ss(.244,.286,y)*.92+.16*fbm3(q*.35,51,3)+.10*noise3(q*2.2,52)+.30*hot*ss(.243,.268,y)-60*np.clip(d,-.001,.002)*ss(.286,.270,y);Te=np.where(np.arange(n)[:,None]>105,np.maximum(Te,.80+.12*noise3(q*1.1,53)),Te);f_=(Te[:-1]+Te[1:])/2;f_=f_+np.random.default_rng(5).uniform(-.055,.055,f_.shape)*ss(.34,.40,f_);      # (grain by grain, so that no step shows as a line)
    lev=np.searchsorted([.34,.44,.55,.67,.79,.90],f_)-1;W=V+Nn*.00012;k=lev.ravel()>=0;e.add(W.reshape(-1,3),F[k],uv=uv.reshape(-1,2),m=lev.ravel()[k]);return g,e,M
def put(g,a,d):
    """a thing made along +y laid along d from a"""
    d=nrm(d);y=np.array([0,1.,0]);ax=np.cross(y,d);s=np.linalg.norm(ax);an=math.atan2(s,d[1])
    for i in range(len(g.V)):g.V[i]=(rot(g.V[i],ax/max(s,1e-9),an) if s>1e-9 else g.V[i])+np.asarray(a)
    return g
def hull(y,P,R,off,k=72):
    """a belt round two sticks (centres P, radii R) at height y: the rounded outline of both, off outside"""
    t=np.arange(k)/k*TA;D=np.stack([np.cos(t),np.sin(t)],1);S=np.max(np.stack([D@np.asarray(p)[[0,2]]+r for p,r in zip(P,R)]),0)+off;dS=(np.roll(S,-1)-np.roll(S,1))/(2*TA/k);x=S*D[:,0]-dS*D[:,1];z=S*D[:,1]+dS*D[:,0];return np.stack([x,np.full(k,y),z],1)
def belt(g,y0,y1,at,off,m,turns,rng,thick=.0004):
    """tape wound round both sticks, turn over turn, pulled into small folds where it bridges the gap; the last turn ends on the front, one corner lifted"""
    k=220;n=23
    for q in range(turns):
        last=q==turns-1;a,b=y0+rng.normal(0,.0024),y1+rng.normal(0,.0024);ys=np.linspace(a,b,n);L=[]
        for y in ys:P,R=at(y);L.append(hull(y,P,R,off+thick*q,k))
        V=np.array(L);c=V.mean(1,keepdims=True);O=nrm((V-c)*[1,0,1]);ph=np.arange(k)/k*TA;w=np.linspace(-1,1,n)[:,None];d=.00016*noise3(p3(np.cos(ph)[None]*3,np.sin(ph)[None]*3,w*3+q*7),31)
        for _ in range(9):   # folds: thin ridges running slantwise from an edge, fading out
            p,sl,l=rng.uniform(0,TA),rng.normal(0,.35),rng.uniform(.5,1.6);sg=rng.choice([-1,1]);e=np.angle(np.exp(1j*(ph[None]-p-sl*(w-sg))));f=np.clip(1-np.abs(w-sg)/l,0,1);d=d+rng.uniform(.0003,.0010)*f**.7*np.exp(-(e/(.020+.02*f))**2)
        V=V+O*d[...,None];V[...,1]+=.0018*np.sin(ph[None]*1.+q*2)+.0004*np.sin(ph*5+q)[None];s=np.arange(k+1);V=V[:,s%k]
        for h in(0,-1):V[h]-=O[h][s%k]*thick*.9
        if last:m0=int(k*.83);V=V[:,:m0];O2=O[:,s%k][:,:m0];x=np.linspace(0,1,m0)[None];li=.0075*ss(.90,1,x)**1.5*np.clip(.15+.85*(w*.5+.5),0,1)**1.4+.0004*ss(.985,1,x);V=V+O2*li[...,None]-np.array([0,.004,0])*(ss(.90,1,x)**2*(w*.5+.5)**2)[...,None]
        K=V.shape[1];i=np.arange(n-1)[:,None]*K+np.arange(K-1)[None];F=np.stack([i,i+K,i+K+1,i+1],-1).reshape(-1,4);z=np.cross(V[5,1]-V[5,0],V[6,0]-V[5,0])@O[5,0];al=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(V[n//2],axis=0),axis=1))]);uv=p3(al[None]/.17+q*.37,np.linspace(0,1,n)[:,None]).reshape(-1,2);g.add(V.reshape(-1,3),F if z<0 else F[:,::-1],uv=uv,m=m)
        if last:g.add((V-O2*.0003).reshape(-1,3),F[:,::-1] if z<0 else F,uv=uv,m=m)
def wire(g,y,at,r,turns,rng,m):
    """binding wire: a few turns drawn tight and a twisted end"""
    k=60;P=[]
    for q in range(turns):
        c,R=at(y+q*r*2.1);h=hull(y+q*r*2.1,c,R,r*.9,k);h[:,1]+=np.linspace(0,r*2.1,k)+.0008*np.sin(np.arange(k)/k*TA*2+1);P.append(h)
    P=np.concatenate(P);tube(g,P,r,8,m=m);e=P[-1];o=nrm(e*[1,0,1]);x=np.linspace(0,1,40)
    for h in(0,PI):s=nrm(np.cross(o,(0,1,0)));c=e+o*(.002+.021*x[:,None])+np.array([0,-.010,0])*x[:,None]**2+(s*np.cos(x*22+h)[:,None]+np.array([0,1,0])*np.sin(x*22+h)[:,None])*r*1.05;tube(g,c,r,7,m=m)
def rope(g,P,r,m,strands=3,lay=.030,k=12,fray=(False,False),rng=None,fuzz=0):
    """a laid rope along P, radius r. fray: which ends are untwisted, with loose yarns. fuzz: loose hairs a metre"""
    P=even(np.asarray(P,np.float64),max(24,int(np.linalg.norm(np.diff(P,axis=0),axis=1).sum()/(lay/12))))
    T,N,B=frames(P);s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);Z=s[-1];op=np.zeros(len(s))
    for e,d in((0,s),(1,Z-s)):
        if fray[e]:op=np.maximum(op,ss(.016,0,d))
    for i in range(strands):
        a=s/lay*TA+i*TA/strands;c=P+(np.cos(a)[:,None]*N+np.sin(a)[:,None]*B)*(r*.50*(1+2.6*op**1.5))[:,None];T2,N2,B2=frames(c);w=np.arange(k+1)/k*TA;w[-1]=0;R=r*.545*(1-.25*op);V=c[:,None]+(np.cos(w)[None]*R[:,None])[...,None]*N2[:,None]+(np.sin(w)[None]*R[:,None])[...,None]*B2[:,None];I=np.arange(len(c)-1)[:,None]*(k+1)+np.arange(k)[None];g.add(V.reshape(-1,3),np.stack([I,I+1,I+k+2,I+k+1],-1).reshape(-1,4),wrap=True,uv=p3(np.arange(k+1)[None]/k,s[:,None]/(r*7)+i*.3).reshape(-1,2),m=m,N=nrm(V-c[:,None]).reshape(-1,3),ao=np.clip(.45+.55*(.5+.5*np.sum(nrm(V-c[:,None])*nrm(c-P)[:,None],-1)),0,1))
        for e in(0,1):
            if fray[e] and rng is not None:M=34;p=c[0 if e==0 else -1];d=T2[0]*-1 if e==0 else T2[-1];hairs(g,p+rng.normal(0,r*.3,(M,3)),nrm(d+rng.normal(0,.42,(M,3))+np.array([0,-.12,0])),rng.uniform(.004,.017,M),rng,m,t=(.00010,.00028),n=6)
    if fuzz and rng is not None:M=int(fuzz*Z);j=rng.integers(0,len(P),M);o=nrm(rng.normal(0,1,(M,3)));o=nrm(o-T[j]*np.sum(o*T[j],1,keepdims=True));hairs(g,P[j]+o*r*.95,nrm(o+T[j]*rng.normal(0,1.6,(M,1))),rng.uniform(.0015,.006,M),rng,m,t=(.00005,.00012),n=5)
def knot(p,din,dout,up,r):
    """places of a tied overhand knot at p: the rope comes along din, goes round itself and leaves along dout"""
    t=np.linspace(.42,TA-.42,34);s=r*1.18;q=p3(np.sin(t)+2*np.sin(2*t),np.cos(t)-2*np.cos(2*t),-np.sin(3*t))*s;x=nrm(din);z=nrm(np.cross(x,up));q=q[:,:1]*z+q[:,1:2]*x*1.0+q[:,2:]*np.asarray(up,float)*1.05;return p+q-q.mean(0)+np.asarray(up)*r*.9
def nailhead(g,p,d,r,m):lathe(g,p,d,[(-.004,r*.5),(0,r*.95),(.0006,r),(.0012,r*.9),(.0016,r*.5),(.0016,.00001)],20,m,wob=lambda i,t:(0*i*t,.03*r*np.sin(t*3+1)*(i>0)))
def damp(g0,h=.20):
    # the foot of a stake that stands on the pan: dark and slimy as high as the water climbs in the wood, a pale line of salt above it. g0: how much of it is under the ground
    def f(col,rel,s,u,rng):
        n=tfbm(len(s),len(u),9,5,rng,5);n2=tfbm(len(s),len(u),60,26,rng,4);z=np.asarray(s).reshape(-1,1)-g0+.045*n+.012*n2
        col=col*(1-.62*ss(h,h*.45,z))[...,None];col=mix(col,A([.040,.044,.020]),(ss(h*.6,.0,z)*.45*ss(-.8,.6,n2))[...,None])
        w=np.exp(-((z-h*1.12)/.022)**2)*.62+np.exp(-((z-h*1.5)/.03)**2)*.25;return mix(col,A([.52,.50,.46]),(np.clip(w*ss(-1.2,.5,n2),0,1))[...,None]),rel
    return f
def make():
    rng=np.random.default_rng(88);t0=time.time();new();CR.materials()
    if not(os.environ.get('KEEP_OWN') and os.path.exists(OUT+'/rope_relief.jpg')):pics(np.random.default_rng(881))
    foampic(np.random.default_rng(12));materials();P={};info={};tapered=lambda y:np.interp(y,[-.30,-.20,.02,.60,.655],[.017,.021,.0225,.021,.0205])
    # ---- stake and flare: a split stake with a knot, its top beaten flat and frayed by the hammer
    ys=np.linspace(-.30,.655,80);c=np.stack([.0016*np.sin(ys*7),ys,.0014*np.cos(ys*6)-.0010],1);O,f=body('stake','stake',c,tapered(ys),rng,'stake','stake',90000,4096,768,1700,170,('point','mallet'),knots=[(.62,.62,.0085),(.86,.15,.005)],oval=.06,square=.45,paint=damp(.30,.10));g=Geo();M=120;a=np.repeat(rng.uniform(0,TA,14),M)[:M]+rng.normal(0,.11,M);a=np.concatenate([rng.normal(q,rng.uniform(.03,.16),9) for q in rng.uniform(0,TA,13)]);M=len(a);T0=f['T'][-1];e=(np.cos(a)[:,None]*f['N'][-1]+np.sin(a)[:,None]*f['B'][-1]);hairs(g,f['P'][-1]+e*.0205*rng.uniform(.93,1.02,(M,1))+T0*rng.uniform(-.006,-.001,(M,1)),nrm(e*rng.uniform(.25,1.,(M,1))+T0*rng.normal(-.1,.9,(M,1))+rng.normal(0,.35,(M,3))),np.minimum(.010,rng.exponential(.0026,M)+.0010),rng,0,t=(.00012,.0006),n=5);O.append(g.obj('stake_frays',['stake']));P['stake']=O
    at=lambda y:([np.array([0,y,0]),A_+D_*((y-A_[1])/D_[1])],[float(tapered(y))*1.07,.0146]);g=Geo();belt(g,.526,.570,at,.0008,0,4,rng);wire(g,.594,at,.0010,3,rng,1);bind=g.obj('bind',['tape_grey','wire'])
    s,e,M=stick(False,rng);P['flare']=[put(s,A_,D_).obj('flare',M),bind];P['ember']=[put(e,A_,D_).obj('ember',[f'glow{i+1}' for i in range(6)])];info['tip']=np.round(A_+D_*.288,4).tolist();info['dir']=np.round(D_,4).tolist()
    s,_,M=stick(True,rng);put(s,(-.117,.0143,0),(1,.012,.05));P['flareold']=[s.obj('flareold',M)]
    g=Geo();pr=[(.0002,.00001),(.0,.0118),(.0006,.0150),(.0018,.0160)]+[(z,.0162+.0002*(i%2)) for i,z in enumerate(np.linspace(.004,.030,14))]+[(.0312,.0160),(.0315,.0152),(.0300,.0147),(.004,.0146),(.0030,.00001)];lathe(g,(0,.0163,0),(1,.0,.3),pr,144,0,wob=lambda i,t:(0*i*t,.00022*np.cos(t*24)*((i>3)&(i<18))));lathe(g,(-.0006,.0163,-.0002),(-1,0,-.3),[(-.0004,.0112),(.0004,.0110),(.0007,.0100),(.0008,.00001)],72,1);P['cap']=[g.obj('cap',['capplastic','strike'])]
    P['float']=raft(np.random.default_rng(77));info['float']=dict(at=[0,-.30,0],water=0.)
    # ---- the marker poles ----
    def poletop(n,H,r0,r1,bow,sty,ends,**k):
        y=np.linspace(-.45,H,120);x=np.stack([bow*np.sin((y+.45)/(H+.45)*PI)*1.+.004*np.sin(y*5),y,bow*.5*np.sin((y+.45)/(H+.45)*PI*1.6+1)-bow*.5*math.sin(1+.0)],1);x-=np.array([np.interp(0,y,x[:,0]),0,np.interp(0,y,x[:,2])]);return body(n,n,x,np.interp(y,[-.45,H],[r0,r1]),rng,sty,n,k.pop('target',110000),k.pop('H',4096),k.pop('W',768),k.pop('gz',1900),k.pop('gw',180),ends,**k)
    O,f=poletop('poleA',2.10,.0245,.0195,.022,'pole',('point','old'),knots=[(.33,.2,.009),(.52,.75,.010),(.71,.45,.008),(.86,.1,.007)],oval=.03,paint=damp(.45,.16));g=Geo()
    for i,(y,m) in enumerate(((1.42,0),(1.52,1),(1.62,0),(1.72,1),(1.82,0))):wrap(g,f,y+.45,.1035,m,rng,i)
    P['poleA']=O+[g.obj('poleA_tape',['tape_red','tape_white'])]
    def paintB(col,rel,s,u,rng):
        col,rel=damp(.45,.12)(col,rel,s,u,rng)
        n=tfbm(len(s),len(u),40,6,rng,5);k=ss(1.70,1.712,s[:,None]+.004*n);wear=ss(.30,.52,n+.35*tile(len(s),len(u),30,40,rng)+.30*tile(len(s),len(u),160,110,rng)+.12+.9*ss(2.02,2.15,s)[:,None]);ed=np.exp(-((wear-.5)/.3)**2);p=np.array([.43,.030,.022])*np.exp(.10*n)[...,None];w=np.array([.56,.54,.49])*np.exp(.08*n)[...,None];z=s[:,None];k2=ss(1.92,1.925,z+.003*n);c=mix(col,mix(w,p,k2[...,None])*(1-.25*ed)[...,None],(k*(1-wear*.92))[...,None]);return c,rel+(.00022*k*(1-wear)).astype(np.float32)
    O,f=poletop('poleB',1.70,.0235,.0232,.007,'pole',('point','sawn'),knots=[(.6,.12,.007),(.75,.63,.006)],square=.97,paint=paintB,heart=(.5,-2.2));g=Geo();y=1.33;p=np.array([np.interp(y+.45,f['S'],f['P'][:,0]),y,np.interp(y+.45,f['S'],f['P'][:,2])]);tagplate(g,p+np.array([float(np.interp(y+.45,f['S'],f['R']))*.92+.0006,0,0]),rng);P['poleB']=O+[g.obj('poleB_tag',['tag','nail','printed'])]
    kn=[(.40,.3,.012),(.55,.8,.010),(.68,.15,.009),(.8,.55,.007)];O,f=poletop('poleC',1.90,.0190,.0125,.050,'mang',('point','broken'),knots=kn,oval=.05,paint=damp(.45,.13),capamp=(1.,1.5));O+=rag(f,1.66,rng)
    for j,(q,u,r) in enumerate(kn):i=int(q*(len(f['S'])-1));Q,_=branch(f'poleC_{j}',f,i,u*TA,min(r*.75,f['R'][i]*.55),r*(1.2,3.4,1.6,2.2)[j],rng,'mang',f'poleC_{j}',.8,0,('sawn','broken','worn','broken')[j],r*.95,6000);O+=Q
    P['poleC']=O
    O,f=poletop('post',1.45,.108,.094,.012,'post',('broken','old'),target=200000,W=2048,gz=1500,gw=380,knots=[(.5,.3,.030),(.72,.72,.024)],oval=.03,paint=damp(.45,.24));P['post']=O
    for k,O in P.items():
        for i,o in enumerate(O):o['part']=k
        sz=max(max(o.dimensions) for o in O);softshade(O,max(.0025,min(.012,sz/90)),max(.03,min(.2,sz*.3)),thin=('rag',),ground=k not in('float','flare','ember','stake'))
        print(k,sum(len(o.data.loops)-2*len(o.data.polygons) for o in O),[np.round(np.stack(bbox(o)),3).tolist() for o in O[:1]])
    json.dump(info,open(OUT+'/flare.json','w'));json.dump(MATS,open(OUT+'/flare_mats.json','w'));save_blend('flare');print('flare',time.time()-t0);return P
def soak(col,rel,s,u,rng):
    """wood that floats: soaked, slimy in places, the salt of a hundred dryings, dirt in the grain"""
    n=tfbm(len(s),len(u),7,3,rng,5);n2=tfbm(len(s),len(u),30,9,rng,4);k=(.60*np.exp(.18*n+.12*n2))[...,None];col=col*k;col=mix(col,np.array([.050,.046,.024]),(ss(.2,1.3,n+.5*n2)*.62)[...,None]);col=mix(col,np.array([.065,.055,.042]),(ss(.1,-.9,n2+.3*n)*.45)[...,None]);return mix(col,np.array([.42,.40,.36]),(ss(.75,1.6,n2-.4*n)*.45)[...,None]),rel
def raft(rng):
    """the float. Plank A lies along x on two net floats, plank B across it; each float is bound to plank A with a square lashing: over the plank, down its edge, round under the float (into which it presses), up the
       other side, twice round, tied with a knot; the tow line goes twice round the plank's end and is knotted too"""
    F=[];yA=.0245;tk=.0325*.92*.45;hw=.0325*.92*1.48;yB=yA+2*tk;FR_=.040;fy=yA-tk+.0028-FR_;r=.0021
    for i,(n,p,q) in enumerate((('plankA',(-.235,yA,.0),(.235,yA,.0)),('plankB',(0,yB,-.225),(0,yB,.225)))):O,_=body(n,n,curve([p,mix(np.array(p),np.array(q),.5)+[0,.0012,0],q],50),.0325,rng,'pole',n,60000,3072,1024,900,240,('sawn','sawn'),square=.95,flat=(.45,1.48),up=(0,1,0),paint=soak,heart=((.35,-1.9),(-.6,2.3))[i]);F+=O
    g=Geo();turn=.0046
    for sx in(-.160,.160):
        # the foam: turned, its edges round, the hole through it worn; dented by plank and rope, nicked, pitted
        L=.075;c=curve([(-L+.0035,.0098),(-L+.0008,.0125),(-L,.0165),(-L+.0004,.0240),(-L+.0035,.0325),(-L+.0100,.0378),(-L+.0200,.0398),(-.03,.0400),(.03,.0400),(L-.0200,.0398),(L-.0100,.0378),(L-.0035,.0325),(L-.0004,.0240),(L,.0165),(L-.0008,.0125),(L-.0035,.0098)],150);ho=np.stack([np.linspace(L-.0035,-L+.0035,16)[1:],0*np.arange(15)+.0092],1);pr=np.concatenate([c,ho]);n,K=len(pr),220;t=np.arange(K)/K*TA;co,si=np.cos(t),np.sin(t);B0=p3(sx+pr[:,1:]*co[None],fy+pr[:,1:]*si[None],pr[:,:1]);T2=np.gradient(pr,axis=0);nn=nrm(np.stack([T2[:,1]*0+T2[:,1],-T2[:,0]],1));nr=np.where(np.arange(n)<150,1,-1)
        Nn=nrm(p3(co[None]*np.maximum(np.abs(T2[:,:1]),1e-9)*nr[:,None],si[None]*np.maximum(np.abs(T2[:,:1]),1e-9)*nr[:,None],-T2[:,1:]*np.sign(T2[:,:1]+1e-12)*1.));out=(np.arange(n)<150)[:,None];q=B0*1000/40;d=.0005*noise3(q*1.3+sx*9,3)+.00022*noise3(q*5,4)+.00010*noise3(q*22,5);cut=np.zeros((n,K))
        for _ in range(46):   # nicks and dents
            i,j=rng.integers(4,146),rng.integers(K);w=rng.uniform(.0010,.0050);ax=nrm(rng.normal(0,1,3));v=B0-B0[i,j];e=np.sqrt(np.sum(v*v,-1)-.80*np.sum(v*ax,-1)**2)/w;h=np.clip(1.05-e,0,1)**.55;d-=h*w*rng.uniform(.18,.42)*out;cut=np.maximum(cut,h*out)
        z=B0[...,2];y=B0[...,1]
        for sg in(-1,1):
            for q_ in(0,1):d-=.0026*np.exp(-(np.abs(z-sg*(hw+r+turn*q_))/.0026)**2.4)*(y<yA-tk-.004)*out
        V=B0+Nn*d[...,None];V[...,1]=np.where((np.abs(z)<hw+.001)&(V[...,1]>yA-tk-.0006),yA-tk-.0006,V[...,1]);F_=grid(n,K);ok=np.cross(V[70,1]-V[70,0],V[71,0]-V[70,0])@Nn[70,0]>0;v=np.concatenate([np.linspace(0,1,150),np.linspace(.98,.02,15)]);u=(np.arange(K+1)/K);j=np.tile(np.arange(K),n-1);i=np.repeat(np.arange(n-1),K);uvc=np.stack([p3(u[j],v[i]),p3(u[j+1],v[i]),p3(u[j+1],v[i+1]),p3(u[j],v[i+1])],1);F_=np.concatenate([F_,np.stack([(n-1)*K+np.arange(K),(n-1)*K+(np.arange(K)+1)%K,(np.arange(K)+1)%K,np.arange(K)],1)]);uvc=np.concatenate([uvc,np.zeros((K,4,2))+.02]);g.add(V.reshape(-1,3),F_ if ok else F_[:,::-1],uvc=uvc if ok else uvc[:,::-1],m=0,ao=np.where(out,1-.45*cut,.35)*np.ones((n,K)))
        # the lashing, as one line
        path=[];rad=FR_-.0026+r;yt=yA+tk+r*.92;ze=hw+r*.95
        for q_ in(0,1,2):
            e=turn*q_;X=rad;zz=ze+e;s0=1 if q_<2 else 1
            # over the plank toward +z, under the float at +z, back over the plank toward -z, under the float at -z
            path+=[(-X-e*.9,yt,-hw*.86),(-X-e*.9,yt,0),(-X-e*.9,yt,hw*.86)]
            if q_==2:break
            path+=[(-X-e*.4,yt-.002,zz-.0005),(-X,yA-.004,zz),(-X,fy+.004,zz)];path+=[(X*math.cos(a),fy+X*math.sin(a),zz) for a in np.linspace(-PI,0,15)[1:-1]];path+=[(X,fy+.004,zz),(X,yA-.004,zz),(X+e*.4,yt-.002,zz-.0005)];path+=[(X+e*.9,yt,hw*.86),(X+e*.9,yt,0),(X+e*.9,yt,-hw*.86),(X+e*.4,yt-.002,-zz+.0005),(X,yA-.004,-zz),(X,fy+.004,-zz)];path+=[(X*math.cos(a),fy+X*math.sin(a),-zz) for a in np.linspace(0,-PI,15)[1:-1]];path+=[(-X,fy+.004,-zz),(-X,yA-.004,-zz),(-X-e*.4-.001,yt-.002,-zz+.0005)]
        path=np.array(path)[:-1];kp=np.array([-rad+.004,yt,.012]);end=path[-1];kn=knot(kp,(.55,0,.83),(1,0,.2),(0,1,0),r);tail=[kn[-1]+np.array([.007,-.001,.004]),kn[-1]+np.array([.016,-.0022,.003]),kn[-1]+np.array([.030,-.0022,-.004])];A=curve(np.concatenate([path,kn,tail]),1100);A=A+[sx,0,0];rope(g,A,r,1,3,.0135,12,(True,True),rng,260)
    for x,z in((-.018,-.018),(.020,.016),(-.015,.021),(.017,-.020)):nailhead(g,np.array([x,yB+tk+.0004,z]),(.05,1,.03),.0032,2)
    # the tow line: twice round the plank, its own end tied round it, then down into the water
    R=.0026;h=hw+R*.95;v=tk+R*.92;xs=-.206;p=[]
    def round_(x0,x1):return [(x0,yA-v,-h*.80),(mix(x0,x1,.1),yA-v*.80,-h-.0003),(mix(x0,x1,.2),yA+v*.80,-h-.0003),(mix(x0,x1,.3),yA+v,-h*.80),(mix(x0,x1,.5),yA+v,0),(mix(x0,x1,.7),yA+v,h*.80),(mix(x0,x1,.8),yA+v*.80,h+.0003),(mix(x0,x1,.9),yA-v*.80,h+.0003),(mix(x0,x1,.93),yA-v,h*.80),(x1,yA-v,0)]
    p+=[(xs+.006,yA-v,.012)]+round_(xs+.004,xs-.0016)+round_(xs-.0016,xs-.0072);k_=np.array([xs-.013,yA-v-.0010,-.004]);kn=knot(k_,(-1,0,-.1),(-1,0,0),(0,-1,0),R);l0=kn[-1];p=np.concatenate([np.array(p),kn,[l0+[-.012,-.001,.004],(-.262,.004,.012),(-.300,-.026,.020),(-.42,-.085,.045),(-.60,-.15,.03)]]);rope(g,curve(p,900),R,3,3,.0165,12,(True,False),rng,200);F.append(g.obj('floatbits',['floatfoam','rope','nail','ropeblue']))
    ys=np.linspace(yB+tk-.004,.655-.30,40);O,_=body('floatpost','floatpost',np.stack([0*ys,ys,0*ys],1),np.interp(ys,[.04,.355],[.0215,.0205]),rng,'stake','floatpost',60000,2048,768,900,170,('sawn','mallet'),oval=.06,square=.45,paint=soak,knots=[(.55,.3,.006)]);F+=O;g=Geo()
    for i,a in enumerate((.4,2.5,4.6)):   # three wedges round the post's foot
        ou=np.array([math.cos(a),0,math.sin(a)]);b=np.array([0,yB+tk-.0008,0])+ou*.0335;t=np.linspace(0,1,24)[:,None];cc=b+np.array([0,1,0])*.054*t-ou*.0095*t;O,_=body(f'wedge{i}',f'wedge{i}',cc,np.interp(t[:,0],[0,1],[.0135,.0052]),rng,'stake',f'wedge{i}',9000,768,512,220,120,('sawn','mallet'),square=.93,flat=(.92,1.12),up=ou,paint=soak,heart=(.4,2.));F+=O;nailhead(g,b+ou*.0085+[0,.020,0],nrm(ou+np.array([0,.35,0])),.0026,0)
    F.append(g.obj('wedgenails',['nail']));return F
def wrap(g,f,s0,w,m,rng,i):
    """a band of tape round a pole, laid on in two turns, its end lifting a little"""
    n,k=14,90;s=np.linspace(s0,s0+w,n);L=lambda A:np.stack([np.interp(s,f['S'],A[:,j]) for j in range(3)],1);P,N,B,T=L(f['P']),L(f['N']),L(f['B']),L(f['T']);R=np.interp(s,f['S'],f['R'])
    for q in(0,1):
        t=np.linspace(0,TA*(1. if q==0 else .72),k,endpoint=q==1)+i*1.3;sl=.002*np.sin(t+i)*(1 if q else -1);r=R[:,None]*1.035+.0006+.00045*q+.0003*noise3(np.stack([np.cos(t)[None]*6+0*s[:,None],np.sin(t)[None]*6+0*s[:,None],s[:,None]*70+0*t[None]],-1),i+4)
        r[[0,-1]]-=.0004
        if q:r+=.0045*ss(.93,1,np.linspace(0,1,k))[None]*np.linspace(.3,1,n)[:,None]
        V=P[:,None]+(np.cos(t)[None]*r)[...,None]*N[:,None]+(np.sin(t)[None]*r)[...,None]*B[:,None]+sl[None,:,None]*T[:,None];F=grid(n,k,q==0);kk=k if q==0 else k-1;j=np.tile(np.arange(kk),n-1);ii=np.repeat(np.arange(n-1),kk);uvc=np.stack([np.stack([(j+a)/k,(ii+b)/(n-1)],-1) for a,b in((0,0),(1,0),(1,1),(0,1))],1);g.add(V.reshape(-1,3),F,uvc=uvc,m=m)
def tagplate(g,p,rng):
    """a small aluminium tag, bent a little, nailed on, with the number 7 punched in"""
    n=130;y=np.linspace(-.024,.024,n);z=np.linspace(-.016,.016,n);Y,Z=np.meshgrid(y,z,indexing='ij');q=np.maximum(np.abs(Y)/.024,np.abs(Z)/.016);c=.004;yy=np.clip(Y,-.024+c,.024-c);zz=np.clip(Z,-.016+c,.016-c);d=np.stack([Y-yy,Z-zz],-1);l=np.linalg.norm(d,axis=-1);k=np.where(l>c,c/np.maximum(l,1e-9),1)[...,None];Y,Z=yy+d[...,0]*k[...,0],zz+d[...,1]*k[...,0];X=.0006+.0016*ss(.006,.024,Y)*ss(-.004,.016,Z)+.0002*np.sin(Y*300)
    seg=lambda a,b:(lambda ab:np.linalg.norm(np.stack([Y,Z],-1)-(np.array(a)+np.clip(((np.stack([Y,Z],-1)-a)@ab)/(ab@ab),0,1)[...,None]*ab),axis=-1))(np.array(b)-np.array(a));e=np.minimum(seg((.010,.0065),(.010,-.0065)),seg((.010,-.0065),(-.011,.0015)));X=X-.0005*np.exp(-(e/.0011)**2);V=np.asarray(p)+np.stack([X,Y,Z],-1);i=np.arange(n-1)[:,None]*n+np.arange(n-1)[None];F=np.stack([i,i+n,i+n+1,i+1],-1).reshape(-1,4)[:, ::-1];V2=V-[.0009,0,0];g.add(np.concatenate([V.reshape(-1,3),V2.reshape(-1,3)]),np.concatenate([F,F[:, ::-1]+n*n]),uv=np.tile(p3(Z/.032+.5,Y/.048+.5).reshape(-1,2),(2,1)),m=0)
    e=np.concatenate([np.arange(n),np.arange(1,n)*n+n-1,(n-1)*n+np.arange(n-2,-1,-1),np.arange(n-2,-1,-1)*n]);g.add(np.concatenate([V.reshape(-1,3)[e],V2.reshape(-1,3)[e]]),np.stack([np.arange(len(e)-1),np.arange(1,len(e)),np.arange(1,len(e))+len(e),np.arange(len(e)-1)+len(e)],1),m=0);nailhead(g,np.asarray(p)+[.0008,.0185,0],(1,.05,0),.0026,1);nailhead(g,np.asarray(p)+[.0008,-.0195,.001],(1,-.04,.03),.0026,1)
def rag(f,h,rng):
    """a strip of red cloth, tied round the pole with a knot; its two ends hang and blow (Blender's own cloth would do no better at this size)"""
    s0=h+.45;g=Geo();L=lambda s,A:np.array([np.interp(s,f['S'],A[:,j]) for j in range(3)]);c=L(s0,f['P']);R=float(np.interp(s0,f['S'],f['R']));k=90;n=14;t=np.arange(k)/k*TA
    for q in range(2):
        w=np.linspace(-.022,.022,n);r=R*1.06+.0012+.0016*q+.0022*np.abs(noise3(np.stack([np.cos(t)[None]*1.5+0*w[:,None],np.sin(t)[None]*1.5+0*w[:,None],w[:,None]*160+q*5+0*t[None]],-1),3));pin=1-.55*np.exp(-((t-.3)/.5)**2);V=c+np.stack([np.cos(t)[None]*r,(w[:,None]*pin[None])+.010*np.sin(t+q*2)[None],np.sin(t)[None]*r],-1);g.add(V.reshape(-1,3),grid(n,k)[:, ::-1])
    kn=c+np.array([math.cos(.3),0,math.sin(.3)])*(R+.009);th=np.linspace(0,PI,16);ph=np.linspace(0,TA,28,endpoint=False);D=np.stack([np.sin(th)[:,None]*np.cos(ph),np.cos(th)[:,None]*np.ones(28),np.sin(th)[:,None]*np.sin(ph)],-1);rr=.0125*(1+.22*noise3(D*2.4+3,5)+.10*np.sin(D[...,1]*9+D[...,0]*6));g.add((kn+D*rr[...,None]*[1,.85,1]).reshape(-1,3),grid(16,28)[:, ::-1] if True else 0)
    # two tails: strips of small links held together, in a breeze toward +x (solved by hand: Verlet)
    for q,(l,w0) in enumerate(((.42,.046),(.31,.040))):
        n,m=int(l/.0075),9;a=.3+(q-.5)*.5;d0=np.array([math.cos(a),-.4,math.sin(a)]);X=kn+d0*.008+nrm(d0)*np.linspace(0,l,n)[:,None,None]+np.array([0,1,0])*0+np.stack([0*np.arange(m),(np.arange(m)-(m-1)/2)*w0/(m-1),0*np.arange(m)],1)[None]*np.interp(np.arange(n),[0,8],[.25,1])[:,None,None];O=X.copy();pin=X[0].copy();ds,dt=l/(n-1),w0/(m-1)
        for it in range(900):
            v=(X-O)*.985;O=X.copy();gu=np.array([1.0+.5*math.sin(it*.021+q),0,.42+.45*math.sin(it*.013)]);e1=np.gradient(X,axis=0);e2=np.gradient(X,axis=1);N=nrm(np.cross(e1,e2));fl=noise3(np.stack([X[...,0]*9-it*.05,X[...,1]*9,X[...,2]*9+q*7],-1),6)[...,None];X=X+v+(np.array([0,-9.8,0])*.00012+N*(np.sum(N*gu,-1,keepdims=True)*.00125*(1+.9*fl)));X[0]=pin
            for _ in range(5):
                for ax,re in((0,ds),(1,dt)):
                    for h in(0,1):
                        if ax==0:A,B=X[h:-1:2],X[h+1::2]
                        else:A,B=X[:,h:-1:2],X[:,h+1::2]
                        z=min(A.shape[ax],B.shape[ax]);A=A[:z] if ax==0 else A[:,:z];B=B[:z] if ax==0 else B[:,:z];D_2=B-A;ln=np.linalg.norm(D_2,axis=-1,keepdims=True)+1e-9;co=D_2*(1-re/ln)*.5;A+=co;B-=co
                X[0]=pin;e=X-c;e[...,1]=0;le=np.linalg.norm(e,axis=-1,keepdims=True);X+=np.where(le<R+.004,e/le*(R+.004-le),0)
        X[-1]+=rng.normal(0,.0016,(m,3));i=np.arange(n-1)[:,None]*m+np.arange(m-1)[None];g.add(X.reshape(-1,3),np.stack([i,i+1,i+m+1,i+m],-1).reshape(-1,4),uv=np.stack([np.tile(np.linspace(0,w0,m),n),np.repeat(np.linspace(0,l,n),m)],1))
        j=rng.integers(0,m,70);hairs(g,X[-1,j]+rng.normal(0,.001,(70,3)),nrm(X[-1,4]-X[-4,4]+rng.normal(0,.006,(70,3))),rng.uniform(.005,.026,70),rng,0,t=(.00010,.00022),n=7)
    o=g.obj('rag',['rag']);q=o.modifiers.new('s','SUBSURF');q.levels=1;q.render_levels=1;return [o]
if __name__=='__main__':P=make()
