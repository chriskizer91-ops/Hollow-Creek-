"""INTO THE FILM SET'S FILES: how open every corner lies (open.c), the parts at the length the set wants, info for everything that moves. python3 pack.py [wheel axles frame under]"""
import os,sys
if os.environ.get('PYTHONHASHSEED')!='0':os.environ['PYTHONHASHSEED']='0';os.execv(sys.executable,[sys.executable]+sys.argv)       # the same small random numbers every time
from kit import *
import plan,axles,links,frame,rim,tyre,skin
from skin import ready,bake
get=load
def one(p,L=None,axis=None):
    """a part ready to be written: drawn 1 long along its axis if the set stretches it"""
    return [r.stretched(axis,L) for r in p] if axis else p
def mats():new();tyre.materials();rim.materials();links.materials();axles.materials();frame.materials()
r3=lambda v:[round(float(x),5) for x in v]
def info():
    J=json.load(open(WORK+'/links.json'));P=plan.Pose();m=lambda v:r3(np.asarray(v)*[1,1,-1]);K=lambda n,b,a,axle,z,**k:dict(body=r3(b),on=r3(a),of=axle,z=r3(z),length=round(J[n]['length'],5),rigid=[round(x,4) for x in J[n]['rigid']],**k)
    W=dict(centreF=[plan.XF,plan.Y0,plan.HZ],centreR=[plan.XR,plan.Y0,plan.HZ],travel=[-plan.DOWN,plan.UP],lock=plan.LOCK,radius=.47)
    Z=(0,0,1);X=(1,0,0);U=(0,1,0);l=[]
    for s,n in((1,'right'),(-1,'left')):
        g=(lambda v:r3(v)) if s>0 else m;i=0 if s>0 else 1
        l+=[dict(part='linkLow',side=n,**K('linkLow',g(plan.LOWF['b']),g(plan.LOWF['a']),'axleF',Z)),dict(part='linkLow',side=n,**K('linkLow',g(plan.LOWR['b']),g(plan.LOWR['a']),'axleR',Z)),dict(part='linkUp',side=n,**K('linkUp',plan.UPF[i]['b'],plan.UPF[i]['a'],'axleF',Z)),dict(part='linkUp',side=n,**K('linkUp',plan.UPR[i]['b'],plan.UPR[i]['a'],'axleR',Z)),dict(part='hoseF' if s>0 else 'hoseFL',side=n,**K('hoseF',g(plan.HOSEF['b']),g(plan.HOSEF['a']),'knuckle',(0,0,0),up=[0,1,0]))]
    l+=[dict(part='linkTrack',**K('linkTrack',plan.TRACK['b'],plan.TRACK['a'],'axleF',X)),dict(part='shaftF',**K('shaftF',plan.CASEF,plan.PINF,'axleF',Z)),dict(part='shaftR',**K('shaftR',plan.CASER,plan.PINR,'axleR',Z)),dict(part='hoseR',**K('hoseR',plan.HOSER['b'],plan.HOSER['a'],'axleR',(0,0,0),up=[0,1,0]))]
    l+=[dict(part='linkTie',first=dict(of='knuckle right',at=r3(plan.TIE)),second=dict(of='knuckle left',at=m(plan.TIE)),up=[0,1,0],length=round(J['linkTie']['length'],5),rigid=list(J['linkTie']['rigid']))]
    q=plan.PIT;l+=[dict(part='linkDrag',first=dict(of='pitman ball'),second=dict(of='knuckle right',at=r3(plan.DRAG)),up=[0,1,0],length=round(J['linkDrag']['length'],5),rigid=list(J['linkDrag']['rigid'])),dict(part='linkDamper',first=dict(of='body',at=r3(plan.DAMP['b'])),second=dict(of='linkDrag',share=plan.DAMP['t'],lift=plan.DAMP['lift'],note='from the knuckle end, share of the way to the pitman ball, then up by lift'),z=[0,1,0],length=round(J['linkDamper']['length'],5),rigid=list(J['linkDamper']['rigid']))]
    sp=[]
    for k,c,h in(('F',plan.COILF,plan.SHOCKF),('R',plan.COILR,plan.SHOCKR)):
        for s,n in((1,'right'),(-1,'left')):
            g=(lambda v:r3(v)) if s>0 else m
            sp+=[dict(axle='axle'+k,side=n,low='coilLow'+k,up='coilUp'+k,spring='spring'+k,body=g(c['b']),on=g(c['a']),seatLow=plan.SEAT0,seatUp=plan.SEAT1,springLength=round(J['spring'+k]['length'],5),wire=plan.WIREF if k=='F' else plan.WIRER),dict(axle='axle'+k,side=n,low='shockLow'+k,up='shockUp'+k,body=g(h['b']),on=g(h['a']))]
    for e in l:
        if e['part'][:4]=='hose':w=e['part'][4:];L0=J[e['part']]['length'];e.update(arc=links.HOSEARC[w],turn=links.HOSETURN[w],bow=[[round(x,3),round(links.bow(x,links.HOSEARC[w]),4)] for x in np.linspace(.22,links.HOSEARC[w],16)],bowAtRest=round(links.bow(L0,links.HOSEARC[w]),4))
    for e in l:
        if 'up' in e and e.get('z')==[0.,0.,0.]:e.pop('z')
    return dict(wheels=W,links=l,springs=sp,bumpStops=dict(touchAt=plan.UP,front=dict(x=r3([plan.STOPF[0]])[0],z=plan.STOPF[1]),rear=dict(x=plan.STOPR[0],z=plan.STOPR[1]),note='x counts from the middle of its axle, z is the truck\'s. The cream rubbers under the rails meet the pads on the axle when a wheel stands this far above rest; 2 cm later the tyre would touch the flare'),
      letters=dict(part='tyre',material='tyreLetter',use='black',black=list(MATS['tyreLetter']['color']),white=[.60,.585,.55],note='the raised name on the tyre. black: as it comes. white: put this colour into the material (rough .55)'),
      pitman=dict(axis=r3(np.array(q['c'])+[0,plan.PIT_UP,0]),radius=q['L'],rest=q['rest'],ballBelow=plan.PIT_UP,dragLength=round(J['linkDrag']['length'],5)),
      rules=dict(frames='metres, x forward, y up, z right. body: ground at y=0 at rest. axle: middle of the axle at (x, .457 + mean lift, 0), turned about x only (its right end tips up). wheel: own centre, z along the axle, outside at +z',
        wheel='tyre, rim, disc: turn about z with the wheel; on the left side put the same model turned by 180 degrees about y. caliper, caliperFL, caliperRR, caliperRL: one for each corner, in the frame of the wheel centre, not turned round for the left; the front ones steer about y through the wheel centre (the swivel ball on the axle has its middle there), none turns with the wheel',
        link='first eye at x=0, second at x=1. Drawn at length L: with m = X*length: m < rigid[0] stays m; m > length - rigid[1] becomes L - (length - m); between them evenly. x axis from the body end to the axle end, z axis: the bolts of its joints. For the parts between body and axle take z(body) + z(axle), made 1 long, so that both ends share the twist; then square it to x (z - x(x.z)), y = z cross x. Where up is given: z = x cross up',
        spring='y from 0 (top) to -1 (bottom). uv.y is the height of a point over the middle of the wire in metres: y = (Y*springLength - uv.y)*(L/springLength) + uv.y, L = distance of the eyes - seatLow - seatUp; top at seatUp below the upper eye. Plain stretching of y works too',
        shock='each half about its own eye; y from the lower to the upper eye, x = y cross (z(body) + z(axle)), z = x cross y; on the left turn them by 180 degrees about y. Same frame for the spring',
        pitman='arm about its own upright axis; angle f about y: ball of the drag link at axis - (0, ballBelow, 0) + radius*(-cos f, 0, sin f). d = drag end on the knuckle - (axis - ballBelow): K = (d.d + radius^2 - dragLength^2)/(2 radius), f = atan2(d.z, -d.x) +- acos(K/hypot(d.x, d.z)), the one nearer to rest',
        hose='a hose keeps its length: with L = distance of its ends take the bow b from the table bow (between two rows evenly) and move every point, before the ends are set in place, by d = b - bowAtRest: y -= d*cos(turn)*sin(pi*X)^1.5, z += d*sin(turn)*sin(pi*X)^1.5, X the point\'s x in the file. Plain stretching works too, it only looks a little like a rubber band',
        limits='wheel travel from travel[0] (hanging) to travel[1] (bump stops touch) about rest for each wheel; the axle may twist by 12 degrees. Steering (+ is to the left, a turn about +y) up to lock on either side; only when the front axle hangs more than .11 m below rest must the angle to the LEFT close in, to .22 at .12 m, .15 at .13 m and .10 from .15 m on, or the drag link touches the bracket of the track bar. To the right .45 is free of contact at full droop, and full lock down to .12 m. The wheel angle is the same for both sides'))
def report(P):
    for n,rs in P.items():print(f'  {n:10s} {sum(len(r.I) for r in rs):>9,} triangles, {sum(r.n for r in rs):>6,} loose pieces, each with its own number');sys.stdout.flush()
def wheel():
    mats();tl,rl=get('tyre_light'),get('rim_light');D=get('disc');P={};P['tyre']=ready(get('tyre'));bake([P['tyre']],rl,R=1700,nd=256,again=False);P['rim']=ready(get('rim'));bake([P['rim']],tl+D,R=1600,nd=256);P['disc']=ready(D);bake([P['disc']],rl+tl,R=1000)       # the thinned wheels are enough where they only stand in the light
    for n in('caliper','caliperFL','caliperRR','caliperRL'):k=np.eye(3) if n in('caliper','caliperRR') else np.diag([-1.,1,-1]);P[n]=ready(get(n));bake([P[n]],[p.mul(k) for p in rl+D+tl],R=900)
    report(P);pack('truck-wheel',P,dict(info(),see='info of truck-axles holds the same'),ao=0);assert check('truck-wheel')
def axles_():
    mats();J=json.load(open(WORK+'/links.json'));P={}
    for n in('axleF','axleR'):P[n]=ready(get(n));bake([P[n]],R=2200)
    for n in('linkLow','linkUp','linkTrack','linkTie','linkDrag','linkDamper','hoseF','hoseFL','hoseR','shaftF','shaftR'):q=ready(get(n));bake([q],R=1000);P[n]=one(q,J[n]['length'],'x')
    for k in 'FR':
        q=ready(get('spring'+k));bake([q],[p.at((0,plan.SEAT1,0)) for p in load('coilUp'+k)],R=800);P['spring'+k]=one(q,J['spring'+k]['length'],'y')
        for n in('coilLow','coilUp','shockLow','shockUp'):P[n+k]=ready(get(n+k));bake([P[n+k]],R=900)
    P['pitman']=ready(get('pitman'));bake([P['pitman']],R=700);report(P);pack('truck-axles',P,info(),ao=0);assert check('truck-axles')
FR=dict(frame='frame_steel',drive='frame_drive',pipes='frame_pipes',shells='frame_shells',engine='engine')
def frame_():
    """the frame and all that hangs on it stand in each other's light: worked out in one go, written into two files"""
    mats();P={o:ready(get(n)) for o,n in FR.items()};bake(list(P.values()),R=2800,again=True);report(P)
    pack('truck-frame',dict(frame=P['frame']),dict(frame='body'),ao=0);assert check('truck-frame');pack('truck-under',{k:v for k,v in P.items() if k!='frame'},dict(frame='body'),ao=0);assert check('truck-under')
if __name__=='__main__':
    for w in(sys.argv[1:] or ['wheel','axles','frame']):dict(wheel=wheel,axles=axles_,frame=frame_)[w]()
