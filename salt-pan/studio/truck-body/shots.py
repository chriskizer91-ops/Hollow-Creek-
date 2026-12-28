"""pictures by the shop's own painter: python3 shots.py [-w 960] [-h 432] [-s 32] [-k kits] [-x parts left out] view[:sky[:turn]] ..."""
import sys
from scene import *
V=dict(
 # six sides
 front=dict(eye=(9.5,1.35,0),look=(0,1.36,0),fov=40),back=dict(eye=(-9.5,1.35,0),look=(0,1.36,0),fov=40),right=dict(eye=(0,1.40,11.5),look=(0,1.36,0),fov=33),left=dict(eye=(0,1.40,-11.5),look=(0,1.36,0),fov=33),top=dict(eye=(0,13.0,.02),look=(0,1.2,0),fov=31),above=dict(eye=(.02,13.0,.0),look=(0,1.2,0),fov=26),three=dict(eye=(5.9,1.45,4.1),look=(.10,1.42,0),fov=46),
 threeback=dict(eye=(-6.0,1.65,3.9),look=(-.20,1.42,0),fov=46),
 # as a film would take them
 post=dict(eye=(1.55,2.25,1.75),look=(.30,1.80,.66),fov=30),rearpost=dict(eye=(-3.35,2.35,1.75),look=(-2.12,1.72,.70),fov=34),doors=dict(eye=(1.90,1.42,2.05),look=(-.20,1.22,.90),fov=34),
 lamp=dict(eye=(3.05,1.32,1.10),look=(2.32,1.14,.60),fov=36),nose=dict(eye=(3.75,1.05,1.35),look=(2.30,1.02,.18),fov=40),winch=dict(eye=(3.10,1.02,.42),look=(2.60,.86,.02),fov=36),bonnet=dict(eye=(3.35,1.75,1.55),look=(1.45,1.32,.05),fov=42),door=dict(eye=(1.55,1.50,1.85),look=(.10,1.25,.86),fov=40),handle=dict(eye=(.42,1.42,1.42),look=(-.02,1.27,.90),fov=36),mirror=dict(eye=(1.55,1.62,1.85),look=(.72,1.45,.95),fov=34),
 driver=dict(eye=(1.05,1.72,-1.80),look=(-.08,1.66,-.40),fov=30),driverface=dict(eye=(.55,1.78,-1.05),look=(-.18,1.78,-.38),fov=26),through=dict(eye=(2.35,1.85,-.75),look=(-.10,1.62,-.25),fov=30),inside=dict(eye=(-.62,1.80,.10),look=(.70,1.36,-.16),fov=62),hands=dict(eye=(-.02,1.74,-.12),look=(.38,1.38,-.40),fov=52),dash=dict(eye=(-.05,1.72,-.33),look=(.50,1.29,-.38),fov=36),
 seats=dict(eye=(.55,1.80,.52),look=(-.80,1.25,-.10),fov=60),load=dict(eye=(-1.55,1.93,-.40),look=(-1.95,1.05,.10),fov=66),
 rack=dict(eye=(1.55,2.55,1.65),look=(-.55,2.12,.10),fov=40),rlamp=dict(eye=(.70,2.42,.95),look=(-.15,2.19,.32),fov=36),taillamp=dict(eye=(-3.05,1.42,1.40),look=(-2.32,1.24,.72),fov=36),gate=dict(eye=(-3.7,1.45,1.05),look=(-2.30,1.20,.05),fov=42),spare=dict(eye=(-3.35,.95,.95),look=(-2.55,.85,.25),fov=40),sill=dict(eye=(1.75,.95,1.75),look=(.45,.80,.92),fov=42),snorkel=dict(eye=(1.95,1.75,2.05),look=(.72,1.62,.85),fov=38),screen=dict(eye=(2.35,1.85,1.15),look=(.75,1.52,.05),fov=40),cowl=dict(eye=(1.75,1.70,.80),look=(.98,1.42,.10),fov=38),flare=dict(eye=(2.75,.95,1.95),look=(1.75,.95,.92),fov=40),rearside=dict(eye=(-2.9,1.55,2.3),look=(-1.7,1.35,.80),fov=42))
def daylight_through_glass():
    """the shop's painter lets no sun through bent glass (it would need caustics); for these pictures the panes let light pass straight on to what lies behind them"""
    for n,k in mats.M.items():
        if k['kind'] not in('glass','lens'):continue
        T=bpy.data.materials[n].node_tree;N,L=T.nodes,T.links;b=N['Principled BSDF'];o=[x for x in N if x.type=='OUTPUT_MATERIAL'][0];p=N.new('ShaderNodeLightPath');t=N.new('ShaderNodeBsdfTransparent');c=k['color'];g=1. if k['kind']=='glass' and max(c)>.5 else .55;t.inputs[0].default_value=(*[max(x,.02)**.5*g if n!='glass' else .92 for x in c],1);m=N.new('ShaderNodeMixShader');a=N.new('ShaderNodeMath');a.operation='MAXIMUM';L.new(p.outputs['Is Shadow Ray'],a.inputs[0]);L.new(p.outputs['Is Diffuse Ray'],a.inputs[1]);L.new(a.outputs[0],m.inputs[0]);L.new(b.outputs[0],m.inputs[1]);L.new(t.outputs[0],m.inputs[2]);L.new(m.outputs[0],o.inputs['Surface'])
def wheels():
    """the game's own wheels, only so that the truck does not hang in the air on the pictures: they belong to the chassis"""
    from mathutils import Matrix
    for x in(1.53,-1.36):
        for z in(.87,-.87):
            for part in('wheel','brake'):o=shop.ref(part);o.matrix_world=Matrix.Translation(shop.G2B((x,.457,z)).tolist())@(Matrix.Rotation(0 if z>0 else 3.14159265,4,'Z'))
def chassis(dy=0.,only=('under','frame','axles','wheel')):
    """the chassis maker's frame, engine, axles and wheels, to see the body where it will stand; dy: how far the wheels are pushed up"""
    import gzip,struct,json
    from mathutils import Matrix
    D=os.path.dirname(os.path.abspath(__file__))+'/../truck-chassis/out/';DT=np.dtype([('p','<u2',3),('m','u1'),('v','u1'),('n','<i2',2),('uv','<f2',2),('ao','u1'),('e','u1'),('x','<u2')]);W=[(x,.457+dy,z) for x in(1.53,-1.36) for z in(.87,-.87)]
    for f,pl in[q for q in(('under',{}),('frame',{}),('axles',dict(axleF=[(1.53,.457+dy,0)],axleR=[(-1.36,.457+dy,0)])),('wheel',dict(tyre=W,rim=W,disc=W))) if q[0] in only]:
        b=gzip.open(D+f'truck-{f}.spm.gz').read();n=struct.unpack('<I',b[4:8])[0];H=json.loads(b[8:8+n]);B=memoryview(b)[8+n:]
        for k in H['mats']:
            if 'ch_'+k['name'] not in shop.MATS:shop.mat('ch_'+k['name'],k['kind'],k['color'],k['metal'],k['rough'],coat=k.get('coat',0),bump=k.get('bump'))
        for p,q in H['parts'].items():
            if f in('axles','wheel') and p not in pl:continue
            a=np.frombuffer(B,DT,q['nv'],q['v']);F=np.frombuffer(B,'<u4',q['nt']*3,q['i']).reshape(-1,3).astype(np.int32);V=a['p']/65535*(np.array(q['mx'])-q['mn'])+q['mn'];o=a['n']/32767.;N=np.stack([o[:,0],1-np.abs(o).sum(1),o[:,1]],1);t=np.maximum(-N[:,1],0);N[:,0]-=np.sign(N[:,0])*t;N[:,2]-=np.sign(N[:,2])*t;N/=np.maximum(np.linalg.norm(N,axis=1),1e-6)[:,None]
            d=bpy.data.meshes.new('ch_'+p);nt=len(F);d.vertices.add(len(V));d.vertices.foreach_set('co',shop.G2B(V).astype(np.float32).ravel());d.loops.add(nt*3);d.loops.foreach_set('vertex_index',F.ravel());d.polygons.add(nt);d.polygons.foreach_set('loop_start',np.arange(nt,dtype=np.int32)*3);d.polygons.foreach_set('use_smooth',np.ones(nt,bool))
            for k in H['mats']:d.materials.append(bpy.data.materials['ch_'+k['name']])
            d.polygons.foreach_set('material_index',a['m'][F[:,0]].astype(np.int32));d.update(calc_edges=True);g=d.attributes.new('custom_normal','FLOAT_VECTOR','POINT');g.data.foreach_set('vector',shop.G2B(N).astype(np.float32).ravel())
            for at in pl.get(p,[(0,0,0)]):o=bpy.data.objects.new('ch_'+p,d);bpy.context.scene.collection.objects.link(o);o.matrix_world=Matrix.Translation(shop.G2B(at).tolist())@(Matrix.Rotation(3.14159265 if at[2]<0 else 0,4,'Z'))
if __name__=='__main__':
    a=sys.argv[1:];o=dict(w=960,h=432,s=32,k=','.join(KITS),x='')
    while a and a[0].startswith('-') and len(a[0])==2:o[a[0][1:]]=a[1];a=a[2:]
    import time;t=time.time();build(o['k'].split(','),o['x'].split(','));daylight_through_glass();o.get('n') or (chassis(float(o['c'].split(':')[0]),(o['c']+':under,frame,axles,wheel').split(':')[1].split(',')) if 'c' in o else wheels());print(f'built in {time.time()-t:.0f} s',flush=True)
    for v in a:
        q=v.split(':');k=dict(V[q[0]]) if q[0] in V else dict(zip(('eye','look','fov'),[tuple(map(float,x.split(','))) for x in q[0].split('/')]));k['fov']=k['fov'][0] if isinstance(k['fov'],tuple) else k['fov'];q[0]=q[0] if q[0] in V else o.get('t','free');sky=q[1] if len(q)>1 else 'day4';turn=float(q[2]) if len(q)>2 and q[2] else k.pop('turn',.9 if k['eye'][0]>0 else 2.4);k.pop('turn',0)
        k.setdefault('expo',float(q[3]) if len(q)>3 else float(o.get('e',-.55)));shop.view(o.get('p','s_')+q[0]+('' if len(q)<2 else '_'+q[1]),sky=sky,turn=turn,W=int(o['w']),H=int(o['h']),spp=int(o['s']),**k);sys.stdout.flush()
