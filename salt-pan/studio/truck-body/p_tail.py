"""THE TAIL: lamps round the corner, number plate with its lights, badge, wiper, spoiler with the third brake lamp, steel bumper with towing hitch and shackles."""
from lines import *
from lamps import *
K=Kit('tail')
A=lambda n,m,g,both=False,part='body':K.add(part,n,m,g,both)
TC=((-1.95,1.28,.52),.40,(.05,1.1));tc=lambda F:Chart(F,'b',*TC);bc=lambda F:Chart(F,'x',t=(1.0,2.9),sg=-1)
def region(y0,y1,z0=LI,r=.004):
    """the outline between two heights: (points, corner radius)"""
    a,b,e=tl_row(y0,z0),tl_row(y1,z0),tl_edge(y0,y1);return [(a[0],r)]+[(p,0) for p in a[1:-1]]+[(a[-1],r)]+[(p,0) for p in e[1:-1]]+[(b[-1],r*.7)]+[(p,0) for p in b[1:-1][::-1]]+[(b[0],r)]
C0=tc(whole);full=ccw(loop(C0,region(LB,LT-.0005)))
sect=dict(top=(1.2720,1.4030),mid=(1.2245,1.2690),low=(1.1610,1.2215));H=[]
hole={}
for n,(a,b) in sect.items():
    if n=='low':
        q1=ccw(loop(C0,[(B_(.6735,a),.004),(B_(.7780,a),.004),(B_(.7780,b),.004),(B_(.6735,b),.004)]));q2=ccw(loop(C0,region(a,b,.7810)))
        hole['rev']=q1;hole['refl']=q2
    else:hole[n]=ccw(loop(C0,region(a,b,.6735)))
def clean(q,o,d):
    """takes out the little loops a line makes where it runs d inside a corner that is tighter than d"""
    a=o;b=np.roll(o,-1,0)-a;w=q[:,None]-a;t=np.clip((w*b).sum(2)/(b*b).sum(1),0,1);return q[np.linalg.norm(w-b*t[...,None],axis=2).min(1)>d*.985]
def blunt(q,L=.024):
    """the sharp front end of the lamp becomes a round one: an arc that begins L before the point"""
    i=C0.lift(q)[:,0].argmax();q=np.roll(q,len(q)//2-i,0);i=len(q)//2;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]-0;s-=s[i];g=lambda t:np.array([np.interp(t,s,q[:,k]) for k in(0,1)]);a,b,da,db=g(-L),g(L),un(g(-L)-g(-L-.004)),un(g(L)-g(L+.004))
    k=np.linalg.solve(np.stack([da,-db],1),b-a);p=a+da*k[0];m=min(k);a,b=p-da*m,p-db*m;h=np.linalg.norm(b-a)/2;u=un((a+b)/2-p);c=math.sqrt(m*m-h*h);C=p+u*(m*m/c);r=np.linalg.norm(a-C);v0,v1=a-C,b-C;an=math.acos(np.clip(v0@v1/r/r,-1,1));w=np.linspace(0,1,16)[:,None];arc=C+(np.sin((1-w)*an)*v0+np.sin(w*an)*v1)/math.sin(an)
    return np.r_[q[s<-L-.0005],arc,q[s>L+.0005]]
fr=clean(ins(full,.0050),full,.0050);
def clip(q):
    """a section stays inside the frame"""
    o=~inside(q,fr);q=q.copy()
    if o.any():
        a=fr;b=np.roll(fr,-1,0);e=b-a
        for i in np.flatnonzero(o):t=np.clip(((q[i]-a)*e).sum(1)/(e*e).sum(1),0,1);c=a+e*t[:,None];q[i]=c[((q[i]-c)**2).sum(1).argmin()]
        d=np.linalg.norm(np.roll(q,-1,0)-q,axis=1);q=q[d>2e-4]
    return q
hole={k:clip(q) for k,q in hole.items()};hole['top']=ccw(blunt(hole['top']))
A('tail_frame','black gloss',skin(tc(off(whole,-.0005)),[ccw(blunt(clean(ins(full,.0014),full,.0014),.013))]+[ins(q,-.0003) for q in hole.values()],[roll(.0025,.016,5)]+[roll(.0010,.012,3)]*4,cell=.02),True)
A('tail_gap',RUB,skin(tc(off(whole,.0055)),[ins(full,-.0037),clean(ins(full,.008),full,.008)],[(0.,0.,0.)],cell=.03),True)
_t=ins(full,-.0037);_c=tc(off(whole,.0056));_t=_t[_c.lift(_t)[:,0]>-2.198];A('tail_tip',RUB,skin(_c,[_t],[(0.,0.,0.)],cell=.01),True)      # closes the sharp corner at the lamp's front end
bk=lambda z,y,d=.026:B_(z,y)+A3(d,0,0)
def lamp(n,mat_,bulbs,bm,**k):flat_lamp(K,tc,C0.lift(ins(hole[n],.0009)),-.0016,whole,mat_,'reflector' if n!='refl' else 'reflector red','tail_'+n,bulbs,bm,cell=.012,**k)
lamp('top','lens red',[(bk(.725,1.335,.034),(-1,0,0)),(bk(.810,1.335,.036),(-1,0,0))],'bulb tail',ribs=.0075,axis=1,depth=.036,bs=1.15)
lamp('mid','lens amber',[(bk(.745,1.2468,.026),(0,0,1))],'bulb amber',ribs=.0055,axis=2,depth=.026)
lamp('rev','lens clear',[(bk(.715,1.1912,.028),(0,0,1))],'bulb reverse',ribs=.0055,axis=2,depth=.028)
# the lowest outer field is a cat's eye: small pyramids behind red
q=hole['refl'];flat_lamp(K,tc,C0.lift(ins(q,.0009)),-.0016,whole,'lens red','reflector red','tail_refl',[],None,ribs=0,depth=.004,cell=.012)
# side reflector in the black corner
RM=rounded([(-2.2920,.9180,.0065),(-2.1580,.9180,.0065),(-2.1580,.9610,.0065),(-2.2920,.9610,.0065)],step=.01,deg=10);flat_lamp(K,lambda F:Chart(F,'z',t=(.1,1.3)),S_loop(RM,bump_r),-.0008,bump_r,'lens red','reflector','marker_rear',[(S_(-2.225,.9395,bump_r)-A3(0,0,.022),(1,0,0))],'bulb tail',axis=0,depth=.021)
# ---------- badge, plate, handle, wiper ----------
rim,fl,mk=badge();sc=.88;bp=B_(0,1.3470);R=basis(normal(whole,bp),(0,0,1))
for n,m,g in(('rim','chrome',rim),('field','badge dark',fl),('mark','chrome',mk)):A('tailbadge_'+n,m,g.tf(R,bp-R[:,2]*.0030,sc))
pf=B_(0,1.157);nn=normal(whole,B_(0,1.19));Rp=basis(nn,(0,0,1));pc=B_(0,1.1620)-nn*.0215
def number_plate(w=.440,h=.100):
    q=rrect(w,h,.010,deg=9);t=letters('NOIZY',.066,.0016,.0006,space=1.18,width=.92);b=plate([rrect(w-.006,h-.006,.0085,deg=9),rrect(w-.012,h-.012,.0060,deg=9)],.0012,.0005,2,back=False)
    return dict(white=plate(q,.0016,.0005,2),ink=[t,b.mv(0,0,.0012)])
N_=number_plate();A('plate_white','plate white',N_['white'].tf(Rp,pc+nn*.0030));A('plate_ink','plate ink',cat(N_['ink']).tf(Rp,pc+nn*.0030));A('plate_frame','black trim',plate([rrect(.452,.112,.013,deg=9),rrect(.434,.094,.008,deg=9)],.010,.0016,3).tf(Rp,pc+nn*.0062))
A('plate_screws','zinc',bolts([Rp@np.array([x,.0400,.0032])+pc for x in(-.155,.155)],nn,.0050,'screw',True))
for s_ in(1,-1):
    p=B_(.095*s_,1.2700)+A3(.012,0,0);R2=basis((0,-1,0),(0,0,1));A(f'platelamp{s_}','black trim',[box(.062,.030,.014,.004,4).tf(basis((0,1,0),(0,0,1)),p+A3(0,.002,0))]);A(f'platelamp_lens{s_}','lens clear',[box(.044,.018,.006,.0025,4).tf(basis((0,1,0),(0,0,1)),p+A3(0,-.0070,0))]);A(f'platelamp_bulb{s_}','bulb plate',[box(.026,.006,.003,.0014,3).tf(basis((0,1,0),(0,0,1)),p+A3(0,-.0062,0))])
hb=B_(0,1.2620)+A3(.008,0,0);A('gate_handle','black trim',[pull(np.array([[hb[0]-.004,hb[1]+.004,z] for z in np.linspace(-.052,.052,20)]),rounded([(-.011,-.007,.003),(.011,-.007,.004),(.011,.008,.004),(-.011,.008,.003)],step=1,deg=12),up=(0,1,0))])
# wiper on the rear window
wp0=B_(-.180,1.4560);wn=normal(whole,wp0);Rw=basis(wn,(0,0,1));A('rwiper_foot','black satin',[turned([(.0230,-.002),(.0230,.006,.003),(.0160,.012,.003),(.0145,.026,.004),(0,.0275)],40).tf(Rw,wp0)])
ws=lambda z,y,h:B_(z,y)+normal(whole,B_(z,y))*h
arm=np.array([ws(-.180,1.456,.018),ws(-.150,1.468,.022),ws(-.090,1.492,.020),ws(.020,1.516,.017),ws(.075,1.522,.015)]);A('rwiper_arm','black satin',pull(curve(arm,50),rounded([(-.0075,-.003,.0015),(.0075,-.003,.0015),(.0055,.0040,.0025),(-.0055,.0040,.0025)],step=1,deg=15),up=wn,scale=np.linspace(1.15,.62,50)))
bl=np.array([ws(z,1.5190+.010*(1-((z-.075)/.21)**2)*0+.0,.0118) for z in np.linspace(-.135,.285,40)]);A('rwiper_blade','black satin',pull(bl,rounded([(-.0050,0,.001),(.0050,0,.001),(.0030,.0060,.0015),(-.0030,.0060,.0015)],step=1,deg=20),up=wn));A('rwiper_rubber','rubber',pull(bl,np.array([(-.0032,-.0004),(-.0032,-.0024),(-.0008,-.0034),(-.0005,-.0118+.0040),(.0005,-.0118+.0040),(.0008,-.0034),(.0032,-.0024),(.0032,-.0004)]),up=wn))
# ---------- spoiler and third brake lamp ----------
zz=np.linspace(-.680,.680,61);P=np.stack([-2.122+.010*(zz/.68)**2,2.0295-.0125*.94-.0735*zz**2+.0085*0,zz],1)
S=[(.0600,.0015,.001),(.0300,.0098,.05),(-.0100,.0128,.05),(-.0640,.0085,.0035),(-.0660,-.0120,.0035),(-.0560,-.0170,.004),(-.0300,-.0150,.006),(-.0280,.0000,.004),(.0300,.0010,.01)];q=rounded(S,step=.012,deg=10);e=np.clip((.680-np.abs(zz))/.012,0,1);sc=np.stack([.93+.07*np.sqrt(1-(1-e)**2),.55+.45*np.sqrt(1-(1-e)**2)],1)
zz2=np.concatenate([-.680+.012*(1-np.cos(np.linspace(0,np.pi/2,8))),np.linspace(-.66,.66,61),.680-.012*(1-np.cos(np.linspace(np.pi/2,0,8)))]);P=np.stack([-2.122+.010*(zz2/.68)**2,2.0168-.080*zz2**2,zz2],1);e=np.clip((.680-np.abs(zz2))/.012,0,1);sc=np.stack([.94+.06*np.sqrt(1-(1-e)**2),.50+.50*np.sqrt(1-(1-e)**2)],1);n=len(P);t=np.tile(A3(0,0,1),(n,1))
A('spoiler',PAINT,pull(P,q,fr=(t,np.tile(A3(1,0,0),(n,1)),np.tile(A3(0,1,0),(n,1))),scale=sc))
# the tailgate's hinges: a leaf bolted to the roof, the knuckle just in front of the spoiler
for z in(.470,-.470):
    p=A3(-2.0400,float(roof(np.array(-2.0400),np.array(z))),z);n=normal(green,p[None])[0];Rh=basis(n,(1,0,0));A(f'gate_hinge{z:.2f}','black satin',[plate([rrect(.040,.056,.006,deg=9)],.0035,.0011,3).tf(Rh,p+n*.0036),pull(np.array([[-.0245,-.026,.0040],[-.0245,.026,.0040]]),circle(.0052,20)).tf(Rh,p),box(.010,.050,.0035,.001,2).tf(Rh,p+Rh@A3(-.0205,0,.0022))]);A(f'gate_hingebolts{z:.2f}','zinc',bolts([p+Rh@A3(.004,q,.0037) for q in(-.017,.017)],n,.0058,'button'));A(f'gate_hingepad{z:.2f}',RUB,plate(rrect(.0425,.0585,.007,deg=9),.0022,.0006,2).tf(Rh,p+n*.0006))
BL=np.array([-2.1700,1.9930,0.]);Rb=basis((-1,-.10,0),(0,0,1));A('third_house','black trim',[plate([rrect(.430,.024,.006,deg=9),rrect(.414,.0150,.004,deg=9)],.030,.0014,3).tf(Rb,BL),plate(rrect(.42,.020,.004),.002,0).tf(Rb,BL-Rb[:,2]*.016)])
u=rrect(.4130,.0142,.0036,deg=9);A('third_lens','lens red',[sheet(u,lambda x,y:0*x-.0015,.02),sheet(u,lambda x,y:-.0045-.0005*(1-np.cos(x*2*np.pi/.0070)),.0012,True),lathe([(0,0),(.0001,0)],3) if False else Mesh()] ).tf(Rb,BL) if False else None
lens3=cat([sheet(u,lambda x,y:0*x-.0015,.02),sheet(u,lambda x,y:-.0045-.0005*(1-np.cos(x*2*np.pi/.0070)),.0012,True)]);A('third_lens','lens red',lens3.tf(Rb,BL));A('third_back','reflector red',plate(rrect(.4150,.0160,.004),.001,0).tf(Rb,BL-Rb[:,2]*.0130));A('third_leds','bulb brake',cat([turned([(.0028,0),(.0028,.0026,.001),(0,.0042)],16).mv(x,0,-.0130) for x in np.linspace(-.190,.190,16)]).tf(Rb,BL))
# ---------- steel bumper ----------
BS='black steel';sec=[(-2.450,.9000),(-2.5700,.9000),(-2.5970,.8730),(-2.5970,.7330),(-2.5700,.7060),(-2.480,.7060)]
A('rbumper_main',BS,along_z(fold(sec,.011,.006,deg=8),-.848,.848));ch=[(-2.448,.9045),(-2.572,.9045),(-2.6015,.8750),(-2.6015,.7310),(-2.572,.7015),(-2.448,.7015)]
A('rbumper_cheek',BS,plate(rounded([(x,y,.004) for x,y in ch],step=.03),.006,.0012,3).tf(np.eye(3),(0,0,.8540)),True);seam=rounded([(-2.452,.9035,.004),(-2.571,.9035,.012),(-2.6000,.8745,.012),(-2.6000,.7315,.012),(-2.571,.7030,.012),(-2.480,.7030,.004)],close=False,step=.01);A('rbumper_weld',BS,weld(np.c_[seam,np.full(len(seam),.8480)],.0055,.0032),True)
A('rbumper_arm',BS,[plate([rounded([(-2.300,.690,.01),(-2.590,.715,.01),(-2.590,.880,.01),(-2.440,.880,.02),(-2.300,.800,.02)],step=.03),circle(.0068,24,(-2.330,.720)),circle(.0068,24,(-2.330,.770))],.008,.0012,3).mv(0,0,.468)],True)
A('rbumper_armbolts','zinc',bolts([[-2.330,.720,.4682],[-2.330,.770,.4682]],(0,0,1),.012),True)
A('rbumper_bolts','zinc',bolts([[-2.6002,y,z] for y in(.7450,.8620) for z in(.35,.70)][:2]+[[-2.6002,.8620,.35],[-2.6002,.745,.70]][:1],(-1,0,0),.0105,'button'),True)
A('rlug',BS,plate([rounded([(-2.570,.704,.004),(-2.6100,.704,.012),(-2.6500,.722,.021),(-2.6500,.760,.021),(-2.6100,.780,.012),(-2.570,.780,.004)],step=.02),circle(.0125,32,(-2.6280,.7420))],.022,.0025,4).mv(0,0,.561),True)
q=rrect(.0225,.0765,.002);q=np.r_[q,q[:1]];A('rlug_weld',BS,weld(np.c_[np.full(len(q),-2.6012),q[:,1]+.742,q[:,0]+.550],.007,.0035),True);sb,sp=shackle()
for sd in(1,-1):k=-.30+.06*sd;c,s_=math.cos(k),math.sin(k);Rk=np.array([[c,-s_,0],[s_,c,0],[0,0,1.]]);A(f'rshackle{sd}','shackle',sb.tf(Rk,(-2.628,.742,.550*sd)));A(f'rshacklepin{sd}','zinc',sp.tf(Rk,(-2.628,.742,.550*sd)))
# hitch: a square tube with a collar, pin and spring clip, chain eyes
sq=lambda a,r:rrect(a,a,r,deg=9);tubeR=basis((-1,0,0),(0,0,1));A('hitch',BS,[plate([sq(.0635,.007),sq(.0515,.003)],.30,.0012,3).tf(tubeR,(-2.688,.762,0)),plate([sq(.0790,.010),sq(.0515,.003)],.020,.004,5).tf(tubeR,(-2.700,.762,0)),box(.10,.010,.170,.003,3).mv(-2.62,.7240,0)])
w_=rrect(.0660,.0660,.006);w_=np.r_[w_,w_[:1]];A('hitch_weld',BS,weld(np.c_[np.full(len(w_),-2.6015),w_[:,1]+.762,w_[:,0]],.008,.0036))
A('hitch_pin','zinc',[tube(path([(-2.655,.762,-.062),(-2.655,.762,.052),(-2.655,.735,.078,.02)],r=.014,step=.004,deg=10),.0078,24,edge=.002),tube(path([(-2.655,.772,-.050),(-2.655,.748,-.050),(-2.664,.744,-.050),(-2.671,.752,-.050),(-2.671,.768,-.050),(-2.661,.775,-.050)],r=.004,step=.002,deg=15),.0013,10)])
A('hitch_dark','black trim',box(.004,.052,.052,.001,1).mv(-2.60,.762,0));tor=lambda r,a:tube(np.stack([r*np.cos(a),0*a,r*np.sin(a)],1),.0050,16);a_=np.linspace(0,2*np.pi,40,endpoint=False)
A('hitch_eyes',BS,[tube(np.stack([-2.655+.020*np.cos(a_),0*a_+.7240,s_*.078+.020*np.sin(a_)],1),.0055,14,close=True) for s_ in(1,-1)])
# reflectors in the bumper
for n_,m_ in(('house','black trim'),):A('rrefl_'+n_,m_,plate(rrect(.128,.048,.007,deg=9),.004,.0014,3).tf(basis((-1,0,0),(0,0,1)),(-2.6040,.8420,.760)),True)
u=rrect(.119,.039,.005,deg=9);A('rrefl_lens','lens red',cat([plate(u,.0030,.0009,3).mv(0,0,.0036)]).tf(basis((-1,0,0),(0,0,1)),(-2.6040,.8420,.760)),True);g=sheet(ins(ccw(u),.0008),lambda x,y:-.0009*(np.abs(((x/.0032)%1)*2-1)+np.abs(((y/.0032)%1)*2-1)),.0016);A('rrefl_eyes','reflector red',g.mv(0,0,.0004+.0004).tf(basis((-1,0,0),(0,0,1)),(-2.6042,.8420,.760)),True)
# what closes the slit between tailgate and bumper cover from below
q=rounded([(-2.386+.016*0,-.70,.0),(-2.3880,-.846,.012),(-2.3680,-.8725,.012),(-2.330,-.8805,.0),(-2.10,-.880,.0),(-2.10,.880,.0),(-2.330,.8805,.0),(-2.3680,.8725,.012),(-2.3880,.846,.012),(-2.386,.70,.0),(-2.390,.35,0),(-2.3915,0,0),(-2.390,-.35,0)],step=.05);A('tail_floor','black trim',plate(q[:,[1,0]],.004,.0004,1).tf(np.array([[0,1,0],[0,0,1],[1,0,0.]]),(0,1.0310,0)))
if __name__=='__main__':K.save()
