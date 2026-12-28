"""the outlines of the side windows"""
from lines import *
yB=1.4120;yT=DT
# ---------- side windows ----------
fdo=rounded([(xF(yB)-.004,yB,.004),(xF(yT),yT,.200),(xBg(yT),yT,.008),(xBg(yB),yB,.002)],step=.012,deg=6)
fdw=rounded([(.7080,1.4200,.022),(.6985,1.4600,.03),(.489,1.677,.2),(.262,1.848,.2),(.142,1.9325,.180),(-.0755,1.9325,.030),(-.1195,1.4200,.022)],step=.012,deg=6)
rdo=rounded([(xBg(yB),yB,.002),(xBg(yT),yT,.008),(xCg(yT),yT,.008),(xCg(yB),yB,.002)],step=.012,deg=6)
rdw=rounded([(-.1840,1.4200,.022),(-.1405,1.9325,.030),(-1.0480,1.9325,.030),(-1.0660,1.4200,.022)],step=.012,deg=6)
qo=rounded([(xCg(yB),yB,.002),(xCg(yT),yT,.008),(xQ(yT)+.0015,yT-.001,.028),(xQ(1.7)+.0015,1.7,0),(xQ(1.47)+.0015,1.47,.02),(-2.090,yB,.008)],step=.012,deg=6)
qw=rounded([(-1.1500,1.4240,.022),(-1.1330,1.9290,.030),(xQ(1.929)+.030,1.9290,.032),(xQ(1.7)+.028,1.7,0),(xQ(1.424)+.028,1.4240,.030)],step=.012,deg=6)
# ---------- the windscreen's opening ----------
Cv=dict(kind='q',c=(-.50,1.05),R=1.2,t=(.3,2.2))
def wl(items,F=green,**k):return loop(Chart(F,**Cv),items,**k)
zt=[(z,.1285-.030*(z/DZ)**2) for z in np.linspace(-.66,.66,13)]
opn=screen_edge(-1)[::-1]+[(Tg(.0985,-.7055),.006)]+[[Tg(x,z) for z,x in zt]]+[(Tg(.0985,.7055),.006)]+screen_edge()+[(Xg(zS(1.395),1.3950),.066),[Xg(z,1.3950) for z in np.linspace(.69,-.69,13)],(Xg(-zS(1.395),1.3950),.066)]
def screen_line():return ccw(wl(opn,step=.007))
def screen_corner():
    """the lower right corner of the windscreen as points in space, going down"""
    p=Chart(green,**Cv).lift(screen_line());p=p[(p[:,2]>.70)&(p[:,1]<1.519)&(p[:,1]>1.4075)];return p[p[:,1].argsort()[::-1]]
