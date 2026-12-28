"""THE PALMS: four grown trees and a young plant without a trunk. python3 palms.py <name> makes one and keeps it as out/palm_<name>.blend with its shade baked in.

   tall    12.2 m, upright     bow   9.4 m, in a long bow     young   4.6 m, stout, full crown     over   leans far out over the water     sprout  2.4 m, no trunk
   The foot of the trunk stands at the origin, the trunk leans toward +x (as in src/palms.js; turn it by the palm's yaw).
   Every frond and every bunch of nuts is a piece with its own number (see common.py, PIECES)."""
from common import *
import trunk as TR,crown as CR,fronds as FR
PALMS=dict(
 tall =dict(H=12.2,lean=.95,q=2.35,S=.62,size=1.02,seed=11,live=27,dead=4,bunches=4,L=5.3,foot=1.05),
 bow  =dict(H=9.4,lean=2.55,q=1.62,S=-.34,size=.96,seed=23,live=25,dead=3,bunches=4,L=5.1,foot=1.0),
 young=dict(H=4.6,lean=.55,q=1.8,S=.25,size=1.02,stout=1.12,seed=37,live=22,dead=1,bunches=2,L=5.2,foot=.8,upright=.22,ringstep=1.25,boots=20),
 over =dict(H=6.2,lean=6.1,q=1,S=0,line=[(0,0,0),(.50,.50,.02),(1.50,1.22,.05),(2.80,1.95,.02),(4.05,2.80,-.06),(5.10,3.90,-.10),(5.78,5.05,-.06),(6.1,6.2,0)],size=1.0,seed=41,live=25,dead=3,bunches=3,L=5.0,foot=1.15))
def seat(L,sp,top):
    """places on the stem above and below its end: at(y along it, turn, radius)"""
    P0,T0,_,_=L.at(np.array([L.end]));P0,T0=P0[0],T0[0];ax=nrm(T0*.5+np.array([0,.5,0]));s=np.linspace(-1.6,0,30);P,_,_,_=L.at(L.end+s);q=np.concatenate([P,P0+ax*np.linspace(.03,.6,12)[:,None]]);y=np.concatenate([s,np.linspace(.03,.6,12)])
    for _ in range(6):q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    R0=float(radius_top(sp));rad=lambda v:np.interp(v,[-1.6,-.55,-.15,.12,.32,.52],[R0*.98,R0*1.0,R0*1.05,R0*.78,R0*.40,R0*.12])
    def mid(v):return np.stack([np.interp(v,y,q[:,i]) for i in range(3)],-1)
    def at(v,a,r):c=mid(np.asarray(v));a=np.asarray(a);r=np.asarray(r)[...,None] if np.ndim(r) else r;return c+(np.stack([np.cos(a),0*a,np.sin(a)],-1))*r
    def out(C,r):
        """push points out of the trunk"""
        C=np.asarray(C,np.float64);v=np.clip((C-P0)@ax if False else np.interp(C[...,1],q[:,1],y),-1.6,.52);c=mid(v);d=C-c;d[...,1]=0;l=np.linalg.norm(d,axis=-1);R=rad(v)+r;R=np.where(C[...,1]>q[-1,1],0,R);k=np.where(l<R,R/np.maximum(l,1e-4),1.)[...,None];return C+d*(k-1)
    at.rad=rad;at.out=out;at.P=P0;at.ax=ax;return at
def radius_top(sp):return TR.radius(sp,sp['H']*.985)
def clear_of_trunk(sp,L,g0=.02):
    """gives a function that pushes corners out of the trunk (for the dead fronds that hang against it) and up from the ground"""
    def f(V):
        s=np.interp(V[:,1],L.P[:,1],L.s);P,T,N,B=L.at(s);d=V-P;d-=T*np.sum(d*T,1,keepdims=True);l=np.linalg.norm(d,axis=1);R=TR.radius(sp,V[:,1])+g0+.006;bad=(l<R)&(V[:,1]<L.P[-1,1]+.05);k=np.where(bad,(R+.012*(1-l/R))/np.maximum(l,1e-3)-1,0);V=V+d*k[:,None];V[:,1]=np.maximum(V[:,1],.012);return V
    return f
def sub(sp,*k):return np.random.default_rng((sp['seed'],)+k)      # every thing its own dice, so that the near and the far tree have the same things in the same places
def make(name,lod=1.):
    sp=PALMS[name];rng=np.random.default_rng(sp['seed']);t0=time.time();far=lod>=2;new();TR.materials();FR.materials()
    objs,L,_=TR.make(name,sp,sub(sp,1),lod);still=numbered(240,name+'_still');print('trunk',round(time.time()-t0));at=seat(L,sp,None);H=L.end
    # ---- where each leaf grows: one after the other round the stem, the youngest at the top ----
    n=sp['live'];up=sp.get('upright',0.);S=[];a0=rng.uniform(0,TA);GA=2.39996;push=clear_of_trunk(sp,L)
    for i in range(2):S.append(dict(state='spear',p=at(.50-.03*i,a0-GA*i*1.,.004+.006*i),az=a0-GA*i,el=1.47-.10*i,L=sp['L']*(.62-.18*i),age=0,n=70,leaf=.55,hold=.03,clasp=.035,twist=.1,soft=.3,kind=0))
    for i in range(n):
        q=(i+.5)/n;az=a0+GA*(i+1)+rng.normal(0,.05);y=.40-.62*q**.8;R=float(at.rad(y));el=mix(1.36,-.42+up*1.6,(q+.05*rng.normal())**.82 if q>.06 else q)+rng.normal(0,.07);Li=sp['L']*mix(.92,1.05,ss(0,.3,q))*(1-.10*ss(.8,1,q))*rng.uniform(.94,1.05)
        S.append(dict(p=at(y,az,max(.012,R-.012)),az=az,el=el,L=Li,age=np.clip(q**1.15*.93+rng.normal(0,.03),.02,.97),n=int(rng.integers(88,106)),twist=rng.choice([-1,1])*rng.uniform(.15,1.05)*(.5+.7*q),soft=mix(.75,1.35,q)*rng.uniform(.85,1.2),sideways=rng.normal(0,.35),hold=R+.012,clasp=mix(.055,.125,ss(0,.5,q)),leaf=mix(.86,1.02,ss(0,.3,q)),droop=rng.uniform(.85,1.3),wind=(.10,0,0),petiole=rng.uniform(.19,.235)))
    for i in range(sp['dead']):
        az=a0+GA*(n+1+i*2)+rng.normal(0,.2);y=-.25-.06*i;R=float(at.rad(y));S.append(dict(state='dead',p=at(y,az,R-.008),az=az,el=-1.12-.22*rng.random(),L=sp['L']*rng.uniform(.80,.95),age=1.,n=92,twist=rng.normal(0,.9),soft=1.6,sideways=rng.normal(0,.5),hold=R+.012,clasp=.12,lost=.10,off=push))
    G,inf=FR.fronds(S,sp['seed']+5,lod,None if name=='young' else FR.ROWS_MID);pieces=[]
    for i,(g,q) in enumerate(zip(G,inf)):o=g.obj(numbered(i,name+'_frond'),FR.MATS_F);objs.append(o);pieces.append(dict(byte=byte_of(i),kind='frond',**q))
    print('fronds',round(time.time()-t0),sum(g.tris() for g in G))
    # ---- stumps of older leaves, and the cloth ----
    g=Geo();nb=sp.get('boots',13);R1=sub(sp,2)
    for i in range(nb):
        az=a0+GA*(n+1+sp['dead']*2+i)+R1.normal(0,.1);y=-.30-(.62 if nb<15 else 1.05)*(i/nb)**1.1;R=float(at.rad(y));k=i/nb;CR.boot(g,at(y,az,R-.006),az,1.25,mix(.75,1.0,R1.random()),mix(.34,.09,k)*R1.uniform(.75,1.3),sub(sp,2,i),R+.012,w0=mix(.125,.11,k),w1=mix(.05,.075,k),lod=lod)
    for i in range(21):
        y=.36-.95*(i/21);az=a0+i*GA*1.;R=float(at.rad(y));w=R1.uniform(.9,1.6);CR.cloth(g,at,y-.05,y+R1.uniform(.13,.30),az-w,az+w,R+.012+.002*(i%4),sub(sp,3,i),flare=R1.uniform(.01,.06),lod=lod)
    if not far:M=900;a=R1.uniform(0,TA,M);y=R1.uniform(-.65,.38,M);TR.hairs(g,at(y,a,at.rad(y)+.02),nrm(np.stack([np.cos(a),R1.normal(.1,.6,M),np.sin(a)],1)),R1.uniform(.04,.22,M),R1,1,t=(.00012,.0005),n=8)
    objs.append(g.obj(still,CR.MATS_C))
    # ---- nuts and flowers, in the armpits of the leaves below the middle ----
    obst=[];lo=[s for s in S if s.get('state') is None][int(n*.50):];KN=[(0,1,1,2),(3,4,3,2),(0,1,2),(5,6,7,4),(4,3,5)]
    for j in range(sp['bunches']):
        s=lo[(j*2+1)%len(lo)];kind=[0,1,0,2,1][j%5];R2=sub(sp,4,j);g=Geo();az=s['az']+.16*R2.choice([-1,1]);y=np.interp(j,[0,max(1,sp['bunches']-1)],[-.10,-.30]);p=at(y,az,float(at.rad(y))+.012);CR.bunch(g,at,p,az,R2,int(R2.integers(6,11)),KN[j%5],[.90,1.,.72,1.02,.95][j%5],obst,1.,lod=max(lod,1.2 if name=='tall' else 1.))
        k=100+j;objs.append(g.obj(numbered(k,name+'_bunch'),CR.MATS_C));pieces.append(dict(byte=byte_of(k),kind='bunch',p=np.round(p,4).tolist()))
        R2=sub(sp,5,j);g=Geo();a2=az+.22*R2.choice([-1,1]);d=nrm(np.array([np.cos(a2),R2.uniform(-.9,-.3),np.sin(a2)]));CR.boat(g,at(y-.03,a2,float(at.rad(y))+.02)+d*.05,d,R2.uniform(.62,.85),R2,lod=lod);objs.append(g.obj(numbered(120+j,name+'_boat'),CR.MATS_C));pieces.append(dict(byte=byte_of(120+j),kind='boat',p=np.round(at(y-.03,a2,float(at.rad(y))+.02),4).tolist()))
    for j,s in enumerate([q for q in S if q.get('state') is None][int(n*.36):int(n*.36)+2]):
        R2=sub(sp,6,j);g=Geo();az=s['az']+.1;y=.10-.05*j;p=at(y,az,float(at.rad(y))+.01);CR.flowers(g,p,az,.95-.25*j,R2,.80,lod=lod);CR.boat(g,p+np.array([0,.02,0])+.03*np.array([np.cos(az+.6),0,np.sin(az+.6)]),nrm(np.array([np.cos(az+.35),1.3,np.sin(az+.35)])),.72,R2,down=.25,lod=lod);objs.append(g.obj(numbered(140+j,name+'_flower'),CR.MATS_C));pieces.append(dict(byte=byte_of(140+j),kind='flower',p=np.round(p,4).tolist()))
    pieces.append(dict(byte=byte_of(240),kind='still'));print('crown',round(time.time()-t0));return finish(name,objs,sp,pieces,L,lod,t0)
def finish(name,objs,sp,pieces,L,lod,t0):
    still=[o for o in objs if o.name.endswith(('_trunk','_roots'))];file='palm_'+name+('_far' if lod>=2 else '')
    for i,o in enumerate(still):o.name=numbered(241+i,name+'_trunk');pieces.append(dict(byte=byte_of(241+i),kind='still'))
    T={}
    for o in objs:o.data.calc_loop_triangles();k=o.name.split('~')[0];T[k]=T.get(k,0)+len(o.data.loop_triangles)
    softshade(objs,.055,.66,thin=(name+'_frond',));h=np.linspace(0,1,33)
    if L is not None:info=dict(H=sp['H'],lean=sp['lean'],q=sp['q'],S=sp['S'],size=sp['size'],own_line='line' in sp,line=np.round(TR.stem(sp,h),4).tolist(),top=np.round(L.P[-1],4).tolist(),pieces=pieces)
    else:info=dict(H=0,line=[],top=[0,0,0],size=1,pieces=pieces)
    json.dump(info,open(f'{OUT}/{file}.json','w'));json.dump(MATS,open(f'{OUT}/{file}_mats.json','w'));save_blend(file);print(f'{file}: {sum(T.values())/1e3:.0f}k triangles',{k:f'{v/1e3:.0f}k' for k,v in T.items()},f'{time.time()-t0:.0f} s');return objs
def onground(V):
    V=V.copy();V[:,1]=np.maximum(V[:,1],.010+.012*np.abs(noise3(V*np.array([9,0,9])+.5,4))) if len(V)>2000 else V[:,1];return V
def sprout(lod=1.):
    """a young plant: a dozen leaves out of a split, dried husk, the oldest not yet divided at the tip"""
    name='sprout';sp=dict(size=1,seed=5);rng=np.random.default_rng(5);t0=time.time();new();TR.materials();FR.materials();S=[];n=9;a0=1.1;GA=2.39996;import husks as HU
    HU.materials()
    # the husk lies half sunk; its upper side has burst open and the shoot stands in the gap
    y0=.082;S.append(dict(state='spear',p=(0,y0,0),az=a0-GA,el=1.5,L=2.1,age=0,n=40,leaf=.62,hold=.02,clasp=.026,twist=.1,soft=.2,kind=0))
    for i in range(n):
        q=(i+.5)/n;az=a0+GA*i+rng.normal(0,.08);S.append(dict(p=np.array([.006*np.cos(az)*(1+q),y0-.028+.045*(1-q),.006*np.sin(az)*(1+q)]),az=az,el=mix(1.42,.98,q**.9)+rng.normal(0,.05),L=mix(2.75,1.55,q**1.3)*rng.uniform(.95,1.05),age=np.clip(q*.86+.02,0,.95),n=int(mix(50,24,q)),twist=rng.normal(0,.45),soft=mix(1.8,4.6,q),sideways=rng.normal(0,.3),hold=.018+.014*q,clasp=.026+.008*q,leaf=mix(.98,.92,q),wide=mix(1.10,1.55,q),droop=rng.uniform(.6,.9),petiole=mix(.30,.36,q),wind=(.08,0,0),off=onground,kind=[0,0,3,0,3,1,1,1,2][i]))
    G,inf=FR.fronds(S,9,lod);objs=[];pieces=[]
    for i,(g,q) in enumerate(zip(G,inf)):objs.append(g.obj(numbered(i,name+'_frond'),FR.MATS_F));pieces.append(dict(byte=byte_of(i),kind='frond',**q))
    g=Geo();at=lambda v,a,r:p3(np.cos(a)*r,np.asarray(v)*1.,np.sin(a)*r)
    for i in range(6):a=i*GA;CR.cloth(g,at,.055+.02*i,.17+.05*i,a-1.2,a+1.2,.048-.003*i,sub(sp,3,i),flare=.02,lod=lod)
    if lod<2:M=160;a=rng.uniform(0,TA,M);TR.hairs(g,p3(np.cos(a)*.045,rng.uniform(.08,.30,M),np.sin(a)*.045),nrm(p3(np.cos(a),rng.normal(.2,.5,M),np.sin(a))),rng.uniform(.03,.10,M),rng,1,t=(.00012,.0004))
    objs.append(g.obj(numbered(240,name+'_still'),CR.MATS_C));pieces.append(dict(byte=byte_of(240),kind='still'))
    o=HU.burst(np.random.default_rng(34),lod);o.name=numbered(239,name+'_husk');objs.append(o);pieces.append(dict(byte=byte_of(239),kind='still'));return finish(name,objs,sp,pieces,None,lod,t0)
def load(name):
    """the kept palm (tall, or tall_far) into the open scene, its objects"""
    M=json.load(open(f'{OUT}/palm_{name}_mats.json'))
    with bpy.data.libraries.load(f'{OUT}/palm_{name}.blend') as(a,b):b.objects=[o for o in a.objects]
    O=[o for o in b.objects if o and o.type=='MESH' and o.name!='floor']
    for o in O:
        bpy.context.scene.collection.objects.link(o)
        for sl in o.material_slots:          # the same material twice (from two palms) becomes one
            n=sl.material.name.split('.')[0]
            if n!=sl.material.name:sl.material=bpy.data.materials[n]
    MATS.update(M);return O,json.load(open(f'{OUT}/palm_{name}.json'))
if __name__=='__main__':
    for n in sys.argv[1:]:      # tall: the near tree; tall_far: the light one for the distance
        l=2.2 if n.endswith('_far') else 1.;n=n.replace('_far','');sprout(l) if n=='sprout' else make(n,l)
