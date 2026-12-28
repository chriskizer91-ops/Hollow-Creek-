"""MAKES EVERYTHING OF THE PLANTS AGAIN: python3 make.py            (all, about a quarter of an hour on a quiet computer)
                                   python3 make.py palm_tall reeds (only these parts, then packs the files they belong to)
                                   python3 make.py pack [reeds]    (only packs what is kept in out/: all, or the files named)
Each part is made by its own file in its own process and kept in out/ as a .blend with its .json; two at a time (JOBS=1 for one).
Packing takes up to 3 GB a file: two together only where more than 6.5 GB are free.
All seeds are fixed: the same run gives the same files."""
import os,sys,subprocess,time,json
HERE=os.path.dirname(os.path.abspath(__file__));OUT=os.environ.setdefault('OUT',HERE+'/out');os.environ.setdefault('THREADS','2');os.makedirs(OUT,exist_ok=True)
PAL=('tall','bow','over','young','sprout');C=lambda s:['-c',f"import sys,os;sys.path.insert(0,{HERE!r});import numpy as np;"+s]
PICS=dict(pic_leaf=['pictures_leaf.py'],pic_bark=['bark.py'],pic_nuts=['pictures_crown.py','nuts'],pic_crown=['pictures_crown.py','stalks','cloth','boots'],pic_root=C("import trunk as T;T.rootpics(np.random.default_rng(710))"),pic_husk=C("import husks as H;f=H.OUT+'/huskmask.npz';os.path.exists(f) and os.remove(f);H.fields()"))
PARTS={**PICS,**{f'palm_{n}':['palms.py',n] for n in PAL},'reeds':['reeds.py','bake'],'mangrove':['mangrove.py'],'small':['small.py'],'flare':['flare.py'],**{f'palm_{n}_far':['palms.py',n+'_far'] for n in PAL}}
FILES=[f'palm_{n}' for n in PAL]+['palms','reeds','mangrove','small','flare']
def of(p):return set(FILES) if p in PICS else {'palms'} if p.endswith('_far') else {p}
FINE=dict(palm=('bark_foot','root','nut','calyx','boot','petiole','boat','husk'),palms=(),mangrove=('mang_bark','mang_wet','oyster','barnacle'),reeds=('sheath','reed_stem','reed_wet'),
    small=('auger','lip','cockle','nacre','coral','cowrie','drift','husk','stone','turban','stickwood'))       # (weed and loose fibres need less)
def pack_one(f):
    """load what is kept, put every part back on its own origin, pack, check"""
    sys.path.insert(0,HERE);from common import new,load_blend,by_part,thrifty,tighter,renumber,pack,check
    import pack_palms as I,palms;new()
    if f=='palms':P={n:palms.load(n+'_far')[0] for n in PAL};info=I.info(PAL,'_far')
    elif f.startswith('palm_'):n=f[5:];P={n:palms.load(n)[0]};info=I.info([n])
    else:P=by_part(load_blend(f));info=INFO[f]()
    for O in P.values():
        O.sort(key=lambda o:o.name.split('.')[0]);renumber(O)
        for o in O:o.location=(0,0,0)
    P=dict(sorted(P.items()));thrifty(FINE['palm'] if f.startswith('palm_') else FINE.get(f,ALL),free=True)
    pack(f,P,info,ao=0);tighter(f);ok=check(f);z=os.path.getsize(f'{OUT}/{f}.spm.gz');print(f,'ok' if ok else 'BAD','' if z<45e6 else 'TOO BIG');return ok and z<45e6
ALL=tuple('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')   # every material fine: small things are seen from near
J=lambda n:json.load(open(f'{OUT}/{n}.json'))
FR='foot of the thing at the origin, y up, metres'
INFO=dict(
 reeds=lambda:dict(pieces=J('reeds'),frames=FR+'; y=0 is the ground under the water, the stems go on a little below it; put them at the water level minus .05 as the game does',uv='reed_leaf, reed_dry: floor(u*8) which of 8 leaves in the picture, fract(u*8) across the leaf (.5 = the fold), v = 0 foot .. 1 tip. reed_stem, reed_stem_dry: u round, v metres up the stem (one metre a picture). reed_wet: the lowest .35 m of the stems, wet and dirty, with the line of salt; left half of the picture green, right half dry; v = metres/.4. sheath: left half green, right half dry, u across from edge to edge, v up. plume, plume_new: the seed heads, uv not used.',
   wind="pieces[part]: every stem with its leaves and seed head is one piece (byte = vary, p = its foot, h = its height). Bend a corner by amount*t*t with t=(y-p.y)/h, down the wind and a little down, phase from the byte; leaves may shiver by v*v*(1..2 cm), all corners of a leaf the same way."),
 mangrove=lambda:dict(J('mangrove'),frames=FR+'; the roots go .2 m into the mud',uv='mang_leaf: fract(u*8) across the leaf (.5 = the middle rib), floor(u*8) which of 8 leaves; v = 0 foot .. 1 tip. mang_bark, mang_wet (below the tide line): u round, v along the wood',
   wind="kind 'spray': one twig end with its leaves, turn it stiffly about p by a few degrees, phase from the byte; hanging seedlings belong to their spray. kind 'still' does not move."),
 small=lambda:dict(frames='each thing lies on y=0 as it would lie on sand, its middle near the origin',weed='a line of weed 3 m long along x, about 1.2 m wide; several in a row, turned by half a turn now and then, make a tide line',uv='pictures wrap the thing once'),
 flare=lambda:dict(J('flare'),frames="stake, flare, ember, float's flare: the foot of the stake at the ground is the origin. Marker poles and post: y=0 is the ground, they go .45 to .6 m into it",
   use="on land: draw stake + flare (+ ember when it burns) at the same place. On the water: draw 'float' with y=0 at the water, and flare (+ ember) moved by float.at = (0,-.30,0), WITHOUT the stake; rock both together. tip and dir are where the flame begins and points (before that move). flareold: a burnt one lying on the ground; cap: a lost cap.",
   ember='the glowing skin of the slag, .1 mm over the cold black slag that belongs to flare: glow1 (just red) .. glow6 (white hot). Draw it only when lit; multiply the light of all six by the flicker (about .6 .. 1.4), and by 0 .. 1 when it is lit or dies',uv='wood: u round, v along the length, the ends have their own picture (..._ends), looked at down the grain; tape_grey: u metres/.17 along the tape, v across; ropes: u round one strand, v along it'))
def main(a):
    t0=time.time();what=[] if 'pack' in a else a or list(PARTS);bad=[x for x in what if x not in PARTS];assert not bad,(bad,list(PARTS))
    def start(p):print(f'{time.time()-t0:6.0f} s  {p} ...',flush=True);c=PARTS[p];return p,time.time(),subprocess.Popen([sys.executable,*(c if c[0]=='-c' else [HERE+'/'+c[0],*c[1:]])],stdout=open(f'{OUT}/_make_{p}.log','w'),stderr=subprocess.STDOUT,env=dict(os.environ,KEEP_PICTURES='1'))
    for todo in([p for p in what if p in PICS],[p for p in what if p not in PICS]):      # the pictures first: several parts use the same ones
        run=[]
        while todo or run:
            while todo and len(run)<int(os.environ.get('JOBS','2')):run.append(start(todo.pop(0)))
            time.sleep(.5)
            for r in list(run):
                c=r[2].poll()
                if c is None:continue
                run.remove(r);print(f'{time.time()-t0:6.0f} s  {r[0]} done in {time.time()-r[1]:.0f} s' if c==0 else f'{r[0]} FAILED, see {OUT}/_make_{r[0]}.log',flush=True);assert c==0
    files=[f for f in FILES if f in a] or [f for f in FILES if not what or f in set().union(*[of(x) for x in what])] if 'pack' in a else [f for f in FILES if f in set().union(*[of(x) for x in what])];ok=True;todo=list(files);run=[]
    room=lambda:int(next(l for l in open('/proc/meminfo') if l.startswith('MemAvail')).split()[1])/1e6      # (GB free: one packing takes up to 3)
    while todo or run:   # (each in a fresh process: the next one starts with an empty scene and empty memory; two at a time only where there is room)
        if todo and (not run or len(run)<int(os.environ.get('JOBS','2')) and room()>6.5):f=todo.pop(0);log=open(f'{OUT}/_pack_{f}.log','w+');run.append((f,log,subprocess.Popen([sys.executable,HERE+'/make.py','--one',f],stdout=log,stderr=subprocess.STDOUT)));time.sleep(6 if todo else 0);continue
        time.sleep(.5)
        for r in list(run):
            if r[2].poll() is None:continue
            run.remove(r);r[1].seek(0);L=r[1].read().splitlines();print('\n'.join(l for l in L if l.startswith(('  ',r[0])) and 'CUEW' not in l and 'Info' not in l),flush=True)
            if r[2].returncode:print('\n'.join(L[-15:]));ok=False
    if len(files)==len(FILES):r=subprocess.run([sys.executable,HERE+'/verify.py'],capture_output=True,text=True);print('\n'.join(l for l in r.stdout.splitlines() if l.startswith(('  ','verify'))));ok&='verify ok' in r.stdout
    c=os.times();print(f'{time.time()-t0:6.0f} s  all','ok' if ok else 'NOT OK',f'({c.children_user+c.children_system:.0f} s of processor time)');return 0 if ok else 1
if __name__=='__main__':
    if sys.argv[1:2]==['--one']:sys.exit(0 if pack_one(sys.argv[2]) else 1)
    sys.exit(main(sys.argv[1:]))
