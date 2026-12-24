import cv2,numpy as np,json
from PIL import Image
im=np.array(Image.open('atlas3.webp').convert('RGBA')); H,W=im.shape[:2]; s=W//8; rng=np.random.default_rng(3); o=[];out={}
for k in (3,5):
    tx,ty=k%4,k//4; t=im[ty*(H//4):ty*(H//4)+s, tx*s:tx*s+s]
    a=t[...,3:]/255.; o.append((t[...,:3]*[.75,1.05,.45]*a+110*(1-a)).clip(0,255).astype(np.uint8))
    e=cv2.erode(t[...,3],np.ones((5,5))); g,d=[],[]; ys,xs=np.where(e>245)
    for j in rng.permutation(len(ys)):
        y,x=ys[j],xs[j]; c=t[y-1:y+2,x-1:x+2,:3].astype(int).reshape(-1,3); m=c.mean(0)
        if y<.12*s or y>.8*s or c.std(0).max()>10 or m.max()<110 or m.max()>215: continue
        L=d if m[0]>m[1]*1.12 else g if m[1]>m[0]*1.02 else None
        q=[round(float(x+.5)/s,4),round(1-float(y+.5)/s,4)]
        if L is not None and len(L)<5 and all(abs(p[0]-q[0])>.03 for p in L): L.append(q)
    out[k]=(g,d); print(k,len(g),len(d))
json.dump(out,open('spots.json','w')); Image.fromarray(np.hstack(o)).save('tus.png')
