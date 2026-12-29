"""The film's models, small enough to keep in the repository.
   python3 tight.py unpack          models/*.spm.xz -> models/*.spm.gz, which the set reads (under a minute; git leaves them out)
   python3 tight.py pack [names]    the other way, after a maker (truck-body/, truck-chassis/, plants/: python3 make.py) has made a file anew and it was laid into models/
A model file (shop.py, format SPM1) is bytes in the order the drawing wants them. Kept here it is the same bytes in the order that packs best: every column of the corners by itself, as the
difference from the corner before, and the triangles as the distance from the newest corner so far, the four bytes of a number apart; then xz. 430 MB become 170. What is unpacked is the very same
content; packing tries that before it writes."""
import sys,os,gzip,lzma,json,struct,glob,time,multiprocessing
import numpy as np
H=os.path.dirname(os.path.abspath(__file__))
def fold(raw):
    n=struct.unpack('<I',raw[4:8])[0];h=raw[:8+n];J=json.loads(raw[8:8+n]);B=raw[8+n:];o=[];end=0
    for q in sorted(J['parts'].values(),key=lambda q:q['v']):
        assert q['v']==end and q['i']==end+q['nv']*20;a=np.frombuffer(B,np.uint8,q['nv']*20,q['v']).reshape(-1,20);w=np.frombuffer(a.tobytes(),'<u2').reshape(-1,10)
        for c in range(10):
            if c in(3,8,9):o+=[a[:,2*c].tobytes(),a[:,2*c+1].tobytes()]
            else:
                d=np.diff(w[:,c].astype(np.int32),prepend=0).astype(np.int16);z=((d.astype(np.int32)<<1)^(d.astype(np.int32)>>15)).astype('<u2').view(np.uint8).reshape(-1,2);o+=[z[:,0].tobytes(),z[:,1].tobytes()]
        i=np.frombuffer(B,'<u4',q['nt']*3,q['i']).astype(np.int64);top=np.maximum.accumulate(i);d=(np.concatenate([[0],top[:-1]])+1-i);z=np.where(d>=0,2*d,-2*d-1).astype('<u4').view(np.uint8).reshape(-1,4);o+=[z[:,k].tobytes() for k in range(4)]
        end=q['i']+q['nt']*12
    assert end==len(B);return h+b''.join(o)
def unfold(b):
    n=struct.unpack('<I',b[4:8])[0];J=json.loads(b[8:8+n]);o=[b[:8+n]];p=8+n
    def take(k):
        nonlocal p;p+=k;return np.frombuffer(b,np.uint8,k,p-k)
    for q in sorted(J['parts'].values(),key=lambda q:q['v']):
        nv,m=q['nv'],q['nt']*3;w=np.zeros((nv,10),'<u2')
        for c in range(10):
            z=(take(nv).astype(np.int32)|take(nv).astype(np.int32)<<8)
            w[:,c]=z if c in(3,8,9) else (np.cumsum((z>>1)^-(z&1)).astype(np.int64)&65535)
        o.append(w.tobytes());z=sum(take(m).astype(np.int64)<<8*k for k in range(4));d=np.where(z&1,-(z+1>>1),z>>1);i=np.empty(m,np.int64)
        # i = (newest so far)+1-d: the newest grows by one or more where d<=0
        new=d<=0;top=np.cumsum(np.where(new,1-d,0));i=np.where(new,top,top+1-d);o.append(i.astype('<u4').tobytes())
    return b''.join(o)
def one(a):
    what,n=a;f=f'{H}/models/{n}.spm.';t=time.time()
    if what=='pack':
        raw=gzip.open(f+'gz').read();x=fold(raw)
        if unfold(x)!=raw:raise SystemExit(n+': does not come back the same')
        open(f+'xz','wb').write(lzma.compress(x,preset=6))
    else:
        raw=unfold(lzma.open(f+'xz').read())
        with open(f+'part','wb') as o:o.write(gzip.compress(raw,1,mtime=0))
        os.replace(f+'part',f+'gz')
    return f'{n}: {os.path.getsize(f+"xz")/1e6:.1f} MB kept, {os.path.getsize(f+"gz")/1e6:.1f} MB for the set, {time.time()-t:.0f} s'
if __name__=='__main__':
    what=sys.argv[1] if len(sys.argv)>1 else '';fr={'pack':'gz','unpack':'xz'}.get(what)
    if not fr:raise SystemExit(__doc__)
    names=sys.argv[2:] or sorted(os.path.basename(f)[:-7] for f in glob.glob(f'{H}/models/*.spm.{fr}'))
    with multiprocessing.Pool(min(3,os.cpu_count() or 1)) as p:
        for m in p.imap_unordered(one,[(what,n) for n in names]):print(m,flush=True)
