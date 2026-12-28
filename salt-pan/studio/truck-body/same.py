"""a number for the content of every group: run twice to see that the making gives the same result each time"""
import numpy as np,hashlib,os
for k in 'shell glass nose tail trim rack cabin driver'.split():
    z=np.load(f'out/k_{k}.npz');h=hashlib.md5()
    for n in z.files:h.update(n.encode());h.update(z[n].tobytes())
    print(k,h.hexdigest()[:12])
