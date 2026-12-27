"""THE MODEL SHOP of SALT PAN's film set (Ultra). Everything a model maker needs, in Blender without a screen (pip install bpy).

   from shop import *
   new()                                  an empty scene (metres)
   ref('body')                            a part of the truck as the game has it, for measuring: body bodyG(glass) hood liner engine wheel brake
   mat('paint', color=(..), ...)          a material by its film name (see FILM MATERIALS below). One Blender material for the preview and the same numbers for the film set
   mesh(name, V, F, 'material')           an object from corner points and faces (numpy or lists), in GAME coordinates
   view('front', eye, look, fov, sky=...) a picture in out/<name>.jpg: Cycles, the film's own sky as light, standing on wet salt
   pack('truck-body', {'body':[objects], 'glass':[...]}, info={...})      writes out/<name>.spm.gz, the file the film set loads, and prints what is in it
   check('truck-body')                    reads it back and complains

COORDINATES. The game's: x forward, y up, z to the right of the driver, metres, y=0 the ground the truck stands on. Blender's: z up. G2B/B2G turn one into the other
(game x,y,z = Blender x, z, -y). mesh() and pack() do it by themselves; if you build with Blender's own tools, build it lying the Blender way: X forward, Z up, Y to the LEFT.

FILM MATERIALS. kind, colours linear 0..1, lengths in metres. All numbers may be left out.
   kind    paint metal plastic rubber glass lens lamp chrome cloth leather skin wood bark leaf paper stone salt sand flame   (what the film set's shader does with it)
   color   base colour          metal 0..1        rough 0..1        spec (.5)
   coat, coatRough              varnish           flake 0..1        metal flakes in the paint
   trans   0..1 light goes through (glass, lens; ior 1.5, tint=color)         thin 0..1  light shines through (leaves, cloth)
   emit    (r,g,b) its own light at full power;  lamp='head|tail|brake|amber|reverse|roof|ditch'  which switch lights it
   bump    dict(type='grain|leather|cast|brushed|weave|orange|fibre', size=.002, depth=.0002)    fine relief the shader makes itself; everything coarser than 1 mm is real geometry
   tex     dict(color='x.png', bump='y.png', scale=(1,1))   a picture of your own, laid by UV (UV 0..1 times scale). Pictures up to 4096, drawn by you
   two     True: both sides are seen
   livery  True: takes the colour the player gave the truck (paint only)      dust 0..1 how much dust and salt settles on it (1)
Every corner also carries: ao (how open it lies to the sky, baked here), edge (how sharp an edge it sits on, for wear), and vary (a random number for each loose piece)."""
import bpy,bmesh,numpy as np,math,json,gzip,struct,os,sys,time
from mathutils import Vector,Matrix
HERE=os.path.dirname(os.path.abspath(__file__));OUT=os.environ.get('OUT',os.path.join(os.getcwd(),'out'));os.makedirs(OUT,exist_ok=True)
THREADS=int(os.environ.get('THREADS','2'))
G2B=lambda p:(lambda a:np.stack([a[...,0],-a[...,2],a[...,1]],-1))(np.asarray(p,np.float64))
B2G=lambda p:(lambda a:np.stack([a[...,0],a[...,2],-a[...,1]],-1))(np.asarray(p,np.float64))
MATS={}
class turn_taking:
    """one picture or bake at a time for all model makers on this computer, and only with 2.5 GB free"""
    def __enter__(s):
        import fcntl;s.f=open(HERE+'/.lock','w');t=time.time();fcntl.flock(s.f,fcntl.LOCK_EX)
        free=lambda:int([l for l in open('/proc/meminfo') if l.startswith('MemAvailable')][0].split()[1])/1e6
        while free()<2.5 and time.time()-t<600:time.sleep(4)
        if time.time()-t>5:print(f'waited {time.time()-t:.0f} s for my turn')
    def __exit__(s,*a):s.f.close()
KINDS='paint metal plastic rubber glass lens lamp chrome cloth leather skin wood bark leaf paper stone salt sand flame'.split()
def new():
    bpy.ops.wm.read_factory_settings(use_empty=True);MATS.clear();s=bpy.context.scene;s.render.engine='CYCLES';s.unit_settings.system='METRIC';return s
def mat(name,kind='plastic',color=(.5,.5,.5),metal=None,rough=None,spec=.5,coat=0,coatRough=.03,flake=0,trans=0,ior=1.5,thin=0,emit=None,lamp=None,bump=None,tex=None,two=False,livery=False,dust=1):
    if name in MATS: return bpy.data.materials[name]
    assert kind in KINDS,kind
    metal=metal if metal is not None else (1 if kind in('metal','chrome') else 0);rough=rough if rough is not None else dict(paint=.35,chrome=.05,glass=.0,lens=.02,rubber=.75,lamp=.3,metal=.35).get(kind,.6)
    if kind in('glass','lens') and not trans:trans=1
    MATS[name]=dict(name=name,kind=kind,color=[float(c) for c in color],metal=metal,rough=rough,spec=spec,coat=coat,coatRough=coatRough,flake=flake,trans=trans,ior=ior,thin=thin,emit=emit and [float(c) for c in emit],lamp=lamp,bump=bump,tex=tex,two=two,livery=livery,dust=dust)
    m=bpy.data.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N.get('Principled BSDF');I=b.inputs
    I['Base Color'].default_value=(*color,1);I['Metallic'].default_value=metal;I['Roughness'].default_value=rough;I['IOR'].default_value=ior;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=coatRough
    I['Transmission Weight'].default_value=trans
    if thin:I['Subsurface Weight'].default_value=thin*.6;I['Subsurface Radius'].default_value=(.01,.01,.005)
    if emit:I['Emission Color'].default_value=(*[c/max(max(emit),1e-6) for c in emit],1);I['Emission Strength'].default_value=max(emit)
    m.use_backface_culling=False
    if tex and tex.get('color'):
        t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.join(OUT,tex['color']));L.new(t.outputs[0],I['Base Color'])
    h=None
    if tex and tex.get('bump'):
        t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.join(OUT,tex['bump']));t.image.colorspace_settings.name='Non-Color';h=t.outputs[0];d=.002
    elif bump:
        c=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexVoronoi' if bump['type'] in('leather',) else 'ShaderNodeTexNoise');n.inputs['Scale'].default_value=1/max(bump.get('size',.002),1e-5)/3;L.new(c.outputs['Object'],n.inputs['Vector']);h=n.outputs[0];d=bump.get('depth',.0002)
    if h:
        q=N.new('ShaderNodeBump');q.inputs['Distance'].default_value=d;q.inputs['Strength'].default_value=1;L.new(h,q.inputs['Height']);L.new(q.outputs[0],I['Normal'])
    return m
def mesh(name,V,F,m=None,uv=None,smooth=True,game=True):
    """V n x 3 in game coordinates, F a list or array of faces; uv one pair for each corner of each face, in order"""
    d=bpy.data.meshes.new(name);d.from_pydata((G2B(V) if game else np.asarray(V)).tolist(),[],[list(map(int,f)) for f in F]);d.validate()
    if uv is not None and len(uv)==len(d.loops):l=d.uv_layers.new(name='uv');l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    o=bpy.data.objects.new(name,d);bpy.context.scene.collection.objects.link(o)
    if m:d.materials.append(bpy.data.materials[m] if isinstance(m,str) else m)
    if smooth:d.shade_smooth()
    d.update();return o
REFCOL={0:'as',1:(.62,.55,.44),5:(.6,.6,.6),7:(.6,.02,.01),10:(.8,.3,.02),13:(.02,.02,.022),2:(.01,.012,.014)}
def ref(part='body',game_material=None,colored=True):
    """the game's own part as one object (or only the triangles of one of its materials), to measure against and to draw beside the new one"""
    z=np.load(f'{HERE}/ref/{part}.npz');P,I,M,C=z['P'],z['I'],np.round(z['M']).astype(int),z['C'];k=M[I[:,0]]
    if game_material is not None:I=I[k==game_material]
    u,q=np.unique(I.ravel(),return_inverse=True);o=mesh('ref_'+part,P[u],q.reshape(-1,3),smooth=False)
    a=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT');c=(C[u,:3]/255.)**2.2;mk=M[u]
    for i,v in REFCOL.items():
        if v!='as':c[mk==i]=v
    a.data.foreach_set('color',np.concatenate([c,np.ones((len(c),1))],1).astype(np.float32).ravel())
    m=bpy.data.materials.new('ref');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];t=m.node_tree.nodes.new('ShaderNodeVertexColor');t.layer_name='Col';m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.45;o.data.materials.append(m);return o
def bbox(o):
    P=np.array([o.matrix_world@v.co for v in o.data.vertices]);g=B2G(P);return g.min(0).round(4),g.max(0).round(4)
# ---------- the film's skies: stars moon day-10 day-7 day-4.5 day-2 day0.7 day4 day12plain day35plain day78plain dusk ember blue ----------
def sky_image(name,floor=.35):
    from PIL import Image
    L=json.load(open(f'{HERE}/sky/light.json'))[name];a=np.asarray(Image.open(f'{HERE}/sky/{name}.webp').convert('RGB'),np.float32);lo,hi=np.array(L['lo']),np.array(L['hi']);c=np.exp2(lo+a/255*(hi-lo))
    H,W=512,2048;e=(np.arange(512)+.5)/512*90;c=c[np.clip((np.sqrt(e/90)*512).astype(int),0,511)]   # 90 degrees in even steps, row 0 the horizon
    img=np.concatenate([(c*floor)[::-1],c],0)          # row 0 is straight down, as Blender keeps its pictures
    g=c.reshape(-1,3)@np.array([.2126,.7152,.0722]);k=.32/float(np.exp(np.log(np.maximum(g,1e-6)).mean()))   # about as bright as the eye has it
    return (img*k).astype(np.float32),L,k
def world(sky='day4',turn=0.,strength=1.):
    img,L,k=sky_image(sky);i=bpy.data.images.new('sky_'+sky,img.shape[1],img.shape[0],float_buffer=True,alpha=False);i.pixels.foreach_set(np.concatenate([img,np.ones(img.shape[:2]+(1,),np.float32)],2).ravel());i.update()
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;N=w.node_tree.nodes;l=w.node_tree.links;t=N.new('ShaderNodeTexEnvironment');t.image=i;m=N.new('ShaderNodeMapping');c=N.new('ShaderNodeTexCoord');l.new(c.outputs['Generated'],m.inputs['Vector']);l.new(m.outputs[0],t.inputs[0])
    m.inputs['Rotation'].default_value[2]=turn;b=N['Background'];l.new(t.outputs[0],b.inputs[0]);b.inputs[1].default_value=strength
    if max(L['sunCol'])>.02 and L['sunEl']>0:            # the sun stands where the middle column of the sky is
        d=bpy.data.lights.new('sun','SUN');d.angle=.0093;c=np.array(L['sunCol'])*k;d.color=(c/c.max()).tolist();d.energy=float(c.max())*3.14*strength;o=bpy.data.objects.new('sun',d);s.collection.objects.link(o);e=L['sunEl']
        v=Vector((math.cos(e),0,math.sin(e)));v.rotate(Matrix.Rotation(-turn,4,'Z'));o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    return L
def floor(kind='wet',y=0.):
    """what it stands on: 'wet' a finger of water over salt, 'sand' dry, None nothing"""
    if not kind:return None
    m=bpy.data.materials.new('floor');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'].inputs
    if kind=='wet':b['Base Color'].default_value=(.10,.09,.10,1);b['Roughness'].default_value=.6;b['Coat Weight'].default_value=1;b['Coat Roughness'].default_value=.015;b['Coat IOR'].default_value=1.33
    else:b['Base Color'].default_value=(.55,.45,.33,1);b['Roughness'].default_value=.95
    if kind=='wet':
        N=m.node_tree.nodes;L=m.node_tree.links;n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.6;q=N.new('ShaderNodeBump');q.inputs['Distance'].default_value=.012;q.inputs['Strength'].default_value=.35;L.new(n.outputs[0],q.inputs['Height']);L.new(q.outputs[0],N['Principled BSDF'].inputs['Coat Normal'])
    o=mesh('floor',[(-400,y,-400),(400,y,-400),(400,y,400),(-400,y,400)],[(0,3,2,1)],m,smooth=False);return o
def view(name,eye,look=(0,.8,0),fov=35,sky='day4',turn=0.,W=960,H=432,spp=32,ground='wet',expo=0.,clay=False,strength=1.):
    """eye and look in game coordinates (or the middle of the truck at 0,.8,0). fov across the picture. clay: everything in one grey, to judge the shape. About 20 to 60 s"""
    s=bpy.context.scene;tmp=[];n0=set(bpy.data.objects);world(sky,turn,strength);floor(ground)
    c=bpy.data.cameras.new('cam');c.angle=math.radians(fov);c.clip_start=.01;c.clip_end=2000;o=bpy.data.objects.new('cam',c);s.collection.objects.link(o);e,l=Vector(G2B(eye).tolist()),Vector(G2B(look).tolist());o.location=e;o.rotation_euler=(l-e).to_track_quat('-Z','Y').to_euler();s.camera=o
    C=s.cycles;C.samples=spp;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.use_adaptive_sampling=True;C.adaptive_threshold=.03;C.max_bounces=8;C.transparent_max_bounces=16;C.caustics_reflective=False;C.caustics_refractive=False;C.device='CPU'
    R=s.render;R.threads_mode='FIXED';R.threads=THREADS;R.resolution_x=W;R.resolution_y=H;R.resolution_percentage=100;R.image_settings.file_format='JPEG';R.image_settings.quality=92;s.view_settings.view_transform='AgX';s.view_settings.exposure=expo;R.filepath=f'{OUT}/{name}.jpg'
    vl=bpy.context.view_layer
    if clay:
        m=bpy.data.materials.new('clay');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.5,.5,.5,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.5;vl.material_override=m
    
    with turn_taking():t=time.time();bpy.ops.render.render(write_still=True)
    vl.material_override=None
    for q in set(bpy.data.objects)-n0:bpy.data.objects.remove(q)
    print(f'view {name}: {time.time()-t:.0f} s');return R.filepath
# ---------- the file for the film set ----------
def bake_ao(objs,dist=.6,spp=48,ground=True):
    """how open every corner lies to the sky, into the colour layer 'ao' of each object (Cycles, a minute for a million corners)"""
    s=bpy.context.scene;C=s.cycles;C.samples=spp;C.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=THREADS
    w=s.world or bpy.data.worlds.new('w');s.world=w;w.light_settings.distance=dist;g=floor('sand') if ground else None
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        if 'ao' not in o.data.color_attributes:o.data.color_attributes.new('ao','BYTE_COLOR','POINT')
        o.data.color_attributes.active_color=o.data.color_attributes['ao'];o.select_set(True)
        if not o.data.materials:o.data.materials.append(bpy.data.materials.new('x'))
    bpy.context.view_layer.objects.active=objs[0]
    with turn_taking():t=time.time();bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    if g:bpy.data.objects.remove(g)
    print(f'ao: {time.time()-t:.0f} s')
def _part(objs,index):
    """all objects of a part as flat arrays: corners that agree in place, direction, uv and material are kept once"""
    dg=bpy.context.evaluated_depsgraph_get();Ps=[];off=0
    for o in objs:
        e=o.evaluated_get(dg);d=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg);d.calc_loop_triangles();nt=len(d.loop_triangles)
        if not nt:e.to_mesh_clear();continue
        nl=len(d.loops);co=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',co);co=co.reshape(-1,3);lv=np.empty(nl,np.int32);d.loops.foreach_get('vertex_index',lv);cn=np.empty(nl*3,np.float32);d.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3)
        tl=np.empty(nt*3,np.int32);d.loop_triangles.foreach_get('loops',tl);tm=np.empty(nt,np.int32);d.loop_triangles.foreach_get('material_index',tm)
        uv=np.zeros((nl,2),np.float32)
        if d.uv_layers.active:q=np.empty(nl*2,np.float32);d.uv_layers.active.data.foreach_get('uv',q);uv=q.reshape(-1,2)
        ao=np.ones(len(d.vertices),np.float32);A=d.color_attributes.get('ao')
        if A and A.domain=='POINT':q=np.empty(len(d.vertices)*4,np.float32);A.data.foreach_get('color',q);ao=q.reshape(-1,4)[:,0]
        M=np.array(o.matrix_world,np.float64);co=co@M[:3,:3].T+M[:3,3];Mi=np.linalg.inv(M[:3,:3]).T;cn=cn@Mi.T;cn/=np.linalg.norm(cn,axis=1,keepdims=True)+1e-12
        if np.linalg.det(M[:3,:3])<0:tl=tl.reshape(-1,3)[:,::-1].ravel()
        # how sharp an edge a corner sits on (outward edges only)
        ne=len(d.edges);ev=np.empty(ne*2,np.int32);d.edges.foreach_get('vertices',ev);ev=ev.reshape(-1,2);vn=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('normal',vn);vn=vn.reshape(-1,3);c0=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',c0);c0=c0.reshape(-1,3)
        dv=c0[ev[:,1]]-c0[ev[:,0]];ln=np.linalg.norm(dv,axis=1)+1e-9;cv=((vn[ev[:,1]]-vn[ev[:,0]])*dv).sum(1)/ln**2;acc=np.zeros(len(c0));cnt=np.zeros(len(c0));
        for k in(0,1):np.add.at(acc,ev[:,k],cv);np.add.at(cnt,ev[:,k],1)
        edge=np.clip(acc/np.maximum(cnt,1)*.004,0,1)   # 1: a curve tighter than 4 mm
        names=[m.name if m else None for m in o.data.materials] or [None];mi=np.array([index[n] for n in names],np.int32)[np.clip(tm,0,len(names)-1)]
        lm=np.zeros(nl,np.int32);lm[tl]=np.repeat(mi,3);v=lv
        Ps.append((co[v],cn,uv,ao[v],edge[v],lm,np.full(nl,(hash(o.name)%251)/250.),tl+off));off+=nl;e.to_mesh_clear()
    P,N,U,A,E,M,V=[np.concatenate([p[i] for p in Ps]) for i in range(7)];I=np.concatenate([p[7] for p in Ps])
    return B2G(P).astype(np.float32),B2G(N).astype(np.float32),U,A,E,M,V,I
def pack(name,parts,info=None,ao=.6):
    """parts {'body':[objects],...}. info: anything the film set must know (pivots, places of lamps), JSON. ao: how far the shade reaches, metres (0: leave it as it is)"""
    every=[o for v in parts.values() for o in v]
    if ao:bake_ao(every,ao)
    used=[];[used.append(m.name) for o in every for m in o.data.materials if m and m.name not in used];miss=[n for n in used if n not in MATS];assert not miss,f'not made with mat(): {miss}';index={n:i for i,n in enumerate(used)}
    H=dict(name=name,parts={},mats=[MATS[n] for n in used],info=info or {});blob=[];at=0
    for p,objs in parts.items():
        P,N,U,A,E,M,V,I=_part(objs,index);mn,mx=P.min(0),P.max(0);sz=np.maximum(mx-mn,1e-6)
        q=np.zeros(len(P),np.dtype([('p','<u2',3),('m','u1'),('v','u1'),('n','<i2',2),('uv','<f2',2),('ao','u1'),('e','u1'),('x','<u2')]))
        q['p']=np.round((P-mn)/sz*65535);l=np.abs(N).sum(1,keepdims=True)+1e-12;o=N/l;b=o[:,1]<0;s=lambda a:np.where(a>=0,1,-1);ox=np.where(b,(1-np.abs(o[:,2]))*s(o[:,0]),o[:,0]);oz=np.where(b,(1-np.abs(o[:,0]))*s(o[:,2]),o[:,2])
        q['n']=np.round(np.stack([ox,oz],1)*32767);q['uv']=U;q['ao']=np.round(np.clip(A,0,1)*255);q['e']=np.round(np.clip(E,0,1)*255);q['m']=M;q['v']=np.round(V*255)
        r=q.view(np.uint8).reshape(len(q),-1);k,first,inv=np.unique(r.view([('',r.dtype,r.shape[1])]).ravel(),return_index=True,return_inverse=True)
        order=np.argsort(first);rank=np.empty_like(order);rank[order]=np.arange(len(order));Q=q[first[order]];J=rank[inv.ravel()][I].astype(np.uint32);t=J.reshape(-1,3);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
        vb,ib=Q.tobytes(),t.astype('<u4').tobytes();H['parts'][p]=dict(nv=len(Q),nt=len(t),v=at,i=at+len(vb),mn=mn.tolist(),mx=mx.tolist());at+=len(vb)+len(ib);blob+=[vb,ib]
    h=json.dumps(H).encode();h+=b' '*(-len(h)%4);f=f'{OUT}/{name}.spm.gz'
    with gzip.open(f,'wb',6) as g:g.write(b'SPM1'+struct.pack('<I',len(h))+h);[g.write(b) for b in blob]
    print(f'{name}: {os.path.getsize(f)/1e6:.1f} MB',{k:f"{v['nt']/1e3:.0f}k" for k,v in H['parts'].items()},len(used),'materials');return f
STRIDE=20
def read(name):
    b=gzip.open(f'{OUT}/{name}.spm.gz').read();assert b[:4]==b'SPM1';n=struct.unpack('<I',b[4:8])[0];return json.loads(b[8:8+n]),memoryview(b)[8+n:]
def check(name):
    H,B=read(name);ok=True
    for p,q in H['parts'].items():
        a=np.frombuffer(B,np.uint8,q['nv']*STRIDE,q['v']).reshape(-1,STRIDE);i=np.frombuffer(B,'<u4',q['nt']*3,q['i']);P=np.frombuffer(a[:,:6].tobytes(),'<u2').reshape(-1,3)/65535*(np.array(q['mx'])-q['mn'])+q['mn'];T=P[i.reshape(-1,3)];ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2
        bad=[];(i.max()>=q['nv']) and bad.append('index');(a[:,6].max()>=len(H['mats'])) and bad.append('material');(ar<1e-12).mean()>.02 and bad.append(f'{(ar<1e-12).mean():.1%} triangles without area')
        print(f"  {p:12s} {q['nt']:>9,} triangles  {np.round(q['mn'],3)} .. {np.round(q['mx'],3)}  {ar.sum():.2f} m2  {'BAD '+', '.join(bad) if bad else 'ok'}");ok&=not bad
    return ok
