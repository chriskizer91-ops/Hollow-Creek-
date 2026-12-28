"""REAL PICTURES (Cycles) of the finished files: python3 pictures.py <shot> ... [small|big] [clay] [clean]. Shots: see SHOTS, or a group of them: six, proof (the poses), film; without a name: all.
What is drawn is what the film set gets: the four .spm.gz are opened and put in place by their own info (settest.place_by_info), the body comes from its maker's file. Dust and worn edges are laid on as the
film set does it, from openness, edge and the number of each piece. What the lens does not see stands there in a coarse form, so that it still throws its shadow (keeps the memory under 3 GB)"""
import os,sys
from kit import *
import plan,proof,links,axles,frame,rim,tyre,shop,filelook,settest
D=math.radians;P0=proof.POSES;REST=plan.Pose()
SHOTS={}
def shot(n,pose,eye,at,fov,sky,turn,expo,W=1500,H=860,dust=.14,body=True,skip=(),only=()):SHOTS[n]=dict(pose=pose,eye=eye,at=at,fov=fov,sky=sky,turn=turn,expo=expo,W=W,H=H,dust=dust,body=body,skip=skip,only=only)
# the sun stands at the angle turn: 0 ahead, 90 on the right, 180 behind
for k,(e,l,f) in dict(front=((6.6,.95,0),(0,.62,0),32),rear=((-6.8,.95,0),(0,.62,0),32),right=((.05,.9,6.4),(.05,.62,0),48),left=((.05,.9,-6.4),(.05,.62,0),48),top=((.05,7.2,.001),(.05,.5,0),38),below=((.05,-4.6,.001),(.05,.6,0),58)).items():shot(f'six-{k}',REST,e,l,f,'day35plain',75 if k!='left' else -75,-.9 if k!='below' else .8,1600,820,.15,False)
S_=plan.Pose(.02,-.01,0,.01,-.42)
shot('tyre-day',REST,(2.62,.66,1.78),(1.70,.46,.97),36,'day35plain',72,-1.2);shot('tyre-rake',REST,(2.32,.36,1.42),(1.93,.40,.92),38,'day4',62,-.6);shot('wheel-face',REST,(1.97,.62,1.62),(1.60,.50,1.00),34,'day12plain',38,-1.3,dust=.08)
shot('hub',REST,(1.75,.60,1.42),(1.50,.50,.95),26,'day12plain',72,-1.0);shot('brake',REST,(2.02,.66,1.42),(1.52,.46,.78),36,'day35plain',60,-1.0,skip=('tyre','rim'));shot('rear-dusk',REST,(-2.75,.30,1.85),(-1.30,.52,.45),40,'dusk',205,.6)
shot('under-front',REST,(2.95,.20,.62),(1.50,.55,.02),42,'day4',20,.4);shot('well-steer',S_,(2.25,.72,1.65),(1.50,.62,.58),42,'day4',98,.2);shot('side-low',REST,(.35,.16,2.25),(-.35,.52,.30),66,'day4',118,.0)
shot('spring',REST,(-.52,.62,1.72),(-1.30,.70,.58),38,'day12plain',52,-1.0,skip=('tyre','rim'));shot('tyre-left',REST,(-.62,.52,-1.55),(-1.28,.72,-.60),42,'day12plain',-70,-1.5);shot('mirror',REST,(4.3,.55,2.9),(.2,.35,.35),34,'day0.7',150,-.3,1600,820)
shot('tail-dusk',REST,(-3.0,.52,1.35),(-2.15,.62,.45),34,'dusk',178,.6);shot('tail-pipe',REST,(-2.95,.40,1.45),(-2.05,.66,.62),30,'day4',160,.2);shot('arch-front',P0['lockL'],(1.05,.50,1.75),(1.55,.86,.70),44,'day4',65,.8,skip=('tyre','rim'));shot('arch-rear',REST,(-.85,.50,1.75),(-1.42,.84,.70),44,'day4',115,.8,skip=('tyre','rim'))
shot('belly',REST,(.95,.14,1.15),(.30,.62,.05),52,'day4',95,1.2);shot('below-rear',REST,(-2.75,.14,.55),(-1.35,.55,-.05),44,'day4',172,1.0)
shot('close',REST,(1.93,.60,1.50),(1.62,.62,1.02),30,'day4',58,.0,1600,900,.12);shot('close-tread',REST,(2.36,.40,1.18),(1.96,.48,.90),32,'day4',82,.35,1600,900,.07);shot('close-frame',REST,(-.55,.44,1.12),(-1.02,.70,.45),36,'day4',118,.35,1600,900,.10,skip=('tyre','rim'))
for n,p,e,l,f,sk,t,x in(('droop',P0['droop'],(3.1,.50,3.3),(.10,.62,0),46,'day35plain',50,-.3),('rest',REST,(3.1,.50,3.3),(.10,.62,0),46,'day35plain',50,-.3),('bump',P0['bump'],(3.1,.50,3.3),(.10,.62,0),46,'day35plain',50,-.3),('twist-front',P0['twist'],(5.2,.75,.5),(0,.62,0),28,'day35plain',30,-.3),
 ('twist-rear',P0['twist2'],(-5.2,.75,.5),(0,.62,0),28,'day35plain',150,-.3),('lock',P0['lockL'],(3.6,.45,.6),(1.4,.50,0),40,'day35plain',20,-.2),('twist-side',plan.Pose(.14,-.16,-.16,.14,-.45),(2.6,.42,3.2),(.3,.62,.2),46,'day12plain',60,-1.2)):shot('p-'+n,p,e,l,f,sk,t,x,1500,760,.15,n=='twist-side')
BODY=os.path.dirname(HERE)+'/truck-body'                                 # the neighbour's folder: only read
def body_kits(kits=('shell','nose','trim','tail','glass','rack')):
    """the new body as its maker has it in pieces (kit, name, material, Piece), for the contact test. Empty if it is not there"""
    out=[]
    for k in kits:
        f=f'{BODY}/out/k_{k}.npz'
        if not os.path.exists(f):return []
        z=np.load(f)
        for q in sorted({x.rsplit('|',1)[0] for x in z.files}):_,part,n,m=q.split('|');out.append((k,n,m,Piece(z[q+'|V'],z[q+'|F'],z[q+'|N'],'B '+m,z[q+'|U'],n)))
    return out
def body_mats():
    import importlib.util as u;q=u.spec_from_file_location('bodymats',BODY+'/mats.py');m=u.module_from_spec(q);q.loader.exec_module(m);[mat('B '+k,**v) for k,v in m.M.items()]
# ---------------------------------------------------------------- opening and placing
def opened(path,only=None):
    """name of part -> (points, directions, uv, openness, edge, number, triangles by material)"""
    H,B=shop.read(path);o={}
    for n,q in H['parts'].items():
        if only and n not in only:continue
        a=np.frombuffer(B,np.dtype([('p','<u2',3),('m','u1'),('v','u1'),('n','<i2',2),('uv','<f2',2),('ao','u1'),('e','u1'),('x','<u2')]),q['nv'],q['v']);I=np.frombuffer(B,'<u4',q['nt']*3,q['i']).reshape(-1,3).astype(np.int32)
        P=(a['p']/65535*(np.array(q['mx'])-q['mn'])+q['mn']).astype(f32);t=a['n']/32767.;y=1-np.abs(t).sum(1);h=np.maximum(-y,0);N=nrm(np.stack([t[:,0]-np.where(t[:,0]>=0,h,-h),y,t[:,1]-np.where(t[:,1]>=0,h,-h)],1)).astype(f32)
        o[n]=(P,N,a['uv'].astype(f32),a['ao']/f32(255),a['e']/f32(255),a['v']/f32(255),I,a['m'][I[:,0]])
    return H,o
def coarse(V,I,g,N):
    """what the lens does not see, or sees from far: points drawn together on a grid, but never the two sides of one thin sheet"""
    q=np.round(V/g).astype(np.int64);k=(q[:,0]+(1<<20))<<42|(q[:,1]+(1<<20))<<21|(q[:,2]+(1<<20));_,f,r=np.unique(k,return_index=True,return_inverse=True);r=r.ravel();k=r*2+((N*N[f][r]).sum(1)<-.2)
    _,f,r=np.unique(k,return_index=True,return_inverse=True);J=r.ravel()[I];t=np.flatnonzero((J[:,0]!=J[:,1])&(J[:,1]!=J[:,2])&(J[:,0]!=J[:,2]));t=t[np.unique(np.sort(J[t],1),axis=0,return_index=True)[1]] if len(t) else t;return f,J[t],t
class Lens:
    """what stands inside the picture (with a little room round it)"""
    def __init__(s,q):
        s.e=np.array(q['eye'],float);s.at=np.array(q['at'],float);s.f=nrm(np.array(q['at'],float)-s.e);s.r=nrm(np.cross(s.f,[0,1.,0]) if abs(s.f[1])<.999 else np.array([0,0,1.]));s.u=np.cross(s.r,s.f);s.tx=math.tan(D(q['fov']/2))*1.06;s.ty=s.tx*max(1.,1.)*q['H']/q['W']*1.06
    def sees(s,V):
        d=V-s.e;z=d@s.f;return (z>.01)&(np.abs(d@s.r)<z*s.tx+.03)&(np.abs(d@s.u)<z*s.ty+.03),z
def crossing(lens,V,I):
    """which triangles reach into the picture: also the long ones whose three corners all lie outside it"""
    in_,z=lens.sees(V);a=in_[I].any(1);d=V-lens.e;big=np.flatnonzero(~a&(z[I].max(1)>.01)&(np.linalg.norm(V[I[:,1]]-V[I[:,0]],axis=1)+np.linalg.norm(V[I[:,2]]-V[I[:,0]],axis=1)>.03))
    if len(big):
        r,u=d@lens.r,d@lens.u;J=I[big];out=np.zeros(len(big),bool)
        for q in(r-z*lens.tx-.03,-r-z*lens.tx-.03,u-z*lens.ty-.03,-u-z*lens.ty-.03):out|=(q[J]>0).all(1)           # wholly beyond one side of the picture
        a[big[~out]]=True
    return a,z
def put(n,V,N,ao,ed,va,rr,I,m,mats,lens,pre=''):
    """into Blender: what is in the picture in full, the rest coarse"""
    a,z=crossing(lens,V,I);zz=np.maximum(z[I].min(1),.0);cnt=0
    for part,k in((a&(zz<=2.),1),(a&(zz>2.)&(zz<=3.5),2),(a&(zz>3.5),3),(~a,0)):
        if not part.any():continue
        J0,m0=I[part],m[part];f0,r=np.unique(J0.ravel(),return_inverse=True);J0=r.reshape(-1,3)
        if k!=1:c,J0,t=coarse(V[f0],J0,(.011 if np.linalg.norm(V[f0].mean(0)-lens.at)>1.3 else .005,0,.0015,.0030)[k],N[f0]);f0=f0[c];m0=m0[t]             # all materials together, so that no gap opens where two of them meet
        for j in np.unique(m0):
            f,r=np.unique(J0[m0==j].ravel(),return_inverse=True);J=r.reshape(-1,3);f=f0[f]
            h=mats[j]['name'];d=raw_mesh(f'{n}.{h}',G2B(V[f]),J.astype(np.int64));d.materials.append(bpy.data.materials[pre+h]);d.shade_smooth()
            for nm,x in(('ao',ao),('edge',ed),('vary',va),('rr',rr)):
                if k:d.attributes.new(nm,'FLOAT','POINT').data.foreach_set('value',x[f].astype(f32))
            if k==1:d.attributes.new('custom_normal','FLOAT_VECTOR','POINT').data.foreach_set('vector',nrm(G2B(N[f])).astype(f32).ravel())
            d.update();o=bpy.data.objects.new(d.name,d);bpy.context.scene.collection.objects.link(o);cnt+=len(J)
    return cnt
# ---------------------------------------------------------------- the film set's dust, in Blender's nodes
class X:
    """a number inside a material, to reckon with"""
    def __init__(s,t,o):s.t,s.o=t,o
    def op(s,k,*b,clamp=False):
        n=s.t.nodes.new('ShaderNodeMath');n.operation=k;n.use_clamp=clamp;s.t.links.new(s.o,n.inputs[0])
        for i,x in enumerate(b):
            if isinstance(x,X):s.t.links.new(x.o,n.inputs[i+1])
            else:n.inputs[i+1].default_value=float(x)
        return X(s.t,n.outputs[0])
    def __add__(s,b):return s.op('ADD',b)
    __radd__=__add__
    def __mul__(s,b):return s.op('MULTIPLY',b)
    __rmul__=__mul__
    def __sub__(s,b):return s.op('SUBTRACT',b)
    def __rsub__(s,b):return s*-1.+b
    def sat(s):return s.op('ADD',0.,clamp=True)
    def ss(s,a,b):
        n=s.t.nodes.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';s.t.links.new(s.o,n.inputs['Value'])
        if a<b:n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b
        else:n.inputs['From Min'].default_value=b;n.inputs['From Max'].default_value=a;n.inputs['To Min'].default_value=1;n.inputs['To Max'].default_value=0
        return X(s.t,n.outputs['Result'])
def dusty(name,q,salt,tyre_=False):
    """what the film set lays on (its own rules, shortened): a tone of its own for each piece, chips at painted edges, grey tread, dust on what lies flat, in corners, behind the wheels and below"""
    t=bpy.data.materials[name].node_tree;b=t.nodes['Principled BSDF'];I=b.inputs;at=lambda n:X(t,(lambda k:(setattr(k,'attribute_name',n),k.outputs['Fac'])[1])(t.nodes.new('ShaderNodeAttribute')));geo=t.nodes.new('ShaderNodeNewGeometry')
    def xyz(o):k=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(o,k.inputs[0]);return [X(t,k.outputs[i]) for i in range(3)]
    def noise_(s):k=t.nodes.new('ShaderNodeTexNoise');k.inputs['Scale'].default_value=s;k.inputs['Detail'].default_value=2;t.links.new(geo.outputs['Position'],k.inputs['Vector']);return X(t,k.outputs['Fac']).ss(.25,.75)
    x,mz,y=xyz(geo.outputs['Position']);nx,_,up=xyz(geo.outputs['Normal']);ao,ed,va,rr=[at(n) for n in('ao','edge','vary','rr')];kind=q['kind']
    def mixc(a,c,f):
        k=t.nodes.new('ShaderNodeMix');k.data_type='RGBA';[t.links.new(f.o,s) for s in k.inputs if s.name=='Factor' and s.type=='VALUE'][:1];A,B=[s for s in k.inputs if s.type=='RGBA'];t.links.new(a,A)
        if isinstance(c,tuple):B.default_value=(*c,1)
        else:t.links.new(c,B)
        return [s for s in k.outputs if s.type=='RGBA'][0]
    k=t.nodes.new('ShaderNodeRGB');k.outputs[0].default_value=(*q['color'],1);col=k.outputs[0];rough=X(t,(lambda v:(setattr(v.outputs[0],'default_value',q['rough']),v.outputs[0])[1])(t.nodes.new('ShaderNodeValue')));coat=None
    def times(c,f):v=t.nodes.new('ShaderNodeVectorMath');v.operation='SCALE';t.links.new(c,v.inputs[0]);t.links.new(f.o,v.inputs['Scale']);return v.outputs[0]
    if kind not in('paint','metal','leaf'):col=times(col,va*.14+.93)
    cl=q['coat']
    if kind=='paint':w=noise_(90)*.6+noise_(310)*.4;c=(ed*(w*.6+.55)*y.ss(1.6,.4)).ss(.62,.70);col=mixc(col,(.20,.17,.14),c*.8);rough=rough+(.7-q['rough'])*c;coat=(1-c)*cl
    if tyre_:g=noise_(70);col=times(mixc(col,(.060,.057,.053),rr.ss(.452,.470)*(g*.4+.35)),g*.28+.86)
    n1,n2,n3=noise_(3.1),noise_(12.),noise_(330.)
    if tyre_:n=noise_(9.);du=salt*(.05+.24*n*n*(.5+.5*n3)+.55*(rr.ss(.470,.448)*rr.ss(.405,.43))*(.25+.75*n)+.9*(1-ao.ss(.2,.75))+.30*(rr.ss(.462,.470)*n1))
    else:
        bell=lambda c,w:(x-c).op('ABSOLUTE').ss(w*1.55,0.);lee=bell(.72,.34).op('MAXIMUM',bell(-2.05,.36))*y.ss(1.25,.45);back=(nx*-1.).ss(.5,.9)*y.ss(1.9,.7)
        du=(salt*float(q.get('dust',1) or 0))*(.10+.55*(up.ss(.35,.98)*(.45+.55*n1))+.75*(lee*(.4+.6*n2))+.5*back+.35*((1-ao.ss(.25,.8))*up.op('GREATER_THAN',-.2))+.30*y.ss(.75,.25))*(.55+.9*(n1*.5+n2*.5).ss(.3,.75))*(.8+.4*n3)
    du=du.sat();cov=du*.75;col=mixc(col,(.56,.53,.48),du*.80);rough=rough+(cov*(.88-rough));t.links.new(col,I['Base Color']);t.links.new(rough.o,I['Roughness'])
    if q['metal']:t.links.new((q['metal']*(1-cov)).o,I['Metallic'])
    if cl:t.links.new(((coat if coat is not None else X(t,(lambda v:(setattr(v.outputs[0],'default_value',cl),v.outputs[0])[1])(t.nodes.new('ShaderNodeValue'))))*(1-cov*.96)).o,I['Coat Weight'])
    I['Specular IOR Level'].default_value=q['spec']*(.6 if tyre_ else 1.)
def build(name,clean=False):
    """one picture's things in place"""
    q=SHOTS[name];new();shop.MATS.clear();proof.mats();lens=Lens(q);n=0;salt=0. if clean else q['dust'];p=q['pose'];h=[]
    for k in 'FR':c,R=p.ax[k];m=c[1]-plan.Y0;d=plan.HZ*R[1,2];h+=[m+d,m-d]
    def load_(f):
        H,o=opened(f)
        for x in H['mats']:
            if salt and x['name'] in bpy.data.materials and not x['name'] in done:done.add(x['name']);dusty(x['name'],x,salt,x['name'][:4]=='tyre' or x['name']=='rubberTyre')
        return H,o
    done=set();H,o=load_('truck-axles');J=H['info'];HM={k:H['mats'] for k in o};H2,o2=load_('truck-wheel');o.update(o2);HM.update({k:H2['mats'] for k in o2})
    for nm,s,f in settest.place_by_info(J,h,p.steer):
        if nm in q['skip']:continue
        P,N,U,ao,ed,va,I,m=o[nm];P=P.astype(float);V=f(P,U);W=nrm(f(P+N*1e-4,U)-V);rr=np.hypot(P[:,0],P[:,1]) if nm in('tyre','rim','disc') else np.zeros(len(P));n+=put(nm,V,W,ao,ed,va,rr,I,m,HM[nm],lens)
    del o,o2
    for f in('truck-frame','truck-under'):
        H,o=load_(f)
        for nm,(P,N,U,ao,ed,va,I,m) in o.items():n+=put(nm,P.astype(float),N,ao,ed,va,np.zeros(len(P)),I,m,H['mats'],lens)
    f='../../truck-body/out/truck-body'
    if q['body'] and os.path.exists(f'{shop.OUT}/{f}.spm.gz'):
        body_mats();H,o=opened(f)
        for x in H['mats']:
            if 'B '+x['name'] not in bpy.data.materials:mat('B '+x['name'],x['kind'],x['color'],x['metal'],x['rough'],x['spec'],x['coat'],x['coatRough'],trans=x['trans'],ior=x['ior'])
            if salt and not x['trans']:dusty('B '+x['name'],x,salt)
        for nm,(P,N,U,ao,ed,va,I,m) in o.items():
            if nm[:5] in('wheel','steer') or 'wheel' in nm:continue
            n+=put('B'+nm,P.astype(float),N,ao,ed,va,np.zeros(len(P)),I,m,H['mats'],lens,'B ')
    print(f'{name}: {n:,} triangles');sys.stdout.flush();return q
if __name__=='__main__':
    a=sys.argv[1:];group=lambda k:'six' if k[:4]=='six-' else 'proof' if k[:2]=='p-' else 'film'
    w=[x for x in a if x in SHOTS]+[k for k in SHOTS if group(k) in a];w=w or list(SHOTS)
    for k in w:
        q=build(k,'clean' in a);W,H=q['W'],q['H'];w_=960 if 'small' in a else 3840 if 'big' in a else 960 if k[:4]=='six-' or k[:2]=='p-' else 1400;W,H=w_,int(w_*H/W)//2*2
        shop.view(('s-' if 'small' in a else '')+k+('-4k' if 'big' in a else '')+('-clay' if 'clay' in a else '')+('-clean' if 'clean' in a else ''),q['eye'],q['at'],q['fov'],q['sky'],D(q['turn']),W,H,32 if 'big' not in a else 40,None if k=='six-below' else 'wet',q['expo'],'clay' in a);sys.stdout.flush()
