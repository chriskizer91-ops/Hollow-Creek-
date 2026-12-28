"""WHEELS, TYRES, AXLES AND CHASSIS OF THE FILM TRUCK, from nothing to the finished files: python3 make.py            (all; measured: 11 minutes with half the machine to itself, 25 while three other works ran beside it)
   python3 make.py pack            only the last step, from the parts in out/work        python3 make.py proof     the test that nothing passes through anything, then the proof pictures
   python3 make.py pictures        the pictures in out/
   Every step is a file of its own and can be run by itself: tyre.py  rim.py [rim disc calipers]  links.py  axles.py [F R]  frame.py [steel drive engine pipes shells]  light.py  pack.py [wheel axles frame]
   plan.py holds every point where something is fastened, kit.py the tools, proof.py the whole truck put together at any height, roll and steering angle"""
import os,subprocess,sys,time
H=os.path.dirname(os.path.abspath(__file__));E=dict(os.environ,PYTHONHASHSEED='0',OUT=os.environ.get('OUT',H+'/out'),THREADS=os.environ.get('THREADS','2'));os.makedirs(E['OUT']+'/work',exist_ok=True)
LANES=[['tyre.py','rim.py','light.py'],['links.py','axles.py','frame.py']];t0=time.time()
def run(step):
    f=open(f"{E['OUT']}/work/make-{step.replace('.py','').replace(' ','-')}.log",'w');return subprocess.Popen([sys.executable,*(f'{H}/{x}' if x.endswith('.py') else x for x in step.split())],env=E,stdout=f,stderr=subprocess.STDOUT,cwd=H)
def lanes(L):
    """the steps of a lane one after another, the lanes side by side"""
    now=[None]*len(L);q=[list(l) for l in L];name=['']*len(L);since=[0]*len(L)
    while any(q) or any(now):
        for i in range(len(L)):
            if now[i] is not None and now[i].poll() is not None:
                print(f'{name[i]:28s} {time.time()-since[i]:5.0f} s   (at {time.time()-t0:.0f} s)');sys.stdout.flush();assert now[i].returncode==0,f'{name[i]} went wrong, see out/work/make-*.log';now[i]=None
            if now[i] is None and q[i]:name[i]=q[i].pop(0);since[i]=time.time();now[i]=run(name[i])
        time.sleep(.5)
if __name__=='__main__':
    a=sys.argv[1:] or ['parts','pack']
    if 'parts' in a:lanes(LANES)
    if 'pack' in a:
        lanes([['pack.py wheel'],['pack.py frame','pack.py axles']])
        for w in('wheel','axles','frame'):print(''.join(l for l in open(f"{E['OUT']}/work/make-pack-{w}.log") if l[:3]!='  o' ))
    if 'proof' in a:lanes([['proof.py test'],['settest.py']]);print(open(f"{E['OUT']}/work/make-proof-test.log").read()+open(f"{E['OUT']}/work/make-settest.log").read());lanes([['pictures.py proof']])
    if 'pictures' in a:lanes([['pictures.py six film']])
    print(f'all done in {time.time()-t0:.0f} s')
