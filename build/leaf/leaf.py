import asyncio,base64,io,numpy as np
from PIL import Image
from playwright.async_api import async_playwright
import cv2
T=512
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(); pg.on('pageerror',lambda e:print('ERR',e)); await pg.goto('file://leaf.html'); n=await pg.evaluate('NT')
    # 12 tiles of 512: colour in the left 1536 (3 across, 4 down), the second picture beside it
    A=np.zeros((4*T,6*T,4),np.uint8)
    for i in range(n):
      im=[]
      for m in (0,1):
        d=await pg.evaluate(f'tile({i},{m})'); im.append(np.array(Image.open(io.BytesIO(base64.b64decode(d.split(",")[1]))).convert('RGBA')).astype(np.float32)/255)
      for m in (0,1):
        a=im[0][...,3:4]; rgb=cv2.resize(im[m][...,:3]*a,(T,T),interpolation=cv2.INTER_AREA); al=cv2.resize(a,(T,T),interpolation=cv2.INTER_AREA)[...,None]
        al2=al.copy(); al2[:2]=al2[-1:]=0; al2[:,:2]=0; al2[:,-2:]=0
        q=np.where(al>.01,rgb/np.maximum(al,.01),0)
        # spread colour out past the leaves' edges, so no dark fringe shows
        k=(al>.05).astype(np.float32); f=q*k; w=k.copy()
        for s in (3,9,31,101,301): 
          bf=cv2.blur(f,(s,s)); bw=cv2.blur(w,(s,s))[...,None] if w.ndim==2 else cv2.blur(w,(s,s)).reshape(T,T,1); fill=bf/np.maximum(bw,1e-5); hole=(w.reshape(T,T,1)<.5)&(bw>1e-4); f=np.where(hole,fill,f); w=np.where(hole,1,w.reshape(T,T,1)).astype(np.float32)
        y,x=(i//3)*T,(i%3)*T+m*3*T
        A[y:y+T,x:x+T,:3]=np.clip(f*255+.5,0,255); A[y:y+T,x:x+T,3]=np.clip(al2[...,0]*255,0,255)
      print(i,'cover',round(float(al.mean()),2),flush=True)
    np.save('atlas.npy',A); Image.fromarray(A).save('atlas.png')
    Image.fromarray(A).save('atlas.webp',quality=86,alpha_quality=80,method=6)
    bg=np.full((4*T,6*T,3),70,np.float32); a=A[...,3:]/255; pv=(np.clip(A[...,:3]*np.array([.62,.95,.36]),0,255)*a+bg*(1-a)); pv[:,3*T:]=A[:,3*T:,:3]*a[:,3*T:]+bg[:,3*T:]*(1-a[:,3*T:]); Image.fromarray(pv.astype(np.uint8)).resize((1536,1024)).save('pv.jpg',quality=88)
    await b.close()
asyncio.run(main())
