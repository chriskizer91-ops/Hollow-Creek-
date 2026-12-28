"""THE SHELL: doors, wings, bonnet, roof, pillars, tailgate, bumper covers, black cladding, all cut out of the surface system (surf.py) with 4 mm gaps, folded edges and
rubber behind the gaps. Everything is made for the right side and mirrored; panels across the middle are made whole."""
from lines import *
K=Kit('shell')
# ---------- doors ----------
Co=Chart(low,'o',(1.05,.35),.6,(.2,1.1))
yb=.826
fd=[(S_(xA(yb),yb),.004)]+up(xA,yb,1.36,24)+[(S_(xA(1.36),1.36),0)]+[(p,0) for p in XAT]+[(T_(.9335,ZL),.010),(T_(-.1425,ZL),.008)]+[(p,0) for p in XBT[::-1]]+[(S_(xB(1.36),1.36),0)]+up(xB,yb,1.36,24)[::-1]+[(S_(xB(yb),yb),.004)]
rd=[(S_(xB(yb),yb),.004)]+up(xB,yb,1.36,24)+[(S_(xB(1.36),1.36),0)]+[(p,0) for p in XBT]+[(T_(-.1425,ZL),.008),(T_(-1.1240,ZL),.010)]+[(p,0) for p in XC]+[(S_(-1.02,1.125),.05),(S_(-.925,1.03),.1),(S_(-.862,.93),.1),(S_(-.845,yb),.01)]
def handle_cup(xc,yc):
    """the dish behind a door handle: (line on the door, how the metal goes in)"""
    q=rrect(.146,.054,.024,(xc,yc),step=.006,deg=7);return S_loop(q)
HANDLES=[(.055,1.3125),(-.915,1.3235)]
cup=dish_hem(.004,.019,.013,.007)
g_fd=lambda p:np.where(p[:,1]<yb+.002,0.,gapw()(p));g_rd=lambda p:np.where(p[:,1]<yb+.002,0.,gapw(k=2.)(p))
fdl=loop(Co,fd);rdl=loop(Co,rd)
Cof=Chart(off(low,-.0004),'o',(1.05,.35),.6,(.2,1.1))      # the front door stands .4 mm proud: no two panels lie exactly level
K.add('body','door_front',PAINT,skin(Cof,[fdl,handle_cup(*HANDLES[0])],[HEM,cup],gap=[g_fd,0],floor={1:True}),True)
K.add('body','door_rear',PAINT,skin(Co,[rdl,handle_cup(*HANDLES[1])],[HEM,cup],gap=[g_rd,0],floor={1:True}),True)
gutter(K,low,np.array([S_(xA(y),y) for y in np.linspace(yb,1.375,30)]+[T_(.9335,z) for z in(.895,.885)]),'a');gutter(K,low,np.array([S_(xB(y),y) for y in np.linspace(yb,1.385,30)]+[T_(-.1425,z) for z in(.895,.885)]),'b');gutter(K,low,line(Co,[T_(-1.1240,.886)]+XC+[S_(-1.05,1.145)]),'c')
# the door hinges: their knuckles just show in the front gap
kn=[]
for y in(.955,1.205):
    p=S_(xA(y),y);n=normal(low,p[None])[0];t=un(S_(xA(y+.02),y+.02)-S_(xA(y-.02),y-.02));L=[(0,-.036),(.0052,-.036,.0012),(.0052,-.0125),(.0046,-.0120),(.0046,-.0110),(.0052,-.0105),(.0052,.0105),(.0046,.0110),(.0046,.0120),(.0052,.0125),(.0052,.036,.0012),(0,.036)];kn.append(put(turned(L,20),p-n*.0098,t,n))
K.add('body','door_hinge','black steel',kn,True)
# black lower halves of the doors: a 3 mm moulding, proud of the paint, folded back to it along its top
Cs=Chart(sills,'z',t=(.5,1.3));Ss=lambda x,y:S_(x,y,sills)
LIP=roll(.004,.020,6)
def clad(name,pts,F=Cs,gap=None,**k):return K.add('body','clad_'+name,'black trim',skin(F,[loop(F,pts)],LIP,gap=gap,**k),True)
yt=.8425;yd=.6700
gc=lambda p:np.where((p[:,1]>yt-.001),0,W)
clad('front',[(Ss(xA(yd),yd),.006),(Ss(xA(yt),yt),.004),(Ss(xB(yt),yt),.004),(Ss(xB(yd),yd),.006)],gap=gc)
clad('rear',[(Ss(xB(yd),yd),.006),(Ss(xB(yt),yt),.004),(Ss(-.86,yt),.004),(Ss(-.85,yd),.006)],gap=gc)
clad('wing',[(Ss(1.035,.60),.004),(Ss(1.035,yt),.004),(Ss(xA(yt),yt),.004),(Ss(xA(.60),.60),.006)],gap=lambda p:np.where((p[:,1]>yt-.001)|(p[:,1]<.602)|(p[:,0]>1.0),0,W))
# the sill under the doors
clad('sill',[(Ss(.9172,.590),.005),(Ss(.9172,yd),.005),(Ss(-.84,yd),.005),(Ss(-.84,.590),.005)],gap=lambda p:np.where(p[:,1]<.60,0,W))
gutter(K,sills,np.array([Ss(x,yd) for x in np.linspace(-.84,.917,60)]),'sill');gutter(K,sills,np.array([Ss(xA(y),y) for y in np.linspace(.60,yt-.002,12)]),'a2');gutter(K,sills,np.array([Ss(xB(y),y) for y in np.linspace(yd,yt-.002,12)]),'b2')
# ---------- wings ----------
CA,CB=X_(.7365,1.2634),X_(.7440,1.2776)      # where wing, bonnet and headlamp meet: a short straight end to the wing
LTOP=[S_(2.1330,1.2660)]+[X_(z,y) for z,y in((.875,1.2660),(.84,1.2650),(.80,1.2640),(.762,1.2634))]
BON=[T_(x,z) for x,z in curve([(CB[0]+.010,CB[2]-.0062),(CB[0]+.0015,CB[2]-.0008),(2.250,.7525),(2.215,.7755),(2.14,.8030),(2.03,.8220),(1.90,.8310),(1.7,.8355),(1.4,.8375),(1.1,.8380),(1.036,.8380),(.99,.8380)],260)];BON=[p for p in BON if 1.037<p[0]<CB[0]-.004];BON=[p for i,p in enumerate(BON) if i%4==0 or p[0]>2.0]+[T_(1.036,.8380)]       # bonnet / wing: one smooth line, no corner in it
Cw=Chart(low,'b',(1.50,1.00,.28),.70,(.2,1.3));am=arch_mid(ARCH['front']);am=am[(am[:,1]>.835)];am=am[am[:,0].argsort()];a1=[p for p in am if p[0]<1.53+.62 and not(p[0]>1.6 and p[1]<.976)]
GB=.9730        # bumper cover / wing, valance
wing=[(S_(xA(yb),yb),.004),(S_(a1[0][0],yb),.01),[S_(*p) for p in a1[::3]],(S_(a1[-1][0]+.002,GB),.004),(S_(2.246,GB),.006),(X_(.8550,1.043),.006),(S_(2.1430,1.0950),.016),(S_(2.1330,1.2660),.012)]+[(p,0) for p in LTOP[1:-1]]+[(LTOP[-1],0),(CA,.0095),(CB,.0080),BON[1:-1],(BON[-1],.004),(T_(.958,.8380),.01),(T_(.9335,ZL),.008)]+[(p,0) for p in XAT[::-1]]+[(S_(xA(1.36),1.36),0)]+up(xA,yb,1.36,24)[::-1]
def g_w(p):
    x,y,z=p.T;g=np.full(len(p),W);g[(y<yb+.003)|((x>1.0)&(x<2.09)&(y<GB+.24)&(z>.9)&(np.hypot((x-1.53)/.60,(y-.72)/.475)<1.0)&(y<GB+.22)&~((y<GB+.004)&(x>2.05)))]=0;return g
K.add('body','wing',PAINT,skin(Cw,[loop(Cw,wing)],HEM,gap=g_w),True)
gutter(K,low,line(Cw,BON[1:][::-1]+[CB,CA],110),'bonnet');gutter(K,low,np.array([S_(x,GB) for x in np.linspace(2.05,2.25,12)]+[X_(z,GB) for z in np.linspace(.84,0,50)]),'bumper')
# ---------- bonnet ----------
Cq=Chart(low,'q',(1.05,.45),.9,(.2,1.7))
yf=1.2633
def mirz(L):return [np.array([p[0],p[1],-p[2]]) for p in L]
front=[X_(z,yf) for z in np.linspace(.710,-.710,17)]
bon=[(BON[-1],.012)]+[BON[1:-1][::-1]]+[(CB,.0100),(CA,.0085)]+[front]+[(mirz([CA])[0],.0085),(mirz([CB])[0],.0100)]+[mirz(BON[1:-1])]+[(mirz(BON[-1:])[0],.012)]+[[T_(1.036-.004*(1-(z/.838)**2),z) for z in np.linspace(-.80,.80,9)]]
K.add('hood','bonnet',PAINT,skin(Cq,[loop(Cq,bon)],roll(.0015,.014,5,.0045),gap=gapw(k=1.),cell=.03))
# ---------- header: the painted piece round grille and headlamps, down to the bumper cover ----------
Ch=Chart(low,'b',(1.75,1.08,0.),.62,(.15,1.3))
hz=[X_(z,GB) for z in(.84,.80,.72,.60,.40,.20,0,-.20,-.40,-.60,-.72,-.80,-.84)]
hd=[(S_(2.246,GB),.006),hz,(np.array(S_(2.246,GB))*[1,1,-1],.006),(X_(.8550,1.043)*[1,1,-1],.006)]+[(X_(-z,1.0420),0) for z in(.80,.72,.60)]+[(X_(-.4665,1.0420),.010),(X_(-.4665,yf),.0075),(X_(-GR,yf),.0075),(X_(-GR,GB0),.018)]+[(X_(z,GB0),0) for z in(-.3,-.15,0,.15,.3)]+[(X_(GR,GB0),.018),(X_(GR,yf),.0075),(X_(.4665,yf),.0075),(X_(.4665,1.0420),.010)]+[(X_(z,1.0420),0) for z in(.60,.72,.80)]+[(X_(.8550,1.043),.006)]
K.add('body','header',PAINT,skin(Ch,[loop(Ch,hd)],HEM,gap=W))
gutter(K,low,line(Cw,[X_(.8550,1.043),S_(2.246,GB)],8),'lampfoot')
# ---------- front bumper cover ----------
Cb=Chart(low,'b',(1.95,.86,0.),.5,(.1,1.3));yb1=.815
MARK=[(S_(x,y),.0052) for x,y in((2.1738,.8539),(2.2792,.8539),(2.2792,.8951),(2.1738,.8951))]       # side marker lamp
top_=[X_(z,GB) for z in(.84,.80,.72,.60,.40,.20,0,-.20,-.40,-.60,-.72,-.80,-.84)]
bot_=[X_(z,yb1-.012) for z in(-.84,-.78,-.70,-.55,-.3,0,.3,.55,.70,.78,.84)]
fb=[(S_(2.085,GB),.006),(S_(2.246,GB),0),top_,(S_(2.246,GB)*[1,1,-1],0),(S_(2.085,GB)*[1,1,-1],.006),(S_(2.085,yb1-.012)*[1,1,-1],.004),(S_(2.246,yb1-.012)*[1,1,-1],0),bot_,(S_(2.246,yb1-.012),0),(S_(2.085,yb1-.012),.004)]
K.add('body','bumper_front',PAINT,skin(Cb,[loop(Cb,fb),loop(Cb,MARK),loop(Cb,[(p*[1,1,-1],r) for p,r in MARK])],[HEM,roll(.0015,.012,4),roll(.0015,.012,4)],gap=[lambda p:np.where(p[:,1]>GB-.003,W,0),0,0]))
# its black lower part
Cf=Chart(bump_f,'b',(1.95,.70,0.),.5,(.1,1.3));Sf=lambda x,y:S_(x,y,bump_f);Xf=lambda z,y:X_(z,y,bump_f)
fbb=[(Sf(2.075,yb1),.005),(Sf(2.246,yb1),0),[Xf(z,yb1) for z in np.linspace(.84,-.84,19)],(Sf(2.246,yb1)*[1,1,-1],0),(Sf(2.075,yb1)*[1,1,-1],.005),(Sf(2.075,.628)*[1,1,-1],.01),(Sf(2.20,.628)*[1,1,-1],0),[Xf(z,.628-.022*ss(.84,.55,abs(z))) for z in np.linspace(-.84,.84,19)],(Sf(2.20,.628),0),(Sf(2.075,.628),.01)]
K.add('body','bumper_front_low','black trim',skin(Cf,[loop(Cf,fbb)],roll(.005,.024,6)))
# ---------- roof, cant rail and front pillar ----------
Cr=Chart(green,'o',(1.0,0.),1.0,(.3,1.5));DZ=.7060      # the roof's seam
rear_top=[Tg(-2.118-.0*abs(z),z) for z in np.linspace(DZ,-DZ,13)];front_top=[Tg(.128-.030*(z/DZ)**2,z) for z in np.linspace(-DZ,DZ,13)]
rl=[(Tg(-2.118,DZ),.004),rear_top[1:-1],(Tg(-2.118,-DZ),.004),(Tg(-1,-DZ),0),(Tg(.098,-DZ),.004),front_top[1:-1],(Tg(.098,DZ),.004),(Tg(-1,DZ),0)]
K.add('body','roof',PAINT,skin(Cr,[loop(Cr,rl)],roll(.003,.012,5),gap=.0025,cell=.035))
K.add('body','roof_strip','black trim',pull(line(Cr,[Tg(x,DZ) for x in(-2.115,-1.5,-1,-.5,0,.092)],120)-normal(green,line(Cr,[Tg(x,DZ) for x in(-2.115,-1.5,-1,-.5,0,.092)],120))*.0025,[(-.0024,-.01),(.0024,-.01),(.0024,-.001),(.0016,.0002),(0,.0006),(-.0016,.0002),(-.0024,-.001)],up=(0,1,0)),True)
Ca=Chart(green,'o',(1.25,.15),.75,(.2,1.2))
import p_glass_lines as W_
fc=W_.fdo;fc=fc[(fc[:,1]>1.70)&(fc[:,0]>.05)];fc=[Sg(x,y) for x,y in fc[fc[:,0].argsort()[::-1]]]          # along the door frame's rounded corner
apil=[(Tg(-1.93,DZ),.0085),(Tg(-.9,DZ),0),(Tg(.092,DZ),.006),[p for p,r in screen_edge()]+list(W_.screen_corner()),(np.array([.958,1.4005,.8385]),.004),(np.array([.930,1.4035,.8800]),.010),(Sg(xF(1.445),1.445),.07),(Sg(xF(1.6),1.6),0)]+[(p,0) for p in fc]+[(Sg(-.6,DT),0),(Sg(-1.93,DT),.0080)]
def g_a(p):x,y,z=p.T;return np.where(x<.55,W,W*ss(1.402,1.470,y))      # the gap runs out softly towards the pillar's foot: no step in its edge
Fa=lambda p:whole(p)
Ca=Chart(whole,'o',(1.20,.15),.75,(.15,1.2))
K.add('body','pillar_front',PAINT,skin(Ca,[loop(Ca,apil,step=.006)],HEM,gap=g_a),True)
# the corner between wing, door and the pillar's foot: a small panel a sheet's thickness lower, the foot stands on it
Ce=Chart(off(low,.0030),'y',t=(.9,2.4));K.add('body','scuttle_corner',PAINT,skin(Ce,[loop(Ce,[(T_(x,z),r) for x,z,r in((1.0300,.8050,.004),(1.0300,.8355,.003),(.9565,.8355,.004),(.9310,.8806,.006),(.8420,.8806,.003),(.8420,.8420,.003),(.9180,.8300,.010),(.9360,.7990,.008),(.9450,.7940,.004),(.9550,.8050,.004))],step=.006)],roll(.0015,.012,4),cell=.01),True)
gutter(K,green,np.concatenate([np.array([Sg(x,DT) for x in np.linspace(-1.95,.04,60)]),np.array(fc)[::-1],np.array([Sg(xF(y)-.003,y) for y in np.linspace(1.69,1.4060,30)])]),'frame')
# ---------- rear side with the rear pillar ----------
Cz=Chart(whole,'b',(-1.62,1.12,.10),.8,(.1,1.6));Sw=lambda x,y:S_(x,y,whole);Tw=lambda x,z:T_(x,z,whole)
ar=arch_mid(ARCH['rear']);ar=ar[ar[:,0].argsort()];ar=[p for p in ar if p[1]>1.03 and not(p[0]>-1.36 and p[1]<1.115)]
ledge=lambda x:min(ZL,Sg(x,1.418)[2]+.0110)      # the shoulder under the side window draws in towards the back, as the glass does
quart=[(Tw(-1.1240,ZL),.010)]+[(p,0) for p in XC]+[(S_(-1.05,1.145),.01)]+[[Sw(*p) for p in ar[::-1][::3]]]+[(Sw(ar[0][0]-.002,1.03),.01),(Sw(-2.14,1.036),0),(Sw(-2.30,1.044),0),(Sw(-2.352,1.0455),0),(B_(.84,1.0460),0),(B_(.80,1.0465),0),(B_(LI,1.0470),.012),(tl_row(LB,LI)[0],.004)]+[(p,0) for p in tl_row(LB,LI)[1:-1]]+[(tl_end(LB),.004)]+[(p,0) for p in tl_edge(LB,LT)[1:-1]]+[(tl_end(LT),.0028)]+[(p,0) for p in tl_row(LT,GZ)[1:-1][::-1]]+[(B_(GZ,LT),.004)]+[(p,0) for p in gate_edge()]+[(gate_corner(),.004)]+[(Tw(x,DZ),0) for x in np.linspace(-2.10,-1.945,16)]+[(Tw(-1.93,DZ),.0085),(Sw(-1.93,DT),.0080),(Sw(xQ(DT),DT),.028),(Sw(xQ(1.7),1.7),0),(Sw(xQ(1.47),1.47),.02),(Tw(-2.092,ledge(-2.085)),.008)]+[(Tw(x,ledge(x)),0) for x in np.linspace(-2.05,-1.50,9)]
FL=[(-2.137,1.181),(-1.963,1.325)]
fuel=S_loop(rrect(.176,.146,.026,(-2.050,1.253),step=.008,deg=7),whole)
def g_q(p):
    x,y,z=p.T;g=np.full(len(p),W);a=np.hypot((x+1.36)/.60,(y-.72)/.475)<1.0;g[(a&(x<-1.03))|((y<1.04)&(x>-2.33))]=0;return g
K.add('body','side_rear',PAINT,skin(Cz,[loop(Cz,quart),fuel],[HEM,HEM],gap=[g_q,.0015]));K.add('body','side_rear_left',PAINT,skin(Cz,[loop(Cz,quart)],[HEM],gap=[g_q]).mir())      # the filler is on the right side only
Czl=Chart(low,'z',t=(0,1.4));K.add('body','fuel_flap',PAINT,skin(Czl,[fuel],HEM,gap=.0015))
gutter(K,low,fuel,'fuel',close=True,both=False)
gutter(K,whole,np.array([Tw(-2.112,DZ),gate_corner()]+gate_edge()[::-1]+[B_(GZ,LT+.004)]),'gate')
# ---------- tailgate ----------
Ct=Chart(whole,**GK)
tgr=[(B_(LI,LT),.006),(B_(GZ,LT),.004)]+[(p,0) for p in gate_edge()]+[(gate_corner(),.004)]
tgl=[(p*[1,1,-1],r) for p,r in tgr[::-1]]
tg=[(B_(LI,1.0520),.012)]+tgr+[(p,0) for p in gate_top()[1:-1]]+tgl+[(B_(-LI,1.0520),.012)]
K.add('body','tailgate',PAINT,skin(Ct,[loop(Ct,tg),loop(Ct,RW),loop(Ct,PL)],[HEM,roll(.003,.012,5),dish_hem(.005,.030,.010,.008)],gap=[W,0,0],floor={2:True},cell=.03))
gutter(K,whole,np.array([B_(LI,y) for y in np.linspace(LB,1.052,12)]+[B_(z,1.0495) for z in np.linspace(LI-.01,-LI+.01,40)]+[B_(-LI,y) for y in np.linspace(1.052,LB,12)]),'gate2',both=False)
gutter(K,whole,np.array([Tw(-1.93,z) for z in np.linspace(DZ-.004,.7395,14)]),'rail',depth=.0062)
gutter(K,whole,np.array([Tg(-2.1195,z) for z in np.linspace(DZ,-DZ,30)]),'gate3',both=False,w=.03)
# ---------- rear bumper cover and the black lower corner ----------
Cc=Chart(bump_r,'b',(-1.88,.86,0.),.5,(.1,1.3));Sr=lambda x,y:S_(x,y,bump_r);Br=lambda z,y:B_(z,y,bump_r);Tr=lambda x,z:T_(x,z,bump_r,(.85,1.6))
dg=path([(-1.9420,.8280,0),(-2.1165,1.0060,0,.030),(-2.1205,yr,0)],step=.008,deg=4)[:,:2]        # the slanting joint in front of the bumper cover; its last bit turns upright, so that neither side ends in a splinter
rbt=[Tr(-2.396,z) for z in(.80,.72,.55,.3,0,-.3,-.55,-.72,-.80)]
rbb=[(Sr(-1.9420,.8280),.006)]+[(Sr(*p),0) for p in dg[1:-1]]+[(Sr(-2.1205,yr),.008),(Sr(-2.25,yr),0),(Sr(-2.33,yr),0)]+[(Sr(x,y),0) for x,y in((-2.350,1.0438),(-2.366,1.0433),(-2.379,1.0428),(-2.3885,1.0418))]+[(Tr(-2.3940,.8380),0)]
RM=[(Sr(-2.292,.918),.007),(Sr(-2.158,.918),.007),(Sr(-2.158,.961),.007),(Sr(-2.292,.961),.007)]       # side reflector
yl=.640
bb=rbb+[rbt]+[(p*[1,1,-1],r) for p,r in rbb[::-1]]+[(Sr(-1.9420,yl)*[1,1,-1],.01),(Sr(-2.20,yl)*[1,1,-1],0),[Br(z,yl) for z in np.linspace(-.80,.80,17)],(Sr(-2.20,yl),0),(Sr(-1.9420,yl),.01)]
K.add('body','bumper_rear','black trim',skin(Cc,[loop(Cc,bb),loop(Cc,RM),loop(Cc,[(p*[1,1,-1],r) for p,r in RM])],[roll(.005,.024,6),roll(.0015,.010,4),roll(.0015,.010,4)],gap=[lambda p:np.where((p[:,1]>.82)&(p[:,0]>-2.1212),W,0),0,0]))
Czr=Chart(bump_r,'z',t=(.4,1.3));clad('corner',[(Sr(-1.9420,.8280),.004),(Sr(-1.80,.8280),.004),(Sr(-1.80,yr),.004),(Sr(-2.1205,yr),.008)]+[(Sr(*p),0) for p in dg[1:-1][::-1]],Czr,gap=lambda p:np.where((p[:,1]<yr-.001)&(p[:,0]<-1.90),W,0))
gutter(K,bump_r,np.array([Sr(x,y) for x,y in dg[:-1]]),'corner')
if __name__=='__main__':K.save()
