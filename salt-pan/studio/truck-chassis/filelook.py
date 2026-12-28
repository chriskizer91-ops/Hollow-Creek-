"""LOOKS AT THE FINISHED FILES themselves, not at what they were made from: python3 filelook.py truck-wheel tyre edge ex ey ez lx ly lz fov [name]     what: edge ao vary, or colour, zebra, wet"""
import sys
from kit import *
import shop
from look import look
def parts(file,part):
    """one part of a finished file as Pieces, one for each material, with .e .ao .v for every corner"""
    H,B=shop.read(file);q=H['parts'][part];a=np.frombuffer(B,np.dtype([('p','<u2',3),('m','u1'),('v','u1'),('n','<i2',2),('uv','<f2',2),('ao','u1'),('e','u1'),('x','<u2')]),q['nv'],q['v']);I=np.frombuffer(B,'<u4',q['nt']*3,q['i']).reshape(-1,3).astype(np.int64)
    P=a['p']/65535*(np.array(q['mx'])-q['mn'])+q['mn'];o=a['n']/32767.;y=1-np.abs(o).sum(1);t=np.maximum(-y,0);N=nrm(np.stack([o[:,0]-np.where(o[:,0]>=0,t,-t),y,o[:,1]-np.where(o[:,1]>=0,t,-t)],1));out=[];m=a['m'][I[:,0]]
    for k in np.unique(m):
        v,z=np.unique(I[m==k].ravel(),return_inverse=True);p=Piece(P[v],z.reshape(-1,3),N[v],H['mats'][k]['name'],a['uv'][v].astype(f32),part);p.e,p.ao,p.v=a['e'][v]/255.,a['ao'][v]/255.,a['v'][v]/255.;out.append(p);MATS.setdefault(H['mats'][k]['name'],H['mats'][k])
    return out
def show(name,P,what,eye,at,fov,W=1200,H=760,**k):look(name,P,eye,at,fov,W=W,H=H,paint=dict(edge=lambda p:p.e,ao=lambda p:p.ao,vary=lambda p:p.v).get(what),mode='zebra' if what=='zebra' else '',wet=what=='wet',**k)
if __name__=='__main__':
    a=sys.argv;show(a[11] if len(a)>11 else f'file-{a[2]}-{a[3]}',[q for n in a[2].split('+') for q in parts(a[1],n)],a[3],[float(x) for x in a[4:7]],[float(x) for x in a[7:10]],float(a[10]))
