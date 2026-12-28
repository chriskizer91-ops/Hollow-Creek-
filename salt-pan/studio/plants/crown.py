"""WHAT SITS UNDER THE CROWN of a palm: old leaf bases (boots), the brown cloth of the sheaths in torn sheets, flower stalks, their ribbed sheaths (boats), nuts in bunches with their caps.
   lod: 1 for the near model, above 1 fewer corners for the far one."""
from common import *
from trunk import wrapnormals,hairs
import pictures_crown as PC
MATS_C=['boot','coir','nut','calyx','rib','boat','flower','coir_sheet','petiole']
def pictures():
    for n,(f,s) in PC.ALLP.items():
        last=dict(stalks='rib_dead_relief',cloth='coir_sheet_relief',boots='boat_relief',nuts='calyx_relief')[n]
        if not(os.environ.get('KEEP_PICTURES') and os.path.exists(f'{OUT}/{last}.jpg')):f(np.random.default_rng(s))
def materials():
    T=lambda n:dict(color=n+'.jpg',bump=n+'_relief.jpg',scale=(1,1))
    mat('boot','bark',(.17,.125,.085),rough=.9,spec=.25,dust=.6,tex=T('boot'));mat('coir','cloth',(.185,.118,.066),rough=.9,spec=.2,two=True,dust=.4);mat('coir_sheet','cloth',(.13,.082,.048),rough=.95,spec=.15,two=True,dust=.5,tex=T('coir_sheet'))
    mat('nut','leaf',(.17,.155,.035),rough=.40,spec=.5,coat=.12,coatRough=.35,dust=.4,tex=T('nut'));mat('calyx','leaf',(.145,.095,.050),rough=.75,spec=.3,two=True,tex=T('calyx'));mat('boat','bark',(.14,.095,.058),rough=.82,spec=.3,two=True,tex=T('boat'));mat('flower','leaf',(.42,.36,.17),rough=.6,thin=.2)
    mat('petiole','leaf',(.14,.15,.045),rough=.38,spec=.5,coat=.15,coatRough=.4,dust=.35,tex=T('petiole'));mat('rib','leaf',(.18,.165,.05),rough=.42,spec=.5,dust=.4,tex=T('rib'));mat('rib_dead','bark',(.19,.15,.11),rough=.85,spec=.25,dust=.8,tex=T('rib_dead'))
def strip4(n,k):
    """faces of n rows of k corners (open)"""
    a=np.arange(n-1)[:,None]*k+np.arange(k-1)[None];return np.stack([a,a+1,a+k+1,a+k],-1).reshape(-1,4)
def stalk(g,c,R,k,kind,m,rng,ridge=.055,nr=9,up=(0,1,0),v0=None,tile_=.5,cap=True):
    """a ribbed green stalk along c with radii R; kind 0..3: which quarter of its picture"""
    c=np.asarray(c,np.float64);n=len(c);T,N,B=frames(c,up);a=np.arange(k+1)/k*TA;a2=np.where(np.arange(k+1)==k,0,a);s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]);sd=rng.uniform(0,99);w=1+ridge*np.cos(nr*a2+2.*np.sin(3*a2+sd))[None]+.05*noise3(p3(np.cos(a2)[None]*1.5,np.sin(a2)[None]*1.5,s[:,None]*28+sd),5);r=np.broadcast_to(np.asarray(R,np.float64),(n,))[:,None]*w
    if cap:c=np.concatenate([c,c[-1:]+T[-1]*r[-1].mean()*.25]);r=np.concatenate([r,r[-1:]*.05]);N,B=[np.concatenate([q,q[-1:]]) for q in(N,B)];s=np.append(s,s[-1]+.002)
    V=c[:,None]+(np.cos(a2)[None]*r)[...,None]*N[:,None]+(np.sin(a2)[None]*r)[...,None]*B[:,None];g.add(V.reshape(-1,3),strip4(len(c),k+1),uv=p3((kind+.005+.99*np.arange(k+1)/k)[None]/4,(s/tile_+(rng.random() if v0 is None else v0))[:,None]).reshape(-1,2),m=m,N=wrapnormals(V));return T
def boot(g,p,az,e0,e1,ln,rng,hold,w0=.12,w1=.045,lod=1.):
    """what stays on the stem of a leaf that is gone: a wide clasping foot and a stump, broken off with splinters"""
    n,k=(40,44) if lod<2 else (9,12);s=np.linspace(0,ln,n);x=s/ln;e=mix(e0,e1,ss(0,.8,x));o=np.array([np.cos(az),0,np.sin(az)]);d=o*np.cos(e)[:,None]+np.array([0,1,0])*np.sin(e)[:,None];P=np.asarray(p)+np.concatenate([[[0,0,0]],np.cumsum((d[1:]+d[:-1])/2*(ln/(n-1)),0)]);S=np.array([-np.sin(az),0,np.cos(az)])*np.ones((n,1));T,_,_=frames(P);N=nrm(np.cross(S,T));sd=rng.uniform(0,99)
    a=np.arange(k+1)/k*TA;a[-1]=0;ca,sa=np.cos(a),np.sin(a);b=np.exp(-(s/.17)**1.7);W=w1+(w0-w1)*b;h=.021*(1-.25*b);jag=.5*noise3(p3(ca*2.2,sa*2.2,sd),3)+.5*noise3(p3(ca*7,sa*7,sd),4)+.35*noise3(p3(ca*22,sa*22,sd),5);pr=np.zeros((n,k+1,2))
    for i in range(n):
        q=np.sign(sa)*np.abs(sa)**.85*W[i];y=np.where(ca>0,h[i]*(.5-.6*(1-np.abs(sa))*(1-b[i]))*np.minimum(1,ca*3),h[i]*1.25*ca);pr[i]=np.stack([y+b[i]*q**2/(2*hold),q*(1+.05*jag)],-1)
    # dried: ridges along it, shrunken and a little split
    pr*=(1+.07*noise3(p3(s[:,None]*16,ca[None]*2,sa[None]*2+sd),6)+.035*noise3(p3(s[:,None]*7,ca[None]*9,sa[None]*9+sd),7)+.028*noise3(p3(s[:,None]*9,ca[None]*24,sa[None]*24+sd),8))[...,None];V=P[:,None]+pr[...,:1]*N[:,None]+pr[...,1:]*S[:,None];V+=(ss(.70,1,x)[:,None]*jag[None]*rng.uniform(.03,.07))[...,None]*T[:,None]
    u0=rng.random();g.add(V.reshape(-1,3),strip4(n,k+1),uv=p3((np.arange(k+1)/k)[None]+u0,(s/.55+rng.random())[:,None]).reshape(-1,2),m=0,N=wrapnormals(V))
    E=V[-1];c=E.mean(0);ri=[E,c+(E-c)*.86-T[-1]*.004,c+(E-c)*.60-T[-1]*(.012+.006*jag[:,None]),c+(E-c)*.25-T[-1]*(.015+.008*jag[:,None]),np.repeat(c[None]-T[-1]*.016,k+1,0)];Q=np.array(ri);g.add(Q.reshape(-1,3),strip4(5,k+1),uv=p3((np.arange(k+1)/k)[None]*.6,np.array([0,.02,.05,.08,.10])[:,None]).reshape(-1,2),m=0)
    if lod<2:
        M=int(rng.integers(26,70));j=rng.integers(0,k,M);q=mix(E[j],c,(rng.random(M)*.85)[:,None])-T[-1]*.006;hairs(g,q,nrm(T[-1]+rng.normal(0,.30,(M,3))),rng.uniform(.012,.085,M),rng,1,t=(.00012,.0005))
def cloth(g,at,y0,y1,a0,a1,r,rng,flare=.02,lod=1.):
    """a torn sheet of the sheath's cloth round the stem from a0 to a1, y0 to y1. at(y,a,r): a place on the stem. A woven sheet with a ragged edge; over it real threads .3 to 1 mm thick in two
       layers that cross, running out beyond the edge as frays. The sheet ends below them and without teeth, so that the edge is loose threads and not cut paper. (uv kept near 0: the file keeps half floats, which know nothing smaller than 1/16 beyond 64)"""
    nx,ny=(max(8,int((a1-a0)*30)),16) if lod<2 else (max(5,int((a1-a0)*7)),4);sd=rng.uniform(0,99);f=lambda x,k,q:noise3(p3(np.asarray(x)*k,sd,q*1.),2);edge=lambda A:ss(0,.16,(A-a0)/(a1-a0))*ss(0,.16,(a1-A)/(a1-a0));top=lambda A:y0+(y1-y0)*(.30+.70*edge(A))*(1+.26*f(A,5,1)+.22*f(A,17,2)+.12*f(A,40,3));low=top if lod>=2 else lambda A:y0+(y1-y0)*(.30+.70*edge(A))*(.70+.30*f(A,5,1)+.10*f(A,17,2)+.03*f(A,60,3));bul=lambda A,Y:r+flare*ss(0,1,(Y-y0)/(y1-y0))**2+.007*noise3(p3(A*4,Y*14,sd),7)+.0035*noise3(p3(A*11,Y*34,sd),8)
    A=np.linspace(a0,a1,nx);t=np.linspace(0,1,ny)[:,None];Y=y0+(low(A)[None]-.010-y0)*t;AA=np.broadcast_to(A,Y.shape);V=at(Y,AA,bul(AA,Y));g.add(V.reshape(-1,3),strip4(ny,nx)[:,::-1],wrap=True,uv=p3(AA*r/.16+sd%1,Y/.16).reshape(-1,2),m=7)
    if lod>=2:return
    W=(a1-a0)*r;q=8;x=np.linspace(0,1,q)[None];k=4;ph=np.arange(k)/k*TA
    for ly,sl,pitch,th in((0,.20,.0030,(.00022,.00050)),(1,-.24,.0034,(.00020,.00045)),(1,.03,.011,(.00030,.00060))):
        n=int(W/pitch);s=(np.arange(n)+rng.uniform(.1,.9,n))/n*(a1-a0)+a0;le=(y1-y0)*rng.uniform(.45,1.25,n);yb=y0+rng.uniform(-.03,.30,n)*(y1-y0);A2=s[:,None]+(sl+rng.normal(0,.045,(n,1)))*x*le[:,None]/r+.018*np.sin(x*6+s[:,None]*50);Y2=yb[:,None]+le[:,None]*x;tp=top(A2);ok=(Y2[:,0]<tp[:,0]);lim=tp+rng.uniform(-.004,.030,(n,1))*(rng.random((n,1))<.6);A2,Y2,tp,lim=A2[ok],Y2[ok],tp[ok],lim[ok]
        # a thread ends where the sheet is torn, or a little beyond, and there it lifts and curls
        e=np.minimum(1,((lim-Y2[:,:1]).min(1)/np.maximum(Y2[:,-1]-Y2[:,0],1e-4))).clip(.08,1)[:,None];M=len(A2);A2=A2[:,:1]+(A2-A2[:,:1])*e;Y2=Y2[:,:1]+(Y2[:,-1:]-Y2[:,:1])*x*e;over=.55*ss(-.004,.06,Y2-low(A2));R=rng.uniform(*th,(M,1))*np.interp(x[0],[0,.1,.8,1],[.8,1,1,.5])[None];wv=.00035*np.sin(Y2/.0042+s[ok][:,None]*300)
        c=at(Y2,A2,bul(A2,Y2)+.0005+.0007*ly+wv+over*(.014*rng.normal(0,1,(M,1))+.006));c=c+over[...,None]*rng.normal(0,.008,(M,1,3));T=nrm(np.gradient(c,axis=1));o=nrm(at(Y2,A2,bul(A2,Y2)+.01)-at(Y2,A2,bul(A2,Y2)));b=nrm(np.cross(T,o));o=np.cross(b,T);nn=np.cos(ph)[None,None,:,None]*b[:,:,None]+np.sin(ph)[None,None,:,None]*o[:,:,None];V=c[:,:,None]+nn*R[...,None,None];I=(np.arange(M)[:,None,None]*q*k+np.arange(q-1)[None,:,None]*k);j=np.arange(k)[None,None];F=np.stack([I+j,I+(j+1)%k,I+k+(j+1)%k,I+k+j],-1).reshape(-1,4);g.add(V.reshape(-1,3),F,m=1,N=nn.reshape(-1,3))
def nut(g,p,ax,size,kind,rng,spin=0,cap=True,lod=1.):
    """a nut whose stalk end sits at p and whose middle line runs along ax. kind 0..7: which of the eight pictures"""
    n,k=(58,64) if lod<=1 else (46,52) if lod<2 else (14,16);f=np.linspace(0,PI,n);ax=nrm(ax);q=nrm(np.cross(ax,(.31,.2,.9)));b=np.cross(ax,q);a=np.arange(k+1)/k*TA;a[-1]=0;ln=.255*size*rng.uniform(.93,1.07);wd=.098*size*rng.uniform(.95,1.05);sd=rng.uniform(0,99);tr=rng.uniform(.030,.062);prof=np.sin(f)**.86*(1+.12*np.cos(f+.35));z=(1-np.cos(f))/2;zz=z+.018*ss(.965,1,z)*rng.uniform(.4,1.3)-.012*(1-ss(0,.03,z));C,S=np.cos(a)[None],np.sin(a)[None];q3=p3(C*np.sin(f)[:,None],S*np.sin(f)[:,None],z[:,None]*2.2)
    # three soft edges that run from the cap to the tip, dents, a flat side
    R=wd*prof[:,None]*(1+tr*(np.cos(3*a[None]+spin)+.30*np.cos(6*a[None]+2*spin))*np.sin(f)[:,None]**.6*(.8+.6*z[:,None])+.026*noise3(q3*1.4+sd,3)+.007*noise3(q3*4.5+sd,4)+.0018*noise3(q3*15+sd,5));bend=.010*size*np.sin(f)[:,None,None]*q*rng.normal()
    V=np.asarray(p)+(zz*ln)[:,None,None]*ax+bend+(R*C)[...,None]*q+(R*S)[...,None]*b;y,x=divmod(int(kind),2);u=np.arange(k+1)/k+(0);g.add(V.reshape(-1,3),strip4(n,k+1),uv=p3((x+.001+.998*u)[None]/2,((y+.002+.996*f/PI)/4)[:,None]).reshape(-1,2),m=2,N=wrapnormals(V))
    if not cap:return
    # the cap: six overlapping leathery scales, tight on the nut, their dry edges curled and torn
    nu,nv=(13,10) if lod<2 else (5,4);U=np.linspace(-1,1,nu)[None];vv=np.linspace(0,1,nv)[:,None];Rf=lambda r:np.interp(r,wd*prof[:n//3],(zz*ln)[:n//3])
    for h in range(6):
        inn=h%2;c0=h*TA/6+rng.normal(0,.09);r0=(.040 if inn else .050)*size*rng.uniform(.9,1.12);s2=rng.uniform(0,99);sh=np.sqrt(np.clip(1-np.abs(U)**2.6,0,1));tear=1+.10*noise3(p3(U*3,s2,0),4)+.07*noise3(p3(U*11,s2,1),5);rr=r0*(.10+.90*vv*(.35+.65*sh)*tear);an=c0+U*(1.02-.22*vv)+.0*vv;cu=ss(.62,1.,np.maximum(vv,np.abs(U)*.96))
        lay=.0009+.0021*(1-inn)*0+.0017*inn+.0012*((h//2)%3)*0;lift=lay+cu**2*(.0035+.0045*rng.random())*np.clip(.6+.9*noise3(p3(U*2.3,vv*2,s2),6),-.25,1.6)*size+.0006*noise3(p3(U*7,vv*6,s2),7);Vt=np.asarray(p)+(Rf(rr)-.0+0*rr)[...,None]*ax*1.0-(lift)[...,None]*ax+(rr*np.cos(an))[...,None]*q+(rr*np.sin(an))[...,None]*b+(lift*.5)[...,None]*((np.cos(an))[...,None]*q+(np.sin(an))[...,None]*b);Vb=Vt+ax*.0013*np.clip(1.25-vv,.35,1)[...,None];uu=p3((h%4+.5+U*.48)/4,vv);F=strip4(nv,nu)
        fn=np.cross(Vt[1,nu//2]-Vt[0,nu//2],Vt[1,nu//2+1]-Vt[1,nu//2])@ax
        if fn>0:F=F[:,::-1]
        g.add(Vt.reshape(-1,3),F[:,::-1] if False else F,uv=uu.reshape(-1,2),m=3);g.add(Vb.reshape(-1,3),F[:,::-1],uv=uu.reshape(-1,2),m=3);L=nu*nv;e=np.concatenate([np.arange(nv)*nu,(nv-1)*nu+np.arange(1,nu),np.arange(nv-2,-1,-1)*nu+nu-1]);me=len(e);E=np.stack([np.arange(me-1),np.arange(1,me),np.arange(1,me)+me,np.arange(me-1)+me],1);g.add(np.concatenate([Vt.reshape(-1,3)[e],Vb.reshape(-1,3)[e]]),np.concatenate([E,E[:,::-1]][:1]),uv=np.tile(uu.reshape(-1,2)[e],(2,1)),m=3)
def boat(g,p,d,ln,rng,open_=.6,down=.5,lod=1.):
    """the woody sheath of a flower stalk: a long pointed boat, ribbed and felted outside, split open on one side; its edges wave and tear as they dry"""
    n,k=(56,40) if lod<2 else (12,8);x=np.linspace(0,1,n);d=nrm(d);c=np.asarray(p)+d*ln*x[:,None]+np.array([0,-1,0])*down*ln*x[:,None]**2;w=.055*np.interp(x,[0,.06,.18,.38,.6,.85,.95,1],[.36,.38,.62,.98,1,.52,.20,.02]);T,N,B=frames(c,(0,1,0));sd=rng.uniform(0,99);op=np.interp(x,[0,.10,.28,.85,.97,1],[.02,.05,.75,1,.6,.3])*open_;lim=PI*(1-.42*op)[:,None]*(1+.05*noise3(p3(x*7,sd,0),3)+.03*noise3(p3(x*30,sd,0),4))[:,None];t=np.linspace(-1,1,k)[None];a=t*lim
    rb=.022*np.cos(26*PI*t+1.5*np.sin(t*4+sd));r=w[:,None]*(1+rb+.05*noise3(p3(x[:,None]*5,t*2,sd),5))*(1+.10*np.abs(t)**6*np.sin(x*23+sd)[:,None]);out=p3(-np.cos(a)*r*.62,np.sin(a)*r*(1+.10*np.sin(x*9+sd))[:,None]);th=.0042*np.interp(x,[0,1],[1.6,.55])[:,None]*np.clip(1.08-np.abs(t)**5,.18,1)*np.minimum(1,w[:,None]/.012);nn=np.gradient(out,axis=1);nn=nrm(np.stack([-nn[...,1],nn[...,0]],-1));cen=out.mean(1,keepdims=True)*0
    if np.sum(nn*(out-cen))>0:nn=-nn
    inn=out+nn*th[...,None];P=lambda q:c[:,None]+q[...,:1]*N[:,None]+q[...,1:]*B[:,None];F=strip4(n,k);Vo,Vi=P(out),P(inn);f=np.cross(Vo[n//2,k//2+1]-Vo[n//2,k//2],Vo[n//2+1,k//2]-Vo[n//2,k//2])@(Vo[n//2,k//2]-c[n//2])
    if f<0:F=F[:,::-1]
    v=(x*ln/.8)[:,None];g.add(Vo.reshape(-1,3),F,uv=p3((.5+t*.49)*.5,v).reshape(-1,2),m=5);g.add(Vi.reshape(-1,3),F[:,::-1],uv=p3(.5+(.5+t*.49)*.5,v).reshape(-1,2),m=5)
    for j in(0,k-1):
        q=np.concatenate([Vo[:,j],Vi[:,j]]);i=np.arange(n-1);E=np.stack([i,i+1,i+1+n,i+n],1);g.add(q,E if (j==0)==(f<0) else E[:,::-1],uv=p3(.48+0*np.tile(x,2),np.tile(x*ln/.8,2)).reshape(-1,2),m=5)
def bunch(gn,at,p,az,rng,n,kinds,size,obst,sagk=1.,lod=1.):
    """a bunch: its stalk from p in the leaf's armpit out and down with the weight, n nuts round its end. kinds: which pictures the nuts may take. obst: places (x,y,z,r) already taken, to which the new ones are added"""
    o=np.array([np.cos(az),0,np.sin(az)]);p=np.asarray(p);ends=p+o*(.25+.05*rng.random()+.05*size)+np.array([0,-.10-.16*sagk*rng.uniform(.7,1.2),0]);nst=44 if lod<2 else 10;st=curve([p-o*.03,p+o*.09+np.array([0,.055,0]),p+o*.19+np.array([0,.035,0]),mix(p+o*.24,ends,.55),ends,ends+np.array([0,-.10,0])+o*.02],nst);x=np.linspace(0,1,nst);J=lambda q:int(q/29*(nst-1));kst=30 if lod<2 else 8
    stalk(gn,st,np.interp(x,[0,.05,.12,.5,.8,1],[.038,.030,.0215,.0185,.0150,.007])*(1+.05*np.sin(x*40)),kst,int(rng.choice([1,2])),4,rng,.075,11);r=.103*size;at0=st[[J(q) for q in rng.integers(15,30,n)]]+rng.normal(0,.006,(n,3));C=at0+nrm(rng.normal(0,1,(n,3))*np.array([1,.7,1])+o*.25)*r*1.2;O=np.array(obst) if len(obst) else np.zeros((0,4))
    for it in range(320):
        d=C[:,None]-C[None];l=np.linalg.norm(d,axis=-1)+np.eye(n)*9;m=np.clip(2*r*.965-l,0,None);C+=(d/l[...,None]*m[...,None]).sum(1)*.30
        if len(O):d=C[:,None]-O[None,:,:3];l=np.linalg.norm(d,axis=-1)+1e-6;m=np.clip(r+O[None,:,3]-l,0,None);C+=(d/l[...,None]*m[...,None]).sum(1)*.5
        d=C-at0;l=np.linalg.norm(d,axis=1,keepdims=True)+1e-6;C-=d/l*np.clip(l-r*1.35,0,None)*.25;C[:,1]-=.0009*(1-it/320);C=at.out(C,r*.98)
    for i in range(n):
        d=nrm(C[i]-at0[i]);dn=nrm(d+np.array([0,-.35,0]));ln=.255*size;q=C[i]-dn*ln*.46;nut(gn,q,dn,size*rng.uniform(.93,1.05),int(rng.choice(kinds)),rng,rng.uniform(0,6),lod=lod);obst.append((*C[i],r))
        # its own stalk: thick where it leaves the bunch, a knuckle under the cap
        c=curve([at0[i]-d*.004,mix(at0[i],q,.5)+np.array([0,.012,0]),q+dn*.003],15 if lod<2 else 4);y=np.linspace(0,1,len(c));stalk(gn,c,np.interp(y,[0,.12,.45,.72,.86,1],[.0155,.0100,.0082,.0098,.0150,.0170])*size,20 if lod<2 else 6,int(rng.choice([1,2,2])),4,rng,.06,7)
    for i in range(int(rng.integers(5,14))):   # twigs that lost their nuts
        a=st[J(rng.integers(14,29))];d=nrm(rng.normal(0,1,3)*np.array([1,.8,1])+o*.4);l=rng.uniform(.10,.24);c=curve([a,a+d*l*.5,a+d*l+np.array([0,-l*.35,0])],18 if lod<2 else 5);y=np.linspace(0,1,len(c));stalk(gn,c,np.interp(y,[0,.10,.3,1],[.0085,.0050,.0036,.0020])*(1+.20*np.abs(np.sin(y*21))**6),12 if lod<2 else 5,2,4,rng,.05,5)
        if rng.random()<.5:b=c[-1];w=nrm(c[-1]-c[-2]);stalk(gn,b+w*np.array([0,.002,.005,.009,.013,.016])[:,None],[.003,.0085,.0112,.0108,.007,.002],14 if lod<2 else 5,3,4,rng,.10,6)
def flowers(g,p,az,e,rng,ln=.85,size=1.,lod=1.):
    """a fresh flower stalk: the stem and some thirty twigs set with small buds"""
    nx=34 if lod<2 else 9;x0=np.linspace(0,1,nx)[:,None];o=np.array([np.cos(az),0,np.sin(az)]);d=o*np.cos(e)+np.array([0,1,0])*np.sin(e);c=np.asarray(p)+d*ln*x0+np.array([0,-1,0])*.22*ln*x0**2+o*.08*x0**2;stalk(g,c,np.interp(x0[:,0],[0,.03,.4,1],[.024,.017,.012,.004]),22 if lod<2 else 6,1,4,rng,.07,9);T,N,B=frames(c)
    n=34;a=np.arange(n)*2.4+rng.normal(0,.2,n);s=np.linspace(.36,.99,n);r0=[];d0=[]
    for i in range(n):j=int(s[i]*(nx-1));r0.append(c[j]);d0.append(nrm(T[j]*.75+(np.cos(a[i])*N[j]+np.sin(a[i])*B[j])*.75))
    L=np.linspace(.36,.12,n)*rng.uniform(.8,1.15,n)*size;m=18 if lod<2 else 6;x=(np.arange(m)+.5)/m;r,t=rods(r0,d0,L,np.ones((n,m))*np.interp(x,[0,1],[1,.35]),np.ones((n,m))*3.2,m,it=40)
    for i in range(n):
        tube(g,r[i],np.interp(np.linspace(0,1,m+1),[0,.05,.12,1],[.0062,.0044,.0030,.0015])*(1+.10*np.sin(np.arange(m+1)*2.2)),9 if lod<2 else 4,m=6)
        if lod<2:   # buds: small three-sided grains sitting close on the twig
            k=int(36*L[i]/.36);z=rng.uniform(.10,1,k)*m;j=np.minimum(z.astype(int),m-1);b=r[i][j]+(r[i][j+1]-r[i][j])*(z-j)[:,None];u=nrm(rng.normal(0,1,(k,3))+t[i][j]*.5);w=rng.uniform(.0018,.0033,k);seeds(g,b,u,w,6)
        if rng.random()<.4:b=mix(r[i,1],r[i,2],.5);u=nrm(rng.normal(0,1,3));stalk(g,b+u*np.array([.001,.004,.009,.014,.019,.022])[:,None],[.004,.0095,.0120,.0110,.007,.0015],16 if lod<2 else 5,int(rng.choice([0,1])),4,rng,.06,3)
def seeds(g,p,d,w,m):
    """many small grains in one go: 5 rings of 6"""
    M=len(p);k=6;z=np.array([0,.6,1.5,2.4,3.0]);r=np.array([.55,1.,1.05,.7,.06]);e=nrm(np.cross(d,(.3,.2,.9)));f=np.cross(d,e);a=np.arange(k)/k*TA;nn=np.cos(a)[None,None,:,None]*e[:,None,None]+np.sin(a)[None,None,:,None]*f[:,None,None];V=p[:,None,None]+d[:,None,None]*(z[None]*w[:,None])[...,None,None]+nn*(r[None]*w[:,None])[...,None,None];I=np.arange(M)[:,None,None]*5*k+np.arange(4)[None,:,None]*k;j=np.arange(k)[None,None];F=np.stack([I+j,I+(j+1)%k,I+k+(j+1)%k,I+k+j],-1).reshape(-1,4);g.add(V.reshape(-1,3),F,m=m)
