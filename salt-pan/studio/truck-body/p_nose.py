"""THE NOSE: grille with honeycomb and badge, head lamps (chrome rings, patterned lenses, reflectors, bulbs), amber bar, side markers, radiator, steel bumper with winch, rope and hook, shackles, cube lamps."""
from lines import *
from lamps import *
K=Kit('nose')
A=lambda n,m,g,both=False,part='body':K.add(part,n,m,g,both)
HC=((1.75,1.08,0.),.62,(.15,1.3))
hc=lambda d=0,F=low:Chart(off(F,d),'b',*HC)
def Xoff(q,d,F=low):
    """points (z,y) seen from the front, d inside the skin"""
    return shoot(off(F,d),np.c_[np.zeros(len(q)),q[:,1],q[:,0]],A3(1,0,0),1.6,2.8)
def Xloop(q,d=0.):return Xoff(q,d)
# ---------- grille ----------
gq=rrect(2*.4335,.2030,.012,(0,1.1515),step=.012,deg=9);sl=[(1.1900,.0350),(1.1325,.0350),(1.0750,.0350)]
Cg=hc(.0005);holes=[Xloop(rrect(.800,h,.012,(0,y),step=.012,deg=9),.0005) for y,h in sl]
A('grille',PAINT,skin(Cg,[Xloop(gq,.0005)]+holes,[roll(.004,.030,6)]+[roll(.0035,.030,6)]*3,cell=.03))
# the black frame the grille sits in: satin plastic, 18 mm wide at the sides and 10 above and below, a hair proud of the paint, with a soft rounded edge
fo=rrect(2*(GR-.0012),GT0-GB0-.0030,.0165,(0,(GT0+GB0)/2-.0004),step=.012,deg=9);fi_=rrect(2*.4352,.2064,.0135,(0,1.1515),step=.012,deg=9)
A('grille_frame','frame black',skin(hc(-.0012),[Xloop(fo,-.0012),Xloop(fi_,-.0012)],[roll(.0024,.016,6),roll(.0030,.026,6)],cell=.03))
A('grille_seal','gap dark',skin(hc(.012),[Xloop(rrect(2*GR+.02,.2470,.016,(0,1.1515),step=.012,deg=9),.012),Xloop(rrect(2*.428,.196,.012,(0,1.1515),step=.012,deg=9),.012)],[(0.,0.,0.)],cell=.03))
for i,(y,h) in enumerate(sl):A(f'mesh{i}','black gloss',hexnet(rrect(.822,h+.016,.004,(0,y),step=1),.0112,.0019,.010,lambda q,d:Xoff(q,.019+d)))
# radiator and condenser behind it
fin=[]
A('radiator_core','radiator',[box(.03,.215,.92,.002,1).mv(2.215,1.150,0)]);rows=np.arange(1.052,1.252,.0092)
A('radiator_tubes','radiator fin',[box(.016,.0019,.90,.0008,1).mv(2.238,y,0) for y in rows])
zz=np.arange(-.45,.4505,.0016);zg=np.stack([zz,np.where(np.arange(len(zz))%2,.0036,-.0036)],1)
for y in rows[:-1]+.0046:
    V=np.concatenate([np.c_[0*zz+2.243,zg[:,1]+y,zz],np.c_[0*zz+2.231,zg[:,1]+y,zz]]);n=len(zz);i=np.arange(n-1);f=np.concatenate([np.stack([i,i+1,n+i+1],1),np.stack([i,n+i+1,n+i],1)]);fin.append(soft(Mesh(V,f),20))
fin=cat(fin);A('radiator_fins','radiator fin',fin)
A('radiator_frame','black steel',[box(.05,.018,.98,.003,2).mv(2.222,1.262-.004,0),box(.05,.018,.98,.003,2).mv(2.222,1.040,0)]+[box(.05,.22,.03,.003,2).mv(2.222,1.150,s*.475) for s in(1,-1)]+[box(.022,.20,.016,.002,1).mv(2.262,1.150,0)])
A('nose_dark','black trim',[box(.004,.225,1.70,.001,1).mv(2.183,1.150,0)])
# badge: an oval with a plain mountain
rim,fl,mk=badge();bp=Xoff(np.array([[0,1.1500]]),0.)[0];R=basis(normal(low,bp),(0,0,-1))
for n,m,g in(('rim','chrome',rim),('field','badge dark',fl),('mark','chrome',mk)):A('badge_'+n,m,g.tf(R,bp+R[:,2]*.0005))
A('badge_foot','black gloss',plate(ell(.066,.0225),.030,.002,2).tf(R,bp+R[:,2]*.002))
# ---------- head lamps ----------
HL=[(.5650,1.1850,2.3565,'far'),(.7150,1.1850,2.3515,'near')];RL=.0640
LQ=np.array(loop3(hc(0),loop(hc(0),LAMP))[0]);pl=ins(hc(.003).flat(LQ),.0092);bar=[(.500,1.0565),(.838,1.0565),(.838,1.0890),(.500,1.0890)]
BAR=rounded([(z,y,.0045) for z,y in bar],step=.010,deg=10)
hol=[Xoff(circle(RL+.0008,72,(z,y)),.003) for z,y,_,_ in HL]+[Xoff(ins(BAR,-.0036),.003)]
A('lamp_panel','black gloss',skin(hc(.003),[pl]+hol,[roll(.0025,.020,5),roll(.0012,.012,3),roll(.0012,.012,3),roll(.0012,.018,3)],cell=.025),True)
lq=loop(hc(0),LAMP);o=hc(.012).flat(hc(0).lift(lq));A('lamp_gap','gap dark',skin(hc(.012),[ins(o,-.006),ins(o,.016)],[(0.,0.,0.)],cell=.03),True)
# the frame round the lamp panel, thinner than the grille's, and the rubber bed the amber lens is pressed into
fq=hc(-.0008).flat(LQ);A('lamp_frame','frame black',skin(hc(-.0008),[ins(fq,.0014),ins(fq,.0080)],[roll(.0020,.014,5),roll(.0020,.016,5)],cell=.03),True)
A('amber_bed',RUB,skin(hc(.0012),[Xoff(ins(BAR,-.0050),.0012),Xoff(ins(BAR,.0006),.0012)],[roll(.0018,.0060,5),roll(.0014,.0080,4)],cell=.02),True)
Rs=.150;f0=lambda x,y:np.sqrt(np.maximum(Rs**2-x*x-y*y,1e-9))-Rs+.0060
def flutes(x,y):
    row=np.floor((y+.0530)/.0265);p=np.where(row==1,.0088,np.where(row==2,.0062,.0066));u=x/p-np.floor(x/p);b=1-(2*u-1)**2;v=(y+.0530)/.0265-row;e=np.minimum(1,np.minimum(v,1-v)/.05);return f0(x,y)-.0034-.0011*b*e*np.where(np.hypot(x,y)<.054,1,0)
def far_in(x,y):
    r=np.hypot(x,y);k=(r-.018)/.0072;w=k-np.floor(k);return f0(x,y)-.0034-np.where((r>.018)&(r<.054),.0007*(1-(2*w-1)**2),0)
def reflector(kind,n=160,m=30):
    f=.0200;r1=.0556;z0=-.0145-r1*r1/4/f;rin=.0125
    def h(x,y):
        r=np.hypot(x,y);a=np.arctan2(y,x);z=z0+r*r/4/f;k=(a/(2*np.pi)*(16 if kind=='far' else 22));u=2*(k-np.floor(k))-1;q=(r-rin)/(r1-rin)*(3 if kind=='far' else 1);v=2*(q-np.floor(q))-1;return z-.0011*(1-u*u)*(1-v*v if kind=='far' else 1)*np.clip((r-rin)/.012,0,1)
    a=np.arange(n)/n*2*np.pi;R=np.linspace(rin,r1,m+1);rr,aa=np.meshgrid(R,a,indexing='ij');x,y=rr*np.cos(aa),rr*np.sin(aa);V=np.stack([x,y,h(x,y)],-1).reshape(-1,3);i,j=np.meshgrid(np.arange(m),np.arange(n),indexing='ij');q=lambda i,j:(i*n+j%n).ravel();F=np.concatenate([np.stack([q(i,j),q(i+1,j),q(i+1,j+1)],1),np.stack([q(i,j),q(i+1,j+1),q(i,j+1)],1)]);return soft(Mesh(V,F),14),z0
for z,y,x,kind in HL:
    n0=un(A3(1,-.010,.030));R=basis(n0,(0,0,-1));p=A3(x,y,z);P=lambda g:cat(g if isinstance(g,list) else [g]).tf(R,p)
    A(f'lamp_{kind}_tube','black gloss',P(turned([(RL,-.095),(RL,-.0065),(RL-.0015,-.0050)],96)),True)
    A(f'lamp_{kind}_ring','chrome',P(turned([(RL+.0006,-.0075),(RL+.0010,-.0010,.0022),(RL-.0032,.0015,.0022),(RL-.0068,-.0030,.0020),(RL-.0076,-.0100,.0006),(RL-.0082,-.0150)],128,deg=9)),True)
    f_in=flutes if kind=='near' else far_in;o=disc(RL-.0072,f0,96,14);e=RL-.0072;cq=circle(e,96);i_=(sheet(cq,f_in,.00105,True) if kind=='near' else disc(e,f_in,96,56,True));zo=f0(e,0.);zi=f_in(np.array([e]),np.array([0.]))[0];ed=lathe([(e,zi),(e,zo)],96)
    A(f'lamp_{kind}_lens','lens clear',P([o,i_,ed]),True)
    rf,z0=reflector(kind);A(f'lamp_{kind}_reflector','reflector head',P(rf),True);A(f'lamp_{kind}_wall','black gloss',P(lathe([(RL-.0084,-.0145),(RL-.0084,-.0060)][::-1],64)),True)
    G=bulb(z0,shield=kind=='near');A(f'lamp_{kind}_socket','steel',P(G['steel']),True);A(f'lamp_{kind}_glass','bulb glass',P(G['glass']),True);A(f'lamp_{kind}_wire','bulb head',P(G['wire']),True)
    if 'shield' in G:A(f'lamp_{kind}_shield','chrome',P(G['shield']),True)
# amber bar under the head lamps
bp_=[Xoff(np.array([[z,1.0728]]),.026)[0] for z in(.585,.755)]
flat_lamp(K,lambda F:Chart(F,'b',*HC),Xoff(BAR,0.),-.0012,low,'lens amber','reflector','amber_bar',[(p,(0,0,1) if i else (0,0,-1)) for i,p in enumerate(bp_)],'bulb amber',depth=.026)
# side markers
MQ=rounded([(2.1748,.8549,.0045),(2.2782,.8549,.0045),(2.2782,.8941,.0045),(2.1748,.8941,.0045)],step=.01,deg=10)
flat_lamp(K,lambda F:Chart(F,'z',t=(.1,1.3)),S_loop(MQ),-.0010,low,'lens amber','reflector','marker_front',[(S_(2.226,.8745)-A3(0,0,.024),(1,0,0))],'bulb amber',axis=0,depth=.022)
mb=Chart(off(low,.0016),'z',t=(.1,1.3));A('marker_bed',RUB,skin(mb,[mb.flat(onto(mb.F,S_loop(ins(MQ,-.0060)))),mb.flat(onto(mb.F,S_loop(ins(MQ,.0004))))],[roll(.0008,.0040,3),roll(.0008,.0060,3)],cell=.02),True)      # the rubber it sits in

# ---------- steel bumper ----------
BS='black steel'
# the middle: a 6 mm sheet folded over 6 mm, 10 mm clear of the painted cover; a thicker plate closes it at either end
sec=[(2.4720,.9100),(2.5900,.9100),(2.6170,.8840),(2.6170,.7200),(2.5900,.6930),(2.4800,.6930)]
sm=[(2.4820,.8000),(2.6170,.8000),(2.6170,.7200),(2.5900,.6930),(2.4800,.6930)];ZA,ZB=.2790,-.3110      # between these two the plate is cut low: the winch sits there
A('bumper_main',BS,[along_z(fold(sec,.0036,.006,deg=9),ZA,.612),along_z(fold(sec,.0036,.006,deg=9),-.612,ZB),along_z(fold(sm,.0036,.006,deg=9),ZB,ZA)])
ch_=rounded([(x,y,.004) for x,y in [(2.4720,.9120),(2.5890,.9120),(2.6190,.8830),(2.6190,.8040),(2.4720,.8040)]],step=.03);A('bumper_cheek_in',BS,[plate(ch_,.006,.0012,3).tf(np.eye(3),(0,0,z)) for z in(ZA+.003,ZB+.003)])
A('fairlead_plate',BS,plate([rrect(.270,.090,.010,step=.03),slot(.118,.034,deg=6)],.006,.0012,3).tf(basis((1,0,0),(0,0,-1)),(2.6205,.8420,0)))
A('bumper_cheek',BS,plate(rounded([(x,y,.005) for x,y in [(2.4700,.9340),(2.5700,.9340),(2.5960,.9180),(2.6250,.8890),(2.6250,.7160),(2.5940,.6850),(2.4700,.6850)]],step=.03),.006,.0014,3).tf(np.eye(3),(0,0,.6185)),True)
_c=rounded([(a,b,.0036) for a,b in sec],close=False,step=.006,deg=9);_d=un(np.gradient(_c,axis=0));_n=np.stack([_d[:,1],-_d[:,0]],1);_n=_n if ((_c-[2.53,.80])*_n).sum()>0 else -_n;_o=_c+_n*.0030;_k=_o[:,0]>2.4745;_o,_n=_o[_k],_n[_k]
A('bumper_weld',BS,seam(np.c_[_o,np.full(len(_o),.6125)],np.tile(A3(0,0,-1),(len(_o),1)),np.c_[_n,np.zeros(len(_o))],.0062,.0027,w2=.0040),True)
# the side boxes, swept back, their inner end cut to the cheek's angle and welded all round, their back a finger's breadth off the painted cover all along
sw=rounded([(.0430,-.0750,.006),(.0430,.0700,.006),(.0330,.0800,.006),(-.0380,.0800,.006),(-.0420,.0760,.006),(-.0420,-.0810,.006),(-.0380,-.0850,.006),(.0330,-.0850,.006)],step=1,deg=10)
WP=np.array([(2.5030,.842,.6000),(2.4720,.842,.7050),(2.3230,.842,.9300)]);wp=path([tuple(WP[0]),tuple(WP[1])+(.10,),tuple(WP[2])],step=.012,deg=3);t_,a_,b_=frames(wp,(0,1,0));sg=np.sign((a_@A3(1,0,0)).mean())
BL_=np.array([(2.4660,.590),(2.4640,.6185),(2.4585,.7120),(2.2947,.9115),(2.2460,.9710)])          # the box's back: two flat walls, about 10 mm clear of the cover (z over x)
def back(p,b):
    q=np.linspace(.004,.10,400);w=p[None]+b[None]*q[:,None];k=np.flatnonzero(w[:,0]<np.interp(w[:,2],BL_[:,1],BL_[:,0]));return q[k[0]] if len(k) else .042
bk_=np.array([back(p,-a*sg) for p,a in zip(wp,a_)]);bk_=np.convolve(np.pad(bk_,1,'edge'),[.25,.5,.25],'valid');SW=np.array([np.c_[np.where(sw[:,0]<0,sw[:,0]*b/.042,sw[:,0])*sg,sw[:,1]] for b in bk_]);SW=SW if sg>0 else SW[:,::-1]
bx=pull(wp,SW,up=(0,1,0),cap=False);k_=SW.shape[1];Vb=bx.V.reshape(len(wp),k_,3);i0=int(np.flatnonzero(Vb[:,:,2].min(1)>.6225)[0]);tt_=un(wp[i0]-wp[0]);E0=Vb[i0]+tt_*((.6185-Vb[i0][:,2])/tt_[2])[:,None];bx=grid(np.concatenate([E0[None],Vb[i0:]]),closev=True);f=bx.F;c_=np.repeat(np.concatenate([E0.mean(0)[None],wp[i0:]]),k_,0);fn=np.cross(bx.V[f[:,1]]-bx.V[f[:,0]],bx.V[f[:,2]]-bx.V[f[:,0]]);bx=bx if (fn*(bx.V[f[:,0]]-c_[f[:,0]])).sum()>0 else bx.flip();A('bumper_wing',BS,bx,True)
ez=E0-E0.mean(0);on=un(np.stack([np.roll(E0,-1,0)[:,1]-np.roll(E0,1,0)[:,1],-(np.roll(E0,-1,0)[:,0]-np.roll(E0,1,0)[:,0]),0*ez[:,0]],1));on=on if (on*ez).sum()>0 else -on;A('bumper_wingseam',BS,seam(E0,np.tile(tt_,(k_,1)),on,.0062,.0027,close=True),True)
e_t=un(WP[2]-WP[1]);Re=np.stack([np.cross(A3(0,1,0),e_t),A3(0,1,0),e_t],1);sg2=np.sign(Re[0,0]);sl_=np.c_[np.where(sw[:,0]<0,sw[:,0]*bk_[-1]/.042,sw[:,0])*sg2,sw[:,1]];A('bumper_lid',BS,plate(ins(ccw(sl_),.0045),.005,.0012,3).tf(Re,WP[2]+e_t*.0040),True)
q=ccw(ins(ccw(sl_),.0040));qn=un(np.stack([np.roll(q,-1,0)[:,1]-np.roll(q,1,0)[:,1],-(np.roll(q,-1,0)[:,0]-np.roll(q,1,0)[:,0])],1));A('bumper_wingweld',BS,seam((np.c_[q,np.zeros(len(q))])@Re.T+WP[2]+e_t*.0002,np.c_[qn,np.zeros(len(q))]@Re.T,np.tile(e_t,(len(q),1)),.0046,.0024,close=True),True)
# a gusset under each box carries it from the cheek, a rubber foot keeps it off the cover
gu=[(.6185,.7560),(.6185,.6960),(.6340,.6960),(.7450,.7400),(.7450,.7560)];A('bumper_gusset',BS,plate(rounded([(a,b,r_) for (a,b),r_ in zip(gu,(.001,.002,.010,.010,.002))],step=.02),.006,.0012,3).tf(np.array([[0,0,1],[0,1,0],[-1.,0,0]])@np.diag([-1.,1,1]) if False else np.stack([A3(0,0,1),A3(0,1,0),A3(-1,0,0)],1),(2.5060,0,0)),True)
A('bumper_gussetweld',BS,[seam(np.array([[2.5060+d,y,.6187] for y in np.linspace(.700,.750,12)]),A3(0,0,1),A3(e,0,0),.0052,.0025) for d,e in((0,-1),(.006,1))],True)
yb_f=.7750;pf_=X_(.760,yb_f,bump_f);nf_=normal(bump_f,pf_);A('bumper_foot','rubber',turned([(0,-.004),(.0240,-.004),(.0240,.0085,.002),(.0150,.0120,.002),(0,.0120)],36).tf(basis(nf_),pf_),True)
# what holds the bumper: two plates from the frame's end through the black lower cover, with a rubber collar round them, welded behind the face
for x in(.3950,.4450):A(f'bumper_arm{x:.3f}',BS,plate([rounded([(2.340,.690,.004),(2.470,.690,.02),(2.6120,.712,.004),(2.6120,.800,.006),(2.540,.800,.03),(2.470,.748,.03),(2.340,.748,.004)],step=.03),circle(.0068,24,(2.500,.735))],.008,.0012,3).mv(0,0,x),True)
A('bumper_collar','rubber',plate([rrect(.112,.094,.016,(-.4160,.719),deg=8),rrect(.076,.066,.008,(-.4160,.719),deg=8)],.010,.0030,5).tf(np.stack([A3(0,0,-1),A3(0,1,0),A3(1,0,0)],1),(2.4675,0,0)),True);A('bumper_collar_dark','gap dark',plate(rrect(.080,.070,.008,(-.4160,.719)),.002,.0004,1).tf(np.stack([A3(0,0,-1),A3(0,1,0),A3(1,0,0)],1),(2.4640,0,0)),True)
A('bumper_armbolts','zinc',[tube(np.array([[2.500,.735,.380],[2.500,.735,.452]]),.0060,16),bolts([[2.500,.735,.4452]],(0,0,1),.012),put(cat([bolt(.012,'nut')]),(2.500,.735,.3868),(0,0,-1))],True)
A('bumper_bolts','zinc',bolts([[2.6202,y,z] for y in(.7380,.8660) for z in(.30,.55)],(1,0,0),.0105,'button'),True)
# recovery points: a thick lug through the face, a shackle in it
A('lug',BS,plate([rounded([(2.590,.704,.004),(2.6300,.704,.012),(2.6720,.722,.021),(2.6720,.760,.021),(2.6300,.780,.012),(2.590,.780,.004)],step=.02),circle(.0125,32,(2.6500,.7420))],.022,.0025,4).mv(0,0,.431),True)
q=rrect(.0225,.0765,.002);A('lug_weld',BS,weld(np.c_[np.full(len(q)+1,2.6215),np.r_[q,q[:1]][:,1]+.742,np.r_[q,q[:1]][:,0]+.420],.007,.0035),True)
sb,sp=shackle();c,s_=math.cos(.30),math.sin(.30);Rk=np.array([[c,-s_,0],[s_,c,0],[0,0,1.]])
for sd in(1,-1):
    k=.05*sd;c,s_=math.cos(.34+k),math.sin(.34+k);Rk=np.array([[c,-s_,0],[s_,c,0],[0,0,1.]]);A(f'shackle{sd}','shackle',sb.tf(Rk,(2.650,.742,.420*sd)));A(f'shacklepin{sd}','zinc',sp.tf(Rk,(2.650,.742,.420*sd)))
# ---------- winch ----------
wx,wy=2.5520,.9020
drum=lathe(rounded([(.030,-.156),(.030,.156)],close=False,step=1),48).tf(None,(wx,wy,0));A('winch_drum','steel',drum)
A('winch_flange',BS,[turned([(.020,-.004),(.0820,-.004,.002),(.0820,.004,.002),(.020,.004)],96).mv(wx,wy,s*.1600) for s in(1,-1)])
RR=.0049
def lay(r,z0,z1,a0):
    n=abs(z1-z0)/(2.06*RR);t=np.linspace(0,1,int(n*2*np.pi*r/.0044));a=a0+np.sign(z1-z0)*t*n*2*np.pi*1.;return np.stack([wx+r*np.cos(a),wy+r*np.sin(a),z0+(z1-z0)*t],1)
L1=lay(.0550,-.1500,.1500,0.);L2=lay(.0550+1.78*RR,.148,-.1465,.5);A('winch_rope','rope',[rope_twist(L1[::2],RR*1.02,3,5,5.),rope_twist(L2,RR*1.02,3,7,5.)])
off0=path([(wx+.0560,wy-.0150,.030),(2.6200,.8450,.012),(2.6330,.8405,.006,.02),(2.6560,.8300,.003,.012),(2.6640,.8060,.002)],r=.02,step=.003);A('winch_tail','rope',rope_twist(off0,RR*1.02,3,8,5.))
A('winch_gear',BS,[box(.148,.146,.092,.012,6).mv(wx,wy,.2110),turned([(0,0),(.0560,0,.004),(.0560,.012,.004),(.0300,.016,.003),(0,.016)][::-1] if False else [(.0600,0),(.0600,.010,.004),(.0300,.0135,.003),(.0300,.0165,.002),(0,.0165)],64).mv(wx,wy,.2570)]+[box(.150,.0045,.0060,.0015,2).mv(wx,wy+y,.2560) for y in(-.050,.050) if False])
A('winch_bolts','zinc',bolts([[wx+.064*sx,wy+.063*sy,.2570] for sx in(1,-1) for sy in(1,-1)],(0,0,1),.0065,'cap',False))
A('winch_lever','hook red',[turned([(.0090,0),(.0090,.012,.002),(0,.012)],24).tf(basis((0,1,0)),(wx,wy+.0725,.211)),put(box(.012,.048,.007,.003,4),(wx+.016,wy+.0860,.211),(0,1,0),(0,0,1))])
A('winch_motor',BS,[turned([(.0300,-.012),(.0620,-.012,.003),(.0620,.118,.007),(.0480,.126,.005),(0,.126)],72).tf(basis((0,0,-1)),(wx,wy,-.1650)),turned([(.0640,-.010),(.0655,-.010,.001),(.0655,.010,.001),(.0640,.010)],72).tf(basis((0,0,-1)),(wx,wy,-.2050)),turned([(.0640,-.010),(.0655,-.010,.001),(.0655,.010,.001),(.0640,.010)],72).tf(basis((0,0,-1)),(wx,wy,-.2650))]+[tube(np.array([[wx+.062*math.cos(a),wy+.062*math.sin(a),-.180],[wx+.062*math.cos(a),wy+.062*math.sin(a),-.282]]),.0028,12) for a in(.8,2.35,3.93,5.5)])
A('winch_posts','zinc',[put(turned([(.0100,0),(.0100,.004,.001),(.0040,.004),(.0040,.016,.0008),(0,.016)],20),(wx+.030*dx,wy+.0600,-.240-.022*i),(dx*.35,1,0)) for i,dx in((0,1),(1,-1),(2,1))])
cab=[path([(wx+.030*dx+.006*dx,wy+.074,-.240-.022*i),(wx+.030*dx,wy+.086,-.240-.022*i,.012),(wx-.050,wy+.080,-.262-.012*i,.025),(wx-.0790,wy+.045,-.262-.012*i,.025),(wx-.0850,wy-.040,-.262-.012*i,.03),(wx-.0850,wy-.150,-.262-.012*i,.03),(wx-.140,wy-.170,-.262-.012*i)],step=.01,deg=8) for i,dx in((0,1),(1,-1),(2,1))]
A('winch_cable','rubber',[tube(cab[0],.0052,14),tube(cab[2],.0052,14)]);A('winch_cable2','hook red',tube(cab[1],.0052,14))
A('winch_feet',BS,[box(.110,.022,.018,.003,3).mv(wx-.004,.8130,z) for z in(.185,-.186)])
# the fairlead: a polished block with a rounded mouth
A('fairlead','aluminium',plate([rrect(.222,.072,.0135,step=.02,deg=6),slot(.116,.031,deg=6)],.022,.0065,7,rb=.0015).tf(basis((1,0,0),(0,0,-1)),(2.6430,.8420,0)))
A('fairlead_bolts','zinc',bolts([[2.6430,.842,z] for z in(-.0850,.0850)],(1,0,0),.0110,'hex'))
def hook(s=1.):
    """a forged clevis hook with a tongue, hanging along -y, open towards +x"""
    a=np.linspace(np.pi*.5,-np.pi*1.12,60);c=np.stack([.0*a-.002+.0195*np.cos(a+np.pi)*-1,-.052+.0195*np.sin(a)],1);P=np.concatenate([[(-.0005,.0),(-.0005,-.012),(-.0010,-.022)],np.stack([-.0195*np.cos(a-np.pi*.0)*1.0,-.0505+.0195*np.sin(a)],1)[4:]]);return P
hk=[(0,.004),(0,-.012),(-.0030,-.024),(-.0130,-.034),(-.0205,-.047),(-.0195,-.063),(-.0080,-.0750),(.0080,-.0745),(.0185,-.063),(.0205,-.0510),(.0225,-.0440)];HP=curve(np.array([(x,y,0) for x,y in hk]),70);sc=np.interp(np.linspace(0,1,70),[0,.12,.3,.55,.75,.92,1],[.0062,.0058,.0072,.0098,.0078,.0056,.0030]);H=[pull(HP,rounded([(-.85,-1,.5),(.85,-1,.5),(.85,1,.5),(-.85,1,.5)],step=1,deg=12),up=(0,0,1),scale=sc),turned([(.0070,-.0120),(.0125,-.0120,.003),(.0125,.0120,.003),(.0070,.0120)],32).mv(0,.0100,0)]
lat=plate(rounded([(-.004,-.020,.002),(.004,-.018,.002),(.0225,-.0430,.002),(.0170,-.0455,.002)],step=.01),.010,.001,2).mv(0,0,.005);pinh=turned([(0,-.018),(.0068,-.018,.0015),(.0068,-.014),(.0048,-.014),(.0048,.0160),(0,.0160)],24).mv(0,.0100,0)
ch,sh=math.cos(.10),math.sin(.10);Rh=np.array([[ch,-sh,0],[sh,ch,0],[0,0,1.]])@np.array([[math.cos(.5),0,math.sin(.5)],[0,1,0],[-math.sin(.5),0,math.cos(.5)]]);hp=(2.6700,.7950,.002)
A('hook','hook red',cat(H).tf(Rh,hp));A('hook_tongue','zinc',[lat.tf(Rh,hp),pinh.tf(Rh,hp)]);th=curve(np.array([(2.6640,.8100,.002),(2.6700,.8010,.002)]),6);A('hook_eye','zinc',turned([(.0050,-.0075),(.0095,-.0075,.002),(.0078,0),(.0095,.0075,.002),(.0050,.0075)],32).tf(Rh,(hp[0],hp[1]+.0100,hp[2])))
A('hook_splice','rubber',tube(off0[-9:-1],.0072,20,edge=.002))
# ---------- cube lamps on the bumper ----------
CL=cube_lamp()
def place(G,name,R,p,both=False,part='body'):
    for m,g in G.items():A(f'{name}_{m.replace(" ","_")}',m,(cat(g) if isinstance(g,list) else g).tf(R,p),both,part)
place({m:cat(g).tf(None,(0,0,0),.84) for m,g in CL.items()},'cube',basis((1,-.03,.05),(0,0,-1)),(2.5880,.9640,.600),True)
A('cube_bracket',BS,[ribbon(path([(2.552,.9640,.6485),(2.552,.9210,.6485,.006),(2.552,.9210,.5515,.006),(2.552,.9640,.5515)],step=.01,deg=10),.030,.0040,(1,0,0)),box(.112,.0060,.235,.002,2).mv(2.5290,.9160,.4870)],True)
A('cube_bolts','zinc',[bolts([[2.552,.9640,.6507]],(0,0,1),.007),bolts([[2.552,.9640,.5493]],(0,0,-1),.007),bolts([[2.552,.9232,.600]],(0,1,0),.008),bolts([[x,.9191,z] for x in(2.490,) for z in(.4000,.500)],(0,1,0),.0085)],True)
A('cube_wire','rubber',tube(path([(2.530,.930,.600),(2.500,.922,.590,.015),(2.484,.9225,.560,.010),(2.4655,.9190,.540,.008),(2.4655,.800,.520,.02),(2.4720,.700,.505)],step=.008,deg=10),.0035,10),True)
# inside of the bonnet
A('bonnet_inner','primer',skin(Chart(off(low,.022),'q',(1.05,.45),.9,(.2,1.7)),[loop(Chart(low,'q',(1.05,.45),.9,(.2,1.7)),[(T_(1.06,.80),.02),(T_(2.20,.74),.02),(X_(.70,1.275),.02),(X_(-.70,1.275),.02),(T_(2.20,-.74),.02),(T_(1.06,-.80),.02)])],[(0.,0.,0.)],cell=.06,tol=4).flip(),part='hood')
if __name__=='__main__':K.save()
