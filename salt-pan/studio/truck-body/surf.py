"""THE SHELL'S SURFACE SYSTEM. One smooth function for each side of the truck (door side, bonnet and ledge, nose, tail, windows, roof, windscreen), written down from
measurements of the reference (within about a centimetre) and joined by rounded blends. Every panel, pane and seal is cut out of this one system, so reflections run on
through the gaps. Nothing here is a net of points: the curves are exact, a panel can be as fine as one likes.
Game coordinates (x forward, y up, z right); worked out for z >= 0 and mirrored. A function F is negative inside the metal and zero on the skin."""
import numpy as np,os
D=os.path.dirname(os.path.abspath(__file__))+'/';OUT=os.environ.get('OUT',D+'out')
class Line:
    """a smooth curve w(a) through points (natural cubic spline), straight on beyond its ends"""
    def __init__(s,p):
        p=np.array(p,float);p=p[np.argsort(p[:,0])];s.x,s.y=p[:,0],p[:,1];n=len(p);h=np.diff(s.x);A=np.eye(n);b=np.zeros(n)
        for i in range(1,n-1):A[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i];b[i]=6*((s.y[i+1]-s.y[i])/h[i]-(s.y[i]-s.y[i-1])/h[i-1])
        m=s.m=np.linalg.solve(A,b);s.d0=(s.y[1]-s.y[0])/h[0]-(2*m[0]+m[1])*h[0]/6;s.d1=(s.y[-1]-s.y[-2])/h[-1]+(m[-2]+2*m[-1])*h[-1]/6
    def __call__(s,a):
        a=np.asarray(a,float);q=np.clip(a,s.x[0],s.x[-1]);i=np.clip(np.searchsorted(s.x,q)-1,0,len(s.x)-2);h=s.x[i+1]-s.x[i];t=q-s.x[i];u=s.x[i+1]-q;m0,m1=s.m[i],s.m[i+1]
        return (m0*u**3+m1*t**3)/(6*h)+(s.y[i]/h-m0*h/6)*u+(s.y[i+1]/h-m1*h/6)*t+np.minimum(a-s.x[0],0)*s.d0+np.maximum(a-s.x[-1],0)*s.d1
def ss(a,b,x):
    """0 at a, 1 at b, without a jump in slope or curvature"""
    t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*t*(t*(6*t-15)+10)
def ramp(x,r):
    """0 below 0 and x above, the corner rounded over +-r (no jump in curvature)"""
    t=np.clip(x/r,-1,1);return np.where(x>=r,x,np.where(x<=-r,0,r*(3/16+t/2+3*t*t/8-t**4/16)))
def smax(a,b,r,p=2.4):
    """the outer edge of two sides, rounded; r: how far the rounding reaches"""
    u,v=np.maximum(a+r,0),np.maximum(b+r,0);return np.where((u>0)&(v>0),(u**p+v**p+1e-300)**(1/p)-r,np.maximum(a,b))
def smin(a,b,r,p=2.4):return -smax(-a,-b,r,p)
# ---------- the sides ----------
YC=Line([(-2.4,1.262),(-.9,1.255),(.9,1.237),(2.3,1.217)])      # the character line: from the headlamp to the tail lamp, a little higher behind
RC=.004                                                           # how tight the metal is folded there
_sw=Line([(-2.6,.0118),(-1.90,.0134),(-1.42,.0138),(-1.06,.0100),(-.74,.0034),(-.42,.0022),(-.08,.0074),(.26,.0074),(.60,.0022),(.92,.0034),(1.22,.0100),(1.58,.0144),(2.05,.0148),(2.6,.0138)])
def swell(x):
    """how far the side stands out along the truck: the doors are bowed (6 mm between the arches), over the wheels the side stands further out again. One soft wave, nowhere dead straight"""
    return _sw(x)
def plan(x):
    """the widest line of the truck seen from above"""
    return .934+swell(x)-.322*ramp(x-2.0,.20)-.135*ramp(-1.79-x,.26)
_dm=Line([(-2.6,.80),(-1.9,.74),(-1.36,.76),(-.70,1.02),(.10,1.20),(.85,1.02),(1.53,.76),(2.1,.74),(2.6,.80)])
def side(x,y):
    d=y-YC(x);up=ramp(d,RC);dn=ramp(-d,RC);return plan(x)-(.090*up+.60*up*up)-(-.0062*dn+.106*_dm(x)*dn*dn)-swell(x)*.35*ss(1.29,1.42,y)        # below the line the metal is bowed too: 5 degrees from the line to the sill
def sill(x,y):
    """black lower doors, 17 mm proud of the paint"""
    d=.842-y;return .9395+swell(x)-.10*d-.07*d*d
def rside(x,y):return plan(x)+.0135-.085*(1.04-y)
def fside(x,y):return plan(x)+.0005-.166*np.maximum(.81-y,-.1)
# ---------- bonnet, wing tops, the ledge under the side windows ----------
_h=Line([(-2.4,1.4385),(-1.6,1.4305),(-.8,1.4205),(0,1.4110),(.55,1.40370),(1.04,1.39550),(1.2,1.39112),(1.4,1.38341),(1.6,1.37314),(1.8,1.35974),(2.0,1.34073),(2.15,1.32095),(2.3,1.29498),(2.4,1.27392)])
_e=Line([(.9,.3935),(1.5,.3935),(1.8,.394),(1.95,.398),(2.05,.411),(2.13,.433),(2.2,.467),(2.27,.512),(2.36,.575)])
def bulge(x,z):
    """the raised middle of the bonnet, wider and gone at the front"""
    e=_e(x);w=.017;o=.009+.016*ss(1.95,2.30,x);return .0180*(1-np.clip((np.asarray(x)-1.93)/.415,0,1)**2)*(1-(ramp(z-e+w,o)-ramp(z-e-w,o))/(2*w))
_cr=Line([(0,.0092),(.10,.00848),(.20,.0063),(.30,.0027),(.37,-.0005),(.45,-.0022),(.55,-.0034),(.65,-.0053),(.75,-.0081),(.84,-.0114),(.95,-.0164)])
def crown(z):
    """how the bonnet is bowed across: 9 mm in the raised middle, 8 mm in each outer strip"""
    return _cr(z)
def top(x,z):k=ss(1.0,1.6,x);return _h(x)+(.005-.0072*(z/.87)**2)*(1-k)+crown(z)*k-.10*ramp(z-.875,.02)*ss(1.1,.8,x)-.014*ss(1.70,2.35,x)*(z/.86)**4+bulge(x,z)
# ---------- nose and tail ----------
def nose(y,z):return 2.3630-.10*(y-1.04)+.0030*(1-((y-1.155)/.115)**2)*ss(1.02,1.07,y)*ss(1.30,1.24,y)-.007*(z/.7)**2-.006*(z/.7)**4
def tail(y,z):
    """the tailgate: bowed up and down as well (6 mm), then the fold under the window"""
    q=ramp(1.455-y,.045);return -2.3825+.095*(y-1.05)+.258*ramp(y-1.455,.045)-.115*q*(.455-q)*ss(.93,1.02,y)+.010*(z/.7)**2
# ---------- windows, roof, windscreen ----------
def glass(x,y):
    d=y-1.5;return .8585-.193*d-.115*d*d-.0018*(x+.6)**2-.105*ramp(-1.97-x,.16)
def roof(x,z):return 2.0364-.0175*(x+1.05)**2-.080*z*z
def screen(y,z):return .8375-1.364*(y-1.5)+.004*(1-((y-1.7)/.25)**2)-.012*z*z-.13*z**4
_rs=Line([(-2.4,.018),(-1.7,.018),(-1,.018),(-.4,.018),(.1,.018),(.45,.0182),(.70,.0195),(.92,.030),(1.15,.050),(1.45,.075),(1.85,.078),(2.1,.074),(2.4,.068)])      # how round the edge over the doors and wings is
def _xyz(p):p=np.asarray(p,float);return p[...,0],p[...,1],np.abs(p[...,2])
def shelf_f(x,z):return 1.0-.58*(x-2.386-.045*(z/.7)**2)
def smd(a,b,r):
    """the same as smax at the skin, but deep under it the edge gets rounder and rounder. Without this the hard edge deep inside shows through as a fold wherever a third surface is blended in"""
    m=(a+b+np.sqrt((a-b)**2+.0016))/2;return smax(a,b,r+1.6*ramp(-m-.010,.01))
def _low(x,y,z):
    """doors, wings, bonnet, nose and the front bumper's cover. The lamps stand in a flat face with a firm corner, the bumper below goes round in a wide bend; between
    the two lies one shelf, as high as the two are apart: it runs out by itself where they meet on the side"""
    f=smd(z-side(x,y),y-top(x,z),_rs(x));u=smax(f,x-nose(y,z),.060);b=smax(f,x-(2.4605-.012*(z/.7)**4),.200,2.9);w=.041+.022*(z/.8)**2;c=.990+.017*(z/.7)**2;k=ss(c+w,c-w,y);return u*(1-k)+b*k
def _green(x,y,z):
    f=smd(z-glass(x,y),y-roof(x,z),.045);return smax(f,(x-screen(y,z))*.59,.06+.03*ss(.75,.6,z))
def low(p):
    """the skin below the windows"""
    x,y,z=_xyz(p);return smax(_low(x,y,z),(tail(y,z)-x)*.98,.032)
def green(p):
    """windows, pillars, roof"""
    x,y,z=_xyz(p);return smax(_green(x,y,z),(tail(y,z)-x)*.95,.038+.03*ss(.7,.5,z))
def whole(p):
    x,y,z=_xyz(p);f=smin(_low(x,y,z),_green(x,y,z),.016+.030*ss(-2.12,-2.31,x));return smax(f,(tail(y,z)-x)*.96,.035+.03*ss(.7,.5,z)*ss(1.5,1.6,y))
def bump_f(p):
    """the front bumper's black lower part, a little proud"""
    x,y,z=_xyz(p);return smax(z-fside(x,y),x-(2.4635-.012*(z/.7)**4),.18)
def bump_r(p):
    x,y,z=_xyz(p);sh=1.041+.40*(x+2.394);return smax(smax(z-rside(x,y),-2.4585+.006*(z/.7)**2-x,.075),(y-sh)*.93,.03)
def sills(p):x,y,z=_xyz(p);return z-sill(x,y)
def grad(F,p,h=2e-4):
    p=np.asarray(p,float);g=np.empty(p.shape)
    for k in range(3):e=np.zeros(3);e[k]=h;g[...,k]=(F(p+e)-F(p-e))/(2*h)
    return g
def normal(F,p,h=2e-4):g=grad(F,p,h);return g/(np.linalg.norm(g,axis=-1,keepdims=True)+1e-12)
def onto(F,p,n=3):
    """the nearest point of the skin (from close by)"""
    p=np.array(p,float)
    for _ in range(n):g=grad(F,p);p-=g*(F(p)/np.maximum((g*g).sum(-1),1e-9))[...,None]
    return p
def shoot(F,o,d,t0,t1,n=30):
    """from o along d, between t0 (inside) and t1 (outside): where the skin is"""
    o,d=np.broadcast_arrays(np.asarray(o,float),np.asarray(d,float));a=np.full(o.shape[:-1],float(t0));b=np.full(o.shape[:-1],float(t1));fa=F(o+d*a[...,None]);fb=F(o+d*b[...,None])
    for i in range(n):
        c=(a+b)/2 if i%3==2 else a+(b-a)*np.clip(fa/np.where(np.abs(fa-fb)<1e-12,-1e-12,fa-fb),.02,.98)
        fc=F(o+d*c[...,None]);k=fc<0;a=np.where(k,c,a);fa=np.where(k,fc,fa);b=np.where(k,b,c);fb=np.where(k,fb,fc)
    return o+d*((a+b)/2)[...,None]
