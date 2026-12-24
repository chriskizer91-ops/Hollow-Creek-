import asyncio,base64,io,numpy as np
from PIL import Image
from playwright.async_api import async_playwright
import cv2
T=640
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(); pg.on('pageerror',lambda e:print('ERR',e)); await pg.goto('file://leaf3.html'); n=await pg.evaluate('NT')
    # 16 tiles of 512: colour in the left 1536 (3 across, 4 down), the second picture beside it
    A=np.zeros((4*T,8*T,4),np.uint8)
    for i in range(n):
      im=[]
      for m in (0,1,2):
        d=await pg.evaluate(f'tile({i},{m})'); im.append(np.array(Image.open(io.BytesIO(base64.b64decode(d.split(",")[1]))).convert('RGBA')).astype(np.float32)/255)
      # each leaf's shadow on what lies behind it
      a0=im[0][...,3]; z=im[2][...,0]*a0; occ=np.zeros_like(z)
      for rad,w,k in ((13,.55,14.),(37,.7,9.),(101,.45,6.)):
        bz=cv2.blur(z,(rad,rad)); ba=cv2.blur(a0,(rad,rad)); f=np.roll(np.clip(bz-z*ba,0,None)*k,rad//5,axis=0); occ=1-(1-occ)*(1-w*np.clip(f,0,1))
      e=cv2.dilate(z,np.ones((9,9),np.uint8))-z; occ=1-(1-occ)*(1-.55*np.clip(e*26-.25,0,1))
      if i not in (3,5,11): im[0][...,:3]*=(1-occ*(.9 if i<8 or i>11 else .8))[...,None]*(1.75 if i in (6,7,10,15) else 1.32)
      im[0][...,:3]=np.clip(im[0][...,:3],0,1)
      for m in (0,1):
        a=im[0][...,3:4]; rgb=cv2.resize(im[m][...,:3]*a,(T,T),interpolation=cv2.INTER_AREA); al=cv2.resize(a,(T,T),interpolation=cv2.INTER_AREA)[...,None]
        al2=al.copy(); al2[:2]=al2[-1:]=0; al2[:,:2]=0; al2[:,-2:]=0
        q=np.where(al>.01,rgb/np.maximum(al,.01),0)
        # spread colour out past the leaves' edges, so no dark fringe shows
        k=(al>.05).astype(np.float32); f=q*k; w=k.copy()
        for s in (3,9,31,101,301): 
          bf=cv2.blur(f,(s,s)); bw=cv2.blur(w,(s,s))[...,None] if w.ndim==2 else cv2.blur(w,(s,s)).reshape(T,T,1); fill=bf/np.maximum(bw,1e-5); hole=(w.reshape(T,T,1)<.5)&(bw>1e-4); f=np.where(hole,fill,f); w=np.where(hole,1,w.reshape(T,T,1)).astype(np.float32)
        y,x=(i//4)*T,(i%4)*T+m*4*T
        A[y:y+T,x:x+T,:3]=np.clip(f*255+.5,0,255); A[y:y+T,x:x+T,3]=np.clip(al2[...,0]*255,0,255)
      print(i,'cover',round(float(al.mean()),2),flush=True)
    np.save('atlas3.npy',A); Image.fromarray(A).save('atlas3.png')
    Image.fromarray(A).save('atlas3.webp',quality=80,alpha_quality=70,method=6)
    bg=np.full((4*T,8*T,3),70,np.float32); a=A[...,3:]/255; pv=(np.clip(A[...,:3]*np.array([.62,.95,.36]),0,255)*a+bg*(1-a)); pv[:,4*T:]=A[:,4*T:,:3]*a[:,4*T:]+bg[:,4*T:]*(1-a[:,4*T:]); Image.fromarray(pv.astype(np.uint8)).resize((2048,1024)).save('pv3.jpg',quality=88)
    await b.close()
asyncio.run(main())
