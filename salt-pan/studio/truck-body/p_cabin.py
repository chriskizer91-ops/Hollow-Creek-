"""INSIDE: floor, seats with quilted middles and piping, dash with instruments, door cards, pillars, roof lining, belts, pedals, levers, things behind the seats."""
from lines import *
from lamps import *
from surf import smax,smin
K=Kit('cabin')
A=lambda n,m,g,both=False,part='cabin':K.add(part,n,m,g,both)
gs=lambda x,c,w:np.exp(-((x-c)/w)**2)
def quilt(m,f):return m.bend(f)
def rotz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
# ---------- seats ----------
CL_='seat cloth';CD='seat edge';VI='cabin plastic'
def cushion_f(L,W,H,bol,pl,zs=(0.,)):
    """how a seat cushion is shaped: fuller in the middle, firm sides, pleats across, deep seams. x length, y up, z across"""
    def f(V):
        x,y,z=V.T;w=ss(-H*.15,H*.40,y);zz=z.copy();top=0*x
        zl=np.min([np.abs(z-c) for c in zs],0);mid=ss(bol-.001,bol-.034,zl)
        top+=.010*(1-(x/(L/2))**2)+mid*(-.0080+.0050*np.cos((x-.02)*2*np.pi/pl)-.0075*gs(((x-.02)/pl+.5)%1,.5,.060))
        top+=-.0130*gs(zl,bol,.0052)+.018*ss(bol+.004,bol+.045,zl)*ss(W,W*.9,np.abs(z)*2)
        d=.0009*noise(V*[1,1,1.],.035,5,2);return np.stack([x,y+w*(top+d),z],1)
    return f
def piping(f,pts,name,both=False):
    """a cord sewn into a seam"""
def seat(zc,name,dx=0.):          # dx: how far the seat is slid forward on its rails
    G=[];H=[];C=[]
    # cushion: x -.37..130
    f=cushion_f(.50,.48,.13,.158,.082);m=gbox(.50,.130,.480,.034,.0088).bend(f);T=lambda g:g.tf(rotz(.055),(-.1200+dx,1.0300,zc));s=np.abs(m.V[:,2])>.158;e=m.F;k=(np.abs(m.V[e][:,:,2]).mean(1)<.158)&(m.N[e][:,:,1].mean(1)>.2);G.append(T(Mesh(m.V,e[k],m.N,m.UV)));H.append(T(Mesh(m.V,e[~k],m.N,m.UV)))
    ln=lambda z:np.stack([np.linspace(-.225,.228,60),np.full(60,.0640),np.full(60,z)],1)
    for z in(-.158,.158):C.append(T(tube(f(ln(z))+[0,.0045,0],.0030,10)))
    # back: lies the same way, then is stood up
    fb=cushion_f(.61,.48,.125,.150,.082);b=gbox(.610,.120,.480,.036,.0088).bend(lambda V:(lambda W:np.stack([W[:,0],W[:,1]+.018*np.sin((W[:,0]+.30)*4.6)-.10*np.maximum(np.abs(W[:,2])-.05,0)**2*ss(.05,.30,W[:,0])*0,W[:,2]*(1-.17*ss(.02,.33,W[:,0]))],1))(fb(V)));Rb=rotz(np.pi/2+.290);Rb=Rb@np.diag([1.,1,1]);TB=lambda g:g.tf(np.stack([un(A3(-.300,.954,0)),un(A3(.954,.300,0)),A3(0,0,-1.)],1),(-.4640+dx,1.4150,zc));e=b.F;k=(np.abs(b.V[e][:,:,2]/(1-.17*ss(.02,.33,b.V[e][:,:,0]))).mean(1)<.150)&(b.N[e][:,:,1].mean(1)>.2);G.append(TB(Mesh(b.V,e[k],b.N,b.UV)));H.append(TB(Mesh(b.V,e[~k],b.N,b.UV)))
    fb2=lambda V:(lambda W:np.stack([W[:,0],W[:,1]+.018*np.sin((W[:,0]+.30)*4.6),W[:,2]*(1-.17*ss(.02,.33,W[:,0]))],1))(fb(V))
    for z in(-.150,.150):C.append(TB(tube(fb2(np.stack([np.linspace(-.27,.285,60),np.full(60,.0590),np.full(60,z)],1))+[0,.0045,0],.0030,10)))
    h=gbox(.170,.095,.260,.036,.0095).bend(lambda V:np.stack([V[:,0],V[:,1]+.010*(1-(V[:,2]/.13)**2)*ss(-.02,.04,V[:,1])-.0055*gs(np.abs(V[:,2]),.088,.0045)*ss(0,.03,V[:,1])+.0006*noise(V,.03,3,2),V[:,2]*(1-.10*ss(0,.08,V[:,0]))],1));Rh=np.stack([un(A3(-.200,.980,0)),un(A3(.980,.200,0)),A3(0,0,-1.)],1);G.append(h.tf(Rh,(-.6150+dx,1.8060,zc)));ps=[tube(np.array([[-.6060+dx,1.7600,zc+s*.055],[-.5760+dx,1.6600,zc+s*.055]]),.0062,16) for s in(1,-1)]
    A(name+'_middle',CL_,G);A(name+'_sides',CD,H);A(name+'_piping','strap',C);A(name+'_posts','chrome',ps)
    A(name+'_foot',VI,[box(.46,.024,.036,.005,3).mv(-.10,.918,zc+s*.18) for s in(1,-1)]+[box(.40,.044,.040,.006,3).mv(-.12+dx,.948,zc+s*.18) for s in(1,-1)]+[gbox(.42,.070,.022,.010,.02).mv(-.14+dx,.9850,zc+s*.250) for s in(1,-1)]+[turned([(.030,0),(.030,.018,.004),(0,.020)],40).tf(basis((0,0,s)),(-.340+dx,1.0550,zc+s*.250)) for s in(1,-1)]+[turned([(.052,0),(.050,.016,.005),(0,.018)],48).tf(basis((0,0,math.copysign(1,zc))),(-.345+dx,1.0550,zc+math.copysign(.262,zc)))])
    A(name+'_slide','steel',[tube(path([(.150+dx,.9500,zc-.15),(.200+dx,.9500,zc-.15,.02),(.200+dx,.9500,zc+.15,.02),(.150+dx,.9500,zc+.15)],step=.01),.0050,12)])
seat(-.380,'seatL',.130);seat(.380,'seatR')
# bench
for n,(L,W,H,R,p,zs) in dict(base=(.50,1.36,.12,rotz(.05),(-.980,1.1430,0),(-.44,0,.44)),back=(.61,1.36,.12,np.stack([un(A3(-.270,.963,0)),un(A3(.963,.270,0)),A3(0,0,-1.)],1),(-1.3500,1.3900,0),(-.44,0,.44))).items():
    f=cushion_f(L,W,H,.200,.095,zs);up_=(lambda V:np.stack([V[:,0]*(1-(V[:,0]<0)*.31*ss(.405,.465,np.abs(V[:,2]))),V[:,1],V[:,2]],1)) if n=='back' else (lambda V:V);A('bench_'+n,CL_,gbox(L,H,W,.034,.0125).bend(f).bend(up_).tf(R,p))       # over the wheel boxes the back ends higher up
for z in(-.47,0,.47):A(f'bench_rest{z:.2f}',CL_,gbox(.170,.100,.240,.038,.0120).bend(lambda V:np.stack([V[:,0],V[:,1]+.010*(1-(V[:,2]/.12)**2)*ss(-.02,.04,V[:,1]),V[:,2]],1)).tf(np.stack([un(A3(-.24,.97,0)),un(A3(.97,.24,0)),A3(0,0,-1.)],1),(-1.462,1.785,z)));A(f'bench_posts{z:.2f}','chrome',[tube(np.array([[-1.450,1.74,z+s*.05],[-1.425,1.65,z+s*.05]]),.006,14) for s in(1,-1)])
A('bench_foot',VI,[box(.44,.17,.860,.02,3).mv(-.98,1.005,0)])
# ---------- floor ----------
fl=.9050
_TU=np.array([(-1.10,.842),(-.95,.807),(-.8,.819),(-.7,.840),(-.6,.863),(-.5,.879),(-.4,.887),(-.3,.923),(-.2,.962),(-.1,.974),(0,.993),(.1,1.018),(.2,1.032),(.3,1.035),(.4,1.045),(.5,1.058),(.6,1.070),(.7,1.079),(.8,1.082),(.9,1.090),(1.06,1.105)])
def pan(x,z):
    """the top of the chassis maker's floor pan with its gearbox tunnel (the same numbers): the carpet has to lie on it"""
    sm_=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));x,z=np.asarray(x,float),np.abs(z);b=.842-.100*sm_((x+1.110)/.185)+.243*np.clip((x-.700)/.330,0,1)**1.15;tu=np.interp(x,_TU[:,0],_TU[:,1]);wt=np.interp(x,[-1.0,-.25,.0,.55,.7],[.070,.075,.150,.150,.200]);wb=np.interp(x,[-1.0,-.4,0,.55,.7],[.170,.190,.270,.265,.310]);y=np.maximum(b,b+(tu-b)*sm_((wb-z)/(wb-wt)));return np.where(x<-1.10,b,y)
def ground(x,z):
    """where the carpet lies: flat, up over the tunnel, up the toe board; 1 to 2 cm of felt under it"""
    w=0
    for d,k in((-.03,.25),(0,.5),(.03,.25)):w=w+k*np.maximum(pan(x+d,z),np.maximum(pan(x,np.abs(z)-.012),pan(x,np.abs(z)+.012)))
    q=np.maximum(w,pan(x,z))+.0045;t=.022;return np.log(np.exp(fl/t*1.)+np.exp(q/t))*t-.0*t if False else np.where(np.abs(q-fl)<t,np.maximum(q,fl)+(t-np.abs(q-fl))**2/(4*t),np.maximum(q,fl))
WB=(-1.360,.457,.535,.730,4.5,.4450)       # the inside wheel boxes: centre, half length, height, how square, where their inner wall stands
def wbox(p):
    """the room of a wheel box (negative inside)"""
    x,y,z=np.asarray(p).T;c,yc,a,b,n,zi=WB;s=((np.abs(x-c)/a)**n+(np.maximum(y-yc,0)/b)**n)**(1/n);return smax((s-1)*.60,zi-z,.045)
xs=np.linspace(-2.300,.9620,220);zs_=np.linspace(-.835,.835,150);X_g,Z_g=np.meshgrid(xs,zs_,indexing='ij');Yg=ground(X_g,Z_g)+.0012*noise(np.stack([X_g.ravel(),Z_g.ravel(),Z_g.ravel()*0],1),.05,8,2).reshape(X_g.shape);cp=grid(np.stack([X_g,Yg,Z_g],-1));cp=cp if cp.N[:,1].mean()>0 else cp.flip()
A('floor','carpet',cutaway(cp,wbox(cp.V*[1,1,0]+np.c_[np.zeros((len(cp.V),2)),np.abs(cp.V[:,2])])+.004))
wb_=nets(wbox,(-1.925,.893,.432),(-.795,1.205,.842),.0085);wb_=bumps(wb_,lambda V,N:.0010*noise(V,.05,9,2));A('wheelbox','carpet',wb_,True)
for z in(-.475,.475):
    A(f'mat{z}','rubber',[plate(rrect(.50,.36,.04,step=.1),.006,.0020,2).tf(basis((0,1,0),(1,0,0)),(.41,fl+.0085,z))]+[pull(np.array([[.20,fl+.0087,z+q],[.62,fl+.0087,z+q]]),np.array([(-.0035,0),(.0035,0),(.0015,.0040),(-.0015,.0040)]),up=(0,1,0)) for q in np.linspace(-.145,.145,13)])
# ---------- door cards ----------
def card(x0,x1,name,arm,front):
    o=rounded([(x0,.905,.03),(x1,.905,.03),(x1,1.4040,.012),(x0,1.4040,.012)],step=.02);m=(x0+x1)/2;w=(x1-x0)/2
    if front:o=rounded([(x0,.905,.03),(x1,.905,.03),(x1,1.3300,.03),(x1-.055,1.4040,.03),(x0,1.4040,.012)],step=.02)      # its front upper corner makes room for the pillar
    if not front:o=rounded([(-1.0900,1.4040,.012),(-1.0650,1.2150,.05),(-.880,1.000,.08),(-.835,.905,.03),(x1,.905,.03),(x1,1.4040,.012)],step=.02)
    def z(x,y):
        t=.8420-.010*ss(1.33,1.40,y)*0+.014*ss(1.25,1.0,y)*0;edge=.012*ss(.035,.0,np.minimum(np.minimum(x-x0,x1-x),np.minimum(y-.905,1.404-y)));ins_=ss(m-w*.86,m-w*.80,x)*ss(m+w*.86,m+w*.80,x)*ss(1.115,1.130,y)*ss(1.285,1.270,y);rim=gs(y,1.1225,.004)*ss(m-w*.86,m-w*.80,x)*ss(m+w*.86,m+w*.80,x)+gs(y,1.2775,.004)*ss(m-w*.86,m-w*.80,x)*ss(m+w*.86,m+w*.80,x)
        ar=ss(arm[0]-.015,arm[0]+.05,x)*ss(arm[1]+.015,arm[1]-.05,x)*ss(1.0550,1.0950,y)*ss(1.1220,1.1130,y);pk=ss(m-w*.82,m-w*.76,x)*ss(m+w*.60,m+w*.54,x)*ss(.930,.955,y)*ss(1.030,1.024,y);cap=ss(1.340,1.352,y)
        return -(t+edge-.0080*ins_+.0040*rim-.0560*ar-.0260*pk-.0080*cap)
    s_=lipped(o,lambda x,y:z(x,y),.0090,.0022,.010);A('card_'+name,VI,s_.tf(np.array([[1,0,0],[0,1,0],[0,0,-1.]])@np.eye(3)) ,True)
    c=rounded([(m-w*.79,1.1310,.01),(m+w*.79,1.1310,.01),(m+w*.79,1.2690,.01),(m-w*.79,1.2690,.01)],step=.02);A('cardcloth_'+name,CL_,sheet(c,lambda x,y:z(x,y)+.0016-.0010*np.cos((x)*2*np.pi/.040)**8*0,.0090).tf(np.diag([1.,1,-1])),True)
    hx=x1-.115 if front else x1-.16;A('pull_'+name,'chrome',[tube(path([(hx-.045,1.3080,.8330),(hx-.045,1.3080,.8180,.008),(hx+.045,1.3080,.8180,.008),(hx+.045,1.3080,.8330)],step=.004,deg=12),.0052,14)],True);A('pullcup_'+name,'black trim',plate(rrect(.125,.046,.018,(hx,1.3080)),.004,.0014,3).tf(np.diag([1.,1,-1]),(0,0,.8300)),True)
    cx=arm[0]+.02 if front else arm[1]-.06;A('crank_'+name,'black satin',[turned([(.0170,0),(.0170,.010,.003),(0,.013)],28).tf(basis((0,0,-1)),(cx,1.0200,.8420)),ribbon(np.array([[cx,1.020,.8310],[cx+.030,1.036,.8270],[cx+.078,1.060,.8230]]),.013,.0070,(-.45,.9,0),.003),turned([(.0085,0),(.0100,.010,.002),(.0085,.026,.003),(0,.0275)],24).tf(basis((0,0,-1)),(cx+.076,1.059,.8230))],True)
    if front:A('speaker',VI,[plate([circle(.082,72,(x1-.20,.985)),*[circle(.0032,8,(x1-.20+.0115*i+(j%2)*.00575,.985+.0100*j)) for i in range(-6,7) for j in range(-7,8) if math.hypot(.0115*i+(j%2)*.00575,.0100*j)<.070]],.006,.0006,1).tf(np.diag([1.,1,-1]),(0,0,.8340))],True)
    A('lockpin_'+name,'black satin',turned([(.0042,0),(.0042,.020,.001),(.0052,.024,.001),(.0040,.034,.0015),(0,.035)],18).tf(basis((0,1,0)),((x0 if front else -1.02)+.05,1.4030,.8430)),True)
card(-.1350,.9100,'front',(.26,.54),True);card(-1.0900,-.1750,'rear',(-.73,-.45),False)
# ---------- pillars, side linings, roof lining, tailgate lining ----------
Ci=lambda d:Chart(off(green,d),'z',t=(.1,1.2));TR='cabin light plastic'
import p_glass_lines as W_
so=ccw(rounded([(.8650,1.4000,.01),(xF(1.945),1.9450,.06),(-2.0000,1.9450,.05),(-2.1000,1.4000,.02)],step=.02));IN=lambda r_=.0022,h=.010:[(d,-h_,-t) for d,h_,t in roll(r_,h,4)]        # a lining's edge rolls away from the room
A('side_lining',TR,skin(Ci(.0300),[so]+[ccw(ins(q,-.0030)) for q in(W_.fdw,W_.rdw,W_.qw)],[IN()]+[IN(.0025,.007)]*3,cell=.045,tol=3).flip(),True)
for q,n in((W_.fdw,'f'),(W_.rdw,'r'),(W_.qw,'q')):
    q=ins(ccw(q),-.0018);p0=Ci(.0272).lift(q);p1=Ci(.0105).lift(q);V=np.stack([p0,p1],1);g=grid(V,closeu=True);c=p0.mean(0);g=g if ((c-g.V)*g.N).sum(1).mean()>0 else g.flip();A('reveal_'+n,'black trim',g,True)
Rl=Chart(off(green,.030),'o',(1.0,0.),1.0,(.3,1.5));TgI=lambda x,z:T_(x,z,off(green,.030));SgI=lambda x,s=1:S_(x,1.9530,off(green,.030))*[1,1,s];lq=loop(Rl,[(SgI(-2.045),.02),[TgI(-2.080,z) for z in np.linspace(.60,-.60,9)],(SgI(-2.045,-1),.02),[SgI(x,-1) for x in np.linspace(-2.0,.02,24)],(SgI(.060,-1),.02),[TgI(.120-.028*(z/.7)**2,z) for z in np.linspace(-.56,.56,9)],(SgI(.060),.02),[SgI(x) for x in np.linspace(.02,-2.0,24)]]);A('lining','headlining',skin(Rl,[lq],IN(.0035,.012),cell=.05,tol=3).flip())      # it reaches down to the side linings, a 3 mm joint between them
pt=lambda y,d=.028:(lambda p:p-normal(green,p)*d)(Xg(zS(y)*1.0+.012,y) if False else S_(float(xF(y))+.028,y,green));ap=np.array([pt(y) for y in np.linspace(1.408,1.940,26)]);A('pillar_a',TR,ribbon(ap,.085,.010,np.array([un(np.cross(np.gradient(ap,axis=0)[i],normal(green,ap[i]))) for i in range(26)]),.004),True)
gate=Chart(off(whole,.040),'x',t=(1.0,2.8),sg=-1);ty=lambda z:1.957-.030*(np.abs(z)/.665)**2;tg=loop(gate,[(B_(z,y),r) for z,y,r in((-.62,1.075,.03),(-.735,1.46,.03),(-.665,1.927,.022))]+[[B_(z,float(ty(z))) for z in np.linspace(-.60,.60,17)]]+[(B_(z,y),r) for z,y,r in((.665,1.927,.022),(.735,1.46,.03),(.62,1.075,.03))]);rw=loop(gate,RW);A('gate_lining',TR,skin(gate,[tg,ccw(ins(rw,-.004))],[IN(),IN(.0025,.007)],cell=.05,tol=3).flip());p0=Chart(off(whole,.0372),'x',t=(1.0,2.8),sg=-1).lift(ccw(ins(rw,-.0028)));p1=Chart(off(whole,.0110),'x',t=(1.0,2.8),sg=-1).lift(ccw(ins(rw,-.004)));g=grid(np.stack([p0,p1],1),closeu=True);A('gate_reveal','black trim',g if ((p0.mean(0)-g.V)*g.N).sum(1).mean()>0 else g.flip())
c_,yc_,a_,b_,n_,_=WB;tt=np.linspace(np.pi*.985,np.pi*.36,60);ax_=np.stack([c_+(a_+.010)*np.sign(np.cos(tt))*np.abs(np.cos(tt))**(2/n_),yc_+(b_+.010)*np.sin(tt)**(2/n_)],1);ax_=ax_[(ax_[:,1]>.930)&(ax_[:,0]<-1.115)]
o=rounded([(-2.330,.912,.02),(ax_[0,0]-.004,.912,.004)]+[(x,y,0) for x,y in ax_]+[(-1.098,ax_[-1,1]+.0004,.006),(-1.110,1.404,.012),(-2.180,1.404,.03)],step=.02);A('load_side',TR,lipped(o,lambda x,y:-(.8250+.10*ramp(-1.97-x,.16)*-1.0+0*y)+.008*gs(y,1.355,.006)-.006*(ss(-2.0,-1.98,x)*ss(-1.25,-1.27,x)*ss(1.215,1.235,y)*ss(1.33,1.31,y)),.016,.0022,.010).tf(np.diag([1.,1,-1])),True)      # it ends on the wheel box with a folded lip
A('pillar_a_foot','dash',plate(rounded([(.8380,1.3780,.004),(.9400,1.3780,.004),(.9400,1.3905,.002),(.9050,1.3965,.004),(.8690,1.4150,.006),(.8380,1.4240,.004)],step=.03),.0040,.0010,2).tf(np.diag([1.,1,-1]),(0,0,.8260)),True)      # closes the corner between pillar, door and dash
yd=np.linspace(1.402,1.944,44);rows=[]      # the rear corner posts, from the side lining round to the tailgate's lining
for y in yd:
    a=S_(float(np.interp(y,[1.40,1.945],[-2.10,-2.0]))-.0025,float(y),off(green,.030));zg=float(np.interp(y,[1.075,1.46,1.955],[.62,.735,.665]))+.0028;b=B_(zg,float(min(y,1.90)),off(whole,.040));b=np.array([b[0]+max(0,y-1.90)*.35,y,zg]);c=np.array([a[0]*.22+b[0]*.78,y,a[2]*.90+b[2]*.10]);t=np.linspace(0,1,22)[:,None];q=a*(1-t)**2+2*c*t*(1-t)+b*t*t;ta,tb=un(c-a),un(b-c);na,nb=[un(np.cross(A3(0,1,0),w)*(1 if np.cross(A3(0,1,0),w)[2]>0 else -1)) for w in(ta,tb)];h=[(.0004,.0100),(.0002,.0040),(.0009,.0010)];rows.append(np.concatenate([[a-ta*0+na*d+ta*e for e,d in h],q[1:-1],[b+nb*d-tb*e for e,d in h[::-1]]]))
g=grid(np.array(rows));A('pillar_d',TR,g if (g.N@A3(1,0,-1)).sum()>0 else g.flip(),True)
rows=[]      # the rubber seal between the tailgate and the roof lining
for z in np.linspace(-.672,.672,70):
    b=B_(z,float(ty(z))-.004,off(whole,.040));a=T_(-2.0822,z,off(green,.030));t=np.linspace(0,1,14)[:,None];c=(a+b)/2+A3(.012,-.016,0);rows.append(a*(1-t)**2+2*c*t*(1-t)+b*t*t)
g=grid(np.array(rows));A('gate_seal','rubber seal',g if (g.N@A3(1,-1,0)).sum()>0 else g.flip())
A('post_b','cabin plastic',box(.092,.480,.003,.001,2).mv(-.155,1.1640,.8515),True);A('post_c','cabin plastic',box(.070,.480,.003,.001,2).mv(-1.105,1.1640,.8515),True)      # what shows between the door linings
A('sill_top',TR,[box(2.97,.010,.040,.003,2).mv(-.64,1.4020,.8380)],True)
# sun visors, mirror, lamp, grab handles
for s in(1,-1):A(f'visor{s}','headlining',gbox(.150,.018,.400,.008,.02).tf(rotz(-.42),(.020,1.9180,.365*s)));A(f'visor_rod{s}','black satin',tube(np.array([[.088,1.8950,.170*s],[.088,1.8950,.560*s]]),.0045,12))
def aim(p,back):
    """how a mirror at p has to face so that the driver's eye sees what lies in the direction back"""
    return un(un(A3(-.10,1.83,-.38)-np.asarray(p,float))+un(np.asarray(back,float)))
mp_=A3(.1200,1.8820,0);nm_=aim(mp_,(-1,-.075,0));Rm=np.stack([-nm_,un(A3(0,1,0)-nm_*nm_[1]),np.cross(-nm_,un(A3(0,1,0)-nm_*nm_[1]))],1);print('inner mirror faces',nm_.round(3))
A('inner_mirror','black trim',[gbox(.028,.062,.245,.013,.01).tf(Rm,mp_),turned([(0,-.012),(.0105,-.006,.004),(.0105,.006,.004),(0,.012)],24).tf(basis(-nm_),mp_-nm_*.016),tube(np.array([mp_-nm_*.018,[.170,1.915,0],[.215,1.930,0]]),.0065,14),turned([(.022,0),(.020,.006,.002),(0,.008)],28).tf(basis((-.80,-.60,0)),(.222,1.934,0))]);A('inner_mirror_glass','mirror',plate(rrect(.226,.046,.011,deg=9),.001,.0002,1).tf(np.stack([Rm[:,2],Rm[:,1],nm_],1) if np.linalg.det(np.stack([Rm[:,2],Rm[:,1],nm_],1))>0 else np.stack([-Rm[:,2],Rm[:,1],nm_],1),mp_+nm_*.0150))
A('dome',TR,box(.13,.014,.10,.006,4).mv(-.35,1.9780,0));A('dome_lens','lens clear',box(.085,.012,.070,.005,4).mv(-.35,1.9700,0))
for i,(x,z) in enumerate(((-.62,.7050),(-1.62,.7000),(-.02,.7050))):
    if i==2:A('grab2',TR,tube(path([(x-.095,1.9180,z),(x-.095,1.9000,z-.028,.014),(x+.095,1.9000,z-.028,.014),(x+.095,1.9180,z)],step=.008,deg=12),.0095,16))
    else:A(f'grab{i}',TR,tube(path([(x-.095,1.9180,z),(x-.095,1.9000,z-.028,.014),(x+.095,1.9000,z-.028,.014),(x+.095,1.9180,z)],step=.008,deg=12),.0095,16),True)
# ---------- dash ----------
DB='dash';prof=rounded([(.9550,1.3730,.01),(.9100,1.3820,.03),(.6200,1.3760,.06),(.5450,1.3560,.030),(.5200,1.3080,.018),(.5240,1.2900,.010),(.5420,1.2830,.012),(.5150,1.0800,.020),(.5420,1.0520,.025),(.6250,1.0350,.03),(.7600,1.0100,.03),(.8800,1.0000,.0)],close=False,step=.02,deg=7)
zd=np.linspace(-.8300,.8300,120)
def dash_pt(z):
    p=prof.copy();h=ss(.262,.165,np.abs(z+.380));p[:,1]+=.026*h*ss(1.30,1.37,p[:,1])*ss(.80,.66,p[:,0]);p[:,0]+=.060*ss(.62,.83,np.abs(z))*ss(.62,.52,p[:,0])*ss(1.20,1.35,p[:,1]);p[:,1]-=.012*(z/.83)**2*ss(1.30,1.37,p[:,1]);return np.c_[p,np.full(len(p),z)]
g=grid(np.array([dash_pt(z) for z in zd]));T_=g.V[g.F]-g.V.mean(0);A('dash',DB,g if np.einsum('ij,ij->',T_[:,0],np.cross(T_[:,1],T_[:,2]))>0 else g.flip())
fX=lambda y:.5420+(y-1.2830)*(.5420-.5150)/(1.2830-1.0800)-.0012       # the dash's face
FN=un(A3(-1,.133,0));RF=basis(FN,(0,0,1));at=lambda z,y,d=0.:A3(fX(y),y,z)+FN*d
cz,cy=-.380,1.2830       # instrument hood
arch_=rounded([(-.188,-.075,.0),(-.188,.040,.050),(-.120,.0770,.060),(.120,.0770,.060),(.188,.040,.050),(.188,-.075,.0)],close=False,step=.008,deg=2.5);outer=arch_*[1,1];inn=arch_*[.945,.90]+[0,-.002]
V=[]
for d,s in((.180,1.0),(.090,1.0),(.012,1.0),(.0055,.994),(.0016,.984),(0,.970)):V.append(np.c_[np.full(len(outer),.4420+d-.10*(outer[:,1]-.02)),outer[:,1]*s+cy+.024,outer[:,0]*s+cz])
for d in(.002,.006,.020,.140):V.append(np.c_[np.full(len(inn),.4420+d-.10*(inn[:,1]-.02)),inn[:,1]+cy+.024,inn[:,0]+cz])
g=grid(np.array(V));mid_=len(outer)//2;A('hood_binnacle',DB,g if g.N[len(outer)*2+mid_,1]>0 else g.flip())
pc=A3(.5120,1.2830,cz);Rg=basis((-1,.16,0),(0,0,1));A('cluster','black gloss',plate(rrect(.340,.140,.03,deg=8),.012,.0010,1).tf(Rg,pc))
def gauge(r,n,labels,ang,small=False):
    """a round dial looking to +z: ring, face, marks, figures, needle, glass"""
    a0,a1=math.radians(222),math.radians(-42);G={'chrome':[turned([(r+.0045,0),(r+.0045,.006,.0015),(r+.0005,.0075,.0010),(r-.0004,.0010)],72)],'gauge face':[plate(circle(r,64),.001,.0002,1).mv(0,0,.0004)]};mk=[]
    for i in range(n+1):
        t=a0+(a1-a0)*i/n;big=i%(n//(len(labels)-1))==0;l=r*(.17 if big else .10);w=.0011 if big else .0006;c,s=math.cos(t),math.sin(t);rr=r*.95-l/2;mk.append(box(l,w*2,.0004,.00012,1).tf(np.array([[c,-s,0],[s,c,0],[0,0,1.]]),(c*rr,s*rr,.0009)))
    for i,t_ in enumerate(labels):
        t=a0+(a1-a0)*i/(len(labels)-1)
        if t_:mk.append(letters(t_,r*(.17 if not small else .26),.0003,.0001).mv(math.cos(t)*r*.63,math.sin(t)*r*.63,.0006))
    G['gauge marks']=mk;t=a0+(a1-a0)*ang;c,s=math.cos(t),math.sin(t);R=np.array([[c,-s,0],[s,c,0],[0,0,1.]]);G['gauge needle']=[plate(np.array([(-r*.16,-.0016),(r*.80,-.0006),(r*.80,.0006),(-r*.16,.0016)]),.0012,.0002,1).tf(R,(0,0,.0040))];G['black satin']=[turned([(r*.13,.001),(r*.12,.0052,.001),(0,.0056)],28)];return G
def put_g(G,p,R,n):
    for m,g in G.items():A(f'{n}_{m.replace(" ","_")}',m,cat(g).tf(R,p))
for z,l,n_,an,nm in((-.0780,['0','20','40','60','80','100','120','140','160'],32,.24,'speed'),(.0780,['0','1','2','3','4','5','6'],30,.30,'revs')):put_g(gauge(.0520,n_,l,an),pc+Rg@A3(z,-.004,.0003),Rg,nm)
for z,y,l,an,nm in((-.1480,.030,['C','','H'],.45,'temp'),(-.1480,-.034,['E','','F'],.72,'fuel'),(.1480,.030,['0','','8'],.55,'oil'),(.1480,-.034,['8','','16'],.60,'volt')):put_g(gauge(.0180,8,l,an,True),pc+Rg@A3(z,y,.0003),Rg,nm)
A('cluster_lens','lens clear',plate(rrect(.334,.134,.028,deg=8),.0020,.0004,1).tf(Rg,pc+Rg@A3(0,0,.0230)))
def vent(z,y,w,h,n):
    p=at(z,y);A(n+'_frame','black trim',[plate([rrect(w,h,.009,deg=9),rrect(w-.012,h-.012,.005,deg=9)],.012,.0030,3).mv(0,0,.0060).tf(RF,p),plate(rrect(w-.01,h-.01,.004),.001,.0002,1).mv(0,0,.0004).tf(RF,p)]);A(n+'_slats','black satin',[box(w-.013,.0022,.0100,.0008,2).tf(np.array([[1,0,0],[0,.82,-.57],[0,.57,.82]]),(0,q,.0062)).tf(RF,p) for q in np.linspace(-h/2+.0135,h/2-.0135,5)]+[box(.010,.007,.007,.002,3).mv(0,0,.0110).tf(RF,p)])
for i,z in enumerate((-.700,-.062,.062,.700)):vent(z,1.2380,.108,.062,f'vent{i}')
A('stack','black gloss',plate(rrect(.236,.190,.012,deg=9),.004,.0016,3).tf(RF,at(0,1.1420,.0030)));p=at(0,1.1720,.0036);A('radio','black satin',plate(rrect(.186,.052,.004,deg=12),.014,.0014,2).mv(0,0,.0060).tf(RF,p));A('radio_display','display',plate(rrect(.084,.020,.002),.001,.0002,1).mv(0,.006,.0066).tf(RF,p));A('radio_digits','display text',letters('98.6',.0125,.0003,.0001,space=1.15).mv(.004,.006,.0067).tf(RF,p));A('radio_knobs','black satin',[turned([(.0125,0),(.0118,.013,.0016),(0,.0136)],32).mv(s*.0740,0,.0060).tf(RF,p) for s in(1,-1)]+[box(.0125,.0070,.004,.0012,2).mv(-.044+.0148*i,-.0150,.0072).tf(RF,p) for i in range(7)])
for i,z in enumerate((-.070,0,.070)):p=at(z,1.0960,.0032);A(f'climate{i}','black satin',[turned([(.0210,0),(.0200,.0150,.002),(0,.0160)],40).tf(RF,p),box(.0050,.036,.0110,.002,3).mv(0,0,.0180).tf(RF@rotz(.5*(i-1)),p)]);A(f'climate_marks{i}','gauge marks',[box(.0009,.0045,.0003,.0001,1).tf(rotz(-t),(math.sin(t)*.0260,math.cos(t)*.0260,.0014)).tf(RF,p) for t in np.linspace(-2.2,2.2,9)])
gp=at(.420,1.1420,.0030);A('glovebox',DB,plate(rrect(.410,.128,.014,step=.05,deg=9),.006,.0026,3).tf(RF,gp));A('glovebox_latch','black satin',box(.060,.016,.012,.004,3).tf(RF,gp+RF@A3(0,.044,.003)));gx=curve(np.array([(-.150,0,-.002),(-.140,0,.030),(-.100,0,.042),(.100,0,.042),(.140,0,.030),(.150,0,-.002)]),60);A('dash_grab','black trim',pull(gx,ribbon_sec:=rounded([(-.010,-.007,.005),(.010,-.007,.005),(.010,.007,.005),(-.010,.007,.005)],step=1,deg=15),up=(0,1,0)).tf(RF,at(.420,1.2480,0)))
A('switches','black satin',[box(.026,.018,.009,.003,3).tf(RF,at(-.640+.034*i,1.1500,.004)) for i in range(3)]+[box(.026,.018,.009,.003,3).tf(RF,at(-.640+.034*i,1.1200,.004)) for i in range(3)]);A('switch_marks','display text',[box(.0090,.0014,.0004,.0001,1).tf(RF,at(-.640+.034*i,y+.004,.0088)) for i in range(3) for y in(1.1500,1.1200)])
# column, stalks, key
wc=A3(.2800,1.4050,-.3800);wn=un(A3(-.8820,.4710,0));Rs=basis(wn,(0,0,1));A('column','black trim',[pull(np.array([wc-wn*.055,wc-wn*.10,wc-wn*.31]),rounded([(-.038,-.058,.018),(.038,-.058,.018),(.038,.022,.016),(-.038,.022,.016)],step=.02,deg=10),fr=(np.tile(-wn,(3,1)),np.tile(A3(0,0,-1),(3,1)),np.tile(np.cross(-wn,A3(0,0,-1)),(3,1)))),tube(np.array([wc-wn*.020,wc-wn*.06]),.024,32)]);A('stalks','black satin',[tube(curve(np.array([wc-wn*.085+Rs@A3(s*.040,.004,0),wc-wn*.080+Rs@A3(s*.095,.016,0),wc-wn*.066+Rs@A3(s*.158,.024,0)]),20),.0058,14,edge=.003,scale=None) for s in(1,-1)])
# ---------- console, levers, pedals ----------
A('console',VI,[gbox(.540,.170,.205,.020,.03).mv(.270,1.0450,0),gbox(.330,.200,.205,.020,.03).mv(-.150,1.0300,0)]);A('console_lid','leather black',gbox(.315,.050,.200,.020,.012).bend(lambda V:np.stack([V[:,0],V[:,1]+.006*(1-(V[:,2]/.1)**2)*ss(0,.02,V[:,1])-.003*gs(np.abs(V[:,2]),.080,.003)*ss(0,.02,V[:,1]),V[:,2]],1)).mv(-.150,1.1650,0));A('cups','black gloss',[turned([(.038,.0),(.0420,.0012,.001),(.0445,0)],48).tf(basis((0,1,0)),(.055,1.1310,s*.047)) for s in(1,-1)])
for n,x,z,h,r in(('gear',.250,-.018,.142,.0235),('range',.355,.045,.090,.0175)):
    b=[];rr=np.linspace(0,1,26);b=lathe(np.stack([.048-.030*rr+.0035*np.cos(rr*2*np.pi*4.5),.052*rr],1),40);A(n+'_boot','leather black',b.tf(basis((0,1,0)),(x,1.1300,z)));A(n+'_rod','chrome',tube(np.array([[x,1.15,z],[x-.010,1.1300+h-.02,z]]),.0060,16));A(n+'_knob','leather black',turned([(.010,-.026),(r*.80,-.016,.006),(r,.004,.012),(r*.78,.020,.010),(0,.0245)],40,deg=9).tf(basis((-.05,1,0)),(x-.012,1.1300+h,z)))
A('handbrake','leather black',[tube(curve(np.array([(.120,1.135,-.062),(-.020,1.176,-.062),(-.085,1.196,-.062)]),20),.0130,20,edge=.006)]);A('handbrake_btn','chrome',turned([(.0050,0),(.0050,.010,.002),(0,.011)],16).tf(basis((-.95,.3,0)),(-.085,1.196,-.062)))
for n,c,w,h in(('clutch',(.7900,1.000,-.550),.062,.072),('brake',(.7900,1.005,-.420),.075,.066),('gas',(.8150,.985,-.300),.048,.130)):
    n_=un(A3(-.80,.60,0));R=basis(n_,(0,0,1));A('pedal_'+n,'rubber',[plate(rrect(w,h,.008,deg=10),.010,.0025,3).tf(R,c)]+[pull(np.array([[-w/2+.008,y,.0],[w/2-.008,y,0]]),np.array([(-.0022,0),(.0022,0),(.0012,.0030),(-.0012,.0030)]),up=(0,0,1)).tf(R,c) for y in np.linspace(-h/2+.010,h/2-.010,int(h/.011))]);A('pedalarm_'+n,'black steel',ribbon(curve(np.array([A3(*c)-n_*.010,A3(*c)+A3(.030,.030,0),A3(*c)+A3(.045,.120,0),A3(*c)+A3(.030,.200,0)]),16),.014,.008,(0,0,1),.002))
# ---------- belts ----------
def belt(P,across,n,both=False):A(n,'belt',ribbon(P,.046,.0014,across,.0006),both)
for n,x,y0,s_ in(('front',-.2000,1.7000,(-1,1)),('rear',-1.1600,1.6650,(-1,1))):
    zt=lambda y:float(S_(x,y,green)[2])-.040
    for s in s_:
        y_=1.02 if n=='front' else 1.196;A(f'belt_ring_{n}{s}','black trim',[plate([rrect(.074,.040,.012,deg=9),rrect(.054,.009,.004,(0,-.006))],.007,.0024,3).tf(basis((0,0,-s),(1,0,0)),(x,y0,s*zt(y0))),turned([(.015,0),(.015,.006,.002),(0,.008)],28).tf(basis((0,0,-s)),(x,y0+.028,s*zt(y0)))])
        if not(n=='front' and s<0):belt(np.array([[x,y0-.008,s*(zt(y0)-.002)],[x,1.50,s*(zt(1.5)-.004)],[x+.004,1.30,s*.812],[x+.004,y_,s*.810]]),(1,0,0),f'belt_{n}{s}')
        A(f'belt_tongue_{n}{s}','steel',plate([rrect(.056,.050,.006,deg=9),rrect(.050,.008,.003,(0,.012))],.003,.0008,2).tf(basis((0,0,-s),(1,0,0)),(x+.002,1.330,s*(.803 if n=='front' and s>0 else .806))))
A('belt_catches','black trim',[box(.024,.078,.036,.007,4).tf(rotz(.35),(-.300+(.13 if s<0 else 0),1.1100,s*.122)) for s in(1,-1)]+[box(.022,.060,.034,.006,3).tf(rotz(.3),(-1.18,1.195,z)) for z in(-.23,.23)]);A('belt_buttons','hook red',[box(.012,.004,.022,.0015,2).tf(rotz(.35),(-.3135+(.13 if s<0 else 0),1.1470,s*.122)) for s in(1,-1)])
# ---------- behind the seats: a wooden chest, a water can, a bag, a coil of rope ----------
fy=fl+.012;A('load_mat','rubber',plate(rounded([(-.36,-.62,.05),(.0,-.62,.03),(.0,-.425,.03),(.40,-.425,.03),(.40,.425,.03),(.0,.425,.03),(.0,.62,.03),(-.36,.62,.05)],step=.1),.012,.004,3).tf(basis((0,1,0),(1,0,0)),(-1.915,fy+.0005,0)))
rx,rz=-2.055,.262;W_h=.0135;hh=.090;pl=[]
for k in range(3):
    y=fy+.012+hh/2+k*(hh+.0030);pl+=[box(.440,hh,.018,.0022,2).mv(rx,y,rz+s*.270) for s in(1,-1)]+[box(.018,hh,.522,.0022,2).mv(rx+s*.211,y,rz) for s in(1,-1)]
pl+=[box(.110,.018,.580,.0025,2).mv(rx-.1690+k*.1127,fy+.012+3*(hh+.003)+.010,rz) for k in range(4)];A('chest_planks','wood',pl);A('chest_irons','black steel',[box(.040,.290,.003,.001,1).mv(rx+sx*.190,fy+.152,rz+sz*.2805) for sx in(1,-1) for sz in(1,-1)]+[box(.003,.290,.040,.001,1).mv(rx+sx*.2215,fy+.152,rz+sz*.240) for sx in(1,-1) for sz in(1,-1)]);A('chest_brass','brass',[plate(rrect(.040,.050,.004),.003,.001,2).tf(basis((-1,0,0),(0,0,1)),(rx-.2225,fy+.250,rz+q)) for q in(-.13,.13)]+[turned([(.007,0),(.007,.006,.002),(0,.008)],20).tf(basis((-1,0,0)),(rx-.2225,fy+.246,rz+q)) for q in(-.13,.13)])
can=gbox(.180,.420,.340,.030,.016).bend(lambda V:np.stack([V[:,0]-np.sign(V[:,0])*.010*ss(.0,.02,.13-np.abs(V[:,1]))*ss(0,.02,.10-np.abs(V[:,2]))*(1-np.exp(-(np.abs(np.abs(V[:,1])/.13-np.abs(V[:,2])/.10)/.10)**2)),V[:,1],V[:,2]],1));A('water_can','can blue',[can.mv(-1.700,fy+.222,-.2450)]);A('water_can_top','can blue',[tube(path([(-1.700,fy+.425,-.385),(-1.700,fy+.468,-.385,.015),(-1.700,fy+.468,-.245,.015),(-1.700,fy+.425,-.245)],step=.01),.011,16)]);A('water_can_cap','black trim',turned([(.0330,0),(.0330,.022,.003),(0,.024)],40).tf(basis((0,1,0)),(-1.700,fy+.432,-.150)))
bg=gbox(.300,.260,.560,.110,.012);bg=bumps(bg,lambda V,N:.012*noise(V*[1,1,.6],.075,21,3)+.004*noise(V,.025,22,2)-.010*np.exp(-(V[:,1]-.10)**2/.00006)*(np.abs(V[:,2])<.24));A('duffel','olive cloth',bg.mv(-2.070,fy+.142,-.400));A('duffel_straps','strap',[ribbon(np.array([[-2.070+.162*math.cos(t),fy+.142+.140*math.sin(t),z] for t in np.linspace(-.6,np.pi+.6,40)]),.034,.003,(0,0,1)) for z in(-.52,-.28)])
def coil(c,r,R,n,seed):
    rs=np.random.RandomState(seed);t=np.linspace(0,1,n*46);a=t*2*np.pi*n;rad=R+.012*np.sin(a*.37+1)+.010*np.sin(a*.11);y=c[1]+r+.013*np.abs(((t*n/3)%2)-1)*3*.6+.006*np.sin(a*1.7);return np.stack([c[0]+rad*np.cos(a),y,c[2]+rad*np.sin(a)*1.15],1)
A('rope_coil','rope light',rope_twist(coil((-2.070,fy+.304,.262),.007,.120,8,5),.0075,3,7,5.))
for x,w in((-.155,.070),):A('post_low',TR,gbox(w,.500,.030,.008,.03).mv(x,1.155,.8420),True)
# engine bay floor of the wing gap: nothing here shows, a dark sheet keeps light out behind the dash
A('bulkhead','black trim',[box(.006,.42,1.64,.002,1).mv(.972,1.180,0)])
if __name__=='__main__':K.save()
