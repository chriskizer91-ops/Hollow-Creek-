# pictures of the game's truck to measure against (straight on, no perspective) and a few in perspective
import sys;sys.path.insert(0,'..')
from shop import *
import shop
def orth(name,axis,c,w,W=1600,H=800,spp=12,sky='day35plain',turn=.6):
    """straight-on picture: axis 'left right front back top under'; c middle in game coordinates; w width in metres"""
    s=bpy.context.scene;D=dict(right=(0,0,1),left=(0,0,-1),front=(1,0,0),back=(-1,0,0),top=(0,1,0),under=(0,-1,0))[axis]
    old=bpy.data.cameras.new
    e=np.array(c)+np.array(D)*20
    import types
    n0=set(bpy.data.objects);shop.world(sky,turn,1.3);
    cam=bpy.data.cameras.new('cam');cam.type='ORTHO';cam.ortho_scale=w;cam.clip_end=100;o=bpy.data.objects.new('cam',cam);s.collection.objects.link(o)
    o.location=G2B(e).tolist();d=Vector(G2B(np.array(c)-e).tolist());o.rotation_euler=d.to_track_quat('-Z','Y').to_euler();
    if axis in('top','under'):o.rotation_euler=(0,0,0) if axis=='top' else (math.pi,0,0)
    s.camera=o;C=s.cycles;C.samples=spp;C.use_denoising=True;C.max_bounces=4;C.device='CPU';R=s.render;R.threads_mode='FIXED';R.threads=THREADS;R.resolution_x=W;R.resolution_y=H;R.image_settings.file_format='JPEG';R.image_settings.quality=92;s.view_settings.view_transform='AgX';R.filepath=f'{OUT}/{name}.jpg'
    with turn_taking():t=time.time();bpy.ops.render.render(write_still=True)
    for q in set(bpy.data.objects)-n0:bpy.data.objects.remove(q)
    print(name,f'{time.time()-t:.0f}s')
if __name__=='__main__':
    new();[ref(p) for p in('body','bodyG','hood')]
    for a,c,w,H in(('right',(0,1.2,0),5.6,800),('left',(0,1.2,0),5.6,800),('front',(0,1.2,0),2.8,1200),('back',(0,1.2,0),2.8,1200),('top',(0,1,0),5.6,800)):
        orth('ref-o-'+a,a,c,w,1600,H if H==800 else 1200)
