#!/usr/bin/env python3
"""The skies of the game, four times as fine, for the film set only.      python3 studio/sky/make_film_skies.py [names] [--threads=2] [--tmp=folder] [--fresh]
Needs numpy, Pillow and gcc; 2 to 5 minutes and 3 GB for each sky on two quiet cores. Writes film/<name>.sky and film/land.webp; without names all of them. What a sky is made of: make/skies.py.

The game's skies are pictures of 2048 x 512 (<name>.webp, light.json). Here the same programs make the same clouds at 8192 x 2048, and every sky is then set to the old one's brightness and
colour, by squares of 32 x 32 of the old one's dots, so that light.json, the ground and the truck stay as they are.

A .sky file: "SKY1", four bytes with the length of what comes next, a line of JSON that says where everything is, then
   base   512 x 128 x 3 half floats (all low bytes first, then all high ones; gzip): the soft part of the picture, as logarithms (base 2). Drawn out with a cubic B-spline it has no steps at all
   pic    a webp of 8192 x 2048: what is finer than that, red green blue apart, as t = (px-128)/127:   colour = 2^(base + R*sinh(k*t)/sinh(k))    (small differences are kept finest)
   gap    a grey webp: how much of the stars shows through the clouds (only where stars are)
Layout as in the old ones: across the direction all round, the middle looks at the sun; row 0 the horizon, elevation = (y/2048)^2 * 90 degrees.
film/land.webp: the lowest 5 degrees all round, 8192 x 480, for the volcano and the islands. Red: how much of the dot is land. Green: how much of its own colour comes through the haze.
Blue: how much of the sky its face sees. film/land-turned.webp: which way it is turned, so that the sun can light it: east, south, up, each .5+.5*x (up as it is)."""
import gzip,io,json,os,sys,time
import numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(HERE,'make'));sys.dont_write_bytecode=True;import skies as K
W,H,BW,BH=K.W,K.H,512,128;KS=3.;OUT=os.path.join(HERE,'film');Image.MAX_IMAGE_PIXELS=None
# the order: what films use most first. name: looks per dot, webp quality
NAMES={'day-4.5':(3,94),'day-2':(3,93),'day0.7':(3,90),'day4':(3,90),'stars':(3,88),'moon':(2,90),'ember':(2,90),'dusk':(3,90),'blue':(2,94),'day-10':(3,94),'day-7':(3,94),'day12plain':(3,90),'day35plain':(3,90),'day78plain':(3,90)}
GAPS=('stars','moon','blue','day-7','day-10')
def spline(n,m):
    """n places spread over m points: which four points, how much of each"""
    x=(np.arange(n)+.5)/n*m-.5;i=np.floor(x).astype(int);f=x-i;return i,np.stack([(1-f)**3/6,(3*f**3-6*f**2+4)/6,(-3*f**3+3*f**2+3*f+1)/6,f**3/6],-1).astype(np.float32)
def drawn(b,w,h):
    """points drawn out into a soft picture of w x h (all round across, edges held up and down)"""
    m,n=b.shape[:2];i,a=spline(h,m);r=sum(b[np.clip(i+k-1,0,m-1)]*a[:,k,None,None] for k in range(4));i,a=spline(w,n);return sum(r[:,(i+k-1)%n]*a[None,:,k,None] for k in range(4))
half=lambda a,w,h:a.reshape(h,a.shape[0]//h,w,a.shape[1]//w,-1).mean((1,3))
def points(l):
    """the points whose drawn picture is l (as large as they are) as nearly as a soft thing can be"""
    b=l.copy()
    for _ in range(3):b+=l-drawn(b,l.shape[1],l.shape[0])
    return b
def old(n):
    L=json.load(open(HERE+'/light.json'))[n];a=np.asarray(Image.open(f'{HERE}/{n}.webp').convert('RGB'),np.float32);lo,hi=[np.array(L[k],np.float32) for k in ('lo','hi')];return np.exp2(lo+a/255*(hi-lo))
def read(f):
    """a .sky file back into light, as the set's shader does it"""
    d=open(f,'rb').read();n=int.from_bytes(d[4:8],'little');J=json.loads(d[8:8+n]);at=lambda k:d[8+n+J[k][0]:8+n+J[k][0]+J[k][1]];u=np.frombuffer(gzip.decompress(at('base')),np.uint8).reshape(2,-1);b=(u[0]|u[1].astype(np.uint16)<<8).view(np.float16).reshape(BH,BW,3).astype(np.float32)
    t=(np.asarray(Image.open(io.BytesIO(at('pic'))).convert('RGB'),np.float32)-128)/127;return np.exp2(drawn(b,W,H)+np.array(J['R'],np.float32)*np.sinh(KS*t)/np.sinh(KS))
def pack(n,o,q):
    o=np.maximum(o,1e-5);t=old(n);l=np.log2(o[...,:3])
    # brightness and colour of the old picture, by soft squares
    a,b=half(o[...,:3],64,16),half(t,64,16);fix=drawn(points(np.log2(b/a)),BW,BH);b=(points(half(l,BW,BH))).astype(np.float32);r=l-drawn(b,W,H);b=(b+fix).astype(np.float16)
    R=np.maximum(np.abs(np.percentile(r[::4,::4],[.003,99.997],(0,1))).max(0),.15);u=np.arcsinh(np.clip(r/R,-1,1)*np.sinh(KS))/KS*127+128;f=io.BytesIO();Image.fromarray(np.clip(np.rint(u),0,255).astype(np.uint8)).save(f,'WEBP',quality=q,method=6);parts={'pic':f.getvalue()}
    v=b.view(np.uint16);parts['base']=gzip.compress(np.stack([v&255,v>>8]).astype(np.uint8).tobytes(),9,mtime=0)
    if n in GAPS:f=io.BytesIO();Image.fromarray((np.clip(o[...,3],0,1)*255+.5).astype(np.uint8)).save(f,'WEBP',quality=80,method=6);parts['gap']=f.getvalue()
    J=dict(name=n,w=W,h=H,bw=BW,bh=BH,k=KS,R=[round(float(x),4) for x in R]);at=0
    for k,p in parts.items():J[k]=[at,len(p)];at+=len(p)
    j=json.dumps(J,separators=(',',':')).encode();f=f'{OUT}/{n}.sky';open(f+'.new','wb').write(b'SKY1'+len(j).to_bytes(4,'little')+j+b''.join(parts.values()));os.replace(f+'.new',f);return check(n,o,fix)
def check(n,o=None,fix=None):
    """the file as the set will read it, beside the old picture"""
    f=f'{OUT}/{n}.sky';c=read(f);t=old(n);a=half(c,2048,512);l=lambda x:x@np.array([.2126,.7152,.0722],np.float32);s=[f'{n:11s}{os.path.getsize(f)/1e6:5.2f} MB']
    for k,(y0,y1,x0,x1) in dict(sun=(0,190,924,1124),side=(0,190,412,612),back=(0,190,1948,2048),zenith=(400,512,0,2048),all=(0,512,0,2048)).items():
        w=np.cos((np.arange(y0,y1)+.5)**2/512**2*np.pi/2)[:,None,None]*(np.arange(y0,y1)+.5)[:,None,None];p,q=[(x[y0:y1,x0:x1]*w).sum((0,1)) for x in (a,t)];s.append(f'{k} '+' '.join(f'{100*(z-1):+.1f}' for z in p/q)+'%')
    d=np.log2(l(half(a,256,64))/l(half(t,256,64)));s.append(f'squares of 8: {100*(2**np.abs(d).mean()-1):.1f}% on average, {100*(2**np.percentile(np.abs(d),99)-1):.0f}% at worst (99 of 100)')
    if o is not None:e=np.log2(l(c))-np.log2(l(o[...,:3]))-drawn(fix,W,H)@np.array([.2126,.7152,.0722],np.float32);s.append(f'lost in the packing {100*(2**np.abs(e).mean()-1):.1f}% a dot')
    return '   '.join(s)
def land():
    """the far land, two looks each way for every dot"""
    T=K.LAND();m=int(np.sqrt(5/90)*H)//16*16;q=np.zeros((m*2,W*2,5),np.float32);K.C.range_make(K.P(q),W*2,H*2,m*2,K.P(np.ascontiguousarray(T)),len(T));k,t,nx,ny,nz=[q[...,i] for i in range(5)]
    e=(((np.arange(m*2)+.5)/(H*2))**2*np.pi/2)[:,None];y=np.maximum(np.tan(e)*t+t*t/(2*7325),.01);tau=t/95*.75/y*(1-np.exp(-y/.75))+t/600;w=np.maximum(half(k,W,m),1e-6);b=lambda x:np.clip(half(x*k,W,m)/w*(half(k,W,m)>1e-6),0,1)
    p=np.concatenate([half(k,W,m).clip(0,1),b(np.exp(-tau)),b(.5+.5*ny)],-1);r=np.concatenate([b(.5+.5*nx),b(.5+.5*nz),b(ny)],-1);g=[(1-x)*.5+x*r[...,i:i+1] for i,x in enumerate([(half(k,W,m)>1e-6)*1.]*3)]
    for n,x in (('land',p),('land-turned',np.concatenate(g,-1))):Image.fromarray((x*255+.5).astype(np.uint8)).save(f'{OUT}/{n}.webp',quality=94,method=6)
    return f'land {W} x {m}, '+' and '.join(f'{os.path.getsize(f"{OUT}/{n}.webp")/1e3:.0f} KB' for n in ('land','land-turned'))
def main():
    a=sys.argv[1:];opt=lambda k,d:next((x.split('=',1)[1] for x in a if x.startswith('--'+k+'=')),d);tmp=opt('tmp',os.path.join(HERE,'..','out','skies'));names=[x for x in a if x[:2]!='--'] or ['land',*NAMES];os.makedirs(OUT,exist_ok=True)
    if '--check' in a:
        for n in names:n=='land' or print(check(n))
        return
    K.build(tmp,int(opt('threads',2)))
    for n in names:
        t=time.time();say=lambda s:print(f'{n}: {s} ({time.time()-t:.0f} s)',flush=True)
        if n=='land':say(land());continue
        f=os.path.join(tmp,f'raw-{n}.npy')
        if '--fresh' in a or not os.path.exists(f):o=K.sky(n,NAMES[n][0],say);np.save(f+'.new.npy',np.minimum(o,65000).astype(np.float16));os.replace(f+'.new.npy',f)
        else:o=np.load(f).astype(np.float32)
        say(pack(n,o,NAMES[n][1]));del o
if __name__=='__main__':main()
