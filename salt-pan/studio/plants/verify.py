"""Are the places in the pictures fine enough? Do the numbers in info fit the corners? For every piece in every file: is its byte in the part, and do its corners begin at its pivot"""
from common import *
def bytes_of(name):
    H,B=read(name);o={}
    for p,q in H['parts'].items():
        a=np.frombuffer(B,np.uint8,q['nv']*STRIDE,q['v']).reshape(-1,STRIDE);P=np.frombuffer(a[:,:6].tobytes(),'<u2').reshape(-1,3)/65535*(np.array(q['mx'])-q['mn'])+q['mn'];o[p]=(P,a[:,7],a[:,6])
    return H,o
def test(name,get):
    H,o=bytes_of(name);good=True
    for p,(P,v,m) in o.items():
        pc=get(H['info'],p);have=set(np.unique(v).tolist());want={x['byte'] for x in pc};dist=[];
        for x in pc:
            if x.get('p') is None or x['byte'] not in have:continue
            dist.append(float(np.linalg.norm(P[v==x['byte']]-x['p'],axis=1).min()))
        g=have==want;good&=g;print(f"  {name}.{p}: {len(have)} pieces in the file, {len(want)} in info, {'the same' if g else 'NOT THE SAME '+str(sorted(have^want))}; nearest corner to the pivot, the worst piece: {max(dist or [0])*1000:.0f} mm")
    return good
def fine(name,limit=1.6):
    """the file keeps uv as half floats: the further from 0, the coarser. How many millimetres is their smallest step on the thing itself? (Leaves are left out: their whole number is a message, and their columns lie on steps)"""
    H,B=read(name);bad=[];worst=0
    for p,q in H['parts'].items():
        a=np.frombuffer(B,np.uint8,q['nv']*STRIDE,q['v']).reshape(-1,STRIDE);P=np.frombuffer(a[:,:6].tobytes(),'<u2').reshape(-1,3)/65535*(np.array(q['mx'])-q['mn'])+q['mn'];U=np.frombuffer(a[:,12:16].tobytes(),'<f2').reshape(-1,2).astype(np.float32);I=np.frombuffer(B,np.uint32,q['nt']*3,q['i']).reshape(-1,3);M=a[I[:,0],6]
        for m in np.unique(M):
            t=H['mats'][m]
            if not (t.get('tex') or {}).get('color') or t['name'].startswith(('leaf_','mang_leaf','reed_leaf','reed_dry')):continue
            w=I[M==m];w=w[::max(1,len(w)//200000)];x,y,z=P[w[:,0]],P[w[:,1]],P[w[:,2]];u=U[w];A=np.linalg.norm(np.cross(y-x,z-x),axis=1);du=np.linalg.norm(u[:,1]-u[:,0],axis=1);ok=(du>1e-6)&(A>0)&((x+y+z)[:,1]/3>-.25)      # (what is buried nobody sees)
            if not ok.any():continue
            st=2.**(np.floor(np.log2(np.maximum(np.abs(u).max((1,2)),6e-5)))-10);mm=float(np.average((st*np.linalg.norm(y-x,axis=1)/np.maximum(du,1e-6))[ok],weights=A[ok])*1000);worst=max(worst,mm)
            if mm>limit:bad.append(f"{p}/{t['name']} {mm:.1f} mm")
    print(f"  {name}: smallest step in the pictures {worst:.2f} mm at worst",'' if not bad else 'TOO COARSE '+', '.join(bad));return not bad
if __name__=='__main__':
    P=('tall','bow','over','young','sprout');ok=[test(f,lambda i,p:i['palms'][p]['pieces']) for f in [*['palm_'+n for n in P],'palms']]+[test('reeds',lambda i,p:i['pieces'][p]),test('mangrove',lambda i,p:i['pieces'])]
    a,b=[{x['byte']:x['kind'] for x in read(f)[0]['info']['palms']['bow']['pieces']} for f in('palm_bow','palms')];same=a==b;ok+=[fine(f) for f in ['palm_'+n for n in P]+['palms','reeds','mangrove','small','flare']];print('  near and far bow: the same pieces' if same else '  near and far bow: DIFFERENT pieces')
    miss=[(f,t) for f in ['palm_'+n for n in P]+['palms','reeds','mangrove','small','flare'] for m in read(f)[0]['mats'] for t in((m.get('tex') or {}).get('color'),(m.get('tex') or {}).get('bump')) if t and not os.path.exists(OUT+'/'+t)];print('  pictures missing:',miss or 'none');print('verify','ok' if all(ok) and same and not miss else 'BAD')
