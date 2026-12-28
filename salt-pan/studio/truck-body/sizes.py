"""how many megabytes each group will take in the packed file (the same packing as the shop's, without the shade)"""
import numpy as np,zlib,geo,mats,sys
def directed(m):
    k=mats.M[m];return k['kind'] in('cloth','wood','leather') or (k.get('bump') or {}).get('type') in('weave','brushed','fibre')
T=0;NT=0;L=[]
for k in 'shell glass nose tail trim rack cabin driver'.split():
    s=0;n=0
    for i,(p,nm,m,g) in enumerate(geo.kit(k)):
        q=np.zeros(len(g.V),np.dtype([('p','<u2',3),('m','u1'),('v','u1'),('n','<i2',2),('uv','<f2',2),('ao','u1'),('e','u1'),('x','<u2')]));q['p']=(g.V-[-2.8,0,-1.3])/5.6*65535 if p!='steer' else (g.V+.3)/.6*65535;N=g.N/(np.abs(g.N).sum(1,keepdims=True)+1e-12);q['n']=N[:,[0,2]]*32767;q['m']=i%50;q['v']=i%251;q['ao']=(g.V[:,1]*90).astype(int)%256;q['e']=20
        if directed(m):q['uv']=g.UV
        o=zlib.compress(q.tobytes(),6);f=zlib.compress((g.F+n).astype('<u4').tobytes(),6);s+=len(o)+len(f);n+=len(g.V);L.append((len(o)+len(f),len(g.F),k,nm,m))
    t=sum(l[1] for l in L if l[2]==k);print(f'{k:7s} {s/1e6:5.1f} MB {t:>9,} triangles {n:>9,} corners  {s/t:.1f} bytes a triangle');T+=s;NT+=t
print(f'all {T/1e6:.1f} MB {NT:,}')
L.sort(reverse=True)
if len(sys.argv)>1:
    for l in L[:int(sys.argv[1])]:print(f'{l[0]/1e3:.0f} kB',*l[1:])
