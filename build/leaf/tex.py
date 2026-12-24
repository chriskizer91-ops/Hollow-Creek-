import asyncio,base64,io,numpy as np,cv2
from PIL import Image
from playwright.async_api import async_playwright
rng=np.random.default_rng(5); N=1024
def srgb(l): return (np.clip(np.where(l<=.0031308,l*12.92,1.055*np.power(np.maximum(l,1e-6),1/2.4)-.055),0,1)*255+.5).astype(np.uint8)
def noise(fx,fy,seed,octv=5):
    r=np.random.default_rng(seed); o=np.zeros((N,N),np.float32); a=1;t=0
    for k in range(octv):
        g=r.random((max(1,fy*2**k),max(1,fx*2**k))).astype(np.float32)
        if g.shape[0]>N or g.shape[1]>N: break
        p=np.pad(g,((2,2),(2,2)),mode='wrap'); H,W=g.shape
        big=cv2.resize(p,(int(N*(W+4)/W),int(N*(H+4)/H)),interpolation=cv2.INTER_CUBIC); y0=int(N*2/H); x0=int(N*2/W)
        o+=a*big[y0:y0+N,x0:x0+N]; t+=a; a*=.55
    return o/t
def worley(nx,ny,seed):
    r=np.random.default_rng(seed); P=[]
    for j in range(ny):
        for i in range(nx): P.append(((i+r.random())/nx,(j+r.random())/ny,r.random()))
    P=np.array(P,np.float32); yy,xx=np.mgrid[0:N,0:N].astype(np.float32)/N
    f1=np.full((N,N),9.,np.float32); f2=f1.copy(); idc=np.zeros((N,N),np.float32)
    wx=(noise(6,3,seed+9)-.5)*.07; wy=(noise(4,3,seed+19)-.5)*.10
    for px,py,q in P:
        dx=np.abs(((xx+wx-px+.5)%1)-.5)*nx; dy=np.abs(((yy+wy-py+.5)%1)-.5)*ny; d=dx*dx+dy*dy
        m=d<f1; f2=np.where(m,f1,np.minimum(f2,d)); idc=np.where(m,q,idc); f1=np.where(m,d,f1)
    return np.sqrt(f1),np.sqrt(f2),idc
def lit(h,k,ang=(-.5,.6)): 
    gx=np.roll(h,-1,1)-np.roll(h,1,1); gy=np.roll(h,-1,0)-np.roll(h,1,0); return np.clip(1+(gx*ang[0]+gy*ang[1])*k,.35,1.7)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(); pg.on('pageerror',lambda e:print('ERR',e)); await pg.goto('file://leaf2.html')
    d=await pg.evaluate("litter(77,0)"); a=np.array(Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGBA')).astype(np.float32)/255
    c=cv2.resize(a[...,:3]*a[...,3:],(N,N),interpolation=cv2.INTER_AREA)*2/2; al=cv2.resize(a[...,3],(N,N),interpolation=cv2.INTER_AREA)[...,None]
    soil=np.stack([.045*np.ones((N,N)),.03*np.ones((N,N)),.018*np.ones((N,N))],-1)*(.6+.9*noise(32,32,3)[...,None])
    L=c+soil*(1-al); L=np.clip(L,0,1); L*=(.8+.4*noise(3,3,8)[...,None]); out['litter']=L
    await b.close()
out={}
asyncio.run(main())

def warp(a,dx,dy):
    yy,xx=np.mgrid[0:N,0:N].astype(np.float32); return cv2.remap(np.pad(a,((0,1),(0,1)),mode='wrap'),(xx+dx)%N,(yy+dy)%N,cv2.INTER_LINEAR)
def ridged(fx,fy,seed,o=1): return 1-np.abs(2*noise(fx,fy,seed,o)-1)

ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# bark: broken vertical ridges, furrows of every width between them
wx=(noise(5,3,11,3)-.5)*70; wy=(noise(4,3,12,3)-.5)*50
a=warp(noise(17,3,21,3),wx,wy); b=warp(noise(44,7,22,3),wx,wy); c=noise(130,26,23,3); d=warp(noise(8,14,24,3),wx,wy)
fur=ss(.40,.56,a); fu2=ss(.33,.55,b); h=fur*(.45+.55*fu2)*(.72+.45*ss(.35,.6,d))+.20*(c-.5)
h=cv2.GaussianBlur(h.astype(np.float32),(0,0),.9); t=np.clip(h,0,1)[...,None]
col=np.array([.024,.017,.012])*(1-t)+np.array([.225,.175,.132])*t; col=col*(.68+.64*c[...,None])*lit(h,2.0)[...,None]
col+=np.array([.05,.07,.045])*np.clip((noise(7,7,55)-.54)*5,0,1)[...,None]*t; out['bark']=np.clip(col,0,1)
# rock: craggy at every size, beds, dark hollows, lichen
wx=(noise(4,4,13,4)-.5)*120; wy=(noise(4,4,14,4)-.5)*120
r1=warp(noise(5,8,71,7),wx,wy); r2=warp(ridged(9,14,72,6),wx,wy); bed=warp(noise(2,22,61,4),wx*.2,wy*.4); g=noise(110,110,73,3)
hh=(.9*r1+.5*r2+.55*bed+.13*g).astype(np.float32); hh=cv2.GaussianBlur(hh,(0,0),.8); hol=ss(.75,1.25,hh)
rc=(np.array([.25,.21,.165])*(1-bed[...,None])+np.array([.155,.15,.142])*bed[...,None])*(.28+1.0*hol[...,None])*(.72+.56*g[...,None])*lit(hh,3.6)[...,None]
L=np.clip((noise(8,8,91,6)-.56)*8,0,1)[...,None]*np.clip((noise(60,60,92,3)-.4)*5,0,1)[...,None]
rc=rc+(np.array([.24,.25,.17])-rc)*L*.55; out['rock']=np.clip(rc,0,1)
for k,v in out.items():
    im=srgb(v); print(k,'mean linear',np.round(v.reshape(-1,3).mean(0),4).tolist()); Image.fromarray(im).save(k+'.webp',quality=80,method=6); Image.fromarray(im).save(k+'.png')
Image.fromarray(np.hstack([srgb(out[k]) for k in ('litter','bark','rock')])).resize((1536,512)).save('pv2.jpg',quality=90)
