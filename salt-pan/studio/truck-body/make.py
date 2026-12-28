"""THE TRUCK'S BODY WITH ITS CABIN, from nothing to out/truck-body.spm.gz:   python3 make.py
Each file p_*.py makes one group of pieces and keeps it in out/k_*.npz, so one can be made again without the others:   python3 make.py trim rack   (then everything is packed again)
   surf.py    the one smooth skin the whole outside is cut from            geo.py     sheets with folded edges, bars, turned parts, plates, bolts, welds, rope, letters, nets
   lines.py   the lines shared by several files (gaps, windows, lamps)     lamps.py   lamps with cup, bulb and ribbed lens; shackle; badge
   mats.py    the materials      scene.py  pieces to Blender's objects      shots.py  pictures      look.py, quick.*  a fast look while working      lint.py  finds triangles turned the wrong way"""
import os,sys,subprocess,time
HERE=os.path.dirname(os.path.abspath(__file__));os.chdir(HERE)
os.environ.setdefault('OUT',HERE+'/out');os.environ.setdefault('THREADS','2')
if os.environ.get('PYTHONHASHSEED')!='0':os.environ['PYTHONHASHSEED']='0';os.execv(sys.executable,[sys.executable]+sys.argv)      # the same numbers every time
PARTS='shell driver nose rack trim cabin tail glass'.split()
def make_kits(names):
    """two files at a time"""
    os.makedirs(os.environ['OUT'],exist_ok=True);todo=list(names);run=[];env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    while todo or run:
        while todo and len(run)<2:n=todo.pop(0);run.append((n,time.time(),subprocess.Popen([sys.executable,f'p_{n}.py'],env=env)))
        for r in run[:]:
            if r[2].poll() is not None:
                assert r[2].returncode==0,f'p_{r[0]}.py stopped with a fault';print(f'  {r[0]}: {time.time()-r[1]:.0f} s',flush=True);run.remove(r)
        time.sleep(.3)
def lamp(at,look,size,switch,both=True):
    """place, direction, half width and half height of the shining face"""
    L=[dict(at=[float(a) for a in at],look=[float(a) for a in look],size=[float(a) for a in size],switch=switch)]
    if both:L.append(dict(at=[at[0],at[1],-at[2]],look=[look[0],look[1],-look[2]],size=list(size),switch=switch))
    return L
def info():
    import json
    from scene import STEER
    t=json.load(open(os.environ['OUT']+'/tails.json'))
    return dict(
        about='body frame: x forward, y up, z to the right, metres, y=0 the ground at rest',
        body=dict(pivot=[0,0,0]),
        hood=dict(hinge=[1.036,1.400,0],axis=[0,0,1],open=55,note='drawn shut, in the body frame. To open: turn about axis through hinge, plus lifts the front edge; at most 55 degrees'),
        steer=dict(STEER,radius=.187,note='own frame: x right, y up, z to the driver. Place: centre + x*right + y*up + z*axis. Steering to the right is a turn by minus the angle about z. The hands of the driver are fixed 17 degrees above the middle: with the driver in the picture keep the wheel within 12 degrees either way, or leave the driver out'),
        cabin=dict(note='body frame, does not move'),driver=dict(note='body frame, seated on the left, hands at the wheel, belt on. Leave the part out for an empty truck'),
        ropes={f'ropes_{i}':dict(pivot=p,rest='hangs down along -y',swing=35,note='loose end of a strap on the roof rack, in the body frame; swing it about the pivot, about x and z') for i,p in enumerate(t)},
        glass=dict(note='all panes, 4 mm thick, two faces and edges; front three clear, rear side and tailgate dark'),
        eye=[-.10,1.830,-.380],mirrors=[dict(at=[.713,1.521,1.073],look=[-.872,.090,-.480],size=[.082,.067]),dict(at=[.694,1.521,-1.071],look=[-.938,.137,.319],size=[.082,.067]),dict(at=[.108,1.880,-.007],look=[-.862,-.111,-.495],size=[.114,.023])],
        lamps=lamp([2.362,1.185,.565],[1,-.02,0],[.057,.057],'head')+lamp([2.357,1.185,.715],[1,-.02,0],[.057,.057],'head')+lamp([2.345,1.072,.669],[1,0,.2],[.169,.017],'amber')+lamp([2.226,.875,.898],[0,0,1],[.052,.020],'amber')+lamp([.790,1.495,1.130],[1,0,0],[.042,.007],'amber')
             +lamp([2.592,.964,.600],[1,-.03,.05],[.034,.034],'ditch')+lamp([1.060,1.486,.855],[1,-.05,.10],[.047,.047],'ditch')+[q for z in(.17,.50) for q in lamp([-.127,2.223,z],[1,-.06,0],[.046,.046],'roof')]
             +lamp([-2.330,1.338,.760],[-1,0,.1],[.085,.065],'tail')+lamp([-2.330,1.338,.760],[-1,0,.1],[.085,.065],'brake')+lamp([-2.356,1.248,.765],[-1,0,.1],[.095,.023],'amber')+lamp([-2.366,1.191,.726],[-1,0,0],[.051,.029],'reverse')+lamp([-2.225,.940,.908],[0,0,1],[.067,.022],'tail')+lamp([-2.349,1.260,.095],[0,-1,0],[.022,.009],'tail')+lamp([-2.170,1.993,0],[-1,-.10,0],[.206,.007],'brake',False),
        switches=dict(head='the two pairs of head lamps',amber='front corner, mirror and rear turn lamps',tail='rear lamps, side markers, plate lamps',brake='rear lamps and the strip on the roof edge',reverse='the clear rear panes',roof='four lamps on the rack',ditch='two on the bonnet edge, two on the bumper'),
        carries='instruments and radio (materials gauge marks, gauge needle, display text) shine by themselves whenever the ignition is on')
def joined(objs):
    """one big copy of many objects, where they stand: the shop bakes object by object and lays out the whole scene anew for each, so a thousand pieces would take hours"""
    import numpy as np,bpy
    V=[];F=[];N=[];o=0
    for q in objs:
        d=q.data;n=len(d.vertices);v=np.empty(n*3,np.float32);d.vertices.foreach_get('co',v);w=np.empty(n*3,np.float32);d.attributes['custom_normal'].data.foreach_get('vector',w);f=np.empty(len(d.loops),np.int32);d.loops.foreach_get('vertex_index',f);M=np.array(q.matrix_world);V.append(v.reshape(-1,3)@M[:3,:3].T+M[:3,3]);N.append(w.reshape(-1,3)@M[:3,:3].T);F.append(f+o);o+=n
    V=np.concatenate(V).astype(np.float32);N=np.concatenate(N).astype(np.float32);F=np.concatenate(F).astype(np.int32);nt=len(F)//3;d=bpy.data.meshes.new('all');d.vertices.add(len(V));d.vertices.foreach_set('co',V.ravel());d.loops.add(len(F));d.loops.foreach_set('vertex_index',F);d.polygons.add(nt);d.polygons.foreach_set('loop_start',np.arange(nt,dtype=np.int32)*3);d.polygons.foreach_set('use_smooth',np.ones(nt,bool));d.update(calc_edges=True);a=d.attributes.new('custom_normal','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',N.ravel());b=bpy.data.objects.new('all',d);bpy.context.scene.collection.objects.link(b);return b
def calm(c,o,rounds=5):
    """takes the grain out of the shade: every corner moves towards its neighbours that look the same way and lie within a few centimetres"""
    import numpy as np
    d=o.data;n=len(c);e=np.empty(len(d.edges)*2,np.int32);d.edges.foreach_get('vertices',e);i,j=e.reshape(-1,2).T;V=np.empty(n*3,np.float32);d.vertices.foreach_get('co',V);V=V.reshape(-1,3);N=np.empty(n*3,np.float32);d.attributes['custom_normal'].data.foreach_get('vector',N);N=N.reshape(-1,3)
    w=np.clip((N[i]*N[j]).sum(1),0,1)**12*np.exp(-((V[i]-V[j])**2).sum(1)/.02**2);k=np.bincount(i,w,n)+np.bincount(j,w,n)+1.
    for _ in range(rounds):c=(c+np.bincount(i,w*c[j],n)+np.bincount(j,w*c[i],n))/k
    return c.astype(np.float32)
def shade(one,man):
    """how open every corner lies to the sky: the truck without its driver, and, forty metres aside, the driver in a truck of his own; both in one go"""
    import numpy as np,bpy,shop
    from mathutils import Vector
    box=lambda L:(lambda v:(v.min(0),v.max(0)))(np.concatenate([np.array([o.matrix_world@Vector(q) for q in o.bound_box]) for o in L]));lo,hi=box(man);near=[o for o in one if (lambda p,q:np.all(p<hi+.6) and np.all(q>lo-.6))(*box([o]))]
    a,b,c=joined(one),joined(man),joined(near);b.location.y=c.location.y=40.;c.name='round him';bpy.context.view_layer.update();shop.bake_ao([a,b],.6,spp=8)      # each corner is met by about six triangles: 48 looks each, then calmed
    for o,objs in((a,one),(b,man)):
        v=np.empty(len(o.data.vertices)*4,np.float32);o.data.color_attributes['ao'].data.foreach_get('color',v);v=calm(v.reshape(-1,4)[:,0],o);at=0
        for q in objs:n=len(q.data.vertices);l=q.data.color_attributes.new('ao','FLOAT_COLOR','POINT');w=np.ones((n,4),np.float32);w[:,:3]=v[at:at+n,None];l.data.foreach_set('color',w.ravel());at+=n
    for x in(a,b,c):m=x.data;bpy.data.objects.remove(x);bpy.data.meshes.remove(m)
def tidy(f):
    """the same file, a fifth smaller: triangles in an order that packs well, and no digits that nobody can see (directions to .01 degrees on shiny and .05 on dull materials, shade in 64 steps)"""
    import gzip,struct,json,numpy as np
    b=gzip.open(f).read();n=struct.unpack('<I',b[4:8])[0];H=json.loads(b[8:8+n]);B=memoryview(b)[8+n:];DT=np.dtype([('p','<u2',3),('m','u1'),('v','u1'),('n','<i2',2),('uv','<f2',2),('ao','u1'),('e','u1'),('x','<u2')]);dull=np.array([k['rough']>.30 and not k.get('coat') for k in H['mats']]);at=0;blob=[]
    for p,q in H['parts'].items():
        a=np.frombuffer(B,DT,q['nv'],q['v']).copy();T=np.frombuffer(B,'<u4',q['nt']*3,q['i']).reshape(-1,3);s=np.where(dull[a['m']],16,4)[:,None];a['n']=np.clip(np.round(a['n']/s)*s,-32764,32764);a['ao']=np.minimum(np.round(a['ao']/4.)*4,255)+(a['ao']>253)*0;a['e']=np.minimum(np.round(a['e']/8.)*8,255)
        T=T[np.arange(len(T))[:,None],(np.arange(3)[None]+(T.argmax(1)+1)[:,None])%3];T=T[np.argsort(T[:,2],kind='stable')];vb,ib=a.tobytes(),T.astype('<u4').tobytes();q['v']=at;q['i']=at+len(vb);at+=len(vb)+len(ib);blob+=[vb,ib]
    h=json.dumps(H).encode();h+=b' '*(-len(h)%4)
    with open(f,'wb') as o:
        with gzip.GzipFile('','wb',6,o,mtime=0) as g:g.write(b'SPM1'+struct.pack('<I',len(h))+h);[g.write(x) for x in blob]
    print(f'  tidy: {os.path.getsize(f)/1e6:.1f} MB',flush=True)
def finish():
    import scene,shop
    t=time.time();P=scene.build();print(f'  scene: {time.time()-t:.0f} s',flush=True)
    # panes and lenses must not darken what lies behind them, nor the driver the seat (he can be left out); panes stay open (1)
    every=[o for v in P.values() for o in v]
    for o in every:o.hide_render=True
    clear=lambda o:any(scene.mats.M[m.name]['kind'] in('glass','lens') for m in o.data.materials);man=P['driver'];one=[o for o in every if not clear(o) and o.name not in {x.name for x in man}]
    shade(one,[o for o in man if not clear(o)]);print(f'  shade: {time.time()-t:.0f} s',flush=True)
    for o in P['steer']:o.matrix_world.identity()
    order=['body','glass','hood','cabin','steer','driver']+sorted(k for k in P if k.startswith('ropes'));assert set(order)==set(P),set(P)
    shop.pack('truck-body',{k:P[k] for k in order},info(),ao=0);tidy(os.environ['OUT']+'/truck-body.spm.gz');assert shop.check('truck-body'),'not good'
if __name__=='__main__':
    t0=time.time();a=[x for x in sys.argv[1:] if not x.startswith('-')]
    make_kits(a or ([] if '-pack' in sys.argv else PARTS));finish();print(f'done in {(time.time()-t0)/60:.1f} minutes')
