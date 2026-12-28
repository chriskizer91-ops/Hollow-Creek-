"""COMMON TOOLS for the plants. All sums here are in the game's coordinates (x forward, y up, z right, metres); obj() turns them into Blender's.

   Geo             collects corners, faces, uv and materials of one loose piece and makes it an object
   tube, sweep     a body drawn along a line, with a cross section that may change on the way
   rods            many thin elastic rods at once, bent by their own weight (fronds, leaflets, reed leaves, stalks)
   tile, fbm3      soft random fields: pictures that repeat sideways, and in space
   numbered(k,b)   an object's name for which pack() writes the piece number k into the corner's 'vary' byte (see PIECES)
   leafy()         a material for thin leaves; only the preview's nodes differ from mat(): light passes through the sheet

PIECES. pack() gives every object one byte, round(hash(name)%251/250*255). numbered(k) looks for a name with hash%251==(k*97)%251, so
the byte is a number we know, spread over 0..255 (good as a random number too). byte_of(k) is that byte. renumber() before pack(), verify.py after it."""
import gzip,os,sys,math
HERE=os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('OUT',os.path.join(HERE,'out'));os.environ.setdefault('THREADS','2')
sys.path.insert(0,os.path.dirname(HERE))
from shop import *
import shop
import numpy as np
PI=math.pi;TA=2*PI
def cl(x,a=0.,b=1.):return np.clip(x,a,b)
def ss(a,b,x):
    x=np.clip((np.asarray(x,np.float64)-a)/(b-a),0,1);return x*x*(3-2*x)
def mix(a,b,t):return a+(b-a)*t
def nrm(a):
    a=np.asarray(a,np.float64);return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
def rot(v,ax,an):
    """v turned about the unit direction ax by an (Rodrigues); all may be arrays"""
    c=np.cos(an)[...,None] if np.ndim(an) else np.cos(an);s=np.sin(an)[...,None] if np.ndim(an) else np.sin(an)
    return v*c+np.cross(ax,v)*s+ax*(np.sum(ax*v,-1,keepdims=True))*(1-c)
def p3(*a):
    """places from their parts, whatever their shapes"""
    return np.stack(np.broadcast_arrays(*a),-1)
def lin2srgb(c):
    c=np.clip(c,0,1);return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
# ---------- piece numbers ----------
def byte_of(k):return int(round(((k*97)%251)/250.*255))
def numbered(k,base,after=-1):
    """Python salts hash() anew in every process, so the name carries its number (~k) and renumber() finds the fitting ending again in the process that packs"""
    want=(k*97)%251;n=after+1
    while hash(f'{base}~{k}.{n}')%251!=want:n+=1
    return f'{base}~{k}.{n}'
def renumber(objs):
    """just before pack(): every object gets a name whose hash, in this very process, is its number; those without one are numbered in their order"""
    import re
    for i,o in enumerate(objs):
        m=re.match(r'(.*)~(\d+)\.',o.name);base,k=(m[1],int(m[2])) if m else (o.name.replace('.','_'),i%251);n=-1
        while True:
            w=numbered(k,base,n);o.name=w
            if o.name==w:break
            n=int(w.rsplit('.',1)[1])
# ---------- noise ----------
def _w(n,m,wrap):
    x=(np.arange(n)+.5)/n*m;i=np.floor(x).astype(int);f=(x-i).astype(np.float32)
    w=np.stack([(1-f)**3/6,(3*f**3-6*f**2+4)/6,(-3*f**3+3*f**2+3*f+1)/6,f**3/6]);idx=np.stack([i-1,i,i+1,i+2]);idx=idx%m if wrap else np.clip(idx,0,m-1);return idx,w
def tile(H,W,ny,nx,rng,wrapy=False):
    """a soft random picture H x W with ny x nx lumps, about -1..1; it repeats sideways"""
    ny=max(1,int(ny));nx=max(1,int(nx));G=rng.uniform(-1,1,(ny,nx)).astype(np.float32);ix,wx=_w(W,nx,True);iy,wy=_w(H,ny,wrapy)
    A=sum(G[:,ix[k]]*wx[k] for k in range(4));return sum(A[iy[k]]*wy[k][:,None] for k in range(4))*1.7
def tfbm(H,W,ny,nx,rng,o=4,g=.5):
    r=0;a=1.;t=0
    for i in range(o):r=r+a*tile(H,W,ny*2**i,nx*2**i,rng);t+=a;a*=g
    return r/t*1.3
def _h3(i,j,k,s):
    h=(i.astype(np.uint32)*np.uint32(73856093))^(j.astype(np.uint32)*np.uint32(19349663))^(k.astype(np.uint32)*np.uint32(83492791))^np.uint32((s*2654435761)&0xffffffff)
    h=(h^(h>>np.uint32(13)))*np.uint32(0x85EBCA6B);h=(h^(h>>np.uint32(16)))*np.uint32(0xC2B2AE35);h^=h>>np.uint32(15);return h.astype(np.float64)/4294967295.
def noise3_py(P,seed=0):
    P=np.asarray(P,np.float64);i=np.floor(P).astype(np.int64);f=P-i;u=f*f*f*(f*(f*6-15)+10);r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                w=(u[...,0] if a else 1-u[...,0])*(u[...,1] if b else 1-u[...,1])*(u[...,2] if c else 1-u[...,2]);r=r+w*_h3(i[...,0]+a,i[...,1]+b,i[...,2]+c,seed)
    return r*2-1
def _noise_c():
    """tools/noise.c, made once (without a compiler the slow one above does the same)"""
    import ctypes,subprocess;t=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tools');b,s=t+'/noise.bin',t+'/noise.c'
    try:
        if not os.path.exists(b) or os.path.getmtime(b)<os.path.getmtime(s):x=f'{b}.{os.getpid()}';subprocess.check_call(['gcc','-O3','-ffp-contract=off','-shared','-fPIC','-o',x,s,'-lm']);os.replace(x,b)
        f=ctypes.CDLL(b).noise3;f.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int64,ctypes.c_uint32];f.restype=None;return f
    except Exception:return None
_NC=_noise_c()
def noise3(P,seed=0):
    if _NC is None:return noise3_py(P,seed)
    P=np.ascontiguousarray(P,np.float64);r=np.empty(P.shape[:-1]);_NC(P.ctypes.data,r.ctypes.data,r.size,(int(seed)*2654435761)&0xffffffff);return r if r.ndim else float(r)
def fbm3(P,seed=0,o=4,g=.5):
    r=0;a=1.;t=0;P=np.asarray(P,np.float64)
    for k in range(o):r=r+a*noise3(P*2**k+k*17.3,seed+k);t+=a;a*=g
    return r/t*1.5
# ---------- pictures ----------
def save_rgb(name,lin,q=93):
    """lin: linear colours H x W x 3, row 0 is v=0 (the bottom of the picture)"""
    from PIL import Image
    Image.fromarray((lin2srgb(lin[::-1])*255+.5).astype(np.uint8)).save(f'{OUT}/{name}',quality=q,subsampling=0) if name.endswith('jpg') else Image.fromarray((lin2srgb(lin[::-1])*255+.5).astype(np.uint8)).save(f'{OUT}/{name}')
    return name
def save_gray(name,h,q=93):
    from PIL import Image
    a=(np.clip(h[::-1],0,1)*255+.5).astype(np.uint8);Image.fromarray(a).save(f'{OUT}/{name}',quality=q) if name.endswith('jpg') else Image.fromarray(a).save(f'{OUT}/{name}')
    return name
# ---------- shapes ----------
class Geo:
    def __init__(s):s.V=[];s.F=[];s.U=[];s.M=[];s.N=[];s.A=[];s.n=0
    def add(s,V,F,uv=None,uvc=None,m=0,N=None,ao=None,wrap=False):
        """V corners, F faces (n x 3 or n x 4, one array), uv one pair a corner point or uvc one pair a corner of each face, N directions a corner point, ao 0..1 how open it lies (fine hollows only).
           wrap: the picture repeats, so whole numbers are taken off every face: the file keeps half floats, and those know nothing smaller than 1/16 beyond 64"""
        V=np.asarray(V,np.float64).reshape(-1,3);F=np.asarray(F,np.int64)
        if not len(F):return s
        if uvc is None:uvc=np.zeros(F.shape+(2,)) if uv is None else np.asarray(uv,np.float64).reshape(-1,2)[F]
        if wrap:uvc=np.asarray(uvc,np.float64);uvc=uvc-np.floor(uvc.min(1,keepdims=True)+1e-6)
        s.V.append(V);s.F.append(F+s.n);s.U.append(np.asarray(uvc).reshape(-1,2));s.M.append(np.full(len(F),m) if np.ndim(m)==0 else np.asarray(m));s.N.append(None if N is None else np.asarray(N));s.A.append(None if ao is None else np.broadcast_to(np.asarray(ao,np.float32),(len(V),)) if np.ndim(ao)<2 else np.asarray(ao,np.float32).ravel());s.n+=len(V);return s
    def join(s,o):
        for V,F,U,M,N,A in zip(o.V,o.F,o.U,o.M,o.N,o.A):
            s.V.append(V);s.F.append(F+s.n);s.U.append(U);s.M.append(M);s.N.append(N);s.A.append(A)
        s.n+=o.n;return s
    def corners(s):return np.concatenate(s.V)
    def tris(s):return sum(len(f)*(f.shape[1]-2) for f in s.F)
    def obj(s,name,mats,smooth=True,sharp=None):
        """mats: names in the order of the numbers m"""
        d=bpy.data.meshes.new(name);V=np.concatenate(s.V);d.vertices.add(len(V));d.vertices.foreach_set('co',G2B(V).astype(np.float32).ravel())
        L=np.concatenate([f.ravel() for f in s.F]);tot=np.concatenate([np.full(len(f),f.shape[1]) for f in s.F]);st=np.concatenate([[0],np.cumsum(tot)[:-1]])
        d.loops.add(len(L));d.loops.foreach_set('vertex_index',L.astype(np.int32));d.polygons.add(len(tot));d.polygons.foreach_set('loop_start',st.astype(np.int32))
        for m in mats:d.materials.append(bpy.data.materials[m])
        d.polygons.foreach_set('material_index',np.concatenate(s.M).astype(np.int32))
        l=d.uv_layers.new(name='uv');l.data.foreach_set('uv',np.concatenate(s.U).astype(np.float32).ravel())
        d.update(calc_edges=True);d.shade_smooth() if smooth else d.shade_flat()
        if sharp:d.set_sharp_from_angle(angle=math.radians(sharp))
        if any(n is not None for n in s.N):   # (pieces that brought no directions keep those of their own faces)
            vn=np.empty(len(V)*3,np.float32);d.vertices.foreach_get('normal',vn);vn=B2G(vn.reshape(-1,3));k=0
            for v,n in zip(s.V,s.N):
                if n is not None:ok=np.sum(n*n,1)>.25;vn[k:k+len(v)][ok]=n[ok]      # (one without length keeps that of its faces)
                k+=len(v)
            d.normals_split_custom_set_from_vertices(G2B(vn).astype(np.float32))
        o=bpy.data.objects.new(name,d);bpy.context.scene.collection.objects.link(o)
        if any(a is not None for a in s.A):hollow(o,np.concatenate([np.ones(len(v),np.float32) if a is None else a for v,a in zip(s.V,s.A)]))
        return o
def frames(P,up=(0,1,0),T=None):
    """directions along a line that do not spin: T along, N (starts as near to up as it can), B=T x N"""
    P=np.asarray(P,np.float64)
    if T is None:T=nrm(np.gradient(P,axis=0))
    n=np.asarray(up,np.float64)-T[0]*np.dot(up,T[0])
    if np.linalg.norm(n)<1e-3:n=np.cross(T[0],(.3,.1,1.))
    N=np.zeros_like(P);N[0]=nrm(n)
    for i in range(1,len(P)):
        v=N[i-1]-T[i]*np.dot(N[i-1],T[i]);N[i]=v/(np.linalg.norm(v)+1e-12)
    return T,N,np.cross(T,N)
def grid(n,k,closed=True):
    """faces of n rings of k corners, seen from outside when the ring runs from N to B about T"""
    i=np.arange(n-1)[:,None]*k;j=np.arange(k if closed else k-1)[None];j2=(j+1)%k;return np.stack([i+j,i+j2,i+k+j2,i+k+j],-1).reshape(-1,4)
def sweep(P,N,B,prof,caps=(True,True),ulen=None,s=None,closed=True):
    """prof n x k x 2: each ring's corners as (toward N, toward B). uv: round (0..1, or 0..ulen) and along in metres"""
    P=np.asarray(P);prof=np.asarray(prof,np.float64);n=len(P)
    if prof.ndim==2:prof=np.broadcast_to(prof,(n,)+prof.shape)
    k=prof.shape[1];V=P[:,None]+prof[...,:1]*N[:,None]+prof[...,1:]*B[:,None];V=V.reshape(-1,3);F=grid(n,k,closed)
    if s is None:s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
    m=k if closed else k-1;U=1. if ulen is None else ulen;i=np.repeat(np.arange(n-1),m);j=np.tile(np.arange(m),n-1)
    uvc=np.stack([np.stack([j/m*U,s[i]],-1),np.stack([(j+1)/m*U,s[i]],-1),np.stack([(j+1)/m*U,s[i+1]],-1),np.stack([j/m*U,s[i+1]],-1)],1);out=[(V,F,uvc)]
    if closed:
        for e,c in((0,caps[0]),(n-1,caps[1])):
            if not c:continue
            a=e*k;cv=V[a:a+k].mean(0);W=np.concatenate([V[a:a+k],cv[None]]);j=np.arange(k);j2=(j+1)%k;f=np.stack([j2,j,np.full(k,k)],1) if e==0 else np.stack([j,j2,np.full(k,k)],1)
            u=np.stack([prof[e][f[:,:2]][...,0],prof[e][f[:,:2]][...,1]],-1);uv=np.zeros((k,3,2));uv[:,:2]=u;out.append((W,f,uv))
    return out
def tube(g,P,R,k=8,m=0,up=(0,1,0),caps=(True,True),flat=1.,wob=None,ulen=None,N=None):
    """a round body along P with radii R into the Geo g"""
    P=np.asarray(P,np.float64);R=np.broadcast_to(np.asarray(R,np.float64),(len(P),));T,N1,B=frames(P,up);a=np.arange(k)/k*TA
    r=R[:,None]*(1 if wob is None else wob);pr=np.stack([np.cos(a)*r,np.sin(a)*r*flat],-1)
    for V,F,u in sweep(P,N1,B,pr,caps,ulen):g.add(V,F,uvc=u,m=m)
    return T,N1,B
def curve(pts,n=24,k=.5):
    """a smooth line through the points (Catmull-Rom), n steps in all, evenly spaced"""
    p=np.asarray(pts,np.float64);q=np.concatenate([[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]]);o=[];m=max(4,int(8*n/len(p)))
    for i in range(1,len(q)-2):
        t=np.linspace(0,1,m,endpoint=False)[:,None];a,b,c,d=q[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    o=np.concatenate(o+[p[-1:]]);return even(o,n)
def even(o,n):
    s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]);t=np.linspace(0,s[-1],n);return np.stack([np.interp(t,s,o[:,i]) for i in range(o.shape[1])],1)
def rods(p0,t0,L,EI,w,n=24,g=(0,-1,0),k0=None,it=60,relax=.35,grow=None):
    """B elastic rods at once. p0, t0 B x 3; L B; EI, w B x n (stiffness and weight for each step; only their ratio counts); k0 B x n x 3: a bend of their own
       (turning direction times 1/m). Gives r B x (n+1) x 3 and t B x n x 3 (the last step repeated)"""
    p0=np.atleast_2d(np.asarray(p0,np.float64));t0=nrm(np.atleast_2d(t0));B=len(p0);L=np.broadcast_to(np.asarray(L,np.float64),(B,));ds=(L/n)[:,None];g=np.asarray(g,np.float64)
    if grow is None:s01=np.full(n,1/n)
    else:s01=grow
    dl=L[:,None]*s01[None];f=(w*dl)[...,None]*g if g.ndim==1 else (w*dl)[...,None]*g[:,None];M=np.zeros((B,n,3));r=None
    for q in range(it):
        t=np.zeros((B,n,3));c=t0.copy();r=np.zeros((B,n+1,3));r[:,0]=p0
        for i in range(n):
            k=M[:,i]/EI[:,i,None]
            if k0 is not None:k=k+k0[:,i]
            k=k-c*np.sum(k*c,-1,keepdims=True);a=np.linalg.norm(k,axis=-1)*dl[:,i];a2=np.minimum(a,.6);ax=nrm(k);c=nrm(rot(c,ax,a2));t[:,i]=c;r[:,i+1]=r[:,i]+c*dl[:,i,None]
        mid=(r[:,1:]+r[:,:-1])/2;F=np.cumsum(f[:,::-1],1)[:,::-1];S=np.cumsum(np.cross(mid,f)[:,::-1],1)[:,::-1];Mn=S-np.cross(r[:,:-1],F);M=M+(Mn-M)*relax
    return r,t
# ---------- materials for thin leaves (the preview lets the light through; the numbers for the film set are mat()'s) ----------
def leafy(name,through=(1.5,1.35,.6),share=None,**k):
    m=mat(name,**k);k.setdefault('thin',.5);N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];o=[n for n in N if n.type=='OUTPUT_MATERIAL'][0];b.inputs['Subsurface Weight'].default_value=0
    t=N.new('ShaderNodeBsdfTranslucent');x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=share if share is not None else k['thin']*.75
    c=b.inputs['Base Color']
    if c.is_linked:
        q=N.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type='MULTIPLY';q.inputs[0].default_value=1;L.new(c.links[0].from_socket,q.inputs[6]);q.inputs[7].default_value=(*through,1);L.new(q.outputs[2],t.inputs[0])
    else:t.inputs[0].default_value=(*[min(1,a*b) for a,b in zip(k['color'],through)],1)
    L.new(b.outputs[0],x.inputs[1]);L.new(t.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs[0]);return m
def keep(name,**arrays):
    np.savez(f'{OUT}/{name}.npz',**arrays)
def away(objs):
    for o in objs:bpy.data.objects.remove(o)
def save_blend(name):bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{name}.blend',compress=True)
def shade(objs,dist=.6,spp=24,ground=True):
    """bake_ao for many pieces in one go (one by one Blender would build the whole scene again for every piece)"""
    Vs=[];Fs=[];n=0;hid=[(o,o.hide_render) for o in bpy.data.objects]
    for o in objs:
        d=o.data;v=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',v);v=v.reshape(-1,3);M=np.array(o.matrix_world);v=v@M[:3,:3].T+M[:3,3];d.calc_loop_triangles();t=np.empty(len(d.loop_triangles)*3,np.int32);d.loop_triangles.foreach_get('vertices',t);Vs.append(v);Fs.append(t.reshape(-1,3)+n);n+=len(v)
    g=Geo();mm='_shade' if '_shade' in bpy.data.materials else bpy.data.materials.new('_shade').name;g.add(B2G(np.concatenate(Vs)),np.concatenate(Fs));t=g.obj('_shade',[mm]);del g
    for o in objs:o.hide_render=True
    bake_ao([t],dist,spp,ground);a=np.empty(n*4,np.float32);t.data.color_attributes['ao'].data.foreach_get('color',a);a=a.reshape(-1,4);k=0
    for o,v in zip(objs,Vs):
        c=o.data.color_attributes.get('ao') or o.data.color_attributes.new('ao','BYTE_COLOR','POINT');c.data.foreach_set('color',a[k:k+len(v)].ravel());k+=len(v)
    for o,h in hid:o.hide_render=h
    m=t.data;bpy.data.objects.remove(t);bpy.data.meshes.remove(m)
def softshade(objs,cell=.035,reach=.7,thin=(),dirs=20,ground=True,k=1.):
    """how open every corner lies to the sky, worked out from how densely the space around is filled: smooth, quick, and right for leaves. thin: names of objects
       (or a test) that are thin sheets, seen from both sides. What an object has in its 'ao' layer already (fine hollows) stays and is multiplied"""
    t0=time.time();Q=[]
    for o in objs:
        d=o.data;n=len(d.vertices);c=np.empty(n*3,np.float32);d.vertices.foreach_get('co',c);c=c.reshape(-1,3);M=np.array(o.matrix_world,np.float32);c=c@M[:3,:3].T+M[:3,3];nn=np.empty(n*3,np.float32);d.vertices.foreach_get('normal',nn);nn=nn.reshape(-1,3)@M[:3,:3].T
        pc=np.empty(len(d.polygons)*3,np.float32);d.polygons.foreach_get('center',pc);pc=pc.reshape(-1,3)@M[:3,:3].T+M[:3,3];pa=np.empty(len(d.polygons),np.float32);d.polygons.foreach_get('area',pa);Q.append((o,c,nn,pc,pa))
    lo=np.min([q[1].min(0) for q in Q],0)-reach-cell*2;hi=np.max([q[1].max(0) for q in Q],0)+reach+cell*2;N=np.ceil((hi-lo)/cell).astype(int)+1;G=np.zeros(N.prod(),np.float32)
    for _,_,_,pc,pa in Q:i=((pc-lo)/cell).astype(int);np.add.at(G,(i[:,0]*N[1]+i[:,1])*N[2]+i[:,2],pa) if len(pa)<1000 else G.__iadd__(np.bincount((i[:,0]*N[1]+i[:,1])*N[2]+i[:,2],pa,len(G)).astype(np.float32))
    G=(G.reshape(N)*.5/cell**2*k).clip(0,2.5)                              # how much of the light one cell stops
    if ground:G[:,:,:max(0,int((-.10-lo[2])/cell))]=3.
    A=[np.zeros(len(q[1]),np.float32) for q in Q];Wt=[np.full(len(q[1]),1e-6,np.float32) for q in Q];i=np.arange(dirs)+.5;ph=i*2.39996;z=1-2*i/dirs;r=np.sqrt(1-z*z);D=np.stack([r*np.cos(ph),r*np.sin(ph),z],1);st=int(reach/cell)
    for d in D:
        T=np.zeros(N,np.float32);b=np.zeros(3,int)
        for s in range(2,st+1):
            j=np.round(d*s).astype(int)
            if (j==b).all():continue
            b=j;a=[slice(max(0,-e),min(m,m-e)) for e,m in zip(j,N)];c=[slice(max(0,e),min(m,m+e)) for e,m in zip(j,N)];T[tuple(a)]+=G[tuple(c)]*(1-.75*s/st)
        T=np.exp(-T)
        for q,(o,c,nn,_,_) in enumerate(Q):
            th=o.name.startswith(tuple(thin)) if thin else False;w=np.abs(nn@d.astype(np.float32))*.7+.3 if th else np.clip(nn@d.astype(np.float32),0,1);p=(c-lo)/cell-.5+(0 if th else 1.4)*nn;p=np.clip(p,0,N-1.001);i0=p.astype(int);f=p-i0;v=0
            for e in((0,0,0),(1,0,0),(0,1,0),(1,1,0),(0,0,1),(1,0,1),(0,1,1),(1,1,1)):v=v+T[i0[:,0]+e[0],i0[:,1]+e[1],i0[:,2]+e[2]]*np.prod([f[:,x] if e[x] else 1-f[:,x] for x in range(3)],0)
            A[q]+=v*w;Wt[q]+=w
    for q,(o,c,*_) in enumerate(Q):
        a=np.clip(A[q]/Wt[q],0,1)**.8;C=o.data.color_attributes.get('ao')
        if C:u=np.empty(len(a)*4,np.float32);C.data.foreach_get('color',u);a=a*u.reshape(-1,4)[:,0]
        else:C=o.data.color_attributes.new('ao','BYTE_COLOR','POINT')
        C.data.foreach_set('color',np.repeat(a[:,None],4,1).astype(np.float32).ravel())
    print(f'soft shade {time.time()-t0:.0f} s, cells {N}, middle {np.mean([x.mean() for x in [A[q]/Wt[q] for q in range(len(Q))]]):.2f}')
def hollow(o,a):
    """keeps the fine hollows' shade a (0..1 a corner) in the object, for softshade to use"""
    C=o.data.color_attributes.new('ao','BYTE_COLOR','POINT');C.data.foreach_set('color',np.repeat(np.asarray(a,np.float32)[:,None],4,1).ravel())
def skin(name,m,V,v,target,hol=None,closed=True,uvs=(1.,1.)):
    """a finely drawn body (V gz x gw x 3, closed round) thinned to about target triangles where it is flat; the directions and the uv are those of the full one. v: each row's (or each corner's) place along the picture"""
    from mathutils.kdtree import KDTree
    gz,gw=V.shape[:2];g=Geo();g.add(V.reshape(-1,3),grid(gz,gw));o=g.obj(name,[m]);d=o.data;P=V.reshape(-1,3);n0=np.empty(len(P)*3,np.float32);d.vertices.foreach_get('normal',n0);n0=B2G(n0.reshape(-1,3))
    if target and target<len(d.polygons)*2:
        q=o.modifiers.new('d','DECIMATE');q.ratio=target/(len(d.polygons)*2);dg=bpy.context.evaluated_depsgraph_get();e=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg);bpy.data.objects.remove(o);o=bpy.data.objects.new(name,e);bpy.context.scene.collection.objects.link(o);d=e
    c=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',c);Q=B2G(c.reshape(-1,3));kd=KDTree(len(P));[kd.insert(p,i) for i,p in enumerate(P)];kd.balance();i=np.array([kd.find(p)[1] for p in Q]);a,b=i//gw,i%gw
    Tu=(V[a,(b+1)%gw]-V[a,(b-1)%gw])/2;Tv=(V[np.minimum(a+1,gz-1),b]-V[np.maximum(a-1,0),b])/2;D=Q-P[i];du=np.clip(np.sum(D*Tu,1)/(np.sum(Tu*Tu,1)+1e-12),-.7,.7);dv=np.clip(np.sum(D*Tv,1)/(np.sum(Tv*Tv,1)+1e-12),-.7,.7)
    u=((b+du)/gw)%1.;v=np.asarray(v);vv=np.interp(a+dv,np.arange(gz),v) if v.ndim==1 else v[a,b]+dv*(v[np.minimum(a+1,gz-1),b]-v[np.maximum(a-1,0),b])/2;nv=n0[i]
    lv=np.empty(len(d.loops),np.int32);d.loops.foreach_get('vertex_index',lv);U=u[lv];pl=np.empty(len(d.polygons),np.int32);d.polygons.foreach_get('loop_start',pl);f=np.repeat(np.arange(len(pl)),np.diff(np.append(pl,len(lv))));mx=np.zeros(len(pl));np.maximum.at(mx,f,U);U=np.where(mx[f]-U>.5,U+1,U)
    while d.uv_layers:d.uv_layers.remove(d.uv_layers[0])
    l=d.uv_layers.new(name='uv');l.data.foreach_set('uv',np.stack([U*uvs[0],vv[lv]*uvs[1]],1).astype(np.float32).ravel())
    if not d.materials:d.materials.append(bpy.data.materials[m])
    d.shade_smooth();d.normals_split_custom_set_from_vertices(G2B(nrm(nv)).tolist())
    if hol is not None:hollow(o,hol.reshape(-1)[i])
    return o
def boxblur(h,ry,rx):
    """mean over (2ry+1) x (2rx+1), round sideways"""
    a=np.concatenate([h[:,-rx:],h,h[:,:rx]],1) if rx else h
    if rx:c=np.cumsum(np.concatenate([np.zeros((len(a),1),np.float64),a],1),1);a=((c[:,2*rx+1:]-c[:,:-2*rx-1])/(2*rx+1)).astype(np.float32)
    if ry:b=np.pad(a,((ry,ry),(0,0)),'edge');c=np.cumsum(np.concatenate([np.zeros((1,b.shape[1]),np.float64),b],0),0);a=((c[2*ry+1:]-c[:-2*ry-1])/(2*ry+1)).astype(np.float32)
    return a
def load_blend(name):
    """a kept .blend into the open scene; the same material from two files becomes one"""
    M=json.load(open(f'{OUT}/{name}_mats.json'))
    with bpy.data.libraries.load(f'{OUT}/{name}.blend') as(a,b):b.objects=[o for o in a.objects]
    O=[o for o in b.objects if o and o.type=='MESH' and o.name.split('.')[0]!='floor']
    for o in O:
        bpy.context.scene.collection.objects.link(o)
        for sl in o.material_slots:
            n=sl.material.name.split('.')[0]
            if n!=sl.material.name:sl.material=bpy.data.materials[n]
    MATS.update(M);return O
def by_part(O):
    P={}
    for o in O:P.setdefault(o.get('part','all'),[]).append(o)
    return P
def thrifty(fine=(),free=False):
    """pack() keeps 16 bits for every number, and their last ones are only noise that no zip can shrink. This rounds directions to 1/512 (1/256 for palm leaflets, 1/2048 for
       materials whose names begin with one of fine), places of palm leaflets to .4 mm, shade to 1/64: a third less to load, nothing to see. Use before pack(). free: the objects are gone afterwards"""
    if not hasattr(shop,'_part0'):shop._part0=shop._part
    def part(objs,index):
        P,N,U,A,E,M,V,I=shop._part0(objs,index)
        if free:[bpy.data.meshes.remove(d) for d in {o.data for o in objs}]      # (4 million triangles twice would not fit into 3 GB)
        nm=[n for n,i in sorted(index.items(),key=lambda a:a[1])];fi=np.isin(M,[i for i,n in enumerate(nm) if n.startswith(tuple(fine))]) if fine else np.zeros(len(M),bool)
        l=np.abs(N).sum(1,keepdims=True)+1e-12;o=N/l;b=o[:,1]<0;s=lambda a:np.where(a>=0,1,-1);x=np.where(b,(1-np.abs(o[:,2]))*s(o[:,0]),o[:,0]);z=np.where(b,(1-np.abs(o[:,0]))*s(o[:,2]),o[:,2]);q=np.where(fi,16,np.where(np.isin(M,[i for i,n in enumerate(nm) if n.startswith(('leaf_','plume'))]),128,64))
        x,z=[np.clip(np.round(a*32767/q)*q,-32700,32700)/32767 for a in(x,z)];y=1-np.abs(x)-np.abs(z);b=y<0;x2=np.where(b,(1-np.abs(z))*s(x),x);z2=np.where(b,(1-np.abs(x))*s(z),z);N=np.stack([x2,y,z2],1).astype(np.float64)
        mn,mx=P.min(0),P.max(0);sz=np.maximum(mx-mn,1e-6);k=np.where(np.isin(M,[i for i,n in enumerate(nm) if n.startswith('leaf_')]),2,1)[:,None];P=(mn+np.minimum(np.round((P-mn)/sz*65535/k)*k,65535)/65535*sz).astype(np.float64);A=np.round(A*42)/42;E=np.where(np.isin(M,[i for i,n in enumerate(nm) if n.startswith(('leaf_','coir','flower'))]),0,np.round(E*15)/15)
        U=np.where(np.isin(M,[i for i,n in enumerate(nm) if not MATS[n].get('tex')])[:,None],0,U)   # (uv nobody reads)
        J=np.asarray(I).reshape(-1,3);Q=np.round((P-P.min(0))/np.maximum(np.ptp(P,axis=0),1e-6)*65535)*sz/65535;ar=np.linalg.norm(np.cross(Q[J[:,1]]-Q[J[:,0]],Q[J[:,2]]-Q[J[:,0]]),axis=1)/2;I=J[ar>2e-12]   # what the rounding has closed has nothing to show
        return P,N,U,A,E,M,V,I
    shop._part=part

def splat(name,objs,eye,look,fov=40,W=900,H=900,n=7e6,sun=(.5,.6,.62),bg=(.72,.80,.88),expo=2.6):
    """a rough picture in seconds, without a turn at the renderer: points strewn over the surfaces, the nearest one wins. To judge outlines"""
    from PIL import Image
    bpy.context.view_layer.update();rng=np.random.default_rng(0);e,l=np.array(eye,float),np.array(look,float);f=nrm(l-e);r=nrm(np.cross(f,(0,1,0)));u=np.cross(r,f);k=W/2/math.tan(math.radians(fov)/2);Q=[]
    for o in objs:
        d=o.data;d.calc_loop_triangles();m=len(d.loop_triangles);v=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',v);v=v.reshape(-1,3);M=np.array(o.matrix_world,np.float32);v=B2G(v@M[:3,:3].T+M[:3,3]);t=np.empty(m*3,np.int32);d.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3);mi=np.empty(m,np.int32);d.loop_triangles.foreach_get('material_index',mi)
        ao=np.ones(len(v));C=d.color_attributes.get('ao')
        if C:a=np.empty(len(v)*4,np.float32);C.data.foreach_get('color',a);ao=a.reshape(-1,4)[:,0]
        c=np.array([MATS[s.name]['color'] for s in d.materials])[np.clip(mi,0,len(d.materials)-1)];x=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);A=np.linalg.norm(x,axis=1)/2;Q.append((v[t],c,x/(2*A[:,None]+1e-12),A,ao[t].mean(1)))
    S=sum(q[3].sum() for q in Q);P=[];K=[];s=nrm(sun)
    for T,c,x,A,ao in Q:
        N=int(n*A.sum()/S)+1;i=rng.choice(len(A),N,p=A/A.sum());a,b=rng.random((2,N,1));w=a+b>1;a,b=np.where(w,1-a,a),np.where(w,1-b,b);P.append(T[i,0]*(1-a-b)+T[i,1]*a+T[i,2]*b);dl=x[i]@s;K.append(c[i]*((.35+.25*np.abs(x[i][:,1]))*ao[i]+.85*np.where(dl>0,dl,-.45*dl)*np.clip(ao[i]*1.4,0,1))[:,None])
    P=np.concatenate(P)-e;K=np.concatenate(K);z=P@f;ok=z>.05;P,K,z=P[ok],K[ok],z[ok];X=(P@r/z*k+W/2).astype(int);Y=(H/2-P@u/z*k).astype(int);ok=(X>=0)&(X<W)&(Y>=0)&(Y<H);X,Y,K,z=X[ok],Y[ok],K[ok],z[ok];o_=np.argsort(-z,kind='stable');im=np.ones((H,W,3))*np.array(bg);im[Y[o_],X[o_]]=K[o_]*expo;Image.fromarray((lin2srgb(im)*255).astype(np.uint8)).save(f'{OUT}/{name}.jpg',quality=90)

def tighter(name):
    """the same file, zipped as hard as gzip can, and with the same bytes every time (no clock in it)"""
    f=f'{OUT}/{name}.spm.gz';b=gzip.open(f).read()
    with open(f,'wb') as o:
        with gzip.GzipFile('',mode='wb',compresslevel=9,fileobj=o,mtime=0) as g:g.write(b)
    print(f'{name}: {os.path.getsize(f)/1e6:.1f} MB zipped tight');return f
