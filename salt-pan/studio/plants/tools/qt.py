"""QUICK LOOKS: a small tracer of our own (qt.c), so that a picture does not have to wait for its turn at the big renderer. Same skies, same materials.
   S=Set(objs)                     objects of the open scene (as they stand)          S=packed('palm_tall','tall')   parts of a packed file, as the film set gets them
   S.shot('name',eye,look,fov,sky='day4',turn=..,spp=24,W=960,H=540,ground='sand|wet|None',clay=False,expo=0,ap=0)     writes tmp/name.jpg"""
import os,sys,ctypes,math,time
TOOLS=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.dirname(TOOLS))
from common import *
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
if not os.path.exists(TOOLS+'/qtlib.bin') or os.path.getmtime(TOOLS+'/qtlib.bin')<os.path.getmtime(TOOLS+'/qt.c'):os.system(f'gcc -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -o {TOOLS}/qtlib.bin {TOOLS}/qt.c -lm -lpthread')
C_=ctypes.CDLL(TOOLS+'/qtlib.bin');C_.qt_new.restype=ctypes.c_void_p;TMP=os.path.dirname(TOOLS)+'/tmp';os.makedirs(TMP,exist_ok=True)
class Mt(ctypes.Structure):_fields_=[('col',ctypes.c_float*3),('rough',ctypes.c_float),('spec',ctypes.c_float),('coat',ctypes.c_float),('coatr',ctypes.c_float),('metal',ctypes.c_float),('thin',ctypes.c_float),('emit',ctypes.c_float*3),('bump',ctypes.c_float),('tex',ctypes.c_int),('btex',ctypes.c_int),('sx',ctypes.c_float),('sy',ctypes.c_float)]
class Tx(ctypes.Structure):_fields_=[('w',ctypes.c_int),('h',ctypes.c_int),('c',ctypes.c_int),('d',ctypes.c_void_p)]
def agx(c):
    A=np.array([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]]);B=np.array([[1.19687900512017,-.0980208811401368,-.0990297440797205],[-.0528968517574562,1.15190312990417,-.0989611768448433],[-.0529716355144438,-.0980434501171241,1.15107367264116]])
    x=np.clip((np.log2(np.maximum(c@A.T,1e-10))+12.47393)/(4.026069+12.47393),0,1);x2=x*x;x4=x2*x2;y=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232;return np.clip(y@B.T,0,1)
class Set:
    def __init__(s,objs=None,arrays=None):
        t0=time.time();s.mats=[]
        if objs is not None:
            bpy.context.view_layer.update();s.names=[];ix={}
            for o in objs:
                for m in o.data.materials:
                    if m.name not in ix:ix[m.name]=len(ix);s.mats.append(MATS[m.name])
            dg=bpy.context.evaluated_depsgraph_get();Q=[];n=0
            for o in objs:
                e=o.evaluated_get(dg);d=e.to_mesh();d.calc_loop_triangles();nt=len(d.loop_triangles);nl=len(d.loops)
                if not nt:e.to_mesh_clear();continue
                co=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',co);lv=np.empty(nl,np.int32);d.loops.foreach_get('vertex_index',lv);cn=np.empty(nl*3,np.float32);d.corner_normals.foreach_get('vector',cn);tl=np.empty(nt*3,np.int32);d.loop_triangles.foreach_get('loops',tl);tm=np.empty(nt,np.int32);d.loop_triangles.foreach_get('material_index',tm);uv=np.zeros(nl*2,np.float32)
                if d.uv_layers.active:d.uv_layers.active.data.foreach_get('uv',uv)
                M=np.array(o.matrix_world,np.float32);co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3];cn=cn.reshape(-1,3)@np.linalg.inv(M[:3,:3]);mi=np.array([ix[m.name] for m in d.materials],np.uint16)[np.clip(tm,0,len(d.materials)-1)]
                Q.append((B2G(co).astype(np.float32)[lv],B2G(cn).astype(np.float32),uv.reshape(-1,2),(tl+n).astype(np.uint32),mi));n+=nl;e.to_mesh_clear()
            s.P,s.N,s.U,s.I,s.M=[np.ascontiguousarray(np.concatenate([q[k] for q in Q])) for k in range(5)]
        else:s.P,s.N,s.U,s.I,s.M,s.mats=arrays
        s.q=lambda a:a.ctypes.data_as(ctypes.c_void_p);s.h=ctypes.c_void_p(C_.qt_new(s.q(s.P),s.q(s.N),s.q(s.U),s.q(s.I),s.q(s.M),len(s.M)));s.tex=[];s.tn={};s.mt=(Mt*len(s.mats))()
        for i,m in enumerate(s.mats):
            q=s.mt[i];q.col[:]=m['color'];q.rough=m['rough'];q.spec=m['spec'];q.coat=m['coat'];q.coatr=m['coatRough'];q.metal=m['metal'];q.thin=m['thin'] or 0;q.emit[:]=[min(x,8.) for x in (m['emit'] or (0,0,0))];t=m['tex'] or {};q.tex=s.pic(t.get('color'),'RGB');q.btex=s.pic(t.get('bump'),'L');q.bump=.002;q.sx,q.sy=t.get('scale',(1,1))
        s.tx=(Tx*max(1,len(s.tex)))()
        for i,a in enumerate(s.tex):s.tx[i].w,s.tx[i].h,s.tx[i].c=a.shape[1],a.shape[0],(a.shape[2] if a.ndim>2 else 1);s.tx[i].d=a.ctypes.data
        print(f'set {len(s.M)/1e6:.2f} M triangles, {time.time()-t0:.1f} s',flush=True)
    def pic(s,n,mode):
        if not n:return -1
        if n not in s.tn:s.tn[n]=len(s.tex);s.tex.append(np.ascontiguousarray(np.asarray(Image.open(f'{OUT}/{n}').convert(mode),np.uint8)))
        return s.tn[n]
    def shot(s,name,eye,look,fov=40,sky='day4',turn=2.4,W=960,H=540,spp=24,ground='sand',clay=False,expo=0.,ap=0.,gy=0.,th=None,skyk=1.):
        t0=time.time();img,L,k=shop.sky_image(sky);e=np.array(eye,float);f=np.array(look,float)-e;d=np.linalg.norm(f);f/=d;r=nrm(np.cross(f,(0,1,0)));u=np.cross(r,f);el=L['sunEl'];c=np.array(L['sunCol'])*k;v=np.array([math.cos(el)*math.cos(turn),-math.cos(el)*math.sin(turn),math.sin(el)]);sun=[v[0],v[2],-v[1]]
        if not(max(L['sunCol'])>.02 and el>0):c=c*0
        gc=dict(sand=(.50,.40,.29),wet=(.10,.09,.10)).get(ground,(0,0,0));F=np.array([*e,*f,*r,*u,math.radians(fov),*sun,*c,.0047,turn,*gc,gy,ap,d],np.float32);out=np.zeros((H,W,3),np.float32);img=np.ascontiguousarray(img,np.float32)
        C_.qt_shot(s.h,s.mt,s.tx,s.q(img),img.shape[0],img.shape[1],ctypes.c_float(skyk),s.q(F),W,H,spp,dict(sand=1,wet=2).get(ground,0),int(clay),th or THREADS,s.q(out));Image.fromarray((agx(out*2.**expo)*255+.5).astype(np.uint8)).save(f'{TMP}/{name}.jpg',quality=93);print(f'{name}: {time.time()-t0:.0f} s',flush=True)
    def __del__(s):
        if getattr(s,'h',None):C_.qt_free(s.h)
def packed(name,parts,at=None,out=None):
    """parts of a packed file, each at its place at[part]=(x,y,z,yaw)"""
    H,B=shop.read(name);P_=[];N_=[];U_=[];I_=[];M_=[];n=0
    for p in ([parts] if isinstance(parts,str) else parts):
        q=H['parts'][p];a=np.frombuffer(B,np.uint8,q['nv']*20,q['v']).reshape(-1,20);r=a.view(np.dtype([('p','<u2',3),('m','u1'),('v','u1'),('n','<i2',2),('uv','<f2',2),('ao','u1'),('e','u1'),('x','<u2')])).ravel();P=(r['p']/65535.*(np.array(q['mx'])-q['mn'])+q['mn']).astype(np.float32);o=r['n']/32767.;y=1-np.abs(o).sum(1);s=lambda a:np.where(a>=0,1,-1);x=np.where(y<0,(1-np.abs(o[:,1]))*s(o[:,0]),o[:,0]);z=np.where(y<0,(1-np.abs(o[:,0]))*s(o[:,1]),o[:,1]);N=np.stack([x,y,z],1).astype(np.float32);I=np.frombuffer(B,'<u4',q['nt']*3,q['i'])
        X,Y,Z,w=(at or {}).get(p,(0,0,0,0));c,g=math.cos(w),math.sin(w);R=np.array([[c,0,g],[0,1,0],[-g,0,c]],np.float32);P_.append(P@R.T+np.array([X,Y,Z],np.float32));N_.append(N@R.T);U_.append(r['uv'].astype(np.float32));I_.append(I+np.uint32(n));M_.append(r['m'][I.reshape(-1,3)[:,0]].astype(np.uint16));n+=len(P)
    return Set(arrays=[np.ascontiguousarray(np.concatenate(a)) for a in(P_,N_,U_,I_,M_)]+[H['mats']])
if __name__=='__main__':
    S=packed('palms','bow');S.shot('q_test',(1.9,1.0,1.6),(.25,.6,0),46);T=(2.55,9.4,0);S.shot('q_test2',(T[0]+.9,T[1]-1.,1.75),(T[0],T[1]-.18,0),44,sky='day12plain',turn=1.)
