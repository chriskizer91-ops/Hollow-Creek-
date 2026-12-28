"""from the kits (out/k_*.npz) to Blender's objects"""
import os,sys,json
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy,numpy as np
import shop,geo,mats
from shop import G2B,B2G
KITS='shell glass nose tail trim rack cabin driver'.split()
STEER=dict(centre=[.28,1.405,-.38],axis=[-.8821,.4711,0.],up=[.4711,.8821,0.],right=[0.,0.,1.])
def steer_matrix():
    """the wheel's own frame (x right, y up, z to the driver) in Blender's world"""
    from mathutils import Matrix
    R=np.stack([STEER['right'],STEER['up'],STEER['axis']],1);R=R/np.linalg.norm(R,axis=0);G=np.array([[1,0,0],[0,0,-1],[0,1,0.]]);B=G@R@G.T;c=G@np.array(STEER['centre']);M=np.eye(4);M[:3,:3]=B;M[:3,3]=c;return Matrix(M.tolist())
def directed(m):
    """does the finish of this material run in a direction? Only then its corners keep their uv (saves a tenth of the file)"""
    k=mats.M[m];return k['kind'] in('cloth','wood','leather') or (k.get('bump') or {}).get('type') in('weave','brushed','fibre') or bool(k.get('tex'))
def obj(name,m,g):
    V=G2B(g.V).astype(np.float32);N=G2B(g.N).astype(np.float32);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;F=g.F.astype(np.int32);nt=len(F);d=bpy.data.meshes.new(name);d.vertices.add(len(V));d.vertices.foreach_set('co',V.ravel());d.loops.add(nt*3);d.loops.foreach_set('vertex_index',F.ravel());d.polygons.add(nt);d.polygons.foreach_set('loop_start',np.arange(nt,dtype=np.int32)*3);d.polygons.foreach_set('use_smooth',np.ones(nt,bool))
    if directed(m):u=d.uv_layers.new(name='uv');u.data.foreach_set('uv',g.UV[F.ravel()].astype(np.float32).ravel())
    d.materials.append(bpy.data.materials[m]);d.update(calc_edges=True);a=d.attributes.new('custom_normal','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',N.ravel());o=bpy.data.objects.new(name,d);bpy.context.scene.collection.objects.link(o);return o
def build(kits=KITS,skip=()):
    """returns {part: [objects]}; the steering wheel stands where it belongs in the truck"""
    shop.new();mats.make();P={}
    for k in kits:
        for i,(p,n,m,g) in enumerate(geo.kit(k)):
            if p in skip:continue
            o=obj(f'{k}/{n}',m,g);P.setdefault(p,[]).append(o)
            if p=='steer':o.matrix_world=steer_matrix()
    bpy.context.view_layer.update();return P
if __name__=='__main__':
    P=build(['driver']);o=P['steer'][0];d=o.data;n=np.empty(len(d.loops)*3,np.float32);d.corner_normals.foreach_get('vector',n);k=[g for g in geo.kit('driver') if g[0]=='steer'][0][3];print('normals kept within',np.abs(n.reshape(-1,3)-G2B(k.N)[k.F.ravel()]).max());print(shop.bbox(o))
