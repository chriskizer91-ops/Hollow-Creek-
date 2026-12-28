"""does the rule for the wind in info hold together? Bends the light bow palm by it and takes pictures: python3 tools/wind.py [bow_far]. (Three moments: calm, half a gust, a strong gust from -x)"""
import sys,os
D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D,os.path.dirname(D)]
from common import *
import palms as PM,qt,re
n=(sys.argv[1:] or ['bow_far'])[0];new();O,I=PM.load(n);PC={p['byte']:p for p in I['pieces']};H=I['H'];T0=np.array(I['top'])
rest=[]
for o in O:
    d=o.data;v=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('co',v);nn=np.empty(len(d.vertices)*3,np.float32);d.vertices.foreach_get('normal',nn);uv=np.zeros((len(d.vertices),2));l=np.empty(len(d.loops),np.int32);d.loops.foreach_get('vertex_index',l);u=np.empty(len(d.loops)*2,np.float32);d.uv_layers['uv'].data.foreach_get('uv',u);uv[l]=u.reshape(-1,2)
    m=np.zeros(len(v)//3,int);pm=np.empty(len(d.polygons),np.int32);d.polygons.foreach_get('material_index',pm);tot=np.empty(len(d.polygons),np.int32);d.polygons.foreach_get('loop_total',tot);m[l]=np.repeat(pm,tot);leaf=np.isin(m,[i for i,s in enumerate(d.materials) if s.name.startswith('leaf_')]);b=byte_of(int(re.search(r'~(\d+)\.',o.name)[1]));rest.append((o,B2G(v.reshape(-1,3).astype(float)),B2G(nn.reshape(-1,3)),uv,leaf,PC[b]))
def turn(V,p,ax,a):
    d=V-p;c,s=np.cos(a)[:,None],np.sin(a)[:,None];return p+d*c+np.cross(np.broadcast_to(ax,d.shape),d)*s+ax*(d@ax)[:,None]*(1-c)
def blow(w,t):
    """w 0..1 the wind, t seconds"""
    for o,V,N,uv,leaf,p in rest:
        ph=p['byte']/255*TA;V=V.copy()
        if p['kind']=='frond':
            P=np.array(p['p']);az=p['az'];q=np.minimum(np.linalg.norm(V-P,axis=1)/p['L'],1.15);k=q*(1.4-.4*q);up=np.array([math.sin(az),0,-math.cos(az)]);into=-math.cos(az)      # (how much the leaf points into the wind)
            a=k*(w*(.10+.16*math.sin(1.7*t+ph)+.30*into));s=k*w*(.45*math.sin(az)+.10*math.sin(2.3*t+ph*2));hv=np.floor(uv[:,0]%1*8)
            V=V+np.array([.45,.89,0])*(leaf*uv[:,1]**2*w*.035*np.sin(9*t+ph+hv*1.9+np.floor(uv[:,0])*1.3))[:,None];V=turn(V,P,up,a);V=turn(V,P,np.array([0,1.,0]),s)
        elif p['kind'] in('bunch','boat','flower'):P=np.array(p['p']);V=turn(V,P,np.array([0,0,1.]),np.full(len(V),w*.03*math.sin(1.9*t+ph)+w*.02))
        h=np.clip(V[:,1]/H,0,None);V[:,0]+=w*.45*(1+.25*math.sin(1.1*t))*h**1.8;V[:,1]-=.05*w*h**3;o.data.vertices.foreach_set('co',G2B(V).astype(np.float32).ravel());o.data.update()
for i,(w,t) in enumerate(((0,0),(.5,1.3),(1.,2.4))) if len(sys.argv)<3 else [(2,(1.,2.4))]:
    blow(w,t);S=qt.Set(O);S.shot(f'wind_{i}',(T0[0]*.4,3.,14.5),(T0[0]*.5,7.6,0),58,sky='day12plain',turn=1.2,spp=10)
    if i==2:S.shot('wind_near',tuple(T0+[1.7,-.6,2.2]),tuple(T0+[.25,.2,0]),55,sky='day12plain',turn=1.2,spp=12)
