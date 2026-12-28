"""quick looks at one kept palm: python3 lk.py bow crown nuts ..."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/tools')
from common import *
import palms as PM,qt
n=sys.argv[1];new();r=PM.load(n);O=r[0] if isinstance(r,tuple) else r;I=json.load(open(f'{OUT}/palm_{n}.json'));S=qt.Set(O);T=np.array(I['top']) if n!='sprout' else np.array([0,.2,0])
f=[p for p in I['pieces'] if p['kind']=='bunch'];b=np.array(f[0]['p']) if f else T;o=nrm((b-T)*[1,0,1]+1e-6)
V=dict(all=((0 if n!='sprout' else 0,2.0,10.5),(T[0]*.55,T[1]*.55,T[2]*.5),62),
 crown=(T+np.array([1.6,-1.0,2.0]),T+np.array([0,-.15,0]),52),heart=(T+np.array([.55,-.1,.9]),T+np.array([.05,-.12,.05]),50),nuts=(b+o*1.05+np.array([.15,-.35,.1]),b+o*.15+np.array([0,-.22,0]),46),nut=(b+o*.72+np.array([.02,-.12,.05]),b+o*.2+np.array([0,-.25,0]),30),
 cloth=(T+np.array([.5,-.42,.45]),T+np.array([0,-.36,0]),36),under=((T[0]+1.6,T[1]-3.2,T[2]+1.8),T,60),side=(T+np.array([-3.5,.1,3.5]),T,70),foot=((1.0,.6,1.5),(.1,.35,0),46))
if n.startswith('sprout'):V.update(all=((2.3,1.1,2.6),(0,.75,0),52),husk=((.35,.32,.42),(0,.05,0),46),husk2=((-.40,.35,.30),(0,.06,0),46),over=((.1,.9,.35),(0,.05,0),40))
V.update(mid=((L:=np.array(I['line'])) is not None and (tuple(L[12]+[.9,.2,.8]),tuple(L[12]),40)) if n!='sprout' else V['all'],high=(tuple(np.array(I['line'])[22]+[1.6,-.6,1.4]),tuple(np.array(I['line'])[22]),40) if n!='sprout' else V['all'])
for k in sys.argv[2:]:
    k,_,s=k.partition(':');sk,_,tu=(s or 'day4:2.2').partition(',');sk=sk.split(':')[0];e,l,fv=V[k];S.shot(f'{n}_{k}',tuple(map(float,e)),tuple(map(float,l)),fv,sky=sk or 'day4',turn=float(tu or 2.2),spp=14,expo=0)
