"""THE PICTURES: python3 shots.py [names]. Everything is read from the finished .spm.gz files (so what one sees is what the film set gets) and drawn by tools/qt.py. Kept as out/see_<name>.jpg"""
import sys,os
D=os.path.dirname(os.path.abspath(__file__));os.environ.setdefault('OUT',D+'/out');sys.path[:0]=[D,D+'/tools']
from common import *
import qt,shutil
def several(L):
    """[(file, part, (x,y,z,yaw)), ...] as one set"""
    A=[[] for _ in range(5)];mats=[];n=0
    for f,p,at in L:
        S=qt.packed(f,p,{p:at});A[0].append(S.P);A[1].append(S.N);A[2].append(S.U);A[3].append(S.I+np.uint32(n));A[4].append(S.M+np.uint16(len(mats)));mats+=S.mats;n+=len(S.P)
    return qt.Set(arrays=[np.ascontiguousarray(np.concatenate(a)) for a in A]+[mats])
def grove():
    r=np.random.default_rng(4);L=[('palm_bow','bow',(0,0,0,0)),('palm_sprout','sprout',(2.1,0,2.7,1.))]
    for i,(x,z,k) in enumerate(((-5.5,-4.,'tall'),(5.,-7.,'over'),(-1.5,-9.,'young'),(9.,-13.,'tall'),(-11,-9.,'bow'),(-7.,-17.,'over'),(3.,-19.,'tall'))):L.append(('palms',k,(x,0,z,r.uniform(0,TA))))
    return L
T=lambda n:np.array(json.load(open(f'{OUT}/palm_{n}.json'))['top'])
def shots():
    t=T('bow');b=[p for p in json.load(open(f'{OUT}/palm_bow.json'))['pieces'] if p['kind']=='bunch'][0]['p'];b=np.array(b);o=nrm((b-t)*[1,0,1]+1e-6);y=T('young');v=T('over');s=(0,0,0,0);bow=[('palm_bow','bow',s)];big=dict(W=1280,H=720,spp=26);R=lambda f,*p:[(f,q,s) for q in p]
    FL=[('flare','float',(0,.0,0,0)),('flare','flare',(0,-.30,0,0)),('flare','ember',(0,-.30,0,0))];ST=R('flare','stake','flare','ember');PO=[('flare','poleA',(-.6,0,0,0)),('flare','poleB',(-1.1,0,0,0)),('flare','poleC',(.5,0,0,0)),('flare','post',(-1.8,0,0,0))]
    SM=[('small',k,p) for k,p in dict(cockle=(0,0,0,.4),cockleup=(.075,0,.03,1.2),turban=(-.07,0,.02,0),auger=(.0,0,.075,.6),cowrie=(-.055,0,.085,.5),coral=(.17,0,-.06,.3),stone1=(-.30,0,-.12,.5),stone2=(-.17,0,-.05,1.),stone3=(-.12,0,-.16,2.),stone4=(.36,0,-.14,0.),stone5=(.13,0,.10,0),nutdry=(.62,0,-.45,0),husk=(-.65,0,-.5,.7),driftA=(.1,0,-.95,.1),driftB=(-.55,0,.22,.5)).items()]
    return dict(
     grove=(grove(),(1.6,1.45,9.8),(.6,4.6,0),66,dict(sky='day4',turn=1.0,**big)),
     bow=(bow,(4.5,1.6,8.5),(1.6,5.6,0),62,dict(sky='dusk',turn=.5,expo=.8)),
     trunk=(bow,(.85,1.55,.70),(.20,1.45,0),40,dict(turn=2.2,**big)),
     foot=(bow,(1.25,.70,1.25),(.02,.24,0),44,dict(turn=2.2,**big)),
     roots=(bow,(.70,.26,.50),(.25,.10,.05),44,dict(turn=.4)),
     crown=(bow,tuple(t+[1.7,-1.1,2.1]),tuple(t+[0,-.10,0]),54,dict(turn=2.2,**big)),
     heart=(bow,tuple(t+[.62,-.15,.95]),tuple(t+[.04,-.15,.04]),48,dict(turn=2.2)),
     nuts=(bow,tuple(b+o*1.05+np.array([.15,-.35,.1])),tuple(b+o*.15+np.array([0,-.22,0])),46,dict(turn=2.2)),
     cloth=(bow,tuple(t+[-.60,.20,.15]),tuple(t+[0,.05,0]),36,dict(turn=3.0)),
     young=(R('palm_young','young'),(0,1.9,9.5),tuple(y*[.5,.62,.5]),62,dict(turn=1.0)),
     young_under=(R('palm_young','young'),tuple(y+[1.6,-2.6,1.8]),tuple(y),62,dict(turn=2.2)),
     over=(R('palm_over','over'),(6.,1.7,11.),(5.,4.6,0),64,dict(turn=.6,ground='wet')),
     tall=(R('palm_tall','tall'),(5.5,1.6,12.5),(1.,8.2,0),66,dict(sky='day12plain',turn=1.)),
     far=([('palms',k,(i*7.-14,0,-(i%2)*4.,i*1.3)) for i,k in enumerate(('tall','bow','young','over','sprout'))],(0,1.7,26),(0,5.5,0),62,dict(turn=1.)),
     sprout=(R('palm_sprout','sprout'),(.42,.38,.48),(0,.08,0),48,dict(turn=2.2)),
     fibre=(R('palm_sprout','sprout'),(.17,.25,.20),(0,.17,.03),36,dict(turn=2.2)),
     mangrove=(R('mangrove','mangrove') if 'mangrove' in read('mangrove')[0]['parts'] else R('mangrove',*read('mangrove')[0]['parts']),(3.4,1.6,4.),(.1,1.45,0),50,dict(turn=2.2,ground='wet')),
     tide=(R('mangrove',*read('mangrove')[0]['parts']),(.95,.35,.55),(.35,.14,.05),38,dict(turn=2.2,ground='wet')),
     reeds=([('reeds',k,(x,0,z,w)) for k,x,z,w in(('reedA',0,0,0),('reedB',.95,-.4,1.),('reedC',-1.,-.3,2.),('grassA',1.1,.75,0),('grassB',-.9,.8,1.))] if 'reedA' in read('reeds')[0]['parts'] else [('reeds',k,(i*.9-2.2,0,-(i%2)*.4,i)) for i,k in enumerate(read('reeds')[0]['parts'])],(.3,1.35,4.1),(0,1.0,0),56,dict(turn=4.6)),
     reedfoot=([('reeds',[k for k in read('reeds')[0]['parts'] if 'grass' not in k][0],s)],(.55,.33,.72),(0,.20,0),46,dict(turn=5.)),
     sheath=([('reeds',[k for k in read('reeds')[0]['parts'] if 'grass' not in k][0],s)],(.40,.95,.50),(.0,.86,0),30,dict(turn=5.)),
     plume=([('reeds','reedA',s)],(.62,2.05,.80),(-.02,2.12,.08),30,dict(turn=2.2)),
     beach=(SM,(.10,.34,.62),(-.02,.0,-.08),52,dict(turn=2.2,**big)),
     shells=(SM,(.03,.12,.23),(0,.008,.03),44,dict(turn=2.6,**big)),
     drift=(SM,(-.35,.30,-.35),(-.55,.05,-.9),50,dict(turn=2.2)),
     weed=([('small','weed',s)],(.35,.42,.75),(0,.0,0),50,dict(turn=2.2)),
     float=(FL,(.42,.40,.52),(.0,.10,0),50,dict(turn=2.2,ground='wet',**big)),
     lash=(FL,(.30,.20,.17),(.15,.03,.01),42,dict(turn=2.2)),
     stake=(ST,(.42,.85,.42),(.06,.62,0),40,dict(turn=2.2,**big)),
     tip=(ST,(.27,.84,.15),(.105,.75,0),26,dict(sky='dusk',turn=2.2,expo=.6)),
     poles=(PO,(-.6,1.45,3.6),(-.65,1.1,0),50,dict(turn=2.2)),
     post=(PO,(-1.55,1.72,.50),(-1.8,1.42,0),40,dict(turn=2.2)),
     burnt=([('flare','flareold',s),('flare','cap',(.02,0,.09,.4))],(.36,.13,.24),(.05,.01,.02),48,dict(turn=2.6)))
if __name__=='__main__':
    A=shots()
    for n in sys.argv[1:] or A:
        L,e,l,f,k=A[n];S=several(L);k=dict(dict(spp=20),**k);S.shot('see_'+n,tuple(map(float,e)),tuple(map(float,l)),f,**k);shutil.copy(f'{qt.TMP}/see_{n}.jpg',f'{OUT}/see_{n}.jpg');del S
